"""Realistic adult female lips as one sculpted heightfield of the lower face.

All shape values in mm. The face looks toward -Y. Mouth line centre is at the origin.
v3: changes from the anatomy review (profiles, gull-wing mouth line, tapered and tucked corners,
lower-lip lobes, white roll, converging philtral columns, separate teeth, mentolabial groove, nose base)
and from the art-director review (true matte, crisp border, fanned lip lines, wet line, finer pores).

Attributes on the mesh: lip, upper, inner (mouth opening), teeth, wet (wet band), lineu (lip-line angle),
tlip (0 at the mouth line .. 1 at the border), nostril.
"""
import math
import numpy as np
import bpy
from mathutils import Vector

W = float(__import__('os').environ.get('MOUTH_W', 30.0))   # half mouth width (30 = the CC0 head's mouth slit)
MATTE_RED = (0.18, 0.002, 0.009, 1)  # linear; reference blood red, about sRGB #8C0A12
STEP = 0.25       # grid step
X0, X1, Z0, Z1 = -80.0, 80.0, -100.0, 64.0


def _sig(v): return 1 / (1 + np.exp(-np.clip(v, -60, 60)))
def _ss(v): v = np.clip(v, 0, 1); return v * v * (3 - 2 * v)
def lerp_(a, b, t): return a + (b - a) * t


def shape():
    xs = np.arange(X0, X1 + 1e-6, STEP); zs = np.arange(Z0, Z1 + 1e-6, STEP)
    X, Z = np.meshgrid(xs, zs)            # rows = z, cols = x
    ax = np.abs(X)
    s = np.clip(1 - (X / W) ** 2, 0, 1)
    sw = np.exp(-(X / 30) ** 2)                                  # smooth falloff to the cheeks (no crease)
    g = lambda v, c, w: np.exp(-((v - c) / w) ** 2)
    # mouth line: gull wing (tubercle pushes it down at the centre)
    t = np.clip(ax / W, 0, 1)
    # v5 proportions from the client reference (front view): upper 0.36 W, lower 0.53 W, bow peaks at 0.235 W
    # mouth line = the CC0 head's own slit (measured), so only one dark line shows
    m = np.interp(np.abs(X), [0, 4, 8, 12, 16, 18, 20, 24, 26, 28, 30, 40, 80],
                  [0, 0, 0.4, 0.8, 1.0, 1.0, 0.6, 0.2, 0.0, -0.4, -0.8, -2.0, -2.0])
    # borders: tapered wedge corners, V-shaped Cupid's bow dip
    tp = 0.235
    side = np.clip((1 - t) / (1 - tp), 0, None) ** 0.95             # near-straight run from the peak to a sharp corner
    bow = 1 - 0.2 * (1 - np.clip(t / tp, 0, 1) ** 2) ** 2           # soft rounded peaks, shallow dip
    U = m + 0.36 * W * np.where(t > tp, side, bow)
    L = m - 0.53 * W * np.clip(1 - t ** 2.2, 0, 1) ** 0.6           # full, rounded U
    D = X ** 2 / 105.0                                           # face curvature (mm back from front)
    # skin falloff follows a smooth border (the real border bends sharply at the corners -> vertical creases)
    Us = m + 8.0 * np.exp(-(X / 21) ** 2); Ls = m - 11.5 * np.exp(-(X / 21) ** 2)
    k = 1.5   # smooth max / min (no kink where the two borders cross)
    above = np.clip(Z - k * np.logaddexp(U / k, Us / k), 0, None)
    below = np.clip(-k * np.logaddexp(-L / k, -Ls / k) - Z, 0, None)
    col_c = 5.6 - 0.15 * np.clip(above, 0, 15)                   # philtral columns converge upward
    up_sk = 5.5 * sw * np.exp(-above / 13) \
        + 0.9 * g(ax, col_c, 1.9) * np.exp(-above / 12) * (Z > U) \
        - 0.6 * g(X, 0, 2.4) * np.exp(-above / 15) * (Z > U)
    lo_sk = 4.5 * sw * np.exp(-below / 6) - 2.8 * g(Z, L - 6.5, 3.5) * np.exp(-(X / 20) ** 2) \
        + 4.0 * g(Z, L - 22, 10) * np.exp(-(X / 24) ** 2)
    # nose base (top of frame, mostly in shadow): columella, alar wings, nostrils
    lift = _ss((Z - 20) / 14)
    nose = 15 * lift * np.exp(-(X / (8 + 0.35 * np.clip(Z - 20, 0, None))) ** 2) \
        + 7 * _ss((Z - 19) / 7) * g(ax, 13.5, 5.0) * np.exp(-np.clip(Z - 26, 0, None) / 6)   # alar wings
    nostril = _ss((Z - 20.5) / 1.5) * (1 - _ss((Z - 23.5) / 2.5)) * g(ax, 7.5, 2.6)
    nose -= 1.5 * nostril
    nose = nose * 0.0; nostril = nostril * 0.0   # nose is out of frame (frame top = nose base); kept for a wider crop later
    gap = float(__import__('os').environ.get('GAP', 0.0)) * np.clip(1 - (X / 19) ** 2, 0, 1) ** 1.3   # 0 = closed (reference)
    mu, ml = m + gap, m - gap
    tz = np.clip((Z - L) / np.maximum(U - L, 1e-3), 0, 1)
    skin_in = lerp_(4.5 * sw, 5.5 * sw + 0.9 * g(ax, 5.4, 1.9) * np.exp(-np.clip(U - Z, 0, None) / 1.2)
                    - 0.6 * g(X, 0, 2.4), tz)
    inside = (Z <= U) & (Z >= L)
    P = np.where(Z > U, up_sk, np.where(Z < L, lo_sk, skin_in)) + nose
    # lip volumes: soft rise from the border, upper lip ahead of the lower
    tu = np.clip((Z - mu) / np.maximum(U - mu, 1e-3), 0, 1)
    tl = np.clip((ml - Z) / np.maximum(ml - L, 1e-3), 0, 1)
    pu = 0.3 / 1.15; pl = 0.32 / 1.02
    fu = tu ** 0.3 * (1 - tu) ** 0.85 / (pu ** 0.3 * (1 - pu) ** 0.85)
    fl = tl ** 0.32 * (1 - tl) ** 0.7 / (pl ** 0.32 * (1 - pl) ** 0.7)
    Au = 0.23 * W * s ** 0.45 + 1.0 * g(X, 0, 4.5) * s            # puffy, rounded upper lip (reference)
    Al = 0.27 * W * s ** 0.45 * (1 + 0.08 * g(ax, 8, 5) - 0.06 * g(X, 0, 3))   # full, two soft lobes
    P += np.where((Z > m) & inside, Au * fu, 0) + np.where((Z <= m) & inside, Al * fl, 0)
    # white roll (thin raised band just outside each border)
    P += 0.35 * g(Z, U + 0.6, 0.6) * s ** 0.3 + 0.25 * g(Z, L - 0.6, 0.6) * s ** 0.3
    # corners: lower lip tucks under the upper; modiolus
    P -= 0.8 * g(ax, W - 2, 2.5) * (Z < m) * g(Z, m, 3.0)      # local to the corner
    P -= 1.4 * g(Z, m, 1.2) * g(ax, W + 0.5, 2.5)
    P += 1.0 * g(ax, W + 10, 5) * g(Z, m - 2, 8)
    # mouth opening: upper teeth in the upper part, dark elsewhere
    inner = ((Z < mu) & (Z > ml) & (gap > 0.08)).astype(float)
    tz_in = np.clip((Z - ml) / np.maximum(mu - ml, 1e-3), 0, 1)
    teeth = inner * (ax < 15) * (tz_in > 0.30)
    grooves = sum(np.exp(-((X - k) / 0.6) ** 2) for k in (0.0, -8.5, 8.5, -15.0, 15.0))
    edge = _ss((tz_in - 0.30) / 0.25)                             # rounded incisal edge
    P = np.where(teeth > 0, skin_in - 2.6 - 1.0 * grooves - 0.03 * X ** 2 - 0.8 * (1 - edge),
                 np.where(inner > 0, skin_in - 6.0, P))
    teeth_f = teeth * np.clip(1 - (X / 16) ** 2, 0, 1) ** 0.8 * (1 - 0.7 * grooves.clip(0, 1)) * (0.4 + 0.6 * edge)
    P -= 0.6 * g(Z, m, 0.35) * np.clip(s * 4, 0, 1) * (1 - inner)   # contact crease where the lips close
    Y = D - P
    lip = _sig((U - Z) / 0.18) * _sig((Z - L) / 0.2) * np.clip(s * 8, 0, 1) * (1 - inner)   # slightly soft edge (reference)
    upper = (Z > m).astype(float)
    wet = lip * (np.exp(-np.clip(Z - mu, 0, None) / 1.0) * (Z > m) + np.exp(-np.clip(ml - Z, 0, None) / 1.0) * (Z <= m))
    lineu = np.arctan2(X, np.abs(Z - m) + 18)
    tlip = np.where(Z > m, tu, tl)
    crease = 0.55 * np.exp(-((Z - m) / 0.3) ** 2) * np.exp(-np.maximum(0, np.abs(X) - (W - 2)) ** 2 / 2.0) * np.clip(s * 6, 0, 1) * (gap.max() < 0.08 if np.ndim(gap) else 1)
    attrs = {'crease': crease, 'lip': lip, 'upper': upper, 'inner': inner, 'teeth': teeth_f, 'wet': wet, 'lineu': lineu,
             'tlip': tlip, 'nostril': nostril}
    return xs, zs, X, Y, Z, m, attrs


class Lips:
    def __init__(self, rouge, link, mesh=True):
        self.material = self._material()
        if not mesh: return
        xs, zs, X, Y, Z, m, attrs = shape()
        self.xs, self.zs, self.X, self.Y, self.Z, self.LIP, self.M = xs, zs, X, Y, Z, attrs['lip'], m
        nz, nx = X.shape
        verts = np.stack([X, Y, Z], -1).reshape(-1, 3) * 0.001
        idx = np.arange(nz * nx).reshape(nz, nx)
        faces = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4)
        me = bpy.data.meshes.new('Mouth')
        me.vertices.add(len(verts)); me.vertices.foreach_set('co', verts.astype(np.float32).ravel())
        me.loops.add(faces.size); me.loops.foreach_set('vertex_index', faces.astype(np.int32).ravel())
        me.polygons.add(len(faces)); me.polygons.foreach_set('loop_start', (np.arange(len(faces)) * 4).astype(np.int32))
        me.polygons.foreach_set('loop_total', np.full(len(faces), 4, np.int32))
        me.update(calc_edges=True); me.validate()
        me.polygons.foreach_set('use_smooth', np.ones(len(faces), bool))
        for name, arr in attrs.items():
            at = me.attributes.new(name, 'FLOAT', 'POINT'); at.data.foreach_set('value', np.asarray(arr, np.float32).ravel())
        self.ob = link(bpy.data.objects.new('Mouth', me))
        self.ob.data.materials.append(self.material)

    def _material(self):
        m = bpy.data.materials.new('MouthMat'); m.use_nodes = True; nt = m.node_tree; nd = nt.nodes; L = nt.links
        out = nd['Material Output']; skin = nd['Principled BSDF']
        def setv(b, d):
            for k, v in d.items():
                if k in b.inputs: b.inputs[k].default_value = v
        def attr(name):
            a = nd.new('ShaderNodeAttribute'); a.attribute_name = name; return a.outputs['Fac']
        def op(o, a, b, clamp=True):
            n = nd.new('ShaderNodeMath'); n.operation = o; n.use_clamp = clamp
            for k, s in enumerate((a, b)):
                if isinstance(s, (int, float)): n.inputs[k].default_value = s
                else: L.new(s, n.inputs[k])
            return n.outputs[0]
        def mixc(fac, a, b):
            n = nd.new('ShaderNodeMix'); n.data_type = 'RGBA'
            for sock, v in ((0, fac), (6, a), (7, b)):
                if isinstance(v, (tuple, int, float)): n.inputs[sock].default_value = v
                else: L.new(v, n.inputs[sock])
            return n.outputs[2]
        lip, up, inner, teeth, wet, lineu, tlip, nostril = (attr(k) for k in
            ('lip', 'upper', 'inner', 'teeth', 'wet', 'lineu', 'tlip', 'nostril'))
        tc = nd.new('ShaderNodeTexCoord'); sep = nd.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs[0])
        # paint sweep (animated): lower lip where x < XL, upper lip where x > XU
        def val(name):
            n = nd.new('ShaderNodeValue'); n.name = name; n.label = name; return n
        self.XL, self.XU = val('XL'), val('XU')
        soft = 0.004
        bowf = op('MULTIPLY', op('ABSOLUTE', sep.outputs['Z'], 0, False), 0.5, False)     # curved paint front (follows the stroke)
        bowl = op('MULTIPLY', op('ABSOLUTE', op('ADD', sep.outputs['Z'], 0.007, False), 0, False), 0.5, False)        # front centered on the lower lip
        bowu = op('MULTIPLY', op('ABSOLUTE', op('SUBTRACT', sep.outputs['Z'], 0.006, False), 0, False), 0.5, False)   # front centered on the upper lip
        low = op('DIVIDE', op('SUBTRACT', op('SUBTRACT', self.XL.outputs[0], bowl, False), sep.outputs['X'], False), soft)
        upm = op('DIVIDE', op('SUBTRACT', op('SUBTRACT', sep.outputs['X'], bowu, False), self.XU.outputs[0], False), soft)
        paint = op('ADD', op('MULTIPLY', low, op('SUBTRACT', 1.0, up)), op('MULTIPLY', upm, up))
        # lip lines: perpendicular to the mouth line, fanning out to the corners (~0.7 mm spacing)
        cmb = nd.new('ShaderNodeCombineXYZ')
        L.new(op('MULTIPLY', lineu, 22.0, False), cmb.inputs[0]); L.new(op('MULTIPLY', sep.outputs['Z'], 150.0, False), cmb.inputs[1])
        lines = nd.new('ShaderNodeTexNoise'); lines.inputs['Scale'].default_value = 1.0; lines.inputs['Detail'].default_value = 3
        L.new(cmb.outputs[0], lines.inputs['Vector'])
        crisp = nd.new('ShaderNodeMapRange'); crisp.inputs['From Min'].default_value = 0.42; crisp.inputs['From Max'].default_value = 0.58
        L.new(lines.outputs['Fac'], crisp.inputs['Value']); linesF = crisp.outputs['Result']
        # lines stronger in the middle of the lip body, fade at the border and the wet line
        body = op('MULTIPLY', op('MULTIPLY', tlip, 4.0), op('SUBTRACT', 1.0, tlip))
        lines_amt = op('MULTIPLY', op('MULTIPLY', lip, body), op('SUBTRACT', 1.0, op('MULTIPLY', paint, 0.25)))   # lip lines stay visible under the paint
        vor = nd.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = 1300      # pores: small pits ~0.35 mm apart
        L.new(tc.outputs['Object'], vor.inputs['Vector'])
        pit = op('SUBTRACT', 1.0, op('MULTIPLY', vor.outputs['Distance'], 3.0))           # 1 at a pore centre
        pores = nd.new('ShaderNodeTexNoise'); pores.inputs['Scale'].default_value = 2500; pores.inputs['Detail'].default_value = 2
        L.new(tc.outputs['Object'], pores.inputs['Vector'])
        # fine skin creases: noise stretched along one direction (~1.5 mm), plus deeper pores
        crs = nd.new('ShaderNodeTexNoise'); crs.inputs['Scale'].default_value = 1.0; crs.inputs['Detail'].default_value = 3
        cm = nd.new('ShaderNodeVectorMath'); cm.operation = 'MULTIPLY'; cm.inputs[1].default_value = (250, 800, 800)
        L.new(tc.outputs['Object'], cm.inputs[0]); L.new(cm.outputs[0], crs.inputs['Vector'])
        crease_h = op('MULTIPLY', op('ABSOLUTE', op('SUBTRACT', crs.outputs['Fac'], 0.5, False), 0, False), -1.6, False)
        skin_h = op('ADD', op('SUBTRACT', op('MULTIPLY', pores.outputs['Fac'], 0.6, False), op('MULTIPLY', pit, 1.4, False), False), crease_h, False)
        # lip micro texture: fine irregular bumps and short breaks in the lines (living tissue, not vinyl)
        lmic = nd.new('ShaderNodeTexNoise'); lmic.inputs['Scale'].default_value = 1800.0; lmic.inputs['Detail'].default_value = 6
        L.new(tc.outputs['Object'], lmic.inputs['Vector'])
        lbrk = nd.new('ShaderNodeTexVoronoi'); lbrk.inputs['Scale'].default_value = 700.0
        L.new(tc.outputs['Object'], lbrk.inputs['Vector'])
        lip_mic = op('MULTIPLY', op('ADD', op('MULTIPLY', lmic.outputs['Fac'], 0.8, False), op('MULTIPLY', lbrk.outputs['Distance'], -0.6, False), False), lip, False)
        linesF = op('MULTIPLY', linesF, op('ADD', op('MULTIPLY', lbrk.outputs['Distance'], 0.8, False), 0.6, False), False)
        hgt = op('ADD', lip_mic, op('MULTIPLY', linesF, lines_amt, False), False)
        hgt = op('ADD', hgt,
                 op('MULTIPLY', skin_h, op('MULTIPLY', op('SUBTRACT', 1.0, lip), 6.0), False), False)
        bump = nd.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 1.0; bump.inputs['Distance'].default_value = 0.00015
        L.new(hgt, bump.inputs['Height'])
        # skin
        setv(skin, {'Base Color': (0.60, 0.36, 0.28, 1), 'Subsurface Weight': 1.0,
                    'Subsurface Radius': (1.0, 0.38, 0.22), 'Subsurface Scale': 0.0018, 'Specular IOR Level': 0.5})
        # living skin: oily and dry patches (roughness 0.30-0.50), warmer flush around the mouth
        sn = nd.new('ShaderNodeTexNoise'); sn.inputs['Scale'].default_value = 90.0; sn.inputs['Detail'].default_value = 4.0
        L.new(op('ADD', op('MULTIPLY', sn.outputs['Fac'], 0.20, False), 0.30, False), skin.inputs['Roughness'])
        flush = nd.new('ShaderNodeTexNoise'); flush.inputs['Scale'].default_value = 25.0
        base = mixc(op('MULTIPLY', flush.outputs['Fac'], 0.6), (0.60, 0.36, 0.28, 1), (0.62, 0.30, 0.25, 1))
        mot = nd.new('ShaderNodeTexNoise'); mot.inputs['Scale'].default_value = 300.0; mot.inputs['Detail'].default_value = 2
        L.new(tc.outputs['Object'], mot.inputs['Vector'])                                  # mottling and dark pore tint
        dk = op('ADD', op('MULTIPLY', mot.outputs['Fac'], 0.30), op('MULTIPLY', pit, 0.10))
        L.new(mixc(dk, base, (0.48, 0.27, 0.21, 1)), skin.inputs['Base Color'])
        skin.inputs['Sheen Weight'].default_value = 0.25; skin.inputs['Sheen Roughness'].default_value = 0.4   # peach fuzz
        # bare lips: redder and darker near the mouth line, lighter inside the border
        bare = nd.new('ShaderNodeBsdfPrincipled')
        L.new(mixc(tlip, (0.36, 0.08, 0.08, 1), (0.48, 0.15, 0.13, 1)), bare.inputs['Base Color'])
        setv(bare, {'Roughness': 0.4, 'Subsurface Weight': 0.6, 'Subsurface Radius': (1.0, 0.3, 0.2), 'Subsurface Scale': 0.0015})
        # matte lipstick: opaque, velvety, pigment a bit darker in the line grooves
        red = nd.new('ShaderNodeBsdfPrincipled')
        L.new(mixc(op('MULTIPLY', linesF, 0.35), MATTE_RED, (0.12, 0.0, 0.006, 1)), red.inputs['Base Color'])
        # matte upper lip, satin lower lip (reference)
        L.new(op('ADD', op('MULTIPLY', linesF, 0.12, False), 0.34, False), red.inputs['Roughness'])   # glossy: one crisp streak
        setv(red, {'Specular IOR Level': 0.45, 'Sheen Weight': 0.15, 'Sheen Roughness': 0.5,
                   'Sheen Tint': (1, 0.3, 0.3, 1), 'Subsurface Weight': 0.15, 'Subsurface Radius': (1.0, 0.3, 0.2),
                   'Subsurface Scale': 0.001, 'Coat Weight': 0.25, 'Coat Roughness': 0.12})
        # wet band inside the lips (not under the lipstick)
        wetb = nd.new('ShaderNodeBsdfPrincipled')
        setv(wetb, {'Base Color': (0.30, 0.07, 0.07, 1), 'Roughness': 0.15, 'Subsurface Weight': 0.3})
        teethb = nd.new('ShaderNodeBsdfPrincipled')
        setv(teethb, {'Base Color': (0.70, 0.64, 0.56, 1), 'Roughness': 0.22, 'Subsurface Weight': 0.4, 'Subsurface Scale': 0.001})
        dark = nd.new('ShaderNodeBsdfDiffuse'); dark.inputs[0].default_value = (0.012, 0.002, 0.002, 1)
        for b in (skin, bare, red, wetb, teethb): L.new(bump.outputs[0], b.inputs['Normal'])
        def mixs(fac, a, b):
            n = nd.new('ShaderNodeMixShader'); L.new(fac, n.inputs[0]); L.new(a, n.inputs[1]); L.new(b, n.inputs[2]); return n.outputs[0]
        bare_wet = mixs(wet, bare.outputs[0], wetb.outputs[0])
        lipsurf = mixs(paint, bare_wet, red.outputs[0])
        face = mixs(lip, skin.outputs[0], lipsurf)
        face = mixs(nostril, face, dark.outputs[0])
        mouth = mixs(teeth, dark.outputs[0], teethb.outputs[0])
        crease = attr('crease')
        face = mixs(op('MULTIPLY', crease, 0.9), face, dark.outputs[0])
        L.new(mixs(inner, face, mouth), out.inputs['Surface'])
        return m

    def contact(self, x_mm, lower):
        """Most forward point of the lower or upper lip at x (world metres)."""
        j = int(round((x_mm - X0) / STEP)); j = max(0, min(len(self.xs) - 1, j))
        col_y = self.Y[:, j]; col_z = self.Z[:, j]; mz = self.M[0, j]
        sel = (self.LIP[:, j] > 0.5) & ((col_z <= mz) if lower else (col_z > mz))
        if not sel.any(): sel = np.abs(col_z - mz) < 1
        i = np.where(sel)[0][np.argmin(col_y[sel])]
        return Vector((self.xs[j], col_y[i], col_z[i])) * 0.001
