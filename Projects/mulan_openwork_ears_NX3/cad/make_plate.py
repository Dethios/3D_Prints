"""Slice the integrated Mulan ears on the Voron with a matching Orca preset."""
import argparse
from io import BytesIO
import math
from pathlib import Path
import sys
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile
import xml.etree.ElementTree as ET

import numpy as np
from PIL import Image
import trimesh

ROOT = Path(__file__).resolve().parents[1]
PROFILE = ROOT.parent / "magnetic_treasure_crab_ears_NX3/Crab_NX3_Voron24_45deg.3mf"
sys.path.insert(0, str(ROOT.parents[1] / "tools"))
from orca_slice import slice_print

NS = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
ET.register_namespace("", NS)


def xml(node):
    return ET.tostring(node, encoding="utf-8", xml_declaration=True)


def build_layout(output):
    with ZipFile(PROFILE) as src:
        headers = {key: src.read(key) for key in ("[Content_Types].xml", "_rels/.rels")}
    cfg = "; support_material = 0\n; brim_width = 0\n"

    model = ET.Element("model", {"xmlns": NS, "unit": "millimeter"})
    for k, v in {"slic3rpe:Version3mf": "1", "Title": "Mulan Integrated Ears | NX3",
                 "Description": "Stepped paint relief and integrated five-pocket NX3 ears."}.items():
        ET.SubElement(model, "metadata", {"name": k}).text = v
    resources, build = [ET.SubElement(model, x) for x in ("resources", "build")]
    model_cfg = ET.Element("config")
    rotation = math.sqrt(.5)
    ranges = []
    for i, (slug, name, center) in enumerate([
        ("left_fan_trio_integrated_NX3", "Left - Fan Trio", (105., 175.)),
        ("right_mulan_integrated_NX3", "Right - Mulan", (245., 175.)),
    ], start=1):
        ear = trimesh.load_mesh(ROOT / "stl" / f"{slug}.stl")
        obj = ET.SubElement(resources, "object", {"id": str(i), "name": name, "type": "model"})
        mesh = ET.SubElement(obj, "mesh")
        vertices = ET.SubElement(mesh, "vertices")
        for point in ear.vertices:
            ET.SubElement(vertices, "vertex", dict(zip("xyz", (f"{x:.8f}" for x in point))))
        triangles = ET.SubElement(mesh, "triangles")
        for face in ear.faces:
            ET.SubElement(triangles, "triangle", dict(zip(("v1", "v2", "v3"), map(str, face))))

        rot = np.array([[rotation, rotation], [-rotation, rotation]])
        xy = ear.vertices[:, :2] @ rot
        shift = np.array(center) - (xy.max(axis=0) + xy.min(axis=0))/2
        ranges.append((xy.min(axis=0) + shift, xy.max(axis=0) + shift))
        transform = [rotation, rotation, 0, -rotation, rotation, 0, 0, 0, 1, *shift, 0]
        ET.SubElement(build, "item", {"objectid": str(i), "printable": "1",
                                      "transform": " ".join(f"{x:.12f}" for x in transform)})

        settings = ET.SubElement(model_cfg, "object", {"id": str(i), "instances_count": "1"})
        overrides = dict(name=name, perimeters="4", fill_density="100%")
        for k, v in overrides.items():
            ET.SubElement(settings, "metadata", {"type": "object", "key": k, "value": v})
        vol = ET.SubElement(settings, "volume", {"firstid": "0", "lastid": str(len(ear.faces)-1)})
        for k, v in dict(name=name, volume_type="ModelPart", source_file=f"{slug}.stl").items():
            ET.SubElement(vol, "metadata", {"type": "volume", "key": k, "value": v})

    assert min(np.min(r[0]) for r in ranges) > 10 and max(np.max(r[1]) for r in ranges) < 340
    for i, (lo, hi) in enumerate(ranges):
        for other_lo, other_hi in ranges[i+1:]:
            assert max(np.max(other_lo-hi), np.max(lo-other_hi)) > 16
    thumb = Image.open(ROOT / "previews/reference_comparison.png").convert("RGB")
    thumb.thumbnail((256, 256), Image.Resampling.LANCZOS)
    png = BytesIO()
    thumb.save(png, format="PNG")
    with ZipFile(output, "w", ZIP_DEFLATED) as out:
        for name, contents in headers.items():
            out.writestr(name, contents)
        out.writestr("3D/3dmodel.model", xml(model))
        out.writestr("Metadata/Slic3r_PE_model.config", xml(model_cfg))
        out.writestr("Metadata/Slic3r_PE.config", cfg)
        out.writestr("Metadata/thumbnail.png", png.getvalue())
    print("Bed bounds:", ranges)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--nozzle", choices=("0.4", "0.5", "0.6"), required=True)
    parser.add_argument("--material", required=True)
    parser.add_argument("--process", help="Bundled Orca process preset")
    args = parser.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="mulan-layout-", dir=args.out.parent) as temp:
        layout = Path(temp) / "mulan-layout.3mf"
        build_layout(layout)
        slice_print(layout, args.out, printer="voron", nozzle=args.nozzle,
                    materials=[args.material], process_name=args.process)
    print(args.out)


if __name__ == "__main__":
    main()
