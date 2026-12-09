"""Realistic head for the lips shot: CC0 Blender "Human Base Meshes" head + the sculpted lips from lips.py.

The head gives the nose, cheeks, chin and jaw. Its own (generic) lips are flattened and replaced by the
lips.py shape inside a soft elliptical region around the mouth (only depth changes, so the topology stays).
Source: Blender Studio, Human Base Meshes bundle v1.4.1 (CC0). Get it with ../fetch_assets.sh.
"""
import os
import numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import lips as LM

HERE = os.path.dirname(os.path.abspath(__file__))
BLEND = os.path.join(HERE, '..', 'assets', 'hbm', 'human-base-meshes-bundle-v1.4.1', 'human_base_meshes_bundle.blend')
HEAD = 'GEO-head_sculpting_realistic'
MOUTH_Z = 0.217          # mouth line of this head (measured), metres
SUBDIV = int(os.environ.get('HEAD_SUBDIV', 4))


def _bilinear(grid, xs, zs, x, z):
    """Sample grid[z, x] (axes xs, zs, regular) at points x, z (same units)."""
    fx = np.clip((x - xs[0]) / (xs[1] - xs[0]), 0, len(xs) - 1.001); fz = np.clip((z - zs[0]) / (zs[1] - zs[0]), 0, len(zs) - 1.001)
    i0 = np.floor(fz).astype(int); j0 = np.floor(fx).astype(int); tz = fz - i0; tx = fx - j0
    g = grid
    return (g[i0, j0] * (1 - tx) * (1 - tz) + g[i0, j0 + 1] * tx * (1 - tz) + g[i0 + 1, j0] * (1 - tx) * tz + g[i0 + 1, j0 + 1] * tx * tz)


def _blur(a, sigma_px):
    r = int(3 * sigma_px); k = np.exp(-(np.arange(-r, r + 1) / sigma_px) ** 2 / 2); k /= k.sum()
    p = np.pad(a, r, mode='edge')
    p = np.apply_along_axis(lambda v: np.convolve(v, k, 'valid'), 1, p)
    return np.apply_along_axis(lambda v: np.convolve(v, k, 'valid'), 0, p)


class Head:
    def __init__(self, link, material_from):
        with bpy.data.libraries.load(BLEND, link=False) as (src, dst):
            dst.objects = [HEAD]
        src_ob = dst.objects[0]
        src_ob.location = (0, 0, 0); src_ob.scale = (1, 1, 1)   # BVH works in local space: keep local == world
        for mo in list(src_ob.modifiers): src_ob.modifiers.remove(mo)
        tmp = link(src_ob)
        sub = tmp.modifiers.new('sub', 'SUBSURF'); sub.levels = SUBDIV; sub.render_levels = SUBDIV
        dg = bpy.context.evaluated_depsgraph_get(); bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg)); me.transform(tmp.matrix_world)
        bvh = BVHTree.FromObject(tmp, dg)
        bpy.data.objects.remove(tmp)
        n = len(me.vertices); V = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3)
        Nn = np.empty(n * 3, np.float32); me.vertices.foreach_get('normal', Nn); Nn = Nn.reshape(-1, 3)
        # lip model in mm, centred on the head's mouth line
        xs, zs, X, Y, Z, m, attrs = LM.shape()
        P_ours = (X ** 2 / 105.0) - Y                      # forward protrusion of the lip model (mm)
        # head surface seen from the front on a 1 mm grid, blurred to remove its own lips
        gx = np.arange(-50, 50.01, 1.0); gz = np.arange(-50, 40.01, 1.0)
        Hy = np.zeros((len(gz), len(gx)))
        for i, z in enumerate(gz):
            for j, x in enumerate(gx):
                h = bvh.ray_cast(Vector((x * 1e-3, -0.5, MOUTH_Z + z * 1e-3)), Vector((0, 1, 0)))
                Hy[i, j] = h[0].y if h[0] else 0.0
        Hflat = _blur(Hy, 4.5)
        # region weight: 1 around the mouth, soft fade (no seam)
        xm = V[:, 0] * 1e3; zm = (V[:, 2] - MOUTH_Z) * 1e3
        zc = zm + 4
        r = np.sqrt((xm / 37) ** 2 + (zc / np.where(zc > 0, 19.0, 30.0)) ** 2)   # smaller above (nose base)
        w = 1 - LM._ss((r - 0.8) / 0.4)
        core = np.maximum(1 - LM._ss((r - 0.6) / 0.2),                          # lip core: ignore normals (slit edges)
                          (np.abs(xm) < LM.W + 5) * (np.abs(zm) < 4.0))           # ... along the whole mouth slit
        w *= np.maximum(LM._ss((-Nn[:, 1] - 0.1) / 0.4), core)                  # smooth, no crease
        # only the front layer: the inner lip roll / mouth cavity stays where it is
        front = _bilinear(Hy, gx, gz, xm, zm)
        layer = 1 - LM._ss((V[:, 1] - front - 0.0015) / 0.002)
        # the head's own inner lip roll: push it deep into the mouth so it cannot show in the parted gap
        w_reg = w.copy()
        hide = (w > 0.5) & (layer < 0.98)
        slit = hide & (np.abs(xm) < LM.W) & (np.abs(zm) < 3.0)   # slit edges: moved onto the lip surface below (lips touch)
        V[hide & ~slit, 1] += 0.012                              # rest of the inner roll: deep inside the mouth
        self.hide = hide; self.slit = slit
        w *= (layer >= 0.98)
        w *= (np.abs(xm) < 49) * (zm > -49) * (zm < 39)
        sel = w > 0
        # offset: lip-model protrusion on the fade ring = 0 change there
        ring = (np.abs(np.sqrt((X / 37) ** 2 + ((Z + 4) / np.where(Z + 4 > 0, 19.0, 30.0)) ** 2) - 1.1) < 0.03)
        self.off = float(np.mean(P_ours[ring]))
        def target_y(x, z):
            return _bilinear(Hflat, gx, gz, x, z) - (_bilinear(P_ours, xs, zs, x, z) - self.off) * 1e-3
        self._target_y = target_y
        ty = target_y(xm[sel], zm[sel])
        V[sel, 1] = V[sel, 1] * (1 - w[sel]) + ty * w[sel]
        V[slit, 1] = target_y(xm[slit], zm[slit]) + 0.0004 + 0.0012 * (np.abs(xm[slit]) > LM.W - 6)   # just behind the front surface
        # move the head so the mouth centre is at the origin (same place as the lips-only model)
        j0 = int(np.argmin(np.abs(xs))); i0 = int(np.argmin(np.abs(zs - 4.0)))
        self.dy = float(target_y(np.array([0.0]), np.array([4.0]))[0]) - Y[i0, j0] * 1e-3
        V[:, 1] -= self.dy; V[:, 2] -= MOUTH_Z
        me.vertices.foreach_set('co', V.ravel())
        me.update()
        for k, arr in attrs.items():
            vals = np.zeros(n, np.float32)
            vals[sel] = _bilinear(np.asarray(arr, float), xs, zs, xm[sel], zm[sel]) * (w_reg[sel] > 0.98 if k in ('lip', 'inner', 'teeth', 'nostril', 'crease') else 1)
            if k == 'upper': vals[sel] = (zm[sel] > np.interp(xm[sel], xs, m[0])).astype(np.float32)
            if k in ('inner', 'teeth', 'wet'): vals[self.hide] = 0.0
            if k == 'inner': vals[self.hide & ~self.slit] = 1.0     # inner roll is dark mouth (seen when the lips part)
            if k == 'lip': vals[self.slit] = _bilinear(np.asarray(arr, float), xs, zs, xm[self.slit], zm[self.slit])
            if k == 'wet': vals[self.slit] = 1.0                     # the touching edges are wet tissue, not paint
            at = me.attributes.new(k, 'FLOAT', 'POINT'); at.data.foreach_set('value', vals)
        me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
        self.ob = link(bpy.data.objects.new('Head', me))
        # (no mouth plug needed once the slit edges follow the lip surface)
        self.lips = material_from   # Lips instance (material + XL/XU)
        self.ob.data.materials.append(material_from.material)
        self.xs, self.zs, self.Y, self.Z, self.M, self.LIP = xs, zs, Y, Z, m, attrs['lip']

    def contact(self, x_mm, lower):
        """Front point of the lower / upper lip at x on the final head surface (world metres)."""
        j = int(round((x_mm - self.xs[0]) / (self.xs[1] - self.xs[0]))); j = max(0, min(len(self.xs) - 1, j))
        col_y = self.Y[:, j]; col_z = self.Z[:, j]; mz = self.M[0, j]
        sel = (self.LIP[:, j] > 0.5) & ((col_z <= mz) if lower else (col_z > mz))
        if not sel.any(): sel = np.abs(col_z - mz) < 1
        i = np.where(sel)[0][np.argmin(col_y[sel])]
        x, z = self.xs[j], col_z[i]
        y = float(self._target_y(np.array([x]), np.array([z]))[0])
        return Vector((x * 1e-3, y - self.dy, z * 1e-3))
