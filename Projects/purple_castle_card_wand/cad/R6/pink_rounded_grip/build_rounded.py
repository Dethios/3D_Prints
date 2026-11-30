"""Restore the original ruled elliptic rear of the registered R6 grip."""
import json
from pathlib import Path
import sys

import cadquery as cq

HERE = Path(__file__).resolve().parent
R6 = HERE.parent
PREVIOUS = R6 / "pink_angled"
sys.path.insert(0, str(PREVIOUS))
from build_parts import base, PALETTE
from build_r6 import SHIFT
from pose import matrix

PARENT = PREVIOUS / "pink_castle_wand.step"
STEP = "rounded_grip.step"
CHORD = -7.80
# R2 handle() source (axial Y, X radius, Z radius), before the R6 Y shift.
STATIONS = [
    (-302.57,.85,.85),(-302,3.7,2.6),(-300.3,6.5,5),(-297.2,9.2,7.5),
    (-293,11,9),(-288,11.85,9.45),(-284.56,11.91,9.45),(-282.9,14.8,10.05),
    (-281.6,15.48,10.12),(-277,15.48,10.12),(-275.2,14.3,9.9),(-274.17,11.92,9.45),
    (-121,11.65,9.4),(-107.03,11.7,9.45),(-105,13.70,9.90),(-100.9,13.74,10),
    (-98.8,12.28,9.60),(-97.3,14.24,10.08),(-92.7,14.30,10.12),(-90.29,12.75,9.65),
    (-87,12.5,9.4),(-82,12.35,9.15),(-76,10.1,8.45),(-73,8.5,8),
    (-71.4,7.88,7.86),(-69.45,7.8,7.8),
]
BANDS = [(-284.56,-274.17),(-107.03,-100.0),(-98.8,-90.29)]


def read_step(path):
    group = cq.Assembly.load(str(path))
    return {n:item.obj.located(item.loc) for n,item in group.objects.items() if item.obj is not None}


def restore():
    expected = json.loads((PREVIOUS/"parts_validation.json").read_text())["STEP_sha256"]
    assert base.digest(PARENT) == expected
    old = read_step(PARENT)
    loft = cq.Solid.makeLoft([base.section(*p) for p in STATIONS], ruled=True).translate((0,SHIFT,0))
    rear = loft.intersect(base.rect(-20,20,-314,-75,-14,CHORD))
    gold = []
    for lo,hi in BANDS:
        gold.append(rear.intersect(base.rect(-20,20,lo+SHIFT,hi+SHIFT,-14,CHORD+.2)))
    gold_caps = cq.Compound.makeCompound(gold)
    pink_cap = rear.cut(gold_caps)
    parts = {"grip_pink":old["grip_pink"].fuse(pink_cap).clean(),
             "grip_gold":old["grip_gold"].fuse(*gold).clean()}
    result = cq.Assembly(name="rounded_R6_grip")
    for name, body in parts.items():
        required = 3 if name == "grip_gold" else 1
        assert body.isValid() and len(body.Solids()) == required, name
        m = base.save_stl(body,HERE/(name+".stl"))
        assert m.is_volume and len(m.split()) == required, name
        result.add(body,name=name,color=cq.Color(PALETTE[name.split("_")[1]]))
        print(name,len(body.Solids()),m.bounds.tolist(),flush=True)
    result.save(str(HERE/STEP))
    source_layout = json.loads((PREVIOUS/"placement.json").read_text())["grip"]
    assert source_layout["assembly_to_print_4x4"] == matrix("grip").tolist()
    layout = {"units":"mm","pieces_in_use":2,"grip":source_layout}
    (HERE/"placement.json").write_text(json.dumps(layout,indent=2)+"\n",encoding="utf-8",newline="\n")


if __name__ == "__main__":
    restore()
