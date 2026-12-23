#!/usr/bin/env python3
"""Current monitor on the compact board (2026-12-23): INA3221 (U8, I2C 0x40), 20 mohm shunt R45 in the USB supply
and 10 mohm shunt R46 at the battery connector. Applied to the finished board in place; dev is left as it was.

  1. Nets: U5 pins 1, 2, 4 and the F loop that feeds them become +5V_USB; J4 pin 1 becomes BAT_PACK.
  2. R45 (F, 1206) replaces the 1 mm F strap south of U5: pad 1 (east, +5V) takes the In3 feed from the boost
     through two vias in the pad, pad 2 (west, +5V_USB) ends the F loop. EN of U5 joins pad 2.
     The In2 track that fed TP5 starts at the east-pad via now and is the Kelvin line of IN+1 (no current in it);
     IN-1 is an F track from the west pad straight south.
  3. R46 (F, 1206, vertical) east of J4: north pad BAT_PACK, strapped to J4 pin 1; south pad BAT, two vias to the
     In3 BAT trunk, which now ends there instead of at J4 (and the B track to TP4 with it).
     Kelvin lines: BAT from the south pad (IN+2), BAT_PACK from the north pad round the east of R46 (IN-2).
  4. U8 (F, VQFN-16) south of R46, its pad under the GND via of D4 that is already at (6.75, 52.38); C43 at VS.
     +3V3: the via under the new part moves north of it (VPU) and a second via feeds VS; TP8 on B keeps its track.
  5. SCL and SDA are left open here: tools/current_monitor_route.py routes them (Freerouting, everything else fixed).

Vias stay out of the band x 8.4 .. 11.0 south of y 45: B carries the VB rail (100 V net, 0.5 mm clearance) there.

Run inside hardware/kicad/WPT-RX-NODE after tools/build_sch.sh:  python3 tools/current_monitor.py
"""
import re

import pcbnew

PATH = 'boards/compact/WPT-RX-NODE-compact.kicad_pcb'
MM, T = pcbnew.FromMM, pcbnew.ToMM
b = pcbnew.LoadBoard(PATH)
P = lambda x, y: pcbnew.VECTOR2I(MM(x), MM(y))
F, In2, In3, B = (b.GetLayerID(n) for n in ('F.Cu', 'In2.Cu', 'In3.Cu', 'B.Cu'))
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
    raise SystemExit('missing via %s %s' % (net, (x, y)))


def track(net, layer, pts, w):
    for a, c in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b); t.SetStart(P(*a)); t.SetEnd(P(*c)); t.SetWidth(MM(w)); t.SetLayer(layer); t.SetNet(net)
        b.Add(t)


def via(net, x, y, d=0.5, drill=0.25):
    v = pcbnew.PCB_VIA(b); v.SetPosition(P(x, y)); v.SetWidth(MM(d)); v.SetDrill(MM(drill)); v.SetNet(net); b.Add(v)


SCH = open('WPT-RX-NODE.kicad_sch').read()
NET_TXT = open('out/WPT-RX-NODE.net', encoding='utf-8').read()


def add_part(ref, lib, name, pos, angle):
    """footprint `ref` from the KiCad library, with the path of its symbol and the fields of the netlist"""
    i = SCH.index('(property "Reference" "%s"' % ref); j = SCH.rindex('\t(symbol\n', 0, i)
    uid = re.findall(r'\(uuid "([^"]+)"\)', SCH[j:i])[-1]
    f = pcbnew.FootprintLoad('/usr/share/kicad/footprints/%s.pretty' % lib, name); f.SetParent(b)
    f.SetPosition(P(*pos)); f.SetOrientationDegrees(angle)
    f.SetFPID(pcbnew.LIB_ID(lib, name))
    f.SetPath(pcbnew.KIID_PATH('/' + uid)); f.SetReference(ref)
    m = re.search(r'\(comp\s+\(ref "%s"\)(.*?)\(libsource' % ref, NET_TXT, re.S)
    f.SetValue(re.search(r'\(value "(.*?)"\)', m.group(1)).group(1))
    f.Reference().SetVisible(False); f.Value().SetVisible(False)
    for fname, text in re.findall(r'\(name "(.*?)"\)\s*"(.*?)"\)', m.group(1)):
        if fname in ('Footprint', 'Datasheet') and not f.HasField(fname):
            continue
        new = not f.HasField(fname); f.SetField(fname, text)
        if new:
            next(x for x in f.GetFields() if x.GetName() == fname).SetVisible(False)
    b.Add(f)
    return f


def pads(f):
    return {p.GetNumber(): p for p in f.Pads()}


if nets.GetNetItem('/BAT_PACK') is not None:
    raise SystemExit('already applied')
N = {}
for n in ('/+5V_USB', '/BAT_PACK'):
    N[n] = pcbnew.NETINFO_ITEM(b, n); b.Add(N[n])
for n in ('/+5V', '/BAT', 'GND', '/+3V3', '/SDA', '/SCL'):
    N[n] = nets.GetNetItem(n)
usb, pack, p5, bat, gnd, v33 = (N[n] for n in ('/+5V_USB', '/BAT_PACK', '/+5V', '/BAT', 'GND', '/+3V3'))

# ---- 1. nets
for p in b.FindFootprintByReference('U5').Pads():
    if p.GetNumber() in ('1', '2', '4'):
        p.SetNet(usb)
for p in b.FindFootprintByReference('J4').Pads():
    if p.GetNumber() == '1':
        p.SetNet(pack)
# the F loop from U5 down to the strap (all of the +5V copper on F west of x 12.6 between y 37 and 43.1)
for t in b.GetTracks():
    if t.GetClass() == 'PCB_TRACK' and t.GetLayer() == F and t.GetNetname() == '/+5V':
        xs = [T(t.GetStart().x), T(t.GetEnd().x)]; ys = [T(t.GetStart().y), T(t.GetEnd().y)]
        if min(xs) > 7.0 and max(xs) < 12.6 and min(ys) > 37.0 and max(ys) < 43.1:
            t.SetNet(usb)

# TP4 (pack side) and TP5 (supply of U5), with their tracks
for ref, net in (('TP4', pack), ('TP5', usb)):
    for p in b.FindFootprintByReference(ref).Pads():
        p.SetNet(net)
    b.FindFootprintByReference(ref).SetValue(net.GetNetname()[1:])
# "+" and "-" of J4 from the east of the housing (R46 is there now) to the west
for d in b.GetDrawings():
    if d.GetClass() == 'PCB_TEXT' and d.GetLayerName() == 'F.Silkscreen' and d.GetText() in ('+', '-') \
            and near(d.GetPosition(), 8.89, 45.5 if d.GetText() == '+' else 47.5):
        d.SetPosition(P(2.3, T(d.GetPosition().y)))
for a, c in (((6.25, 45.5), (7.413, 46.663)), ((7.413, 46.663), (7.413, 47.857)), ((7.413, 47.857), (6.771, 48.5)),
             ((6.771, 48.5), (4.25, 48.5)), ((4.25, 48.5), (3.75, 49.0))):
    seg('/BAT', B, a, c).SetNet(pack)
seg('/+5V', B, (1.5, 48.75), (2.294, 49.544)).SetNet(usb)
via_at('/+5V', 2.294, 49.544).SetNet(usb)
b.Delete(seg('/+5V', In2, (2.294, 49.544), (3.25, 48.589)))
track(usb, In2, [(2.294, 49.544), (2.8, 49.544)], 0.25)                  # TP5 onto the IN-1 line below
for a, c in (((3.25, 48.589), (8.593, 48.589)), ((8.593, 48.589), (12.728, 44.455)), ((12.728, 44.455), (12.728, 42.956))):
    b.Delete(seg('/+5V', In2, a, c))

# ---- 2. R45 in place of the F strap south of U5
b.Delete(seg('/+5V', F, (10.4053, 42.9565), (12.7276, 42.9565)))
seg('/+5V_USB', F, (7.8196, 40.3708), (10.4053, 42.9565)).SetEnd(P(10.1975, 42.7487))
seg('/+5V_USB', F, (11.3, 39.75), (11.3, 42.6)).SetEnd(P(11.3, 41.6))
track(usb, F, [(11.3, 41.6), (10.7, 42.2)], 0.25)                       # EN of U5 to pad 2
b.Delete(via_at('/+5V', 12.7276, 42.9565))
b.Delete(seg('/+5V', In3, (14.1862, 41.9944), (13.2241, 42.9565)))
b.Delete(seg('/+5V', In3, (13.2241, 42.9565), (12.7276, 42.9565)))
track(p5, In3, [(14.1862, 41.9944), (13.45, 42.7306), (13.45, 43.2), (12.95, 43.2)], 1.0)
via(p5, 12.95, 43.2); via(p5, 13.45, 43.2)                              # in pad 1
r45 = add_part('R45', 'Resistor_SMD', 'R_1206_3216Metric', (11.66, 42.75), 180)
pd = pads(r45); pd['1'].SetNet(p5); pd['2'].SetNet(usb)
# IN+1: In2 from the via in pad 1, east of the Q1 gate via, to a via at the north-east corner of U8
track(p5, In2, [(12.95, 43.2), (12.95, 44.233), (10.5, 46.683), (10.5, 49.5), (8.45, 51.55), (8.35, 51.55)], 0.15)
via(p5, 8.35, 51.55, 0.45, 0.2)
track(p5, F, [(8.35, 51.55), (8.35, 52.625)], 0.15)
# IN-1: a via in pad 2 (inner half), In2 north-west between USB_FAULT and the Q1 gate track, down the west side past
# TP5 (now on this line), under U8 to a via at its south-east corner (the In2 south of U8 stays free for SCL and SDA)
via(usb, 10.25, 42.6, 0.5, 0.25)
track(usb, In2, [(10.25, 42.6), (9.45, 42.6), (2.8, 35.95), (2.8, 52.0), (7.45, 52.0), (7.9, 52.45), (7.9, 55.2),
                 (8.35, 55.65)], 0.15)
via(usb, 8.35, 55.65, 0.45, 0.2)
track(usb, F, [(8.35, 55.65), (8.95, 55.05), (8.95, 53.275), (8.6, 53.275)], 0.15)

# ---- 3. R46 east of J4 (clear of its housing), BAT trunk on In3 re-ended at R46
b.Delete(seg('/BAT', In3, (7.6, 45.5), (6.25, 45.5)))
b.Delete(seg('/BAT', In3, (11.6, 41.5), (7.6, 45.5)))
track(bat, In3, [(11.6, 41.5), (11.6, 42.3)], 1.8)
track(bat, In3, [(11.6, 42.3), (9.4, 44.5)], 0.6)                       # between the IN-1 via and the Q1 gate via
track(bat, In3, [(9.4, 44.5), (9.4, 48.85), (8.35, 49.9)], 1.8)
r46 = add_part('R46', 'Resistor_SMD', 'R_1206_3216Metric', (9.65, 46.8), -90)
pd = pads(r46); pd['1'].SetNet(pack); pd['2'].SetNet(bat)
track(pack, F, [(6.6, 45.35), (9.2, 45.35)], 1.0)                       # J4 pin 1 to pad 1 (under the housing)
track(bat, F, [(8.95, 48.6), (8.35, 49.2), (8.35, 49.9)], 0.5)          # pad 2 to its vias
via(bat, 8.35, 49.35); via(bat, 8.35, 49.9)

# ---- 4. U8 and C43
b.Delete(via_at('/+3V3', 5.086, 51.914))
b.Delete(seg('/+3V3', In3, (5.086, 49.786), (5.086, 51.914)))
b.Delete(seg('/+3V3', B, (3.5, 53.5), (5.086, 51.914)))
b.Delete(via_at('GND', 6.75, 52.38))
b.Delete(seg('GND', B, (6.75, 54.0), (6.75, 52.38)))
u8 = add_part('U8', 'Package_DFN_QFN', 'Texas_RGV0016A_VQFN-16-1EP_4x4mm_P0.65mm_EP2.1x2.1mm', (6.3, 53.6), 0)
c43 = add_part('C43', 'Capacitor_SMD', 'C_0402_1005Metric', (3.0, 55.65), -90)
nmap = {'12': p5, '11': usb, '15': pack, '14': bat, '1': gnd, '3': gnd, '5': gnd, '4': v33, '16': v33, '17': gnd,
        '6': N['/SCL'], '7': N['/SDA']}
for p in u8.Pads():
    if p.GetNumber() in nmap:
        p.SetNet(nmap[p.GetNumber()])
    elif p.GetNumber():                 # unused pins: the netlist's own unconnected-(...) net
        m = re.search(r'\(name "(unconnected-\(U8-[^"]*-Pad%s\))"' % p.GetNumber(), NET_TXT)
        nc = pcbnew.NETINFO_ITEM(b, m.group(1)); b.Add(nc); p.SetNet(nc)
pd = pads(c43); pd['1'].SetNet(v33); pd['2'].SetNet(gnd)
# exposed pad: two vias, also D4's GND pad on B under it (in place of D4's via at (6.75, 52.38))
via(gnd, 6.3, 53.1); via(gnd, 6.3, 54.1)
# +3V3: In3 to a via north of U8 (VPU); B to TP8 and to a second via west of U8 (VS, C43)
track(v33, In3, [(5.086, 49.786), (5.25, 49.95)], 0.15)
via(v33, 5.25, 49.95)
track(v33, F, [(5.25, 49.95), (5.25, 51.3)], 0.25)
track(v33, B, [(5.25, 49.95), (5.25, 51.4), (3.6, 53.05)], 0.15)
via(v33, 3.45, 52.6)
track(v33, B, [(3.45, 52.6), (3.75, 52.9)], 0.15)
track(v33, F, [(3.45, 52.6), (3.45, 54.575), (3.95, 54.575)], 0.25)
track(v33, F, [(3.45, 54.575), (3.0, 55.025), (3.0, 55.17)], 0.25)
# GND pins to the exposed pad; C43 to the GND via at (4.37, 55.75)
track(gnd, F, [(4.95, 52.625), (5.4, 52.625)], 0.2)
track(gnd, F, [(4.95, 53.925), (5.4, 53.925)], 0.2)
track(gnd, F, [(5.325, 54.95), (5.325, 54.5)], 0.2)
track(gnd, F, [(3.0, 56.13), (3.62, 56.13), (4.0, 55.75), (4.37, 55.75)], 0.25)
# battery Kelvin lines (0.15 mm, no current): pack side from pad 1 round the west of pad 2, BAT from pad 2's east corner
track(pack, F, [(9.65, 45.85), (7.75, 47.75), (7.75, 50.45), (5.975, 50.45), (5.975, 51.3)], 0.15)   # IN+2
track(bat, F, [(10.3, 48.75), (10.3, 50.8), (6.625, 50.8), (6.625, 51.3)], 0.15)                    # IN-2

for f in (r45, r46, u8, c43):
    print(f.GetReference(), [(p.GetNumber(), p.GetNetname(), tuple(round(v, 3) for v in T(p.GetPosition()))) for p in f.Pads()])
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(PATH, b)
