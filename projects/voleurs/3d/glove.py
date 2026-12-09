"""Black satin glove made of metaballs (one smooth organic surface). Right hand.

Hand frame (mm): +Y = fingers, +Z = back of the hand, palm faces -Z, thumb on -X.
pose() places the wrist with a world matrix and pinches with the index finger and thumb:
the two fingertips go to world targets (FABRIK IK); the other three fingers curl into the palm.
"""
import math
import bpy
from mathutils import Vector, Matrix, Quaternion

FINGERS = {   # name: (MCP position mm, segment lengths mm, radii mm)
    'index':  ((-17, 86, 0), (44, 26, 21), (8.6, 8.0, 7.4)),
    'middle': ((-5.5, 90, 0.5), (47, 29, 22), (8.8, 8.2, 7.6)),
    'ring':   ((6, 87, 0), (44, 27, 21), (8.4, 7.8, 7.2)),
    'little': ((16.5, 79, -1.5), (35, 21, 19), (7.6, 7.0, 6.6)),
}
THUMB = ((-22, 26, -9), (42, 33, 28), (11.5, 9.6, 8.6))
FINGER_SLIM = 0.86      # slimmer, tapered fingers (critique: sausage fingers)
RADIUS_GAIN = 1.9       # metaball visible radius = 0.52 x radius at threshold 0.6 (measured)


def fabrik(pts, target, iters=30):
    lens = [(pts[i + 1] - pts[i]).length for i in range(len(pts) - 1)]
    base = pts[0].copy(); p = [q.copy() for q in pts]
    if (target - base).length >= sum(lens) * 0.999:
        d = (target - base).normalized()
        for i in range(1, len(p)): p[i] = p[i - 1] + d * lens[i - 1]
        return p
    for _ in range(iters):
        p[-1] = target.copy()
        for i in range(len(p) - 2, -1, -1): p[i] = p[i + 1] + (p[i] - p[i + 1]).normalized() * lens[i]
        p[0] = base.copy()
        for i in range(1, len(p)): p[i] = p[i - 1] + (p[i] - p[i - 1]).normalized() * lens[i - 1]
    return p


def chain(base, direction, lens, bends, axis):
    """FK: start at base along direction, bend each segment by bends[i] around axis."""
    pts = [Vector(base)]; d = Vector(direction).normalized()
    for ln, b in zip(lens, bends):
        d = (Matrix.Rotation(-b, 3, axis) @ d).normalized(); pts.append(pts[-1] + d * ln)
    return pts


class Glove:
    def __init__(self, name, material, link):
        mb = bpy.data.metaballs.new(name); mb.resolution = 0.003; mb.render_resolution = 0.0011; mb.threshold = 0.6
        self.ob = link(bpy.data.objects.new(name, mb)); self.ob.data.materials.append(material)
        self.mb = mb; self.els = []

    def _el(self, i, kind):
        while len(self.els) <= i:
            self.els.append(self.mb.elements.new())
        e = self.els[i]; e.type = kind; e.stiffness = 2.0; return e

    def pose(self, root, pinch_center=None, pinch_axis=(0, 1, 0), gap=0.034, curl=1.0, open_=0.0):
        """root: 4x4 world matrix of the wrist (metres). pinch_center: world point between the two fingertips.
        gap: distance between fingertip centres (lipstick diameter + 2 x tip radius). open_: 0 pinch .. 1 relaxed."""
        S = Matrix.Scale(0.001, 4)
        R = root @ S
        P = lambda v: R @ Vector(v)
        caps = []          # (a, b, r) in world metres
        ell = []           # (centre, size xyz mm, rotation)
        # palm + back of hand, wrist, gauntlet cuff
        rot = root.to_quaternion()
        for yy, rr in ((32, 12.5), (50, 12.0), (68, 11.5)):          # palm volume
            caps.append((P((-15, yy, -1)), P((14, yy - 3, -1)), rr))
        caps.append((P((-17, 84, 0)), P((16, 78, -1)), 10.5))
        caps.append((P((-14, 18, -1)), P((14, 18, -1)), 13.0))
        caps.append((P((0, 10, 0)), P((0, -45, 0)), 23.0))
        caps.append((P((0, -45, 0)), P((0, -190, 0)), 27.0))
        caps.append((P((0, -58, 0)), P((0, -70, 0)), 29.5))          # glove cuff band at the wrist
        X = Vector((1, 0, 0))
        # curled fingers
        for k in ('middle', 'ring', 'little'):
            base, lens, rad = FINGERS[k]
            c = curl * (1 - 0.6 * open_)
            pts = chain(base, (0.02 * base[0], 1, 0), lens, (math.radians(55) * c, math.radians(95) * c, math.radians(55) * c), X)
            w = [P(q) for q in pts]
            for i in range(3): caps.append((w[i], w[i + 1], rad[i] * FINGER_SLIM))
        # index + thumb: FK rest pose, then IK to the pinch targets
        base, lens, rad = FINGERS['index']
        ipts = [P(q) for q in chain(base, (-0.08, 1, 0), lens, (math.radians(25), math.radians(40), math.radians(20)), X)]
        tb, tl, tr = THUMB
        tpts = [P(q) for q in chain(tb, (-0.55, 0.75, -0.35), tl, (0.0, math.radians(15), math.radians(15)), Vector((0, 0, 1)))]
        if pinch_center is not None:
            c = Vector(pinch_center); ax = Vector(pinch_axis).normalized(); h = gap / 2 + open_ * 0.02
            ipts = fabrik(ipts, c + ax * h); tpts = fabrik(tpts, c - ax * h)
        for i in range(3): caps.append((ipts[i], ipts[i + 1], rad[i] * FINGER_SLIM * (1 - 0.06 * i)))   # tapered
        for i in range(3): caps.append((tpts[i], tpts[i + 1], tr[i] * FINGER_SLIM * (1 - 0.06 * i)))
        # write elements (metaball object stays at the world origin)
        n = 0
        for a, b, r in caps:
            e = self._el(n, 'CAPSULE'); d = b - a
            e.co = (a + b) / 2; e.size_x = d.length / 2; e.radius = r * 0.001 * RADIUS_GAIN
            e.rotation = Vector((1, 0, 0)).rotation_difference(d.normalized()) if d.length > 1e-6 else Quaternion()
            n += 1
        while len(self.els) > n:
            self.mb.elements.remove(self.els.pop())
        return ipts[-1], tpts[-1]


def wrist_matrix(pos, fwd, up=(0, 0, 1)):
    """World matrix for the wrist: fingers along fwd, back of the hand toward up."""
    y = Vector(fwd).normalized(); x = y.cross(Vector(up)).normalized(); z = x.cross(y)
    return Matrix.Translation(Vector(pos)) @ Matrix((x, y, z)).transposed().to_4x4()
