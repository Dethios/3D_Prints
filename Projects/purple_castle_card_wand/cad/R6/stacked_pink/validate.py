"""Read back the source plate and every material export; measure viewing-direction stacks."""
import itertools
import json
import xml.etree.ElementTree as ET
import zipfile

import numpy as np
from scipy.spatial import cKDTree
import trimesh

import build as b

WITNESSES = {
    "front_rim": ("panel_red","panel_white","red",.50,[(-57,17),(56,16)]),
    "front_field": ("panel_red","panel_white","red",.30,[(30,10),(-28,14)]),
    "roofs": ("castle_roofs_blue","castle_roofs_white","blue",.30,[(20,6),(-18,7),(1,26)]),
    "bow": ("bow_red","bow_white","red",.50,[(0,-45),(-19,-62),(19,-60)]),
    "rear": ("rear_red","rear_white","red",.50,[(0,0),(10,4)]),
    "grip": ("grip_red","grip_white","red",.50,[(0,-160),(0,-180)]),
}
SIDES = {
    "front_outer_edge": ("panel_red","panel_white",-50,2.2),
    "rear_outer_edge": ("rear_red","rear_white",-50,2.7),
    "bow_outer_edge": ("bow_red","bow_white",-45,.9),
    "shaft_side": ("grip_red","grip_white",-160,7.8),
}


def source_meshes():
    if b.digest(b.SOURCE) != b.SOURCE_HASH:
        raise ValueError("Wrong source 3MF revision")
    lookup = {}
    verification = {}
    with zipfile.ZipFile(b.SOURCE) as z:
        settings = ET.fromstring(z.read("Metadata/model_settings.config"))
        root = ET.fromstring(z.read("3D/3dmodel.model"))
        units = root.get("unit", "millimeter")
        assert units == "millimeter"
        items = {q.get("objectid"):q.get("transform") for q in root.findall(".//{*}item")}
        for group in settings.findall("object"):
            top_id = group.get("id")
            ref = root.find(f".//{{*}}object[@id='{top_id}']")
            deltas = {}
            for part in group.findall("part"):
                if part.get("subtype") != "normal_part":
                    continue
                meta = {m.get("key"):m.get("value") for m in part.findall("metadata")}
                name = meta["name"]
                pid = part.get("id")
                c = ref.find(f".//{{*}}component[@objectid='{pid}']")
                path = next(v.lstrip("/") for k,v in c.attrib.items() if k.endswith("}path"))
                t = np.fromstring(c.get("transform"), sep=" ").reshape(4,3).T
                xml = ET.fromstring(z.read(path)).find(f".//{{*}}object[@id='{pid}']")
                vs = np.array([[float(a.get(k)) for k in ("x","y","z")] for a in xml.findall(".//{*}vertex")])
                fs = np.array([[int(a.get(k)) for k in ("v1","v2","v3")] for a in xml.findall(".//{*}triangle")])
                embedded = trimesh.Trimesh(vs @ t[:,:3].T + t[:,3], fs,process=False)
                source_path = b.FLAT / (name+".stl") if name.startswith(("front_","rear_")) else b.PARTS/(name+".stl")
                release = trimesh.load_mesh(source_path)
                transform = b.FRONT_TRANS if name.startswith("front_") else b.REAR_TRANS if name.startswith("rear_") else np.eye(4)
                release.apply_transform(transform)
                # All referenced triangles must agree in both directions,
                # including their centers so alternate vertex connections are detected.
                residual = 0.
                for left,right in [(embedded,release),(release,embedded)]:
                    for a,d in [(left.vertices,right.vertices),(left.triangles_center,right.triangles_center)]:
                        residual = max(residual,float(cKDTree(d).query(a)[0].max()))
                assert len(embedded.faces) == len(release.faces) and residual < .00003,(name,residual)
                lookup[name] = b.mesh_solid(release)
                deltas[name] = {"release":str(source_path.relative_to(b.R6).as_posix()),
                                "release_sha256":b.digest(source_path),"triangles":len(release.faces),
                                "bidirectional_vertex_and_triangle_center_max_mm":residual}
            verification[top_id] = {"plate_build_transform_3mf":items[top_id],
                                    "object":group.find("metadata[@key='name']").get("value"),
                                    "matched_parts":deltas}
    assert len(verification) == 3 and len(lookup) == 9
    return lookup,verification


def hits(solid, origin, end, axis):
    return [hit.position[axis] for hit in solid.ray_cast(origin,end)]


def main():
    manifest=json.loads((b.HERE/"placement.json").read_text())
    source,sourcecheck=source_meshes()
    solids={}
    groups={}
    files={}
    for group in b.TRANSFORMS:
        group_shapes=[]
        for part in manifest[group]["parts"]:
            path=b.HERE / part["file"]
            m=trimesh.load_mesh(path)
            assert m.is_volume and m.is_winding_consistent
            s=b.mesh_solid(m)
            solids[path.stem]=s
            group_shapes.append(s)
            components=s.decompose()
            files[path.name]={"sha256":b.digest(path),"bounds_mm":m.bounds.round(5).tolist(),
                              "signed_boundary_shells":len(components),"triangles":len(m.faces),
                              "volume_mm3":round(s.volume(),5),"watertight":bool(m.is_watertight),
                              "consistent_winding":bool(m.is_winding_consistent)}
        groups[group]=b.union(group_shapes)
    probes={}
    for name,(color_key,white_key,color,cap,xy) in WITNESSES.items():
        dye,white=solids[color_key],solids[white_key]
        rows=[]
        for x,y in xy:
            ray=((x,y,-3),(x,y,21))
            dye_hits=hits(dye,*ray,2)
            white_hits=hits(white,*ray,2)
            z0,z1=dye_hits[-2:]
            top=white_hits[-1]
            assert abs(z1-z0-.1)<.009 and abs(top-z1-cap)<.009,(name,xy,z0,z1,top)
            if name=="roofs":
                assert len(dye_hits)==2
            rows.append({"xy_mm":[x,y],"dye":color,"top_dye_interval_z_mm":[round(z0,5),round(z1,5)],
                         "white_surface_z_mm":round(top,5),"white_cap_mm":round(top-z1,5),
                         "dye_intervals_z_mm":np.round(np.array(dye_hits).reshape(-1,2),5).tolist()})
        probes[name]=rows
    side_probes={}
    for label,(dye,white,y,z) in SIDES.items():
        ray=((-100,y,z),(100,y,z))
        dye_x=hits(solids[dye],*ray,0)
        white_x=hits(solids[white],*ray,0)
        side_skin=dye_x[0]-white_x[0]
        assert .5-.0001 <= side_skin < .52
        side_probes[label]={"y_mm":y,"z_mm":z,"from":"negative X, toward solid",
                            "white_mm":round(side_skin,4),"red_backing_mm":round(dye_x[1]-dye_x[0],4)}
    # Seated thread and cuff keep all source mesh inside the head's full reach.
    inverse=np.linalg.inv(b.GRIP_TRANS)
    new_grip=groups["grip"].transform(inverse[:3,:])
    old_grip=source["handle_purple"]+source["handle_gold"]
    protected=b.clip_box(-20,-78.5,-20,20,-40,20)
    original=old_grip^protected
    revised=new_grip^protected
    added=(revised-original).volume()
    lost=(original-revised).volume()
    assert max(abs(added),abs(lost))<.002,(added,lost)
    _,old_min,_,_,old_max,_=old_grip.bounding_box()
    xmin,new_min,zmin,xmax,new_max,zmax=new_grip.bounding_box()
    assert abs((new_max-new_min)/(old_max-old_min)-.75)<1e-6
    neck_slice=old_grip.rotate((90,0,0)).slice(-76.)
    shaft_slice=new_grip.rotate((90,0,0)).slice(-160.)
    neck_bounds=np.array(neck_slice.bounds()).reshape(2,2)
    shaft_bounds=np.array(shaft_slice.bounds()).reshape(2,2)
    assert np.abs(np.diff(neck_bounds,axis=0)-np.diff(shaft_bounds,axis=0)).max()<.002
    match={}
    sources={
        "panel":(solids["panel_red"]+solids["panel_white"],source["front_background"]+b.source_rim()),
        "roofs":(solids["castle_roofs_white"]+solids["castle_roofs_blue"],source["front_light_blue"]),
        "bow":(groups["bow"],b.read_solid(b.PARTS/"bow_pink.stl",b.BOW_TRANS)),
        "rear":(groups["rear"],source["rear_background"]),
    }
    for label,(new,old) in sources.items():
        plus,minus=(new-old).volume(),(old-new).volume()
        assert max(abs(plus),abs(minus))<.085,(label,plus,minus)
        match[label]={"excess_mm3":round(plus,7),"missing_mm3":round(minus,7)}
    overlap={}
    for label,parts in [(key,[part["file"][:-4] for part in manifest[key]["parts"]]) for key in groups]:
        rows={}
        for a,d in itertools.combinations(parts,2):
            vol=(solids[a]^solids[d]).volume()
            if abs(vol)>1e-6:
                rows[a+" / "+d]=round(vol,6)
        overlap[label]=rows
    report={"units":"mm","input_plate":b.SOURCE.name,"source_3mf_sha256":b.SOURCE_HASH,
            "source_objects":sourcecheck,"exports":files,"matched_envelopes":match,
            "white_over_dye_vertical_probes":probes,"exterior_horizontal_probes":side_probes,
            "first_layer_footprint_at_print_z_0.10_mm2":{k:round(s.slice(.1).area(),3) for k,s in groups.items()},
            "signed_boolean_contact_residuals_mm3":overlap,
            "boolean_reporting":"Reported residuals are signed mesh-integral values at coincident interfaces. Negative numerical residuals do not represent a physical overlap.",
            "grip":{"old_axial_length_mm":round(old_max-old_min,5),"new_axial_length_mm":round(new_max-new_min,5),
                    "maximum_xyz_span_mm":[round(xmax-xmin,5),round(new_max-new_min,5),round(zmax-zmin,5)],
                    "source_shoulder_section_y_mm":-76.,"source_shoulder_XZ_mm":np.diff(neck_bounds,axis=0).round(5).tolist()[0],
                    "shaft_section_y_mm":-160.,"shaft_XZ_mm":np.diff(shaft_bounds,axis=0).round(5).tolist()[0],
                    "protected_cuff_above_y_mm":-78.5,"protected_excess_mm3":round(added,7),"protected_missing_mm3":round(lost,7)}}
    b.write_json(b.HERE/"validation.json",report)
    print("Verified 3 source objects,",len(files),"STLs,",sum(map(len,probes.values())),"top probes and",len(side_probes),"side probes.")
    print("Source matches",match,"\nIntersections",overlap,"\nGrip",report["grip"])


if __name__=="__main__":
    main()
