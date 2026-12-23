#!/usr/bin/env python3
"""VBUS_OUT of the compact board (U5 OUT to J5's VBUS pins) widened, applied to the finished board in place. Before,
the whole path was 0.25 mm (In2 and F): 72 mohm with 17.5 um inner copper.

  1. SYS on In2: the branch south to the via at (8.10, 35.21) goes. That via sits on the F SYS trunk as well, so the
     branch only duplicated it; the branch west to U7 stays.
  2. The 0.25 mm VBUS_OUT run on In2 from U5 to J5 goes. The 0.25 mm tie from the A9/B4 pad round the west of J5
     (to the A4/B9 pad and to TP6) stays.
  3. U5 end, F: from the OUT bar, 0.5 mm to two vias at (13.25, 36.45) and (13.25, 37.15) (the single via at
     (13.26, 36.65) goes).
  4. J5 end: two vias (0.45 / 0.2) in the A9/B4 pad, at (7.0, 31.4) and (7.47, 31.4). Vias in a pad need filling and
     capping (JLCPCB's default on 6 layers). CC1 on In3 under the pad moved 0.08 mm east to (x 7.92) to make room.
  5. A VBUS_OUT pour on In2 between the two ends (priority 1, 0.15 mm clearance). It stays one piece when shrunk by
     0.5 mm, so it is at least 1 mm wide all the way.

Run inside hardware/kicad/WPT-RX-NODE:  python3 tools/vbus_out.py
"""
import pcbnew
PATH = 'boards/compact/WPT-RX-NODE-compact.kicad_pcb'
b = pcbnew.LoadBoard(PATH); MM, T = pcbnew.FromMM, pcbnew.ToMM
P = lambda x, y: pcbnew.VECTOR2I(MM(x), MM(y))
F, In2 = b.GetLayerID('F.Cu'), b.GetLayerID('In2.Cu')
vb, sysn = b.FindNet('/VBUS_OUT'), b.FindNet('/SYS')
def near(a, x, y, e=0.02): return abs(T(a.x) - x) < e and abs(T(a.y) - y) < e
def seg(net, l, a, c):
    for t in b.GetTracks():
        if t.GetClass() == 'PCB_TRACK' and t.GetNetname() == net and t.GetLayer() == l and (
                (near(t.GetStart(), *a) and near(t.GetEnd(), *c)) or (near(t.GetStart(), *c) and near(t.GetEnd(), *a))):
            return t
    raise SystemExit('missing %s %s %s' % (net, a, c))
def track(net, l, pts, w):
    for a, c in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b); t.SetStart(P(*a)); t.SetEnd(P(*c)); t.SetWidth(MM(w)); t.SetLayer(l); t.SetNet(net); b.Add(t)
def via(net, x, y, d=0.5, dr=0.25):
    v = pcbnew.PCB_VIA(b); v.SetPosition(P(x, y)); v.SetWidth(MM(d)); v.SetDrill(MM(dr)); v.SetNet(net); b.Add(v)
# SYS on In2: the branch south to (8.10, 35.21) goes (that via is on the F SYS trunk too)
for a, c in (((7.4438, 30.5543), (9.0622, 32.1727)), ((9.0622, 32.1727), (9.0622, 34.2503)), ((9.0622, 34.2503), (8.1046, 35.2079))):
    b.Delete(seg('/SYS', In2, a, c))
# VBUS_OUT on In2: the 0.25 mm run from U5 to J5 goes; the tie from the A4/B9 pad round the west stays
keep = {((8.5884, 26.6979), (7.5224, 27.7639)), ((7.5224, 27.7639), (4.4588, 27.7639)), ((4.4588, 27.7639), (2.9728, 29.2499)),
        ((2.9728, 29.2499), (2.9728, 29.7616)), ((2.9728, 29.7616), (3.2694, 30.0582)), ((3.2694, 30.0582), (3.7985, 30.0582))}
def k(t):
    s, e = (round(T(t.GetStart().x), 4), round(T(t.GetStart().y), 4)), (round(T(t.GetEnd().x), 4), round(T(t.GetEnd().y), 4))
    return (s, e) in keep or (e, s) in keep
for t in list(b.GetTracks()):
    if t.GetClass() == 'PCB_TRACK' and t.GetNetname() == '/VBUS_OUT' and t.GetLayer() == In2 and not k(t):
        b.Delete(t)
# U5 end on F: two vias at (13.25, 36.45) / (13.25, 37.15), 0.5 mm from the OUT bar
for a, c in (((14.55, 37.4755), (13.7252, 36.6507)), ((13.7252, 36.6507), (13.2558, 36.6507))):
    b.Delete(seg('/VBUS_OUT', F, a, c))
for t in list(b.GetTracks()):
    if t.GetClass() == 'PCB_VIA' and t.GetNetname() == '/VBUS_OUT' and near(t.GetStart(), 13.2558, 36.6507): b.Delete(t)
track(vb, F, [(14.55, 37.15), (13.25, 37.15), (13.25, 36.45)], 0.5)
via(vb, 13.25, 36.45); via(vb, 13.25, 37.15)
# J5 end: two vias in the A9/B4 pad (filled and capped, JLCPCB's default on 6 layers); CC1 on In3 moved
# 0.08 mm east under the pad to make room. The 0.25 mm route from the pad round the west (to TP6 and the A4/B9
# pad) stays as it was.
cc1 = b.FindNet('/CC1'); In3 = b.GetLayerID('In3.Cu')
for a_, c_ in (((5.362, 26.2715), (7.8358, 28.7453)), ((7.8358, 28.7453), (7.8358, 32.5351)), ((7.8358, 32.5351), (8.0819, 32.7812)),
               ((8.0819, 32.7812), (8.0819, 34.4652))):
    b.Delete(seg('/CC1', In3, a_, c_))
track(cc1, In3, [(5.362, 26.2715), (7.92, 28.8295), (7.92, 32.6193), (8.0819, 32.7812), (8.0819, 34.4652)], 0.15)
via(vb, 7.0, 31.4, 0.45, 0.2); via(vb, 7.47, 31.4, 0.45, 0.2)
# the In2 pour between them
z = pcbnew.ZONE(b); z.SetLayer(In2); z.SetNet(vb); z.SetZoneName('VBUS_OUT_pour')
z.SetAssignedPriority(1); z.SetMinThickness(MM(0.25)); z.SetLocalClearance(MM(0.15))
z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
o = z.Outline(); o.NewOutline()
for x, y in [(6.7, 30.9), (7.9, 30.9), (10.2, 28.6), (12.85, 28.6), (12.85, 31.0), (14.1, 31.0), (14.1, 37.5), (13.6, 37.5),
             (13.1, 38.2), (9.4, 38.2), (6.7, 35.5)]:
    o.Append(MM(x), MM(y))
b.Add(z)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
fp = z.GetFilledPolysList(In2); print('pour', round(fp.Area() / 1e12, 1), 'mm2, pieces', fp.OutlineCount())
pcbnew.SaveBoard(PATH, b)
