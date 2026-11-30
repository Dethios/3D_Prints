"""Validate the grip restoration, its fit with the released head, and the removable support."""
import argparse
import json
import math
import numpy as np
import trimesh

from build_rounded import HERE, PREVIOUS, PARENT, R6, STEP, CHORD, SHIFT, STATIONS, base, read_step
from build_support import meshes
from pose import matrix
from validate import layer_check, union
from validate_connected import card, contour, cuboid, intersection, mesh_at, screw, solid


def write(name, result):
    (HERE/name).write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8",newline="\n")


def chord_area(shape):
    area = 0.
    for face in shape.Faces():
        b = face.BoundingBox()
        if face.geomType() == "PLANE" and max(abs(b.zmin-CHORD),abs(b.zmax-CHORD)) < .0001:
            area += face.Area()
    return round(area,6)


def section_checks(model):
    stations = np.array(STATIONS)
    section_y = stations[:,0] + SHIFT
    measured = {}
    for y in (-302.,-289.,-200.,-112.5,-105.,-92.):
        rx = np.interp(y,section_y,stations[:,1])
        rz = np.interp(y,section_y,stations[:,2])
        samples = []
        for a in np.arange(0,360,10.):
            c,s = math.cos(math.radians(a)),math.sin(math.radians(a))
            p = model.ray_cast((25*c,y,25*s),(0,y,0))[0].position
            expected = 1 / math.sqrt((c/rx)**2 + (s/rz)**2)
            samples.append(abs(math.hypot(p[0],p[2])-expected))
        assert max(samples) < .025, (y,samples)
        measured[y] = {"nominal_x_width_mm":round(2*rx,5),"nominal_z_depth_mm":round(2*rz,5),
                       "mesh_max_radial_error_36_angles_mm":round(max(samples),6)}
    return measured


def parts():
    old = read_step(PARENT)
    new = read_step(HERE/STEP)
    assert set(new) == {"grip_pink","grip_gold"}
    data, records, delta = {}, {}, {}
    front_of_chord = base.rect(-20,20,-315,-54,CHORD,18)
    rear = base.rect(-20,20,-315,-54,-16,CHORD)
    # The complete forward screw and seating rim, and all material within
    # R7.80 of the axis throughout the cuff engagement, retain the source fit.
    interface = base.rect(-18,18,-78.80,-54.,-18,18).fuse(base.tube(7.80,-84.,-54.))
    for name, body in new.items():
        expected = 1 if name == "grip_pink" else 3
        mesh,records[name] = mesh_at(HERE/(name+".stl"))
        assert body.isValid() and len(body.Solids()) == expected == records[name]["positive_shells"]
        data[name] = solid(mesh)
        # Reimported coincident OCC lofts are ill-conditioned for a full
        # body/body subtraction. Clip both to the same analytic half-spaces.
        # Independently difference the closed release and revision meshes.
        source = old[name]
        behind = body.intersect(rear).Volume(1e-8)-source.intersect(rear).Volume(1e-8)
        above = body.intersect(front_of_chord).Volume(1e-8)-source.intersect(front_of_chord).Volume(1e-8)
        mating = body.intersect(interface).Volume(1e-8)-source.intersect(interface).Volume(1e-8)
        previous_mesh = solid(trimesh.load_mesh(PREVIOUS/(name+".stl")))
        missing = (previous_mesh-data[name]).volume()
        added = data[name]-previous_mesh
        preserved = cuboid(-20,20,-315,-54,CHORD+.00005,18)
        mesh_above = intersection(added,preserved)
        assert abs(above) < .005 and abs(mating) < .005 and abs(missing) < .005 and mesh_above < .005
        delta[name] = {"STEP_material_behind_former_chord_mm3":round(behind,6),
                       "STEP_volume_delta_ahead_of_former_chord_mm3":round(above,7),
                       "STEP_volume_delta_in_seating_guard_mm3":round(mating,7),
                       "mesh_source_minus_revised_mm3":round(missing,7),
                       "mesh_revised_minus_source_mm3":round(added.volume(),7),
                       "mesh_added_ahead_of_former_chord_mm3":round(mesh_above,7),
                       "former_chord_area_before_mm2":chord_area(old[name]),"former_chord_area_after_mm2":chord_area(body)}
        print(name,delta[name],flush=True)
    model = union(list(data.values()))
    count = len([c for c in model.decompose() if abs(c.volume()) > 1e-5])
    overlap = intersection(data["grip_pink"],data["grip_gold"])
    assert count == 1 and overlap < .001,(count,overlap)
    sections = section_checks(model)
    head = union([solid(trimesh.load_mesh(PREVIOUS/f"head_{color}.stl"))
                  for color in ("pink","gold","light_blue","white","white_scrolls")])
    old_bow = solid(trimesh.load_mesh(R6/"print_parts/bow_pink.stl"))
    report = {"units":"mm","source_STEP_sha256":base.digest(PARENT),"STEP_sha256":base.digest(HERE/STEP),
              "material_meshes":records,"exact_STEP_differences":delta,"full_grip_mesh_components":count,
              "mesh_color_overlap_mm3":round(overlap,8),"ellipse_sections_by_assembly_y_mm":sections,
              "card":card(head,data["grip_pink"]),
              "thread":screw(head,model,old_bow,old["head_pink"],new["grip_pink"])}
    write("grip_validation.json",report)


def fixture():
    mat = matrix("grip")
    local = [solid(m) for m in meshes()]
    assembled = union(local)
    model = assembled.transform(mat[:3])
    mesh, record = mesh_at(HERE/"grip_cradle.stl")
    fixture = solid(mesh)
    assert record["positive_shells"] == 1
    contacts=json.loads((HERE/"grip_cradle_contacts.json").read_text())["controlled_contacts"]
    residual = intersection(fixture,model)
    cut=fixture
    rear_contact = []
    local_frame = fixture.transform(np.linalg.inv(mat)[:3])
    for s in contacts:
        if "assembly_cut_box" in s:
            cutter = cuboid(*s["assembly_cut_box"]).transform(mat[:3])
            x,y,z=s["assembly_site_xyz_mm"]
            patch = local_frame ^ cuboid(x-.501,x+.501,y-.876,y+.876,z-.30,z+.30)
            projected = intersection(assembled,patch.translate((0,0,.01)))/.01
            rear_contact.append(round(projected,5))
        else:
            cutter = cuboid(*s["print_cut_box"])
        cut = cut - cutter
    rems = sorted(cut.decompose(),key=lambda v:-v.volume())
    offsets = np.unique(np.r_[np.linspace(0,8,81),np.arange(9,213,1)])
    peak = max(intersection(model,rems[0].translate((0,0,-d))) for d in offsets)
    guard = cuboid(-12,12,-83.,-55.,-12,12).transform(mat[:3])
    gold_overlap = intersection(fixture,local[1].transform(mat[:3]))
    print("Fixture overlap/release/gold, cap areas",residual,peak,gold_overlap,rear_contact,flush=True)
    assert residual < .002 and peak < .002 and gold_overlap < 1e-6
    assert len(rems) == len(contacts)+1 and all(1.73 < a < 1.77 for a in rear_contact),rems
    guard_vol,guard_gap = intersection(guard,fixture),guard.min_gap(fixture,20)
    assert guard_vol < 1e-7 and guard_gap > 7.
    levels = [layer_check(model,fixture,h) for h in (.16,.20)]
    assert all(not r["unanchored_fixture_starts_over_0p10_mm2"] and
               all(s["distance_to_fixture_mm"] <= .32 for s in r["layer_starts"]) for r in levels), levels
    rec = {"units":"mm","fixture_STL":record,"print_grip_bounds_xyz_mm":np.round(model.bounding_box(),5).tolist(),
           "first_layer_fixture_section_mm2_at_z0p10":round(contour(fixture.slice(.10)).area,4),
           "fixture_intersection_mm3":round(residual,8),"gold_bands_intersection_mm3":round(gold_overlap,8),
           "male_screw_seating_guard":{"intersection_mm3":round(guard_vol,7),"clearance_mm":round(guard_gap,5)},
           "rear_contact_projected_areas_by_0p01mm_inward_probe_mm2":rear_contact,
           "release_after_cutting":{"sites":len(contacts),"main_and_cut_tips":len(rems),"sampled_positions":len(offsets),
                                  "peak_intersection_mm3":round(peak,8),"direction_print_xyz":[0,0,-1]},
           "nominal_layer_checks":levels}
    write("cradle_validation.json",rec)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("task",choices=("parts","fixture"))
    if cli.parse_args().task == "parts":
        parts()
    else:
        fixture()
