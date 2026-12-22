# WPT-RX-NODE compact board: layout state (not yet reviewed)

21 × 63 mm, 6 layers, parts on both sides. Built by `tools/make_board.py compact` and `tools/post_board.py compact 0`
(in `hardware/kicad/WPT-RX-NODE`), with the hand edits listed below. Pictures and DRC by
`sh tools/board_outputs.sh compact`.

| Check | Result |
|---|---|
| DRC, all severities, with schematic parity | 0 violations, 0 unconnected, 0 parity issues (`out/drc_compact.rpt`) |
| Track angles | 0 of 1032 tracks off 0/45/90° (186 vias) |
| 100 V nets (HV, HVSIG) | 0.5 mm to every other net, as a DRC rule (`.kicad_dru`) and as Specctra `class_class` rules in the DSN |
| XIAO antenna | 5 mm copper keep-out on all 6 layers (in the XIAO footprint) |
| Vias under the XIAO | tented (83) |
| GND planes | In1 and In4: one piece each, no tracks on them |
| BOM | `out/bom_compact.csv`, a manufacturer part number on every fitted part |
| Fabrication | `hardware/kicad/WPT-RX-NODE/fab/compact/` and `fab/README.md` |
| Pictures | `img/compact_placement.png`, `img/compact_F.png`, `compact_In1.png` … `compact_In4.png`, `compact_B.png`, `compact_top.png`, `compact_bottom.png` |

## Stack-up

| Layer | Use |
|---|---|
| F | parts and signals |
| In1 | GND, unbroken |
| In2 | signals |
| In3 | power trunks (BAT, SYS, VRECT), slow signals |
| In4 | GND, unbroken |
| B | parts and signals; the charger U2 and its inductor L1 |

Why 6 layers: on 4 layers the router put 173 mm of signal on In1 and cut the GND plane into 6 islands, among them the
areas under the XIAO and under U2. That board is kept in `boards/compact_4layer_fallback/` as a fallback, not for
ordering.

Why 63 mm: at 21 × 58 mm the placer put parts into the 100 V band at the coil end, and 21 connections stayed open
(run c6-1).

The power-first pass keeps the power and HV classes off In2 (`use_layer F.Cu In3.Cu B.Cu` in the DSN), so In2
stays free for the signals.

## Charger and antenna

- U2 (x 10.5 to 15.9, y 6.5 to 11.5) and L1 (y 1.7 to 6.3) sit on B under the XIAO, east of the antenna keep-out
  (x −1 to 5). Neither is under the antenna end.
- The switch-node current path, U2 pins 26/28 to L1, is on B only (2.0 mΩ each).
- The bootstrap legs of SW1 and SW2 (0.25 mm, to C13 and C14) do not run on B only: SW1 goes 5.6 mm on In2 and SW2
  goes 4.3 mm on In3. The BTST pins are on U2's east and west sides and the SW pins on its north side, so a B-only
  route would have to go round the pad ring. Both runs lie between GND planes (In1 above In2, In4 below In3). They
  carry only gate-charge pulses.
- In1 and In4 under U2 and L1: 90 % copper. The rest is the clearance round 14 vias.

## Hand edits after the router

These are recorded in `boards/compact/result.json` (`hand_edits`). A rerun of `make_board.py` does not repeat them.

- U4 pin 6 (+5V): a short F stub to a via at (15.41, 33.95), then In3 to the +5V trunk at x 14.19. The router had
  left pin 6 apart from pin 9. A GND via of Q3 was there before. The router then reconnected Q3 pin 2.
- TP2 (VRECT) moved to F (20.1, 28.0), beside the VRECT trunk. TP11 (SPARE_D10) moved to B (7.75, 26.1).
- SYS into the boost inductor L2: R38 (the USB_DP–USB_DM short of the USB-C output) moved to F (9.0, 28.5), turned
  90°, with straight DP/DM leads from J5. The SYS trunk now runs 0.9 mm on F from the via at (9.84, 26.64) into
  L2 pin 1. Before this, SYS reached L2 by a 0.25 mm In2 line, 39 mΩ.
- Trunk ends that went past their last via were trimmed (BAT on B, USB_FAULT on F), and stray vias were removed
  (VRECT at (19.3, 7.3) and (14.4, 11.8), SDRV at (9.6, 7.26)).
- TS from R23 was drawn again at 0.15 mm. The router had necked it to 0.11 mm.
- The board title on B.Silkscreen was moved 1.3 mm north, off C24.
- For 0.5 oz inner copper: BAT and SYS pours on In3 (`tools/power_pours.py compact`), and the SYS tracks on B
  west of U2 pin 25 widened from 0.3 to 0.4 mm and from 0.6 to 1.0 mm.
- The CHG_EN via at (3.21, 23.80) moved 0.06 mm along its 45° line, to be 0.3 mm from J5's shell slot (JLCPCB's
  rule for component holes on inner layers).

## DC resistance of the load paths

Solved on the copper as built, tracks and vias (pours taken as ideal conductors), before the BAT and SYS pours;
BAT and SYS are in the table after this one. Outer layers are 35 µm. The inner layers are 35 µm or
17.5 µm depending on the fab's stackup, so the table gives both. Via barrels are taken as 20 µm plating.

| Path | Current | R, inner 35 µm | R, inner 17.5 µm | Drop / loss (35 µm) |
|---|---|---|---|---|
| SW1, U2 to L1 | 3 A | 2.0 mΩ | 2.0 mΩ | 6 mV / 18 mW |
| SW2, L1 to U2 | 3 A | 2.0 mΩ | 2.0 mΩ | 6 mV / 18 mW |
| SW_B, L2 to U4 | 3.5 A | 0.7 mΩ | 0.7 mΩ | 2 mV / 9 mW |
| PMID, U2 pin 29 to C16 / C19 | 2 A | 2.7 to 2.8 mΩ | 2.7 to 2.8 mΩ | 6 mV / 11 mW |
| VRECT, Q1 drain to U2 pins 2/3 | 2 A | 11.2 mΩ | 18.5 mΩ | 22 mV / 45 mW |
| VRECT, Q1 drain to U2 pins 8/9 | 2 A | 21.8 mΩ | 36.5 mΩ | 44 mV / 87 mW |
| VB, rectifier outputs to Q1 source | 2 A | 6.0 to 8.6 mΩ | 6.0 to 8.6 mΩ | ≤ 17 mV / ≤ 35 mW |
| ACX / ACY / ACZ, R1–R3 to the diodes | 2 A | 0.6 mΩ | 0.6 mΩ | 1 mV / 3 mW |
| +5V, U4 to U5 | 1.5 A | 15.4 mΩ | 21.6 mΩ | 23 mV / 35 mW |
| VBUS_OUT, U5 to J5 | 1.5 A | 44.5 mΩ | 80.0 mΩ | 67 mV / 100 mW |
| SYS, U2 to U7 | 0.5 A | 30.1 mΩ | 46.6 mΩ | 15 mV / 8 mW |
| XIAO_BAT, U7 to the XIAO | 0.3 A | 133 mΩ | 254 mΩ | 40 mV / 12 mW |

With 0.5 oz (17.5 µm) inner copper, JLCPCB's default, BAT and SYS were 23.7 and 15.5 mΩ, because their trunks
run on In3. They now have copper pours along those trunks on In3 (`tools/power_pours.py compact`), and the SYS
tracks on B at U2 pin 25 are wider. Solved again on a 0.05 mm grid with the pours (`tools/copper_res.py`):

| Path | R, inner 17.5 µm | R, inner 35 µm | Hottest track of 1 mm or more at 2.5 A (IPC-2221, k 0.048) |
|---|---|---|---|
| BAT, U2 pins 22/23 to J4.1 | 14.0 mΩ | 8.2 mΩ | 14.5 °C, the 0.6 mm BAT bar on B |
| SYS, U2 pin 25 to U4 / L2 | 14.4 mΩ | 11.7 mΩ | 12.1 °C, the 1.8 mm SYS trunk on In3 |

Weaker than on the dev board (7.2 and 24.6 mΩ there): VBUS_OUT, 67 mV at 1.5 A, and XIAO_BAT, 40 mV at 0.3 A.
Both are within what the USB-C output and the XIAO need, but they are the first places to widen.
