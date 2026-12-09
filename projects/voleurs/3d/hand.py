"""Stock rigged hand (WebXR Input Profiles 'generic-hand', MIT) as a black leather glove with a sleeve.

Armature space of the asset: fingers point -Z, back of the hand +X (palm faces -X), thumb on +Y.
pose() bends the fingers into the thumb + index pinch of the reference photo, solves the thumb so the two
fingertips sit on both sides of the pinch point, then places the whole hand so the pinch point is at `c`.
"""
import math, os
import bpy
from mathutils import Vector, Matrix, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__))
GLB = os.path.join(HERE, '..', 'assets', 'hand', 'right.glb')
FLEX = Vector((0, 1, 0))          # armature space: + angle bends a finger toward the palm
FINGERS = ('index-finger', 'middle-finger', 'ring-finger', 'pinky-finger')
JOINTS = ('phalanx-proximal', 'phalanx-intermediate', 'phalanx-distal')

# pinch pose (degrees): index bends down from the knuckle, the other fingers tuck under the palm
PINCH = {'index-finger': (62, 48, 18), 'middle-finger': (88, 100, 55), 'ring-finger': (92, 102, 55),
         'pinky-finger': (95, 100, 50)}
OPEN = {'index-finger': (18, 12, 6), 'middle-finger': (30, 35, 20), 'ring-finger': (34, 38, 20),
        'pinky-finger': (38, 40, 20)}


class Hand:
    def __init__(self, name, link, material, sleeve_material=None):
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=GLB)
        new = [o for o in bpy.data.objects if o not in before]
        self.arm = [o for o in new if o.type == 'ARMATURE'][0]
        for o in [o for o in new if o.type == 'MESH' and o.parent is None]:
            bpy.data.objects.remove(o)       # helper icosphere
        self.mesh = [o for o in bpy.data.objects if o.type == 'MESH' and o.parent == self.arm][0]
        self.arm.name = name; self.mesh.name = name + '_glove'
        for p in self.mesh.data.polygons: p.use_smooth = True
        self.mesh.data.materials.clear(); self.mesh.data.materials.append(material)
        sub = self.mesh.modifiers.new('sub', 'SUBSURF'); sub.levels = 2; sub.render_levels = 2
        self.mesh.modifiers.move(len(self.mesh.modifiers) - 1, 0) if False else None
        # sleeve + glove cuff from the wrist back along +Z (armature space)
        # measured wrist section of the mesh (armature space): center (38.5, -10.2) mm, half widths 18.8 x 26 mm, mesh ends at z 78 mm
        W = Vector((0.0385, -0.0102, 0.054))
        self.cuff = self._lathe(name + '_cuff', W,                                         # glove leather: grows out of the wrist
                                [(0.0, 0.0), (22.5, 0), (23.6, 10), (24.2, 24), (24.8, 40), (25.2, 52), (0, 54)], material)
        self.sleeve = self._lathe(name + '_sleeve', W,                                     # coat sleeve over the cuff
                                  [(0.0, 44), (24.6, 44), (27.5, 50), (29.5, 60), (31, 260), (0, 262)],
                                  sleeve_material or material)
        self.cuff.parent = self.arm; self.sleeve.parent = self.arm
        for pb in self.arm.pose.bones: pb.rotation_mode = 'QUATERNION'
        self.R = {b.name: b.matrix_local.to_quaternion() for b in self.arm.data.bones}
        self.thumb = [0.0, 0.0, 0.0]

    def shadow_only(self):
        """Hide the hand from the camera and from reflections; it only casts its shadow (shadow thief)."""
        for ob in (self.mesh, self.cuff, self.sleeve):
            ob.visible_camera = ob.visible_diffuse = ob.visible_glossy = False
            ob.visible_transmission = ob.visible_volume_scatter = False
            ob.visible_shadow = True
        return self

    def _lathe(self, name, base, prof, material):
        import bmesh
        bm = bmesh.new(); rings = []
        for r, z in prof:
            rings.append([bm.verts.new((base.x + r * 1e-3 * 0.80 * math.cos(2 * math.pi * i / 48),
                                        base.y + r * 1e-3 * 1.12 * math.sin(2 * math.pi * i / 48), base.z + z * 1e-3))
                          for i in range(48)])
        for r1, r2 in zip(rings, rings[1:]):
            for i in range(48):
                bm.faces.new((r1[i], r1[(i + 1) % 48], r2[(i + 1) % 48], r2[i]))
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = True
        me.materials.append(material)
        ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
        ob.modifiers.new('sub', 'SUBSURF').levels = 1
        return ob

    # the asset's bones have no parents (WebXR joints): forward kinematics is done here
    def _chain(self, names, rots):
        """names: joints base..tip. rots[k]: list of (armature axis, deg) applied at joint k (accumulates)."""
        bones = self.arm.data.bones; pbs = self.arm.pose.bones
        H = [bones[n].head_local.copy() for n in names]
        R = Quaternion(); P = H[0].copy()
        for k, n in enumerate(names):
            if k > 0: P = P + R @ (H[k] - H[k - 1])
            if k < len(rots):
                for ax, deg in rots[k]:
                    R = Quaternion((R @ Vector(ax)).normalized(), math.radians(deg)) @ R
            M = Matrix.Translation(P) @ (R @ self.R[n]).to_matrix().to_4x4()
            pbs[n].matrix = M
            self._P[n] = P.copy()

    def _finger(self, f, angles):
        names = [f'{f}-{j}' for j in JOINTS] + [f'{f}-tip']
        b = self.arm.data.bones
        d = (b[names[1]].head_local - b[names[0]].head_local).normalized()
        hinge = Vector((1, 0, 0)).cross(d).normalized()          # back of hand x finger dir: + bends to the palm
        self._chain(names, [[(hinge, a)] for a in angles])

    def _thumb(self, t):
        names = ['thumb-metacarpal', 'thumb-phalanx-proximal', 'thumb-phalanx-distal', 'thumb-tip']
        b = self.arm.data.bones
        d = (b[names[1]].head_local - b[names[0]].head_local).normalized()
        hinge = Vector((1, 0, 0)).cross(d).normalized()
        self._chain(names, [[((0, 0, 1), t[0]), (hinge, t[1])], [(hinge, t[2])], [(hinge, t[2] * 0.8)]])

    def _tips(self):
        return self._P['index-finger-tip'].copy(), self._P['thumb-tip'].copy()

    def pose(self, c, axis, gap, open_=0.0, fwd=(-1, 0, -0.15), back=(0, 0, 1)):
        """c: world pinch point. axis: world direction from thumb tip to index tip. gap: tip-to-tip distance."""
        self._P = {}
        for f in FINGERS:
            self._finger(f, [a0 + (a1 - a0) * (1 - open_) for a0, a1 in zip(OPEN[f], PINCH[f])])
        # world frame of the armature: -Z -> fwd, +X -> back of hand, +Y = Z x X (thumb side)
        z = -Vector(fwd).normalized(); x = Vector(back); x = (x - z * x.dot(z)).normalized(); y = z.cross(x)
        Rw = Matrix((x, y, z)).transposed()
        ax_a = Rw.inverted() @ Vector(axis).normalized()          # pinch axis in armature space
        g = gap + open_ * 0.03
        # solve the thumb (coordinate descent): thumb tip = index tip - axis * g
        t = list(self.thumb)
        def err(tt):
            self._thumb(tt); i, th = self._tips(); return ((i - th) - ax_a * g).length
        e = err(t)
        for step in (16, 8, 4, 2, 1):
            for _ in range(6):
                moved = False
                for k in range(3):
                    for d in (step, -step):
                        tt = list(t); tt[k] += d
                        ee = err(tt)
                        if ee < e - 1e-6: t, e, moved = tt, ee, True
                if not moved: break
        self.thumb = t; self._thumb(t)
        i, th = self._tips(); mid = (i + th) / 2
        bpy.context.view_layer.update()
        self.arm.matrix_world = Matrix.Translation(Vector(c) - Rw @ mid) @ Rw.to_4x4()
        self.err = e
        return e

    def place(self, wrist, fwd, back, open_=1.0, curl=0.0):
        """Travel pose: relaxed open hand, wrist at a world point. curl 0..1 blends toward the pinch shape."""
        self._P = {}
        k = (1 - open_) * 0.6 + curl * 0.4
        for f in FINGERS:
            self._finger(f, [a0 + (a1 - a0) * k for a0, a1 in zip(OPEN[f], PINCH[f])])
        self._thumb([12, 6, 14])
        z = -Vector(fwd).normalized(); x = Vector(back); x = (x - z * x.dot(z)).normalized(); y = z.cross(x)
        Rw = Matrix((x, y, z)).transposed()
        w = self.arm.data.bones['wrist'].head_local
        bpy.context.view_layer.update()
        self.arm.matrix_world = Matrix.Translation(Vector(wrist) - Rw @ w) @ Rw.to_4x4()
