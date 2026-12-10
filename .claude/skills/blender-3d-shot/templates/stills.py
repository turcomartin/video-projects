"""Hero-stills template: render a few perfect stills of a flat object that faces the camera, then animate
them in comp (rotate, zoom, tilt, motion blur). See SKILL.md section 7. Blender as a Python module, Cycles CPU.

  python stills.py -- --which front,back,part --samples 128 --out public/stills
  python stills.py -- --which front --size 500 --samples 16 --out test/stills     # quick look

Why it works: the light is symmetric around the view axis (a ring of lights in front, or a sun right
behind the centre), so a still rotated in comp looks the same as a real spin.

Outputs (16-bit RGBA PNG, transparent background, object centred):
  front.png  the face, ring light            (spin shots)
  back.png   the same face, sun behind it    (a backlit glow: use a translucent or SSS material)
  part.png   a part that does not spin (a stick, a handle), its own layer
Replace the MODEL section with your object. Keep the light and camera rules.
"""
import argparse, math, os, sys, time
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument('--which', default='front,back,part')
ap.add_argument('--samples', type=int, default=128)
ap.add_argument('--size', type=int, default=0, help='override the pixel size (tests)')
ap.add_argument('--out', default='public/stills')
a = ap.parse_args(argv)
mm = 0.001
env = os.environ.get

# ------------------------------------------------------------------ PARAMETERS (tune with env vars, no code edits)
RADIUS = 40 * mm                     # object radius: the still frames it with a small margin
MARGIN = 1.04
FRONT_PX = int(env('FRONT_PX', '2400'))   # at least the largest size on screen
BACK_PX = int(env('BACK_PX', '1600'))
EXPOSURE = float(env('EXP', '-1.0'))
RING = float(env('RING', '0.7'))     # power of each of the 12 ring lights
FILL = float(env('FILL', '1.0'))
SUN = float(env('SUN', '60'))        # the sun behind the object (back.png)
GLOW = float(env('GLOW', '0.8'))     # translucent share of the material in back.png
COLOR = (0.45, 0.03, 0.07, 1)        # linear RGB. Check a test still with qc_frames.py (white% ~0)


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
    cy.seed = 0; cy.max_bounces = 12; cy.transmission_bounces = 12
    sc.render.film_transparent = True
    sc.view_settings.exposure = EXPOSURE
    try: sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    except TypeError: pass
    im = sc.render.image_settings; im.file_format = 'PNG'; im.color_mode = 'RGBA'; im.color_depth = '16'
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.5, 0.56, 0.68, 1)   # soft fill, even all round
    w.node_tree.nodes['Background'].inputs[1].default_value = 0.8
    return sc


def material(backlit=False):
    """Glossy coated material. Backlit: mixed with Translucent so the sun glows through it (no refraction,
    so the background stays transparent)."""
    m = bpy.data.materials.new('Hero'); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; b = N['Principled BSDF']
    setp(b, Base_Color=COLOR, Roughness=0.15, Coat_Weight=0.6, Coat_Roughness=0.03)
    if not backlit:
        return m
    tr = N.new('ShaderNodeBsdfTranslucent'); tr.inputs['Color'].default_value = COLOR
    mix = N.new('ShaderNodeMixShader'); mix.inputs[0].default_value = GLOW
    L.new(b.outputs[0], mix.inputs[1]); L.new(tr.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], N['Material Output'].inputs['Surface'])
    return m


# ------------------------------------------------------------------ MODEL (replace: a flat object in the XZ plane, facing -Y)
def model(sc, mat):
    """Placeholder: a beveled disc. Close and tuck every end of procedural geometry (SKILL.md section 3)."""
    bpy.ops.mesh.primitive_cylinder_add(radius=RADIUS, depth=8 * mm, vertices=128, rotation=(math.pi / 2, 0, 0))
    ob = bpy.context.object
    bv = ob.modifiers.new('Bevel', 'BEVEL'); bv.width = 3 * mm; bv.segments = 6
    bpy.ops.object.shade_smooth(); ob.data.materials.append(mat)
    return ob


# ------------------------------------------------------------------ CAMERA AND LIGHT
def ortho_cam(sc, half_w, half_h, px, center=(0, 0, 0)):
    cd = bpy.data.cameras.new('Cam'); cd.type = 'ORTHO'; cd.ortho_scale = 2 * max(half_w, half_h)
    cd.clip_start = 0.005; cd.clip_end = 10
    cam = bpy.data.objects.new('Cam', cd); sc.collection.objects.link(cam); sc.camera = cam
    cam.location = (center[0], -1.0, center[2]); cam.rotation_euler = (math.pi / 2, 0, 0)
    r = sc.render; r.resolution_percentage = 100
    if half_w >= half_h: r.resolution_x, r.resolution_y = px, int(round(px * half_h / half_w))
    else: r.resolution_y, r.resolution_x = px, int(round(px * half_w / half_h))


def light(sc, name, kind, loc, energy, target=(0, 0, 0), size=0.3, shape='SQUARE', color=(1, 1, 1)):
    ld = bpy.data.lights.new(name, kind); ld.energy = energy; ld.color = color
    if kind == 'AREA': ld.size = size; ld.shape = shape
    ob = bpy.data.objects.new(name, ld); sc.collection.objects.link(ob); ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return ob


def ring_light(sc, n=12, radius=0.22, dist=0.45):
    """Symmetric around the view axis: the highlights do not turn when comp rotates the still."""
    for k in range(n):
        t = 2 * math.pi * k / n
        light(sc, f'Ring{k}', 'AREA', (radius * math.cos(t), -dist, radius * math.sin(t)), RING, size=0.25,
              shape='DISK')   # square lights mirror as squares on a flat face: not symmetric
    light(sc, 'Fill', 'AREA', (0, -0.6, 0), FILL, size=0.8, shape='DISK')


def render(sc, path):
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    t0 = time.time(); sc.render.filepath = path; bpy.ops.render.render(write_still=True)
    print(f'{os.path.basename(path)} {sc.render.resolution_x}x{sc.render.resolution_y} {time.time() - t0:.0f}s', flush=True)


# ------------------------------------------------------------------ THE STILLS
def front():
    sc = reset(); model(sc, material()); ring_light(sc)
    ortho_cam(sc, RADIUS * MARGIN, RADIUS * MARGIN, a.size or FRONT_PX)
    render(sc, os.path.join(a.out, 'front.png'))


def back():
    sc = reset(); model(sc, material(backlit=True))
    sun = light(sc, 'Sun', 'SUN', (0, 1, 0), SUN, color=(1, 0.93, 0.8)); sun.data.angle = math.radians(1.5)
    light(sc, 'Front', 'AREA', (0, -0.6, 0), FILL * 2.5, size=0.8, shape='DISK')   # keeps the face readable
    ortho_cam(sc, RADIUS * MARGIN, RADIUS * MARGIN, a.size or BACK_PX)
    render(sc, os.path.join(a.out, 'back.png'))


def part():
    """A part that does not spin (here a stick under the object): its own layer, its own light."""
    sc = reset(); length = 150 * mm
    bpy.ops.mesh.primitive_cylinder_add(radius=2.6 * mm, depth=length, vertices=48, location=(0, 0, -length / 2))
    bpy.ops.object.shade_smooth()
    m = bpy.data.materials.new('Part'); m.use_nodes = True
    setp(m.node_tree.nodes['Principled BSDF'], Base_Color=(0.86, 0.84, 0.8, 1), Roughness=0.85)
    bpy.context.object.data.materials.append(m)
    ortho_cam(sc, 4 * mm, length / 2, a.size or FRONT_PX, center=(0, 0, -length / 2))
    light(sc, 'Key', 'AREA', (-0.3, -0.4, -0.02), 12, target=(0, 0, -0.07), size=0.6)
    render(sc, os.path.join(a.out, 'part.png'))


for w in a.which.split(','):
    {'front': front, 'back': back, 'part': part}[w]()
