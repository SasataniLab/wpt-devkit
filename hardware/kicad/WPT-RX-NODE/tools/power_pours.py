#!/usr/bin/env python3
"""Copper pours along the battery and system trunks, so that they carry the current with 0.5 oz (17.5 um) inner
copper (run inside hardware/kicad/WPT-RX-NODE, on a finished board):
    python3 tools/power_pours.py <variant> [board.kicad_pcb]
Each pour is a zone of the trunk's net, on one layer, over a band of the given half-width round the trunk's path.
The zone fill keeps the board's clearances (0.5 mm from the 100 V nets by the .kicad_dru rules) and flows round
the vias and tracks of the other nets, so it only takes free room. Pours of the same layer are given priorities
in the order listed. Running it again replaces the pours it made before (zones named '<net>_pour')."""
import os
import sys

import pcbnew

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pcbroute as R  # noqa: E402

# (net, layer, path in board mm, half-width of the band in mm)
POURS = {
    'compact': [
        ('BAT', 'In3.Cu', [(6.6, 7.4), (6.6, 14.0), (11.6, 19.0), (11.6, 41.5), (7.6, 45.5), (5.6, 45.5)], 3.0),
        ('SYS', 'In3.Cu', [(6.1, 16.3), (6.1, 19.0), (9.2, 22.1), (9.2, 25.3), (9.84, 25.94)], 1.6),
    ],
    'dev': [],
}


def band(path, hw):
    """union of rectangles round the segments and discs at the corners, as one SHAPE_POLY_SET"""
    import math
    ps = pcbnew.SHAPE_POLY_SET()
    F = pcbnew.FromMM
    for (x1, y1), (x2, y2) in zip(path, path[1:]):
        L = math.hypot(x2 - x1, y2 - y1)
        nx, ny = -(y2 - y1) / L * hw, (x2 - x1) / L * hw
        ln = pcbnew.SHAPE_LINE_CHAIN()
        for x, y in ((x1 + nx, y1 + ny), (x2 + nx, y2 + ny), (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)):
            ln.Append(F(x), F(y))
        ln.SetClosed(True)
        ps.AddOutline(ln)
    for x, y in path:
        ln = pcbnew.SHAPE_LINE_CHAIN()
        for k in range(16):
            a = 2 * math.pi * k / 16
            ln.Append(F(x + hw * math.cos(a)), F(y + hw * math.sin(a)))
        ln.SetClosed(True)
        ps.AddOutline(ln)
    ps.Simplify()
    return ps


def main(v, path=None):
    path = path or 'boards/%s/WPT-RX-NODE-%s.kicad_pcb' % (v, v)
    b = pcbnew.LoadBoard(path)
    old = [z for z in b.Zones() if z.GetZoneName().endswith('_pour')]   # removed after the new ones are made
    prio = {}
    for net, layer, pts, hw in POURS[v]:
        ps = band(pts, hw)
        o = ps.Outline(0)
        p = prio.get(layer, 10)
        prio[layer] = p - 1
        R.add_zone(b, '/' + net, layer, [(o.CPoint(k).x / 1e6, o.CPoint(k).y / 1e6) for k in range(o.PointCount())],
                   clearance=0.15, minw=0.2, priority=p, name=net + '_pour')
        print('pour', net, layer, '%.1f mm band' % (2 * hw))
    for z in old:
        b.Delete(z)
    R.fill(b)
    pcbnew.SaveBoard(path, b)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
    sys.stdout.flush()
    os._exit(0)
