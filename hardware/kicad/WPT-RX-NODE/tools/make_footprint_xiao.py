#!/usr/bin/env python3
"""Footprint for soldering a Seeed XIAO nRF52840 (or Sense) flat onto this board: writes
lib/footprints/WPT_RX.pretty/XIAO_nRF52840_SMD.kicad_mod (run inside hardware/kicad/WPT-RX-NODE).

Source of the dimensions: Seeed's KiCad project of the module, "Seeed Studio XIAO nRF52840 V1.1" (schematic and
board dated 2025-12-19, zip of 2026-01-05,
https://files.seeedstudio.com/wiki/XIAO-BLE/Seeed-Studio-XIAO-nRF52840V1.1-KiCad-Project-260105.zip, licence of the
design: CC BY-SA 4.0 as marked on its board). Read from that board file, relative to the module footprint U4
(Seeed_Studio_XIAO_Series:XIAO-Add-On), seen from the component side of the module:

  board outline           x -10.4775 .. +10.4775, y -8.89 .. +8.89 (20.955 x 17.78 mm)
  USB-C receptacle        at the +x end; chip antenna ANT1 at (-9.41, -1.80), i.e. the -x end
  castellated contacts    pins 1..7 along y = -8.89 at x = +7.62 .. -7.62 (pin 1 at the USB end),
                          pins 8..14 along y = +8.89 at x = -7.62 .. +7.62; pitch 2.54
                          (12 = 3V3 out, 13 = GND, 14 = VBUS = USB 5 V)
  back side pads          BAT0 (battery +) at (+0.318, -4.445), GND0 (battery -) at (+2.223, -4.445),
                          both 1.016 x 2.032 (long side along y)
                          NFC1 / NFC2 at (-9.208, +5.715) / (-9.208, +3.810), 2.032 x 1.016
                          TP1..TP3, TP5 (SWD, reset) at x +6.03 / +8.57, y -1.27 / +1.27, 1.143 square

The module lies component side up on this board, so the coordinates above are those of this footprint.

Lands: 14 lands 1.5 x 2.4 mm at the castellations (1.2 mm under the module, 1.2 mm outside it for the fillet), and
two lands 1.0 x 2.0 mm under BAT0 and GND0 (soldered by reflow with the module; check the joint by the battery
voltage). Rule areas keep copper away from the other bare pads on the back of the module (NFC, SWD, reset) and
from the antenna end: no copper of this board at x < -8.4 on any layer. The antenna end should overhang the
edge of the board (place the module so that the board edge is at x = -8.6 or further in).
"""
import os

NAME = 'XIAO_nRF52840_SMD'
L, W = 20.955, 17.78
X = [7.62, 5.08, 2.54, 0.0, -2.54, -5.08, -7.62]
PAD_W, PAD_L = 1.5, 2.4
PAD_Y = W / 2                                       # 8.89: centred on the edge, 1.2 under the module and 1.2 outside
ANT_X = -8.4
out = []


def f(v):
    return ('%.4f' % v).rstrip('0').rstrip('.') if abs(v) > 1e-9 else '0'


def prop(name, value, at, layer, hide=False, size=1.0):
    out.append('\t(property "%s" "%s"\n\t\t(at %s %s 0)\n\t\t(layer "%s")%s\n\t\t(effects\n\t\t\t(font\n\t\t\t\t(size %s %s)\n\t\t\t\t(thickness 0.15)\n\t\t\t)\n\t\t)\n\t)'
               % (name, value, f(at[0]), f(at[1]), layer, '\n\t\t(hide yes)' if hide else '', f(size), f(size)))


def line(a, b, layer, w):
    out.append('\t(fp_line\n\t\t(start %s %s)\n\t\t(end %s %s)\n\t\t(stroke\n\t\t\t(width %s)\n\t\t\t(type solid)\n\t\t)\n\t\t(layer "%s")\n\t)'
               % (f(a[0]), f(a[1]), f(b[0]), f(b[1]), f(w), layer))


def rect(a, b, layer, w):
    out.append('\t(fp_rect\n\t\t(start %s %s)\n\t\t(end %s %s)\n\t\t(stroke\n\t\t\t(width %s)\n\t\t\t(type solid)\n\t\t)\n\t\t(fill no)\n\t\t(layer "%s")\n\t)'
               % (f(a[0]), f(a[1]), f(b[0]), f(b[1]), f(w), layer))


def text(s, at, layer, size=1.0, thick=0.15):
    out.append('\t(fp_text user "%s"\n\t\t(at %s %s 0)\n\t\t(layer "%s")\n\t\t(effects\n\t\t\t(font\n\t\t\t\t(size %s %s)\n\t\t\t\t(thickness %s)\n\t\t\t)\n\t\t)\n\t)'
               % (s, f(at[0]), f(at[1]), layer, f(size), f(size), f(thick)))


def pad(num, at, size, paste=True):
    layers = '"F.Cu" "F.Mask"' + (' "F.Paste"' if paste else '')
    out.append('\t(pad "%s" smd roundrect\n\t\t(at %s %s)\n\t\t(size %s %s)\n\t\t(layers %s)\n\t\t(roundrect_rratio 0.15)\n\t)'
               % (num, f(at[0]), f(at[1]), f(size[0]), f(size[1]), layers))


def keepout(pts, name, layers='"F.Cu" "In1.Cu" "In2.Cu" "In3.Cu" "In4.Cu" "B.Cu"'):
    poly = ' '.join('(xy %s %s)' % (f(x), f(y)) for x, y in pts)
    out.append('\t(zone\n\t\t(net 0)\n\t\t(net_name "")\n\t\t(layers %s)\n\t\t(name "%s")\n\t\t(hatch edge 0.5)\n'
               '\t\t(connect_pads\n\t\t\t(clearance 0)\n\t\t)\n\t\t(min_thickness 0.25)\n\t\t(filled_areas_thickness no)\n'
               '\t\t(keepout\n\t\t\t(tracks not_allowed)\n\t\t\t(vias not_allowed)\n\t\t\t(pads not_allowed)\n\t\t\t(copperpour not_allowed)\n'
               '\t\t\t(footprints allowed)\n\t\t)\n\t\t(placement\n\t\t\t(enabled no)\n\t\t\t(sheetname "")\n\t\t)\n'
               '\t\t(fill\n\t\t\t(thermal_gap 0.5)\n\t\t\t(thermal_bridge_width 0.5)\n\t\t)\n\t\t(polygon\n\t\t\t(pts\n\t\t\t\t%s\n\t\t\t)\n\t\t)\n\t)'
               % (layers, name, poly))


def build(name, bathole):
    out.clear()
    out.append('(footprint "%s"\n\t(version 20260206)\n\t(generator "pcbnew")\n\t(generator_version "10.0")\n\t(layer "F.Cu")' % name)
    out.append('\t(descr "Seeed Studio XIAO nRF52840 / nRF52840 Sense soldered flat on the board (castellated contacts and the battery pads on its back). '
               'Dimensions from Seeed\'s KiCad project V1.1 (CC BY-SA 4.0). Origin: centre of the module; USB at +x, antenna at -x. '
               'Let the antenna end overhang the board edge")')
    out.append('\t(tags "XIAO nRF52840 Seeed castellated")')
    prop('Reference', 'REF**', (0, -W / 2 - 2.0), 'F.SilkS')
    prop('Value', name, (0, 0), 'F.Fab')
    prop('Datasheet', 'https://wiki.seeedstudio.com/XIAO_BLE/', (0, 0), 'F.Fab', hide=True, size=1.27)
    prop('Description', 'Seeed XIAO nRF52840, surface mount', (0, 0), 'F.Fab', hide=True, size=1.27)
    out.append('\t(attr smd)\n\t(duplicate_pad_numbers_are_jumpers no)')

    rect((-L / 2, -W / 2), (L / 2, W / 2), 'F.Fab', 0.1)
    text('USB', (L / 2 - 2.0, 0), 'F.Fab', 0.8, 0.12)
    text('ANT', (-L / 2 + 1.5, 0), 'F.Fab', 0.8, 0.12)
    text('${REFERENCE}', (0, 1.5), 'F.Fab')
    # silkscreen: the two short ends of the module (the long sides carry the lands), and pin 1
    for x in (-L / 2 - 0.15, L / 2 + 0.15):
        line((x, -W / 2 + 2.0), (x, W / 2 - 2.0), 'F.SilkS', 0.12)
    text('USB', (L / 2 - 1.6, 0), 'F.SilkS', 0.8, 0.12)
    text('1', (X[0] + 1.9, -W / 2 - 0.2), 'F.SilkS', 0.8, 0.12)
    rect((-L / 2 - 0.5, -W / 2 - 1.5), (L / 2 + 0.5, W / 2 + 1.5), 'F.CrtYd', 0.05)

    for k, x in enumerate(X):
        pad(str(k + 1), (x, -PAD_Y), (PAD_W, PAD_L))
    for k, x in enumerate(reversed(X)):
        pad(str(k + 8), (x, PAD_Y), (PAD_W, PAD_L))
    if bathole:
        # BAT0 as a plated hole (0.9 mm, 0.405 mm north of the land centre so that the F ring stays >= 0.1 mm): the
        # module's battery pad is soldered from the back of this board through the hole. F land 1.2 x 2.0 under BAT0;
        # B: a bare 1.7 mm ring round the hole (0.4 mm wide) for the iron
        out.append('\t(pad "15" thru_hole roundrect\n\t\t(at 0.3175 -4.85)\n\t\t(size 1.2 2)\n\t\t(drill 0.9\n\t\t\t(offset 0 0.405)\n\t\t)\n'
                   '\t\t(layers "*.Cu" "*.Mask")\n\t\t(remove_unused_layers yes)\n\t\t(keep_end_layers yes)\n\t\t(zone_layer_connections)\n'
                   '\t\t(roundrect_rratio 0.15)\n\t\t(padstack\n\t\t\t(mode front_inner_back)\n\t\t\t(layer "Inner"\n\t\t\t\t(shape circle)\n'
                   '\t\t\t\t(size 1.2 1.2)\n\t\t\t)\n\t\t\t(layer "B.Cu"\n\t\t\t\t(shape circle)\n\t\t\t\t(size 1.7 1.7)\n\t\t\t)\n\t\t)\n\t)')
    else:
        pad('15', (0.3175, -4.445), (1.0, 2.0))               # BAT0: battery +
    pad('16', (2.2225, -4.445), (1.0, 2.0))                   # GND0: battery -

    # rule areas: the antenna end (all layers), the SWD / reset pads (F.Cu only: they touch only the top copper; parts
    # on B and the inner planes may lie under them); the NFC pads are inside the antenna area
    keepout([(ANT_X, -W / 2 - 1.2), (-L / 2 - 1.0, -W / 2 - 1.2), (-L / 2 - 1.0, W / 2 + 1.2), (ANT_X, W / 2 + 1.2)], 'XIAO antenna')
    keepout([(5.3, -2.0), (9.3, -2.0), (9.3, 2.0), (5.3, 2.0)], 'XIAO SWD pads', layers='"F.Cu"')
    out.append('\t(embedded_fonts no)\n)\n')

    path = os.path.join('lib', 'footprints', 'WPT_RX.pretty', name + '.kicad_mod')
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(out))
    print('written', path)


build(NAME, False)
# compact: BAT0 through a plated hole (soldered from the back)
build(NAME + '_BATHOLE', True)

