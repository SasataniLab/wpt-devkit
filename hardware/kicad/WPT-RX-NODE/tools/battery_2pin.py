#!/usr/bin/env python3
"""Battery connector for the packs that can be bought in Japan (2 wires, JST PHR-2 plug, no thermistor), applied to a
finished board in place:

  1. J4: JST B3B-PH-K (BAT+ / NTC / BAT-) -> B2B-PH-K (2 pins). The two pins take the places of the old pins 1 and 2,
     so the body stays where it was; which pin is BAT+ follows the pack (PLUS below). The TS track that ran to the old
     pin 2 is taken away up to where it leaves the rest of the TS net. "+" and "-" on the silkscreen at the pins.
  2. JP1 (TS to the fixed 10 k, R24): open -> bridged solder jumper, so that the default build charges with no
     thermistor (TS at 58.9 % of REGN, 25 degC). For a pack with a thermistor: cut JP1 and solder the thermistor
     wire to its pad 1 (TS); the thermistor goes from TS to BAT- as a 103AT with R22 / R23.

Run inside hardware/kicad/WPT-RX-NODE:  python3 tools/battery_2pin.py compact|dev
"""
import sys, pcbnew

V = sys.argv[1]
PATH = f'boards/{V}/WPT-RX-NODE-{V}.kicad_pcb'
PLUS = 1                       # J4 pin that carries BAT+ (the pack's red wire); the other pin is BAT- (GND)
H, TH = 0.8, 0.15
mm, MM = pcbnew.ToMM, pcbnew.FromMM
FPDIR = '/usr/share/kicad/footprints/'

b = pcbnew.LoadBoard(PATH)
net = {n: b.FindNet(n) for n in ('/BAT', 'GND', '/TS')}


def swap(ref, lib, name, pos, angle, nets):
    """put footprint lib:name in place of ref; nets: {pad number: NETINFO_ITEM}"""
    old = b.FindFootprintByReference(ref)
    new = pcbnew.FootprintLoad(FPDIR + lib + '.pretty', name)
    new.SetParent(b)
    if old.IsFlipped():
        new.Flip(new.GetPosition(), pcbnew.FLIP_DIRECTION_TOP_BOTTOM)
    new.SetPosition(pos)
    new.SetOrientationDegrees(angle)
    new.SetFPID(pcbnew.LIB_ID(lib, name))
    new.SetPath(old.GetPath())
    new.SetReference(ref)
    new.SetValue(old.GetValue())
    new.Reference().SetVisible(old.Reference().IsVisible())
    new.Reference().SetPosition(old.Reference().GetPosition())
    new.Reference().SetTextAngle(old.Reference().GetTextAngle())
    new.Value().SetVisible(False)
    for fld in old.GetFields():
        n = fld.GetName()
        if n in ('Reference', 'Value', 'Footprint'):
            continue
        new.SetField(n, fld.GetText())
        nf = next(x for x in new.GetFields() if x.GetName() == n)
        nf.SetLayer(fld.GetLayer()); nf.SetVisible(fld.IsVisible()); nf.SetPosition(fld.GetPosition())
        nf.SetMirrored(fld.IsMirrored())
    new.SetDNP(old.IsDNP()); new.SetExcludedFromBOM(old.IsExcludedFromBOM()); new.SetExcludedFromPosFiles(old.IsExcludedFromPosFiles())
    new.SetLocked(old.IsLocked())
    b.Add(new)
    for p in new.Pads():
        p.SetNet(nets[p.GetNumber()])
    b.Delete(old)
    return new


# ---- 1. J4
j4 = b.FindFootprintByReference('J4')
if j4.GetFPIDAsString().endswith('B3B-PH-K_1x03_P2.00mm_Vertical'):
    p1 = next(p for p in j4.Pads() if p.GetNumber() == '1').GetPosition()
    p2 = next(p for p in j4.Pads() if p.GetNumber() == '2').GetPosition()
    ang = j4.GetOrientationDegrees()
    if PLUS == 1:                              # pin 1 BAT+ where BAT was, pin 2 BAT- on the old NTC pin
        pos, a, nets = p1, ang, {'1': net['/BAT'], '2': net['GND']}
    else:                                      # pin 2 BAT+ where BAT was, pin 1 BAT- on the old NTC pin
        pos, a, nets = p2, ang + 180, {'1': net['GND'], '2': net['/BAT']}
    j4 = swap('J4', 'Connector_JST', 'JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical', pos, a, nets)
    print('J4 now B2B-PH-K, BAT+ on pin', PLUS)

# the TS stub that ran to the old pin 2: take away track ends that touch nothing, until none is left
def ends_touching(pt, item):
    n = 0
    for t in b.GetTracks():
        if t.m_Uuid.AsString() == item.m_Uuid.AsString() or t.GetNetCode() != net['/TS'].GetNetCode():
            continue
        if t.GetClass() == 'PCB_VIA':
            n += t.GetPosition() == pt
        else:
            n += t.GetStart() == pt or t.GetEnd() == pt or (t.HitTest(pt, 0))
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.GetNetCode() == net['/TS'].GetNetCode() and p.HitTest(pt):
                n += 1
    return n

removed = 0
while True:
    dead = []
    for t in b.GetTracks():
        if t.GetNetCode() != net['/TS'].GetNetCode():
            continue
        if t.GetClass() == 'PCB_VIA':
            if ends_touching(t.GetPosition(), t) < 2:
                dead.append(t)
        elif ends_touching(t.GetStart(), t) == 0 or ends_touching(t.GetEnd(), t) == 0:
            dead.append(t)
    if not dead:
        break
    for t in dead:
        b.Delete(t); removed += 1
print('TS stub: removed', removed, 'track pieces and vias')

# ---- 2. JP1 bridged
jp1 = b.FindFootprintByReference('JP1')
if 'Open' in jp1.GetFPIDAsString():
    nets = {p.GetNumber(): p.GetNet() for p in jp1.Pads()}
    swap('JP1', 'Jumper', 'SolderJumper-2_P1.3mm_Bridged_RoundedPad1.0x1.5mm', jp1.GetPosition(), jp1.GetOrientationDegrees(), nets)
    print('JP1 now bridged')

# ---- 3. "+" and "-" at the pins of J4, in place of the old "BAT+" (pin 1) and "BAT-" (pin 3) texts: the same distance
# from the row of pins, each in line with its own pin (two 4-letter texts do not fit at 2 mm)
j4 = b.FindFootprintByReference('J4')
silk = pcbnew.B_SilkS if j4.IsFlipped() else pcbnew.F_SilkS
old = [d for d in b.GetDrawings() if d.GetClass() == 'PCB_TEXT' and d.GetLayer() == silk and d.GetText() in ('BAT+', 'BAT-', '+', '-')
       and abs(d.GetPosition().x - j4.GetPosition().x) < MM(6) and abs(d.GetPosition().y - j4.GetPosition().y) < MM(6)]
if old:
    ref_pos = old[0].GetPosition()
    pads = list(j4.Pads())
    along_x = abs(pads[0].GetPosition().x - pads[1].GetPosition().x) > abs(pads[0].GetPosition().y - pads[1].GetPosition().y)
    for d in old:
        b.Remove(d)
    for pd in pads:
        t = pcbnew.PCB_TEXT(b)
        t.SetText('+' if pd.GetNetname() == '/BAT' else '-')
        t.SetLayer(silk)
        t.SetTextSize(pcbnew.VECTOR2I(MM(1.0), MM(1.0)))
        t.SetTextThickness(MM(0.2))
        t.SetMirrored(silk == pcbnew.B_SilkS)
        t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
        t.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
        q = pd.GetPosition()
        t.SetPosition(pcbnew.VECTOR2I(q.x, ref_pos.y) if along_x else pcbnew.VECTOR2I(ref_pos.x, q.y))
        b.Add(t)
        print('silk', t.GetText(), 'at', round(mm(t.GetPosition().x), 2), round(mm(t.GetPosition().y), 2), 'pin', pd.GetNumber())
# ---- 4. a via left with tracks on one layer only (dev: the TS branch to J4 left from it on B.Cu)
for t in list(b.GetTracks()):
    if t.GetClass() == 'PCB_VIA' and t.GetNetCode() == net['/TS'].GetNetCode():
        layers = {x.GetLayer() for x in b.GetTracks() if x.GetClass() != 'PCB_VIA' and x.GetNetCode() == t.GetNetCode()
                  and t.GetPosition() in (x.GetStart(), x.GetEnd())}
        pads = any(p.GetNetCode() == t.GetNetCode() and p.HitTest(t.GetPosition()) for f in b.GetFootprints() for p in f.Pads())
        if len(layers) == 1 and not pads:
            print('via on one layer only, taken away at', round(mm(t.GetPosition().x), 2), round(mm(t.GetPosition().y), 2)); b.Delete(t)

# ---- 5. value and fields of J4, J5 and JP1 as in the schematic (netlist out/WPT-RX-NODE.net, from tools/build_sch.sh)
import re
net_txt = open('out/WPT-RX-NODE.net', encoding='utf-8').read()
for ref in ('J4', 'J5', 'JP1'):
    m = re.search(r'\(comp\s+\(ref "%s"\)(.*?)\(libsource' % ref, net_txt, re.S)
    f = b.FindFootprintByReference(ref)
    f.SetValue(re.search(r'\(value "(.*?)"\)', m.group(1)).group(1))
    for name, text in re.findall(r'\(name "(.*?)"\)\s*"(.*?)"\)', m.group(1)):
        if name in ('Footprint', 'Datasheet') and not f.HasField(name):
            continue
        new = not f.HasField(name)
        f.SetField(name, text)
        if new:
            next(x for x in f.GetFields() if x.GetName() == name).SetVisible(False)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(PATH, b)
