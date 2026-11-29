"""Plate transforms map the fixed assembled wand to two independent print frames."""
import json
from pathlib import Path

import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
NAMES = {"head": ("pink", "white", "white_scrolls", "gold", "light_blue"), "grip": ("pink", "gold")}
ANGLES = {"head": -65, "grip": 55}
SHIFT = {"head": (0., -23.54783711078134, 58.5604844639032),
         "grip": (0., 176.4534832694736, 257.7341165332498)}


def matrix(kind):
    angle = np.radians(ANGLES[kind])
    s, c = np.sin(angle), np.cos(angle)
    m = np.array([[1., 0, 0, 0], [0, c, -s, 0], [0, s, c, 0], [0, 0, 0, 1]])
    m[:3, 3] = SHIFT[kind]
    return m


def assembled_meshes(kind):
    return [trimesh.load_mesh(HERE / f"{kind}_{color}.stl") for color in NAMES[kind]]


def save_placement():
    package = {"units": "mm", "pieces_in_use": 2}
    for kind in NAMES:
        models = [{"file": f"{kind}_{color}.stl", "role": "white" if color == "white_scrolls" else color,
                   "already_in_print_coordinates": False}
                  for color in NAMES[kind]]
        models.append({"file": f"{kind}_cradle.stl", "role": "cradle", "already_in_print_coordinates": True})
        package[kind] = {"rotation_about_assembly_x_deg": ANGLES[kind],
                         "assembly_to_print_4x4": matrix(kind).tolist(), "parts": models,
                         "model_lowest_z_mm": 1.20, "fixture_base_z_mm": 0,
                         "cradle_physical_slot": "C", "generated_support": False,
                         "lowest_feature": "back of upper star apex" if kind == "head" else "pommel",
                         "removal": "Cut the marked small contacts, then move the complete cradle down in print Z."}
    (HERE / "placement.json").write_text(json.dumps(package, indent=2) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    save_placement()
