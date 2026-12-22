#!/usr/bin/env python3
"""Pictures of a board for review: usage board_images.py BOARD.kicad_pcb OUTDIR PREFIX

  PREFIX_placement.png   both sides next to each other (B seen from the top, i.e. not mirrored): courtyards,
                         pads, references; parts on B dashed
  PREFIX_F.png / _In1.png ... / _B.png   copper of each layer (tracks at width, pads, vias, fills)
  PREFIX_top.png / _bottom.png  KiCad's 3D render (kicad-cli pcb render)
Nets of the 100 V class in red, power class in orange, GND in grey, others in blue.
"""
import os
import subprocess
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt                      # noqa: E402
from matplotlib.patches import Rectangle, Circle, Polygon   # noqa: E402
import pcbnew                                        # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_board import HV, HVSIG, POWER, bare              # noqa: E402

MM = 1e6


def colour(net):
    net = bare(net)
    if net in HV or net in HVSIG:
        return '#d62728'
    if net in POWER:
        return '#ff7f0e'
    if net == 'GND':
        return '#7f7f7f'
    return '#1f77b4'


def outline(ax, b):
    for d in b.GetDrawings():
        if d.GetLayer() != pcbnew.Edge_Cuts:
            continue
        if d.GetShape() == pcbnew.SHAPE_T_SEGMENT:
            ax.plot([d.GetStart().x / MM, d.GetEnd().x / MM], [d.GetStart().y / MM, d.GetEnd().y / MM], 'k-', lw=1)
        elif d.GetShape() == pcbnew.SHAPE_T_ARC:
            pts = [d.GetStart(), d.GetArcMid(), d.GetEnd()]
            ax.plot([p.x / MM for p in pts], [p.y / MM for p in pts], 'k-', lw=1)


def pad_patch(p, alpha=0.8, fill=True):
    bb = p.GetBoundingBox()
    c = colour(p.GetNetname())
    if p.GetShape() == pcbnew.PAD_SHAPE_CIRCLE:
        return Circle((p.GetPosition().x / MM, p.GetPosition().y / MM), bb.GetWidth() / 2 / MM, fc=c if fill else 'none', ec=c, alpha=alpha, lw=0.5)
    return Rectangle((bb.GetLeft() / MM, bb.GetTop() / MM), bb.GetWidth() / MM, bb.GetHeight() / MM, fc=c if fill else 'none', ec=c, alpha=alpha, lw=0.5)


def placement(b, out, title):
    fig, axes = plt.subplots(1, 2, figsize=(14, 14 * 0.75))
    for ax, side in zip(axes, ('F', 'B')):
        lid = pcbnew.F_Cu if side == 'F' else pcbnew.B_Cu
        outline(ax, b)
        for fp in b.GetFootprints():
            on = fp.GetLayer() == lid
            box = None
            for it in fp.GraphicalItems():
                if it.GetLayer() in (pcbnew.F_CrtYd, pcbnew.B_CrtYd):
                    bb = it.GetBoundingBox()
                    r = (bb.GetLeft(), bb.GetTop(), bb.GetRight(), bb.GetBottom())
                    box = r if box is None else (min(box[0], r[0]), min(box[1], r[1]), max(box[2], r[2]), max(box[3], r[3]))
            for p in fp.Pads():
                tht = p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH)
                if on or tht:
                    ax.add_patch(pad_patch(p, alpha=0.8 if on else 0.35))
            if on and box:
                ax.add_patch(Rectangle((box[0] / MM, box[1] / MM), (box[2] - box[0]) / MM, (box[3] - box[1]) / MM, fc='none', ec='k', lw=0.4,
                                       ls='-' if side == 'F' else '--'))
                w, h = (box[2] - box[0]) / MM, (box[3] - box[1]) / MM
                fs = max(3.0, min(7.0, 2.2 * min(max(w, h), 4)))
                ax.text((box[0] + box[2]) / 2 / MM, (box[1] + box[3]) / 2 / MM, fp.GetReference(), ha='center', va='center', fontsize=fs,
                        rotation=90 if h > w * 1.3 else 0, color='k')
        ax.set_aspect('equal'); ax.invert_yaxis()
        ax.set_title(f'{title}: {side} side' + (' (seen from the top, not mirrored)' if side == 'B' else ''))
        ax.grid(True, lw=0.2)
    fig.tight_layout()
    fig.savefig(out, dpi=200)
    plt.close(fig)


def copper(b, layer, out, title):
    lid = b.GetLayerID(layer)
    fig, ax = plt.subplots(figsize=(8, 8))
    bbx = b.GetBoardEdgesBoundingBox()
    ppm = 0.9 * 8 * 72 / (max(bbx.GetWidth(), bbx.GetHeight()) / MM)       # points per mm on the figure
    outline(ax, b)
    for z in b.Zones():
        if z.GetIsRuleArea() or not z.IsOnLayer(lid):
            continue
        fp_ = z.GetFilledPolysList(lid)
        for i in range(fp_.OutlineCount()):
            o = fp_.Outline(i)
            pts = [(o.CPoint(k).x / MM, o.CPoint(k).y / MM) for k in range(o.PointCount())]
            ax.add_patch(Polygon(pts, closed=True, fc=colour(z.GetNetname()), alpha=0.15, ec='none'))
            for h in range(fp_.HoleCount(i)):
                ho = fp_.Hole(i, h)
                pts = [(ho.CPoint(k).x / MM, ho.CPoint(k).y / MM) for k in range(ho.PointCount())]
                ax.add_patch(Polygon(pts, closed=True, fc='white', alpha=1.0, ec='none'))
    for t in b.GetTracks():
        if t.Type() == pcbnew.PCB_VIA_T:
            ax.add_patch(Circle((t.GetPosition().x / MM, t.GetPosition().y / MM), t.GetWidth(pcbnew.F_Cu) / 2 / MM, fc=colour(t.GetNetname()), ec='k', lw=0.3))
            continue
        if t.GetLayer() != lid:
            continue
        ax.plot([t.GetStart().x / MM, t.GetEnd().x / MM], [t.GetStart().y / MM, t.GetEnd().y / MM], '-', color=colour(t.GetNetname()),
                lw=t.GetWidth() / MM * ppm, solid_capstyle='round')
    for fp in b.GetFootprints():
        for p in fp.Pads():
            if p.IsOnLayer(lid):
                ax.add_patch(pad_patch(p, alpha=0.9))
        if fp.GetLayer() == lid or (layer.startswith('In') and False):
            c = fp.GetPosition()
            ax.text(c.x / MM, c.y / MM, fp.GetReference(), fontsize=4, ha='center', va='center', alpha=0.7)
    ax.set_aspect('equal'); ax.invert_yaxis(); ax.set_title(f'{title}: {layer}')
    ax.grid(True, lw=0.2)
    fig.tight_layout()
    fig.savefig(out, dpi=220)
    plt.close(fig)


def main():
    path, outdir, prefix = sys.argv[1:4]
    os.makedirs(outdir, exist_ok=True)
    b = pcbnew.LoadBoard(path)
    title = os.path.basename(path).replace('.kicad_pcb', '')
    placement(b, os.path.join(outdir, prefix + '_placement.png'), title)
    for layer in [b.GetLayerName(l) for l in b.GetEnabledLayers().CuStack()]:
        tag = layer.split('.')[0]
        copper(b, layer, os.path.join(outdir, f'{prefix}_{tag}.png'), title)
    if '--render' in sys.argv:
        for side, tag in (('top', 'top'), ('bottom', 'bottom')):
            subprocess.run(['kicad-cli', 'pcb', 'render', '--side', side, '--width', '1600', '--height', '1600', '--quality', 'high',
                            '-o', os.path.join(outdir, f'{prefix}_{tag}.png'), path], capture_output=True)
    print('written', outdir, prefix)


if __name__ == '__main__':
    main()
    sys.stdout.flush()
    os._exit(0)
