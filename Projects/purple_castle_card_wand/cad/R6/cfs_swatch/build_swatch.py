"""Build print-positioned STL parts for the K2 0.4 mm CFS swatch plate.

Run with the repository Python environment and an explicit output directory.
Import the four transition parts together as one multipart object, retaining their
shared coordinates. Each pink sample is a separate object.
"""

import argparse
import json
import math
from pathlib import Path

import trimesh


FACE_ANGLE_DEG = 60
PINK_TOP_Z = 4.2
PINK_SAMPLES = (8, 6, 5, 4)  # One red layer in each cycle of this length.
WITNESS_NAME = "CFS transition witness"
WITNESS_BANDS = (
    ("white", 0.0, PINK_TOP_Z),
    ("red", PINK_TOP_Z, 4.6),
    ("white", 4.6, 5.1),
    ("red", 5.1, 5.5),
    ("white", 5.5, 6.0),
    ("blue", 6.0, 6.4),
    ("white", 6.4, 6.9),
    ("blue", 6.9, 7.3),
    ("white", 7.3, 7.8),
    ("gold", 7.8, 8.2),
    ("white", 8.2, 8.7),
    ("gold", 8.7, 9.1),
    ("white", 9.1, 10.1),
)


def wedge_band(x_min, x_max, y_front, y_back, z_min, z_max):
    """Build a horizontal band with a receding front edge and a flat back."""
    vertices = []
    for z in (z_min, z_max):
        front_y = y_front + z / math.tan(math.radians(FACE_ANGLE_DEG))
        vertices.extend((
            (x_min, front_y, z),
            (x_max, front_y, z),
            (x_max, y_back, z),
            (x_min, y_back, z),
        ))

    # Cap triangles match across band interfaces and face outward.
    faces = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7)]
    for start in range(4):
        end = (start + 1) % 4
        faces.extend(((start, end, end + 4), (start, end + 4, start + 4)))
    return trimesh.Trimesh(vertices=vertices, faces=faces, process=False)


def export_part(output_dir, role, name, object_name, bodies):
    filename = f"{role}.stl"
    mesh = trimesh.util.concatenate(bodies)
    mesh.export(output_dir / filename)
    reloaded = trimesh.load_mesh(output_dir / filename)
    if not reloaded.is_volume or reloaded.body_count != len(bodies):
        raise ValueError(f"Reloaded {filename} has invalid geometry or body count")
    if abs(reloaded.bounds - mesh.bounds).max() > 0.00002:
        raise ValueError(f"Reloaded {filename} changed bounds")
    return {
        "file": filename,
        "role": role,
        "name": name,
        "object": object_name,
        "solids": len(bodies),
        "bounds_mm": reloaded.bounds.round(4).tolist(),
    }


def build(output_dir):
    output_dir.mkdir(parents=True, exist_ok=True)
    parts = []
    for index, cycle_length in enumerate(PINK_SAMPLES):
        x_min = 92 + 20 * index
        name = f"Pink - 1 red in {cycle_length} layers"
        mesh = wedge_band(x_min, x_min + 16, 116, 127, 0, PINK_TOP_Z)
        parts.append(export_part(output_dir, f"pink_1_{cycle_length}", name, name, [mesh]))

    witness_bodies = {}
    for role, z_min, z_max in WITNESS_BANDS:
        mesh = wedge_band(113, 147, 132, 149, z_min, z_max)
        witness_bodies.setdefault(role, []).append(mesh)
    for role, bodies in witness_bodies.items():
        parts.append(export_part(output_dir, role, role.capitalize(), WITNESS_NAME, bodies))

    manifest = {
        "units": "mm",
        "face_angle_deg": FACE_ANGLE_DEG,
        "parts": parts,
        "transition_bands": [
            {"role": role, "z_min_mm": z_min, "z_max_mm": z_max}
            for role, z_min, z_max in WITNESS_BANDS
        ],
    }
    (output_dir / "layout.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="Directory for STLs and layout.json")
    build(parser.parse_args().output)
