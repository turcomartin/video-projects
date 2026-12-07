"""Dunkin' box + 6 donuts. Blender as a Python module (bpy 5.3), Cycles CPU. All renders are transparent PNG.

Two shots:
  --shot box   1080x1920. Box drops in, lid opens, 6 donuts inside. Frame 0 = 0.0 s in the edit. Frames 0-134.
               Floor is a shadow catcher, so the box keeps its shadow on any comp background.
  --shot rest  --donut N. 900x900 still: donut on a table, 3/4 view, own shadow. For the end card row.
  --shot spin  --donut N (0-5). 900x900. Donut does one 360 turn in SPIN_FRAMES frames. Frame 0 = face to camera.

  bv/bin/python blender/scene.py -- --shot box --start 0 --end 134 --out frames/box
  bv/bin/python blender/scene.py -- --shot spin --donut 2 --start 0 --end 44 --out frames/spin2
  bv/bin/python blender/scene.py -- --shot box --start 60 --end 60 --samples 16 --pct 50 --out preview

Frames that exist are skipped, so a stopped run resumes.
"""
import argparse, math, os, random, sys, time
import bpy, bmesh
from mathutils import Vector, Matrix, Euler

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument('--shot', default='box', choices=['box', 'boxend', 'spin', 'rest'])
ap.add_argument('--donut', type=int, default=0)
ap.add_argument('--start', type=int, default=0); ap.add_argument('--end', type=int, default=0)
ap.add_argument('--samples', type=int, default=32); ap.add_argument('--pct', type=int, default=100)
ap.add_argument('--out', default='frames'); ap.add_argument('--save', default='')
a = ap.parse_args(argv)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
mm = 0.001

# ------------------------------------------------------------------ PARAMETERS
FPS = 30
SPIN_FRAMES = 60                     # one turn = 2.0 s = 4 beats at 120 BPM
EXPOSURE = -0.35
WARM = os.environ.get('WARM', '1') == '1'  # warm tungsten-like light on the box (food looks better)
KEY_COL = (1, 0.80, 0.58) if WARM else (1, 0.95, 0.88)
FILL_COL = (1, 0.84, 0.66) if WARM else (1, 0.9, 0.85)
INNER_COL = (1, 0.70, 0.40) if WARM else (1, 0.8, 0.55)
BOX_EXP = float(os.environ.get('BOX_EXP', -1.5))  # box shot: measured with scripts/clip_check.py
BOXEND_EXP = float(os.environ.get('BOXEND_EXP', -1.1))  # end card still: the white box needs less light


def srgb(h):
    """'#rrggbb' -> linear RGBA."""
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c) + (1,)


ORANGE = srgb('#ef6a00')             # logo orange (from the official SVG)
PINK = srgb('#c63663')               # logo pink
BOX_WHITE = srgb('#ebe3d4')  # uncoated white paperboard
CARD = srgb('#d9c4a0')               # cardboard inside
DOUGH = srgb('#b8742e'); DOUGH_BAND = srgb('#e8c48a')
FROST = {
    'pink': srgb('#f06aa0'), 'choc': srgb('#3b1e10'), 'straw': srgb('#e94b86'),
    'vanilla': srgb('#f6ead6'),
}
SPRINKLES = [srgb(h) for h in ('#ffd23f', '#3fa7f5', '#ff5a5f', '#7ad151', '#ffffff', '#ff8c1a', '#b56cf0')]

# Slot order in the box (2 columns x 3 rows) = spin order in the edit.
DONUTS = [
    dict(name='Strawberry Frosted', frost='pink', sprinkles=True),
    dict(name='Chocolate Frosted', frost='choc', sprinkles=False),
    dict(name='Glazed', frost=None, glaze=True),
    dict(name='Boston Kreme', frost='choc', filled=True),
    dict(name='Vanilla Frosted', frost='vanilla', sprinkles=True),
    dict(name='Chocolate Sprinkles', frost='choc', sprinkles=True),
]

# ------------------------------------------------------------------ MATERIALS
def mat(name, color, rough=0.4, metal=0.0, coat=0.0, coat_rough=0.05, sss=0.0, spec=0.5):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    for k, v in (('Base Color', color), ('Roughness', rough), ('Metallic', metal),
                 ('Coat Weight', coat), ('Coat Roughness', coat_rough),
                 ('Subsurface Weight', sss), ('Subsurface Radius', (0.004, 0.002, 0.001)),
                 ('Specular IOR Level', spec)):
        if k in b.inputs: b.inputs[k].default_value = v
    return m


def bump(m, scale=900, strength=0.25, detail=6):
    """Fine noise bump (dough pores, frosting ripples)."""
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale
    n.inputs['Detail'].default_value = detail
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = strength
    bp.inputs['Distance'].default_value = 0.0004
    nt.links.new(n.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


def paper(m, tone=0.1, strength=0.8):
    """Matte paperboard: fine fiber bump and a slight tone change (object coords)."""
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    fib = nt.nodes.new('ShaderNodeTexNoise'); fib.inputs['Scale'].default_value = 1200
    fib.inputs['Detail'].default_value = 8; fib.inputs['Roughness'].default_value = 0.7
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 6, 1)  # stretched = fibers
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], fib.inputs['Vector'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = strength
    bp.inputs['Distance'].default_value = 0.0006
    nt.links.new(fib.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    # tone: big soft noise multiplies the base color
    big = nt.nodes.new('ShaderNodeTexNoise'); big.inputs['Scale'].default_value = 14; big.inputs['Detail'].default_value = 6
    nt.links.new(tc.outputs['Object'], big.inputs['Vector'])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 1 - tone
    nt.links.new(big.outputs['Fac'], mr.inputs['Value'])
    mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'
    mul.inputs['Factor'].default_value = 1.0
    link = b.inputs['Base Color'].links
    if link: nt.links.new(link[0].from_socket, mul.inputs['A'])
    else: mul.inputs['A'].default_value = b.inputs['Base Color'].default_value
    nt.links.new(mr.outputs['Result'], mul.inputs['B'])
    nt.links.new(mul.outputs['Result'], b.inputs['Base Color'])
    return m


def dough_mat(name, glaze=False):
    """Brown top and bottom, pale band at the middle (object-local Z)."""
    m = mat(name, DOUGH, 0.88 if not glaze else 0.45, coat=0.45 if glaze else 0, coat_rough=0.25, sss=0.15,
            spec=0.2 if not glaze else 0.35)
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    noise = nt.nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 60
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = 0; mr.inputs['From Max'].default_value = 0.008
    absn = nt.nodes.new('ShaderNodeMath'); absn.operation = 'ABSOLUTE'
    add = nt.nodes.new('ShaderNodeMath'); add.operation = 'ADD'
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 0.004
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.25; ramp.color_ramp.elements[0].color = DOUGH_BAND
    ramp.color_ramp.elements[1].position = 0.85
    ramp.color_ramp.elements[1].color = DOUGH if not glaze else srgb('#c9894a')
    if glaze: ramp.color_ramp.elements[0].color = srgb('#efd3a0')
    nt.links.new(tc.outputs['Object'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], absn.inputs[0])
    nt.links.new(tc.outputs['Object'], noise.inputs['Vector'])
    nt.links.new(noise.outputs['Fac'], mul.inputs[0])
    nt.links.new(absn.outputs[0], add.inputs[0]); nt.links.new(mul.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], ramp.inputs['Fac'])
    # uneven browning: darker patches multiply the color
    br = nt.nodes.new('ShaderNodeTexNoise'); br.inputs['Scale'].default_value = 45; br.inputs['Detail'].default_value = 4
    nt.links.new(tc.outputs['Object'], br.inputs['Vector'])
    brm = nt.nodes.new('ShaderNodeMapRange'); brm.inputs['From Min'].default_value = 0.35
    brm.inputs['From Max'].default_value = 0.7; brm.inputs['To Min'].default_value = 0.72
    nt.links.new(br.outputs['Fac'], brm.inputs['Value'])
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
    mix.inputs['Factor'].default_value = 1.0
    nt.links.new(ramp.outputs['Color'], mix.inputs['A']); nt.links.new(brm.outputs['Result'], mix.inputs['B'])
    nt.links.new(mix.outputs['Result'], b.inputs['Base Color'])
    # pores (Voronoi dents) + crumb (noise), mixed into one height
    vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 420
    vo.inputs['Randomness'].default_value = 1.0
    cr = nt.nodes.new('ShaderNodeTexNoise'); cr.inputs['Scale'].default_value = 160; cr.inputs['Detail'].default_value = 10
    nt.links.new(tc.outputs['Object'], vo.inputs['Vector']); nt.links.new(tc.outputs['Object'], cr.inputs['Vector'])
    pm = nt.nodes.new('ShaderNodeMath'); pm.operation = 'MINIMUM'
    pr = nt.nodes.new('ShaderNodeMath'); pr.operation = 'MULTIPLY'; pr.inputs[1].default_value = 5
    nt.links.new(vo.outputs['Distance'], pr.inputs[0]); nt.links.new(pr.outputs[0], pm.inputs[0])
    pm.inputs[1].default_value = 1.0
    h = nt.nodes.new('ShaderNodeMath'); h.operation = 'ADD'
    nt.links.new(pm.outputs[0], h.inputs[0]); nt.links.new(cr.outputs['Fac'], h.inputs[1])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 1.0 if not glaze else 0.6
    bp.inputs['Distance'].default_value = 0.0025 if not glaze else 0.0015
    nt.links.new(h.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


M_FROST = {k: bump(mat('Frost_' + k, v, 0.38, coat=0.15, coat_rough=0.3, sss=0.1, spec=0.4), 120, 0.12, 4)
           for k, v in FROST.items()}
M_SPR = [mat(f'Spr{i}', c, 0.35, coat=0.5) for i, c in enumerate(SPRINKLES)]

# ------------------------------------------------------------------ DONUT MODEL
R_MAJOR, R_MINOR, FLAT = 30 * mm, 16 * mm, 0.78     # outer diameter about 92 mm


def ring_point(u, v, r, R=R_MAJOR, filled=False):
    """Torus (or filled bun) surface point. u around the ring, v around the tube; v=pi/2 is the top."""
    if filled:   # Boston Kreme: a flattened ball. u = azimuth, v from -pi/2 (bottom) to pi/2 (top)
        rr = 44 * mm + (r - R_MINOR)
        return Vector((rr * math.cos(v) * math.cos(u), rr * math.cos(v) * math.sin(u), rr * 0.55 * math.sin(v)))
    return Vector(((R + r * math.cos(v)) * math.cos(u), (R + r * math.cos(v)) * math.sin(u), FLAT * r * math.sin(v)))


def lumpy(u, v, seed, pole=False):
    """Small organic shape changes so no donut is a perfect torus. pole=True: fade out at the top (no pinch)."""
    k = math.cos(v) ** 2 if pole else 1
    return 1 + k * 0.035 * math.sin(3 * u + seed) + 0.02 * math.sin(7 * u + 2 * seed) * math.cos(v) + 0.015 * math.sin(2 * v + seed)


def grid_mesh(name, fn, nu, nv, closed_v):
    bm = bmesh.new(); rows = []
    for i in range(nu):
        rows.append([bm.verts.new(fn(i / nu * 2 * math.pi, j)) for j in range(nv)])
    for i in range(nu):
        a_, b_ = rows[i], rows[(i + 1) % nu]
        for j in range(nv if closed_v else nv - 1):
            k = (j + 1) % nv
            bm.faces.new((a_[j], b_[j], b_[k], a_[k]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob)
    return ob


def make_donut(spec, idx):
    seed = idx * 1.7 + 0.3; rnd = random.Random(idx * 11 + 5)
    filled = spec.get('filled', False)
    root = bpy.data.objects.new(f'Donut{idx}', None); sc.collection.objects.link(root)
    NU, NV = 160, 72
    if filled:
        body = grid_mesh(f'Dough{idx}', lambda u, j: ring_point(u, -math.pi / 2 + j / (NV - 1) * math.pi,
                         R_MINOR * lumpy(u, -math.pi / 2 + j / (NV - 1) * math.pi, seed, True), filled=True), NU, NV, False)
    else:
        body = grid_mesh(f'Dough{idx}', lambda u, j: ring_point(u, j / NV * 2 * math.pi,
                         R_MINOR * lumpy(u, j / NV * 2 * math.pi, seed)), NU, NV, True)
    body.data.materials.append(dough_mat(f'Dough{idx}', spec.get('glaze', False)))
    body.parent = root
    # Center the dough on z=0 so it rests on its bottom at z = -bottom.
    if spec.get('frost'):
        fm = M_FROST[spec['frost']]

        def edge(u):   # how far below the equator the icing reaches (radians), wavy drip line
            return 0.25 + 0.12 * math.sin(5 * u + seed) + 0.06 * math.sin(11 * u + 3 * seed) + 0.04 * math.sin(23 * u)

        def fpt(u, j):
            t = j / (NV - 1)
            if filled:
                lo = -edge(u) * 0.6 + 0.15        # cap on the top of the bun
                v = lo + (math.pi / 2 - lo) * t
                th = 1.6 * mm * min(1, (v - lo) / 0.18)
                return ring_point(u, v, R_MINOR * lumpy(u, v, seed, True) + th, filled=True)
            lo, hi = -edge(u), math.pi + edge(u + 1.3)
            v = lo + (hi - lo) * t
            th = 1.8 * mm * max(0.0, min(1, (v - lo) / 0.25, (hi - v) / 0.25)) ** 0.6
            return ring_point(u, v, R_MINOR * lumpy(u, v, seed) + th)
        fr = grid_mesh(f'Frost{idx}', fpt, NU, NV, False); fr.data.materials.append(fm); fr.parent = root
        if spec.get('sprinkles'):
            bm = bmesh.new(); mats = []
            for _ in range(170):
                u = rnd.uniform(0, 2 * math.pi)
                v = rnd.uniform(0.2, math.pi - 0.2)
                p = ring_point(u, v, R_MINOR * lumpy(u, v, seed) + 2.2 * mm)
                q = ring_point(u, v + 0.01, R_MINOR * lumpy(u, v + 0.01, seed) + 2.2 * mm)
                s = ring_point(u + 0.01, v, R_MINOR * lumpy(u + 0.01, v, seed) + 2.2 * mm)
                tu, tv = (s - p).normalized(), (q - p).normalized(); n = tu.cross(tv).normalized()
                ang = rnd.uniform(0, math.pi); d = (tu * math.cos(ang) + tv * math.sin(ang)).normalized()
                side = n.cross(d).normalized()
                L, rad = rnd.uniform(4.5, 6.5) * mm, 0.8 * mm
                m4 = Matrix((side.to_4d(), d.to_4d(), n.to_4d(), (0, 0, 0, 1))).transposed()
                m4.translation = p
                ret = bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=rad, radius2=rad, depth=L,
                                            matrix=m4 @ Matrix.Rotation(math.pi / 2, 4, 'X'))
                mi = rnd.randrange(len(M_SPR))
                for f in {f for vv in ret['verts'] for f in vv.link_faces}: f.material_index = mi
            me = bpy.data.meshes.new(f'Spr{idx}'); bm.to_mesh(me); bm.free()
            for m_ in M_SPR: me.materials.append(m_)
            for p_ in me.polygons: p_.use_smooth = True
            so = bpy.data.objects.new(f'Spr{idx}', me); sc.collection.objects.link(so); so.parent = root
            bev = so.modifiers.new('B', 'BEVEL'); bev.width = 0.35 * mm; bev.segments = 2
    return root


BOTTOM = FLAT * R_MINOR              # dough half height


# ------------------------------------------------------------------ BOX MODEL
BX, BY, BZ = 312 * mm, 214 * mm, 62 * mm      # 3 columns x 2 rows. Lid hinges on the long back edge (as the real box)
WALL = 2.5 * mm


def open_box(name, x, y, z, m_out, m_in, flip=False):
    """Box without a top (flip: without a bottom, for the lid). Origin at the open edge center (lid) or bottom center."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=(x, y, z), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(0, 0, (-z / 2 if flip else z / 2)), verts=bm.verts)
    top = [f for f in bm.faces if (f.normal.z > 0.9 if not flip else f.normal.z < -0.9)]
    bmesh.ops.delete(bm, geom=top, context='FACES')
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(m_out); me.materials.append(m_in)
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob)
    so = ob.modifiers.new('S', 'SOLIDIFY'); so.thickness = WALL; so.offset = -1
    so.material_offset = 1; so.material_offset_rim = 1; so.use_even_offset = True
    bv = ob.modifiers.new('B', 'BEVEL'); bv.width = 1.2 * mm; bv.segments = 3; bv.limit_method = 'ANGLE'
    return ob


def logo_mat():
    """White card with the official logo printed on it (PNG made from public/logo-source.svg)."""
    m = mat('LidPrint', BOX_WHITE, 0.7, coat=0.08, coat_rough=0.35, spec=0.3)
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    img = nt.nodes.new('ShaderNodeTexImage')
    img.image = bpy.data.images.load(os.path.join(ROOT, 'public', 'logo-2400.png'))
    img.extension = 'CLIP'
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    mix.inputs['A'].default_value = BOX_WHITE
    nt.links.new(img.outputs['Alpha'], mix.inputs['Factor'])
    nt.links.new(img.outputs['Color'], mix.inputs['B'])
    nt.links.new(mix.outputs['Result'], b.inputs['Base Color'])
    return paper(m)


def liner_mat():
    m = mat('Liner', BOX_WHITE, 0.88, spec=0.3)
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'DIAGONAL'
    wv.inputs['Scale'].default_value = 4.0; wv.inputs['Distortion'].default_value = 6.0
    wv.inputs['Detail'].default_value = 0.0
    ramp = nt.nodes.new('ShaderNodeValToRGB'); cr = ramp.color_ramp; cr.interpolation = 'CONSTANT'
    cr.elements[0].position = 0.0; cr.elements[0].color = BOX_WHITE
    cr.elements[1].position = 0.30; cr.elements[1].color = srgb('#f39ac0')
    e = cr.elements.new(0.50); e.color = BOX_WHITE
    e = cr.elements.new(0.75); e.color = srgb('#f59a4a')
    nt.links.new(tc.outputs['UV'], wv.inputs['Vector'])
    nt.links.new(wv.outputs['Fac'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    return paper(m, 0.05, 0.25)


def build_box():
    m_or = paper(mat('BoxWhite', BOX_WHITE, 0.82, spec=0.3))
    m_card = bump(mat('Card', srgb('#cfc5b6'), 0.85), 400, 0.1)
    tray = open_box('Tray', BX, BY, BZ, m_or, m_card)
    # printed liner on the floor: pink and orange on white (the real box has a pink/orange print inside)
    bpy.ops.mesh.primitive_plane_add(size=1); ln = bpy.context.object; ln.name = 'Liner'
    ln.scale = (BX - 2 * WALL - 1 * mm, BY - 2 * WALL - 1 * mm, 1); bpy.ops.object.transform_apply(scale=True)
    ln.location.z = WALL + 0.2 * mm; ln.parent = tray; ln.data.materials.append(liner_mat())
    # Lid: hinge at the back edge (+Y), at the top of the tray
    hinge = bpy.data.objects.new('Hinge', None); sc.collection.objects.link(hinge)
    hinge.location = (0, BY / 2, BZ)
    lid = open_box('Lid', BX + 2 * WALL + 0.5 * mm, BY + 2 * WALL + 0.5 * mm, 16 * mm, m_or, m_card, flip=True)
    lid.parent = hinge; lid.location = (0, -BY / 2, 16 * mm)
    # Lid top print: logo plane, slightly above the lid top
    bpy.ops.mesh.primitive_plane_add(size=1); pr = bpy.context.object; pr.name = 'LidPrint'
    pr.scale = (BX - 4 * mm, BY - 4 * mm, 1); bpy.ops.object.transform_apply(scale=True)
    # UV: logo centered, reads left to right across the short side, 82 % of the width
    uv = pr.data.uv_layers.active.data
    aspect = 352.85 / 68.356
    Lw, Lh = 0.62 * BX, 0.62 * BX / aspect
    for poly in pr.data.polygons:
        for li in poly.loop_indices:
            co = pr.data.vertices[pr.data.loops[li].vertex_index].co
            uv[li].uv = (0.5 + co.x / Lw, 0.5 + co.y / Lh)
    pr.data.materials.append(logo_mat())
    pr.parent = hinge; pr.location = (0, -BY / 2, 16 * mm + 0.15 * mm)
    # Donut slots
    donuts = []
    for i, spec in enumerate(DONUTS):
        col, row = i % 3, i // 3
        d = make_donut(spec, i)
        d.location = ((col - 1) * 100 * mm, (0.5 - row) * 100 * mm, WALL + BOTTOM + 0.7 * mm)
        d.rotation_euler = (0, 0, random.Random(i).uniform(0, 6.28))
        d.parent = tray
        donuts.append(d)
    return tray, hinge, donuts


# ------------------------------------------------------------------ LIGHT
world = bpy.data.worlds.new('W'); sc.world = world; world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (0.05, 0.045, 0.04, 1)
world.node_tree.nodes['Background'].inputs[1].default_value = 0.25


def area(name, loc, size, energy, color=(1, 1, 1), target=(0, 0, 0.03)):
    ld = bpy.data.lights.new(name, 'AREA'); ld.size = size; ld.energy = energy; ld.color = color
    ob = bpy.data.objects.new(name, ld); sc.collection.objects.link(ob); ob.location = loc
    d = Vector(target) - Vector(loc); ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    ob.visible_camera = False   # never see the softbox itself; reflections stay
    return ob


cd = bpy.data.cameras.new('Cam')
cam = bpy.data.objects.new('Cam', cd); sc.collection.objects.link(cam); sc.camera = cam


def ease(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)
def eout(t): t = min(1, max(0, t)); return 1 - (1 - t) ** 3
def lerp(x, y, t): return x + (y - x) * t


def look(pos, tgt):
    cam.location = pos; cam.rotation_euler = (Vector(tgt) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()


BOX_FRAMES = 150                      # 5.0 s

if a.shot in ('box', 'boxend'):
    W, H = (1080, 1920) if a.shot == 'box' else (1200, 1200)
    tray, hinge, donuts = build_box()
    if a.shot == 'box':
        # Cinematic set: dark glossy table, dark world, lights that come up from black.
        world.node_tree.nodes['Background'].inputs[1].default_value = 0.0
        bpy.ops.mesh.primitive_plane_add(size=8); floor = bpy.context.object; floor.name = 'Table'
        tm = bump(mat('Table', srgb('#1b100a'), 0.32, coat=0.6, coat_rough=0.12), 60, 0.05, 4)
        # the table falls off into black away from the box (no bright far edge behind it)
        nt = tm.node_tree; bs = nt.nodes['Principled BSDF']
        tc = nt.nodes.new('ShaderNodeTexCoord'); ln = nt.nodes.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'
        mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.35; mr.inputs['From Max'].default_value = 0.9
        mr.inputs['To Min'].default_value = 1.0; mr.inputs['To Max'].default_value = 0.0
        mc = nt.nodes.new('ShaderNodeMix'); mc.data_type = 'RGBA'; mc.inputs['A'].default_value = (0, 0, 0, 1)
        mc.inputs['B'].default_value = srgb('#1b100a')
        nt.links.new(tc.outputs['Object'], ln.inputs[0]); nt.links.new(ln.outputs['Value'], mr.inputs['Value'])
        nt.links.new(mr.outputs['Result'], mc.inputs['Factor']); nt.links.new(mc.outputs['Result'], bs.inputs['Base Color'])
        nt.links.new(mr.outputs['Result'], bs.inputs['Coat Weight'])
        sp = nt.nodes.new('ShaderNodeMath'); sp.operation = 'MULTIPLY'; sp.inputs[1].default_value = 0.5
        nt.links.new(mr.outputs['Result'], sp.inputs[0]); nt.links.new(sp.outputs[0], bs.inputs['Specular IOR Level'])
        floor.data.materials.append(tm)
    else:
        bpy.ops.mesh.primitive_plane_add(size=6); floor = bpy.context.object; floor.is_shadow_catcher = True
    key = area('Key', (-0.4, -0.3, 0.7), 0.7, 22, KEY_COL)
    fill = area('Fill', (0.55, -0.5, 0.3), 1.0, 4, FILL_COL)
    rimo = area('RimO', (0.45, 0.65, 0.25), 0.8, 14, (1, 0.5, 0.15))
    rimp = area('RimP', (-0.5, 0.6, 0.22), 0.8, 11, (1, 0.3, 0.6))
    # warm light inside the box: comes up as the lid opens
    inner = area('Inner', (0, -0.02, BZ * 1.6), 0.2, 0, INNER_COL, (0, 0, 0)); inner.data.size_y = 0.14
    inner.data.shape = 'RECTANGLE'; inner.data.size = 0.28
    inner.parent = tray
    cd.lens = 50
    cd.dof.use_dof = True; cd.dof.aperture_fstop = 2.8 if a.shot == 'box' else 8
    focus = bpy.data.objects.new('Focus', None); sc.collection.objects.link(focus); cd.dof.focus_object = focus
    E = {k: o.data.energy for k, o in (('key', key), ('fill', fill), ('rimo', rimo), ('rimp', rimp))}

    def apply(f):
        """Frame 0 = 0.0 s. 0-1.2 s: rim lights then key come up from black (box 'shows up'), slow low dolly.
        1.8-3.2 s: lid opens slowly, inner glow. 2.6-5.0 s: crane up and look into the box, focus on donuts."""
        t = f / FPS if a.shot == 'box' else 5.0
        rim_up = ease(t / 0.8); key_up = ease((t - 0.4) / 1.0)
        rimo.data.energy = E['rimo'] * rim_up; rimp.data.energy = E['rimp'] * rim_up
        key.data.energy = E['key'] * key_up; fill.data.energy = E['fill'] * key_up
        o = ease((t - 1.8) / 1.4)
        hinge.location = tray.location + Vector((0, BY / 2, BZ))
        hinge.rotation_euler = (-math.radians(112) * o, 0, 0)
        inner.data.energy = 0.5 * ease((t - 2.0) / 0.8)
        if a.shot == 'boxend':
            el = math.radians(40); dist = 0.86; tgt = Vector((0, 0.02, 0.06))
            pos = tgt + Vector((-math.sin(0.42) * math.cos(el) * dist, -math.cos(0.42) * math.cos(el) * dist, math.sin(el) * dist))
            cd.lens = 55; focus.location = tgt; look(pos, tgt); return
        # camera: low (10 deg) and close, side drift; then crane to 62 deg looking down into the box
        c1 = ease(t / 2.6); c2 = ease((t - 2.4) / 2.6)
        el = math.radians(lerp(lerp(9, 16, c1), 62, c2))
        dist = lerp(lerp(0.95, 0.82, c1), 0.86, c2)
        az = lerp(lerp(-0.35, -0.12, c1), 0.0, c2)
        tgt = Vector((0, lerp(0.0, -0.01, c2), lerp(0.035, 0.03, c2)))
        pos = tgt + Vector((math.sin(az) * math.cos(el) * dist, -math.cos(az) * math.cos(el) * dist, math.sin(el) * dist))
        look(pos, tgt)
        focus.location = Vector((0, lerp(-BY / 2, -0.02, c2), lerp(BZ, 0.03, c2)))   # front edge, then donuts
elif a.shot == 'rest':
    # End card: donut lies on a table, 3/4 view from above, soft shadow (shadow catcher). One still per donut.
    W, H = 900, 900
    d = make_donut(DONUTS[a.donut], a.donut)
    d.location = (0, 0, BOTTOM + 0.5 * mm); d.rotation_euler = (0, 0, 0.6 + a.donut * 1.1)
    bpy.ops.mesh.primitive_plane_add(size=3); fl = bpy.context.object; fl.is_shadow_catcher = True
    tg = (0, 0, BOTTOM)
    area('Key', (-0.2, -0.25, 0.45), 0.5, 7, (1, 0.97, 0.92), tg)
    area('Fill', (0.35, -0.3, 0.1), 0.5, 2, (1, 0.92, 0.88), tg)
    area('RimO', (0.3, 0.3, 0.15), 0.3, 5, (1, 0.5, 0.15), tg)
    area('RimP', (-0.3, 0.3, 0.12), 0.3, 4, (1, 0.3, 0.6), tg)
    cd.lens = 130
    el = math.radians(32)
    look(Vector((0, -math.cos(el) * 0.62, math.sin(el) * 0.62 + BOTTOM)), Vector(tg))

    def apply(f):
        pass
else:
    # Spin: each donut has its own camera move (slight variations, one idea each). SPIN_FRAMES per donut.
    W, H = 900, 900
    k = a.donut
    d = make_donut(DONUTS[k], k)
    key = area('Key', (-0.25, -0.35, 0.3), 0.45, 6, (1, 0.97, 0.92), (0, 0, 0))
    area('Fill', (0.35, -0.3, -0.05), 0.5, 2, (1, 0.92, 0.88), (0, 0, 0))
    area('RimO', (0.3, 0.3, 0.15), 0.3, 7, (1, 0.5, 0.15), (0, 0, 0))
    area('RimP', (-0.3, 0.3, 0.1), 0.3, 6, (1, 0.3, 0.6), (0, 0, 0))
    cd.lens = 130
    cd.dof.use_dof = True; cd.dof.aperture_fstop = 2.8; cd.dof.focus_object = d

    def orbit(dist, el, az, tgt=(0, 0, 0)):
        t_ = Vector(tgt)
        return t_ + Vector((math.sin(az) * math.cos(el) * dist, -math.cos(az) * math.cos(el) * dist, math.sin(el) * dist)), t_

    def apply(f):
        u = min(1, f / (SPIN_FRAMES - 1))
        e = ease(u)                                       # spin with a slow start and end
        stand = Matrix.Rotation(math.radians(68), 4, 'X')  # top of the donut to the camera
        roll = 0.0
        if k == 0:    # hero push-in, straight on
            R = Matrix.Rotation(2 * math.pi * e, 4, 'Z') @ stand
            pos, tgt = orbit(lerp(0.78, 0.56, ease(u)), math.radians(4), 0)
        elif k == 1:  # low angle, camera orbits against the spin
            R = Matrix.Rotation(2 * math.pi * e, 4, 'Z') @ stand
            pos, tgt = orbit(0.62, math.radians(-14), lerp(0.6, -0.6, ease(u)))
        elif k == 2:  # crane from above to the front, donut lies flat and turns (glaze highlights move)
            R = Matrix.Rotation(2 * math.pi * e, 4, 'Z') @ Matrix.Rotation(math.radians(20), 4, 'X')
            pos, tgt = orbit(0.6, math.radians(lerp(75, 22, ease(u))), 0)
            key.location = (lerp(-0.35, 0.35, u), -0.3, 0.35); key.rotation_euler = (Vector((0, 0, 0)) - key.location).to_track_quat('-Z', 'Y').to_euler()
        elif k == 3:  # tumble: one turn around the horizontal axis, side-on camera
            R = Matrix.Rotation(2 * math.pi * e, 4, 'X') @ Matrix.Rotation(math.radians(90), 4, 'X')
            pos, tgt = orbit(lerp(0.66, 0.58, u), math.radians(6), math.radians(35))
        elif k == 4:  # dutch angle, donut drops into frame and spins like a coin
            drop = (1 - eout(u / 0.35)) * 0.12
            R = Matrix.Translation((0, 0, drop)) @ Matrix.Rotation(2 * math.pi * e, 4, 'Z') @ stand
            pos, tgt = orbit(0.62, math.radians(8), math.radians(-12)); roll = math.radians(11)
        else:         # macro on the sprinkles, pull out to the full donut
            R = Matrix.Rotation(2 * math.pi * e, 4, 'Z') @ stand
            pos, tgt = orbit(lerp(0.24, 0.62, ease(u / 0.8)), math.radians(lerp(25, 6, ease(u))), 0,
                             (lerp(0.012, 0, ease(u / 0.8)), 0, lerp(0.02, 0, ease(u / 0.8))))
            cd.dof.aperture_fstop = lerp(1.8, 2.8, u)
        d.matrix_world = R
        look(pos, tgt)
        cam.rotation_euler = (cam.rotation_euler.to_matrix().to_4x4() @ Matrix.Rotation(roll, 4, 'Z')).to_euler()

# ------------------------------------------------------------------ RENDER SETTINGS
sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'
cy.samples = a.samples; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.02
cy.use_denoising = True
try: cy.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
cy.seed = 0; cy.use_animated_seed = False
cy.max_bounces = 6; cy.transparent_max_bounces = 4
sc.render.use_persistent_data = True
sc.render.film_transparent = a.shot != 'box'   # box: real table and dark set in 3D; others: transparent for comp
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, a.pct
sc.render.fps = FPS
vs = sc.view_settings; vs.exposure = EXPOSURE + {'boxend': BOXEND_EXP, 'box': BOX_EXP}.get(a.shot, 0)
try: vs.view_transform = os.environ.get('VIEW', 'Standard'); vs.look = os.environ.get('LOOK', 'None')
except TypeError: pass
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'

if a.save: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.save))
os.makedirs(a.out, exist_ok=True)
for f in range(a.start, a.end + 1):
    path = os.path.join(a.out, f'f{f:04d}.png')
    if os.path.exists(path): continue
    t0 = time.time(); apply(f); bpy.context.view_layer.update(); sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print(f'frame {f} {time.time() - t0:.1f}s', flush=True)
