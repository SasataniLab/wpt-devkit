#!/usr/bin/env python3
"""Read the Gerbers of fab/<v>/gerber back and compare them with the board (run inside hardware/kicad/WPT-RX-NODE):
    python3 tools/gerber_check.py <variant> [png dir]
Each copper, mask and edge layer is drawn from its Gerber file at 10 um per pixel (a small RS-274X reader for
what KiCad writes: C/R/O apertures, the RoundRect and outline macros, lines, arcs, regions). The copper of the same layer is
drawn from the .kicad_pcb (pads, tracks, vias, filled zones). The script prints the area that differs (most of it
is pixels along the edges) and the part of it wider than 40 um, which would be a real difference, and saves a
picture of each Gerber layer. The drill files are compared hole by hole with the board's pads and vias."""
import math
import os
import re
import sys

import numpy as np
import pcbnew
from PIL import Image, ImageDraw

RES = 0.01                                   # mm per pixel


class Canvas:
    def __init__(self, x0, y0, x1, y1):
        self.x0, self.y0 = x0, y0
        self.w, self.h = int((x1 - x0) / RES) + 1, int((y1 - y0) / RES) + 1
        self.img = Image.new('1', (self.w, self.h), 0)
        self.d = ImageDraw.Draw(self.img)

    def p(self, x, y):                       # Gerber y up -> image y down; board y down already given as -y
        return ((x - self.x0) / RES, (y - self.y0) / RES)

    def poly(self, pts, fill=1):
        if len(pts) >= 3:
            self.d.polygon([self.p(*q) for q in pts], fill=fill)

    def circle(self, x, y, r, fill=1):
        cx, cy = self.p(x, y); rr = r / RES
        self.d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=fill)

    def seg(self, a, b, w, fill=1):
        (x1, y1), (x2, y2) = a, b
        L = math.hypot(x2 - x1, y2 - y1)
        if L > 0:
            nx, ny = -(y2 - y1) / L * w / 2, (x2 - x1) / L * w / 2
            self.poly([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny), (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)], fill)
        self.circle(x1, y1, w / 2, fill); self.circle(x2, y2, w / 2, fill)

    def arr(self):
        return np.array(self.img, dtype=bool)


def arc_pts(a, b, c, cw):
    """points from a to b round centre c"""
    r = math.hypot(a[0] - c[0], a[1] - c[1])
    t0 = math.atan2(a[1] - c[1], a[0] - c[0]); t1 = math.atan2(b[1] - c[1], b[0] - c[0])
    if cw:
        while t1 >= t0: t1 -= 2 * math.pi
    else:
        while t1 <= t0: t1 += 2 * math.pi
    if abs(a[0] - b[0]) < 1e-9 and abs(a[1] - b[1]) < 1e-9:
        t1 = t0 + (-2 * math.pi if cw else 2 * math.pi)
    n = max(4, int(abs(t1 - t0) * r / 0.02))
    return [(c[0] + r * math.cos(t0 + (t1 - t0) * i / n), c[1] + r * math.sin(t0 + (t1 - t0) * i / n)) for i in range(1, n + 1)]


def evalx(expr, args):
    e = expr.replace('x', '*').replace('X', '*')
    e = re.sub(r'\$(\d+)', lambda m: '(%r)' % args[int(m.group(1)) - 1], e)
    return float(eval(e, {}, {}))


def render(path, cv):
    txt = open(path).read()
    macros, aps = {}, {}
    for m in re.finditer(r'%AM(\w+)\*(.*?)%', txt, re.S):
        prims = [s.strip() for s in m.group(2).split('*') if s.strip() and not s.strip().startswith('0 ')]
        macros[m.group(1)] = prims
    for m in re.finditer(r'%ADD(\d+)([A-Za-z_][\w.]*),?([^*%]*)\*%', txt):
        aps[int(m.group(1))] = (m.group(2), [float(v) for v in m.group(3).split('X') if v])
    body = re.sub(r'%.*?%', '', txt, flags=re.S)
    x = y = 0.0; ap = None; mode = 'G01'; region = False; rpts = []
    scale = 1e-6
    def flash(px, py):
        name, a = aps[ap]
        if name == 'C':
            cv.circle(px, py, a[0] / 2)
        elif name == 'R':
            cv.poly([(px - a[0] / 2, py - a[1] / 2), (px + a[0] / 2, py - a[1] / 2), (px + a[0] / 2, py + a[1] / 2), (px - a[0] / 2, py + a[1] / 2)])
        elif name == 'O':
            w, h = a[0], a[1]
            if w > h:
                cv.seg((px - (w - h) / 2, py), (px + (w - h) / 2, py), h)
            else:
                cv.seg((px, py - (h - w) / 2), (px, py + (h - w) / 2), w)
        elif name in macros:
            # macro coordinates are Gerber ones (y up): shapes are built round (0, 0), rotated, then put at the
            # flash point with y turned over to board orientation
            def put(pts, rot=0.0):
                c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
                return [(px + qx * c - qy * s, py - (qx * s + qy * c)) for qx, qy in pts]
            for pr in macros[name]:
                f = [s for s in pr.split(',')]
                code = int(f[0])
                v = [evalx(s, a) for s in f[1:]]
                if not v[0]:
                    continue
                if code == 1:
                    rot = v[4] if len(v) > 4 else 0.0
                    (cx, cy), = put([(v[2], v[3])], rot)
                    cv.circle(cx, cy, v[1] / 2)
                elif code == 4:
                    n = int(v[1])
                    pts = [(v[2 + 2 * i], v[3 + 2 * i]) for i in range(n + 1)]
                    rot = v[2 + 2 * (n + 1)] if len(v) > 2 + 2 * (n + 1) else 0.0
                    cv.poly(put(pts, rot))
                elif code == 20:
                    w, x1, y1, x2, y2 = v[1:6]; rot = v[6] if len(v) > 6 else 0.0
                    L = math.hypot(x2 - x1, y2 - y1); nx, ny = -(y2 - y1) / L * w / 2, (x2 - x1) / L * w / 2
                    cv.poly(put([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny), (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)], rot))
                elif code == 21:
                    w, h, cx, cy = v[1:5]; rot = v[5] if len(v) > 5 else 0.0
                    cv.poly(put([(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)], rot))
                else:
                    raise ValueError('macro primitive %d' % code)
        else:
            raise ValueError('aperture ' + name)
    for st in body.split('*'):
        st = st.strip()
        if not st or st.startswith('G04') or st == 'M02':
            continue
        if st == 'G36': region = True; rpts = []; continue
        if st == 'G37':
            cv.poly(rpts); region = False; rpts = []; continue
        if st in ('G01', 'G02', 'G03'): mode = st; continue
        if st == 'G75': continue
        m = re.fullmatch(r'(G0[123])?(?:X(-?\d+))?(?:Y(-?\d+))?(?:I(-?\d+))?(?:J(-?\d+))?(D0?[123])?', st)
        if m and (m.group(2) or m.group(3) or m.group(6)):
            if m.group(1): mode = m.group(1)
            nx = int(m.group(2)) * scale if m.group(2) else x
            ny = -(int(m.group(3)) * scale) if m.group(3) else y     # flip y to board orientation
            i = int(m.group(4)) * scale if m.group(4) else 0.0
            j = -(int(m.group(5)) * scale) if m.group(5) else 0.0
            dc = (m.group(6) or 'D01').replace('D0', 'D')
            if dc == 'D1':
                pts = [(nx, ny)] if mode == 'G01' else arc_pts((x, y), (nx, ny), (x + i, y + j), cw=(mode == 'G03'))  # y flip swaps the sense
                if region:
                    if not rpts: rpts = [(x, y)]
                    rpts += pts
                else:
                    name, a = aps[ap]
                    prev = (x, y)
                    for q in pts:
                        cv.seg(prev, q, a[0]); prev = q
            elif dc == 'D2':
                if region and rpts:
                    cv.poly(rpts); rpts = []
                if region: rpts = [(nx, ny)]
            elif dc == 'D3':
                flash(nx, ny)
            x, y = nx, ny
            continue
        m = re.fullmatch(r'D(\d+)', st)
        if m and int(m.group(1)) >= 10:
            ap = int(m.group(1)); continue
    return cv


def board_layer(b, layer, cv):
    lid = b.GetLayerID(layer)
    ps = pcbnew.SHAPE_POLY_SET()
    for t in b.GetTracks():
        if t.IsOnLayer(lid):
            t.TransformShapeToPolygon(ps, lid, 0, pcbnew.FromMM(0.002), pcbnew.ERROR_INSIDE)
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.IsOnLayer(lid) and p.FlashLayer(lid):
                p.TransformShapeToPolygon(ps, lid, 0, pcbnew.FromMM(0.002), pcbnew.ERROR_INSIDE)
    for z in b.Zones():
        if not z.GetIsRuleArea() and z.IsOnLayer(lid):
            ps.Append(z.GetFilledPolysList(lid))
    for s in b.GetDrawings():
        if s.GetLayer() == lid and s.GetClass() != 'PCB_TEXT':
            s.TransformShapeToPolygon(ps, lid, 0, pcbnew.FromMM(0.002), pcbnew.ERROR_INSIDE)
    ps.Simplify()
    # the largest outlines first: an island inside a hole of a pour (a via's pad in its antipad) is drawn after the hole
    for i in sorted(range(ps.OutlineCount()), key=lambda k: -ps.Outline(k).Area()):
        o = ps.Outline(i)
        cv.poly([(o.CPoint(k).x / 1e6, o.CPoint(k).y / 1e6) for k in range(o.PointCount())], 1)
        for h in range(ps.HoleCount(i)):
            hl = ps.Hole(i, h)
            cv.poly([(hl.CPoint(k).x / 1e6, hl.CPoint(k).y / 1e6) for k in range(hl.PointCount())], 0)
    return cv


def drills(path):
    tools, holes, t = {}, [], None
    metric = True
    for ln in open(path):
        ln = ln.strip()
        m = re.fullmatch(r'T(\d+)C([\d.]+)', ln)
        if m: tools[m.group(1)] = float(m.group(2)); continue
        m = re.fullmatch(r'T(\d+)', ln)
        if m: t = m.group(1); continue
        m = re.fullmatch(r'X(-?[\d.]+)Y(-?[\d.]+)G85X(-?[\d.]+)Y(-?[\d.]+)', ln)    # a slot: its centre
        if m and t:
            holes.append((round((float(m.group(1)) + float(m.group(3))) / 2, 2), round(-(float(m.group(2)) + float(m.group(4))) / 2, 2), tools[t]))
            continue
        m = re.fullmatch(r'X(-?[\d.]+)Y(-?[\d.]+)', ln)
        if m and t: holes.append((round(float(m.group(1)), 2), round(-float(m.group(2)), 2), tools[t]))
    return holes


def main(v, png=None):
    b = pcbnew.LoadBoard('boards/%s/WPT-RX-NODE-%s.kicad_pcb' % (v, v))
    bb = b.GetBoardEdgesBoundingBox()
    x0, y0, x1, y1 = bb.GetLeft() / 1e6 - 1, bb.GetTop() / 1e6 - 1, bb.GetRight() / 1e6 + 1, bb.GetBottom() / 1e6 + 1
    g = 'fab/%s/gerber/WPT-RX-NODE-%s-' % (v, v)
    n = b.GetCopperLayerCount()
    cu = ['F.Cu'] + ['In%d.Cu' % i for i in range(1, n - 1)] + ['B.Cu']
    worst = 0.0
    for layer in cu + ['F.Mask', 'B.Mask', 'Edge.Cuts']:
        ext = {'F.Cu': 'gtl', 'B.Cu': 'gbl', 'F.Mask': 'gts', 'B.Mask': 'gbs', 'Edge.Cuts': 'gm1'}.get(layer, 'g%s' % layer[2:-3])
        f = g + layer.replace('.', '_') + '.' + ext
        gv = render(f, Canvas(x0, y0, x1, y1))
        a = gv.arr()
        if png:
            Image.fromarray(~a).resize((gv.w // 4, gv.h // 4)).save(os.path.join(png, '%s_%s.png' % (v, layer.replace('.', '_'))))
        if layer in cu:
            bv = board_layer(b, layer, Canvas(x0, y0, x1, y1)).arr()
            d = a ^ bv
            diff = d.sum() * RES * RES; area = bv.sum() * RES * RES
            for _ in range(2):           # what is left after taking 2 pixels off each side: wider than 40 um
                d = d & np.roll(d, 1, 0) & np.roll(d, -1, 0) & np.roll(d, 1, 1) & np.roll(d, -1, 1)
            wide = d.sum() * RES * RES
            worst = max(worst, wide)
            print('%-8s gerber %7.1f mm2  board %7.1f mm2  differ %.2f mm2 (%.2f %%, edge pixels), wider than 40 um: %.3f mm2'
                  % (layer, a.sum() * RES * RES, area, diff, 100 * diff / area, wide))
        else:
            print('%-8s gerber %7.1f mm2 drawn' % (layer, a.sum() * RES * RES))
    holes = drills(g + 'PTH.drl') + drills(g + 'NPTH.drl')
    want = []
    for t in b.GetTracks():
        if t.Type() == pcbnew.PCB_VIA_T:
            want.append((round(t.GetPosition().x / 1e6, 2), round(t.GetPosition().y / 1e6, 2), round(t.GetDrillValue() / 1e6, 2)))
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.GetDrillSize().x > 0:
                want.append((round(p.GetPosition().x / 1e6, 2), round(p.GetPosition().y / 1e6, 2), round(p.GetDrillSize().x / 1e6, 2)))
    hs = sorted((x, y, round(d, 2)) for x, y, d in holes); ws = sorted(want)
    miss = [w for w in ws if not any(abs(w[0] - h[0]) < 0.011 and abs(w[1] - h[1]) < 0.011 and abs(w[2] - h[2]) < 0.011 for h in hs)]
    print('drill: %d holes in the files, %d on the board, %d of the board not found in the files' % (len(hs), len(ws), len(miss)))
    print('largest copper difference wider than 40 um: %.3f mm2' % worst)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
    sys.stdout.flush()
    os._exit(0)
