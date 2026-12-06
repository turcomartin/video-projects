#!/usr/bin/env python3
"""Turn the PROVIDED logo into SVG outlines for a write-on animation.

Input is one of:
  --font F.ttf --text "C"   a glyph (or text) of the logo font. Some logo fonts
                            draw the WHOLE logo in one glyph: check the output.
  --svg logo.svg            the official vector logo (path elements; transforms
                            on <path>/<g> are applied).

Output:
  <out>.svg   one filled path (the fill rule of the source): open the file and compare it
              with the reference before you animate anything.
  <out>.ts    LOGO_VIEWBOX, LOGO_TRANSFORM, LOGO_PATHS (one string per contour,
              sorted left to right), LOGO_X / LOGO_X1 (left / right x of each contour), LOGO_FILL_RULE.

Overlapping shapes are merged into clean outlines (skia-pathops), as they are filled
in the source. Without this, stroked outlines show the overlaps, and 3D curve fills
(Blender) cut the overlaps out as holes. --keep-overlaps turns it off.

Needs: pip install fonttools skia-pathops
"""
import argparse, re, xml.etree.ElementTree as ET
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen


def contours(rec):
    """Split a RecordingPen value into closed contours."""
    out, cur = [], []
    for op, args in rec.value:
        cur.append((op, args))
        if op in ('closePath', 'endPath'):
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    return out


def from_font(path, text):
    from fontTools.ttLib import TTFont
    font = TTFont(path)
    gs, cmap = font.getGlyphSet(), font.getBestCmap()
    rec, x = RecordingPen(), 0
    for ch in text:
        name = cmap.get(ord(ch))
        if name is None:
            raise SystemExit(f'Character {ch!r} is not in the font.')
        gs[name].draw(TransformPen(rec, (1, 0, 0, 1, x, 0)))
        x += gs[name].width
    return rec, True, 'nonzero'  # font units: y goes up; fonts fill with nonzero


def parse_transform(s):
    m = [1, 0, 0, 1, 0, 0]
    for name, args in re.findall(r'(\w+)\s*\(([^)]*)\)', s or ''):
        a = [float(v) for v in re.split(r'[\s,]+', args.strip()) if v]
        if name == 'matrix': t = a
        elif name == 'translate': t = [1, 0, 0, 1, a[0], a[1] if len(a) > 1 else 0]
        elif name == 'scale': t = [a[0], 0, 0, a[1] if len(a) > 1 else a[0], 0, 0]
        else: raise SystemExit(f'Transform {name} is not supported: flatten it first (Inkscape: Path > Object to Path, then save as plain SVG).')
        m = [m[0]*t[0]+m[2]*t[1], m[1]*t[0]+m[3]*t[1], m[0]*t[2]+m[2]*t[3], m[1]*t[2]+m[3]*t[3],
             m[0]*t[4]+m[2]*t[5]+m[4], m[1]*t[4]+m[3]*t[5]+m[5]]
    return m


def from_svg(path):
    from fontTools.svgLib.path import parse_path
    rec = RecordingPen()
    rules = set()
    def walk(el, m):
        tag = el.tag.split('}')[-1]
        m2 = parse_transform(el.get('transform'))
        m = [m[0]*m2[0]+m[2]*m2[1], m[1]*m2[0]+m[3]*m2[1], m[0]*m2[2]+m[2]*m2[3], m[1]*m2[2]+m[3]*m2[3],
             m[0]*m2[4]+m[2]*m2[5]+m[4], m[1]*m2[4]+m[3]*m2[5]+m[5]]
        if tag in ('rect', 'circle', 'ellipse', 'polygon', 'polyline', 'line', 'text', 'use', 'image'):
            raise SystemExit(f'<{tag}> found: convert all objects to paths first.')
        if tag == 'path':
            parse_path(el.get('d'), TransformPen(rec, tuple(m)))
            st = el.get('style') or ''
            rule = el.get('fill-rule') or (re.search(r'fill-rule:\s*(\w+)', st) or [None, None])[1]
            rules.add(rule or 'nonzero')
        for c in el:
            walk(c, m)
    walk(ET.parse(path).getroot(), [1, 0, 0, 1, 0, 0])
    if len(rules) > 1:
        raise SystemExit('Paths use mixed fill rules: merge them in a vector editor first.')
    return rec, False, (rules.pop() if rules else 'nonzero')  # SVG units: y goes down


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--font'); ap.add_argument('--text', default='C')
    ap.add_argument('--svg'); ap.add_argument('--out', required=True)
    ap.add_argument('--pad', type=float, default=6)
    ap.add_argument('--keep-overlaps', action='store_true')
    a = ap.parse_args()
    rec, y_up, rule = from_font(a.font, a.text) if a.font else from_svg(a.svg)
    if not a.keep_overlaps:
        import pathops
        u = pathops.Path(fillType=pathops.FillType.EVEN_ODD if rule == 'evenodd' else pathops.FillType.WINDING)
        rec.replay(u.getPen()); n0 = len(contours(rec))
        u.simplify(fix_winding=True, keep_starting_points=False)
        rec = RecordingPen(); u.draw(rec); rule = 'nonzero'
        if len(contours(rec)) != n0:
            print(f'merged overlapping shapes: {n0} -> {len(contours(rec))} contours')
    cs = contours(rec)
    items = []
    for c in cs:
        bp = BoundsPen(None); sp = SVGPathPen(None)
        r = RecordingPen(); r.value = c
        r.replay(bp); r.replay(sp)
        if bp.bounds:
            items.append((bp.bounds, sp.getCommands()))
    if not items:
        raise SystemExit('No outlines found.')
    x0 = min(b[0] for b, _ in items); y0 = min(b[1] for b, _ in items)
    x1 = max(b[2] for b, _ in items); y1 = max(b[3] for b, _ in items)
    p = a.pad
    w, h = round(x1 - x0 + 2 * p), round(y1 - y0 + 2 * p)
    if y_up:
        tr = f'translate({p - x0:g},{y1 + p:g}) scale(1,-1)'
    else:
        tr = f'translate({p - x0:g},{p - y0:g})'
    items.sort(key=lambda it: it[0][0])
    paths = [d for _, d in items]
    xs = [round(b[0] - x0 + p) for b, _ in items]
    xe = [round(b[2] - x0 + p) for b, _ in items]
    vb = f'0 0 {w} {h}'
    with open(a.out + '.svg', 'w') as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}"><g transform="{tr}">'
                f'<path fill-rule="{rule}" fill="#000" d="{" ".join(paths)}"/></g></svg>\n')
    with open(a.out + '.ts', 'w') as f:
        f.write('// Generated by logo_to_paths.py from the provided logo. Do not edit by hand.\n')
        f.write(f"export const LOGO_VIEWBOX = '{vb}';\nexport const LOGO_TRANSFORM = '{tr}';\n")
        f.write('export const LOGO_PATHS: string[] = [\n' + ''.join(f'  "{d}",\n' for d in paths) + '];\n')
        f.write(f'export const LOGO_X: number[] = {xs};\n')
        f.write(f'export const LOGO_X1: number[] = {xe};\n')
        f.write(f"// Fill rule of the source. Keep it: the other rule can fill counters or punch holes in overlaps.\nexport const LOGO_FILL_RULE = '{rule}' as const;\n")
    print(f'{len(paths)} contours, viewBox {vb} -> {a.out}.svg, {a.out}.ts')


if __name__ == '__main__':
    main()
