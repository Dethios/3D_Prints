"""Build flat-print support enforcers in print coordinates and audit removal space."""
import json
import numpy as np
import trimesh
from shapely import affinity
from shapely.geometry import box,Polygon
from shapely.ops import unary_union

from build_head import HERE, FRONT, TRANSFORMS, base
from validate import union, contour, groups
from validate_connected import solid, cuboid, intersection


def model(piece):
    names = FRONT if piece=="front" else ("background",)
    full = union([solid(trimesh.load_mesh(HERE/f"{piece}_{n}.stl")) for n in names])
    return full.transform(np.array(TRANSFORMS[piece],dtype=float)[:3])


def regions():
    front,rear = model("front"),model("rear")
    # Only permit front supports where a straight line from the bed to the
    # underside of the bow is clear of every lower model feature. Erode the
    # available perimeter slightly to preserve clearance in the final paths.
    lower = front ^ cuboid(-70,70,-82,65,-.1,5.98)
    bow = contour(front.slice(6.025)).intersection(box(-29,-73,29,-31))
    tail = bow.difference(contour(lower.project()).buffer(.35))
    # Rear frame is vertical to +1.80. The entire frame footprint excludes
    # support; the shelf above exposes a broad open face after lifting.
    frame = contour(rear.slice(.90))
    shelf = contour(rear.slice(1.82))
    tray = shelf.difference(frame.buffer(.35))
    return [(front,"front_bow_tails",tail,6.0), (rear,"rear_open_floor",tray,1.8)]


def tail_exit_shadow(obstacles):
    """Exact planar extrusion in +Y; its complement can be pulled toward -Y."""
    depth=145.
    swept=[obstacles,affinity.translate(obstacles,yoff=depth)]
    for p in groups(obstacles):
        for ring in [p.exterior,*p.interiors]:
            xy=np.asarray(ring.coords)
            for a,b in zip(xy,xy[1:]):
                if abs(b[0]-a[0])>1e-7:
                    swept.append(Polygon([a,b,b+(0,depth),a+(0,depth)]))
    return unary_union(swept)


def transition_enforcer(front,tail):
    # The carrier and outer rim both provide a place to start a short internal
    # support below the tails. Keep only material with an open straight pull
    # toward the grip rather than sending support into the central bow void.
    bow=contour(front.slice(6.025)).intersection(box(-29,-73,29,-31)).buffer(-.12)
    pieces=[]
    areas=[]
    for floor in (2.0,3.8):
        blocked=contour((front ^ cuboid(-68,68,-82,65,floor+.18,5.86)).project()).buffer(.25)
        possible=bow.intersection(contour(front.slice(floor-.015))).difference(tail)
        safe=possible.difference(tail_exit_shadow(blocked))
        footprint=base.clean2(unary_union([p for p in groups(safe) if p.area>1.0]))
        pieces.append(base.prism(footprint,floor-.08,6.32))
        candidate=base.prism(footprint,floor+.20,5.80)
        v,f=candidate.tessellate(.02)
        envelope=solid(trimesh.Trimesh([p.toTuple() for p in v],f,process=True))
        peak=max(intersection(front,envelope.translate((0,-d,0))) for d in np.linspace(0,100,101))
        assert peak<1e-5,peak
        areas.append({"print_floor_z_mm":floor,"area_mm2":round(footprint.area,4),
                      "print_xy_bounds":np.round(footprint.bounds,3).tolist(),
                      "tested_y_pull_mm":100,"sampled_poses":101,"peak_head_intersection_mm3":round(peak,8)})
    filename="front_bow_transition_enforcer.stl"
    assert base.save_stl(base.combine(pieces),HERE/filename).is_volume
    return {"type":"support_enforcer","filename":filename,"enforcer_top_z_mm":6.32,"regions":areas,
            "use":"Enable support on model. Pull these hidden supports toward the grip end through the open tail exits."}


def build():
    record = {"units":"mm","coordinates":"print, prior to bed XY placement",
              "use":"Import the named enforcers and blockers as Orca support modifiers. Translate them together with the corresponding part."}
    defined=regions()
    for part,name,area,roof in defined:
        # Tiny polygons near a mesh seam cannot carry a 0.4 mm support path.
        polys = [p for p in groups(area) if p.area>.25]
        footprint = base.clean2(unary_union(polys))
        # The native slicer samples the first layer above the underside.
        # Penetrate two 0.16 mm layers so manual enforcers reliably touch it.
        enforcer = base.prism(footprint,0,roof+.32)
        mesh = base.save_stl(enforcer,HERE/(name+"_enforcer.stl"))
        assert mesh.is_volume
        # Worst-case material fills the entire permitted footprint to one
        # nominal 0.20 mm contact gap. Real sparse support uses less material.
        envelope = solid(mesh) ^ cuboid(-70,70,-82,65,-.01,roof-.20)
        peak = max(intersection(part,envelope.translate((0,0,-d))) for d in np.linspace(0,roof+1,81))
        assert peak < 1e-5, (name,peak)
        record[name] = {"type":"support_enforcer","filename":name+"_enforcer.stl",
                        "area_mm2":round(footprint.area,4),"bounds_xy_mm":np.round(footprint.bounds,4).tolist(),
                        "model_underside_z_mm":roof,"enforcer_top_z_mm":round(roof+.32,3),"tested_support_top_z_mm":roof-.20,
                        "vertical_release_poses":81,"peak_model_overlap_during_downward_release_mm3":round(peak,8)}
    record["front_bow_transition"]=transition_enforcer(defined[0][0],defined[0][2])
    record["thread_blockers"]={
        "front":{"print_xyz_bounds":[[-8.5,-79,0],[8.5,-57,6.0]],
                 "purpose":"Keep support off the female threads. The internal crown has up to 1.48 mm lateral reach."},
        "rear":{"print_xyz_bounds":[[-8.5,-79,1.86],[8.5,-57,8.0]],
                "purpose":"Permit support below the split cheeks only. Keep support above the split plane out of the female thread."}}
    layout=json.loads((HERE/"placement.json").read_text())
    for plate,info in record["thread_blockers"].items():
        lo,hi=info["print_xyz_bounds"]
        block=base.rect(lo[0],hi[0],lo[1],hi[1],lo[2],hi[2])
        filename=plate+"_thread_blocker.stl"
        assert base.save_stl(block,HERE/filename).is_volume
        info["filename"]=filename
        enforcer=record["front_bow_tails" if plate=="front" else "rear_open_floor"]
        layout[plate]["modifiers"]=[
            {"file":enforcer["filename"],"type":"support_enforcer","already_in_print_coordinates":True},
            {"file":filename,"type":"support_blocker","already_in_print_coordinates":True}]
        if plate=="front":
            layout[plate]["modifiers"].append({"file":record["front_bow_transition"]["filename"],
                                               "type":"support_enforcer","already_in_print_coordinates":True})
    (HERE/"placement.json").write_text(json.dumps(layout,indent=2)+"\n",encoding="utf-8",newline="\n")
    (HERE/"support_regions.json").write_text(json.dumps(record,indent=2)+"\n",encoding="utf-8",newline="\n")


if __name__=="__main__":
    build()
