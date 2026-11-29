"""Make the two pink R6 pieces from exact, registered released solids."""
import json
from pathlib import Path
import shutil
import sys

import cadquery as cq
import numpy as np
import trimesh
from shapely.geometry import box, shape

HERE = Path(__file__).resolve().parent
R6 = HERE.parent
sys.path.insert(0, str(R6 / "connected_upright"))
from build_connected_head import CORE, STEP, base, released_assembly
from build_r6 import BOW_BASE, FACE, inputs, pads_and_ribs, regions

PALETTE = {"pink": "#f393c3", "gold": "#f2bb55", "white": "#fffef9", "light_blue": "#add8ee"}
FEATURE_COLOR = {
    "rim-outer": "pink", "left-scroll": "white", "right-scroll": "white",
    "high-flag": "gold", "left-flag": "gold", "right-flag": "gold", "mickey": "gold",
    "left-star": "white", "right-star": "white", "keep": "white", "gatehouse": "white",
    "left-tower": "white", "right-tower": "white", "left-cornice": "white",
    "right-cornice": "white", "high-cornice": "white", "high-roof": "light_blue",
    "left-roof": "light_blue", "right-roof": "light_blue"}
STEP_NAME = "pink_castle_wand.step"


def feature_solids(source, packet):
    # A pick pierces each actual released solid within its labeled exposed
    # artwork footprint, below the lowest relief crown and above the carrier.
    solids = {name: source["head_" + name].Solids() for name in ("gold", "cream", "blue")}
    labels = {name: [set() for _ in lst] for name, lst in solids.items()}
    for f, visible in regions(packet, "head"):
        if f["id"] not in FEATURE_COLOR:
            continue
        for polygon in base.polygons(visible):
            pt = polygon.representative_point()
            pick = cq.Vector(pt.x, pt.y, FACE + .12)
            found = [i for i, body in enumerate(solids[f["color"]]) if body.isInside(pick, 1e-5)]
            if len(found) != 1:
                raise ValueError((f["id"], polygon.area, pick, found))
            labels[f["color"]][found[0]].add(f["id"])
    groups = {c: [] for c in (*PALETTE, "white_scrolls")}
    mesh_groups = {c: [] for c in groups}
    provenance = {}
    for old, bodies in solids.items():
        released = trimesh.load_mesh(R6 / "print_parts" / ("head_" + old + ".stl")).split()
        unmatched = list(released)
        for body, ids in zip(bodies, labels[old], strict=True):
            targets = {FEATURE_COLOR[name] for name in ids}
            assert len(targets) == 1, (old, ids)
            color = targets.pop()
            if ids <= {"left-scroll", "right-scroll"}:
                color = "white_scrolls"
            groups[color].append(body)
            # Match the released mesh by its six box limits. Curved surfaces
            # can tessellate differently after STEP round trips; retaining the
            # source triangles keeps the tower seams exactly as validated.
            bb = body.BoundingBox()
            bounds = np.array([[bb.xmin, bb.ymin, bb.zmin], [bb.xmax, bb.ymax, bb.zmax]])
            errors = [np.max(np.abs(m.bounds - bounds)) for m in unmatched]
            i = int(np.argmin(errors))
            assert errors[i] < .10, (old, ids, errors[i])
            mesh_groups[color].append(unmatched.pop(i))
            provenance.setdefault(color, []).append(sorted(ids))
        assert not unmatched
    return groups, mesh_groups, provenance


def build():
    packet, _ = inputs()
    source = released_assembly()
    connected_file = R6 / "connected_upright" / STEP
    prior = json.loads((connected_file.parent / "validation_report.json").read_text())
    assert base.digest(connected_file) == prior["head_STEP_sha256"]
    connected = cq.Assembly.load(str(connected_file)).objects[CORE].obj
    grouped, mesh_groups, provenance = feature_solids(source, packet)
    _, ribs = pads_and_ribs(packet)
    # Fill both obsolete registration slots entirely inside the original bow
    # backing and lands, including the same 0.20 mm side / 0.23 mm top gaps.
    keys = [base.prism(rib.buffer(.26), BOW_BASE-.10, BOW_BASE+1.02) for rib in ribs]
    # Three concealed webs carry the first printed arcs of the bow loops and
    # knot. Their leading lips meet the back of the exact bow outline.
    # The faces beneath these sites are all pink on the final head.
    bow = base.clean2(shape(packet["footprints"]["bow"]["geometry"]))
    webs = [base.prism(bow.intersection(box(x-w, low, x+w, high)), FACE-.08, BOW_BASE+.12)
            for x, w, low, high in [(-20, 3.25, -40.0, -30.0), (20, 3.25, -40.0, -30.0),
                                    (0, 3.75, -46.0, -37.0)]]
    pink = connected.fuse(source["bow_pink"], *keys, *webs, *grouped["pink"]).clean()
    assert pink.isValid() and len(pink.Solids()) == 1
    parts = {"head_pink": pink,
             "head_gold": cq.Compound.makeCompound(grouped["gold"]),
             "head_white": cq.Compound.makeCompound(grouped["white"]),
             "head_white_scrolls": cq.Compound.makeCompound(grouped["white_scrolls"]),
             "head_light_blue": source["head_blue"],
             "grip_pink": source["handle_purple"], "grip_gold": source["handle_gold"]}
    direct = {"head_light_blue":"head_blue", "grip_pink":"handle_purple", "grip_gold":"handle_gold"}
    source_meshes = json.loads((R6 / "validation_report.json").read_text())["mesh_files"]
    assembly = cq.Assembly(name="pink_R6_two_piece_wand")
    for name, body in parts.items():
        path = HERE / (name + ".stl")
        if name in direct:
            old = direct[name]
            src = R6 / "print_parts" / (old + ".stl")
            assert base.digest(src) == source_meshes[old]["sha256"]
            shutil.copyfile(src, path)
            mesh = trimesh.load_mesh(path)
        elif name in ("head_white", "head_white_scrolls", "head_gold"):
            trimesh.util.concatenate(mesh_groups[name.split("_", 1)[1]]).export(path)
            mesh = trimesh.load_mesh(path)
        else:
            mesh = base.save_stl(body, path)
        assert body.isValid() and mesh.is_volume, name
        assert len(body.Solids()) == len(mesh.split(only_watertight=False)), name
        color = name.split("_", 1)[1]
        assembly.add(body, name=name, color=cq.Color(PALETTE["white" if color == "white_scrolls" else color]))
        print(name, len(body.Solids()), mesh.volume, flush=True)
    (HERE / "feature_colors.json").write_text(json.dumps({
        "palette_sRGB": PALETTE, "STEP_solid_feature_groups_from_R6_artwork": provenance,
        "head_pink_integrals": ["front", "rear", "frame", "inner-lip", "bow with both locator sockets filled",
                                "three concealed bow webs", "rim-outer"],
        "grip_pink": "R6 handle_purple", "grip_gold": "R6 handle_gold (three bands)"
    }, indent=2) + "\n", encoding="utf-8", newline="\n")
    assembly.save(str(HERE / STEP_NAME))


if __name__ == "__main__":
    build()
