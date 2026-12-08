"""Realistic woman's lips as one sculpted heightfield of the lower face (lips, philtrum, mouth corners, chin groove).

All shape values in mm. The face looks toward -Y. Mouth line centre is at the origin.
Attributes on the mesh: 'lip' (1 on the vermilion, soft edge), 'upper' (1 above the mouth line).
"""
import math
import numpy as np
import bpy
from mathutils import Vector

W = 25.0          # half mouth width
MATTE_RED = (0.17, 0.0, 0.008, 1)   # linear; deep blue-red
STEP = 0.25       # grid step
X0, X1, Z0, Z1 = -80.0, 80.0, -62.0, 64.0


def _sig(v): return 1 / (1 + np.exp(-v))


def shape():
    xs = np.arange(X0, X1 + 1e-6, STEP); zs = np.arange(Z0, Z1 + 1e-6, STEP)
    X, Z = np.meshgrid(xs, zs)            # rows = z, cols = x
    ax = np.abs(X)
    s = np.clip(1 - (X / W) ** 2, 0, 1)
    sw = np.clip(1 - (X / 34) ** 2, 0, 1)
    g = lambda v, c, w: np.exp(-((v - c) / w) ** 2)
    m = -0.9 * (X / W) ** 2 + 0.35 * g(X, 0, 3.0) * s          # mouth line, small tubercle dip
    U = m + 8.2 * s ** 0.5 + 1.0 * g(ax, 5.4, 3.2) * s - 0.9 * g(X, 0, 2.6)    # upper border, defined but soft Cupid's bow
    L = m - 11.6 * s ** 0.5                                      # lower border (fuller, wider lower lip)
    # skin around the lips
    D = X ** 2 / 105.0                                           # face curvature (mm back from front)
    up_sk = 3.2 * sw * np.exp(-np.clip(Z - U, 0, None) / 13) \
        + 0.9 * g(ax, 5.4, 1.9) * np.exp(-np.clip(Z - U, 0, None) / 12) * (Z > U) \
        - 0.6 * g(X, 0, 2.4) * np.exp(-np.clip(Z - U, 0, None) / 15) * (Z > U)
    lo_sk = 2.6 * sw * np.exp(-np.clip(L - Z, 0, None) / 6) - 2.2 * g(Z, L - 9.5, 4.0) * np.clip(1 - (X / 26) ** 2, 0, 1) \
        + 4.0 * g(Z, L - 26, 12) * np.clip(1 - (X / 30) ** 2, 0, 1)
    nose = 0.0
    gap = 1.45 * s ** 1.4                                         # lips parted, teeth show
    mu, ml = m + gap, m - gap
    # inside the lips the skin term blends from the lower to the upper border value
    tz = np.clip((Z - L) / np.maximum(U - L, 1e-3), 0, 1)
    skin_in = lerp_(2.6 * sw, 3.2 * sw + 0.9 * g(ax, 5.4, 1.9) - 0.6 * g(X, 0, 2.4), tz)
    inside = (Z <= U) & (Z >= L)
    P = np.where(Z > U, up_sk, np.where(Z < L, lo_sk, skin_in)) + nose
    # lip volumes
    tu = np.clip((Z - mu) / np.maximum(U - mu, 1e-3), 0, 1)
    tl = np.clip((ml - Z) / np.maximum(ml - L, 1e-3), 0, 1)
    fu = tu ** 0.35 * (1 - tu) ** 0.42; fu /= 0.35 ** 0.35 * 0.65 ** 0.42 * 1.0 + 1e-9
    fl = tl ** 0.32 * (1 - tl) ** 0.5; fl /= (0.39 ** 0.32 * 0.61 ** 0.5) + 1e-9
    Au = 5.8 * s ** 0.45 + 0.7 * g(X, 0, 4.0) * s
    Al = 7.6 * s ** 0.45
    P += np.where((Z > m) & inside, Au * fu, 0) + np.where((Z <= m) & inside, Al * fl, 0)
    inner = ((Z < mu) & (Z > ml)).astype(float) * (s > 0.02)
    # upper teeth in the upper part of the gap (central incisors 8.5 mm, laterals 6.5 mm), dark mouth elsewhere
    tz_in = np.clip((Z - ml) / np.maximum(mu - ml, 1e-3), 0, 1)
    teeth = inner * (ax < 17) * (tz_in > 0.32)
    grooves = sum(np.exp(-((X - k) / 0.45) ** 2) for k in (0.0, -8.5, 8.5, -15.0, 15.0))
    P = np.where(teeth > 0, skin_in - 2.3 - 0.6 * grooves - 0.004 * X ** 2, np.where(inner > 0, skin_in - 6.0, P))
    teeth_f = teeth * np.clip(1 - (X / 18) ** 2, 0, 1) ** 0.7 * (1 - 0.6 * grooves.clip(0, 1))
    # mouth line crease and corners
    P -= 1.1 * g(Z, m, 0.45) * np.clip(s * 4, 0, 1)
    P -= 1.6 * g(Z, m, 1.4) * g(ax, W + 1.0, 3.0)
    P += 1.0 * g(ax, W + 6, 5) * g(Z, m, 8)                       # cheek bulge beside the corners
    Y = D - P
    lip = _sig((U - Z) / 0.18) * _sig((Z - L) / 0.25) * np.clip(s * 6, 0, 1)
    upper = (Z > m).astype(float)
    lip = lip * (1 - inner)
    return xs, zs, X, Y, Z, lip, upper, m, inner, teeth_f


def lerp_(a, b, t): return a + (b - a) * t


class Lips:
    def __init__(self, rouge, link):
        xs, zs, X, Y, Z, lip, upper, m, inner, teeth = shape()
        self.xs, self.zs, self.X, self.Y, self.Z, self.LIP, self.M = xs, zs, X, Y, Z, lip, m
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
        for name, arr in (('lip', lip), ('upper', upper), ('inner', inner), ('teeth', teeth)):
            at = me.attributes.new(name, 'FLOAT', 'POINT'); at.data.foreach_set('value', arr.astype(np.float32).ravel())
        self.ob = link(bpy.data.objects.new('Mouth', me))
        if me.polygons[0].normal.y > 0: me.flip_normals()
        self.ob.data.materials.append(self._material(rouge))

    def _material(self, rouge):
        m = bpy.data.materials.new('MouthMat'); m.use_nodes = True; nt = m.node_tree; nd = nt.nodes; L = nt.links
        out = nd['Material Output']; skin = nd['Principled BSDF']
        def setv(b, d):
            for k, v in d.items():
                if k in b.inputs: b.inputs[k].default_value = v
        setv(skin, {'Base Color': (0.42, 0.23, 0.16, 1), 'Roughness': 0.46, 'Subsurface Weight': 1.0,
                    'Subsurface Radius': (1.0, 0.35, 0.2), 'Subsurface Scale': 0.0012, 'Specular IOR Level': 0.45})
        bare = nd.new('ShaderNodeBsdfPrincipled')
        setv(bare, {'Base Color': (0.40, 0.14, 0.12, 1), 'Roughness': 0.3, 'Coat Weight': 0.25, 'Subsurface Weight': 0.6,
                    'Subsurface Radius': (1.0, 0.3, 0.2), 'Subsurface Scale': 0.0015, 'Coat Weight': 0.08})
        red = nd.new('ShaderNodeBsdfPrincipled')
        # matte velvet red (reference: matte deep blue-red)
        setv(red, {'Base Color': MATTE_RED, 'Roughness': 0.55, 'Sheen Weight': 0.25, 'Sheen Tint': (1, 0.2, 0.25, 1),
                   'Specular IOR Level': 0.3})
        tc = nd.new('ShaderNodeTexCoord'); sep = nd.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs[0])
        a_lip = nd.new('ShaderNodeAttribute'); a_lip.attribute_name = 'lip'
        a_up = nd.new('ShaderNodeAttribute'); a_up.attribute_name = 'upper'
        def val(name):
            n = nd.new('ShaderNodeValue'); n.name = name; n.label = name; return n
        self.XL, self.XU = val('XL'), val('XU')
        def op(o, a, b, clamp=True):
            n = nd.new('ShaderNodeMath'); n.operation = o; n.use_clamp = clamp
            for k, s in enumerate((a, b)):
                if isinstance(s, (int, float)): n.inputs[k].default_value = s
                else: L.new(s, n.inputs[k])
            return n.outputs[0]
        soft = 0.0025
        low = op('DIVIDE', op('SUBTRACT', self.XL.outputs[0], sep.outputs['X'], False), soft)
        up = op('DIVIDE', op('SUBTRACT', sep.outputs['X'], self.XU.outputs[0], False), soft)
        paint = op('ADD', op('MULTIPLY', low, op('SUBTRACT', 1.0, a_up.outputs['Fac'])), op('MULTIPLY', up, a_up.outputs['Fac']))
        # lip lines: vertical fine grooves (stretched noise)
        mp = nd.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1500, 1, 160)
        L.new(tc.outputs['Object'], mp.inputs[0])
        nz = nd.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.0; nz.inputs['Detail'].default_value = 3
        L.new(mp.outputs[0], nz.inputs['Vector'])
        pores = nd.new('ShaderNodeTexNoise'); pores.inputs['Scale'].default_value = 3500; pores.inputs['Detail'].default_value = 2
        L.new(tc.outputs['Object'], pores.inputs['Vector'])
        # bump height: lip lines on the lips (less under lipstick), pores on the skin
        lines_amt = op('MULTIPLY', a_lip.outputs['Fac'], op('SUBTRACT', 1.0, op('MULTIPLY', paint, 0.45)))
        hgt = op('ADD', op('MULTIPLY', nz.outputs['Fac'], lines_amt, False),
                 op('MULTIPLY', pores.outputs['Fac'], op('SUBTRACT', 1.0, a_lip.outputs['Fac'])), False)
        bump = nd.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.6; bump.inputs['Distance'].default_value = 0.0003
        L.new(hgt, bump.inputs['Height'])
        for b in (skin, bare, red): L.new(bump.outputs[0], b.inputs['Normal'])
        lipmix = nd.new('ShaderNodeMixShader'); L.new(paint, lipmix.inputs[0])
        L.new(bare.outputs[0], lipmix.inputs[1]); L.new(red.outputs[0], lipmix.inputs[2])
        final = nd.new('ShaderNodeMixShader'); L.new(a_lip.outputs['Fac'], final.inputs[0])
        L.new(skin.outputs[0], final.inputs[1]); L.new(lipmix.outputs[0], final.inputs[2])
        dark = nd.new('ShaderNodeBsdfDiffuse'); dark.inputs[0].default_value = (0.012, 0.002, 0.002, 1)
        a_in = nd.new('ShaderNodeAttribute'); a_in.attribute_name = 'inner'
        tb = nd.new('ShaderNodeBsdfPrincipled')
        setv(tb, {'Base Color': (0.62, 0.56, 0.48, 1), 'Roughness': 0.25, 'Subsurface Weight': 0.4, 'Subsurface Scale': 0.001})
        a_t = nd.new('ShaderNodeAttribute'); a_t.attribute_name = 'teeth'
        insd = nd.new('ShaderNodeMixShader'); L.new(a_t.outputs['Fac'], insd.inputs[0])
        L.new(dark.outputs[0], insd.inputs[1]); L.new(tb.outputs[0], insd.inputs[2])
        mouth = nd.new('ShaderNodeMixShader'); L.new(a_in.outputs['Fac'], mouth.inputs[0])
        L.new(final.outputs[0], mouth.inputs[1]); L.new(insd.outputs[0], mouth.inputs[2])
        L.new(mouth.outputs[0], out.inputs['Surface'])
        return m

    def contact(self, x_mm, lower):
        """Most forward point of the lower or upper lip at x (world metres)."""
        j = int(round((x_mm - X0) / STEP)); j = max(0, min(len(self.xs) - 1, j))
        col_y = self.Y[:, j]; col_z = self.Z[:, j]; mz = self.M[0, j]
        sel = (self.LIP[:, j] > 0.5) & ((col_z <= mz) if lower else (col_z > mz))
        if not sel.any(): sel = np.abs(col_z - mz) < 1
        i = np.where(sel)[0][np.argmin(col_y[sel])]
        return Vector((self.xs[j], col_y[i], col_z[i])) * 0.001
