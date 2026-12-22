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
        # cell tracks that came 0.1 mm from U2's corner pins 1 / 24 and from U4's SW bar: narrower (variants.py now
        # draws them so; these fix a board routed before that change)
        ('width', '/PMID', 'F.Cu', (8.6, 28.3, 12.4, 28.6), 0.3),
        ('width', '/SYS', 'F.Cu', (14.6, 28.3, 18.3, 28.6), 0.3),
        ('width', '/SYS', 'F.Cu', (32.6, 56.9, 32.75, 59.85), 0.4),
    ],
}


def inside(t, box):
    x0, y0, x1, y1 = box
    return all(x0 <= p.x / 1e6 <= x1 and y0 <= p.y / 1e6 <= y1 for p in (t.GetStart(), t.GetEnd()))


def set_width(b, net, layer, box, width):
    lid = b.GetLayerID(layer)
    ts = [t for t in b.GetTracks() if t.Type() != pcbnew.PCB_VIA_T and t.GetNetname() == net and t.GetLayer() == lid
          and inside(t, box)]
    for t in ts:
        t.SetWidth(R.MM(width))
    return 'width %.2f on %d tracks' % (width, len(ts))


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
        print(f[1] if f[0] == 'width' else f[0], set_width(b, *f[1:]) if f[0] == 'width' else apply(b, *f), flush=True)
    pcbnew.SaveBoard(path, b)
    sys.stdout.flush()
    os._exit(0)
