#!/usr/bin/env python3
"""Silkscreen labels on a finished board: the axis of each coil terminal (X, Y, Z next to J1..J3), the output
rating next to J5 (spec: "OUT 5V 1.5A"), the battery polarity next to J4 and the board name. Each label goes to
the first candidate place where its box touches no pad, no other part's courtyard and stays 0.5 mm in from the
edge; a label with no free place is reported. Run inside hardware/kicad/WPT-RX-NODE:
    python3 tools/labels.py boards/<v>/WPT-RX-NODE-<v>.kicad_pcb
Labels written before by this script are replaced."""
import sys
import pcbnew

MM = 1e6
V = lambda x, y: pcbnew.VECTOR2I(int(round(x * MM)), int(round(y * MM)))


def boxes(b, side):
    """(x0, y0, x1, y1, ref, kind) of every pad, silkscreen line and courtyard on side"""
    out = []
    cu = pcbnew.F_Cu if side == 'F' else pcbnew.B_Cu
    cy = pcbnew.F_CrtYd if side == 'F' else pcbnew.B_CrtYd
    for fp in b.GetFootprints():
        ref = fp.GetReference()
        for p in fp.Pads():
            if p.IsOnLayer(cu):
                bb = p.GetBoundingBox()
                out.append((bb.GetLeft() / MM, bb.GetTop() / MM, bb.GetRight() / MM, bb.GetBottom() / MM, ref, 'pad'))
        sk = pcbnew.F_SilkS if side == 'F' else pcbnew.B_SilkS
        for g in fp.GraphicalItems():                  # the part's own silkscreen lines (also the owner's)
            if g.GetLayer() == sk:
                bb = g.GetBoundingBox()
                out.append((bb.GetLeft() / MM - 0.1, bb.GetTop() / MM - 0.1, bb.GetRight() / MM + 0.1, bb.GetBottom() / MM + 0.1, ref, 'silk'))
        try:
            bb = fp.GetCourtyard(cy).BBox()
            if bb.GetWidth() > 0:
                out.append((bb.GetLeft() / MM, bb.GetTop() / MM, bb.GetRight() / MM, bb.GetBottom() / MM, ref, 'crt'))
        except Exception:
            pass
    return out


def place(b, text, side, cands, size, owner, obstacles, edge):
    """first candidate (x, y, rot) whose text box is free; owner's own courtyard (not its pads) may be covered"""
    w = 0.75 * size * len(text) + 0.3          # the stroke font with its line width (0.62 let BAT+ touch J4)
    h = size + 0.2
    for x, y, rot in cands:
        hw, hh = (w / 2, h / 2) if rot in (0, 180) else (h / 2, w / 2)
        bx = (x - hw - 0.15, y - hh - 0.15, x + hw + 0.15, y + hh + 0.15)
        if bx[0] < edge[0] + 0.5 or bx[1] < edge[1] + 0.5 or bx[2] > edge[2] - 0.5 or bx[3] > edge[3] - 0.5:
            continue
        hit = False
        for o in obstacles:
            if o[5] == 'crt' and o[4] in owner:
                continue
            if bx[0] < o[2] and o[0] < bx[2] and bx[1] < o[3] and o[1] < bx[3]:
                hit = True
                break
        if hit:
            continue
        t = pcbnew.PCB_TEXT(b)
        t.SetText(text)
        t.SetLayer(pcbnew.F_SilkS if side == 'F' else pcbnew.B_SilkS)
        t.SetTextSize(V(size, size))
        t.SetTextThickness(int(0.15 * size * MM))
        t.SetPosition(V(x, y))
        t.SetTextAngleDegrees(rot)
        if side == 'B':
            t.SetMirrored(True)
        b.Add(t)
        obstacles.append(bx + ('label', 'crt'))
        return (x, y, rot)
    return None


def pad_xy(fp, n):
    p = [q for q in fp.Pads() if q.GetNumber() == n][0]
    return p.GetPosition().x / MM, p.GetPosition().y / MM


def main(path):
    b = pcbnew.LoadBoard(path)
    name = 'WPT-RX-NODE ' + ('compact' if 'compact' in path else 'dev')
    texts = {'X', 'Y', 'Z', 'OUT 5V 1.5A', 'BAT+', 'NTC', 'BAT-', '+', '-', name}
    pts = [p for d in b.GetDrawings() if d.GetLayer() == pcbnew.Edge_Cuts
           for p in (d.GetStart(), d.GetEnd())]     # the edge box, without BOX2I (its proxy type varies)
    edge = (min(p.x for p in pts) / MM, min(p.y for p in pts) / MM,
            max(p.x for p in pts) / MM, max(p.y for p in pts) / MM)
    for d in list(b.GetDrawings()):
        if isinstance(d, pcbnew.PCB_TEXT) and d.GetText() in texts:
            b.Delete(d)
    obs = {s: boxes(b, s) for s in 'FB'}
    missing = []

    def put(text, cands, size=0.8, owner=(), sides='FB'):
        for s in sides:
            if place(b, text, s, cands, size, set(owner), obs[s], edge):
                return
        missing.append(text)

    def near(ax, ay, rmax=8.0, rots=(0, 90)):
        """candidates on rings around (ax, ay), nearest first"""
        c = [(ax, ay, r) for r in rots]
        k = 1
        while k * 0.25 <= rmax:
            d = k * 0.25
            ring = set()
            n = max(8, int(d / 0.25) * 8)
            import math
            for i in range(n):
                a = 2 * math.pi * i / n
                ring.add((round(ax + d * math.cos(a), 2), round(ay + d * math.sin(a), 2)))
            c += [(x, y, r) for r in rots for (x, y) in sorted(ring)]
            k += 1
        return c

    for n, ax in zip((1, 2, 3), 'XYZ'):
        fp = b.FindFootprintByReference('J%d' % n)
        (x1, y1), (x2, y2) = pad_xy(fp, '1'), pad_xy(fp, '2')
        put(ax, near((x1 + x2) / 2, (y1 + y2) / 2, rmax=5.0, rots=(0,)), size=1.0, owner=('J%d' % n,))
    j5 = b.FindFootprintByReference('J5')
    jb = j5.GetCourtyard(pcbnew.F_CrtYd).BBox()
    put('OUT 5V 1.5A', near(jb.GetCenter().x / MM, jb.GetCenter().y / MM, rmax=9.0), size=0.8, owner=('J5',))
    j4 = b.FindFootprintByReference('J4')
    for pd in j4.Pads():                       # 2-pin battery header: "+" at the BAT pin, "-" at the GND pin
        t = '+' if pd.GetNetname() in ('/BAT', '/BAT_PACK') else '-'
        x, y = pad_xy(j4, pd.GetNumber())
        put(t, near(x, y, rmax=5.0), size=0.8, owner=('J4',), sides='F' if j4.GetSide() == 0 else 'B')
    put(name, near((edge[0] + edge[2]) / 2, (edge[1] + edge[3]) / 2, rmax=30.0), size=0.8, sides='BF')
    pcbnew.SaveBoard(path, b)
    print('labels placed; no place for:', missing or 'none')


if __name__ == '__main__':
    main(sys.argv[1])
