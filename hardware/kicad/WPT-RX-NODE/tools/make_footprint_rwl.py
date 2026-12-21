#!/usr/bin/env python3
"""Land pattern of TI RWL0009A (VQFN-HR 9 pins, 2.5 x 2.5, 1 mm max), the package of U4 TPS61235P: writes
lib/footprints/WPT_RX.pretty/Texas_RWL0009A_VQFN-9_2.5x2.5mm.kicad_mod (run inside hardware/kicad/WPT-RX-NODE).

Numbers from "EXAMPLE BOARD LAYOUT RWL0009A" (4221609/A 08/2014, page 36 of SLVSCK4A), top view, y downwards,
origin at the package centre:
  pin 1 (PGND)  1.10 x 0.30, x -1.45 .. -0.35, centre y -0.77
  pin 9 (VOUT)  1.45 x 0.30, x  0.00 .. +1.45, centre y -0.77
  pin 2 (SW)    2.90 x 0.30, x -1.45 .. +1.45, centre y -0.17, with a tongue 0.975 wide down to y +0.15
  pin 3 (VIN), pin 8 (INACT)  0.60 x 0.25 at x -1.15 / +1.15, y +0.475
  pins 4-7 (CC, AGND, FB, EN)  0.25 x 0.60 at x -0.75, -0.25, +0.25, +0.75, y +1.15
Pins 1, 2 and 9 are solder-mask defined in TI's example (metal 0.07 mm larger all round under the mask); here the
copper is the mask opening itself, so that the gaps between them (0.30 / 0.35 mm) stay above the board's clearance.
"""
import os

OUT = 'lib/footprints/WPT_RX.pretty/Texas_RWL0009A_VQFN-9_2.5x2.5mm.kicad_mod'


def rect(name, x0, y0, x1, y1):
    return (f'  (pad "{name}" smd rect (at {(x0 + x1) / 2:.4f} {(y0 + y1) / 2:.4f}) (size {x1 - x0:.4f} {y1 - y0:.4f}) '
            '(layers "F.Cu" "F.Mask" "F.Paste"))\n')


def ctr(name, x, y, w, h):
    return rect(name, x - w / 2, y - h / 2, x + w / 2, y + h / 2)


s = ['(footprint "Texas_RWL0009A_VQFN-9_2.5x2.5mm" (version 20240108) (generator "make_footprint_rwl")\n',
     '  (layer "F.Cu")\n',
     '  (descr "TI RWL0009A VQFN-HR 9 pins 2.5x2.5 mm (TPS61235P), land pattern of SLVSCK4A page 36")\n',
     '  (tags "VQFN-HR RWL TPS61235P")\n',
     '  (attr smd)\n',
     '  (property "Reference" "REF**" (at 0 -2.1 0) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.12))))\n',
     '  (property "Value" "U" (at 0 2.2 0) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))\n',
     '  (fp_rect (start -1.25 -1.25) (end 1.25 1.25) (stroke (width 0.1) (type solid)) (fill none) (layer "F.Fab"))\n',
     '  (fp_rect (start -1.75 -1.5) (end 1.75 1.75) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))\n',
     '  (fp_line (start -1.35 1.35) (end -1.0 1.35) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))\n',
     '  (fp_line (start 1.35 1.35) (end 1.0 1.35) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))\n',
     '  (fp_circle (center -1.65 -1.25) (end -1.55 -1.25) (stroke (width 0.2) (type solid)) (fill yes) (layer "F.SilkS"))\n']
s.append(rect('1', -1.45, -0.92, -0.35, -0.62))
s.append(rect('9', 0.0, -0.92, 1.45, -0.62))
# pin 2: the bar plus the tongue as one custom pad
s.append('  (pad "2" smd custom (at 0 -0.17) (size 2.9 0.3) (layers "F.Cu" "F.Mask" "F.Paste")\n'
         '    (options (clearance outline) (anchor rect)) (primitives (gr_rect (start -0.4875 0) (end 0.4875 0.32) (width 0) (fill yes))))\n')
s.append(ctr('3', -1.15, 0.475, 0.6, 0.25))
s.append(ctr('8', 1.15, 0.475, 0.6, 0.25))
for i, x in enumerate((-0.75, -0.25, 0.25, 0.75)):
    s.append(ctr(str(4 + i), x, 1.15, 0.25, 0.6))
s.append(')\n')
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w').write(''.join(s))
print('wrote', OUT)
