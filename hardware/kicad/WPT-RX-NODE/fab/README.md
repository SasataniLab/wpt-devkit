# WPT-RX-NODE fabrication files (not yet reviewed, nothing ordered or uploaded)

Audit against the manufacturers' drawings: `docs/rx-node/preorder_audit.md`. First power-on: `docs/rx-node/bringup.md`.

Prepared for JLCPCB (boards and assembly) with its default 0.5 oz inner copper.

Written by `sh tools/fab_outputs.sh` (run in `hardware/kicad/WPT-RX-NODE`) from `boards/<variant>/WPT-RX-NODE-<variant>.kicad_pcb`.
**The .kicad_pcb files are the source of truth.** Some hand fixes were made after the scripts ran (listed at
the end), so running `make_board.py` again would not give the same board.

| Per variant (`compact/`, `dev/`) | |
|---|---|
| `gerber/` | Gerber X2 for every copper layer, F/B mask, F/B paste, F/B silk and Edge.Cuts; Excellon drill files with plated and non-plated holes apart (`-PTH.drl`, `-NPTH.drl`, slots as G85); drill maps; `.gbrjob` |
| `<v>-pos.csv` | pick and place, both sides, mm, KiCad origin (so y is negative). Only the parts the BOM fits: no DNP parts, no test pads, no coil-wire pads J1–J3 |
| `<v>-bom.csv` | the BOM. Every fitted part has a manufacturer part number; `Fitted` = no marks the DNP parts. Columns `LCSC`, `JLCPCB part`, `JLCPCB class`, `JLCPCB note` give the part JLCPCB would place (`tools/lcsc.py`; a JLCPCB Basic part for resistors and capacitors where value, package, tolerance, voltage and dielectric match or are better) |
| `<v>-jlc-bom.csv`, `<v>-jlc-cpl.csv` | the same in JLCPCB's assembly format (Comment, Designator, Footprint, LCSC Part #; Designator, Mid X, Mid Y, Layer, Rotation), only the parts JLCPCB places: not the XIAO (by hand) and not the dev board's test points. **Check the rotations in JLCPCB's placement preview before ordering**: their library origin differs from KiCad's for some packages |
| `gerber_check.txt`, `check/` | the Gerbers read back by `tools/gerber_check.py` and compared with the board, with a picture of each layer |

## Boards

| | compact | dev |
|---|---|---|
| Size | 21.0 × 63.0 mm (21.05 × 63.05 over the edge line) | 45.0 × 68.0 mm, 4 × M2 holes |
| Layers | 6 | 4 |
| Stack-up | F signal + parts / In1 GND / In2 signal / In3 power / In4 GND / B signal + parts | F signal + parts / In1 GND / In2 power + signal / B signal |
| Copper | outer 1 oz; inner 0.5 oz (JLCPCB's default) is enough: BAT copper 16.8 mΩ (U2 to J4, plus the 10 mΩ shunt R46), SYS 13.6 mΩ | outer 1 oz; inner 0.5 oz: BAT 12.6 mΩ, SYS 8.8 mΩ (the same with 1 oz: their current runs on F and B) |
| Temperature rise at 2.5 A | ≤ 14.5 °C on every track of BAT and SYS that is 1 mm or longer (see below) | ≤ 9.4 °C |
| Thickness | 1.6 mm | 1.6 mm |
| Min track / space | 0.15 / 0.15 mm | 0.15 / 0.15 mm |
| Vias (pad / drill) | 0.5 / 0.25 mm (146), 0.45 / 0.2 mm (54), 0.6 / 0.3 mm (4) | 0.6 / 0.3 mm (201), 0.45 / 0.2 mm (28) |
| Min drill | 0.2 mm (via); annular ring 0.125 mm | 0.2 mm (via); annular ring 0.125 mm |
| Other holes | J5 shell 0.6 × 1.4 / 0.6 × 1.7 mm slots (plated), J4 and coil pads 0.75 / 1.0 mm, J5 pegs 0.65 mm (NPTH), one M2 mounting hole H1 2.2 mm (NPTH) at (2.5, 60.5), the XIAO's battery + hole 0.9 mm (plated, a component hole: **keep it open, never filled or capped**) at (10.82, 5.65) | the same, plus the test-point holes 1.0 mm and 4 × 2.2 mm NPTH mounting holes |
| Vias | all tented on both sides, so also the ones under the XIAO (its underside has bare pads). Checked in the mask Gerbers: 0 openings at vias | the same |
| Assembly | **double-sided**: 31 parts on top, 84 on the bottom, among them the charger U2 (QFN, 0.4 mm pitch), L1 and Q1 | one side: 124 parts on top |
| Through-hole parts | J4 (JST PH), the shell legs of J5 (USB-C); the XIAO (U6) by hand, its battery + pad through the 0.9 mm hole from the back | J4, J5 legs, test points TP1–TP14 |

Surface finish: ENIG is suggested, for the flat pads of U2 (QFN, 0.4 mm pitch) and of the XIAO module.
No impedance control is needed. JLCPCB fills and caps vias by default on 6 layers. The 0.9 mm hole of the XIAO's battery + pad is a plated component hole in the drill file, not a via: it must come back open (say so in the order notes if the fab asks). The compact board has 16 vias
inside surface-mount pads, which need that filling and capping: J5's A9/B4 VBUS pad (7.0 / 7.47, 31.4); R45 pad 1
(12.95 / 13.45, 43.2) and pad 2 (10.25, 42.6); U8's exposed pad, which is also D4's GND pad on B (6.3, 53.1 / 54.1);
Q1's drain (16.9 / 17.6, 37.15); D7, C8 and C42 on VRECT; D12 on COILX_B; and R1–R3 / D13, D23, D33 on ACX, ACY,
ACZ (14.25, 45.04 / 51.54 / 58.04). Another fab must be asked for filled and capped vias (POFV / VIPPO).

### BAT and SYS with 0.5 oz inner copper

Solved by `python3 tools/copper_res.py <board> --inner 0.0175` on a 0.05 mm grid of the copper as drawn, pours
included. On the compact board the BAT and SYS trunks run on In3, so they got copper pours along them
(`tools/power_pours.py compact`: a 6 mm band for BAT, 3.2 mm for SYS, which fill only the free room) and wider
tracks on B at U2's SYS pin. Before that, BAT was 24.2 mΩ and SYS 16.0 mΩ with 0.5 oz inner copper. Since the current monitor (2026-12-23) the
BAT figure is the copper from U2 to R46 (18.0 mΩ) plus R46 to J4 (0.8 mΩ); R46 itself adds 10 mΩ.

Temperature rise: IPC-2221, I = k · ΔT^0.44 · A^0.725 (A in mil²), with k = 0.048 on every layer, for the current
the solution puts through each track. IPC-2221's inner-layer k = 0.024 is much more pessimistic. IPC-2152 found that
inner tracks run no hotter than outer ones. With k = 0.024, the hottest inner track of the compact board, the
1.8 mm SYS trunk on In3 at 2.4 A, would be 58 °C. Pours round a track are not counted as extra width, so the
figures are on the safe side. Pin escapes shorter than 1 mm (U2 pin 25: 0.2 mm wide for 0.35 mm, then 0.4 mm for
0.85 mm) are not rated by the formula. They are as wide as the pin and its neighbours allow.

### Against JLCPCB's published multilayer capabilities (jlcpcb.com/capabilities/pcb-capabilities, read 2026-12-22)

| Item | JLCPCB | These boards | |
|---|---|---|---|
| Track / space | 0.09 / 0.09 mm (1 oz) | 0.15 / 0.15 mm | standard |
| Via | min 0.15 mm drill / 0.25 mm pad; vias of 0.2 or 0.25 mm drill with a pad under 0.45 mm cost more | 0.45 / 0.2, 0.5 / 0.25, 0.6 / 0.3 mm | standard, the 0.45 / 0.2 ones just at the limit |
| Via hole to copper, inner | 0.2 mm | 0.2 mm (board rule) | standard |
| Component hole to copper, inner | 0.3 mm | checked with a 0.3 mm rule: 0 left on both boards after one via of the compact board was moved | standard |
| NPTH hole to copper | 0.2 mm | J5's peg holes are 0.194 mm from J5's own GND pads, in GCT's recommended layout (same net) | ask JLCPCB / accept |
| Copper to edge | 0.2 mm routed, 0.4 mm V-cut | 0.3 mm | standard for routed edges; a V-cut panel would need 0.4 mm |
| Plated slot width | 0.35 mm (0.5 mm in another line) | 0.6 mm | standard |
| Solder-mask web | 0.10 mm (0.13 black or white) | the board's mask openings; not measured | |
| Inner copper | 0.5 oz default, 1 or 2 oz options | 0.5 oz assumed | standard |

### J5 (USB-C) and its stock

GCT's drawing (Rev B4, gct.co/files/drawings/usb4105.pdf) has one recommended PCB layout for every USB4105-GF-A
variant; they differ only in the shell stake length: 0.95 mm for -GF-A, 0.60 mm for -060, 1.20 mm for -120. The BOM
now takes USB4105-GF-A-120 (C5184243, 3,464 at JLCPCB on 2026-12-23; the -GF-A had 741 and is pre-order). On the
1.6 mm board the 1.20 mm stake fills more of the plated slot and still does not come out of the bottom. Footprint
unchanged.

## Parts to look at before ordering

- Q3–Q5 are AO3400A now (C20917, Basic), in place of DMN2041L-7 (2 in stock at JLCPCB). Same SOT-23 footprint and
  1 G, 2 S, 3 D pins; 30 V, VGS(th) 1.45 V max, 48 mΩ max at 2.5 V.
- Current monitor (compact only, 2026-12-23): U8 INA3221AIRGVR (C181255, 2,564 in stock), R45 ERJ-8CWFR020V
  (C713435, 24,015), R46 ERJ-8CWFR010V (C409086, 18,285), all Extended. R45 and R46 sit on KiCad's standard
  R_1206 land; it has not been compared with Panasonic's recommended land for ERJ-8CW.
- Stock on 2026-12-23 (JLCPCB, 5 assembled boards): every part has enough. Thin: Q1 DMP10H400SE (84), D7 SMAJ18A
  (373); L1/L2 74438356010 shows exactly 1,000 with no LCSC record, check on the JLCPCB page.
- J4 is a 2-pin JST B2B-PH-K-S (C131337) for the 2-wire DTP605068(PHR) pack: pin 1 = + (silk "+"). JP1 is a
  bridged jumper (copper strip), so TS has the fixed 10 k by default; no part to place.
- R1–R3 are 0 Ω 1206 jumpers in the coil current (2 A). The jumper current rating of the Uniroyal part (C17888) is
  not checked: its datasheet did not download; Uniroyal's general table gives 2 A rated, 10 A overload for 1206.
- D5, D6 (onsemi MM3Z, case 477 = SOD-323 with bent leads) are on `Diode_SMD:D_SOD-323` now, not SOD-323F
  (`docs/rx-node/preorder_audit.md`).
- U3 MAX17048G+T10 (8-TDFN 2 × 2, T822+3): KiCad's land checked against Maxim 21-0168 / 90-0065: fits, no change
  (`docs/rx-node/preorder_audit.md`).
- C16–C18: the Basic part (Murata GRM21BR61H106KE43L, 50 V) is 1.25 mm high, the BOM part 0.85 mm.
- C7, C8, C41, C42: Samsung CL31B106KBHNNNE (10 µF 50 V X7R 1206); the TDK part of the BOM is not stocked.
- 1% resistors without a Basic part are Extended (feeder fee each): R4/R5 (Preferred), R11–R14, R19, R20, R22,
  R23, R36 (0.5% thin film), R42.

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
  No difference is wider than 40 µm on any layer of either board, except 0.14 mm² on B of the compact board at
  JP1: its copper strip is a footprint graphic, which the board side of the check does not draw.
- Drill: 220 holes in the files and 220 on the compact board, 261 and 261 on dev. Every hole of the board is in the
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
- For 0.5 oz inner copper: the BAT and SYS pours on In3 (`tools/power_pours.py compact`, which can be run again),
  and the SYS tracks on B west of U2 pin 25 widened from 0.3 to 0.4 mm and from 0.6 to 1.0 mm.
- The CHG_EN via at (3.21, 23.80) moved 0.06 mm along its 45° line, to be 0.3 mm from J5's shell slot.
- Pre-order audit (`tools/preorder_fixes.py compact`, can be run again): D5/D6 on D_SOD-323; silkscreen labels at
  the test points that have room (TP1, TP6, TP10, TP13, TP14) and "rev A 2026-12". The others are in
  `docs/rx-node/img/compact_testpoints.png` and `docs/rx-node/bringup.md`.
- Battery (`tools/battery_2pin.py compact`, 2026-12-23): J4 now a 2-pin JST B2B-PH-K on the old pins 1 and 2
  (1 = BAT+, 2 = BAT−), the TS track to the old pin 2 removed, JP1 a bridged solder jumper (TS on the fixed 10 k),
  silk "+" / "−" at the pins.
  `gerber_check` now reports 0.143 mm² of copper in the Gerbers that its board model lacks: the copper strip of JP1
  (drawn as footprint copper, not a pad). Same on dev.
- USB current advertisement (`tools/usb_chg.py compact`, 2026-12-23): CHG of U5 (pin 3) from +5V to XIAO D10, net
  USB_CHG_1A5, R44 100 k to GND (default 500 mA, D10 high = 1.5 A). Q1 moved 0.9 mm east, to (14.65, 38.75) on B,
  so that a via fits west of U5; the USB_FAULT via moved to (13.27, 41.43) and the +5V feed on In3 turns 0.5 mm
  lower; the strap over U5 pins 1–4 removed, EN (pin 4) fed from the south; CHG by a via at (9.725, 40.79) and
  In3 to the D10 via. TP11 removed: R44 on B at (7.5, 26.5), its pad 1 is the D10 probe point.
- VBUS_OUT (`tools/vbus_out.py`, 2026-12-23): the 0.25 mm run from U5 to J5 replaced by a pour on In2 (at least
  1 mm wide), two vias at U5 (13.25, 36.45 / 37.15) and two in J5's A9/B4 pad; CC1 on In3 0.08 mm east under that
  pad; the In2 SYS branch to (8.10, 35.21) removed (that via is on the F SYS trunk). 72 → 4.7 mΩ (17.5 µm inner).
- Current monitor (`tools/current_monitor.py`, then `tools/current_monitor_route.py`, 2026-12-23, not yet reviewed):
  U8 INA3221 on F at (6.3, 53.6) with C43; R45 20 mΩ on F at (11.66, 42.75) between +5V and +5V_USB (U5's
  supply); R46 10 mΩ on F at (9.65, 46.8) between J4 pin 1 (BAT_PACK) and BAT, fed by a 1 mm F strap from J4 and
  vias into the In3 BAT trunk; Kelvin lines 0.15 mm from the shunt pads to U8; TP4 is now BAT_PACK and TP5
  +5V_USB. Three vias in R45's pads and two in U8's exposed pad. SDA and SCL laid by `tools/grid_route.py`:
  SCL down the west edge on In2, SDA down the east edge on In2 (Freerouting did not finish SDA).
- M2 mounting hole (`tools/mount_hole.py`, 2026-12-24, not yet reviewed): H1, 2.2 mm NPTH, at (2.5, 60.5) in the
  bottom-left corner. Nothing moved. It is a board-only footprint (not in the schematic, the BOM or the placement file).
- XIAO battery + hole (2026-12-24, not yet reviewed): U6 on `WPT_RX:XIAO_nRF52840_SMD_BATHOLE`, pad 15 a 0.9 mm
  plated hole with a bare 1.7 mm land on B, soldered from the back after the module. The hole must stay open: not
  filled, not capped, not tented. The charger block moved 5.25 mm south to make the room, some of its parts moved
  north or to F, and its signals were routed again by hand (`docs/rx-node/layout_compact.md`, "XIAO battery + hole").

dev (also in `boards/dev/result.json`, `hand_edits`, and `docs/rx-node/layout_dev.md`):

- J5: the CC1 escape from pad A5 drawn again at 0.15 mm. The router had necked it to 0.11 mm.
- J5: one VBUS_OUT track on In2 narrowed from 1.0 to 0.98 mm. It was 0.19 mm from the NPTH peg.
- Pre-order audit (`tools/preorder_fixes.py dev`, can be run again): D5/D6 on D_SOD-323; a silkscreen label at
  every test point (TP2–TP9 and TP13 on the back, beside the loop's pad, where the front had no room),
  "rev A 2026-12" and "VB<100V VRECT<24V".
- Battery (`tools/battery_2pin.py dev`, 2026-12-23): as on compact; the TS via left with In2 tracks only removed.
- USB current advertisement (`tools/usb_chg.py dev`, 2026-12-23): CHG of U5 to D10 as on compact. Pin 3 leaves by a
  via at (14.85, 56.5); the route to the D10 track (In2, then F) came from Freerouting with every other wire held.
  TP11 removed: R44 on F, pad 1 where TP11 was (35.0, 53.25).
