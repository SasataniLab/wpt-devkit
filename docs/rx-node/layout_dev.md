# WPT-RX-NODE dev board: layout state (not yet reviewed)

45 × 68 mm, 4 layers (In1 = GND plane), parts on F only. Built by `tools/make_board.py dev` and
`tools/post_board.py dev 0` (in `hardware/kicad/WPT-RX-NODE`); pictures and DRC by `sh tools/board_outputs.sh dev`.

| Check | Result |
|---|---|
| DRC, all severities, with schematic parity | 0 violations, 0 unconnected, 0 parity issues (`out/drc_dev.rpt`) |
| Track angles | 0 of 928 tracks off 0/45/90° (229 vias) |
| 100 V nets (HV, HVSIG) | 0.5 mm to every other net, as a DRC rule (`.kicad_dru`) |
| BOM | `out/bom_dev.csv`, a manufacturer part number on every fitted part |
| Pictures | `img/dev_placement.png`, `img/dev_F.png`, `dev_In1.png`, `dev_In2.png`, `dev_B.png`, `dev_top.png`, `dev_bottom.png` |

## How the load copper is laid

The load nets get their copper before the signal routing, locked:

- U2 (BQ25798) has a fixed cell. The small parts sit at the pins as on the EVM: C26 and C29 on the BAT bar, C13,
  C15, C9, C14, R18, R20, R21 and R27 at their pins. The signal pins have drawn escape tracks, most of them ending in a 0.45 mm via.
  The router lays no load copper on In2 and B under U2, so that these escapes have room.
- Hand-drawn trunks (board coordinates, `DEV_TRUNKS` in `tools/variants.py`):
  - SYS: 2.5 mm on B, north and west of U2, to the boost (L2, U4).
  - BAT: from U2's BAT bar through two vias to B. It runs 2.2 mm under the BAT capacitors, then 1.6 to 2 mm south
    between Q1's VB copper and the rectifier column, 0.5 mm from both, to J4.
  - VRECT: from the two vias under U2's west pins into Q1's drain area on In2 and B.
  - Short hand routes where the router found no way: BTST2 to C14 on B, the gauge's BAT to TP4 on In2, and CC2
    from U5 to J5 on B.
- The other load nets (PMID, SW1, SW2, +5V, VBUS_OUT, XIAO_BAT, VB, AC*) are routed first at 1 to 2 mm, then
  widened where they fit.
- ACX: a 1 mm B track straight from R1 to the bridge (D11/D13), in `DEV_TRUNKS`. Left to the router it went
  25 mm round by In2 (15 mΩ).
- Two hand edits after `post_board.py` at J5: CC1's escape from pad A5 was redrawn at 0.15 mm (the router had
  necked it to 0.11 mm beside USB_DM), and one 1 mm VBUS_OUT track on In2 was narrowed to 0.98 mm. The NPTH
  peg hole of J5 was 0.19 mm away, and it needs 0.2 mm.

## Changes after review round 3

- The two long B tracks the review saw, (6.5, 21)→(3.5, 60) and (29, 52)→(29, 63), were VB, not EN_G. R9
  (470 k, VB to EN_G) sat at (15, 22.5) under the XIAO, so VB ran from TP1 round the board's south edge and up
  its west edge. R9 now sits at (21.5, 47.25), about 4 mm from Q2's gate. VB comes straight from D5. R11 is at
  (11.5, 39.25), R12 at (6.0, 35.25) and Q3 at (19.5, 50.25), about 7, 10 and 6 mm from Q2. Before, R11 and Q3
  were about 22 mm away.
- XIAO antenna: the antenna end is the west end (x = 0, opposite the USB end). Between the pad rows
  (y 3.2 to 17.8) no copper of any kind lies within 5.0 mm of the module end, on all four layers including In1.
  No pour lies within 5.0 mm across the whole end (y −1 to 21). Only the fan-outs of the corner pads 7 and 8
  enter that strip. These are CHG_INT with a via at (4.1, 2.05), and USB_FAULT with a via at (2.9, 21.1).
  Both stay beside their pads, outside the pad rows.
- BAT: `post_board.py` now deletes tracks lying wholly inside a wider or longer track of the same net (78 on this
  board), so the autorouter's stubs beside the BAT trunk are gone.
- C42 moved beside C41 and C7 (VRECT bulk), at (5.25, 43.5).
- Size stays 45 × 68 mm. J5 sits on the south edge and J1 to J3 on the east edge. Trimming the empty strip is not a
  one-line change, so the board keeps its size.

## Placement changes in round 2

- The gauge U3 and the I2C pull-ups moved north-east, beside TP4 (BAT), TP8 (+3V3) and TP10 (ALRT).
- The 100 V divider R4 and R5 sit in a line north of the bridge's VB end (D11.1).
- JP1 (TS jumper) found no place within 3.5 mm of U2 pin 16, so it sits further away.

## DC resistance of the load paths

Solved on the copper as built: tracks, vias and pours. The assumed stackup is 4 layers, 1.6 mm, with outer
layers of 35 µm (1 oz finished). The inner layers are 35 µm or 17.5 µm depending on the fab's stackup, so the
table gives both. Via barrels are taken as 20 µm plating.

| Path | Current | R, inner 35 µm | R, inner 17.5 µm | Drop / loss (35 µm) |
|---|---|---|---|---|
| BAT, U2 pins 22/23 to J4.1 | 3 A | 9.8 mΩ | 9.8 mΩ | 29 mV / 88 mW |
| SYS, U2 pin 25 to U4 / L2 | 3 A | 8.3 mΩ | 8.3 mΩ | 25 mV / 74 mW |
| SW1, U2 to L1 | 3 A | 1.4 mΩ | 1.4 mΩ | 4 mV / 13 mW |
| SW2, L1 to U2 | 3 A | 1.4 mΩ | 1.4 mΩ | 4 mV / 13 mW |
| SW_B, L2 to U4 | 3.5 A | 0.7 mΩ | 0.7 mΩ | 2 mV / 9 mW |
| PMID, U2 pin 29 to C16 / C19 | 2 A | 2.4 to 2.5 mΩ | 2.4 to 2.5 mΩ | 5 mV / 10 mW |
| VRECT, Q1 drain to U2 pins 2/3 | 2 A | 8.1 mΩ | 8.1 mΩ | 16 mV / 32 mW |
| VRECT, Q1 drain to U2 pins 8/9 | 2 A | 3.3 mΩ | 3.3 mΩ | 7 mV / 13 mW |
| VB, rectifier outputs to Q1 source | 2 A | 0.3 to 2.2 mΩ | 0.3 to 2.2 mΩ | ≤ 4 mV / ≤ 9 mW |
| ACX, R1 to D11 / D13 | 2 A | 4.4 mΩ | 4.4 mΩ | 9 mV / 18 mW |
| ACY / ACZ, R2 / R3 to the diodes | 2 A | 5.7 to 5.9 mΩ | 9.1 to 9.3 mΩ | ≤ 12 mV / ≤ 24 mW |
| +5V, U4 to U5 | 1.5 A | 3.1 mΩ | 3.9 mΩ | 5 mV / 7 mW |
| VBUS_OUT, U5 to J5 | 1.5 A | 7.2 mΩ | 11.7 mΩ | 11 mV / 16 mW |
| SYS, U2 to U7 | 0.5 A | 21.3 mΩ | 21.3 mΩ | 11 mV / 5 mW |
| XIAO_BAT, U7 to the XIAO | 0.3 A | 24.6 mΩ | 46.5 mΩ | 7 mV / 2 mW |

BAT and SYS are under the 15 mΩ asked for with either inner copper: their current runs on B and F.

The far capacitors are the weak points. These paths carry no DC; the resistance shows how far each capacitor is
from its pin:

- C42 and D7 (VRECT) to U2: 11 to 12 mΩ (15 mΩ with 17.5 µm inner).
- C35 (+5V) to U4: 6 mΩ (10 mΩ).
- C7 (VRECT) to Q1: 7 mΩ (11 mΩ).