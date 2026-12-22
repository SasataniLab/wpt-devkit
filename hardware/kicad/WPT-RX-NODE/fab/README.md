# WPT-RX-NODE fabrication files (not yet reviewed, nothing ordered)

Written by `sh tools/fab_outputs.sh` (run in `hardware/kicad/WPT-RX-NODE`) from `boards/<variant>/WPT-RX-NODE-<variant>.kicad_pcb`.
**The .kicad_pcb files are the source of truth.** Some hand fixes were made after the scripts ran (listed at
the end), so running `make_board.py` again would not give the same board.

| Per variant (`compact/`, `dev/`) | |
|---|---|
| `gerber/` | Gerber X2 for every copper layer, F/B mask, F/B paste, F/B silk and Edge.Cuts; Excellon drill files with plated and non-plated holes apart (`-PTH.drl`, `-NPTH.drl`, slots as G85); drill maps; `.gbrjob` |
| `<v>-pos.csv` | pick and place, both sides, mm, KiCad origin (so y is negative). Only the parts the BOM fits: no DNP parts, no test pads, no coil-wire pads J1–J3 |
| `<v>-bom.csv` | the BOM. Every fitted part has a manufacturer part number; `Fitted` = no marks the DNP parts |
| `gerber_check.txt`, `check/` | the Gerbers read back by `tools/gerber_check.py` and compared with the board, with a picture of each layer |

## Boards

| | compact | dev |
|---|---|---|
| Size | 21.0 × 63.0 mm (21.05 × 63.05 over the edge line) | 45.0 × 68.0 mm, 4 × M2 holes |
| Layers | 6 | 4 |
| Stack-up | F signal + parts / In1 GND / In2 signal / In3 power / In4 GND / B signal + parts | F signal + parts / In1 GND / In2 power + signal / B signal |
| Copper | outer 1 oz finished; **inner 1 oz (35 µm) required** (BAT and SYS run on In3; with 0.5 oz they are 23.7 and 15.5 mΩ, over the 15 mΩ target) | outer 1 oz; inner 0.5 or 1 oz (BAT and SYS stay under 15 mΩ with either) |
| Thickness | 1.6 mm | 1.6 mm |
| Min track / space | 0.15 / 0.15 mm | 0.15 / 0.15 mm |
| Vias (pad / drill) | 0.5 / 0.25 mm (162), 0.45 / 0.2 mm (22), 0.6 / 0.3 mm (2) | 0.6 / 0.3 mm (201), 0.45 / 0.2 mm (28) |
| Min drill | 0.2 mm (via); annular ring 0.125 mm | 0.2 mm (via); annular ring 0.125 mm |
| Other holes | J5 shell 0.6 × 1.4 / 0.6 × 1.7 mm slots (plated), J4 and coil pads 0.75 / 1.0 mm, J5 pegs 0.65 mm (NPTH) | the same, plus the test-point holes 1.0 mm and 4 × 2.2 mm NPTH mounting holes |
| Vias | all tented on both sides, so also the ones under the XIAO (its underside has bare pads). Checked in the mask Gerbers: 0 openings at vias | the same |
| Assembly | **double-sided**: 25 parts on top, 85 on the bottom, among them the charger U2 (QFN, 0.4 mm pitch), L1 and Q1 | one side: 124 parts on top |
| Through-hole parts | J4 (JST PH), the shell legs of J5 (USB-C) | J4, J5 legs, test points TP1–TP14 |

Surface finish: ENIG is suggested, for the flat pads of U2 (QFN, 0.4 mm pitch) and of the XIAO module.
No impedance control is needed.

The board rules are min clearance 0.15 mm, 0.5 mm from the 100 V nets (HV, HVSIG) to everything else, and
0.3 mm from copper to the board edge. The fab's limits must be at or below these. I have not checked them against
PCBWay's current capability page.

## DNP parts (both variants)

| Ref | Part | Why not fitted |
|---|---|---|
| C1, C2, C3 | 0603 capacitor, no value | land only: a capacitor across each coil (COILX/Y/Z A–B), if the coil needs one on the board |
| C11, R15 | 2.2 µF 50 V, 2 Ω (part numbers in the BOM) | the charger's input RC, recommended only for inputs above 15 V (parts.md) |
| D9 | SOD-123F, no part | land only, between SYS and XIAO_BAT (the XIAO is fed by U7) |
| JP1, JP2 | solder jumpers (TS 10k, CHARGE) | no part; open as made. JP1 puts 10 kΩ on TS, JP2 enables charging without the XIAO (parts.md) |

## Check of the files (`gerber_check.txt`)

- Each copper layer is drawn from its Gerber at 10 µm per pixel and compared with the same layer drawn from the
  board (pads, tracks, vias, filled zones). Where they differ, the difference is only pixels along the edges.
  No difference is wider than 40 µm on any layer of either board.
- Drill: 201 holes in the files and 201 on the compact board, 262 and 262 on dev. Every hole of the board is in the
  files, at the same place and size.
- DRC of both boards, all severities, with schematic parity: 0 violations, 0 unconnected, 0 parity issues
  (`out/drc_<v>.rpt`).

## Hand fixes not reproduced by the scripts

compact (also in `boards/compact/result.json`, `hand_edits`, and `docs/rx-node/layout_compact.md`):

- U4 pin 6 (+5V): a short F stub to a via at (15.41, 33.95), then In3 to the +5V trunk. A GND via of Q3 was there
  before; the router then reconnected Q3 pin 2.
- TP2 (VRECT) moved to F (20.1, 28.0). TP11 (SPARE_D10) moved to B (7.75, 26.1).
- SPARE_D10 and the open nets routed again with `tools/add_route.py`, all other copper held.
- Trunk ends that went past their last via trimmed (BAT on B, USB_FAULT on F). Stray vias removed (VRECT at
  (19.3, 7.3) and (14.4, 11.8), SDRV at (9.6, 7.26)).
- R38 (USB_DP–USB_DM short of the USB-C output) moved to F (9.0, 28.5), turned 90°, with straight DP/DM leads
  from J5. The SYS trunk runs 0.9 mm on F into L2 pin 1.
- TS from R23 drawn again at 0.15 mm.
- Board title on B.Silkscreen moved 1.3 mm north, off C24.

dev (also in `boards/dev/result.json`, `hand_edits`, and `docs/rx-node/layout_dev.md`):

- J5: the CC1 escape from pad A5 drawn again at 0.15 mm. The router had necked it to 0.11 mm.
- J5: one VBUS_OUT track on In2 narrowed from 1.0 to 0.98 mm. It was 0.19 mm from the NPTH peg.
