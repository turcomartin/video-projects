"""3D scene for the satire reel: glass bottle, cap, studio light. Cycles, CPU.

Run (bpy as a Python module):
  python scene.py -- --start 0 --end 299 --samples 48 --pct 100 --out ../public/frames
Frame 0 here = 9.0 s in the reel. 300 frames = 10 s at 30 fps.
Shot: front view, light reveal + slow turn (0-179), crane up and over to the cap top (180-259), hold (260-299).
"""
import argparse, math, os, sys
import numpy as np
import bpy
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument('--start', type=int, default=0)
ap.add_argument('--end', type=int, default=0)
ap.add_argument('--samples', type=int, default=48)
ap.add_argument('--pct', type=int, default=100)
ap.add_argument('--out', default=os.path.join(os.path.dirname(__file__), '..', 'public', 'frames'))
ap.add_argument('--save', default='')
ap.add_argument('--logo-region', action='store_true',
                help='render only a box around the logos (to patch an existing render); writes box.txt per frame')
ap.add_argument('--mask', action='store_true', help='render only the cap silhouette (for the glow overlay)')
a = ap.parse_args(argv)

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, '..', 'public', 'fonts', 'WorkSans-Variable.ttf')
LOGO_SVG = os.path.join(HERE, '..', 'public', 'logo-source.svg')  # official vector, Wikimedia Commons "Coca-Cola_logo.svg"
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
mm = 0.001

# ---------------------------------------------------------------- materials
def mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes['Principled BSDF']

def set_in(bsdf, key, val):
    if key in bsdf.inputs: bsdf.inputs[key].default_value = val

glass, _, _, b = mat('Glass')
set_in(b, 'Base Color', (0.80, 0.95, 0.87, 1)); set_in(b, 'Transmission Weight', 1.0)
set_in(b, 'Roughness', 0.04); set_in(b, 'IOR', 1.5)

cola, n, l, b = mat('Cola')
set_in(b, 'Base Color', (1, 1, 1, 1)); set_in(b, 'Transmission Weight', 1.0)
set_in(b, 'Roughness', 0.0); set_in(b, 'IOR', 1.34)
vol = n.new('ShaderNodeVolumeAbsorption')
vol.inputs['Color'].default_value = (0.74, 0.24, 0.06, 1); vol.inputs['Density'].default_value = 600
l.new(vol.outputs[0], n['Material Output'].inputs['Volume'])

water, _, _, b = mat('Water')
set_in(b, 'Base Color', (1, 1, 1, 1)); set_in(b, 'Transmission Weight', 1.0)
set_in(b, 'Roughness', 0.0); set_in(b, 'IOR', 1.33)

paint, _, _, b = mat('CapRed')
set_in(b, 'Base Color', (0.55, 0.0, 0.004, 1)); set_in(b, 'Metallic', 0.12)  # painted tin: mostly paint, a hint of metal
set_in(b, 'Roughness', 0.38); set_in(b, 'Coat Weight', 0.8); set_in(b, 'Coat Roughness', 0.06)

white, _, _, b = mat('WhitePaint')
set_in(b, 'Base Color', (0.92, 0.92, 0.9, 1)); set_in(b, 'Roughness', 0.45)

floor_m, _, _, b = mat('Floor')
set_in(b, 'Base Color', (0.002, 0.004, 0.008, 1)); set_in(b, 'Roughness', 0.12); set_in(b, 'Specular IOR Level', 0.5)
# frosty cream floor that glows from below under the bottle, fading to red
fn, fl = floor_m.node_tree.nodes, floor_m.node_tree.links
ftc = fn.new('ShaderNodeTexCoord'); flen = fn.new('ShaderNodeVectorMath'); flen.operation = 'LENGTH'
fl.new(ftc.outputs['Object'], flen.inputs[0])
fmr = fn.new('ShaderNodeMapRange'); fmr.inputs['From Min'].default_value = 0.0; fmr.inputs['From Max'].default_value = 0.32
fmr.inputs['To Min'].default_value = 1.0; fmr.inputs['To Max'].default_value = 0.0
fl.new(flen.outputs['Value'], fmr.inputs['Value'])
framp = fn.new('ShaderNodeValToRGB'); fe = framp.color_ramp.elements
fe[0].position = 0.0; fe[0].color = (0.03, 0.0, 0.002, 1)
fe[1].position = 1.0; fe[1].color = (0.95, 0.88, 0.76, 1)
fmid = fe.new(0.5); fmid.color = (0.40, 0.03, 0.02, 1)
fl.new(fmr.outputs['Result'], framp.inputs['Fac'])
fl.new(framp.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.25

# ---------------------------------------------------------------- geometry helpers
def mesh_obj(name, verts, faces, material, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    if smooth: me.shade_smooth()
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob); me.materials.append(material)
    return ob

def densify(pts, k=10):
    """Catmull-Rom through (z, r) points."""
    P = np.array(pts, float); P = np.vstack([P[0], P, P[-1]]); out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for t in np.linspace(0, 1, k, endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-2]); return np.array(out)

def revolve(name, prof, material, seg=192, rfun=None, close_bottom=True, close_top=False):
    th = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    verts, faces = [], []
    for z, r in prof:
        rr = rfun(z, r, th) if rfun else np.full(seg, r)
        for k in range(seg): verts.append((rr[k] * np.sin(th[k]), -rr[k] * np.cos(th[k]), z))
    R = len(prof)
    for i in range(R - 1):
        for k in range(seg):
            a0 = i * seg + k; a1 = i * seg + (k + 1) % seg
            faces.append((a0, a1, a1 + seg, a0 + seg))
    if close_bottom:
        verts.append((0, 0, prof[0][0])); c = len(verts) - 1
        for k in range(seg): faces.append((c, (k + 1) % seg, k))
    if close_top:
        verts.append((0, 0, prof[-1][0])); c = len(verts) - 1; o = (R - 1) * seg
        for k in range(seg): faces.append((o + k, o + (k + 1) % seg, c))
    return mesh_obj(name, verts, faces, material)

# ---------------------------------------------------------------- bottle (mm, z up)
P = [(0, 22.0), (2, 25.5), (5, 26.8), (10, 27.6), (16, 28.0), (22, 28.2), (29, 27.9), (34, 27.0), (39, 25.4),
     (44, 24.1), (49, 23.8), (54, 24.2), (58, 25.3), (63, 26.5), (68, 27.6), (73, 28.6), (79, 29.2), (86, 29.1),
     (93, 29.2), (100, 28.8), (106, 28.1), (112, 27.6), (117, 27.0), (121, 26.0), (125, 24.6), (130, 22.6),
     (135, 20.6), (140, 19.0), (146, 17.5), (151, 16.5), (156, 15.8), (161, 15.2), (166, 14.8), (171, 14.6),
     (174, 15.3), (176, 15.3), (178, 14.6), (181, 14.4), (183, 15.1), (187.5, 15.1), (188.5, 13.9)]
prof = densify([(z * mm, r * mm) for z, r in P], 12)

def flutes(z, r, th):
    zz = z / mm
    # long flutes below the logo band, short flutes on the shoulder, smooth band between
    w = np.interp(zz, [4, 9, 66, 74, 114, 119, 142, 150], [0, 1, 1, 0, 0, 1, 1, 0])
    return r + w * 0.55 * mm * (0.5 + 0.5 * np.cos(th * 22) - 0.5)  # smooth rounded ribs

bottle = revolve('Bottle', prof, glass, seg=22 * 14, rfun=flutes)
sol = bottle.modifiers.new('thick', 'SOLIDIFY'); sol.thickness = 2.4 * mm; sol.offset = -1; sol.use_even_offset = True

# liquid: inside the glass, overlap 0.1 mm into the wall, fill line in the neck
zs, rs = prof[:, 0], prof[:, 1]
FILL = 157 * mm
lz = np.linspace(4.5 * mm, FILL, 160)
lr = np.interp(lz, zs, rs) - 2.3 * mm
lprof = np.vstack([[lz[0], lr[0] - 1.5 * mm]] + [np.c_[lz, lr]])
revolve('Cola', lprof, cola, seg=160, close_top=True)

# painted text, wrapped on the lower bulge
def text_mesh(body, size, material, extrude=0.12 * mm, font=FONT):
    cu = bpy.data.curves.new(body, 'FONT'); cu.body = body; cu.size = size; cu.extrude = extrude
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    try: cu.font = bpy.data.fonts.load(font, check_existing=True)
    except Exception: pass
    cu.offset = size * 0.02 if (size > 5 * mm and font == FONT) else 0; tmp = bpy.data.objects.new('tmp', cu); sc.collection.objects.link(tmp)
    dg = bpy.context.evaluated_depsgraph_get(); ev = tmp.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev); bpy.data.objects.remove(tmp)
    me.materials.append(material); return me

def logo_mesh(width, material, extrude):
    """Mesh of the OFFICIAL logo (all contours in one curve, so the holes stay open)."""
    import xml.etree.ElementTree as ET
    from fontTools.svgLib.path import parse_path
    from fontTools.pens.recordingPen import RecordingPen
    import pathops  # pip install skia-pathops
    union = pathops.Path()
    for el in ET.parse(LOGO_SVG).getroot().iter():
        if el.tag.split('}')[-1] == 'path':
            parse_path(el.get('d'), union.getPen())
    # Merge overlapping shapes first: Blender's curve fill cuts overlaps out (the swash tail went hollow).
    union.simplify(fix_winding=True, keep_starting_points=False)
    rec = RecordingPen(); union.draw(rec)
    contours, cur, start = [], [], None
    for op, args in rec.value:
        if op == 'moveTo':
            start = args[0]; cur = [('L', start, start, start)]
        elif op == 'lineTo':
            cur.append(('L', cur[-1][3], args[0], args[0]))
        elif op == 'curveTo':
            cur.append(('C', args[0], args[1], args[2]))
        elif op == 'qCurveTo':
            p0, q, p1 = cur[-1][3], args[0], args[-1]
            cur.append(('C', (p0[0] + 2 / 3 * (q[0] - p0[0]), p0[1] + 2 / 3 * (q[1] - p0[1])),
                        (p1[0] + 2 / 3 * (q[0] - p1[0]), p1[1] + 2 / 3 * (q[1] - p1[1])), p1))
        elif op in ('closePath', 'endPath'):
            contours.append(cur); cur = []
    pts = [p for c in contours for seg in c for p in seg[1:]]
    xs_, ys_ = [p[0] for p in pts], [p[1] for p in pts]
    cx, cy = (min(xs_) + max(xs_)) / 2, (min(ys_) + max(ys_)) / 2
    k = width / (max(xs_) - min(xs_))
    T_ = lambda p: ((p[0] - cx) * k, -(p[1] - cy) * k, 0)  # SVG y goes down
    cu = bpy.data.curves.new('logo', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'
    cu.extrude = extrude; cu.resolution_u = 6
    for c in contours:
        segs = c[1:]
        if not segs: continue
        anchors = [c[0][3]] + [sg[3] for sg in segs]
        if math.dist(anchors[0], anchors[-1]) < 1e-6: anchors = anchors[:-1]
        n = len(anchors)
        sp = cu.splines.new('BEZIER'); sp.bezier_points.add(n - 1); sp.use_cyclic_u = True
        for i in range(n):
            bp = sp.bezier_points[i]; bp.co = T_(anchors[i])
            bp.handle_left_type = bp.handle_right_type = 'FREE'
            bp.handle_left = bp.handle_right = bp.co
        for j, sg in enumerate(segs):
            a, b = j % n, (j + 1) % n
            if sg[0] == 'C':
                sp.bezier_points[a].handle_right = T_(sg[1]); sp.bezier_points[b].handle_left = T_(sg[2])
    tmp = bpy.data.objects.new('tmp', cu); sc.collection.objects.link(tmp)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg)); bpy.data.objects.remove(tmp)
    me.materials.append(material); return me

LOGO_W = 51.4 * mm  # same width on the bottle as the old logo
me = logo_mesh(LOGO_W, white, 0.03 * mm)
Z0 = 97 * mm; R0 = float(np.interp(Z0, zs, rs)) + 0.05 * mm
for v in me.vertices:  # follow the real bottle radius at each height (it bulges)
    x, y, z = v.co; t = x / R0; rr = float(np.interp(Z0 + y, zs, rs)) + 0.06 * mm + z
    v.co = (rr * math.sin(t), -rr * math.cos(t), Z0 + y)
label = bpy.data.objects.new('Label', me); sc.collection.objects.link(label)
me2 = text_mesh('ORIGINAL TASTE', 3.6 * mm, white, extrude=0.03 * mm)
Z1 = 84 * mm; R1 = float(np.interp(Z1, zs, rs)) + 0.05 * mm
for v in me2.vertices:
    x, y, z = v.co; t = x / R1; rr = float(np.interp(Z1 + y, zs, rs)) + 0.06 * mm + z
    v.co = (rr * math.sin(t), -rr * math.cos(t), Z1 + y)
sub = bpy.data.objects.new('Sub', me2); sc.collection.objects.link(sub)

# condensation droplets
rng = np.random.default_rng(3)
ico_v = [];  # unit hemisphere-ish blob
ring = 10; lat = 4
for i in range(lat + 1):
    ph = (math.pi / 2) * i / lat
    for k in range(ring if i < lat else 1):
        a_ = 2 * math.pi * k / ring
        ico_v.append((math.cos(ph) * math.cos(a_), math.cos(ph) * math.sin(a_), math.sin(ph)))
ico_f = []
for i in range(lat - 1):
    for k in range(ring):
        ico_f.append((i * ring + k, i * ring + (k + 1) % ring, (i + 1) * ring + (k + 1) % ring, (i + 1) * ring + k))
top = lat * ring
for k in range(ring): ico_f.append(((lat - 1) * ring + k, (lat - 1) * ring + (k + 1) % ring, top))
ico_v = np.array(ico_v)
V, F = [], []
ND = 1100
for d in range(ND):
    z = rng.uniform(8, 140) * mm; t = rng.uniform(0, 2 * np.pi)
    s = rng.choice([0.3, 0.45, 0.6, 0.85], p=[0.4, 0.3, 0.2, 0.1]) * mm
    r = float(flutes(z, np.interp(z, zs, rs), np.array([t]))[0]) - 0.05 * mm
    # local frame: n = radial, u = tangent, w = up
    n_ = np.array([np.sin(t), -np.cos(t), 0]); u_ = np.array([np.cos(t), np.sin(t), 0]); w_ = np.array([0, 0, 1])
    sy = s * rng.uniform(1.0, 1.25)  # slight gravity stretch
    base = n_ * r + w_ * z
    pts = base + np.outer(ico_v[:, 0] * s, u_) + np.outer(ico_v[:, 1] * sy, w_) + np.outer(ico_v[:, 2] * s * 0.55, n_)
    o = len(V); V.extend(pts.tolist()); F.extend([tuple(i + o for i in f) for f in ico_f])
mesh_obj('Droplets', V, F, water)

# crown cap: 21 crimps
CP = [(182.5, 16.4), (184.5, 16.2), (187.5, 16.0), (190.0, 15.8), (191.0, 15.2), (191.6, 13.8), (192.0, 9.0), (192.1, 0.0)]
cprof = densify([(z * mm, r * mm) for z, r in CP], 8)
def crimp(z, r, th):
    s = np.interp(z / mm, [182.5, 190.0, 191.1], [1.0, 0.25, 0.0])
    return r + s * 1.1 * mm * (np.cos(th * 21) * 0.5 + 0.5) ** 1.5 - s * 0.5 * mm
cap = revolve('Cap', cprof, paint, seg=21 * 12, rfun=crimp, close_bottom=False, close_top=True)
cs = cap.modifiers.new('thick', 'SOLIDIFY'); cs.thickness = 0.3 * mm; cs.offset = -1

ct = logo_mesh(24.7 * mm, white, 0.06 * mm)
top = sorted((r, z) for z, r in cprof if z > 190.5 * mm)  # dome of the cap top: height at each radius
tr_, tz_ = np.array([t[0] for t in top]), np.array([t[1] for t in top])
for v in ct.vertices:  # follow the dome, or the outer parts of the logo sink under the paint
    v.co = (v.co.x, v.co.y, float(np.interp(math.hypot(v.co.x, v.co.y), tr_, tz_)) + v.co.z + 0.01 * mm)
cto = bpy.data.objects.new('CapText', ct); sc.collection.objects.link(cto)
# everything that turns goes under one empty
pivot = bpy.data.objects.new('Pivot', None); sc.collection.objects.link(pivot)
for ob in list(sc.collection.objects):
    if ob.type == 'MESH': ob.parent = pivot

# floor
bpy.ops.mesh.primitive_plane_add(size=4, location=(0, 0, -0.0002))
bpy.context.active_object.data.materials.append(floor_m)

# ---------------------------------------------------------------- lights
def area(name, loc, size, energy, color=(1, 1, 1), target=(0, 0, 0.1), shape='RECTANGLE', cam=False):
    ld = bpy.data.lights.new(name, 'AREA'); ld.shape = shape; ld.size, ld.size_y = size; ld.energy = energy; ld.color = color
    ob = bpy.data.objects.new(name, ld); sc.collection.objects.link(ob); ob.location = loc
    d = Vector(target) - Vector(loc); ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    ob.visible_camera = cam
    return ob

LIGHTS = [
    area('Back', (0, 0.40, 0.10), (0.35, 0.45), 0, color=(1, 0.93, 0.85), target=(0, 0, 0.10)),
    area('Key', (-0.22, -0.32, 0.26), (0.18, 0.18), 10, target=(0, 0, 0.12)),
    area('Top', (0.22, 0.16, 0.36), (0.16, 0.16), 8, target=(0, 0, 0.19)),
]
FULL = [l_.data.energy for l_ in LIGHTS]

# Gradient softboxes (studio style): emissive planes, bright center falling off to the edges.
# Seen only in reflections/refractions, never by the camera. They give smooth, graded highlights.
SOFT = []
def softbox(name, loc, w, h, strength, target=(0, 0, 0.10)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc); ob = bpy.context.active_object; ob.name = name
    ob.scale = (w, h, 1); d = Vector(target) - Vector(loc); ob.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    def bump(inp):  # 0 at the edges, 1 in the middle, smooth
        a_ = nt.nodes.new('ShaderNodeMath'); a_.operation = 'PINGPONG'; a_.inputs[1].default_value = 0.5
        nt.links.new(inp, a_.inputs[0])
        b_ = nt.nodes.new('ShaderNodeMath'); b_.operation = 'MULTIPLY'; b_.inputs[1].default_value = 2.0
        nt.links.new(a_.outputs[0], b_.inputs[0])
        c_ = nt.nodes.new('ShaderNodeMath'); c_.operation = 'SMOOTH_MIN' if False else 'POWER'; c_.inputs[1].default_value = 1.5
        nt.links.new(b_.outputs[0], c_.inputs[0]); return c_.outputs[0]
    bx = bump(sep.outputs['X']); by = nt.nodes.new('ShaderNodeMapRange')
    by.inputs['From Min'].default_value = 0.0; by.inputs['From Max'].default_value = 0.25
    nt.links.new(bump(sep.outputs['Y']), by.inputs['Value'])
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    nt.links.new(bx, mul.inputs[0]); nt.links.new(by.outputs['Result'], mul.inputs[1])
    gain = nt.nodes.new('ShaderNodeMath'); gain.operation = 'MULTIPLY'; gain.inputs[1].default_value = strength
    nt.links.new(mul.outputs[0], gain.inputs[0])
    em = nt.nodes.new('ShaderNodeEmission'); nt.links.new(gain.outputs[0], em.inputs['Strength'])
    out = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0], out.inputs['Surface'])
    ob.data.materials.append(m); ob.visible_camera = False; ob.visible_shadow = False
    SOFT.append((gain.inputs[1], strength))
softbox('BoxL', (-0.20, -0.14, 0.11), 0.10, 0.50, 7.0)
softbox('BoxR', (0.21, -0.06, 0.11), 0.06, 0.50, 4.0)
softbox('BoxFront', (-0.09, -0.38, 0.12), 0.07, 0.42, 3.0)
# light linking: studio lights do not light the floor (it only shows the bottle's reflection)
lit = bpy.data.collections.new('Lit')
for ob in pivot.children: lit.objects.link(ob)
for l_ in LIGHTS:
    if l_.name != 'Key': l_.light_linking.receiver_collection = lit

world = bpy.data.worlds.new('W'); world.use_nodes = True
sc.world = world
# Brand backdrop: deep red all around, a bright Coke-red glow behind the bottle (+Y)
wn, wl = world.node_tree.nodes, world.node_tree.links
bg = wn['Background']; bg.inputs['Strength'].default_value = 1.0
tc = wn.new('ShaderNodeTexCoord')
dotb = wn.new('ShaderNodeVectorMath'); dotb.operation = 'DOT_PRODUCT'; dotb.inputs[1].default_value = (0, 0.97, 0.24)
dotu = wn.new('ShaderNodeVectorMath'); dotu.operation = 'DOT_PRODUCT'; dotu.inputs[1].default_value = (0, 0, 1)
wl.new(tc.outputs['Generated'], dotb.inputs[0]); wl.new(tc.outputs['Generated'], dotu.inputs[0])
ramp = wn.new('ShaderNodeValToRGB'); e = ramp.color_ramp.elements
e[0].position = 0.80; e[0].color = (0.035, 0.0, 0.002, 1)
e[1].position = 0.995; e[1].color = (0.95, 0.03, 0.025, 1)
mid = e.new(0.93); mid.color = (0.30, 0.002, 0.006, 1)
wl.new(dotb.outputs['Value'], ramp.inputs['Fac'])
up = wn.new('ShaderNodeMath'); up.operation = 'MULTIPLY_ADD'; up.inputs[1].default_value = 0.5; up.inputs[2].default_value = 0.5
wl.new(dotu.outputs['Value'], up.inputs[0])
upc = wn.new('ShaderNodeMix'); upc.data_type = 'RGBA'; upc.blend_type = 'ADD'
upc.inputs['A'].default_value = (0, 0, 0, 1); upc.inputs['B'].default_value = (0.05, 0.004, 0.004, 1)
wl.new(up.outputs[0], upc.inputs['Factor']); wl.new(ramp.outputs['Color'], upc.inputs['A'])
wl.new(upc.outputs['Result'], bg.inputs['Color'])

# ---------------------------------------------------------------- camera
cd = bpy.data.cameras.new('Cam'); cd.lens = 50; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36
cd.clip_start = 0.001
cam = bpy.data.objects.new('Cam', cd); sc.collection.objects.link(cam); sc.camera = cam

def ease(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)
def ease_out(t): t = min(1, max(0, t)); return 1 - (1 - t) ** 3
def lerp(p, q, t): return p + (q - p) * t

CAP_TOP = 192.1 * mm

def shot(f):
    """Camera position, target, bottle turn (deg), light level for local frame f."""
    if f < 180:
        u = f / 179
        dist = lerp(0.46, 0.40, ease(u)); h = lerp(0.03, 0.075, ease_out(u))
        tgt = Vector((0, 0, lerp(0.118, 0.126, u)))
        pos = Vector((0, -dist, h)); turn = lerp(-38, 0, ease_out(u)); light = ease_out(f / 50)
        return pos, tgt, turn, light, 50
    # crane: arc around the cap from the side to straight above
    u = ease((f - 180) / 45)
    el = math.radians(lerp(math.degrees(math.atan2(0.075 - CAP_TOP, 0.40)), 89.95, u))
    rad = lerp(math.hypot(0.40, CAP_TOP - 0.075), 0.150, u)
    tgt = Vector((0, 0, lerp(0.126, CAP_TOP, ease((f - 180) / 40))))
    pos = Vector((0, -rad * math.cos(el), CAP_TOP + rad * math.sin(el)))
    turn = lerp(0, 0, u) + (max(0, f - 240) / 60) * 14 - 14 * ease((f - 240) / 60) * 0  # slow spin at the end
    turn = 14 * ease((f - 225) / 74) - 14  # slow spin on the top view, ends upright
    lens = lerp(50, 60, u)
    return pos, tgt, turn, 1.0, lens

def apply(f):
    pos, tgt, turn, light, lens = shot(f)
    d = (tgt - pos).normalized(); right = Vector((1, 0, 0)); up = right.cross(d).normalized()
    # camera looks down -Z, +Y is up
    m = Matrix((right, up, -d)).transposed()
    cam.matrix_world = Matrix.Translation(pos) @ m.to_4x4()
    cd.lens = lens
    pivot.rotation_euler = (0, 0, math.radians(turn))
    for l_, e in zip(LIGHTS, FULL): l_.data.energy = e * light
    for sock, e in SOFT: sock.default_value = e * light

# ---------------------------------------------------------------- render settings
sc.render.engine = 'CYCLES'; cy = sc.cycles
cy.device = 'CPU'; cy.samples = a.samples; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.02
cy.use_denoising = True
try: cy.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
cy.max_bounces = 24; cy.transmission_bounces = 20; cy.glossy_bounces = 8; cy.transparent_max_bounces = 16
cy.volume_bounces = 0; cy.caustics_reflective = False; cy.caustics_refractive = False; cy.blur_glossy = 1.0
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.resolution_percentage = a.pct
sc.render.image_settings.file_format = 'PNG'
sc.render.threads_mode = 'AUTO'
sc.render.use_persistent_data = True
vs = sc.view_settings
vs.exposure = -0.8
try: vs.view_transform = 'Standard'; vs.look = 'None'  # keeps brand red saturated (AgX turns it salmon)
except Exception:
    try: vs.view_transform = 'Filmic'; vs.look = 'High Contrast'
    except Exception: pass

if a.mask:
    for ob in sc.objects:
        if ob.type == 'MESH' and ob.name != 'Cap': ob.hide_render = True
    sc.render.film_transparent = True; cy.samples = 1; cy.use_denoising = False; cy.use_adaptive_sampling = False
    cy.filter_width = 0.01

if a.save: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.save))
os.makedirs(a.out, exist_ok=True)
import time
for f in range(a.start, a.end + 1):
    path = os.path.join(a.out, f'f{f:04d}.png')
    if os.path.exists(path): continue
    t0 = time.time(); apply(f); sc.render.filepath = path
    if a.logo_region:
        from bpy_extras.object_utils import world_to_camera_view
        bpy.context.view_layer.update()
        xs, ys = [], []
        cpos = sc.camera.matrix_world.translation
        el = math.degrees(math.atan2(cpos.z - 150 * mm, math.hypot(cpos.x, cpos.y)))
        obs = ([label] if el < 60 else []) + ([cto] if cpos.z > 193 * mm else [])
        for ob in obs:
            for c in ob.bound_box:
                v = world_to_camera_view(sc, sc.camera, ob.matrix_world @ Vector(c))
                if v.z > 0: xs.append(v.x); ys.append(v.y)
        mx, my = 60 / 1080, 60 / 1920  # margin
        x0, x1 = max(0, min(xs) - mx), min(1, max(xs) + mx)
        y0, y1 = max(0, min(ys) - my), min(1, max(ys) + my)
        if not xs or x0 >= x1 or y0 >= y1:
            open(path + '.skip', 'w').close(); continue
        r = sc.render; r.use_border = True; r.use_crop_to_border = False
        r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0, x1, y0, y1
        with open(path[:-4] + '.box', 'w') as fh:  # pixel box, top-left origin
            fh.write(f'{x0 * 1080:.0f} {(1 - y1) * 1920:.0f} {x1 * 1080:.0f} {(1 - y0) * 1920:.0f}')
    bpy.ops.render.render(write_still=True)
    print(f'frame {f} {time.time() - t0:.1f}s', flush=True)
