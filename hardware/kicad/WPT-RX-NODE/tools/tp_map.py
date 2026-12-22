#!/usr/bin/env python3
"""Test point map of a board, seen from the top (B-side points drawn hollow): docs/rx-node/img/<v>_testpoints.png.
For the bring-up (docs/rx-node/bringup.md), since not every test point has room for a silkscreen label.
Run inside hardware/kicad/WPT-RX-NODE:  python3 tools/tp_map.py compact dev"""
import sys, pcbnew
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

mm = pcbnew.ToMM
for v in sys.argv[1:]:
    b = pcbnew.LoadBoard(f'boards/{v}/WPT-RX-NODE-{v}.kicad_pcb')
    bb = b.GetBoardEdgesBoundingBox()
    W, H = mm(bb.GetWidth()), mm(bb.GetHeight())
    fig, ax = plt.subplots(figsize=(2 + W / 6, 1.2 + H / 6), dpi=150)
    for d in b.GetDrawings():
        if d.GetLayer() == pcbnew.Edge_Cuts:
            for i in range(d.GetLength() and 1):
                pass
            if d.GetShape() == pcbnew.SHAPE_T_SEGMENT:
                ax.plot([mm(d.GetStart().x), mm(d.GetEnd().x)], [mm(d.GetStart().y), mm(d.GetEnd().y)], 'k-', lw=1)
            else:
                pts = d.GetCorners() if hasattr(d, 'GetCorners') and d.GetShape() == pcbnew.SHAPE_T_RECT else None
                poly = pcbnew.SHAPE_POLY_SET(); d.TransformShapeToPolygon(poly, pcbnew.Edge_Cuts, 0, pcbnew.FromMM(0.01), pcbnew.ERROR_INSIDE)
                for k in range(poly.OutlineCount()):
                    o = poly.Outline(k); xs = [mm(o.CPoint(j).x) for j in range(o.PointCount())]; ys = [mm(o.CPoint(j).y) for j in range(o.PointCount())]
                    ax.plot(xs + xs[:1], ys + ys[:1], 'k-', lw=0.6)
    for f in b.GetFootprints():
        r = f.GetReference()
        if r.startswith(('U', 'J')):
            c = f.GetCourtyard(pcbnew.B_CrtYd if f.IsFlipped() else pcbnew.F_CrtYd).BBox()
            ax.add_patch(plt.Rectangle((mm(c.GetX()), mm(c.GetY())), mm(c.GetWidth()), mm(c.GetHeight()), fill=False, ec='0.7', lw=0.6, ls='--' if f.IsFlipped() else '-'))
            ax.text(mm(c.GetCenter().x), mm(c.GetCenter().y), r, color='0.6', ha='center', va='center', fontsize=6)
    for f in b.GetFootprints():
        r = f.GetReference()
        if not r.startswith('TP'):
            continue
        p = f.GetPosition(); net = next(iter(f.Pads())).GetNetname().strip('/')
        back = f.IsFlipped()
        ax.plot(mm(p.x), mm(p.y), 'o', ms=7, mfc='white' if back else 'tab:orange', mec='tab:orange', mew=1.5)
        ax.annotate(f'{r} {net}', (mm(p.x), mm(p.y)), xytext=(6, -3), textcoords='offset points', fontsize=6.5,
                    bbox=dict(boxstyle='round,pad=0.15', fc='white', ec='none', alpha=0.8))
    ax.set_xlim(mm(bb.GetLeft()) - 1, mm(bb.GetRight()) + 9); ax.set_ylim(mm(bb.GetBottom()) + 1, mm(bb.GetTop()) - 1)
    ax.set_aspect('equal'); ax.set_xlabel('x mm'); ax.set_ylabel('y mm')
    ax.set_title(f'WPT-RX-NODE {v}: test points, seen from the top\n(filled: top side, hollow: bottom side; U/J outlines dashed on the bottom)', fontsize=8)
    fig.tight_layout(); fig.savefig(f'../../../docs/rx-node/img/{v}_testpoints.png'); plt.close(fig)
    print('wrote', v)
