"""3D shot template. Blender as a Python module (bpy), Cycles CPU. Replace the MODEL section with your object.

  python scene.py -- --start 0 --end 299 --samples 28 --pct 100 --out frames
  python scene.py -- --start 120 --end 120 --samples 16 --pct 50 --out preview   # quick look
  python scene.py -- --start 0 --end 299 --mask --out masks                     # hero silhouette for comp
  python scene.py -- --start 0 --end 299 --region Hero --out regions            # re-render a box only

Frame 0 here = <time> s in the edit. Frames that exist are skipped, so a stopped run resumes.
"""
import argparse, math, os, sys, time
import bpy
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument('--start', type=int, default=0); ap.add_argument('--end', type=int, default=0)
ap.add_argument('--samples', type=int, default=28); ap.add_argument('--pct', type=int, default=100)
ap.add_argument('--out', default='frames'); ap.add_argument('--save', default='', help='also save a .blend to inspect')
ap.add_argument('--mask', action='store_true', help='white silhouette of MASK_OBJECTS on transparent')
ap.add_argument('--region', default='', help='comma list of objects: render only the box around them')
a = ap.parse_args(argv)

HERE = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
mm = 0.001

# ------------------------------------------------------------------ PARAMETERS (change the look here)
W, H, FPS = 1080, 1920, 30
HERO_COLOR = (0.55, 0.0, 0.004, 1)   # linear RGB. Check brand colors in a still, not by eye in the node editor.
BACKDROP = (0.45, 0.02, 0.02)
EXPOSURE = -0.8
MASK_OBJECTS = ['Hero']

# ------------------------------------------------------------------ MATERIALS
def mat(name, color, rough=0.4, metal=0.0, transmission=0.0, ior=1.45):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    for k, v in (('Base Color', color), ('Roughness', rough), ('Metallic', metal),
                 ('Transmission Weight', transmission), ('IOR', ior)):
        if k in b.inputs: b.inputs[k].default_value = v
    return m

# ------------------------------------------------------------------ MODEL (only what light must touch)
bpy.ops.mesh.primitive_uv_sphere_add(radius=40 * mm, location=(0, 0, 40 * mm), segments=64, ring_count=32)
hero = bpy.context.object; hero.name = 'Hero'; hero.data.materials.append(mat('HeroPaint', HERO_COLOR, 0.35))
bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_plane_add(size=4, location=(0, 0, 0))
floor = bpy.context.object; floor.name = 'Floor'; floor.data.materials.append(mat('Floor', (0.8, 0.75, 0.7, 1), 0.6))

# ------------------------------------------------------------------ LIGHT
world = bpy.data.worlds.new('W'); sc.world = world; world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (*BACKDROP, 1)
def area(name, loc, size, energy, target=(0, 0, 0.04)):
    ld = bpy.data.lights.new(name, 'AREA'); ld.size = size; ld.energy = energy
    ob = bpy.data.objects.new(name, ld); sc.collection.objects.link(ob); ob.location = loc
    d = Vector(target) - Vector(loc); ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return ob
key = area('Key', (0.3, -0.3, 0.35), 0.5, 40)
rim = area('Rim', (-0.3, 0.25, 0.3), 0.4, 25)

# ------------------------------------------------------------------ CAMERA: a pure function of the frame
cd = bpy.data.cameras.new('Cam'); cd.lens = 70
cam = bpy.data.objects.new('Cam', cd); sc.collection.objects.link(cam); sc.camera = cam
def ease(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)
def lerp(x, y, t): return x + (y - x) * t
def shot(f):
    """Return camera position and target for frame f. All motion lives here."""
    u = ease(f / 120)
    pos = Vector((lerp(-0.1, 0.0, u), lerp(-0.45, -0.38, u), lerp(0.05, 0.12, u)))
    return pos, Vector((0, 0, 0.04))
def apply(f):
    pos, tgt = shot(f)
    cam.location = pos; cam.rotation_euler = (tgt - pos).to_track_quat('-Z', 'Y').to_euler()

# ------------------------------------------------------------------ RENDER SETTINGS
sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'
cy.samples = a.samples; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.02
cy.use_denoising = True
try: cy.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
cy.seed = 0; cy.use_animated_seed = False   # same noise every run: region patches blend in
sc.render.use_persistent_data = True
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, a.pct
sc.render.fps = FPS
vs = sc.view_settings; vs.exposure = EXPOSURE
try: vs.view_transform = 'Standard'; vs.look = 'None'   # AgX/Filmic shift saturated brand colors
except TypeError: pass
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'

if a.mask:
    for ob in sc.objects:
        if ob.type == 'MESH' and ob.name not in MASK_OBJECTS: ob.hide_render = True
    sc.render.film_transparent = True; cy.samples = 1; cy.use_denoising = False; cy.use_adaptive_sampling = False
    cy.filter_width = 0.01

if a.save: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.save))
os.makedirs(a.out, exist_ok=True)
for f in range(a.start, a.end + 1):
    path = os.path.join(a.out, f'f{f:04d}.png')
    if os.path.exists(path): continue
    t0 = time.time(); apply(f); sc.render.filepath = path
    if a.region:
        from bpy_extras.object_utils import world_to_camera_view
        bpy.context.view_layer.update()
        xs, ys = [], []
        for name in a.region.split(','):
            ob = sc.objects[name]
            for c in ob.bound_box:
                v = world_to_camera_view(sc, cam, ob.matrix_world @ Vector(c))
                if v.z > 0: xs.append(v.x); ys.append(v.y)
        if not xs: continue
        mx, my = 60 / W, 60 / H
        r = sc.render; r.use_border = True; r.use_crop_to_border = False   # keep film_transparent OFF here
        r.border_min_x, r.border_max_x = max(0, min(xs) - mx), min(1, max(xs) + mx)
        r.border_min_y, r.border_max_y = max(0, min(ys) - my), min(1, max(ys) + my)
        with open(path[:-4] + '.box', 'w') as fh:   # pixel box, top-left origin
            fh.write(f'{r.border_min_x * W:.0f} {(1 - r.border_max_y) * H:.0f} {r.border_max_x * W:.0f} {(1 - r.border_min_y) * H:.0f}')
    bpy.ops.render.render(write_still=True)
    print(f'frame {f} {time.time() - t0:.1f}s', flush=True)
