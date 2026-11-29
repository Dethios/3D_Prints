"""Build a removable external cradle for both walls of the connected upright R6."""
import argparse
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import cadquery as cq
import numpy as np
import trimesh
from shapely import affinity
from shapely.geometry import Polygon

from build_connected_head import HERE, R6, CORE, base

sys.path.insert(0, str(R6 / "upright_fixture"))
import build_fixture as front
from validate_wand import solid

NAME = "connected_cradle_blue_A"
GAP = .20
CARD_HALF_WIDTH = 27.5
CARD_HALF_DEPTH = .90


def front_cradle():
    # The prior builder's gap is a module parameter. Recreate its chamfered
    # teeth at the coarser target height and retain all six perimeter ties.
    with TemporaryDirectory() as temp:
        temp = Path(temp)
        old_gap = front.GAP
        try:
            front.GAP = GAP
            front.build(temp)
        finally:
            front.GAP = old_gap
        cradle = cq.importers.importStep(str(temp / (front.FILE + ".step"))).val()
        details = json.loads((temp / "fixture_layout.json").read_text())
    return cradle, details["intended_contacts"]


def build(out):
    cradle, contacts = front_cradle()
    mesh = trimesh.load_mesh(out / (CORE + ".stl"))
    mesh.apply_transform(np.array(front.MATRIX))
    core = solid(mesh)
    additions = []
    for sign in (-1, 1):
        def slab(poly, y0, y1):
            if sign == -1:
                poly = affinity.scale(poly, xfact=-1, yfact=1, origin=(0, 0))
            return front.xz_poly(poly, y0, y1)

        # A rear comb follows the underside of the rear skin. Its narrow
        # teeth leave a layer-high release gap; the wall behind is recessed.
        y0, y1 = 1.38, 2.70
        wall = front.roof_profile(core, 10.05, 47.18, y0, y1, GAP + 1.50)
        for x, h in [(16.5, 5.2), (26.3, 6.2), (36.2, 5.0)]:
            wall = wall.difference(Polygon([(x - 3.4, 2.8), (x + 3.4, 2.8), (x, 2.8 + h)]))
        additions.append(slab(wall, y0, y1))
        for x in front.LOW_TEETH[1:]:
            width = 2.05 if x < 35 else 1.86
            roof = front.roof_profile(core, x - width / 2, x + width / 2, y0, y1, GAP)
            additions.append(slab(roof, y0, y1))
            contacts.append({"kind": "rear lower edge gap", "x": sign * x,
                             "y_range": [y0, y1], "gap_mm": GAP})
        # Each tip starts as an island beyond the card width. Support the
        # entire core depth here so the rear corner never starts in free air.
        x0, x1 = 37.25, 41.55
        y0, y1 = -2.75, 2.75
        roof = front.roof_profile(core, x0, x1, y0, y1, GAP)
        additions.append(slab(roof, y0, y1))
        contacts.append({"kind": "full-depth wing starter", "x_range": sorted([sign*x0, sign*x1]),
                         "y_range": [y0, y1], "gap_mm": GAP})
    cradle = cradle.fuse(*additions).clean()
    # The old back crossbar crossed the withdrawal path of the complete
    # socket. Open its center, then clear the entire conservative card sweep
    # from the feet upward and the enlarged thread blocker around the socket.
    back_gate = base.rect(-10.0, 10.0, 7.25, 15.0, -1.0, 2.0)
    access = base.rect(-28.0, 28.0, -1.20, 1.20, -1, 108)
    throat = base.rect(-9.85, 9.85, -7.35, 7.35, -1, 31.5)
    cradle = cradle.cut(back_gate, access, throat).clean()
    assert cradle.isValid() and len(cradle.Solids()) == 1, len(cradle.Solids())
    mesh = base.save_stl(cradle, out / (NAME + ".stl"))
    assert mesh.is_volume and len(mesh.split(only_watertight=False)) == 1
    cq.exporters.export(cradle, str(out / (NAME + ".step")))
    contacts = [site for site in contacts if site.get("kind") != "lower-edge gap"
                or abs(site["x"]) > 9.85]
    layout = {"units": "mm", "fixture": NAME + ".stl", "fixture_sha256": base.digest(out / (NAME + ".stl")),
              "print_from_assembly": front.MATRIX, "fixture_already_upright": True,
              "color": "physical blue A", "contacts": contacts,
              "exclude_automatic_support_print_xyz_mm": {
                  "card": [[-27.5, -.9, 0], [27.5, .9, 106.25]],
                  "complete_thread": [[-9.5, -7, 0], [9.5, 7, 31]]}}
    (out / "cradle_layout.json").write_text(json.dumps(layout, indent=2) + "\n", encoding="utf-8", newline="\n")
    print("Connected-head cradle exported", mesh.bounds, flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", type=Path, default=HERE)
    build(cli.parse_args().out)
