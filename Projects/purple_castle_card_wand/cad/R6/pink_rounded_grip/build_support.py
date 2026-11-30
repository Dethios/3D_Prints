"""Refit the proven 55 degree twin rail to the restored elliptic grip."""
import json
import numpy as np
import trimesh

from build_rounded import HERE
from build_cradles import Cradle, box, union
from pose import matrix
from validate_connected import solid


def meshes():
    return [trimesh.load_mesh(HERE / (name + ".stl")) for name in ("grip_pink","grip_gold")]


class RoundedSupport(Cradle):
    def __init__(self):
        self.kind = "grip"
        self.m = matrix(self.kind)
        parts = meshes()
        self.grip_model = union([solid(part) for part in parts])
        for part in parts:
            part.apply_transform(self.m)
        combined = trimesh.util.concatenate(parts)
        self.tri = combined.triangles[combined.face_normals[:,2] < -1e-7]
        self.lo = self.tri.min(axis=1)
        self.hi = self.tri.max(axis=1)
        self.parts, self.cuts, self.gapped = [], [], []

    def pad(self, x, y, rear_z, root):
        # The corner closest to the centerline tends to be deepest. Sample
        # both axes, then take the final contact surface from the actual mesh.
        zs = [self.grip_model.ray_cast((x+dx,y+dy,-16),(x+dx,y+dy,0))[0].position[2]
              for dx in (-.50,0,.50) for dy in (-.875,0,.875)]
        low, high = min(zs)-.04, max(zs)+.12
        super().pad(x,y,low,root)
        patch = box(x-.50,x+.50,y-.875,y+.875,low-.05,high) - self.grip_model
        self.parts.append(patch.transform(self.m[:3]))
        contact = self.cuts[-1]
        contact["kind"] = "conformal pink rear pad"
        contact["assembly_site_xyz_mm"][2] = round(float(zs[4]),6)
        contact["contact_xy_projected_mm2"] = 1.75


def build():
    cradle = RoundedSupport()
    cradle.grip()
    shape = union(cradle.parts).trim_by_plane((0,0,1),0)
    # Repeat the starter's directional clipping against the new pommel.
    zone = (-8.0,8.0,-5.0,12.2,-.1,5.45)
    shadow = box(*zone) - cradle.underside(zone,.24)
    shape = (shape-shadow-cradle.starter_moat)+cradle.starter_neck+cradle.starter_contact
    assert len(shape.decompose()) == 1
    data = shape.to_mesh()
    mesh = trimesh.Trimesh(data.vert_properties[:,:3], data.tri_verts, process=True)
    assert mesh.is_volume and len(mesh.split()) == 1
    mesh.export(HERE/"grip_cradle.stl")
    result = {"plate":"grip","units":"mm","fixture_already_in_print_coordinates":True,
              "controlled_contacts":cradle.cuts,"gapped_contacts":cradle.gapped,
              "release_direction_print_xyz":[0,0,-1],"bounds_print_mm":mesh.bounds.round(5).tolist()}
    (HERE/"grip_cradle_contacts.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8",newline="\n")
    print("Cradle",mesh.bounds.tolist(),mesh.volume,flush=True)


if __name__ == "__main__":
    build()
