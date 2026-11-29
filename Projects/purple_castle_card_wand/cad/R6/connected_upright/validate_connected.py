"""Reopen the connected R6 B-rep and print meshes and test their functional paths."""
import json
import cadquery as cq
import manifold3d as md
import numpy as np
from shapely.geometry import Polygon
import trimesh

from build_connected_head import HERE, R6, CORE, CORE_PARTS, DECOR, STEP, base, released_assembly
from build_connected_cradle import NAME, front
from validate_r6 import rounded_gauge
from validate_wand import cuboid, intersection, solid


def mesh_at(path):
    mesh = trimesh.load_mesh(path)
    shells = mesh.split(only_watertight=False)
    assert mesh.is_winding_consistent and all(m.is_volume for m in shells), path
    return mesh, {"sha256": base.digest(path), "watertight": bool(mesh.is_watertight),
                  "consistent_winding": bool(mesh.is_winding_consistent), "positive_shells": len(shells),
                  "bounds_mm": mesh.bounds.round(5).tolist(), "volume_mm3": round(mesh.volume, 6)}


def card(core, grip):
    clear = {}
    blocked = {}
    for thickness in (.76, 1.20):
        swept = rounded_gauge(-26.99, -169, 26.99, 27.85, 3.18, thickness)
        clear[str(thickness)] = max(intersection(core, swept.translate((x, 0, z)))
                                    for x in (-.40, 0, .40) for z in (-.29, 0, .29))
        seated = rounded_gauge(-26.99, -57.75, 26.99, 27.85, 3.18, thickness)
        below = {d: intersection(grip, seated.translate((0, -d, 0))) for d in (0, .59, .70)}
        above = {d: intersection(core, seated.translate((0, d, 0))) for d in (0, .04, .15)}
        assert below[.59] < 1e-5 and below[.70] > .05 and above[.04] < 1e-5 and above[.15] > .01
        assert clear[str(thickness)] < 1e-5
        blocked[str(thickness)] = {"at_installed_grip_mm3_by_withdrawal_mm": below,
                                   "at_upper_stop_mm3_by_insertion_mm": above}
    gate = cuboid(-1.5, 1.5, -59.04, -58.88, -.9, .9)
    coverage = intersection(gate, grip) / gate.volume()
    assert coverage > .999999
    return {"slot_width_depth_mm": [55., 1.80], "card_width_height_mm": [53.98, 85.60],
            "max_continuous_loading_overlap_mm3_for_nine_offsets_by_thickness_mm": clear,
            "seated_card_retention": blocked, "gate_fraction_filled": round(coverage, 7)}


def screw(core, grip_mesh, bow, joint, grip_step):
    region = cuboid(-21, 21, -104, -54, -20, 20)
    grip = grip_mesh ^ region
    neck, bow = core ^ region, bow ^ region
    sampled = []
    for angle in range(0, 2521, 15):
        moved = grip.rotate((0, -angle, 0)).translate((0, -3 * angle / 360, 0))
        sampled.append([intersection(neck, moved), intersection(bow, moved), moved.min_gap(bow, 12)])
    worst = np.max(sampled, axis=0).tolist()
    assert worst[0] < .06 and worst[1] < 1e-5
    # Intersect only with the part of the rigid grip near the neck at seated
    # pose; all of the excluded grip travels monotonically farther away.
    mask = base.rect(-12, 12, -84, -54, -12, 12)
    grip = grip_step.intersect(mask)
    neck_step = joint.intersect(mask)
    exact = {}
    for angle in (0, 75, 180, 450, 1080, 2160, 2520):
        moved = grip.rotate((0, 0, 0), (0, 1, 0), -angle).translate((0, -3*angle/360, 0))
        volume = neck_step.intersect(moved).Volume()
        assert abs(volume) < 1e-5, (angle, volume)
        exact[angle] = round(volume, 8)
    return {"pitch_mm": 3, "withdrawal_mm": 21, "mesh_poses": len(sampled),
            "max_mesh_interference_mm3": round(worst[0], 6),
            "minimum_rotating_bow_gap_mm": round(min(s[2] for s in sampled), 5),
            "seven_exact_STEP_intersections_mm3_by_angle": exact}


def contour(section):
    polygon = Polygon()
    for ring in section.to_polygons():
        polygon = polygon.symmetric_difference(Polygon(ring))
    return polygon


def fixture(fixed, cradle, layout):
    print_fixed = fixed.rotate((90, 0, 0)).translate((0, 0, front.ELEV))
    static = intersection(print_fixed, cradle)
    assert static < 1e-5, static
    keepouts = {}
    for name, (low, high) in layout["exclude_automatic_support_print_xyz_mm"].items():
        mask = cuboid(low[0], high[0], low[1], high[1], low[2], high[2])
        keepouts[name] = {"intersection_mm3": intersection(cradle, mask),
                          "closest_gap_mm": round(cradle.min_gap(mask, 10), 4)}
        assert keepouts[name]["intersection_mm3"] < 1e-6 and keepouts[name]["closest_gap_mm"] >= .29
    bow_mount = print_fixed ^ cuboid(-30,30,-8.,-6.885,19.,51.)
    bow_gap = cradle.min_gap(bow_mount, 10)
    assert bow_gap > .80
    trimmed = cradle
    ties = [s for s in layout["contacts"] if s["kind"].startswith("cuttable")]
    assert len(ties) == 6
    for tie in ties:
        x, z = tie["x"], tie["z"]
        inside, outside = sorted([x - .35*np.sign(x), x + np.sign(x)])
        trimmed = trimmed - cuboid(inside, outside, -2.52, -1.58, z-.90, z+.60)
    assert len(trimmed.decompose()) == 1
    # Translation is relative to the cooled head after lifting both off the bed.
    collisions = [intersection(print_fixed, trimmed.translate((0, -d, -d/4)))
                  for d in np.linspace(0, 28, 281)]
    print("Peak extraction overlap", max(collisions), flush=True)
    assert max(collisions) < 1e-5, max(collisions)
    # First wing appears at 17.691 mm. Probe the actual underside and the
    # projected cradle tops at a depth that includes the 0.20 mm release gap.
    wings = {}
    for z in (17.70, 17.74, 17.78, 17.82):
        head = contour(print_fixed.slice(z))
        support = contour(cradle.slice(17.45))
        rows = []
        for p in head.geoms if head.geom_type == "MultiPolygon" else [head]:
            if abs(p.centroid.x) > 32:
                rows.append({"area_mm2": round(p.area, 5), "bounds_xy_mm": np.round(p.bounds, 3).tolist(),
                             "supported_mm2": round(p.intersection(support).area, 5)})
        assert len(rows) == 2 and min(r["supported_mm2"]/r["area_mm2"] for r in rows) > .70, rows
        wings[str(z)] = rows
    return {"static_model_intersection_mm3": round(static, 8), "keepouts": keepouts,
            "bow_land_gap_mm": round(bow_gap, 5), "bed_head_section_mm2_z0p10": round(contour(print_fixed.slice(.1)).area, 3),
            "bed_fixture_section_mm2_z0p10": round(contour(cradle.slice(.1)).area, 3),
            "post_trim_extraction": {"cut_sites": len(ties), "trimmed_solids": 1, "sampled_poses": len(collisions),
                                     "final_offset_mm": [0,-28,-7], "max_intersection_mm3": round(max(collisions), 8)},
            "wing_start_area_and_overlap_with_cradle_at_z17p45": wings}


def run():
    src = released_assembly()
    group = cq.Assembly.load(str(HERE / STEP))
    parts = {key: n.obj.located(n.loc) for key, n in group.objects.items() if n.obj is not None}
    assert set(parts) == {CORE, *DECOR}
    assert len(parts[CORE].Solids()) == 1
    counts = {}
    for name, part in parts.items():
        assert part.isValid()
        counts[name] = len(part.Solids())
        if name in DECOR:
            assert counts[name] == len(src[name].Solids())
            assert abs(part.Volume(1e-8) - src[name].Volume(1e-8)) < .001
    core_mesh, core_record = mesh_at(HERE / (CORE + ".stl"))
    core = solid(core_mesh)
    assert core_record["positive_shells"] == 1
    released = {}
    frozen = json.loads((R6 / "validation_report.json").read_text())["mesh_files"]
    for name in (*CORE_PARTS, *DECOR, "handle_purple", "handle_gold", "bow_pink"):
        mesh, rec = mesh_at(R6 / "print_parts" / (name + ".stl"))
        assert rec["sha256"] == frozen[name]["sha256"]
        released[name] = solid(mesh)
    old_core = md.Manifold.batch_boolean([released[n] for n in CORE_PARTS], md.OpType.Add)
    delta = {"released_minus_new_mm3": round((old_core - core).volume(), 7),
             "new_minus_released_mm3": round((core - old_core).volume(), 7)}
    print("Mesh shape difference", delta, flush=True)
    assert max(delta.values()) < .01, delta
    color_overlap = {n: round(intersection(core, released[n]), 7) for n in DECOR}
    assert max(color_overlap.values()) < .005, color_overlap
    merged_head = md.Manifold.batch_boolean([core, *(released[n] for n in DECOR)], md.OpType.Add)
    significant = [s for s in merged_head.decompose() if abs(s.volume()) > 1e-7]
    assert len(significant) == 1 and significant[0].volume() > 0
    max_color_gap = {name: max(s.min_gap(core, 10) for s in released[name].decompose()) for name in DECOR}
    assert max(max_color_gap.values()) < 1e-6
    cradle_mesh, cradle_record = mesh_at(HERE / (NAME + ".stl"))
    cradle_step = cq.importers.importStep(str(HERE / (NAME + ".step"))).val()
    assert cradle_record["positive_shells"] == 1 and cradle_step.isValid() and len(cradle_step.Solids()) == 1
    report = {"units": "mm", "exact_reloaded_head_STEP_solids": counts,
              "released_core_exact_volume_sum_mm3": round(sum(src[n].Volume(1e-8) for n in CORE_PARTS), 6),
              "fused_core_reloaded_STEP_volume_mm3": round(parts[CORE].Volume(1e-8), 6),
              "reloaded_cradle_STEP_solids": 1, "core_STL": core_record, "cradle_STL": cradle_record,
              "head_STEP_sha256": base.digest(HERE / STEP), "cradle_STEP_sha256": base.digest(HERE / (NAME + ".step")),
              "mesh_core_boolean_differences_to_source_union": delta, "mesh_overlap_with_decoration_mm3": color_overlap,
              "combined_head_components_above_1e-7_mm3": len(significant),
              "largest_color_island_to_core_gap_mm": max_color_gap,
              "card": card(core, released["handle_purple"]),
              "fixture": fixture(merged_head, solid(cradle_mesh), json.loads((HERE / "cradle_layout.json").read_text())),
              "screw": screw(core, released["handle_purple"] + released["handle_gold"], released["bow_pink"],
                             parts[CORE], src["handle_purple"])}
    (HERE / "validation_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
    print("Connected head, fixture, loading and grip checks passed.", flush=True)


if __name__ == "__main__":
    run()
