"""One 0.15 mm signal track, laid by A* on a 0.05 mm grid, for nets that Freerouting does not finish on a full board.

    import grid_route as G
    G.route(board, '/SDA', start=(x, y), target=(x, y), soft=('BAT_pour',))

Layers F, In2, In3 and B (In1 and In4 are the GND planes); through vias 0.45/0.2 mm; directions 0, 45 and 90
degrees only, no turn sharper than 90 degrees. Kept out of: the copper of every other net, grown by its clearance
(0.5 mm for the HV and HVSIG nets, else 0.15 mm, as in the .kicad_dru), the outlines of the non-GND zones (a pour is
not cut), the rule areas of the board and of the footprints (antenna, SWD pads), 0.3 mm from the board edge, and no
via on a surface-mount pad. GND zones are not obstacles: they are filled again round the new track. Zones named in
`soft` may be crossed at a high cost per mm (none of the routes on the board cross one).

The search starts from every grid point on the net's existing copper (start must be one of them, it fixes the grid)
and ends on the target pad or track, on any layer the route may use. Cost: length, +3 cells for each bend, +40 cells (2 mm) for a via."""
import heapq
import math
import os

import numpy as np
import pcbnew
from PIL import Image, ImageDraw

MM = 1e6
RES, HW, VR, TW = 0.05, 0.075, 0.225, 0.15
HVN = {'/VB', '/COILX_A', '/COILX_B', '/COILY_A', '/COILY_B', '/COILZ_A', '/COILZ_B', '/ACX', '/ACY', '/ACZ',
       '/VB_DIV', '/Q1_G', '/Q2_D'}
LAY = [pcbnew.F_Cu, pcbnew.In2_Cu, pcbnew.In3_Cu, pcbnew.B_Cu]
ALL = LAY + [pcbnew.In1_Cu, pcbnew.In4_Cu]
DIRS = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
TURN, VIAC, SOFTC = 3.0, 40.0, 4.0


def clr(n):
    return 0.5 if n in HVN else 0.15


def grown(ps, d):
    o = ps.CloneDropTriangulation()
    o.Inflate(int(d * MM), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, int(0.005 * MM))
    return o


def route(b, NET, start, target, soft=(), apply=True, width=TW, via=(0.45, 0.2), layers=None, lock=False,
          start_r=None):
    """width: track width in mm; via: (diameter, drill); layers: names of the layers the route may use (default
    all four signal layers); the target may be a pad or a track of the net on any allowed layer."""
    VD = tuple(via)
    HW, VR = width / 2, VD[0] / 2
    SX, SY = start
    TX, TY = target
    bb = b.GetBoardEdgesBoundingBox()
    X0 = SX - math.ceil((SX - bb.GetX() / MM) / RES) * RES
    Y0 = SY - math.ceil((SY - bb.GetY() / MM) / RES) * RES
    W = int((bb.GetRight() / MM - X0) / RES) + 2
    H = int((bb.GetBottom() / MM - Y0) / RES) + 2

    def draw(img, ps):
        d = ImageDraw.Draw(img)
        for i in range(ps.OutlineCount()):
            o = ps.Outline(i)
            pts = [((o.CPoint(k).x / MM - X0) / RES, (o.CPoint(k).y / MM - Y0) / RES) for k in range(o.PointCount())]
            if len(pts) > 2:
                d.polygon(pts, fill=1, outline=1)

    mask = lambda: Image.new('1', (W, H), 0)
    trk = {l: mask() for l in ALL}
    via = {l: mask() for l in ALL}
    sft = mask()
    net = b.FindNet(NET).GetNetCode()

    def add_item(it, n, only_via=False):
        for l in ALL:
            if not it.IsOnLayer(l):
                continue
            for m, r in ((trk, HW), (via, VR)):
                if only_via and m is trk:
                    continue
                ps = pcbnew.SHAPE_POLY_SET()
                it.TransformShapeToPolygon(ps, l, int(((0 if only_via else clr(n)) + r) * MM), int(0.005 * MM),
                                           pcbnew.ERROR_OUTSIDE)
                draw(m[l], ps)
    for t in b.GetTracks():
        if t.GetNetCode() != net:
            add_item(t, t.GetNetname())
    for fp in b.GetFootprints():
        for p in fp.Pads():
            if p.GetNetCode() != net:
                add_item(p, p.GetNetname())
            elif p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD:
                add_item(p, NET, only_via=True)
    for z in list(b.Zones()) + [z for fp in b.GetFootprints() for z in fp.Zones()]:
        n = z.GetNetname()
        for l in ALL:
            if not z.IsOnLayer(l):
                continue
            if z.GetIsRuleArea():
                if z.GetDoNotAllowTracks():
                    draw(trk[l], grown(z.Outline(), HW))
                if z.GetDoNotAllowVias():
                    draw(via[l], grown(z.Outline(), VR))
            elif n != 'GND' and z.GetNetCode() != net:
                if z.GetZoneName() in soft:
                    draw(sft, grown(z.Outline(), clr(n) + HW))
                else:
                    draw(trk[l], grown(z.Outline(), clr(n) + HW))
                    draw(via[l], grown(z.Outline(), clr(n) + VR))
    edge = pcbnew.SHAPE_POLY_SET()
    b.GetBoardPolygonOutlines(edge, True)
    inside = {}
    for r in (HW, VR):
        im = mask()
        draw(im, grown(edge, -(0.3 + r)))
        inside[r] = np.array(im, dtype=bool)
    T = np.stack([np.array(trk[l], dtype=bool) | ~inside[HW] for l in LAY])
    V = ~inside[VR]
    for l in ALL:
        V |= np.array(via[l], dtype=bool)
    S = np.array(sft, dtype=bool)
    if os.environ.get('GR_DEBUG'):                 # the obstacle masks, one picture per layer and the vias
        for k, l in enumerate(LAY):
            Image.fromarray(~T[k]).save(os.environ['GR_DEBUG'] + '_' + b.GetLayerName(l).replace('.', '_') + '.png')
        Image.fromarray(~V).save(os.environ['GR_DEBUG'] + '_via.png')

    cell = lambda x, y: (round((y - Y0) / RES), round((x - X0) / RES))
    XY = lambda i, j: (round(X0 + j * RES, 4), round(Y0 + i * RES, 4))
    ti, tj = cell(TX, TY)
    tp = pcbnew.VECTOR2I(int(TX * MM), int(TY * MM))
    hits = [p for fp in b.GetFootprints() for p in fp.Pads() if p.GetNetCode() == net and p.HitTest(tp)]
    tpad = min(hits, key=lambda p: (p.GetPosition() - tp).EuclideanNorm()) if hits else None   # the pad centred there
    if tpad is None:
        tpad = next(t for t in b.GetTracks() if t.GetNetCode() == net and t.HitTest(tp))
    tks = [k for k, l in enumerate(LAY) if tpad.IsOnLayer(l) and (layers is None or b.GetLayerName(l) in layers)]
    hit = lambda i, j: tpad.HitTest(pcbnew.VECTOR2I(int(XY(i, j)[0] * MM), int(XY(i, j)[1] * MM)))
    R = int(2.5 / RES)
    for i in range(ti - R, ti + R + 1):          # the target itself is free
        for j in range(tj - R, tj + R + 1):
            if 0 <= i < H and 0 <= j < W and hit(i, j):
                for k in tks:
                    T[k, i, j] = False
    if layers is not None:
        for k, l in enumerate(LAY):
            if b.GetLayerName(l) not in layers:
                T[k] = True
    # start: every grid point on the net's copper; remember the line it lies on, to join it exactly
    starts = {}
    for t in b.GetTracks():
        if t.GetNetCode() != net:
            continue
        a, c = t.GetStart(), t.GetEnd()
        isvia = t.Type() == pcbnew.PCB_VIA_T
        ks = range(4) if isvia else [LAY.index(t.GetLayer())] if t.GetLayer() in LAY else []
        n = max(1, int(math.dist((a.x, a.y), (c.x, c.y)) / MM / RES))
        for q in range(n + 1):
            i, j = cell((a.x + (c.x - a.x) * q / n) / MM, (a.y + (c.y - a.y) * q / n) / MM)
            for k in ks:
                if not T[k, i, j] and (start_r is None or math.dist(XY(i, j), (SX, SY)) <= start_r):
                    starts.setdefault((k, i, j), (a.x / MM, a.y / MM, c.x / MM, c.y / MM, isvia))
    for fp in b.GetFootprints():                     # and every grid point inside the net's pads
        for p in fp.Pads():
            if p.GetNetCode() != net:
                continue
            bb = p.GetBoundingBox()
            i0, j0 = cell(bb.GetLeft() / MM, bb.GetTop() / MM)
            i1, j1 = cell(bb.GetRight() / MM, bb.GetBottom() / MM)
            for i in range(i0, i1 + 1):
                for j in range(j0, j1 + 1):
                    x, y = XY(i, j)
                    if start_r is not None and math.dist((x, y), (SX, SY)) > start_r:
                        continue
                    if not p.HitTest(pcbnew.VECTOR2I(int(x * MM), int(y * MM))):
                        continue
                    for k, l in enumerate(LAY):
                        if p.IsOnLayer(l) and not T[k, i, j]:
                            starts.setdefault((k, i, j), (x, y, x, y, True))
    g, prev, done, pq, goal = {}, {}, set(), [], None
    h0 = lambda i, j: max(abs(i - ti), abs(j - tj)) + (math.sqrt(2) - 1) * min(abs(i - ti), abs(j - tj))
    for k, i, j in starts:
        st = (k, i, j, -1)
        g[st] = 0.0
        heapq.heappush(pq, (h0(i, j), 0.0, st, None))
    while pq:
        f, gc, st, pr = heapq.heappop(pq)
        if st in done:
            continue
        done.add(st)
        prev[st] = pr
        k, i, j, d = st
        if k in tks and i == ti and j == tj:
            goal = st
            break
        for nd, (dj, di) in enumerate(DIRS):
            if d >= 0 and (nd - d) % 8 in (3, 4, 5):
                continue
            ni, nj = i + di, j + dj
            if not (0 <= ni < H and 0 <= nj < W) or T[k, ni, nj]:
                continue
            if di and dj and (T[k, i, nj] or T[k, ni, j]):
                continue
            c = (1.4142 if di and dj else 1.0) + (TURN if d >= 0 and nd != d else 0) + (SOFTC if S[ni, nj] else 0)
            ns, ng = (k, ni, nj, nd), gc + c
            if ng < g.get(ns, 1e18):
                g[ns] = ng
                heapq.heappush(pq, (ng + h0(ni, nj), ng, ns, st))
        if not V[i, j] and d >= 0:
            for nk in range(4):
                if nk != k and not T[nk, i, j]:
                    ns, ng = (nk, i, j, -1), gc + VIAC
                    if ng < g.get(ns, 1e18):
                        g[ns] = ng
                        heapq.heappush(pq, (ng + h0(i, j), ng, ns, st))
    if not goal:
        raise RuntimeError('%s: no path' % NET)
    pts, s = [], goal
    while s:
        pts.append(s)
        s = prev[s]
    pts.reverse()
    first = starts[pts[0][:3]]
    segs, vias, cur = [], [], [pts[0]]
    for p in pts[1:]:
        if p[0] != cur[-1][0]:
            segs.append(cur)
            vias.append(XY(p[1], p[2]))
            cur = [p]
        else:
            cur.append(p)
    segs.append(cur)
    out = []
    for sg in segs:
        poly, lastd = [XY(sg[0][1], sg[0][2])], None
        for a, c in zip(sg, sg[1:]):
            dd = (c[1] - a[1], c[2] - a[2])
            if dd == lastd:
                poly[-1] = XY(c[1], c[2])
            else:
                poly.append(XY(c[1], c[2]))
                lastd = dd
        if len(poly) > 1:
            out.append((b.GetLayerName(LAY[sg[0][0]]), poly))
    # join the existing copper on its centre: move the first point onto the line it was taken from, along the
    # first segment (only when that keeps the segment at 0/45/90: a straight start across a straight track)
    ax, ay, cx, cy, isvia = first
    ly, poly = out[0]
    (x1, y1), (x2, y2) = poly[0], poly[1]
    if isvia:
        pass                                               # inside the via's pad: joined as it is
    elif abs(ax - cx) < 1e-6 and abs(y1 - y2) < 1e-6:      # vertical track, horizontal start
        poly[0] = (round(ax, 4), y1)
    elif abs(ay - cy) < 1e-6 and abs(x1 - x2) < 1e-6:      # horizontal track, vertical start
        poly[0] = (x1, round(ay, 4))
    # the last point lies inside the target pad: no stub to the pad centre
    if apply:
        n = b.FindNet(NET)
        V2 = lambda p: pcbnew.VECTOR2I(int(round(p[0] * MM)), int(round(p[1] * MM)))
        for ly, poly in out:
            for a, c in zip(poly, poly[1:]):
                t = pcbnew.PCB_TRACK(b)
                t.SetStart(V2(a)); t.SetEnd(V2(c)); t.SetWidth(int(width * MM)); t.SetLocked(lock)
                t.SetLayer(b.GetLayerID(ly)); t.SetNet(n)
                b.Add(t)
        for x, y in vias:
            v = pcbnew.PCB_VIA(b)
            v.SetPosition(V2((x, y))); v.SetWidth(int(VD[0] * MM)); v.SetDrill(int(VD[1] * MM)); v.SetNet(n)
            v.SetLocked(lock)
            b.Add(v)
    return out, vias
