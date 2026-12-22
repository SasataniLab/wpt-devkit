"""Move a small footprint to the free spot nearest a point, on the board as routed.
usage: relocate.py BOARD REF X Y SIDE(F|B) [radius] [clearance]
Deletes the unlocked tracks/vias of REF's non-GND nets that touch its pads (they are re-routed later), and checks the
new spot against every copper item of other nets on that side (pads, tracks, vias), other courtyards, the edge."""
import math, sys
import pcbnew
MM = 1e6
path, ref, X, Y, side = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
rad = float(sys.argv[6]) if len(sys.argv) > 6 else 4.0
clr = float(sys.argv[7]) if len(sys.argv) > 7 else 0.2
b = pcbnew.LoadBoard(path)
fp = b.FindFootprintByReference(ref)
nets = {p.GetNetname() for p in fp.Pads()}
# drop the copper of its signal nets that ends on its pads
for t in list(b.GetTracks()):
    if t.IsLocked() or t.GetNetname() == 'GND' or t.GetNetname() not in nets:
        continue
    for p in fp.Pads():
        if p.HitTest(t.GetStart()) or p.HitTest(t.GetEnd()) or (t.Type() == pcbnew.PCB_VIA_T and p.HitTest(t.GetPosition())):
            b.Delete(t); break
# remove copper that dangles after that, for its nets
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pcbroute as R
R.remove_dangling(b, nets=[n for n in nets if n != 'GND'])
lay = pcbnew.B_Cu if side == 'B' else pcbnew.F_Cu
if fp.IsFlipped() != (side == 'B'):
    fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT if hasattr(pcbnew, 'FLIP_DIRECTION_LEFT_RIGHT') else False)
def near(o):
    bb = o.GetBoundingBox(); m = (rad + 2.0) * MM
    return bb.GetRight() > (X * MM - m) and bb.GetLeft() < (X * MM + m) and bb.GetBottom() > (Y * MM - m) and bb.GetTop() < (Y * MM + m)
others = [t for t in b.GetTracks() if (t.Type() == pcbnew.PCB_VIA_T or t.GetLayer() == lay) and near(t)]
opads = [p for f in b.Footprints() if f.GetReference() != ref for p in f.Pads() if near(p) and (p.IsOnLayer(lay) or p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH)]
cyd = pcbnew.B_CrtYd if side == 'B' else pcbnew.F_CrtYd
for f in b.Footprints():
    f.BuildCourtyardCaches()
ocy = [f.GetCourtyard(cyd).BBox() for f in b.Footprints() if f.GetReference() != ref and near(f) and f.GetCourtyard(cyd).OutlineCount()]
edge = pcbnew.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(edge, False)


def ok():
    for p in fp.Pads():
        sh = p.GetEffectiveShape(lay)
        for t in others:
            if t.GetNetname() == p.GetNetname() and p.GetNetname() != '' and t.Type() != pcbnew.PCB_VIA_T:
                continue
            if sh.Collide(t.GetEffectiveShape(lay if t.Type() != pcbnew.PCB_VIA_T else pcbnew.F_Cu), int((clr) * MM)):
                return False
        for q in opads:
            if q.GetNetname() == p.GetNetname() and p.GetNetname() != '':
                continue
            if sh.Collide(q.GetEffectiveShape(lay), int(clr * MM)):
                return False
        if not edge.Contains(p.GetPosition()):
            return False
        bb = p.GetBoundingBox()
        for c in (bb.GetOrigin(), bb.GetEnd()):
            if edge.SquaredDistance(c) < (0.3 * MM) ** 2 and edge.Contains(c) is False:
                return False
    fp.BuildCourtyardCaches()
    me = fp.GetCourtyard(cyd).BBox()
    for c in ocy:
        if me.GetRight() > c.GetLeft() and me.GetLeft() < c.GetRight() and me.GetBottom() > c.GetTop() and me.GetTop() < c.GetBottom():
            return False
    return True


best = None
for r in (0, 90):
    fp.SetOrientationDegrees(r)
    for i in range(int(rad / 0.1) + 1):
        for j in range(int(rad / 0.1) + 1):
            for sx in (1, -1):
                for sy in (1, -1):
                    dx, dy = sx * i * 0.1, sy * j * 0.1
                    d = math.hypot(dx, dy)
                    if d > rad or (best and d >= best[0]):
                        continue
                    fp.SetPosition(pcbnew.VECTOR2I(int((X + dx) * MM), int((Y + dy) * MM)))
                    if ok():
                        best = (d, r, X + dx, Y + dy)
if not best:
    print('no spot'); sys.exit(1)
_, r, x, y = best
fp.SetOrientationDegrees(r); fp.SetPosition(pcbnew.VECTOR2I(int(round(x * 20)) * 50000, int(round(y * 20)) * 50000))
print(ref, 'to', side, round(x, 2), round(y, 2), r)
pcbnew.SaveBoard(path, b)
