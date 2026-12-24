#!/usr/bin/env python3
"""Close-up of the B side round the XIAO's battery + hole on the compact board (seen from the top, not mirrored):
    python3 tools/hole_closeup.py boards/compact/WPT-RX-NODE-compact.kicad_pcb ../../../docs/rx-node/img/compact_bat_hole.png
B copper (pours light, tracks and pads at their real shape), the hole, the 1.5 mm circle round its centre inside which
no part body and no other-net bare copper may lie, and the bodies (B.Fab) and courtyards of the parts on B."""
import os
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt                      # noqa: E402
from matplotlib.patches import Circle, Polygon       # noqa: E402
import pcbnew                                        # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from board_images import colour                      # noqa: E402

MM = 1e6
R = 4.0                                              # half width of the window, mm


def polys(sps, ax, **kw):
    for i in range(sps.OutlineCount()):
        o = sps.Outline(i)
        ax.add_patch(Polygon([(o.CPoint(k).x / MM, o.CPoint(k).y / MM) for k in range(o.PointCount())], closed=True, **kw))


def main():
    path, out = sys.argv[1:3]
    b = pcbnew.LoadBoard(path)
    u = b.FindFootprintByReference('U6')
    pad = [p for p in u.Pads() if p.GetNumber() == '15'][0]
    cx, cy = pad.GetPosition().x / MM, pad.GetPosition().y / MM
    lid = pcbnew.B_Cu
    fig, ax = plt.subplots(figsize=(7, 7))
    for z in b.Zones():
        if not z.GetIsRuleArea() and z.IsOnLayer(lid):
            polys(z.GetFilledPolysList(lid), ax, fc=colour(z.GetNetname()), alpha=0.15, ec='none')
    for t in b.GetTracks():
        if t.Type() == pcbnew.PCB_VIA_T or t.GetLayer() == lid:
            ps = pcbnew.SHAPE_POLY_SET()
            t.TransformShapeToPolygon(ps, lid, 0, pcbnew.FromMM(0.005), pcbnew.ERROR_INSIDE)
            polys(ps, ax, fc=colour(t.GetNetname()), alpha=0.8, ec='none')
    for fp in b.GetFootprints():
        for p in fp.Pads():
            if p.IsOnLayer(lid):
                ps = pcbnew.SHAPE_POLY_SET()
                p.TransformShapeToPolygon(ps, lid, 0, pcbnew.FromMM(0.005), pcbnew.ERROR_INSIDE)
                polys(ps, ax, fc=colour(p.GetNetname()), alpha=0.9, ec='k', lw=0.3)
        if fp.GetLayer() != lid:
            continue
        for it in fp.GraphicalItems():
            if it.GetLayer() in (pcbnew.B_Fab, pcbnew.B_CrtYd):
                ps = pcbnew.SHAPE_POLY_SET()
                it.TransformShapeToPolygon(ps, it.GetLayer(), 0, pcbnew.FromMM(0.005), pcbnew.ERROR_INSIDE)
                polys(ps, ax, fc='none', ec='k' if it.GetLayer() == pcbnew.B_Fab else '#9467bd', lw=0.6,
                      ls='-' if it.GetLayer() == pcbnew.B_Fab else ':')
        c = fp.GetPosition()
        if abs(c.x / MM - cx) < R and abs(c.y / MM - cy) < R:
            ax.text(c.x / MM, c.y / MM, fp.GetReference(), fontsize=8, ha='center', va='center')
    ax.add_patch(Circle((cx, cy), pad.GetDrillSizeX() / 2 / MM, fc='white', ec='k', lw=0.8))
    ax.add_patch(Circle((cx, cy), 1.5, fc='none', ec='#d62728', lw=1.0, ls='--'))
    ax.text(cx - 1.75, cy + 1.45, 'r 1.5 mm', color='#d62728', fontsize=8)
    ax.set_xlim(cx - R, cx + R); ax.set_ylim(cy + R, cy - R)
    ax.set_aspect('equal'); ax.grid(True, lw=0.2)
    ax.set_title('compact, B side round the XIAO battery + hole (seen from the top)\n'
                 'black: part bodies (B.Fab), purple dotted: courtyards', fontsize=9)
    fig.tight_layout()
    fig.savefig(out, dpi=200)
    plt.close(fig)


if __name__ == '__main__':
    main()
    sys.stdout.flush()
    os._exit(0)
