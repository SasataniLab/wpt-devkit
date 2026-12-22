# WPT-RX-NODE layout, review round 2

The dev board has since been re-laid with these findings in hand; its present state is in `layout_dev.md`.

State on 2026-12-22, with the stocked parts (U1 TPS3701DDCR, U4 TPS61235PRWLR, Q1 DMP10H400SE-13).

| | compact | dev |
|---|---|---|
| Size, layers | 21 × 58 mm, 4 | 45 × 68 mm, 4 |
| DRC violations | 27 (shorts TS/USB_DP at J5, BAT within the 0.5 mm of VB at C4, vias at J5's NPTH, tracks in rule areas) | 0 |
| Open connections | 8 (CC2, VB_SENSE, REJECT, EN_G_MON, VB, BATP, Q2_D, CHG_DM) | 1 (BTST2, U2 pin 19 to C14) |
| Schematic parity | clean | clean |
| BOM | out/bom_compact.csv | out/bom_dev.csv |

The compact board is unfinished: its routing timed out in two of three tries, and the finishing passes left the
errors above.

## Review of the dev board (Fable)

The reviewer solved a resistor network of the actual copper (tracks, vias, pours) for each load path, assuming
35 µm copper on every layer. The stackup is not confirmed. If the inner layers are 17.5 µm, the In2 figures double.

| Path | Current | 0.25 mm in series | Single vias | Resistance | Loss |
|---|---|---|---|---|---|
| BAT, U2 to J4 | 3 A | 37 mm | 3 | 76 mΩ | 0.68 W |
| SYS, U2 to U4/L2 | 3 A | 30 mm | 2 | 61 mΩ | 0.55 W |
| +5V, U4 to U5 | 1.5 A | 18 mm (In2) | 1–2 | 38 mΩ | 86 mW |
| VRECT, Q1 to U2 VBUS | 2 A | 12.7 mm | 5 | 33 mΩ | 130 mW |
| SW2, L1 to U2 | 3 A | 7.9 mm (In2) | 2 | 21 mΩ | 185 mW |
| SW1, U2 to L1 | 3 A | 5 mm (In2) | 3 | 18 mΩ | 163 mW |
| VBUS_OUT, U5 to J5 | 1.5 A | 5 mm | 0 | 11 mΩ | 25 mW |
| ACX / ACZ | 2 A | 4.2 / 4.4 mm | ACZ 1 | 9–10 mΩ | 37–39 mW |
| ACY, VB | 2 A | none | 0 | ≤ 3 mΩ | ≤ 12 mW |

Pours carry current only at Q1. Everywhere else the narrow tracks are the only path. The cause: the router
routed the power nets at 0.25 mm, so that they could reach U2's 0.4 mm-pitch pins. Widening them afterwards was
blocked by what had already been routed beside them.

### Must fix

1. BTST2 is open, so the SW2 high-side gate has no drive. C14 sits about 4 mm south of U2. Place it next to
   pins 19 and 26 on the east side and route it on F. I found no free F location within 4 mm on the present
   layout, so this needs a re-placement around U2.
2. BAT, U2 pins 22/23 to J4: needs a pour or ≥ 1.5 mm, with 2 or more vias per layer change.
3. There is no BAT capacitor at U2: C26, C27 and C29 are about 35 mm away. Put 2 × 10 µF next to pins 22/23.
4. SYS to the boost: a single 0.25 mm B.Cu track. Needs a pour or ≥ 1.5 mm, with twin vias.
5. SW1 and SW2 go through vias to In2 at 0.25 mm, although L1 is 2–4 mm from U2. Route both on F only, ≥ 1 mm,
   without vias.
6. VRECT from Q1's drain to U2 VBUS: extend the pour or use ≥ 1 mm, with twin vias.
7. +5V from U4 to U5: the In2 track at y 54.1 is 0.25 mm. Needs ≥ 1 mm with twin vias.

### Should fix

- PMID: C17 and C18 are 22–30 mm from pin 29. Move them beside C16/C19.
- SYS at U2: widen it straight after the pin.
- VBUS_OUT: widen to ≥ 0.8 mm.
- ACX and ACZ: widen to 1 mm.
- SW_B: remove the 0.25 mm neck between L2 and U4.
- Re-join the widened tracks at their end points.
- Size: the footprints cover about 57 % of the board, so 45 × 60 looks reachable once the power parts are
  re-placed.

### Items of round 1

| Item | Status |
|---|---|
| 1. Load paths | not met |
| 2. DRC | partly: 0 violations, 1 open |
| 3. Under U6 | met: 12 vias, all tented |
| 4. Size and holes | not met: 45 × 68; the upper holes are at y 25, below the XIAO |
| 5. Placement | partly: the parts are in the right places, but the copper between Q1 and that group is narrow |
| 6. BOM | met: every fitted part has a part number; stock was not checked |

## What this means for the method

Routing the power at signal width and widening it afterwards does not work on this density. Next round:

- Draw the power copper first: pours or wide locked tracks for VB → Q1 → VRECT → U2, SYS → U4, BAT → J4,
  +5V → U5 → J5, and SW1/SW2 on F.
- Place U2's bootstrap and BAT capacitors by hand against its pins.
- Let the router do the signals only.
