#!/usr/bin/env python3
"""PNG of each block of the schematic (A1 page), readable on a screen. usage: crop_blocks.py SCHEMATIC.pdf OUTDIR"""
import subprocess
import sys

pdf, outdir = sys.argv[1:3]
DPI = 150
MM = DPI / 25.4
# block: (x0, y0, x1, y1) in mm on the sheet, as placed by gen_sch.py
BLOCKS = {'1_coils': (10, 10, 205, 236), '2_switch': (200, 10, 395, 236), '3_vrect': (390, 10, 588, 236),
          '4_charger': (10, 232, 298, 590), '5_boost_usbc': (290, 232, 588, 590), '6_xiao': (580, 10, 835, 236),
          '7_testpoints': (580, 232, 835, 590)}
for name, (x0, y0, x1, y1) in BLOCKS.items():
    subprocess.run(['pdftoppm', '-png', '-singlefile', '-r', str(DPI), '-x', str(int(x0 * MM)), '-y', str(int(y0 * MM)),
                    '-W', str(int((x1 - x0) * MM)), '-H', str(int((y1 - y0) * MM)), pdf, '%s/schematic_block%s' % (outdir, name)], check=True)
    print('written', '%s/schematic_block%s.png' % (outdir, name))
