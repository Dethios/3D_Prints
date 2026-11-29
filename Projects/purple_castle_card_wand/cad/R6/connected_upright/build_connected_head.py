"""Join the three released R6 core bodies. Keep the source assembly registration."""
import argparse
from pathlib import Path
import sys

import cadquery as cq

HERE = Path(__file__).resolve().parent
R6 = HERE.parent
sys.path.insert(0, str(R6))
from build_r6 import base

SOURCE = R6 / "purple_castle_card_wand_R6.step"
SOURCE_HASH = "a82407cd00a1db9faeb40fd8c2b01c9a81352e0b157cbc0662e062f34d2f612b"
CORE = "connected_head_purple"
CORE_PARTS = ("head_purple", "frame_purple", "rear_purple")
DECOR = ("head_gold", "head_cream", "head_blue")
STEP = "connected_head.step"


def released_assembly():
    if base.digest(SOURCE) != SOURCE_HASH:
        raise ValueError("The R6 STEP differs from the released source revision")
    assembly = cq.Assembly.load(str(SOURCE))
    return {name: item.obj.located(item.loc) for name, item in assembly.objects.items()
            if item.obj is not None}


def build(out):
    parts = released_assembly()
    pieces = [parts[name] for name in CORE_PARTS]
    joined = pieces[0].fuse(*pieces[1:]).clean()
    assert joined.isValid() and len(joined.Solids()) == 1
    # OCC's default integration tolerance varies near trimmed helices.
    source_volume = sum(piece.Volume(1e-8) for piece in pieces)
    difference = joined.Volume(1e-8) - source_volume
    assert abs(difference) < source_volume * 1e-6, difference
    out.mkdir(parents=True, exist_ok=True)
    mesh = base.save_stl(joined, out / (CORE + ".stl"))
    assert mesh.is_volume and len(mesh.split(only_watertight=False)) == 1
    print(f"Exported one connected core, {joined.Volume(1e-8):.6f} mm3", flush=True)
    group = cq.Assembly(name="R6_connected_head")
    group.add(joined, name=CORE, color=cq.Color(base.COLORS["purple"]))
    for name in DECOR:
        group.add(parts[name], name=name, color=cq.Color(base.COLORS[name.split("_")[1]]))
    group.save(str(out / STEP))
    print("Wrote registered STEP with three original decorative color groups.", flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", type=Path, default=HERE)
    build(cli.parse_args().out)
