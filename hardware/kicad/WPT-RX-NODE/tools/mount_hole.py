#!/usr/bin/env python3
"""M2 mounting hole of the compact board (2026-12-24), in place. Run inside hardware/kicad/WPT-RX-NODE:
    python3 tools/mount_hole.py

H1, KiCad MountingHole_2.2mm_M2 (2.2 mm NPTH, no copper), at (2.5, 60.5): 2.5 mm from the west and south edges.
Places looked at, with a hole that keeps all copper 0.3 mm from its edge on every layer (0.5 mm for HV nets):
  - bottom-left corner: fits with nothing moved. The nearest copper is 2.5 mm from the hole edge (D4's VB pad on
    B), the nearest courtyards 2.85 mm (F) and 1.6 mm (B) from the hole edge, so a 4 mm screw head or nut clears.
  - west edge below J5 (x 2, y 37-41): the free disc is 0.7 mm in radius where 1.4 mm is needed. D6 (B), the EN_G
    pads and track, the GND vias of J5, IN-1 on In2 and the VBUS_OUT trunk on In3 (x 3.1) sit there; it would take
    moving a part and a power trunk.
  - beside the "USB" silk (x ~17, y 10.5): under the XIAO, which is soldered flat over the whole width of the board
    from y 0 to 21 (its courtyard is x -0.5..21.5). No hole just outside it fits either: at most 0.6 mm free.
"""
import os
import sys

sys.path.insert(0, 'tools')
import pcbnew  # noqa: E402

STOCK = '/usr/share/kicad/footprints'
path = 'boards/compact/WPT-RX-NODE-compact.kicad_pcb'
b = pcbnew.LoadBoard(path)
assert not b.FindFootprintByReference('H1'), 'H1 already placed'
fp = pcbnew.FootprintLoad(os.path.join(STOCK, 'MountingHole.pretty'), 'MountingHole_2.2mm_M2')
fp.SetReference('H1')
fp.SetValue('M2')
fp.SetAttributes(pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
fp.Reference().SetVisible(False)
fp.Value().SetVisible(False)
b.Add(fp)
fp.SetPosition(pcbnew.VECTOR2I(int(2.5e6), int(60.5e6)))
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(path, b)
print('H1 at', pcbnew.ToMM(fp.GetPosition()))
