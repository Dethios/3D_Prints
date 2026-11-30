"""Reopen the new assembly, verify the two-piece bond and exercise the R6 rounded grip."""
import json
import cadquery as cq
import numpy as np
import trimesh

from build_head import HERE, R6, PINK, STEP, FRONT, TRANSFORMS, base
from support_regions import model
from validate import union, contour
from validate_connected import solid, mesh_at, card, screw, intersection


def step_parts(path):
    a=cq.Assembly.load(str(path))
    return {k:n.obj.located(n.loc) for k,n in a.objects.items() if n.obj is not None}


def check():
    new = step_parts(HERE/STEP)
    original = step_parts(PINK/"pink_castle_wand.step")
    rounded = R6/"pink_rounded_grip"
    assert base.digest(rounded/"rounded_grip.step")==json.loads((rounded/"grip_validation.json").read_text())["STEP_sha256"]
    grip = step_parts(rounded/"rounded_grip.step")
    color,records = {},{}
    for name,shape in new.items():
        mesh,records[name]=mesh_at(HERE/(name+".stl"))
        assert shape.isValid() and len(shape.Solids())==records[name]["positive_shells"]
        color[name]=solid(mesh)
    assert set(new)=={*("front_"+r for r in FRONT),"rear_background"}
    f = union([color["front_"+c] for c in FRONT])
    r = color["rear_background"]
    closed = f+r
    before = union([solid(trimesh.load_mesh(PINK/f"head_{c}.stl")) for c in ("pink","gold","light_blue","white","white_scrolls")])
    counts=[len([k for k in p.decompose() if abs(k.volume())>1e-6]) for p in (f,r,closed)]
    assert counts==[1,1,1],counts
    plus,minus=(closed-before).volume(),(before-closed).volume()
    assert abs(plus)<.01 and abs(minus)<.01
    overlaps={c+" / "+d:round(intersection(color["front_"+c],color["front_"+d]),8)
              for i,c in enumerate(FRONT) for d in FRONT[i+1:]}
    baseline=json.loads((PINK/"parts_validation.json").read_text())["color_overlap_mm3"]
    for i,c in enumerate(FRONT):
        for d in FRONT[i+1:]:
            c0,d0=("pink" if v in ("background","accent") else v for v in (c,d))
            expected=max(baseline.get(f"head {c0}/{d0}",0),baseline.get(f"head {d0}/{c0}",0))
            assert overlaps[c+" / "+d] <= expected+1e-5,(c,d,expected)
    land=contour(f.slice(.901)).intersection(contour(r.slice(.899))).area
    assert 5137.2<land<5137.5
    closing=max(intersection(f.translate((0,0,z)),r) for z in np.linspace(0,12,61))
    assert closing<1e-6
    # Both exposed sculpted bow surfaces and backing above this cut belong
    # to one accent body. The crown is directly compared as a STEP solid.
    crop=base.rect(-29,29,-73,-30,8.,15.)
    old_bow=original["head_pink"].intersect(crop)
    new_bow=new["front_accent"].intersect(crop)
    bow_delta=old_bow.cut(new_bow).Volume()+new_bow.cut(old_bow).Volume()
    assert abs(bow_delta)<.001
    # Compare horizontal poses at the same 0.20 mm nominal layer sampling.
    poses={}
    for label,part,z_deck in [("front_face_up",model("front"),6.0),("rear_pocket_down",model("rear"),1.8),
                              ("rear_pocket_up",r.translate((0,0,7.0)),4.1)]:
        base_slice=contour(part.slice(.10))
        prev=contour(part.slice(z_deck-.10))
        higher=contour(part.slice(z_deck+.01))
        poses[label]={"section_at_z0p10_mm2":round(base_slice.area,4),
                      "bounds_print_xyz_mm":np.round(part.bounding_box(),5).tolist(),
                      "major_underside_height_mm":z_deck,
                      "overhang_area_beyond_previous_section_plus_0p24_mm2":round(higher.difference(prev.buffer(.24)).area,4)}
    grips=[solid(trimesh.load_mesh(rounded/("grip_"+c+".stl"))) for c in ("pink","gold")]
    source_bow=solid(trimesh.load_mesh(R6/"print_parts/bow_pink.stl"))
    structural=cq.Compound.makeCompound([new["front_background"],new["rear_background"]])
    result={"units":"mm","STEP_sha256":base.digest(HERE/STEP),"mesh_files":records,
            "physical_components_above_1e-6_mm3":{"front":counts[0],"rear":counts[1],"bonded":counts[2]},
            "flat_head_minus_angled_mm3":round(plus,7),"angled_minus_flat_head_mm3":round(minus,7),
            "front_material_overlap_mm3":overlaps,"bond_plane_assembly_z_mm":.90,"bond_area_mm2":round(land,5),
            "max_closing_intersection_mm3_61_poses":round(closing,8),"exposed_bow_STEP_symmetric_difference_mm3":round(bow_delta,7),
            "flat_pose_comparison":poses,"card":card(closed,grips[0]),
            "thread":screw(closed,union(grips),source_bow,structural,grip["grip_pink"])}
    (HERE/"validation_report.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8",newline="\n")
    print("Passed flat head, card, thread, bond and pose checks.",flush=True)


if __name__=="__main__":
    check()
