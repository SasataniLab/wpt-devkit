# WPT-RX-NODE dev board: layout state (not yet reviewed)

45 × 68 mm, 4 layers (In1 = GND plane), parts on F only. Built by `tools/make_board.py dev` and
`tools/post_board.py dev 0` (in `hardware/kicad/WPT-RX-NODE`); pictures and DRC by `sh tools/board_outputs.sh dev`.

| Check | Result |
|---|---|
| DRC, all severities, with schematic parity | 0 violations, 0 unconnected, 0 parity issues (`out/drc_dev.rpt`) |
| Track angles | 0 of 1063 tracks off 0/45/90° |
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
- Placement changes in this round:
  - The gauge U3 and the I2C pull-ups moved north-east, beside TP4 (BAT), TP8 (+3V3) and TP10 (ALRT).
  - The 100 V divider R4 and R5 sit in a line north of the bridge's VB end (D11.1).
  - JP1 (TS jumper) found no place within 3.5 mm of U2 pin 16, so it sits further away.

## DC resistance of the load paths

Solved on the copper as built: tracks, vias and pours, with 35 µm on every layer. The stackup is not confirmed.
With 17.5 µm inner layers, the In2 parts double.

| Path | Current | Resistance | Drop | Loss |
|---|---|---|---|---|
| BAT, U2 pins 22/23 to J4.1 | 3 A | 9.8 mΩ | 29 mV | 88 mW |
| SYS, U2 pin 25 to U4 / L2 | 3 A | 8.5 mΩ | 26 mV | 76 mW |
| SW1, U2 to L1 | 3 A | 1.4 mΩ | 4 mV | 13 mW |
| SW2, L1 to U2 | 3 A | 1.4 mΩ | 4 mV | 13 mW |
| SW_B, L2 to U4 | 3.5 A | 0.7 mΩ | 2 mV | 9 mW |
| PMID, U2 pin 29 to C16 / C19 | 2 A | 2.4 to 2.5 mΩ | 5 mV | 10 mW |
| VRECT, Q1 drain to U2 pins 2/3 | 2 A | 7.8 mΩ | 16 mV | 31 mW |
| VRECT, Q1 drain to U2 pins 8/9 | 2 A | 3.0 mΩ | 6 mV | 12 mW |
| VB, rectifier outputs to Q1 source | 2 A | 0.3 to 2.2 mΩ | ≤ 4 mV | ≤ 9 mW |
| +5V, U4 to U5 | 1.5 A | 2.2 mΩ | 3 mV | 5 mW |
| VBUS_OUT, U5 to J5 | 1.5 A | 7.0 mΩ | 11 mV | 16 mW |
| ACX / ACY / ACZ, R1–R3 to the diodes | 2 A | 2.5 to 5.8 mΩ | ≤ 12 mV | ≤ 23 mW |
| SYS, U2 to U7 | 0.5 A | 23.5 mΩ | 12 mV | 6 mW |
| XIAO_BAT, U7 to the XIAO | 0.3 A | 46 mΩ | 14 mV | 4 mW |

BAT and SYS are under the 15 mΩ asked for.

The far capacitors are the weak points. These paths carry no DC; the resistance shows how far each capacitor is
from its pin:

- C42 (VRECT) to U2: 23 mΩ.
- C35 (+5V) to U4: 16 mΩ.
- C8 and D7 (VRECT) to U2: 12 to 15 mΩ.
