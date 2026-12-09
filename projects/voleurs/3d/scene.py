"""VOLEURS "Rouge Voleuse" — all 3D shots in one scene file. Blender as a Python module (bpy), Cycles CPU.

  python scene.py -- --shot vault --step 2 --samples 8 --pct 50 --out ../frames/vault     # previz
  python scene.py -- --shot lips --start 60 --end 60 --samples 16 --pct 50 --out ../preview
  python scene.py -- --shot endcard --out ../frames/endcard                                  # one still, transparent

Each shot has its own local frame 0. EDIT_START gives the time in the edit (keep in step with src/theme.ts).
Frames that exist are skipped, so a stopped run resumes.
"""
import argparse, math, os, sys, time
import bpy, bmesh
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument('--shot', required=True)
ap.add_argument('--start', type=int, default=0); ap.add_argument('--end', type=int, default=-1)
ap.add_argument('--step', type=int, default=1)
ap.add_argument('--samples', type=int, default=8); ap.add_argument('--pct', type=int, default=50)
ap.add_argument('--out', default='frames'); ap.add_argument('--save', default='')
a = ap.parse_args(argv)

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from glove import Glove, wrist_matrix
from hand import Hand   # stock rigged hand (MIT), black leather glove   # metaball satin glove, index + thumb pinch
from lips import Lips                   # sculpted lower face with realistic lips
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
mm = 0.001

# ------------------------------------------------------------------ PARAMETERS (change the look here)
W, H, FPS = 1080, 1920, 30
# frames per shot and start time in the edit (seconds). Cuts are on the 120 BPM grid (15 frames = 1 beat).
SHOTS = {            # name: (frames, edit start s)
    'vault':    (90, 0.0),
    'glove':    (105, 3.0),
    'heist':    (90, 6.5),
    'uncap':    (75, 9.5),
    'twist':    (120, 12.0),
    'lips':     (135, 16.0),
    'evidence': (60, 20.5),
    'endcard':  (1, 22.5),
}
ROUGE = (0.15, 0.002, 0.008, 1)     # matte blood red, sRGB about #7A0A12
LACQUER = (0.008, 0.008, 0.01, 1)
GOLD = (0.76, 0.50, 0.24, 1)
VELVET = (0.02, 0.002, 0.003, 1)   # near black: red belongs to the lasers
BACK = float(os.environ.get('BACK', 1.0))
LASER = (1.0, 0.02, 0.03, 1)
LASER_STRENGTH = float(os.environ.get('LASER', 10))
EXPOSURE = float(os.environ.get('EXP', -0.3))
KEY = float(os.environ.get('KEY', 1.0))   # multiplies all key/fill light power
WASH = float(os.environ.get('WASH', 1.2))    # cool steel wash on the vault wall
HDRI = float(os.environ.get('HDRI', 0.15)) # studio HDRI, seen only in reflections
TEX = os.environ.get('TEX', '0') == '1'
LIPS_LIGHT = float(os.environ.get('LIPS_LIGHT', 1.0))    # Poly Haven textures (off for previz)

if a.shot not in SHOTS: sys.exit(f'unknown shot {a.shot}')
NF = SHOTS[a.shot][0]
END = NF - 1 if a.end < 0 else a.end

# ------------------------------------------------------------------ HELPERS
def mat(name, color, rough=0.4, metal=0.0, transmission=0.0, ior=1.45, coat=0.0, sheen=0.0,
        emission=None, strength=0.0, spec=0.5):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    vals = {'Base Color': color, 'Roughness': rough, 'Metallic': metal, 'Transmission Weight': transmission,
            'IOR': ior, 'Coat Weight': coat, 'Sheen Weight': sheen, 'Specular IOR Level': spec}
    if emission: vals.update({'Emission Color': emission, 'Emission Strength': strength})
    for k, v in vals.items():
        if k in b.inputs: b.inputs[k].default_value = v
    return m

def link(ob):
    sc.collection.objects.link(ob); return ob

def lathe(name, prof, segs=96, closed=False, material=None, smooth=True):
    """Surface of revolution around Z. prof = [(r_mm, z_mm), ...]."""
    bm = bmesh.new(); rings = []
    for r, z in prof:
        ring = [bm.verts.new((r * mm * math.cos(2 * math.pi * i / segs), r * mm * math.sin(2 * math.pi * i / segs), z * mm))
                for i in range(segs)]
        rings.append(ring)
    pairs = list(zip(rings, rings[1:])) + ([(rings[-1], rings[0])] if closed else [])
    for r1, r2 in pairs:
        for i in range(segs):
            j = (i + 1) % segs
            try: bm.faces.new((r1[i], r1[j], r2[j], r2[i]))
            except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = link(bpy.data.objects.new(name, me))
    if smooth:
        for p in me.polygons: p.use_smooth = True
    if material: me.materials.append(material)
    return ob

def look_at(ob, pos, tgt, roll_up=(0, 0, 1)):
    ob.location = pos
    ob.rotation_euler = (Vector(tgt) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()

def frame_from_axes(z_axis, x_hint):
    z = Vector(z_axis).normalized(); x = Vector(x_hint); x = (x - z * x.dot(z)).normalized(); y = z.cross(x)
    return Matrix((x, y, z)).transposed().to_4x4()

def ease(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)
def ease_out(t): t = min(1, max(0, t)); return 1 - (1 - t) ** 3
def lerp(x, y, t): return x + (y - x) * t
def vlerp(p, q, t): return Vector(p).lerp(Vector(q), t)
def seg(f, f0, f1): return (f - f0) / (f1 - f0)

# ------------------------------------------------------------------ MATERIALS
M = {
    'lacquer': mat('Lacquer', LACQUER, 0.30, coat=1.0),
    'gold': mat('Gold', GOLD, 0.17, metal=1.0),
    'rouge': mat('Rouge', ROUGE, 0.55, spec=0.2),
    'glass': mat('Glass', (1, 1, 1, 1), 0.01, transmission=1.0, ior=1.5),
    'velvet': mat('Velvet', VELVET, 0.85, sheen=1.0),
    'plinth': mat('Plinth', (0.010, 0.010, 0.012, 1), 0.5, coat=0.1),
    'floor': mat('Floor', (0.02, 0.004, 0.006, 1), 0.4),
    'glove': mat('Glove', (0.005, 0.0045, 0.0045, 1), 0.42, sheen=0.25, spec=0.35),
    'sleeve': mat('Sleeve', (0.008, 0.008, 0.009, 1), 0.7, sheen=0.4),
    'steel': mat('Steel', (0.06, 0.065, 0.07, 1), 0.45, metal=1.0),
    'lasercore': mat('LaserCore', (0, 0, 0, 1), 1.0, emission=(1, 0.75, 0.7, 1), strength=LASER_STRENGTH * 2.5),
    'laser': mat('Laser', (0, 0, 0, 1), 1.0, emission=LASER, strength=LASER_STRENGTH),
    'skin': mat('Skin', (0.30, 0.15, 0.12, 1), 0.5),
}
def grain(m, scale, strength, dist=0.0004):
    """Fine noise bump: leather grain, bullet micro texture."""
    nt = m.node_tree; nd = nt.nodes; b = nd['Principled BSDF']
    tc = nd.new('ShaderNodeTexCoord'); n = nd.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale
    n.inputs['Detail'].default_value = 6; bp = nd.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = strength
    bp.inputs['Distance'].default_value = dist
    nt.links.new(tc.outputs['Object'], n.inputs['Vector']); nt.links.new(n.outputs['Fac'], bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    if 'Coat Roughness' in b.inputs: b.inputs['Coat Roughness'].default_value = 0.25
grain(M['glove'], 900, 0.35)
grain(M['rouge'], 2500, 0.15, 0.0001)
M['laserglow'] = bpy.data.materials.new('LaserGlow'); M['laserglow'].use_nodes = True
_nt = M['laserglow'].node_tree; _nd = _nt.nodes; _nd.remove(_nd['Principled BSDF'])
_e = _nd.new('ShaderNodeEmission'); _e.inputs['Color'].default_value = LASER; _e.inputs['Strength'].default_value = 0.35 * LASER_STRENGTH / 10
_t = _nd.new('ShaderNodeBsdfTransparent'); _a = _nd.new('ShaderNodeAddShader')
_nt.links.new(_e.outputs[0], _a.inputs[0]); _nt.links.new(_t.outputs[0], _a.inputs[1]); _nt.links.new(_a.outputs[0], _nd['Material Output'].inputs['Surface'])
sheen_tint = M['velvet'].node_tree.nodes['Principled BSDF'].inputs.get('Sheen Tint')
if sheen_tint: sheen_tint.default_value = (0.9, 0.2, 0.25, 1)

# ------------------------------------------------------------------ MODEL: lipstick (root empty 'LS', z = 0 at base bottom)
def build_lipstick():
    root = link(bpy.data.objects.new('LS', None))
    # hero pack: octagonal faceted lacquer body and cap, chunky gold band and cap ring, gold wordmark + monogram
    R8 = 1 / math.cos(math.pi / 8)            # octagon: circumradius for a given flat distance
    def facet(name, prof, material, closed=False):
        ob = lathe(name, [(r * R8, z) for r, z in prof], segs=8, closed=closed, material=material, smooth=False)
        ob.rotation_euler.z = math.pi / 8      # a flat faces the camera (-y)
        bv = ob.modifiers.new('bev', 'BEVEL'); bv.width = 0.3 * mm; bv.segments = 3; bv.limit_method = 'ANGLE'
        return ob
    parts = {
        'base': facet('LS_base', [(0, 0), (9.6, 0), (10.2, 0.6), (10.2, 39.2), (9.8, 39.8), (0, 39.8)], M['lacquer']),
        'band': facet('LS_band', [(0, 39.6), (10.25, 39.6), (10.45, 39.9), (10.45, 45.3), (10.25, 45.6), (0, 45.6)], M['gold']),
        'collar': lathe('LS_collar', [(8.8, 45), (8.8, 53.6), (8.4, 54), (8.0, 53.6), (8.0, 45)], closed=True, material=M['gold']),
        'cap': facet('LS_cap', [(10.0, 45.8), (10.6, 45.8), (10.6, 77.2), (10.2, 78), (0, 78), (0, 77.2), (10.0, 77.2)],
                     M['lacquer'], closed=True),
    }
    parts['capband'] = facet('LS_capband', [(10.55, 69.5), (10.8, 69.8), (10.8, 75.7), (10.55, 76)], M['gold'], closed=True)
    def gold_text(name, body, size, loc, rot):
        cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = size; cu.extrude = 0.06 * mm
        cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.space_character = 1.25
        fp = os.path.join(HERE, '..', 'public', 'fonts', 'BodoniModa-500.ttf')
        if os.path.exists(fp): cu.font = bpy.data.fonts.load(fp)
        ob = link(bpy.data.objects.new(name, cu)); ob.data.materials.append(M['gold'])
        ob.location = loc; ob.rotation_euler = rot; return ob
    # wordmark reads upward on the front flat of the body; monogram V on the cap top
    parts['word'] = gold_text('LS_word', 'VOLEURS', 3.4 * mm, (0, -10.22 * mm, 20 * mm), (math.radians(90), math.radians(-90), 0))
    parts['capword'] = gold_text('LS_capword', 'V', 9 * mm, (0, 0, 78.05 * mm), (0, 0, 0))
    # bullet: cylinder with a slanted tip (bisect), local z = 0 at its bottom
    bul = lathe('LS_bullet', [(0, 0), (7, 0), (7, 26), (0, 26)], segs=96, material=M['rouge'])
    bm = bmesh.new(); bm.from_mesh(bul.data)
    n = Vector((math.sin(math.radians(38)), 0, math.cos(math.radians(38))))
    res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 19 * mm),
                                 plane_no=n, clear_outer=True)
    edges = [e for e in res['geom_cut'] if isinstance(e, bmesh.types.BMEdge)]
    bmesh.ops.holes_fill(bm, edges=edges)
    bm.to_mesh(bul.data); bm.free()
    for p in bul.data.polygons: p.use_smooth = True
    bv = bul.modifiers.new('bev', 'BEVEL'); bv.width = 1.2 * mm; bv.segments = 4; bv.limit_method = 'ANGLE'
    bul.data.shade_auto_smooth() if hasattr(bul.data, 'shade_auto_smooth') else None
    parts['bullet'] = bul
    for p in parts.values(): p.parent = root
    return root, parts

LS, LP = build_lipstick()
BULLET_REST, BULLET_UP = 26 * mm, 50 * mm     # bullet bottom z (hidden in collar / fully up)
CAP_ON = 0.0
def lipstick_state(bullet=0.0, cap=0.0, cap_tilt=0.0, show_cap=True):
    """bullet 0..1 (down..up). cap = lift in metres."""
    LP['bullet'].location.z = lerp(BULLET_REST, BULLET_UP, bullet)
    for k in ('cap', 'capband', 'capword'):
        LP[k].location = (LP[k].location.x, LP[k].location.y, cap + (78.05 * mm if k == 'capword' else 0)); LP[k].rotation_euler = (0, cap_tilt, math.pi / 8 if k in ('cap', 'capband') else 0); LP[k].hide_render = not show_cap
LIPSTICK_TIP = BULLET_UP + 26 * mm   # top of the bullet when up (local z)

# ------------------------------------------------------------------ MODEL: vault set (pedestal, dome, lasers, velvet)
def build_vault():
    objs = {}
    objs['plinth'] = lathe('Plinth', [(0, -900), (64, -900), (64, -14), (70, -12), (70, -2), (68, 0), (0, 0)], material=M['plinth'])
    objs['dome'] = lathe('Dome', [(52, 0), (52, 95)] + [(52 * math.cos(t), 95 + 52 * math.sin(t)) for t in
                         [i * math.pi / 2 / 12 for i in range(1, 13)]] + [(0, 147.5), (0, 145.5)] +
                         [(50 * math.cos(t), 95 + 50 * math.sin(t)) for t in [i * math.pi / 2 / 12 for i in range(12, 0, -1)]] +
                         [(50, 95), (50, 0)], closed=True, material=M['glass'])
    objs['knob'] = lathe('Knob', [(0, 147), (5, 147), (6, 151), (5, 155), (0, 156)], material=M['gold'])
    objs['knob'].parent = objs['dome']
    objs['dome'].hide_render = objs['knob'].hide_render = True     # no glass cover (lipstick stands free)
    # velvet curtain behind
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=160, y_subdivisions=8, size=3.0)
    cur = bpy.context.object; cur.name = 'Curtain'; cur.rotation_euler = (math.radians(90), 0, 0); cur.location = (0, 1.2, 0.3)
    tex = bpy.data.textures.new('folds', 'WOOD'); tex.wood_type = 'BANDS'; tex.noise_basis_2 = 'SIN'; tex.noise_scale = 0.12
    d = cur.modifiers.new('folds', 'DISPLACE'); d.texture = tex; d.strength = 0.08; d.direction = 'Z'; d.texture_coords = 'LOCAL'
    cur.modifiers.new('sub', 'SUBSURF').levels = 1
    cur.data.materials.append(M['velvet']); bpy.ops.object.shade_smooth()
    objs['curtain'] = cur
    door = lathe('VaultDoor', [(0, 0), (380, 0), (380, 30), (360, 40), (300, 40), (290, 55), (240, 55), (230, 70),
                               (120, 70), (110, 85), (40, 85), (30, 100), (0, 100)], segs=128, material=M['steel'])
    door.rotation_euler = (math.radians(90), 0, 0); door.location = (0.16, 0.95, 0.24); objs['door'] = door
    for k in range(0):    # (bolts removed: they read as a face when defocused)
        t = k / 12 * 2 * math.pi
        bolt = lathe(f'Bolt{k}', [(0, 0), (16, 0), (16, 60), (0, 60)], segs=24, material=M['steel'])
        bolt.rotation_euler = (math.radians(90), 0, 0)
        bolt.location = (0.16 + 0.33 * math.cos(t), 0.91, 0.24 + 0.33 * math.sin(t)); objs[f'bolt{k}'] = bolt
    bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, -0.9)); objs['floor'] = bpy.context.object
    objs['floor'].data.materials.append(M['floor'])
    return objs

def macro_set(V):
    """Close-up shots: only the curtain stays (pedestal, door and floor are out of frame or would clutter it)."""
    for k, ob in V.items():
        if k != 'curtain': ob.hide_render = True

def build_lasers(clear_path=(), front=-1.0):
    """Static red beams in front of the dome. Beams move up/down until the hand path has clearance."""
    specs = [  # (y, z at x=0, slope dz/dx)
        (-0.11, 0.05, 0.35), (-0.11, 0.17, -0.30), (-0.17, 0.10, -0.15), (-0.17, 0.22, 0.25),
        (-0.24, 0.03, 0.10), (-0.24, 0.15, -0.40), (-0.30, 0.20, 0.05), (-0.30, 0.08, 0.45),
    ]
    beams = []
    for i, (y, z0, s) in enumerate(specs):
        if y < front: continue          # beams too close to the camera only blur over the product
        def dist(z0):
            best = 9
            for p in clear_path:
                zline = z0 + s * p.x
                if abs(p.y - y) < 0.03: best = min(best, abs(p.z - zline))
            return best
        k = 0
        while dist(z0) < 0.075 and k < 60: z0 += 0.006 if i % 2 else -0.006; k += 1
        p1 = Vector((-0.6, y, z0 - 0.6 * s)); p2 = Vector((0.6, y, z0 + 0.6 * s))
        cd = bpy.data.curves.new(f'beam{i}', 'CURVE'); cd.dimensions = '3D'; cd.bevel_depth = 0.22 * mm; cd.bevel_resolution = 2
        sp = cd.splines.new('POLY'); sp.points.add(1)
        sp.points[0].co = (*p1, 1); sp.points[1].co = (*p2, 1)
        ob = link(bpy.data.objects.new(f'Beam{i}', cd)); ob.data.materials.append(M['laser'])
        ob.visible_shadow = False
        beams.append(ob)
        gd = cd.copy(); gd.bevel_depth = 0.08 * mm                       # white-hot core
        gd.materials.clear(); gd.materials.append(M['lasercore'])
        go = link(bpy.data.objects.new(f'BeamCore{i}', gd)); go.visible_shadow = False
    return beams

# ------------------------------------------------------------------ MODEL: gloved hand (blockout). Fingers point +Y, palm down -Z.
def capsule(name, r, length, material):
    prof = [(0, 0)] + [(r * math.sin(t), r - r * math.cos(t)) for t in [i * math.pi / 2 / 6 for i in range(1, 7)]] + \
           [(r * math.cos(t), length - r + r * math.sin(t)) for t in [i * math.pi / 2 / 6 for i in range(0, 7)]]
    return lathe(name, [(p[0] / mm, p[1] / mm) for p in prof], segs=32, material=material)

def build_hand(name):
    root = link(bpy.data.objects.new(name, None))
    palm = lathe(name + '_palm', [(0, -50), (22, -48), (26, -30), (26, 30), (22, 44), (0, 46)], segs=48, material=M['glove'])
    palm.rotation_euler = (math.radians(-90), 0, 0); palm.scale = (1, 0.42, 1); palm.parent = root
    cuff = lathe(name + '_cuff', [(0, -260), (30, -260), (30, -60), (24, -40), (0, -40)], segs=48, material=M['glove'])
    cuff.rotation_euler = (math.radians(-90), 0, 0); cuff.scale = (1, 0.7, 1); cuff.parent = root
    fingers = []
    for i, (x, ln) in enumerate([(-15, 50), (-5, 58), (5, 56), (15, 46)]):
        piv = link(bpy.data.objects.new(f'{name}_k{i}', None)); piv.parent = root; piv.location = (x * mm, 42 * mm, 0)
        f = capsule(f'{name}_f{i}', 4.8 * mm, ln * mm, M['glove']); f.parent = piv
        f.rotation_euler = (math.radians(-90), 0, 0)
        fingers.append(piv)
    piv = link(bpy.data.objects.new(f'{name}_kt', None)); piv.parent = root; piv.location = (-24 * mm, 0, -4 * mm)
    piv.rotation_euler = (0, 0, math.radians(40))
    th = capsule(f'{name}_thumb', 5.5 * mm, 50 * mm, M['glove']); th.parent = piv; th.rotation_euler = (math.radians(-90), 0, 0)
    fingers.append(piv)
    return root, fingers

def pose_hand(root, fingers, pos, fwd, curl=0.15, up=(0, 0, 1)):
    """Place hand at pos, fingers along fwd, palm normal close to -up. curl 0 (flat) .. 1 (fist)."""
    y = Vector(fwd).normalized(); x = y.cross(Vector(up)).normalized(); z = x.cross(y)
    root.matrix_world = Matrix.Translation(Vector(pos)) @ Matrix((x, y, z)).transposed().to_4x4()
    for f in fingers[:4]: f.rotation_euler = (-curl * math.radians(95), 0, 0)
    fingers[4].rotation_euler = (-curl * math.radians(40), 0, math.radians(40 - 25 * curl))

# ------------------------------------------------------------------ MODEL: stylized lips
def build_lips():
    def lip(name, zc, rz, ry, yc, nu=80, nv=40):
        bm = bmesh.new(); rings = []
        for i in range(nu):
            u = -1 + 2 * i / (nu - 1); s = max(0.0, 1 - u * u)
            ring = []
            for j in range(nv):
                v = 2 * math.pi * j / nv
                ring.append(bm.verts.new((0.026 * u, yc(u, s) + ry(u, s) * math.sin(v), zc(u, s) + rz(u, s) * math.cos(v))))
            rings.append(ring)
        for r1, r2 in zip(rings, rings[1:]):
            for j in range(nv):
                k = (j + 1) % nv
                try: bm.faces.new((r1[j], r1[k], r2[k], r2[j]))
                except ValueError: pass
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        ob = link(bpy.data.objects.new(name, me))
        for p in me.polygons: p.use_smooth = True
        ob.modifiers.new('sub', 'SUBSURF').levels = 1
        return ob
    g = lambda u, c, w: math.exp(-((u - c) / w) ** 2)
    lower = lip('LipLower',
                zc=lambda u, s: -0.0042 * s ** 0.8,
                rz=lambda u, s: 0.0044 * s ** 0.55,
                ry=lambda u, s: 0.0058 * s ** 0.5 + 1e-5,
                yc=lambda u, s: -0.0018 * s)
    upper = lip('LipUpper',
                zc=lambda u, s: 0.0040 * s ** 0.7 + 0.0002 - 0.0011 * g(u, 0, 0.09),
                rz=lambda u, s: 0.0037 * s ** 0.55 * (1 + 0.22 * g(abs(u), 0.22, 0.12)),
                ry=lambda u, s: 0.0050 * s ** 0.5 + 1e-5,
                yc=lambda u, s: -0.0014 * s)
    # face surface behind (a curved shell), stylized porcelain skin
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=120, y_subdivisions=120, size=0.16)
    face = bpy.context.object; face.name = 'Face'; face.rotation_euler = (math.radians(90), 0, 0)
    bpy.ops.object.transform_apply(rotation=True)
    for v in face.data.vertices:
        x, z = v.co.x, v.co.z
        v.co.y = 0.0015 + 3.2 * x * x + 1.2 * max(0, -z) ** 2 * 3 + 0.8 * max(0, z) ** 2
        v.co.y -= 0.0025 * math.exp(-(x / 0.004) ** 2) * math.exp(-((z - 0.012) / 0.006) ** 2)   # philtrum
    face.data.materials.append(M['skin']); bpy.ops.object.shade_smooth()
    # lip material: bare satin rose mixed with rouge by an animated sweep mask
    lm = bpy.data.materials.new('LipPaint'); lm.use_nodes = True; nt = lm.node_tree; nd = nt.nodes
    bare = nd['Principled BSDF']; out = nd['Material Output']
    for k, v in {'Base Color': (0.42, 0.13, 0.13, 1), 'Roughness': 0.5}.items(): bare.inputs[k].default_value = v
    red = nd.new('ShaderNodeBsdfPrincipled')
    for k, v in {'Base Color': ROUGE, 'Roughness': 0.22, 'Coat Weight': 0.35, 'Coat Roughness': 0.15}.items():
        if k in red.inputs: red.inputs[k].default_value = v
    tc = nd.new('ShaderNodeTexCoord'); sep = nd.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sep.inputs[0])
    def val(name):
        n = nd.new('ShaderNodeValue'); n.name = name; n.label = name; return n
    xl, xu = val('XL'), val('XU')
    def math_node(op, i0, i1, clamp=True):
        n = nd.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
        for k, s in enumerate((i0, i1)):
            if isinstance(s, (int, float)): n.inputs[k].default_value = s
            else: nt.links.new(s, n.inputs[k])
        return n.outputs[0]
    soft = 0.0025
    # lower lip: painted where x < XL ; upper: where x > XU (strokes go left->right, then right->left)
    low = math_node('DIVIDE', math_node('SUBTRACT', xl.outputs[0], sep.outputs['X'], False), soft)
    up = math_node('DIVIDE', math_node('SUBTRACT', sep.outputs['X'], xu.outputs[0], False), soft)
    is_up = math_node('GREATER_THAN', sep.outputs['Z'], 0.0002)
    is_low = math_node('SUBTRACT', 1.0, is_up)
    mask = math_node('ADD', math_node('MULTIPLY', low, is_low), math_node('MULTIPLY', up, is_up))
    mix = nd.new('ShaderNodeMixShader'); nt.links.new(mask, mix.inputs[0])
    nt.links.new(bare.outputs[0], mix.inputs[1]); nt.links.new(red.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface'])
    for ob in (lower, upper): ob.data.materials.append(lm)
    return {'lower': lower, 'upper': upper, 'face': face, 'XL': xl, 'XU': xu}

# ------------------------------------------------------------------ KISS PRINT texture (for the evidence shot)
def kiss_texture(path):
    """Procedural lip print: ragged edge, lip-line gaps, uneven pigment. RGBA, numpy only."""
    import numpy as np
    w, h = 1024, 680; yy, xx = np.mgrid[0:h, 0:w]; u = (xx - w / 2) / (w / 2); v = (yy - h / 2) / (h / 2)
    rng = np.random.default_rng(3)
    def smooth_noise(cells):
        g = rng.random((cells + 1, int(cells * w / h) + 2))
        from numpy import interp
        gy = np.linspace(0, cells, h); gx = np.linspace(0, g.shape[1] - 1.01, w)
        y0 = gy.astype(int).clip(0, cells - 1); x0 = gx.astype(int); fy = (gy - y0)[:, None]; fx = (gx - x0)[None, :]
        a = g[y0][:, x0]; b_ = g[y0][:, x0 + 1]; c = g[y0 + 1][:, x0]; d = g[y0 + 1][:, x0 + 1]
        return (a * (1 - fx) + b_ * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy
    edge = (smooth_noise(50) - 0.5) * 0.07
    t = np.abs(u)
    part = -0.05 * (1 - t ** 2) + 0.03 * np.exp(-(u / 0.12) ** 2)              # curved parting line
    lobes = 0.70 * (1 - t ** 2.2) ** 0.7 * (1 - 0.35 * np.exp(-(u / 0.09) ** 2)) * (1 + 0.12 * np.exp(-((t - 0.32) / 0.18) ** 2))
    upper = (v < part - 0.025) & (part - v < lobes + edge)
    lower = (v > part + 0.03) & (v - part < 0.80 * (1 - t ** 2) ** 0.65 + edge)
    # crease lines run across the lips (perpendicular to the parting), denser at the centre
    cre = np.abs(np.sin(u * (60 + 25 * np.exp(-(u / 0.4) ** 2)) + (smooth_noise(9) - 0.5) * 2.5))
    lines = 1 - 0.8 * (cre < 0.12) * np.clip(np.abs(v - part) / 0.08, 0, 1)
    pig = 0.5 + 0.5 * smooth_noise(16) * (0.55 + 0.45 * smooth_noise(5))
    rim = np.clip((np.abs(v - part) - 0.02) / 0.06, 0, 1)                      # pressure: lighter at the parting
    speck = (rng.random((h, w)) > 0.08)
    alpha = np.clip((upper | lower) * lines * pig * (0.4 + 0.6 * rim) * speck, 0, 1)
    img = bpy.data.images.new('kiss', w, h, alpha=True)
    px = np.zeros((h, w, 4)); px[..., 0] = 0.10; px[..., 1] = 0.002; px[..., 2] = 0.006; px[..., 3] = alpha
    img.pixels.foreach_set(px[::-1].ravel().astype(np.float32))
    return img

def build_kiss_decal(dome_r=0.0525, z=0.105, angle=-0.25):
    img = kiss_texture(None)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=40, y_subdivisions=4, size=1)
    ob = bpy.context.object; ob.name = 'Kiss'
    # 54 x 36 mm print lying flat on the platform top, where the lipstick stood (no glass cover)
    for vtx in ob.data.vertices:
        x, y = vtx.co.x * 0.054, vtx.co.y * 0.036
        ca, sa = math.cos(angle), math.sin(angle)
        vtx.co = (x * ca - y * sa, x * sa + y * ca, 0.0004)
    m = bpy.data.materials.new('KissMat'); m.use_nodes = True; nt = m.node_tree; nd = nt.nodes
    b = nd['Principled BSDF']; b.inputs['Base Color'].default_value = (0.10, 0.002, 0.006, 1); b.inputs['Roughness'].default_value = 0.6
    t = nd.new('ShaderNodeTexImage'); t.image = img
    nt.links.new(t.outputs['Alpha'], b.inputs['Alpha'])
    m.blend_method = 'HASHED' if hasattr(m, 'blend_method') else None
    ob.data.materials.append(m)
    return ob

# ------------------------------------------------------------------ LIGHT
world = bpy.data.worlds.new('W'); sc.world = world; world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (0.002, 0.0, 0.0005, 1)
def hdri_world():
    nt = world.node_tree; nd = nt.nodes; bg = nd['Background']
    env = nd.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(os.path.join(HERE, '..', 'assets', 'photo_studio_01_2k.hdr'))
    nt.links.new(env.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = HDRI
    dark = nd.new('ShaderNodeBackground'); dark.inputs[0].default_value = (0.002, 0.0, 0.0005, 1)
    lp = nd.new('ShaderNodeLightPath'); mx = nd.new('ShaderNodeMixShader')
    nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); nt.links.new(bg.outputs[0], mx.inputs[1]); nt.links.new(dark.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], nd['World Output'].inputs['Surface'])
hdri_world()

def texture(m, folder, scale=1.0, tint=(1, 1, 1, 1), bump=0.3):
    """Poly Haven PBR maps (CC0) onto a material; tint multiplies the diffuse map."""
    if not TEX: return
    nt = m.node_tree; nd = nt.nodes; b = nd['Principled BSDF']; base = os.path.join(HERE, '..', 'assets', folder)
    tc = nd.new('ShaderNodeTexCoord'); mp = nd.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale,) * 3
    nt.links.new(tc.outputs['Object'], mp.inputs[0])
    def img(suffix, data):
        t = nd.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(base, f'{folder}_{suffix}_2k.jpg'))
        if data: t.image.colorspace_settings.name = 'Non-Color'
        t.projection = 'BOX'; t.projection_blend = 0.3; nt.links.new(mp.outputs[0], t.inputs[0]); return t
    d = img('diff', False); mul = nd.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'
    mul.inputs['Factor'].default_value = 1.0; mul.inputs[7].default_value = tint
    nt.links.new(d.outputs[0], mul.inputs[6]); nt.links.new(mul.outputs[2], b.inputs['Base Color'])
    r = img('rough', True); nt.links.new(r.outputs[0], b.inputs['Roughness'])
    n = img('nor_gl', True); nm = nd.new('ShaderNodeNormalMap'); nm.inputs[0].default_value = bump
    nt.links.new(n.outputs[0], nm.inputs[1]); nt.links.new(nm.outputs[0], b.inputs['Normal'])
def area(name, loc, size, energy, color=(1, 1, 1), target=(0, 0, 0.06)):
    ld = bpy.data.lights.new(name, 'AREA'); ld.size = size; ld.energy = energy; ld.color = color
    ob = link(bpy.data.objects.new(name, ld)); look_at(ob, loc, target); return ob
def spot(name, loc, energy, angle, color=(1, 0.9, 0.8), target=(0, 0, 0.0)):
    ld = bpy.data.lights.new(name, 'SPOT'); ld.energy = energy; ld.spot_size = math.radians(angle); ld.spot_blend = 0.6
    ld.color = color; ld.shadow_soft_size = 0.05
    ob = link(bpy.data.objects.new(name, ld)); look_at(ob, loc, target); return ob

SHADOW = float(os.environ.get('SHADOW', '1.0'))
def shadow_spot(V, loc, target, energy=1800.0, angle=40):
    """Hard cool projector for the shadow thief: lights only the curtain, the pedestal and the floor."""
    ld = bpy.data.lights.new('ShadowKey', 'SPOT'); ld.energy = energy * SHADOW; ld.spot_size = math.radians(angle)
    ld.spot_blend = 0.35; ld.color = (0.78, 0.84, 1.0); ld.shadow_soft_size = 0.004
    bpy.data.objects['VaultDoor'].hide_render = True          # metal shows no shadow: the curtain is the screen
    ob = link(bpy.data.objects.new('ShadowKey', ld)); look_at(ob, loc, target); ob.visible_glossy = False
    if hasattr(ob, 'light_linking'):
        col = bpy.data.collections.new('ShadowReceivers')
        for o in [bpy.data.objects['Curtain'], bpy.data.objects['VaultDoor']]: col.objects.link(o)
        ob.light_linking.receiver_collection = col
    return ob

def lights_vault():
    ms = spot('Museum', (0.0, -0.05, 0.9), 60 * KEY, 22)                               # top spot
    ms.visible_glossy = False                                                           # no blown cap top
    area('RimL', (-0.5, 0.45, 0.45), 0.6, 40, (1, 0.08, 0.07))                         # red rims from behind
    area('RimR', (0.55, 0.4, 0.25), 0.6, 30, (1, 0.1, 0.08))
    area('Fill', (0.4, -0.8, 0.3), 1.0, 6 * KEY, (1, 0.8, 0.75))
    area('CurtainWash', (0, 0.3, 0.9), 1.5, WASH, (0.55, 0.66, 1.0), target=(0, 0.9, 0.1))
    backlight()

def backlight():
    """Backlight for the lipstick on the platform: a hot rim from behind + a glow on the curtain behind it."""
    b = area('Back', (0.03, 0.16, 0.045), 0.30, 5 * BACK, (1, 0.6, 0.5), target=(0, 0, 0.05))
    if hasattr(b, 'light_linking'):        # rim on the lipstick only: no hot spot on the platform top
        col = bpy.data.collections.get('LipstickOnly') or bpy.data.collections.new('LipstickOnly')
        for o in [LS] + list(LP.values()):
            if o.name not in col.objects: col.objects.link(o)
        b.light_linking.receiver_collection = col
    h = spot('Halo', (0.0, 0.10, 0.0), 40 * BACK, 18, (1, 0.3, 0.22), target=(0, 0.9, 0.22))
    for o in (b, h):
        if hasattr(o, 'visible_camera'): o.visible_camera = False

def lights_macro(target=(0, 0, 0.05)):
    k = area('Key', (-0.25, -0.3, 0.3), 0.7, 3.5 * KEY, (1, 0.86, 0.78), target)
    k.visible_glossy = False          # lacquer facets reflect only the thin strip and the rims (stays black)
    area('RimL', (-0.25, 0.25, 0.2), 0.3, 18, (1, 0.08, 0.07), target)
    area('RimR', (0.28, 0.2, 0.25), 0.3, 22, (1, 0.12, 0.1), target)
    for nm, pos in (('StripL', (-0.18, -0.16, 0.10)), ('StripR', (0.20, -0.12, 0.09))):   # long thin strips: clean lines in gold
        st = area(nm, pos, 0.02, 0.5 * KEY, (1, 0.92, 0.85), target)
        st.data.shape = 'RECTANGLE'; st.data.size = 0.012; st.data.size_y = 0.40
        if hasattr(st, 'light_linking'):     # gold only: the lacquer facets stay black
            col = bpy.data.collections.get('GoldOnly') or bpy.data.collections.new('GoldOnly')
            for k in ('band', 'collar', 'capband', 'word', 'capword'):
                if LP[k].name not in col.objects: col.objects.link(LP[k])
            st.light_linking.receiver_collection = col
    area('CurtainWash', (0, 0.3, 0.9), 1.5, WASH, (0.55, 0.66, 1.0), target=(0, 0.9, 0.1))

texture(M['velvet'], 'velour_velvet', 6.0, (0.05, 0.004, 0.006, 1), 0.5)
# plinth: plain black stone (the marble maps showed box-projection seams)
# glossy black reads better than the satin maps
# texture(M['glove'], 'crepe_satin', 20.0, (0.03, 0.03, 0.035, 1), 0.3)

# ------------------------------------------------------------------ CAMERA
cd = bpy.data.cameras.new('Cam'); cd.lens = 50; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24 * 1.5
cam = link(bpy.data.objects.new('Cam', cd)); sc.camera = cam
cd.clip_start = 0.005
def dof(dist, fstop):
    cd.dof.use_dof = True; cd.dof.focus_distance = dist; cd.dof.aperture_fstop = fstop
def place_cam(pos, tgt, lens, fstop=4.0, focus=None):
    cd.lens = lens; look_at(cam, pos, tgt)
    dof(focus if focus else (Vector(tgt) - Vector(pos)).length, fstop)

# ------------------------------------------------------------------ SHOTS (each: build set, return animate(f))
DOME_Z = 0.0
HAND_PATH = [Vector(p) for p in [(0.42, -0.55, 0.20), (0.22, -0.34, 0.16), (0.10, -0.20, 0.135), (0.05, -0.10, 0.12)]]
def path_point(t):
    t = min(1, max(0, t)) * (len(HAND_PATH) - 1); i = min(int(t), len(HAND_PATH) - 2); u = t - i
    p0 = HAND_PATH[max(0, i - 1)]; p1 = HAND_PATH[i]; p2 = HAND_PATH[i + 1]; p3 = HAND_PATH[min(len(HAND_PATH) - 1, i + 2)]
    return 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3)
CLEAR = []
for _i in range(61):                     # path points plus the whole hand volume around them (fingers ahead, palm below)
    _p = path_point(_i / 60); _d = (path_point(min(1, _i / 60 + 0.02)) - path_point(max(0, _i / 60 - 0.02))).normalized()
    CLEAR += [_p, _p + _d * 0.05, _p + _d * 0.09, _p - Vector((0, 0, 0.03)), _p - _d * 0.06]

def shot_vault():
    V = build_vault(); build_lasers(CLEAR, front=-0.2); lights_vault(); lipstick_state()
    def anim(f):
        u = ease(f / 89)
        place_cam(vlerp((0.04, -0.70, 0.13), (0.01, -0.32, 0.085), u), (0, 0, 0.055), 50, 2.8)
    return anim

def shot_glove():
    """No hands: a tight, low orbit on the lipstick through the lasers (the calm before it vanishes)."""
    V = build_vault(); build_lasers(); lights_vault(); lipstick_state()
    shadow_spot(V, (0.10, -0.85, 0.10), (0.0, 1.2, 0.25))
    def anim(f):
        k = ease(f / 104)
        a_ = math.radians(lerp(-40, -15, k))
        pos = Vector((0.42 * math.sin(a_), -0.42 * math.cos(a_), lerp(0.03, 0.05, k)))
        place_cam(pos, (0, 0, 0.04), 70, 4.0)
    return anim

PINCH_FWD = Vector((-0.35, 0.15, -1)).normalized()   # pinch from above, back of the hand toward the camera
def pinch_from_above(g, c, gap, open_=0.0, approach=Vector((0, 0, 0))):
    c = Vector(c) + approach
    g.pose(wrist_matrix(c - PINCH_FWD * 0.115 + Vector((0, -0.02, 0)), PINCH_FWD, (0, -1, 0.2)), c, (-1, 0, 0), gap,
           curl=0.45, open_=open_)

def shot_heist():
    V = build_vault(); build_lasers(CLEAR, front=-0.08); lights_vault(); lipstick_state()
    shadow_spot(V, (-0.04, -0.70, 0.03), (0.0, 0.95, 0.25), energy=1500.0, angle=34)
    def anim(f):
        # no hands: slow push in, the mist rolls in (comp) and the lipstick is gone at frame 66
        up = 0.0                                                    # no hands: the lipstick stays until the mist takes it
        gone = f >= 66                                              # the mist hides the vanish (comp)
        for o in [LS] + list(LP.values()): o.hide_render = gone
        k = ease(seg(f, 0, 50))   # push in for the steal
        place_cam(vlerp((0.0, -0.56, 0.12), (0.015, -0.40, 0.11), k),
                  vlerp(Vector((0, 0, 0.085)), Vector((0.01, 0, 0.075 + up * 0.7)), k), 55, 5.6)
    return anim

def shot_uncap():
    V = build_vault(); macro_set(V)
    lights_macro()
    LS.rotation_euler = (0, 0, math.radians(20))
    def anim(f):
        k = ease(seg(f, 10, 64))                                       # slow-motion pop: the cap rises and turns
        lipstick_state(cap=k * 0.045, cap_tilt=k * 0.06)
        for n in ('cap', 'capband', 'capword'): LP[n].rotation_euler.z += k * math.radians(35)
        a_ = math.radians(lerp(-18, 6, ease(f / 74)))
        pos = Vector((0.21 * math.sin(a_), -0.21 * math.cos(a_), 0.05 + k * 0.02))     # tight on the separation
        place_cam(pos, (0, 0, 0.048 + k * 0.02), 70, 4.0)
    return anim

def shot_twist():
    V = build_vault(); macro_set(V)
    lights_macro((0, 0, 0.065))
    def anim(f):
        b = ease(seg(f, 8, 100)); lipstick_state(bullet=b, show_cap=False)
        LS.rotation_euler = (0, 0, math.radians(lerp(-60, -8, ease(f / 119))))
        LP['base'].rotation_euler = (0, 0, math.radians(-200 * b))   # the twist
        tip = (lerp(BULLET_REST, BULLET_UP, b) + 22 * mm)
        z = lerp(0.050, tip - 0.012, ease(f / 119))
        a_ = math.radians(lerp(10, -12, ease(f / 119)))
        dd = lerp(0.21, 0.16, ease(f / 119))
        place_cam((dd * math.sin(a_), -dd * math.cos(a_), z + 0.012), (0, 0, z), 100, 4.0)
        cd.dof.focus_distance = (Vector((0, 0, tip - 0.01)) - cam.location).length   # focus on the bullet
    return anim

def shot_lips():
    V = build_vault()
    macro_set(V)
    if os.environ.get('HEAD', '1') == '1':           # CC0 head + grafted lips (default)
        from head import Head
        L = Lips(ROUGE, link, mesh=False); Hd = Head(link, L); L.contact = Hd.contact
    else:
        L = Lips(ROUGE, link)
    lipstick_state(bullet=1.0, show_cap=False)
    # seductive low key: hard warm key camera-left and above (6:1), one gloss streak on the lower lip, cool rim
    t = (0, -0.01, -0.004)
    area('Key', (-0.24, -0.30, 0.20), 0.10, 2.6 * LIPS_LIGHT, (1, 0.82, 0.66), t)
    st = area('Strip', (0.03, -0.32, 0.05), 0.10, 0.9 * LIPS_LIGHT, (1, 0.95, 0.9), (0, -0.012, -0.010))
    st.data.shape = 'RECTANGLE'; st.data.size = 0.40; st.data.size_y = 0.06; st.visible_diffuse = False   # specular only
    area('RimR', (0.22, 0.12, 0.06), 0.08, 0.7 * LIPS_LIGHT, (0.65, 0.78, 1.0), t)                  # cool rim: chin, cupid's bow
    area('Fill', (0.10, -0.30, -0.05), 0.30, 0.04 * LIPS_LIGHT, (1, 0.85, 0.8), t)
    LT = LIPSTICK_TIP - 1.5 * mm
    # flesh, not plastic: the bullet presses a soft dent into the lip (displace along the normal, sphere falloff)
    dent = link(bpy.data.objects.new('Dent', None)); dent.scale = (0.007,) * 3
    dtex = bpy.data.textures.new('DentT', 'BLEND'); dtex.progression = 'QUADRATIC_SPHERE'
    press_mod = None; part_key = None
    if os.environ.get('HEAD', '1') == '1':
        press_mod = Hd.ob.modifiers.new('Press', 'DISPLACE'); press_mod.texture = dtex
        press_mod.texture_coords = 'OBJECT'; press_mod.texture_coords_object = dent
        press_mod.direction = 'NORMAL'; press_mod.mid_level = 0.0; press_mod.strength = 0.0
        import numpy as np                                   # only the lip surface yields; fade out at the mouth line
        me = Hd.ob.data; n = len(me.vertices)
        def at(k):
            v = np.zeros(n)
            if k in me.attributes: me.attributes[k].data.foreach_get('value', v)
            return v
        w = np.clip(at('lip'), 0, 1) * (1 - np.clip(at('inner'), 0, 1)) * (1 - np.clip(at('teeth'), 0, 1))
        w *= np.clip(1 - 6.0 * np.clip(at('crease'), 0, 1), 0, 1) * (1 - np.clip(at('wet'), 0, 1))
        w[getattr(Hd, 'hide', np.zeros(n, bool))] = 0.0
        w[getattr(Hd, 'slit', np.zeros(n, bool))] = 0.0
        from mathutils import kdtree                         # keep 2.5-6 mm clear of the mouth line (hidden geometry sits behind it)
        sl = np.nonzero(getattr(Hd, 'slit', np.zeros(n, bool)))[0]
        if len(sl):
            kd = kdtree.KDTree(len(sl))
            for j, i in enumerate(sl): kd.insert(me.vertices[int(i)].co, j)
            kd.balance()
            for i in np.nonzero(w > 0.01)[0]:
                dmm = kd.find(me.vertices[int(i)].co)[2] * 1000
                w[i] *= min(1.0, max(0.0, (dmm - 2.5) / 3.5))
        vg = Hd.ob.vertex_groups.new(name='press')
        for i in np.nonzero(w > 0.01)[0]: vg.add([int(i)], float(w[i]), 'REPLACE')
        press_mod.vertex_group = 'press'
        # lips part: lower lip down 2.5 mm, upper up 1 mm, corners stay closed; the inner roll goes dark (head.py)
        import head as HM
        Hd.ob.shape_key_add(name='Basis'); kp = Hd.ob.shape_key_add(name='Part', from_mix=False)
        co = np.empty(n * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
        xm = co[:, 0] * 1e3; zm = co[:, 2] * 1e3
        dz = zm - np.interp(xm, Hd.xs, Hd.M[0])
        ss = lambda u: np.clip(u, 0, 1) ** 2 * (3 - 2 * np.clip(u, 0, 1))
        across = np.clip(1 - (np.abs(xm) / (HM.LM.W - 5)) ** 2, 0, 1)      # lens-shaped opening, corners closed
        up_w = across * (dz >= 0) * (1 - ss((dz - 8) / 14))
        lo_w = across * (dz < 0) * (1 - ss((-dz - 10) / 18))
        d = np.zeros_like(co)
        d[:, 2] += up_w * 0.0010 - lo_w * 0.0025
        d[:, 1] += lo_w * 0.0005
        sl = getattr(Hd, 'slit', np.zeros(n, bool))
        d[sl, 1] += np.maximum(across[sl], 0.6) * 0.0060                   # the touching edges roll inward, into the dark
        kp.data.foreach_set('co', (co + d).ravel())
        part_key = kp
        # dark mouth interior: a curved black sheet just behind the lip line (hides the rolled-in edges)
        bm = bmesh.new(); Wm = HM.LM.W - 7; rows = []
        for zi in range(9):
            row = []
            for xi in range(41):
                x = -Wm + 2 * Wm * xi / 40; z = float(np.interp(x, Hd.xs, Hd.M[0])) + (-7 + 14 * zi / 8)
                row.append(bm.verts.new((x * 1e-3, (x * x / 105.0 - 2.0) * 1e-3, z * 1e-3)))
            rows.append(row)
        for r1, r2 in zip(rows, rows[1:]):
            for i in range(40): bm.faces.new((r1[i], r1[i + 1], r2[i + 1], r2[i]))
        mm_ = bpy.data.meshes.new('MouthDark'); bm.to_mesh(mm_); bm.free()
        md = link(bpy.data.objects.new('MouthDark', mm_))
        dm = bpy.data.materials.new('MouthDark'); dm.use_nodes = True
        dm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.004, 0.0008, 0.001, 1)
        dm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 1.0
        dm.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.0
        md.data.materials.append(dm)
    def place_ls(contact, axis, press=1.0):
        LS.matrix_world = Matrix.Translation(contact - Vector(axis).normalized() * LT) @ frame_from_axes(axis, (0, -1, 0))
        dent.location = contact
        if press_mod: press_mod.strength = -0.0022 * float(os.environ.get('PRESS', '1')) * max(0.0, min(1.0, press))
    U0, U1 = -21.0, 21.0   # stroke range (mm)
    def anim(f):
        # 0-8 approach, 8-46 lower lip L->R, 46-54 switch, 54-92 upper lip R->L, 92-104 away, 100-126 lips part
        ax_low = Vector((-0.75, 0.35, 0.45)); ax_up = Vector((-0.75, 0.35, -0.45))
        if f < 8:
            place_ls(L.contact(U0, True) - ax_low.normalized() * 0.05 * (1 - ease_out(f / 8)), ax_low, seg(f, 5, 8)); xl, xu = -0.03, 0.03
        elif f < 46:
            x = lerp(U0, U1, ease(seg(f, 8, 46))); place_ls(L.contact(x, True), ax_low); xl, xu = x * mm, 0.03
        elif f < 54:
            t = ease(seg(f, 46, 54)); c = L.contact(U1, True).lerp(L.contact(U1, False), t) - Vector((0, 0.012, 0)) * math.sin(t * math.pi)
            place_ls(c, ax_low.lerp(ax_up, t), 1 - math.sin(t * math.pi)); xl, xu = 0.03, 0.03
        elif f < 92:
            x = lerp(U1, U0, ease(seg(f, 54, 92))); place_ls(L.contact(x, False), ax_up); xl, xu = 0.03, x * mm
        else:
            t = ease(seg(f, 92, 106)); place_ls(L.contact(U0, False) - ax_up.normalized() * 0.20 * t, ax_up, 1 - seg(f, 92, 96)); xl, xu = 0.03, -0.03
        LS.hide_render = f >= 106
        for k_, o in LP.items(): o.hide_render = f >= 106 or k_ in ('cap', 'capband', 'capword')
        if part_key:                                          # slow breath, then the lips part and hold
            part_key.value = 0.06 + 0.05 * math.sin(f / 30 * 2 * math.pi / 0.9) + 0.9 * ease(seg(f, 100, 126))
        L.XL.outputs[0].default_value = xl; L.XU.outputs[0].default_value = xu
        a_ = math.radians(15)                                  # 15 deg off-axis, 5 deg below the mouth line, 100 mm
        d = lerp(0.285, 0.272, ease(f / 134))                  # slow push-in; both corners in frame, no nose
        place_cam((d * math.sin(a_), -0.01 - d * math.cos(a_), -0.024), (0.0, -0.010, -0.023), 100, 8.0)
        cd.dof.focus_distance = (Vector((0.0, -0.011, 0.0)) - cam.location).length   # focus on the lip front
    return anim

def shot_evidence():
    V = build_vault(); build_lasers(CLEAR); lights_vault(); LS.hide_render = True
    for ob in LP.values(): ob.hide_render = True
    build_kiss_decal(angle=-0.15)
    for n in ('RimL', 'RimR'): bpy.data.objects[n].data.energy *= 0.35
    bpy.data.objects['Museum'].data.shadow_soft_size = 0.35; bpy.data.objects['Museum'].data.energy *= 0.35
    for n in ('Museum', 'Fill'): bpy.data.objects[n].visible_glossy = False     # no blown reflections on the pedestal
    def anim(f):
        u = ease(f / 59)
        place_cam(vlerp((-0.10, -0.36, 0.30), (-0.05, -0.20, 0.20), u), vlerp((0, 0, 0.01), (0, -0.005, 0.0), u), 70, 4.0)
    return anim

def shot_endcard():
    lights_macro((0, 0, 0.05)); sc.render.film_transparent = True
    lipstick_state(bullet=1.0, show_cap=False)
    LS.rotation_euler = (0, math.radians(0), math.radians(-25))
    def anim(f):
        place_cam((0.0, -0.25, 0.05), (0, 0, 0.044), 85, 11.0)
    return anim

anim = globals()['shot_' + a.shot]()

# ------------------------------------------------------------------ RENDER SETTINGS
sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'
cy.samples = a.samples; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.03
cy.use_denoising = True
try: cy.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
cy.max_bounces = 8; cy.transmission_bounces = 8; cy.glossy_bounces = 4; cy.diffuse_bounces = 2
cy.caustics_reflective = False; cy.caustics_refractive = False
cy.seed = 0; cy.use_animated_seed = False
sc.render.use_persistent_data = True
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, a.pct
sc.render.fps = FPS
vs = sc.view_settings; vs.exposure = EXPOSURE
try: vs.view_transform = 'Standard'; vs.look = 'None'
except TypeError: pass
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'

if a.save: anim(a.start); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.save))
os.makedirs(a.out, exist_ok=True)
for f in range(a.start, min(END, NF - 1) + 1, a.step):
    path = os.path.join(a.out, f'f{f:04d}.png')
    if os.path.exists(path): continue
    t0 = time.time(); anim(f); bpy.context.view_layer.update(); sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print(f'{a.shot} frame {f} {time.time() - t0:.1f}s', flush=True)
