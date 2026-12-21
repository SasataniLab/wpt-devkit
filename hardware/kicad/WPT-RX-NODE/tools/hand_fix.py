#!/usr/bin/env python3
"""Hand fixes after post_board.py, where the routers necked a track below the minimum at a 0.4 mm-pitch pin
(usage: hand_fix.py <variant>; changes scratch/<v>/WPT-RX-NODE-<v>.kicad_pcb in place, then run post_board.py <v> 0).
Each fix replaces the tracks of one net inside a small box by a straight 0/45-degree path, and is kept only if the
new tracks keep the clearance from everything."""
import os
import sys

import pcbnew

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pcbroute as R  # noqa: E402

FIXES = {
    'dev': [
        # net, layer, box (x0, y0, x1, y1) of the tracks to replace, new path, width
        ('/PROG', 'F.Cu', (10.85, 30.95, 11.7, 31.2), [(10.9, 31.0), (11.527, 31.0), (11.655, 31.128)], 0.15),
        ('/ILIM_HIZ', 'F.Cu', (9.9, 32.05, 10.9, 32.3), [(10.85, 32.2), (10.01, 32.2), (9.931, 32.121)], 0.15),
        # U1's GND pin 2 to its GND pin 3 (which has a via) instead of its own via, to free the way U3.7 -> SCL via
        ('GND', 'F.Cu', 'via', (10.78, 46.5), None, None),
        ('GND', 'F.Cu', (10.7, 46.4, 11.9, 47.5), [(11.8625, 46.5), (11.8625, 47.45)], 0.4),
        ('/SCL', 'F.Cu', (9.7, 45.9, 10.75, 46.8), [(9.7375, 46.75), (10.125, 46.75), (10.7, 46.175), (10.7, 45.675)], 0.15),
        ('/BTST1', 'F.Cu', (5.4, 30.5, 7.2, 32.1), [(7.1, 30.6), (6.46, 30.6), (6.06, 31.0), (6.06, 31.48), (5.5, 32.04)], 0.15),
    ],
}


def inside(t, box):
    x0, y0, x1, y1 = box
    return all(x0 <= p.x / 1e6 <= x1 and y0 <= p.y / 1e6 <= y1 for p in (t.GetStart(), t.GetEnd()))


def apply(b, net, layer, box, pts, width, clearance=0.15):
    lid = b.GetLayerID(layer)
    if box == 'via':                                   # delete the via of `net` at pts
        vs = [t for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T and t.GetNetname() == net
              and abs(t.GetPosition().x / 1e6 - pts[0]) < 0.01 and abs(t.GetPosition().y / 1e6 - pts[1]) < 0.01]
        for t in vs:
            b.Delete(t)
        return 'deleted %d via' % len(vs)
    old = [t for t in b.GetTracks() if t.Type() != pcbnew.PCB_VIA_T and t.GetNetname() == net
           and t.GetLayer() == lid and box is not None and inside(t, box)]
    items = [p for f in b.GetFootprints() for p in f.Pads()] + [t for t in b.GetTracks()]
    items = [o for o in items if not any(o is t for t in old)]
    bad = []
    for a, c in zip(pts, pts[1:]):
        seg = pcbnew.SHAPE_SEGMENT(R.V(*a), R.V(*c), R.MM(width))
        for o in items:
            if o.GetNetname() == net or not o.IsOnLayer(lid):
                continue
            if o.GetEffectiveShape(lid).Collide(seg, R.MM(clearance)):
                bad.append((o.GetNetname(), o.GetClass()))
    if bad:
        return 'kept old: new path hits %s' % sorted(set(bad))
    for t in old:
        b.Delete(t)
    R.add_track(b, net, layer, pts, width)
    return 'replaced %d tracks' % len(old)


if __name__ == '__main__':
    v = sys.argv[1]
    path = os.path.join('scratch', v, 'WPT-RX-NODE-%s.kicad_pcb' % v)
    b = pcbnew.LoadBoard(path)
    for f in FIXES.get(v, []):
        print(f[0], apply(b, *f), flush=True)
    pcbnew.SaveBoard(path, b)
    sys.stdout.flush()
    os._exit(0)
