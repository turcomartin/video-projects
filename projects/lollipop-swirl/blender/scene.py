"""Lollipop swirl: a rainbow swirl lollipop against a bright sky. Blender (bpy 5.3.1), Cycles CPU.

  bv/bin/python blender/scene.py -- --start 0 --end 179 --out frames/spin          # full quality
  bv/bin/python blender/scene.py -- --start 0 --end 239 --step 2 --pct 25 --samples 8 --previz --out previz/A

Frame 0 here = 0.0 s in the edit (30 fps). Shots: spin f 0-179 (0-6 s), sky f 180-239 (6-8 s).
Camera options: env CAM_SPIN=A|B, CAM_SKY=A|B. Frames that exist are skipped, so a stopped run resumes.
"""
import argparse, math, os, sys, time
import numpy as np
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument('--start', type=int, default=0); ap.add_argument('--end', type=int, default=0)
ap.add_argument('--step', type=int, default=1)
ap.add_argument('--samples', type=int, default=32); ap.add_argument('--pct', type=int, default=100)
ap.add_argument('--out', default='frames'); ap.add_argument('--save', default='')
ap.add_argument('--previz', action='store_true', help='plain candy material, no motion blur')
a = ap.parse_args(argv)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
mm = 0.001
env = os.environ.get

# ------------------------------------------------------------------ PARAMETERS
W, H, FPS = 1080, 1920, 30
CUT = 180                      # first frame of the sky shot (6.0 s)
CAM_SPIN = env('CAM_SPIN', 'B'); CAM_SKY = env('CAM_SKY', 'A')
EXPOSURE = float(env('EXP', '-1.1'))
TUBE_R = 4.6 * mm              # radius of the candy rope
TURNS = 4.6
R0 = 2.5 * mm                  # spiral start radius
PITCH = 2 * TUBE_R * 0.9       # coils overlap a little: they read as one fused disc
TWIST = 0.18                   # colour stripes turn along the rope (turns per tube circumference)
CANDY = ['#ff1f3d', '#ff8a00', '#ffd400', '#2bd14b', '#1e8bff', '#8a3dff', '#ff4fb8']
STICK_LEN = 150 * mm
SKY_ZENITH = (0.004, 0.09, 0.75); SKY_HORIZON = (0.12, 0.42, 1.0)   # linear RGB, camera rays only
SUN_STRENGTH = float(env('SUN', '5'))
SSS = float(env('SSS', '0.3'))
AMB = float(env('AMB', '0.8'))
SKY_GAIN = 2 ** (-(EXPOSURE + 0.3))   # the sky keeps its brightness when the exposure changes
KEY_ENERGY = float(env('KEY', '10'))


def srgb(hexs):
    c = [int(hexs[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1,)


# ------------------------------------------------------------------ MATERIALS
def setp(b, **kw):
    for k, v in kw.items():
        k = k.replace('_', ' ')
        if k in b.inputs: b.inputs[k].default_value = v


def candy_mat():
    m = bpy.data.materials.new('Candy'); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    b = N['Principled BSDF']
    uv = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ')
    L.new(uv.outputs['UV'], sep.inputs[0])
    mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY_ADD'
    L.new(sep.outputs['X'], mul.inputs[0]); mul.inputs[1].default_value = TWIST
    L.new(sep.outputs['Y'], mul.inputs[2])
    fr = N.new('ShaderNodeMath'); fr.operation = 'FRACT'; L.new(mul.outputs[0], fr.inputs[0])
    ramp = N.new('ShaderNodeValToRGB'); cr = ramp.color_ramp; cr.interpolation = 'CONSTANT'
    n = len(CANDY)
    while len(cr.elements) < n: cr.elements.new(0.5)
    for i, h in enumerate(CANDY):
        cr.elements[i].position = i / n; cr.elements[i].color = srgb(h)
    L.new(fr.outputs[0], ramp.inputs[0]); L.new(ramp.outputs[0], b.inputs['Base Color'])
    setp(b, Roughness=0.14, Specular_IOR_Level=0.5)
    if not a.previz:
        setp(b, Subsurface_Weight=SSS, Subsurface_Scale=0.006, Coat_Weight=0.7, Coat_Roughness=0.04,
             Coat_IOR=1.5)
        b.inputs['Subsurface Radius'].default_value = (1.0, 0.7, 0.5)
    return m


def plain(name, color, rough=0.5, **kw):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']; setp(b, Base_Color=color, Roughness=rough, **kw)
    return m


def emit(name, color, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; N.remove(N['Principled BSDF'])
    e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = color; e.inputs[1].default_value = strength
    m.node_tree.links.new(e.outputs[0], N['Material Output'].inputs[0])
    return m


# ------------------------------------------------------------------ MODEL
def spiral_mesh():
    """Rope swept along an Archimedean spiral in the XZ plane (faces -Y). UV: u = length in tube
    circumferences, v = angle around the tube / 2 pi."""
    seg_turn, ring = 180, 28
    nth = int(TURNS * seg_turn) + 1
    th = np.linspace(0, TURNS * 2 * math.pi, nth)
    r = R0 + PITCH * th / (2 * math.pi)
    c = np.stack([r * np.cos(th), np.zeros_like(th), r * np.sin(th)], 1)
    d = np.gradient(c, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True)
    yax = np.array([0, 1.0, 0]); nrm = np.cross(d, yax); nrm /= np.linalg.norm(nrm, axis=1, keepdims=True)
    seglen = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    u = seglen / (2 * math.pi * TUBE_R)
    # the rope is thinner at the very start (the candy tip in the centre)
    taper = np.clip(th / 1.5, 0.35, 1.0)
    ph = np.linspace(0, 2 * math.pi, ring, endpoint=False)
    verts = []
    for i in range(nth):
        rt = TUBE_R * taper[i]
        for p in ph:
            verts.append(c[i] + rt * (math.cos(p) * nrm[i] + 0.82 * math.sin(p) * yax))
    faces = []
    for i in range(nth - 1):
        for j in range(ring):
            k = (j + 1) % ring
            faces.append((i * ring + j, i * ring + k, (i + 1) * ring + k, (i + 1) * ring + j))
    me = bpy.data.meshes.new('Swirl'); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    uvl = me.uv_layers.new(name='UV')
    for poly in me.polygons:
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index; i, j = divmod(vi, ring)
            jj = j
            # avoid the seam jump: use the next ring value on the wrap face
            if j == 0 and any(me.loops[x].vertex_index % ring == ring - 1 for x in poly.loop_indices): jj = ring
            uvl.data[li].uv = (u[i], jj / ring)
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new('Swirl', me); sc.collection.objects.link(ob)
    ends = [(c[0], TUBE_R * taper[0]), (c[-1], TUBE_R)]
    return ob, ends


root = bpy.data.objects.new('Lollipop', None); sc.collection.objects.link(root)
candy = candy_mat()
swirl, ends = spiral_mesh(); swirl.data.materials.append(candy); swirl.parent = root
for i, (p, rad) in enumerate(ends):   # round caps on both rope ends
    bpy.ops.mesh.primitive_uv_sphere_add(radius=rad, location=tuple(p), segments=24, ring_count=12)
    s = bpy.context.object; s.name = f'Cap{i}'; s.scale = (1, 0.82, 1); s.data.materials.append(candy)
    bpy.ops.object.shade_smooth(); s.parent = root
bpy.ops.mesh.primitive_cylinder_add(radius=2.6 * mm, depth=STICK_LEN, vertices=32,
                                    location=(0, 0.002, -STICK_LEN / 2 - 0.0))
stick = bpy.context.object; stick.name = 'Stick'
stick.data.materials.append(plain('Stick', (0.86, 0.84, 0.8, 1), 0.85, Specular_IOR_Level=0.3))
bpy.ops.object.shade_smooth()   # stick is not parented: it does not spin

# ------------------------------------------------------------------ WORLD AND LIGHT
world = bpy.data.worlds.new('W'); sc.world = world; world.use_nodes = True
N = world.node_tree.nodes; L = world.node_tree.links
bg = N['Background']
tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sp.inputs[0])
mr = N.new('ShaderNodeMapRange'); L.new(sp.outputs['Z'], mr.inputs['Value'])
mr.inputs['From Min'].default_value = -0.1; mr.inputs['From Max'].default_value = 0.7
grad = N.new('ShaderNodeMix'); grad.data_type = 'RGBA'
L.new(mr.outputs[0], grad.inputs['Factor'])
grad.inputs['A'].default_value = (*[c * SKY_GAIN for c in SKY_HORIZON], 1)
grad.inputs['B'].default_value = (*[c * SKY_GAIN for c in SKY_ZENITH], 1)
lp = N.new('ShaderNodeLightPath')
amb = N.new('ShaderNodeMix'); amb.data_type = 'RGBA'
L.new(lp.outputs['Is Camera Ray'], amb.inputs['Factor'])
amb.inputs['A'].default_value = (0.55 * AMB, 0.62 * AMB, 0.75 * AMB, 1)       # what the candy sees: soft, a little blue
L.new(grad.outputs['Result'], amb.inputs['B'])
L.new(amb.outputs['Result'], bg.inputs['Color']); bg.inputs['Strength'].default_value = 1.0


def aim(ob, loc, target):
    ob.location = Vector(loc)
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()


def light(name, kind, loc, energy, target=(0, 0, 0), size=0.3, color=(1, 1, 1)):
    ld = bpy.data.lights.new(name, kind); ld.energy = energy; ld.color = color
    if kind == 'AREA': ld.size = size
    ob = bpy.data.objects.new(name, ld); sc.collection.objects.link(ob); aim(ob, loc, target)
    return ob


key = light('Key', 'AREA', (-0.35, -0.45, 0.3), KEY_ENERGY, size=0.6, color=(1, 0.97, 0.92))
sun = light('Sun', 'SUN', (0.3, 1.0, 0.6), SUN_STRENGTH, color=(1, 0.93, 0.8))
sun.data.angle = math.radians(2)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.30, segments=32, ring_count=16)
sundisc = bpy.context.object; sundisc.name = 'SunDisc'
sundisc.data.materials.append(emit('SunDisc', (1, 0.96, 0.88, 1), 40))
for attr in ('visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_shadow', 'visible_volume_scatter'):
    setattr(sundisc, attr, False)

# ------------------------------------------------------------------ CAMERA AND MOTION (pure functions of f)
cd = bpy.data.cameras.new('Cam'); cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 36; cd.clip_start = 0.005
cam = bpy.data.objects.new('Cam', cd); sc.collection.objects.link(cam); sc.camera = cam


def clamp(t): return min(1.0, max(0.0, t))
def ease(t): t = clamp(t); return t * t * (3 - 2 * t)
def ease_out(t): t = clamp(t); return 1 - (1 - t) ** 3
def lerp(x, y, t): return x + (y - x) * t
def V(*x): return Vector(x)


def pop_scale(f):
    """0.2 -> 1.08 at f 6 -> 1.0 at f 10: the lollipop pops in (soft pop SFX at 0.1 s)."""
    if f >= 10: return 1.0
    if f <= 6: return lerp(0.2, 1.08, ease_out(f / 6))
    return lerp(1.08, 1.0, ease((f - 6) / 4))


def spin_angle(f):
    """Turns. 0-1 s: a fast turn that settles. 1-6 s: speed grows 0.25 -> 1.3 turns/s.
    The rotation is CCW on screen, so the spiral arms seem to flow inward (the pull)."""
    t = f / FPS
    if t <= 1.0:
        return 0.9 * ease_out(t)
    if t <= 6.0:
        x = t - 1.0
        return 0.9 + 0.25 * x + 0.5 * (1.3 - 0.25) / 5.0 * x * x
    return spin_angle(6 * FPS) + 0.3 * (t - 6.0)   # sky: slow, calm turn


def shot(f):
    """Return (camera position, target, lens mm, roll rad)."""
    if f < CUT:
        u = ease(f / (CUT - 6))
        if CAM_SPIN == 'A':      # frontal push-in: full lollipop -> the spiral fills the frame
            d = lerp(0.46, 0.165, u)
            return V(0, -d, 0), V(0, 0, lerp(-0.045, 0.0, u)), 85, 0.0
        az = math.radians(lerp(35, 0, u)); d = lerp(0.50, 0.17, u)   # B: orbit in, slight dutch
        return V(-d * math.sin(az), -d * math.cos(az), lerp(0.06, 0.0, u)), V(0, 0, lerp(-0.04, 0, u)), 85, \
            math.radians(lerp(-8, 0, u))
    g = f - CUT; u = g / (239 - CUT)
    if CAM_SKY == 'A':           # low angle, slow push-in
        d = lerp(0.26, 0.225, ease(u)); el = math.radians(20)
        return V(0.04, -d * math.cos(el), -d * math.sin(el) - 0.01), V(0, 0, -0.025), 50, 0.0
    d = lerp(0.10, 0.30, ease_out(u)); el = math.radians(lerp(5, 18, ease_out(u)))   # B: pull back
    return V(0.03, -d * math.cos(el), -d * math.sin(el)), V(0, 0, lerp(0, -0.025, ease_out(u))), 50, 0.0


def apply(f):
    pos, tgt, lens, roll = shot(f)
    cam.location = pos
    from mathutils import Quaternion
    q = (tgt - pos).to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), roll)   # roll = dutch angle
    cam.rotation_euler = q.to_euler()
    cd.lens = lens
    cd.dof.use_dof = not a.previz
    cd.dof.focus_distance = (pos - Vector((0, 0, 0))).length; cd.dof.aperture_fstop = 2.8 if f < CUT else 4.0
    s = pop_scale(f); root.scale = (s, s, s)
    root.rotation_euler = (0, -2 * math.pi * spin_angle(f), 0)
    stick.scale = (1, 1, 1) if f >= 10 else (s, s, s)
    stick.location = (0, 0.002, -STICK_LEN / 2 * stick.scale[2])
    # the sun disc sits just past the upper-right edge of the candy, seen from the camera
    edge = V(0.024, 0, 0.027) if f >= CUT else V(0.30, 0, 0.55)
    dirv = (edge - pos).normalized(); sundisc.location = pos + dirv * 6.0
    aim(sun, sundisc.location, (0, 0, 0))
    key.data.energy = KEY_ENERGY * (1.0 if f < CUT else float(env('SKYKEY', '1.3')))
    sun.data.energy = SUN_STRENGTH * (1.0 if f < CUT else float(env('SKYSUN', '3.0')))


# ------------------------------------------------------------------ RENDER SETTINGS
sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'
cy.samples = a.samples; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.02
cy.use_denoising = True
try: cy.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
cy.seed = 0; cy.use_animated_seed = False
cy.max_bounces = 8; cy.transparent_max_bounces = 4
sc.render.use_persistent_data = True
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, a.pct
sc.render.fps = FPS
sc.render.use_motion_blur = not a.previz; sc.render.motion_blur_shutter = 0.5
vs = sc.view_settings; vs.exposure = EXPOSURE
try: vs.view_transform = 'Standard'; vs.look = 'None'
except TypeError: pass
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'


if a.save: apply(a.start); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.save))
os.makedirs(a.out, exist_ok=True)
for f in range(a.start, a.end + 1, a.step):
    path = os.path.join(a.out, f'f{f:04d}.png')
    if os.path.exists(path): continue
    t0 = time.time()
    if sc.render.use_motion_blur:
        # key the transforms at f-1, f, f+1 so Cycles sees the real motion
        for ob in (root, cam, stick): ob.animation_data_clear()
        for ff in (f - 1, f, f + 1):
            apply(ff if (ff < CUT) == (f < CUT) else f)   # no blur across the cut
            for ob in (root, cam, stick):
                ob.keyframe_insert('location', frame=ff); ob.keyframe_insert('rotation_euler', frame=ff)
                ob.keyframe_insert('scale', frame=ff)
        sc.frame_set(f)
    apply(f)
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print(f'frame {f} {time.time() - t0:.1f}s', flush=True)
