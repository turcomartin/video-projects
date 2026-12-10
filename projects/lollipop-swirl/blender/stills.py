"""Lollipop swirl v2: hero STILLS, animated in the edit (Remotion). Blender (bpy 5.3.1), Cycles CPU.

Why stills: the candy is a flat disc that faces the camera, so its spin is a 2D rotation of one picture.
The light is symmetric around the view axis (ring light in front, sun right behind the centre), so a
rotated still is physically correct. One still can use many samples: no noise, no 1.5 h render.

  bv/bin/python blender/stills.py -- --which front,back,stick --samples 256 --out public/stills
  bv/bin/python blender/stills.py -- --which front --size 600 --samples 32 --out test/stills   # quick look

Outputs (transparent PNG, centred on the candy centre):
  front.png  2400 x 2400  candy face, ring light (spin shot)
  back.png   1600 x 1600  candy backlit by the sun behind its centre: glows like stained glass (sky shot)
  stick.png  300 x 2400   the paper stick (top end at the image top)
"""
import argparse, math, os, sys, time
import numpy as np
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument('--which', default='front,back,stick')
ap.add_argument('--samples', type=int, default=256)
ap.add_argument('--size', type=int, default=0, help='override the pixel size (tests)')
ap.add_argument('--out', default='public/stills')
a = ap.parse_args(argv)
mm = 0.001
env = os.environ.get

# ------------------------------------------------------------------ PARAMETERS
TUBE_R = 4.6 * mm
TURNS = 4.6
PITCH = 2 * TUBE_R * 0.9
TWIST = 0.18
CANDY = ['#ff1f3d', '#ff8a00', '#ffd400', '#2bd14b', '#1e8bff', '#8a3dff', '#ff4fb8']
DISC_R = PITCH * TURNS + TUBE_R          # outer radius of the candy (m)
FRAME_R = DISC_R * 1.04                  # the still shows the disc plus a small margin
EXPOSURE = float(env('EXP', '-1.4'))
STICK_LEN = 150 * mm


def srgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1,)


def setp(b, **kw):
    for k, v in kw.items():
        k = k.replace('_', ' ')
        if k in b.inputs: b.inputs[k].default_value = v


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'
    cy.samples = a.samples; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.01
    cy.use_denoising = True
    try: cy.denoiser = 'OPENIMAGEDENOISE'
    except Exception: pass
    cy.seed = 0; cy.max_bounces = 12; cy.transmission_bounces = 12; cy.transparent_max_bounces = 8
    sc.render.film_transparent = True
    sc.view_settings.exposure = EXPOSURE
    try: sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    except TypeError: pass
    im = sc.render.image_settings; im.file_format = 'PNG'; im.color_mode = 'RGBA'; im.color_depth = '16'
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.5, 0.56, 0.68, 1)   # soft sky fill
    w.node_tree.nodes['Background'].inputs[1].default_value = float(env('AMB', '0.8'))
    return sc


# ------------------------------------------------------------------ CANDY
def candy_mat(backlit=False):
    m = bpy.data.materials.new('Candy'); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    b = N['Principled BSDF']
    uv = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(uv.outputs['UV'], sep.inputs[0])
    mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY_ADD'
    L.new(sep.outputs['X'], mul.inputs[0]); mul.inputs[1].default_value = TWIST; L.new(sep.outputs['Y'], mul.inputs[2])
    fr = N.new('ShaderNodeMath'); fr.operation = 'FRACT'; L.new(mul.outputs[0], fr.inputs[0])
    ramp = N.new('ShaderNodeValToRGB'); cr = ramp.color_ramp; cr.interpolation = 'CONSTANT'
    while len(cr.elements) < len(CANDY): cr.elements.new(0.5)
    for i, h in enumerate(CANDY):
        cr.elements[i].position = i / len(CANDY); cr.elements[i].color = srgb(h)
    L.new(fr.outputs[0], ramp.inputs[0]); L.new(ramp.outputs[0], b.inputs['Base Color'])
    setp(b, Roughness=0.12, Specular_IOR_Level=0.5, Coat_Weight=0.7, Coat_Roughness=0.03, Coat_IOR=1.5)
    if not backlit:
        setp(b, Subsurface_Weight=0.3, Subsurface_Scale=0.006)
        b.inputs['Subsurface Radius'].default_value = (1.0, 0.7, 0.5)
        return m
    # Backlit: hard candy lets coloured light through. Translucent (no refraction of the background, so the
    # still keeps a transparent background) mixed with the glossy Principled surface.
    tr = N.new('ShaderNodeBsdfTranslucent'); L.new(ramp.outputs[0], tr.inputs['Color'])
    mix = N.new('ShaderNodeMixShader'); mix.inputs[0].default_value = float(env('GLOW', '0.85'))
    L.new(b.outputs[0], mix.inputs[1]); L.new(tr.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], N['Material Output'].inputs['Surface'])
    return m


def solid_candy(mat, hexcol):
    """Copy of the candy material with one colour (sphere UVs would show odd stripes)."""
    m = mat.copy(); N = m.node_tree.nodes; L = m.node_tree.links
    ramp = next(n for n in N if n.type == 'VALTORGB')
    rgb = N.new('ShaderNodeRGB'); rgb.outputs[0].default_value = srgb(hexcol)
    for l in list(ramp.outputs[0].links):
        L.new(rgb.outputs[0], l.to_socket)
    return m


def spiral(sc, mat):
    """Rope on an Archimedean spiral in the XZ plane, facing -Y.
    v2 fixes: the centre is closed (the spiral starts at r=0 under a dome cap) and the outer end is
    tucked: in the last half turn the pitch goes to 0 and the rope thins, so the end hugs the rim."""
    seg_turn, ring = 200, 32
    nth = int(TURNS * seg_turn) + 1
    th = np.linspace(0, TURNS * 2 * math.pi, nth)
    tuck = np.clip((th - (TURNS - 0.55) * 2 * math.pi) / (0.55 * 2 * math.pi), 0, 1)   # 0 -> 1 over the last 0.55 turn
    dr = PITCH / (2 * math.pi) * (1 - 1.7 * tuck ** 1.3)   # turns inward: the end merges into the rim
    r = np.concatenate([[0], np.cumsum(dr[1:] * np.diff(th))]) + 1.2 * mm
    c = np.stack([r * np.cos(th), np.zeros_like(th), r * np.sin(th)], 1)
    d = np.gradient(c, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True)
    yax = np.array([0, 1.0, 0]); nrm = np.cross(d, yax); nrm /= np.linalg.norm(nrm, axis=1, keepdims=True)
    seglen = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    u = seglen / (2 * math.pi * TUBE_R)
    rad = TUBE_R * np.clip(0.55 + th / 3.0, 0.55, 1.0) * (1 - 0.3 * tuck ** 2)
    ph = np.linspace(0, 2 * math.pi, ring, endpoint=False)
    verts = [tuple(c[i] + rad[i] * (math.cos(p) * nrm[i] + 0.82 * math.sin(p) * yax)) for i in range(nth) for p in ph]
    faces = [(i * ring + j, i * ring + (j + 1) % ring, (i + 1) * ring + (j + 1) % ring, (i + 1) * ring + j)
             for i in range(nth - 1) for j in range(ring)]
    me = bpy.data.meshes.new('Swirl'); me.from_pydata(verts, [], faces); me.update()
    uvl = me.uv_layers.new(name='UV')
    for poly in me.polygons:
        idx = [me.loops[li].vertex_index for li in poly.loop_indices]
        wrap = any(v % ring == ring - 1 for v in idx) and any(v % ring == 0 for v in idx)
        for li, vi in zip(poly.loop_indices, idx):
            i, j = divmod(vi, ring)
            uvl.data[li].uv = (u[i], (ring if (wrap and j == 0) else j) / ring)
        poly.use_smooth = True
    ob = bpy.data.objects.new('Swirl', me); sc.collection.objects.link(ob); ob.data.materials.append(mat)
    for name, p, rr, sy in (('Core', c[0], TUBE_R * 1.15, 0.9), ('End', c[-1], rad[-1], 0.82)):   # dome core, end cap
        bpy.ops.mesh.primitive_uv_sphere_add(radius=rr, location=tuple(p), segments=32, ring_count=16)
        s = bpy.context.object; s.name = name; s.scale = (1, sy, 1)
        s.data.materials.append(solid_candy(mat, CANDY[6] if name == 'Core' else CANDY[0]))   # no UV stripes on caps
        bpy.ops.object.shade_smooth()
    return ob


def ortho_cam(sc, half_w, half_h, center=(0, 0, 0), px=2400):
    cd = bpy.data.cameras.new('Cam'); cd.type = 'ORTHO'; cd.ortho_scale = 2 * max(half_w, half_h)
    cd.clip_start = 0.01; cd.clip_end = 10
    cam = bpy.data.objects.new('Cam', cd); sc.collection.objects.link(cam); sc.camera = cam
    cam.location = (center[0], -1.0, center[2]); cam.rotation_euler = (math.pi / 2, 0, 0)
    sc.render.resolution_percentage = 100
    if half_w >= half_h:
        sc.render.resolution_x = px; sc.render.resolution_y = int(round(px * half_h / half_w))
    else:
        sc.render.resolution_y = px; sc.render.resolution_x = int(round(px * half_w / half_h))
    return cam


def light(sc, name, kind, loc, energy, target=(0, 0, 0), size=0.3, color=(1, 1, 1), shape='SQUARE'):
    ld = bpy.data.lights.new(name, kind); ld.energy = energy; ld.color = color
    if kind == 'AREA': ld.size = size; ld.shape = shape
    ob = bpy.data.objects.new(name, ld); sc.collection.objects.link(ob); ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return ob


def render(sc, path):
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    t0 = time.time(); sc.render.filepath = path; bpy.ops.render.render(write_still=True)
    print(f'{os.path.basename(path)} {sc.render.resolution_x}x{sc.render.resolution_y} {time.time() - t0:.0f}s', flush=True)


# ------------------------------------------------------------------ THE STILLS
def front():
    """Ring light: 12 area lights on a circle around the view axis = light symmetric to the spin axis."""
    sc = reset(); spiral(sc, candy_mat())
    ortho_cam(sc, FRAME_R, FRAME_R, px=a.size or 2400)
    n, rr, dist = 12, 0.22, 0.45
    e = float(env('RING', '0.7'))
    for k in range(n):
        ang = 2 * math.pi * k / n
        light(sc, f'Ring{k}', 'AREA', (rr * math.cos(ang), -dist, rr * math.sin(ang)), e, size=0.25)
    light(sc, 'Fill', 'AREA', (0, -0.6, 0), float(env('FILL', '1.0')), size=0.8, shape='DISK')
    render(sc, os.path.join(a.out, 'front.png'))


def back():
    """Sun right behind the centre: the candy glows through, and the light is still symmetric to the spin axis."""
    sc = reset(); spiral(sc, candy_mat(backlit=True))
    ortho_cam(sc, FRAME_R, FRAME_R, px=a.size or 1600)
    sun = light(sc, 'Sun', 'SUN', (0, 1, 0), float(env('SUN', '70')), color=(1, 0.93, 0.8))
    sun.data.angle = math.radians(1.5)
    light(sc, 'Front', 'AREA', (0, -0.6, 0), float(env('FRONT', '2.5')), size=0.8, shape='DISK')
    render(sc, os.path.join(a.out, 'back.png'))


def stick():
    sc = reset()
    bpy.ops.mesh.primitive_cylinder_add(radius=2.6 * mm, depth=STICK_LEN, vertices=48, location=(0, 0, -STICK_LEN / 2))
    s = bpy.context.object; bpy.ops.object.shade_smooth()
    m = bpy.data.materials.new('Stick'); m.use_nodes = True
    setp(m.node_tree.nodes['Principled BSDF'], Base_Color=(0.86, 0.84, 0.8, 1), Roughness=0.85, Specular_IOR_Level=0.3)
    s.data.materials.append(m)
    ortho_cam(sc, 4.0 * mm * 1.6, STICK_LEN / 2, center=(0, 0, -STICK_LEN / 2), px=a.size or 2400)
    light(sc, 'Key', 'AREA', (-0.3, -0.4, -0.02), 12, target=(0, 0, -0.07), size=0.6)
    render(sc, os.path.join(a.out, 'stick.png'))


for w in a.which.split(','):
    {'front': front, 'back': back, 'stick': stick}[w]()
