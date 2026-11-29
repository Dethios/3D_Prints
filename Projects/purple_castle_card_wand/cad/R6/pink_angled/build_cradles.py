"""Generate open, removable white PLA trusses in the two actual print frames."""
import argparse
import json
import manifold3d as md
import numpy as np
import trimesh

from pose import HERE, matrix, assembled_meshes


def box(x0, x1, y0, y1, z0, z1):
    return md.Manifold.cube((x1-x0, y1-y0, z1-z0)).translate((x0,y0,z0))


def union(items):
    return md.Manifold.batch_boolean(items, md.OpType.Add)


def beam(a, b, width, depth=None):
    """Constant rectangular section normal to its axis, with overlapping ends."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    delta = b-a
    normal = delta / np.linalg.norm(delta)
    side = np.cross(normal, (0,1,0))
    if np.linalg.norm(side) < .01:
        side = np.cross(normal, (0,0,1))
    side *= width/2 / np.linalg.norm(side)
    depth_vector = np.cross(normal, side)
    depth_vector *= (depth or width)/2 / np.linalg.norm(depth_vector)
    return md.Manifold.hull_points(np.array([end + u*side + v*depth_vector
        for end in (a-normal*.45,b+normal*.45) for u in (-1,1) for v in (-1,1)]))


def foot(a, b, width=4.0, h=1.5):
    """A flat strip defined by two XY positions. Entire bottom lies on the bed."""
    pts = [(x+dx*width/2,y+dy*width/2,z) for x,y in [a,b]
           for dx in (-1,1) for dy in (-1,1) for z in (0,h)]
    return md.Manifold.hull_points(np.array(pts))


class Cradle:
    def __init__(self, kind):
        self.kind = kind
        self.m = matrix(kind)
        meshes = assembled_meshes(kind)
        for mesh in meshes:
            mesh.apply_transform(self.m)
        merged = trimesh.util.concatenate(meshes)
        # Only triangles facing down can define first contact from below.
        self.tri = merged.triangles[merged.face_normals[:,2] < -1e-7]
        self.lo = self.tri.min(axis=1)
        self.hi = self.tri.max(axis=1)
        self.parts = []
        self.cuts = []
        self.gapped = []

    def point(self, x, y, z):
        return (self.m @ np.array([x,y,z,1]))[:3]

    def underside(self, bounds, gap):
        """Subtract each lower triangle's upward vertical shadow.

        The resulting roof is visible from below at every XY position. This
        also keeps the roof clear of the model throughout a downward release.
        """
        x0,x1,y0,y1,z0,z1 = bounds
        close = ((self.hi[:,0] > x0) & (self.lo[:,0] < x1) &
                 (self.hi[:,1] > y0) & (self.lo[:,1] < y1) & (self.lo[:,2] < z1+gap))
        shadows = []
        for tri in self.tri[close]:
            lower = tri - (0,0,gap)
            upper = lower.copy()
            upper[:,2] = max(z1, lower[:,2].max()) + 1.0
            shadows.append(md.Manifold.hull_points(np.vstack((lower,upper))))
        assert shadows, bounds
        return box(*bounds) - union(shadows)

    def starter(self):
        if self.kind == "head":
            hw,yl,yh,cap = 4.5,-1.6,1.7,2.32
            key_y0,key_y1=-.76,.85
        else:
            hw,yl,yh,cap = 5.2,-2.4,5.8,2.44
            key_y0,key_y1=-.85,3.60
        self.parts.append(box(-hw,hw,yl,yh,0,.54))
        for left,right in [(-hw,-1.62),(1.62,hw)]:
            self.parts.append(self.underside((left,right,yl,yh,.48,cap),.18))
        # The two slots around this 0.84 mm neck admit narrow flush cutters.
        self.starter_neck = box(-.42,.42,key_y0,key_y1,.48,1.04)
        self.parts.append(self.starter_neck)
        self.starter_moat = box(-1.58,1.58,key_y0-.35,key_y1+.35,.54,1.94)
        self.starter_contact = self.underside((-.60,.60,key_y0,key_y1,.91,1.86),0.)
        self.parts.append(self.starter_contact)
        self.cuts.append({"kind":"starter neck", "print_cut_box": [-1.0,1.0,key_y0-.12,key_y1+.12,.63,.90]})
        self.gapped.append({"kind":"starter shoe wings","print_bounds_xyz":[[-hw,yl,0],[hw,yh,cap]], "vertical_gap_mm":.18})

    def pad(self, x, y, rear_z, root):
        # Nib is dimensioned in assembly axes and ends exactly on a smooth
        # rear plane. Its 1.00 x 1.75 mm face is accessible beside the truss.
        nib = box(x-.50,x+.50,y-.875,y+.875,rear_z-1.18,rear_z).transform(self.m[:3])
        # A tapered branch grows from below to the *entire* back edge of
        # the nib. Its low corner would start in air with a central rod.
        root = np.array(root)
        distal = box(x-.5,x+.5,y-.875,y+.875,rear_z-1.22,rear_z-1.03).transform(self.m[:3])
        heel = box(root[0]-1.0,root[0]+1.0,root[1]-.9,root[1]+.9,root[2]-1.,root[2]+.25)
        self.parts.extend([nib, md.Manifold.batch_hull([heel, distal])])
        self.cuts.append({"kind":"rear pad", "assembly_site_xyz_mm":[x,y,rear_z],
                          "assembly_cut_box":[x-.64,x+.64,y-1.03,y+1.03,rear_z-.87,rear_z-.45]})

    def head(self):
        self.starter()
        # Two continuous triangular side frames support the broad back at
        # four stations, plus the wide shoulders at their greatest X reach.
        for sign in (-1,1):
            stations = [(4.0,53.),(23.,23.),(30.,-16.),(21.,-47.)]
            prev = np.array([sign*3.,-.9,.8])
            roots = []
            for x,y in stations:
                x *= sign
                root = self.point(x,y,-6.3)
                root[2] -= 1.2
                roots.append(root)
                self.parts.append(beam(prev,root,3.2,3.0))
                self.pad(x,y,-2.9,root)
                a=(root[0]+sign*5.0,root[1]-10.)
                self.parts.extend([foot(a,(a[0],-62.)),beam((*a,1),root,2.8,3.0)])
                prev=root
            wing = self.point(sign*52.,13.,-6.3)
            wing[2] -= 1.2
            self.pad(sign*52.,13.,-2.9,wing)
            a=(sign*57.,wing[1]-12.)
            self.parts.extend([foot(a,(sign*57.,-62.)),beam((*a,1.),wing,3.0,3.0),
                               beam(roots[0],wing,2.8,2.8),beam(wing,roots[-1],2.6,2.8)])
            self.parts.extend([foot((0,0),(sign*15.,-12.)),foot((sign*15.,-12.),(sign*57.,-25.)),
                               foot((sign*57.,-25.),(sign*57.,-62.))])
        self.parts.append(foot((-57.,-62.),(57.,-62.)))
        # The first rear shoulder of the socket is outside the female turn.
        # This gapped shelf is cropped to the first exterior surface from the
        # underside. Its vertical mast sits behind the rear shell.
        self.parts.append(self.underside((-6.3,6.3,-54.52,-53.18,105.30,108.54),.20))
        for x in (-4.,4.):
            top=np.array([x,-53.88,105.62])
            a=(x*3.5,-64.)
            self.parts.extend([foot(a,(a[0],-62.)), beam((*a,1.),top,3.0,3.0),
                               beam((x*5.,-58.,60.),top,2.4,2.5),
                               beam((x*3.5,-64.,1.),(x*5.,-58.,60.),2.6,2.7)])
        self.gapped.append({"kind":"exterior rear socket shoulder", "print_bounds_xyz":[[-6.3,-54.52,105.30],[6.3,-53.18,108.54]],
                            "vertical_gap_mm":.20})

    def grip(self):
        self.starter()
        stations = [-301.,-260.,-209.,-160.,-120.,-92.]
        prev = {s: np.array([s*3.,3.,.8]) for s in (-1,1)}
        # Twin inclined rails follow the back chord. Their X-crossed braces
        # and pairs of widely separated feet resist motion across the handle.
        for i,y in enumerate(stations):
            roots = {s:self.point(s*5.,y,-12.8) for s in (-1,1)}
            for s,r in roots.items():
                self.parts.extend([beam(prev[s],r,3.25,3.25),beam(prev[-s],r,2.2,2.2)])
            if i in (0,len(stations)-1):
                pad_sides=(-1,1)
            else:
                pad_sides=((-1)**i,)
            for s in pad_sides:
                self.pad(s*3.,y,-7.8,roots[s])
            if i in (1,2,3,5):
                for s,r in roots.items():
                    pivot=np.array([s*15.,r[1]+12.,r[2]*.5])
                    foot_xy=(s*21.,r[1]+18.)
                    self.parts.extend([foot(foot_xy,(s*21.,4.)),beam((*foot_xy,1.),pivot,3.,3.),
                                       beam(pivot,r,3.,3.),beam((-s*21.,foot_xy[1],1.),pivot,2.4,2.4),
                                       beam(pivot,roots[-s],2.5,2.5)])
            prev=roots
        self.parts.extend([foot((-21.,4.),(21.,4.)),foot((-21.,153.),(21.,153.))])

    def export(self):
        getattr(self,self.kind)()
        shape=union(self.parts).trim_by_plane((0,0,1),0)
        # Some of the first inclined structural members approach the same
        # shallow apex/pommel as the starting shoe. Crop the *whole* lower
        # frame to the exterior underside, then restore only its cuttable toe.
        zone=(-8.0,8.0,-5.0,12.2,-.1,5.45)
        upper_shadow=box(*zone)-self.underside(zone,.24)
        shape=(shape-upper_shadow-self.starter_moat)+self.starter_neck+self.starter_contact
        assert shape.status() == md.Error.NoError
        components = shape.decompose()
        print(self.kind, "fixture components", [(round(b.volume(),3),b.bounding_box()) for b in components],flush=True)
        assert len(components) == 1, self.kind
        m=shape.to_mesh()
        mesh=trimesh.Trimesh(m.vert_properties[:,:3],m.tri_verts,process=True)
        assert mesh.is_volume and len(mesh.split())==1
        mesh.export(HERE/f"{self.kind}_cradle.stl")
        (HERE/f"{self.kind}_cradle_contacts.json").write_text(json.dumps({
            "plate":self.kind, "units":"mm", "fixture_already_in_print_coordinates":True,
            "controlled_contacts":self.cuts, "gapped_contacts":self.gapped,
            "release_direction_print_xyz":[0,0,-1], "bounds_print_mm":mesh.bounds.round(5).tolist()
        },indent=2)+"\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("part",nargs="?",choices=("head","grip","both"),default="both")
    kind=cli.parse_args().part
    for plate in ("head","grip") if kind=="both" else (kind,):
        Cradle(plate).export()
