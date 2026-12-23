#!/usr/bin/env python3
"""Pre-order audit fixes (docs/rx-node/preorder_audit.md), applied to a finished board in place:

  1. D5 / D6 (onsemi MM3Z, case 477 = SOD-323 with gull-wing leads, H 2.30-2.70 mm) on Diode_SMD:D_SOD-323 instead of
     D_SOD-323F (flat leads); pads move 0.05 mm, nets, place and side kept.
  2. Silkscreen: a label at every test point (net name; VB and VRECT with the voltage limits of design_spec.md),
     and the revision next to the board name.

Run inside hardware/kicad/WPT-RX-NODE:  python3 tools/preorder_fixes.py compact|dev
"""
import sys, pcbnew

V = sys.argv[1]
PATH = f'boards/{V}/WPT-RX-NODE-{V}.kicad_pcb'
REV = 'rev A 2026-12'
LIMIT = 'VB<100V VRECT<24V'      # the voltage limits that design_spec.md asks for on the silkscreen
LABEL = {'/VB': 'VB', '/VRECT': 'VRECT', '/SYS': 'SYS', '/BAT': 'BAT', '/BAT_PACK': 'BAT', '/+5V': '5V', '/+5V_USB': '5V', '/VBUS_OUT': 'VBUS',
         '/EN_G': 'EN_G', '/+3V3': '3V3', '/QON': 'QON', '/GAUGE_ALRT': 'ALRT', '/USB_CHG_1A5': 'D10', 'GND': 'GND',
         '/BOOST_INACT': 'INACT'}
RSTEPS = 5       # a label at most 0.6 mm beyond its test point's ring, so that it cannot be read as another's
H, TH = 0.8, 0.15            # text height and stroke, as the board's other silk texts
mm, MM = pcbnew.ToMM, pcbnew.FromMM

b = pcbnew.LoadBoard(PATH)

# ---- 1. D5 / D6 footprint
for ref in ('D5', 'D6'):
    old = b.FindFootprintByReference(ref)
    if old.GetFPIDAsString() == 'Diode_SMD:D_SOD-323':
        continue
    new = pcbnew.FootprintLoad('/usr/share/kicad/footprints/Diode_SMD.pretty', 'D_SOD-323')
    new.SetParent(b)
    if old.IsFlipped():
        new.Flip(new.GetPosition(), pcbnew.FLIP_DIRECTION_TOP_BOTTOM if hasattr(pcbnew, 'FLIP_DIRECTION_TOP_BOTTOM') else False)
    new.SetPosition(old.GetPosition())
    new.SetOrientation(old.GetOrientation())
    new.SetFPID(pcbnew.LIB_ID('Diode_SMD', 'D_SOD-323'))
    new.SetPath(old.GetPath())
    new.SetReference(ref)
    new.SetValue(old.GetValue())
    for fld in old.GetFields():
        n = fld.GetName()
        if n in ('Reference', 'Value', 'Footprint'):
            continue
        new.SetField(n, fld.GetText())
        nf = next(x for x in new.GetFields() if x.GetName() == n)
        nf.SetLayer(fld.GetLayer()); nf.SetVisible(fld.IsVisible()); nf.SetPosition(fld.GetPosition())
        nf.SetMirrored(fld.IsMirrored())
    new.Reference().SetVisible(old.Reference().IsVisible())
    new.Value().SetVisible(False)
    new.SetDNP(old.IsDNP()); new.SetExcludedFromBOM(old.IsExcludedFromBOM())
    new.SetLocked(old.IsLocked())
    nets = {p.GetNumber(): p.GetNet() for p in old.Pads()}
    b.Add(new)
    for p in new.Pads():
        p.SetNet(nets[p.GetNumber()])
    b.Delete(old)
    print(ref, 'now on D_SOD-323, side', 'B' if new.IsFlipped() else 'F')

# ---- 2. silkscreen labels
def side_of(f):
    return 'B' if f.IsFlipped() else 'F'

edge = b.GetBoardEdgesBoundingBox()
outline = pcbnew.SHAPE_POLY_SET()
b.GetBoardPolygonOutlines(outline, True)
inner = outline.CloneDropTriangulation()
inner.Deflate(MM(0.25), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, MM(0.01)) if hasattr(pcbnew, 'CORNER_STRATEGY_ROUND_ALL_CORNERS') else inner.Deflate(MM(0.25), 16)

def obstacles(side):
    """hard: copper pads, holes and silk already on this side; soft: courtyards of the parts on this side (silk under
    a part is hidden). Both as polygons, so that the inside of a silk outline is free."""
    cu = pcbnew.F_Cu if side == 'F' else pcbnew.B_Cu
    silk = pcbnew.F_SilkS if side == 'F' else pcbnew.B_SilkS
    crt = pcbnew.F_CrtYd if side == 'F' else pcbnew.B_CrtYd
    hard, soft = pcbnew.SHAPE_POLY_SET(), pcbnew.SHAPE_POLY_SET()
    err, g = MM(0.005), MM(0.12)
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.IsOnLayer(cu) or p.GetDrillSize().x > 0:
                p.TransformShapeToPolygon(hard, cu, g, err, pcbnew.ERROR_OUTSIDE)
        for gi in f.GraphicalItems():
            if gi.GetLayer() == silk and (gi.GetClass() != 'PCB_TEXT' or gi.IsVisible()):
                gi.TransformShapeToPolygon(hard, silk, g, err, pcbnew.ERROR_OUTSIDE)
        if not f.GetReference().startswith('TP') and side_of(f) == side:
            soft.Append(f.GetCourtyard(crt))
    for d in b.GetDrawings():
        if d.GetLayer() == silk:
            d.TransformShapeToPolygon(hard, silk, g, err, pcbnew.ERROR_OUTSIDE)
    # vias are tented on this board (setup: tenting front/back yes), so silk may cross them
    hard.Simplify(); soft.Simplify()
    return hard, soft


def free(bb, hard, soft, use_soft):
    r = pcbnew.SHAPE_POLY_SET(); r.NewOutline()
    for x, y in ((bb.GetLeft(), bb.GetTop()), (bb.GetRight(), bb.GetTop()), (bb.GetRight(), bb.GetBottom()), (bb.GetLeft(), bb.GetBottom())):
        r.Append(x, y)
        if not inner.Contains(pcbnew.VECTOR2I(x, y)):
            return False
    for o in ((hard, soft) if use_soft else (hard,)):
        i = r.CloneDropTriangulation(); i.BooleanIntersection(o)
        if i.Area() > 0:
            return False
    return True


def make_text(s, side, pos, angle):
    t = pcbnew.PCB_TEXT(b)
    t.SetText(s)
    t.SetLayer(pcbnew.F_SilkS if side == 'F' else pcbnew.B_SilkS)
    t.SetTextSize(pcbnew.VECTOR2I(MM(H), MM(H)))
    t.SetTextThickness(MM(TH))
    t.SetMirrored(side == 'B')
    t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
    t.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
    t.SetTextAngleDegrees(angle)
    t.SetPosition(pos)
    return t

TPS = []                                         # centres of all test points, filled below


def nearest_is(pos, centre):
    """the label's centre must be nearer (by 0.5 mm) to its own test point than to any other"""
    d0 = ((pos.x - centre.x) ** 2 + (pos.y - centre.y) ** 2) ** 0.5
    return all(((pos.x - c.x) ** 2 + (pos.y - c.y) ** 2) ** 0.5 > d0 + MM(0.5) for c in TPS if c != centre)


def place(label, side, centre, r0, prefer=None):
    hard, soft = obstacles(side)
    for use_soft in (True,):                     # never under a part: it would be hidden once assembled
        for r in [r0 + 0.15 * k for k in range(0, RSTEPS)]:
            best = None
            for angle in (0, 90):
                t = make_text(label, side, centre, angle)
                bb = t.GetBoundingBox(); hw, hh = mm(bb.GetWidth()) / 2, mm(bb.GetHeight()) / 2
                for dx, dy in ((1, 0), (-1, 0), (0, -1), (0, 1), (1, -1), (-1, -1), (1, 1), (-1, 1)):
                    off = (dx * (r + hw), dy * (r + hh))
                    pos = pcbnew.VECTOR2I(centre.x + MM(off[0]), centre.y + MM(off[1]))
                    t.SetPosition(pos)
                    if nearest_is(pos, centre) and free(t.GetBoundingBox(), hard, soft, use_soft):
                        return t, use_soft
    return None, None

placed, failed = [], []
TPS[:] = [f.GetPosition() for f in b.GetFootprints() if f.GetReference().startswith('TP')]
labels = []
for f in sorted(b.GetFootprints(), key=lambda f: f.GetReference()):
    if not f.GetReference().startswith('TP'):
        continue
    net = next(iter(f.Pads())).GetNetname()
    own = [g.GetBoundingBox() for g in f.GraphicalItems() if g.GetClass() != 'PCB_TEXT'] + [p.GetBoundingBox() for p in f.Pads()]
    r0 = max(max(mm(abs(o.GetLeft() - f.GetPosition().x)), mm(abs(o.GetRight() - f.GetPosition().x)),
                 mm(abs(o.GetTop() - f.GetPosition().y)), mm(abs(o.GetBottom() - f.GetPosition().y))) for o in own
             if o.GetWidth() < MM(4)) + 0.05       # clear of the test point's own pad and silk ring
    labels.append((LABEL.get(net, net.strip('/')), side_of(f), f.GetPosition(), r0, f.GetReference()))
# the board name: revision right next to it
name = next(d for d in b.GetDrawings() if d.GetClass() == 'PCB_TEXT' and d.GetText().startswith('WPT-RX-NODE'))
for d in list(b.GetDrawings()):                 # rerun: take away the labels of a previous run
    if d.GetClass() == 'PCB_TEXT' and (d.GetText() in (REV, LIMIT) or d.GetText() in LABEL.values()):
        b.Remove(d)
for label, side, c, r0, ref in labels:
    t, strict = place(label, side, c, r0)
    if t is None and V == 'dev':                 # dev: the test points are through-hole loops, so the label may go on the back
        t, strict = place(label, 'B' if side == 'F' else 'F', c, r0)
        if t is not None: strict = 'other side'
    if t is None:
        failed.append(ref); continue
    b.Add(t); placed.append((ref, label, 'B' if t.GetLayer() == pcbnew.B_SilkS else 'F', round(mm(t.GetPosition().x), 2), round(mm(t.GetPosition().y), 2),
                             'on the other side' if strict == 'other side' else 'beside it'))
def anywhere(text, side, near):
    """the free spot on that side nearest to `near` (1 mm grid)"""
    hard, soft = obstacles(side)
    cands = []
    for yy in range(int(mm(edge.GetTop())) + 1, int(mm(edge.GetBottom()))):
        for xx in range(int(mm(edge.GetLeft())) + 1, int(mm(edge.GetRight()))):
            d = (xx + 0.5 - mm(near.x)) ** 2 + (yy + 0.5 - mm(near.y)) ** 2
            cands.append((d, xx + 0.5, yy + 0.5))
    cands.sort()
    for use_soft in (True,):
        for d, xx, yy in cands:
            for angle in (0, 90):
                c = make_text(text, side, pcbnew.VECTOR2I(MM(xx), MM(yy)), angle)
                if free(c.GetBoundingBox(), hard, soft, use_soft):
                    return c, use_soft
    return None, None


nside = 'B' if name.GetLayer() == pcbnew.B_SilkS else 'F'
vb = next(f for f in b.GetFootprints() if f.GetReference().startswith('TP') and next(iter(f.Pads())).GetNetname() == '/VB')
for text, side, near in ((REV, nside, name.GetPosition()), (LIMIT, side_of(vb), vb.GetPosition())):
    t, strict = anywhere(text, side, near)
    if t is None:
        failed.append(text); continue
    b.Add(t); placed.append(('-', text, side, round(mm(t.GetPosition().x), 2), round(mm(t.GetPosition().y), 2), 'free spot'))
for p in placed:
    print(*p)
print('not placed:', failed)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())          # the new pads need their clearance in the pours
pcbnew.SaveBoard(PATH, b)
