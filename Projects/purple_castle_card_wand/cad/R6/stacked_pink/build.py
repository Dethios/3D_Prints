"""Generate the physical two-color skins in millimeters from the registered R6 solids.

Run with the workspace Python 3.12. The optional group names allow isolated rebuilds.
Material STLs already use their own object's print coordinates.
"""
import argparse
import hashlib
import json
from pathlib import Path

import manifold3d as md
import numpy as np
import trimesh
from shapely.geometry import shape

HERE = Path(__file__).resolve().parent
R6 = HERE.parent
FLAT = R6 / "pink_flat_head"
PARTS = R6 / "print_parts"
ART = R6.parents[1] / "art/R6/castle_profiles.json"
SOURCE = R6.parents[1] / "k2/R6_04_Pink_Flat/K2_04_PLA_Castle_R6_Flat_Star_Face.3mf"
SOURCE_HASH = "c91e19cc6e2cd3de0091801a85014c4b00231e9478603a2acb15885c482d6469"
FRONT_TRANS = np.eye(4)
FRONT_TRANS[2, 3] = -.9
REAR_TRANS = np.diag([-1., 1., -1., 1.])
REAR_TRANS[2, 3] = .9
BOW_TRANS = np.eye(4)
BOW_TRANS[2, 3] = -6.9
GRIP_TRANS = np.eye(4)
GRIP_TRANS[2, 3] = 7.8
TRANSFORMS = dict(front=FRONT_TRANS, rear=REAR_TRANS, bow=BOW_TRANS, grip=GRIP_TRANS)
REGULAR_LAYER = .10
WALL = .50
# One standard K2 0.4 mm wall extrusion beneath the white perimeter.
DYE_WALL = .45
GRIP_RADIUS = 7.80
MATERIALS = {"red", "white", "blue", "gold"}
RELEASE_HASHES = {
    "art/R6/castle_profiles.json": "ff1b7d81a01e941be9c393d3b716d585c54cd923cb2af1f61c3441d363779094",
    "cad/R6/print_parts/head_gold.stl": "1a98fb2f6a8a98dfcb06f4e0371aa20219bbc628a02025b5ab09fe67b2d72cd7",
    "cad/R6/print_parts/bow_pink.stl": "cd5af955ec1f754812eb84d11a204df1f66ec411192c4ea72fa94a493d138bdd",
    "cad/R6/print_parts/handle_purple.stl": "c72fdeafd4977b47edb1db51e3968c8f4362da17a96efb029134bcc40952d642",
    "cad/R6/print_parts/handle_gold.stl": "ccc3fec269a901fb65d0e5ee217c73567fd96a1a8c6968cb3a629c3decd7f544",
    "cad/R6/pink_flat_head/front_background.stl": "2317bcb422b6cb961e4fc14e56cb04c92d7b7a4f3f6dacdb8bacd2af64d1358f",
    "cad/R6/pink_flat_head/front_light_blue.stl": "9628d03f59cc2b775a68118fc5b1524e0bc18d6f1006fd1e9d87afed1f946d28",
    "cad/R6/pink_flat_head/front_white.stl": "82d3085e7c572902d809dd05ce837ff4e5cc9a899ec987b9371c07c76ef871b5",
    "cad/R6/pink_flat_head/front_white_scrolls.stl": "85562580437bafaa6255937add33a4acaf9971e6caaf3070745306c2976db979",
    "cad/R6/pink_flat_head/front_gold.stl": "049012e5a39aa980aa8214c1d1813785005c12b51d602c6bb2df29d29c680591",
    "cad/R6/pink_flat_head/rear_background.stl": "c2b95d38cced4deb0ae46bfb5802e173ecbee8de1dd9f140ef7d3ca574bcbdd9"
}


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def mesh_solid(mesh):
    vertices = np.ascontiguousarray(mesh.vertices, dtype=np.float64)
    faces = np.ascontiguousarray(mesh.faces, dtype=np.uint64)
    result = md.Manifold(md.Mesh64(vertices, faces))
    if result.status() != md.Error.NoError:
        raise ValueError(f"Invalid input mesh: {result.status()}")
    return result


def read_solid(path, transform=None):
    mesh = trimesh.load_mesh(path)
    if transform is not None:
        mesh.apply_transform(transform)
    return mesh_solid(mesh)


def union(items):
    return md.Manifold.batch_boolean(items, md.OpType.Add)


def common(items):
    return md.Manifold.batch_boolean(items, md.OpType.Intersect)


def prism(geometry, zlo, zhi):
    polygons = [geometry] if geometry.geom_type == "Polygon" else list(geometry.geoms)
    rings = [np.asarray(ring.coords)[:-1] for p in polygons for ring in (p.exterior, *p.interiors)]
    region = md.CrossSection(rings, md.FillRule.EvenOdd)
    return region.extrude(zhi - zlo).translate((0, 0, zlo))


def clip_box(xlo, ylo, zlo, xhi, yhi, zhi):
    return md.Manifold.cube((xhi-xlo, yhi-ylo, zhi-zlo)).translate((xlo, ylo, zlo))


def color_boundary(body, cap, flank, field=None, field_cap=None, coat_floor=True):
    """Inset the roof, floor and lateral surfaces with paired, nested solid masks."""
    top_mask = body.translate((0, 0, -cap))
    if field is not None:
        top_mask += common([body.translate((0, 0, -field_cap)), field])
    bounds = [body, top_mask]
    if coat_floor:
        bounds.append(body.translate((0, 0, cap)))
    # Circumscribed polygon ensures an arbitrary planar wall has at least the
    # specified white thickness. Maximum radial excess is under 0.01 mm at .50.
    count = 16
    r = flank / np.cos(np.pi / count)
    for a in np.arange(count) * (2 * np.pi / count):
        bounds.append(body.translate((r*np.cos(a), r*np.sin(a), 0)))
    return common(bounds)


def regularized_mesh(solid, threshold=.005):
    """Express zero-width internal contacts as disjoint sheets in float32 STL."""
    parts = [v for v in solid.decompose() if abs(v.volume()) >= threshold]
    shells = []
    for part in parts:
        raw = part.to_mesh64()
        shells.append(trimesh.Trimesh(raw.vert_properties[:,:3],raw.tri_verts,process=False))
    # Concatenate oriented boundary shells. A boolean union would fill internal
    # cavities; the inner white core is bounded by negative dye shells.
    mesh = trimesh.util.concatenate(shells)
    points = np.array(mesh.vertices)
    # Distinct topological sheets can share point/edge coordinates at tangencies.
    # Retract these points toward their own face fan by <= .001 mm, far below
    # the .10 mm print layer. Float32 STL then preserves their separate indices.
    for iteration in range(3):
        quantized = np.round(points.astype(np.float32).astype(np.float64), 8)
        _, ids, counts = np.unique(quantized, axis=0,return_inverse=True,return_counts=True)
        repeated = np.where(counts[ids] > 1)[0]
        if not len(repeated):
            break
        for k in repeated:
            adjacent = mesh.vertex_neighbors[k]
            direction = points[adjacent].mean(axis=0) - points[k]
            magnitude = np.linalg.norm(direction)
            if magnitude < .000001 or iteration:
                angle = k * 2.39996323
                direction = np.array([np.cos(angle),np.sin(angle),np.cos(angle*1.7)])
                magnitude = np.linalg.norm(direction)
            points[k] += .00025 * (iteration + 1) * direction / magnitude
    mesh.vertices = points
    return mesh


def printable_dye(solid):
    return mesh_solid(regularized_mesh(solid))


def layered(body, cap, dye, field=None, field_cap=None, coat_floor=True):
    outer = color_boundary(body, cap, WALL, field, field_cap, coat_floor)
    deep_field = None if field_cap is None else field_cap + REGULAR_LAYER
    inner = color_boundary(body, cap+REGULAR_LAYER, WALL+DYE_WALL, field, deep_field, coat_floor)
    # Use the same simplified internal interface on both material sides.
    # This simplification is never applied to the exterior shell.
    color = printable_dye((outer - inner).as_original().simplify(.012))
    return {dye: color, "white": body-color}


def save_body(name, solid):
    if solid.status() != md.Error.NoError or solid.is_empty():
        raise ValueError((name, solid.status(), solid.is_empty()))
    mesh = regularized_mesh(solid)
    np.savez_compressed(HERE / (name + ".npz"), vertices=mesh.vertices, faces=np.asarray(mesh.faces,dtype=np.uint32))
    path = HERE / (name + ".stl")
    mesh.export(path)
    check = trimesh.load_mesh(path)
    if not check.is_volume:
        raise ValueError(f"STL reload failed for {name}")
    return path


def source_rim():
    # The exact source accent combines this R6 rim, the bow and old joining webs.
    # Recover its registered rim and the original detachable bow independently.
    rims = trimesh.load_mesh(PARTS / "head_gold.stl").split()
    rim = max(rims, key=lambda m: m.extents[0])
    if not np.isclose(rim.extents[0], 130):
        raise ValueError("R6 rim width")
    return mesh_solid(rim.apply_transform(FRONT_TRANS))


def front():
    field_geom = next(shape(f["geometry"]) for f in json.loads(ART.read_text())["features"]
                      if f["id"] == "star-field")
    # Only the exposed, flat Z2.0 field uses the 3-layer cap. The mask stops
    # below the inner lip, locator posts and sculpted rim.
    # Both masks must also admit all material below the special field slab:
    # a solid mask extending downward does this without a second color band.
    field_mask = prism(field_geom, -2., 1.75)
    background = read_solid(FLAT / "front_background.stl", FRONT_TRANS)
    panel = background + source_rim()
    dyed = layered(panel, .5, "red", field_mask, .3)
    roof = read_solid(FLAT / "front_light_blue.stl", FRONT_TRANS)
    roof_dyed = layered(roof, .3, "blue", coat_floor=False)
    return [("panel_" + c, c, s) for c,s in dyed.items()] + [
        ("castle_roofs_" + c,c,s) for c,s in roof_dyed.items()] + [
        (key, color, read_solid(FLAT / (key + ".stl"), FRONT_TRANS))
        for key, color in [("front_white","white"),("front_white_scrolls","white"),("front_gold","gold")]]


def rear():
    body = read_solid(FLAT / "rear_background.stl", REAR_TRANS)
    return [("rear_" + c,c,s) for c,s in layered(body, .5, "red").items()]


def bow():
    body = read_solid(PARTS / "bow_pink.stl", BOW_TRANS)
    return [("bow_" + c,c,s) for c,s in layered(body, .5, "red").items()]


def transform_y_profile(stations, sides=128):
    """Revolve an axial Y / radial profile about the Y axis."""
    poly = [(0, stations[0][0])] + [(r,y) for y,r in stations] + [(0,stations[-1][0])]
    return md.CrossSection([np.asarray(poly)]).revolve(sides).rotate((-90,0,0))


def grip():
    source = read_solid(PARTS / "handle_purple.stl")
    _, old_end, _, _, tip, _ = source.bounding_box()
    end = tip - .75 * (tip - old_end)
    cutoff = -79.0
    # The released fixed male, cuff and seat are taken directly from the
    # measured source. Replace the grip only below the full-diameter collar.
    male = common([source, clip_box(-20, cutoff, -20, 20, -54, 20)])
    # Behind the farthest-reaching female cheek, trim the last 0.45 mm of the
    # old flare. Preserve the entire source recess; its floor is behind Y-78.5.
    collar_limit = transform_y_profile([(cutoff-.2,GRIP_RADIUS),(-78.4,GRIP_RADIUS)], sides=384)
    protected = clip_box(-20,-78.55,-20,20,-54,20)
    male = male ^ (collar_limit + protected)
    # The new rounded end reaches the same maximum diameter as the circled
    # shoulder. Three gold sleeves are flush with the shaft, around a 13.6 mm
    # unbroken core. Their axial positions follow the shortened original body.
    tip_profile = [(0,.85),(.38,2.55),(1.45,4.55),(3.05,6.30),(5.9,7.40),(8.,7.8)]
    outline = [(end+d, r) for d,r in tip_profile] + [(cutoff-.5,GRIP_RADIUS),(cutoff+.10,7.74)]
    shaft = transform_y_profile(outline)
    assembled = male + shaft
    round_core = transform_y_profile([(end-1,6.80),(cutoff+1,6.80)])
    scale = (cutoff-end)/(cutoff-old_end)
    gold_intervals = [(cutoff+(a-cutoff)*scale,cutoff+(b-cutoff)*scale)
                      for a,b in [(-293.91,-283.52),(-116.38,-109.35),(-108.15,-99.64)]]
    band_tool = union([clip_box(-16,a,-12,16,b,12)-round_core for a,b in gold_intervals])
    bands = shaft ^ band_tool
    # Physical color under the curved sides and underneath mirrors the exterior
    # head treatment. Preserve the stud as solid white; terminate the buried
    # dye toward the seating lip, leaving the actual thread envelope intact.
    complete = assembled.transform(GRIP_TRANS[:3,:])
    gold = bands.transform(GRIP_TRANS[:3,:])
    outer = color_boundary(complete, .5, WALL)
    inner = color_boundary(complete, .6, WALL+DYE_WALL)
    red = ((outer-inner) ^ clip_box(-20,end-1,-1,20,-69.4,24)) - gold
    red = printable_dye(red.as_original().simplify(.012))
    white = (complete-band_tool.transform(GRIP_TRANS[:3,:]))-red
    return [("grip_red","red",red),("grip_white","white",white),("grip_gold","gold",gold)]


def build(names):
    for relative_path, expected in RELEASE_HASHES.items():
        if digest(R6.parents[1] / relative_path) != expected:
            raise ValueError(f"Released input differs: {relative_path}")
    if SOURCE.exists() and digest(SOURCE) != SOURCE_HASH:
        raise ValueError("The selected plate has changed. Verify source registration before rebuilding.")
    manifest_path = HERE / "placement.json"
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else {
        "units":"mm", "source_plate_sha256": SOURCE_HASH,
        "mesh_coordinates":"print local, already transformed; translate in XY to arrange"}
    for name in names:
        files = []
        for part,role,solid in globals()[name]():
            assert role in MATERIALS
            path = save_body(part,solid)
            files.append({"file":path.name, "role":role, "already_in_print_coordinates":True})
            print(name, part, solid.num_tri(), round(solid.volume(),3), flush=True)
        manifest[name] = {"parts":files, "assembly_to_print_4x4":TRANSFORMS[name].tolist(),
                          "first_contact_print_z_mm":0}
        write_json(manifest_path, manifest)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("pieces", nargs="*", choices=tuple(TRANSFORMS))
    args = cli.parse_args()
    build(args.pieces or list(TRANSFORMS))
