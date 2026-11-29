"""Check the two complete pieces, their retained fit and the physical cradle paths."""
import argparse
import json
import cadquery as cq
import manifold3d as md
import numpy as np
import trimesh
from shapely.geometry import Polygon

from pose import HERE, NAMES, assembled_meshes, matrix
from build_parts import R6, STEP_NAME, base, released_assembly
from validate_connected import card, screw, contour, mesh_at, solid, cuboid, intersection


def union(solids):
    return md.Manifold.batch_boolean(solids, md.OpType.Add)


def groups(region):
    return list(region.geoms) if region.geom_type == "MultiPolygon" else [region]


def functional():
    released = released_assembly()
    all_parts = cq.Assembly.load(str(HERE / STEP_NAME))
    exact = {n: item.obj.located(item.loc) for n,item in all_parts.objects.items() if item.obj is not None}
    assert all(x.isValid() for x in exact.values())
    meshes, records = {}, {}
    for piece in NAMES:
        for color in NAMES[piece]:
            name = f"{piece}_{color}"
            mesh, records[name] = mesh_at(HERE / (name + ".stl"))
            meshes[name] = solid(mesh)
            assert records[name]["positive_shells"] == len(exact[name].Solids())
    assert set(exact) == set(meshes)
    merged = {k:union([meshes[k+"_"+v] for v in cs]) for k,cs in NAMES.items()}
    connections = {k:len([v for v in model.decompose() if abs(v.volume())>1e-6]) for k,model in merged.items()}
    assert connections == {"head":1,"grip":1}
    overlap = {}
    for k,cs in NAMES.items():
        for i,c in enumerate(cs):
            for other in cs[i+1:]:
                v = intersection(meshes[k+"_"+c], meshes[k+"_"+other])
                assert v < .005, (k,c,other,v)
                overlap[f"{k} {c}/{other}"] = round(v,7)
    old = {name:solid(trimesh.load_mesh(R6 / "print_parts" / (name+".stl"))) for name in
           ("head_purple","head_cream","head_gold","head_blue","bow_pink","rear_purple","frame_purple")}
    old_head = union(list(old.values()))
    removed = old_head - merged["head"]
    added = merged["head"] - old_head
    # All intentional extra material belongs behind the prior bow, between
    # the fixed face and bow backing. The accessible surfaces retain R6 shape.
    concealed = cuboid(-28,28,-48,-30,2.88,7.95)
    visible = (added - concealed).volume()
    # The released curved bow is re-tessellated when the structural B-rep
    # is fused. Test the exact B-rep above the concealed joint separately
    # and isolate any mesh differences outside its sculpted surface.
    bow_skin = cuboid(-29,29,-73,-30,8.0,15.0)
    elsewhere = ((added-concealed)-bow_skin).volume() + (removed-bow_skin).volume()
    bow_halfspace = base.rect(-29,29,-73,-30,8.,15.)
    old_top = released["bow_pink"].intersect(bow_halfspace)
    new_top = exact["head_pink"].intersect(bow_halfspace)
    removed_step = old_top.cut(new_top).Volume()
    added_step = new_top.cut(old_top).Volume()
    print("New vs R6", added.volume(), removed.volume(), visible, "non-bow mesh", elsewhere,
          "exposed bow exact STEP", removed_step, added_step, flush=True)
    assert elsewhere < .012 and max(abs(removed_step),abs(added_step)) < .001
    return {"units":"mm","STEP_sha256":base.digest(HERE / STEP_NAME),"STLs":records,
            "connected_components_greater_than_1e-6_mm3":connections, "color_overlap_mm3":overlap,
            "revised_minus_source_mesh_mm3":round(added.volume(),6), "source_minus_revised_mm3":round(removed.volume(),6),
            "added_outside_concealed_bow_region_mm3":round(visible,6),
            "mesh_difference_outside_join_and_curved_bow_mm3":round(elsewhere,7),
            "exposed_bow_exact_STEP_symmetric_difference_mm3":round(abs(added_step)+abs(removed_step),7),
            "card":card(merged["head"],meshes["grip_pink"]),
            "thread":screw(merged["head"],merged["grip"],old["bow_pink"],exact["head_pink"],released["handle_purple"])}


def layer_check(model, fixture, step):
    prior, prev_fixture = Polygon(), Polygon()
    fixture_history = []
    starts, loose_fixture = [], []
    z = .10
    i = 0
    while z <= model.bounding_box()[5]:
        now = contour(model.slice(z))
        cure = contour(fixture.slice(z))
        if i:
            support = prev_fixture
            for p in fixture_history:
                support = support.union(p)
            for p in groups(now):
                if p.area>.03 and (prior.is_empty or p.distance(prior)>.30):
                    starts.append({"z_mm":round(z,3),"area_mm2":round(p.area,6),
                                   "bounds_xy_mm":np.round(p.bounds,3).tolist(),
                                   "fixture_overlap_mm2":round(p.intersection(support).area,6),
                                   "distance_to_fixture_mm":round(p.distance(support),5) if not support.is_empty else None})
            for p in groups(cure):
                if p.area>.10 and p.distance(prev_fixture.union(prior))>.32:
                    loose_fixture.append({"z_mm":round(z,3),"area_mm2":round(p.area,5),"xy_bounds":np.round(p.bounds,3).tolist()})
        prior,prev_fixture = now,cure
        fixture_history=(fixture_history+[cure])[-3:]
        i+=1
        z = .2 + (i-.5)*step
    return {"nominal_step_mm":step,"layer_starts":starts,"unanchored_fixture_starts_over_0p10_mm2":loose_fixture}


def check_cradle(kind):
    mat = matrix(kind)[:3,:]
    local = [solid(m) for m in assembled_meshes(kind)]
    model = union(local).transform(mat)
    fixture_mesh, record = mesh_at(HERE / (kind + "_cradle.stl"))
    fixture = solid(fixture_mesh)
    assert record["positive_shells"] == 1
    contacts = json.loads((HERE/(kind+"_cradle_contacts.json")).read_text())
    residual = intersection(model,fixture)
    print(kind,"fixture interference",residual,flush=True)
    cut = fixture
    for site in contacts["controlled_contacts"]:
        if "print_cut_box" in site:
            cutter = cuboid(*site["print_cut_box"])
        else:
            cutter = cuboid(*site["assembly_cut_box"]).transform(mat)
        cut = cut - cutter
    remnants = sorted(cut.decompose(), key=lambda c:-c.volume())
    main = remnants[0]
    overlaps = [(float(d),intersection(model, main.translate((0,0,-d)))) for d in
                np.unique(np.concatenate((np.linspace(0,8,81), np.arange(9,213,1))))]
    worst = max(overlaps,key=lambda r:r[1])
    art_overlap = {n:round(intersection(fixture,p.transform(mat)),7) for n,p in zip(NAMES[kind],local)}
    print(kind,"withdrawal worst",worst, "remnants",len(remnants),"art overlap",art_overlap,flush=True)
    guards={}
    if kind == "head":
        guards["card_swept_access"] = cuboid(-27.5,27.5,-169,27.9,-.9,.9)
        # Full thread radius and length through the exposed female socket.
        guards["female_bore_R6p25"] = md.Manifold.cylinder(22.,6.25,6.25,160).rotate((-90,0,0)).translate((0,-79.82,0))
    else:
        guards["male_screw_and_seating"] = cuboid(-12,12,-83.0,-55,-12,12)
    guard_results = {n:{"intersection_mm3":round(intersection(g.transform(mat),fixture),7),
                       "gap_mm":round(g.transform(mat).min_gap(fixture,30),5)} for n,g in guards.items()}
    print(kind,"keepouts",guard_results,flush=True)
    layers = [layer_check(model,fixture,h) for h in (.16,.20)]
    print(kind,"layer checks",json.dumps(layers),flush=True)
    rec={"fixture_STL":record,"static_fixture_intersection_mm3":round(residual,7),
         "by_color_mm3":art_overlap, "guard_intersections_and_clearances":guard_results,
         "main_fixture_extraction_after_cuts":{"samples":len(overlaps),"direction_print":[0,0,-1],
             "max_intersection_mm3":round(worst[1],7),"small_cut_tips_trimmed_flush":len(remnants)-1},
         "first_layer_geometric_section_z0p1_mm2":round(contour(fixture.slice(.10)).area,4), "nominal_layers":layers}
    (HERE/(kind+"_cradle_validation.json")).write_text(json.dumps(rec,indent=2)+"\n", encoding="utf-8", newline="\n")
    assert residual < .002 and worst[1] < .002, (residual,worst)
    assert max(v["intersection_mm3"] for v in guard_results.values()) < 1e-6, guard_results
    assert all(not a["unanchored_fixture_starts_over_0p10_mm2"] for a in layers), layers
    assert all(r["distance_to_fixture_mm"] is not None and r["distance_to_fixture_mm"] <= .32
               for a in layers for r in a["layer_starts"]), layers
    return rec


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("task",choices=("parts","head","grip"))
    task = cli.parse_args().task
    if task == "parts":
        result = functional()
        (HERE/"parts_validation.json").write_text(json.dumps(result,indent=2)+"\n", encoding="utf-8", newline="\n")
    else:
        check_cradle(task)
