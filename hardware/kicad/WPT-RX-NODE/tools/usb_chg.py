#!/usr/bin/env python3
"""USB current advertisement selectable: CHG of U5 (TPS25821 pin 3) from +5V to XIAO D10, net USB_CHG_1A5, with
R44 (100 k) to GND. Default (D10 not driven, or the XIAO not fitted) = CHG low = USB default 500 mA advertised;
D10 high = 1.5 A. The current limit of U5 is 1.6-1.84 A either way. Applied to a finished board in place.

compact:
  1. The D10 net (XIAO pad 11, its tracks and vias) is renamed USB_CHG_1A5.
  2. Q1 (B, SOT-223) 0.9 mm east, so that a via fits between VB (B, 0.5 mm high-voltage clearance) and Q1's pads
     west of U5. The gate track's short diagonal goes (its vertical ends inside pad 1 now); the redundant VRECT track
     from pad 2 to the tab starts at pad 2's centre.
  3. The USB_FAULT via 0.36 mm east (0.5 mm from Q1's gate pad); the +5V feed on In3 turns 0.5 mm lower to make room.
  4. +5V at U5: the strap over pins 1-4 and the pin-3 stub go, the bus ends at pin 2, and EN (pin 4) runs south to
     the +5V feed (1 mm track on F).
  5. CHG: pin 3 west on F, via at (9.725, 40.79) between CC2 and USB_FAULT on In2, then north on In3 (between +3V3
     and the BAT trunk) to the D10 via at (8.93, 27.28).
  6. TP11 (D10) gives way to R44 on B, vertical at (7.5, 26.5); pad 1 (CHG) is the probe point now, pad 2 goes to
     the GND via at (7.355, 25.13).
dev:
  The strap and pin-3 stub go in the same way, pin 2's stub is narrowed to 0.25 mm, the bus ends at pin 2 and EN runs
  round the new via; CHG leaves pin 3 through a via at (14.85, 56.5) and runs on In2 and F to the D10 track (route
  from Freerouting with every other wire fixed). TP11 gives way to R44 on F, pad 1 where TP11 was.

Run inside hardware/kicad/WPT-RX-NODE after tools/build_sch.sh:  python3 tools/usb_chg.py compact|dev
"""
import re
import sys

import pcbnew

V = sys.argv[1]
PATH = f'boards/{V}/WPT-RX-NODE-{V}.kicad_pcb'
MM, T = pcbnew.FromMM, pcbnew.ToMM
b = pcbnew.LoadBoard(PATH)
P = lambda x, y: pcbnew.VECTOR2I(MM(x), MM(y))
F, In2, B = b.GetLayerID('F.Cu'), b.GetLayerID('In2.Cu'), b.GetLayerID('B.Cu')
In3 = b.GetLayerID('In3.Cu')
nets = b.GetNetInfo()


def near(a, x, y, e=0.02):
    return abs(T(a.x) - x) < e and abs(T(a.y) - y) < e


def seg(net, layer, a, c):
    for t in b.GetTracks():
        if t.GetClass() == 'PCB_TRACK' and t.GetNetname() == net and t.GetLayer() == layer and (
                (near(t.GetStart(), *a) and near(t.GetEnd(), *c)) or (near(t.GetStart(), *c) and near(t.GetEnd(), *a))):
            return t
    raise SystemExit('missing %s %s %s' % (net, a, c))


def via_at(net, x, y):
    for t in b.GetTracks():
        if t.GetClass() == 'PCB_VIA' and t.GetNetname() == net and near(t.GetStart(), x, y):
            return t
    raise SystemExit('missing via %s' % net)


def track(net, layer, pts, w):
    for a, c in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b); t.SetStart(P(*a)); t.SetEnd(P(*c)); t.SetWidth(MM(w)); t.SetLayer(layer); t.SetNet(net)
        b.Add(t)


def via(net, x, y, d, drill):
    v = pcbnew.PCB_VIA(b); v.SetPosition(P(x, y)); v.SetWidth(MM(d)); v.SetDrill(MM(drill)); v.SetNet(net); b.Add(v)


if nets.GetNetItem('/USB_CHG_1A5') is not None:
    raise SystemExit('already applied')
chg = pcbnew.NETINFO_ITEM(b, '/USB_CHG_1A5'); b.Add(chg)
p5, gnd = nets.GetNetItem('/+5V'), nets.GetNetItem('GND')
for t in b.GetTracks():
    if t.GetNetname() == '/SPARE_D10':
        t.SetNet(chg)
for f in b.GetFootprints():
    for p in f.Pads():
        if p.GetNetname() == '/SPARE_D10':
            p.SetNet(chg)
for p in b.FindFootprintByReference('U5').Pads():
    if p.GetNumber() == '3':
        p.SetNet(chg)
tp = b.FindFootprintByReference('TP11'); tx, ty = T(tp.GetPosition())

if V == 'compact':
    b.FindFootprintByReference('Q1').SetPosition(P(14.65, 38.75))
    seg('/VRECT', B, (10.6, 38.75), (16.9, 38.75)).SetStart(P(11.5, 38.75))
    b.Delete(seg('/Q1_G', B, (11.15, 41.6), (10.6, 41.05)))
    via_at('/USB_FAULT', 12.9116, 41.4308).SetPosition(P(13.27, 41.4308))
    seg('/USB_FAULT', F, (12.2843, 41.4308), (12.9116, 41.4308)).SetEnd(P(13.27, 41.4308))
    seg('/USB_FAULT', In2, (12.9116, 41.4308), (9.0857, 41.4308)).SetStart(P(13.27, 41.4308))
    seg('/+5V', In3, (14.1862, 28.0994), (14.1862, 41.4979)).SetEnd(P(14.1862, 41.9944))
    t = seg('/+5V', In3, (14.1862, 41.4979), (12.7276, 42.9565)); t.SetStart(P(14.1862, 41.9944)); t.SetEnd(P(13.2241, 42.9565))
    track(p5, In3, [(13.2241, 42.9565), (12.7276, 42.9565)], 1.0)
    b.Delete(seg('/+5V', F, (12.3, 38.25), (12.3, 39.75)))
    b.Delete(seg('/+5V', F, (12.3, 39.25), (11.35, 39.25)))
    seg('/+5V', F, (11.15, 38.1), (11.15, 39.5)).SetEnd(P(11.15, 38.5))
    seg('/+5V', F, (12.3, 39.75), (11.35, 39.75)).SetEnd(P(11.3, 39.75))
    track(p5, F, [(11.3, 39.75), (11.3, 42.6)], 0.25)
    track(chg, F, [(12.3, 39.25), (10.36, 39.25), (9.725, 39.885), (9.725, 40.79)], 0.15)
    via(chg, 9.725, 40.79, 0.45, 0.2)
    track(chg, In3, [(9.725, 40.79), (9.725, 28.075), (8.93, 27.28)], 0.15)
    for t in list(b.GetTracks()):          # TP11's stub on B
        if t.GetClass() == 'PCB_TRACK' and t.GetNetname() == '/USB_CHG_1A5' and t.GetLayer() == B:
            b.Delete(t)
    rpos, rangle, rback = (7.5, 26.5), 90, True
else:
    b.Delete(seg('/+5V', F, (15.55, 55.5), (15.55, 57.0)))
    b.Delete(seg('/+5V', F, (15.55, 56.5), (14.6, 56.5)))
    seg('/+5V', F, (15.55, 56.0), (14.6, 56.0)).SetWidth(MM(0.25))
    seg('/+5V', F, (14.4, 55.35), (14.4, 56.75)).SetEnd(P(14.4, 55.6))
    seg('/+5V', F, (15.55, 57.0), (14.6, 57.0)).SetEnd(P(14.1, 57.0))
    track(p5, F, [(14.1, 57.0), (14.1, 55.9)], 0.25)
    track(chg, F, [(15.55, 56.5), (14.85, 56.5)], 0.15)
    via(chg, 14.85, 56.5, 0.45, 0.2)
    track(chg, In2, [(14.85, 56.5), (14.85, 56.2093), (17.483, 53.5763), (19.0116, 53.5763), (23.0887, 57.6534),
                     (27.5522, 57.6534)], 0.15)
    via(chg, 27.5522, 57.6534, 0.6, 0.3)
    track(chg, F, [(27.5522, 57.6534), (27.5522, 55.2072), (31.7402, 51.0192), (32.7692, 51.0192)], 0.15)
    rpos, rangle, rback = (tx + 0.51, ty), 0, False
b.Delete(tp)

# R44, with the path of its symbol in the schematic and the fields of the netlist
sch = open('WPT-RX-NODE.kicad_sch').read()
i = sch.index('(property "Reference" "R44"'); j = sch.rindex('\t(symbol\n', 0, i)
uid = re.findall(r'\(uuid "([^"]+)"\)', sch[j:i])[-1]
r = pcbnew.FootprintLoad('/usr/share/kicad/footprints/Resistor_SMD.pretty', 'R_0402_1005Metric'); r.SetParent(b)
if rback:
    r.Flip(r.GetPosition(), pcbnew.FLIP_DIRECTION_TOP_BOTTOM)
r.SetPosition(P(*rpos)); r.SetOrientationDegrees(rangle)
r.SetFPID(pcbnew.LIB_ID('Resistor_SMD', 'R_0402_1005Metric'))
r.SetPath(pcbnew.KIID_PATH('/' + uid)); r.SetReference('R44')
net_txt = open('out/WPT-RX-NODE.net', encoding='utf-8').read()
m = re.search(r'\(comp\s+\(ref "R44"\)(.*?)\(libsource', net_txt, re.S)
r.SetValue(re.search(r'\(value "(.*?)"\)', m.group(1)).group(1))
r.Reference().SetVisible(False); r.Value().SetVisible(False)
for name, text in re.findall(r'\(name "(.*?)"\)\s*"(.*?)"\)', m.group(1)):
    if name in ('Footprint', 'Datasheet') and not r.HasField(name):
        continue
    new = not r.HasField(name); r.SetField(name, text)
    if new:
        next(x for x in r.GetFields() if x.GetName() == name).SetVisible(False)
b.Add(r)
pads = {p.GetNumber(): p for p in r.Pads()}
pads['1'].SetNet(chg); pads['2'].SetNet(gnd)
p1, p2 = [T(pads[k].GetPosition()) for k in '12']
if V == 'compact':
    track(chg, B, [(8.93, 27.28), (p1[0] + (27.28 - p1[1]), 27.28), p1], 0.15)
    track(gnd, B, [p2, (p2[0], 25.275), (7.355, 25.13)], 0.25)     # to the GND via already at (7.355, 25.13)
print('R44 pads', p1, p2)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(PATH, b)
