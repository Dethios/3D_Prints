"""Split the registered R6 pink star at its original front bonding plane."""
import json
from pathlib import Path
import shutil
import sys

import cadquery as cq
import trimesh
from shapely.geometry import box, shape

HERE = Path(__file__).resolve().parent
R6 = HERE.parent
PINK = R6 / "pink_angled"
sys.path.insert(0, str(PINK))
from build_parts import feature_solids, released_assembly, base, BOW_BASE, FACE, inputs, pads_and_ribs

STEP = "flat_two_piece_star.step"
FRONT = ("background","accent","white","white_scrolls","light_blue","gold")
COLORS = {"background":"#e985b0","accent":"#f6bbd5","white":"#fffef9","white_scrolls":"#fffef9",
          "light_blue":"#add8ee","gold":"#f2bb55"}
TRANSFORMS = {
    "front":[[1,0,0,0],[0,1,0,0],[0,0,1,-.9],[0,0,0,1]],
    "rear":[[-1,0,0,0],[0,1,0,0],[0,0,-1,.9],[0,0,0,1]],
}


def build():
    original = released_assembly()
    packet,_ = inputs()
    current_path = PINK/"pink_castle_wand.step"
    assert base.digest(current_path)==json.loads((PINK/"parts_validation.json").read_text())["STEP_sha256"]
    current = cq.Assembly.load(str(current_path))
    grouped,_,_ = feature_solids(original,packet)
    background = original["head_purple"]
    # Preserve the bow's filled R6 registration sockets and three concealed
    # ribs. The color boundary follows the existing structural lands.
    _, ribs = pads_and_ribs(packet)
    fills = [base.prism(r.buffer(.26), BOW_BASE-.10, BOW_BASE+1.02) for r in ribs]
    bow = base.clean2(shape(packet["footprints"]["bow"]["geometry"]))
    webs = [base.prism(bow.intersection(box(x-w,lo,x+w,hi)),FACE-.08,BOW_BASE+.12)
            for x,w,lo,hi in [(-20,3.25,-40,-30),(20,3.25,-40,-30),(0,3.75,-46,-37)]]
    hidden = base.combine(fills+webs).cut(background)
    accent = original["bow_pink"].fuse(*grouped["pink"],hidden).clean()
    rear = original["rear_purple"].fuse(original["frame_purple"]).clean()
    parts = {"front_background":background,"front_accent":accent,"rear_background":rear}
    for color in ("white","white_scrolls","light_blue","gold"):
        n = current.objects["head_"+color]
        parts["front_"+color] = n.obj.located(n.loc)
    assembly = cq.Assembly(name="flat_R6_star")
    for name,body in parts.items():
        color = name.split("_",1)[1]
        path = HERE/(name+".stl")
        if name=="front_background":
            shutil.copyfile(R6/"print_parts/head_purple.stl",path)
        elif name not in ("rear_background","front_accent"):
            shutil.copyfile(PINK/("head_"+color+".stl"),path)
        else:
            base.save_stl(body,path)
        mesh = trimesh.load_mesh(path)
        assert body.isValid() and mesh.is_volume and len(mesh.split())==len(body.Solids()),name
        if name in ("front_background","rear_background"):
            assert len(body.Solids())==1,name
        assembly.add(body,name=name,color=cq.Color(COLORS[color]))
        print(name,len(body.Solids()),mesh.volume,flush=True)
    assembly.save(str(HERE/STEP))
    config={"units":"mm","head_pieces":2,"bond_plane_assembly_z_mm":.90}
    for piece,colors in [("front",FRONT),("rear",("background",))]:
        config[piece]={"assembly_to_print_4x4":TRANSFORMS[piece],
                       "parts":[{"file":f"{piece}_{color}.stl","role":color,
                                 "already_in_print_coordinates":False} for color in colors]}
    (HERE/"placement.json").write_text(json.dumps(config,indent=2)+"\n",encoding="utf-8",newline="\n")


if __name__=="__main__":
    build()
