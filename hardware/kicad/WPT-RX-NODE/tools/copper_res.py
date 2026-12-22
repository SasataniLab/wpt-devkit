#!/usr/bin/env python3
"""DC resistance and temperature rise of the load paths, solved on the copper as drawn (run inside
hardware/kicad/WPT-RX-NODE):
    python3 tools/copper_res.py <board.kicad_pcb> [--inner 0.0175] [--outer 0.035] [--current 2.5]

The copper of one net on each layer (tracks, pads, vias' pads, filled zones) is drawn on a 0.05 mm grid. Each grid
cell is a node; neighbouring cells on a layer are joined by the sheet conductance t / rho. Vias and plated holes
join the layers through their barrel (20 um plating, the board thickness shared evenly between the layer gaps). The
source and sink pads are each tied to one node. The resistance is the voltage between them for a given current.

Temperature rise: for each track segment the current through it is taken from the solution (current density on its
centre line times its width and thickness) and put into the IPC-2221 formula
    I = k * dT^0.44 * A^0.725      (I in A, dT in deg C, A = width x thickness in mil^2)
with k = 0.048 for every layer, for tracks of at least 1 mm (shorter pieces, the escapes from IC pins, are
listed apart: the formula is for long tracks, and a stub of a few tenths of a mm next to a pad and a pin does not
heat on its own), IPC-2221 gives k = 0.024 for inner layers; IPC-2152 found that inner tracks
run no hotter than outer ones (they are cooler next to planes), so the outer constant is used, and the
IPC-2221 inner figure is printed next to it for comparison. Copper poured round a track (a zone) is not counted
as extra width here, so the figure is on the safe side."""
import argparse
import math
import os
import sys

import numpy as np
import pcbnew
import scipy.sparse as sp
import scipy.sparse.linalg as spl
from PIL import Image, ImageDraw

RHO = 1.72e-5          # ohm mm, copper at 20 C
RES = 0.05             # mm per grid cell
PLATING = 0.020        # mm, via barrel


def net_polys(b, net, lid):
    ps = pcbnew.SHAPE_POLY_SET()
    err = pcbnew.FromMM(0.002)
    for t in b.GetTracks():
        if t.GetNetname() == net and t.IsOnLayer(lid) and (t.Type() != pcbnew.PCB_VIA_T or t.FlashLayer(lid)):
            t.TransformShapeToPolygon(ps, lid, 0, err, pcbnew.ERROR_INSIDE)
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.GetNetname() == net and p.IsOnLayer(lid) and p.FlashLayer(lid):
                p.TransformShapeToPolygon(ps, lid, 0, err, pcbnew.ERROR_INSIDE)
    for z in b.Zones():
        if not z.GetIsRuleArea() and z.GetNetname() == net and z.IsOnLayer(lid):
            ps.Append(z.GetFilledPolysList(lid))
    ps.Simplify()
    return ps


def raster(ps, x0, y0, w, h):
    img = Image.new('1', (w, h), 0)
    d = ImageDraw.Draw(img)
    P = lambda c: ((c.x / 1e6 - x0) / RES, (c.y / 1e6 - y0) / RES)
    for i in sorted(range(ps.OutlineCount()), key=lambda k: -ps.Outline(k).Area()):
        o = ps.Outline(i)
        if o.PointCount() >= 3:
            d.polygon([P(o.CPoint(k)) for k in range(o.PointCount())], fill=1)
        for hh in range(ps.HoleCount(i)):
            hl = ps.Hole(i, hh)
            if hl.PointCount() >= 3:
                d.polygon([P(hl.CPoint(k)) for k in range(hl.PointCount())], fill=0)
    return np.array(img, dtype=bool)


class Net:
    def __init__(self, b, net, thick):
        self.b, self.net = b, net
        bb = b.GetBoardEdgesBoundingBox()
        self.x0, self.y0 = bb.GetLeft() / 1e6 - 0.5, bb.GetTop() / 1e6 - 0.5
        self.w = int((bb.GetWidth() / 1e6 + 1) / RES) + 1
        self.h = int((bb.GetHeight() / 1e6 + 1) / RES) + 1
        self.layers = [b.GetLayerName(l) for l in b.GetEnabledLayers().CuStack()]
        self.thick = [thick(l) for l in self.layers]
        self.cu = [raster(net_polys(b, net, b.GetLayerID(l)), self.x0, self.y0, self.w, self.h) for l in self.layers]
        self.idx = []
        n = 0
        for m in self.cu:
            a = -np.ones(m.shape, dtype=np.int64)
            k = int(m.sum())
            a[m] = np.arange(n, n + k)
            self.idx.append(a); n += k
        self.n = n

    def cell(self, x, y):
        return int(round((y - self.y0) / RES)), int(round((x - self.x0) / RES))

    def build(self):
        rows, cols, vals = [], [], []
        def add(a, c, g):
            rows.extend([a, c, a, c]); cols.extend([a, c, c, a]); vals.extend([g, g, -g, -g])
        for L, a in enumerate(self.idx):
            g = self.thick[L] / RHO
            for sl1, sl2 in (((slice(None), slice(0, -1)), (slice(None), slice(1, None))),
                             ((slice(0, -1), slice(None)), (slice(1, None), slice(None)))):
                p, q = a[sl1], a[sl2]
                m = (p >= 0) & (q >= 0)
                pp, qq = p[m], q[m]
                rows.extend(np.concatenate([pp, qq, pp, qq]).tolist()); cols.extend(np.concatenate([pp, qq, qq, pp]).tolist())
                vals.extend([g] * (2 * len(pp)) + [-g] * (2 * len(pp)))
        nl = len(self.layers)
        hop = self.b.GetDesignSettings().GetBoardThickness() / 1e6 / (nl - 1)
        holes = []
        for t in self.b.GetTracks():
            if t.Type() == pcbnew.PCB_VIA_T and t.GetNetname() == self.net:
                holes.append((t.GetPosition(), t.GetDrillValue() / 1e6))
        for f in self.b.GetFootprints():
            for p in f.Pads():
                if p.GetNetname() == self.net and p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
                    holes.append((p.GetPosition(), min(p.GetDrillSize().x, p.GetDrillSize().y) / 1e6))
        for pos, drill in holes:
            r, c = self.cell(pos.x / 1e6, pos.y / 1e6)
            rad = int(math.ceil((drill / 2 + 0.06) / RES))
            ids = []
            for L in range(nl):
                win = self.idx[L][max(r - rad, 0):r + rad + 1, max(c - rad, 0):c + rad + 1]
                ids.append(win[win >= 0])
            g = math.pi * drill * PLATING / (RHO * hop)
            prev = None
            for L in range(nl):
                if len(ids[L]):
                    if prev is not None:
                        gl = g / (L - prev)
                        # spread over the ring: every cell of the ring joined to the ring of the previous layer
                        a, c2 = ids[prev], ids[L]
                        k = max(len(a), len(c2))
                        for i in range(k):
                            add(int(a[i % len(a)]), int(c2[i % len(c2)]), gl / k)
                    prev = L
        self.G = sp.csr_matrix((vals, (rows, cols)), shape=(self.n, self.n))

    def pad_cells(self, refpads):
        out = []
        for rp in refpads:
            ref, num = rp.split('.')
            f = self.b.FindFootprintByReference(ref)
            for p in f.Pads():
                if p.GetNumber() != num:
                    continue
                for L, lname in enumerate(self.layers):
                    lid = self.b.GetLayerID(lname)
                    if not (p.IsOnLayer(lid) and p.FlashLayer(lid)):
                        continue
                    ps = pcbnew.SHAPE_POLY_SET()
                    p.TransformShapeToPolygon(ps, lid, 0, pcbnew.FromMM(0.002), pcbnew.ERROR_INSIDE)
                    m = raster(ps, self.x0, self.y0, self.w, self.h)
                    ids = self.idx[L][m]
                    out.extend(ids[ids >= 0].tolist())
        return sorted(set(out))

    def solve(self, src, snk, I):
        s, k = self.pad_cells(src), self.pad_cells(snk)
        if not s or not k:
            return None
        G = self.G.tolil(copy=True)
        n = self.n
        G.resize((n + 2, n + 2))
        big = 1e6
        for node, grp in ((n, s), (n + 1, k)):
            for i in grp:
                G[node, node] += big; G[i, i] += big; G[node, i] -= big; G[i, node] -= big
        G = G.tocsr()
        keep = np.arange(n + 1)            # the sink super node is the reference (0 V)
        b = np.zeros(n + 2); b[n] = I
        A = G[keep][:, keep]
        A = A + sp.identity(len(keep), format='csr') * 1e-9   # floating islands of the net
        V = np.zeros(n + 2)
        V[keep] = spl.spsolve(A.tocsc(), b[keep])
        self.V = V
        return V[n] / I

    def track_currents(self):
        """current through each track of the net, from the field along its centre line"""
        out = []
        for t in self.b.GetTracks():
            if t.Type() == pcbnew.PCB_VIA_T or t.GetNetname() != self.net:
                continue
            lname = t.GetLayerName()
            if lname not in self.layers:
                continue
            L = self.layers.index(lname)
            a, c = t.GetStart(), t.GetEnd()
            x1, y1, x2, y2 = a.x / 1e6, a.y / 1e6, c.x / 1e6, c.y / 1e6
            ln = math.hypot(x2 - x1, y2 - y1)
            if ln < 0.3:
                continue
            ux, uy = (x2 - x1) / ln, (y2 - y1) / ln
            js = []
            for f in np.linspace(0.2, 0.8, 7):
                x, y = x1 + f * (x2 - x1), y1 + f * (y2 - y1)
                r0, c0 = self.cell(x - ux * RES, y - uy * RES)
                r1, c1 = self.cell(x + ux * RES, y + uy * RES)
                i0, i1 = self.idx[L][r0, c0], self.idx[L][r1, c1]
                if i0 < 0 or i1 < 0:
                    continue
                dv = abs(self.V[i0] - self.V[i1]) / math.hypot((r1 - r0) * RES, (c1 - c0) * RES)
                js.append(dv * self.thick[L] / RHO)        # A per mm of width
            if js:
                w = t.GetWidth() / 1e6
                out.append((float(np.median(js)) * w, lname, w, self.thick[L], (round(x1, 2), round(y1, 2)), (round(x2, 2), round(y2, 2))))
        return out


def ipc_dt(i, w_mm, t_mm, k):
    area = (w_mm / 0.0254) * (t_mm / 0.0254)
    return (i / (k * area ** 0.725)) ** (1 / 0.44)


PATHS = {'compact': [('/BAT', ['U2.22', 'U2.23'], ['J4.1']), ('/SYS', ['U2.25'], ['U4.3', 'L2.1'])]}
PATHS['dev'] = PATHS['compact']


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('board')
    ap.add_argument('--inner', type=float, default=0.0175)
    ap.add_argument('--outer', type=float, default=0.035)
    ap.add_argument('--current', type=float, default=2.5)
    ap.add_argument('--path', action='append', help='NET:REF.PAD,REF.PAD:REF.PAD (default BAT and SYS)')
    ap.add_argument('--min-len', type=float, default=1.0, help='tracks shorter than this (pin escapes) are listed apart')
    a = ap.parse_args()
    b = pcbnew.LoadBoard(a.board)
    paths = PATHS['compact']
    if a.path:
        paths = [(p.split(':')[0], p.split(':')[1].split(','), p.split(':')[2].split(',')) for p in a.path]
    thick = lambda l: a.outer if l in ('F.Cu', 'B.Cu') else a.inner
    nets = {}
    for net, src, snk in paths:
        if net not in nets:
            nets[net] = Net(b, net, thick); nets[net].build()
        N = nets[net]
        R = N.solve(src, snk, a.current)
        if R is None:
            print('%s %s -> %s: pads not found' % (net, src, snk)); continue
        allt = sorted(N.track_currents(), key=lambda x: -ipc_dt(x[0], x[2], x[3], 0.048))
        seglen = lambda x: ((x[4][0] - x[5][0]) ** 2 + (x[4][1] - x[5][1]) ** 2) ** 0.5
        tc = [x for x in allt if seglen(x) >= a.min_len]
        stubs = [x for x in allt if seglen(x) < a.min_len and x[0] > 0.5 * a.current]
        print('%-5s %s -> %s  inner %.1f um: R = %.1f mohm, %.0f mV / %.0f mW at %.1f A'
              % (net, ','.join(src), ','.join(snk), a.inner * 1000, R * 1e3, R * a.current * 1e3, R * a.current ** 2 * 1e3, a.current))
        for i, l, w, t, p1, p2 in tc[:3]:
            inner = '' if l in ('F.Cu', 'B.Cu') else ', %.1f C with the IPC-2221 inner k 0.024' % ipc_dt(i, w, t, 0.024)
            print('      hottest tracks: %.2f A in %.2f mm on %s %s-%s: dT %.1f C (k 0.048%s)'
                  % (i, w, l, p1, p2, ipc_dt(i, w, t, 0.048), inner))
        for i, l, w, t, p1, p2 in stubs[:3]:
            print('      short pin escape (< %.1f mm, not rated by the formula): %.2f A in %.2f mm on %s %s-%s'
                  % (a.min_len, i, w, l, p1, p2))
    sys.stdout.flush()


if __name__ == '__main__':
    main()
    os._exit(0)
