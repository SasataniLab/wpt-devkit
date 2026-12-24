# WPT-RX-NODE compact board: layout state (not yet reviewed)

21 × 63 mm, 6 layers, parts on both sides. Built by `tools/make_board.py compact` and `tools/post_board.py compact 0`
(in `hardware/kicad/WPT-RX-NODE`), with the hand edits listed below. Pictures and DRC by
`sh tools/board_outputs.sh compact`.

| Check | Result |
|---|---|
| DRC, all severities, with schematic parity | 0 violations, 0 unconnected, 0 parity issues (`out/drc_compact.rpt`) |
| Track angles | 0 of 1105 tracks off 0/45/90° (204 vias) |
| 100 V nets (HV, HVSIG) | 0.5 mm to every other net, as a DRC rule (`.kicad_dru`) and as Specctra `class_class` rules in the DSN |
| XIAO antenna | 5 mm copper keep-out on all 6 layers (in the XIAO footprint) |
| Vias under the XIAO | tented (71); none under its pads |
| GND planes | In1 and In4: one piece each, no tracks on them |
| BOM | `out/bom_compact.csv`, a manufacturer part number on every fitted part |
| Fabrication | `hardware/kicad/WPT-RX-NODE/fab/compact/` and `fab/README.md` |
| Pictures | `img/compact_placement.png`, `img/compact_F.png`, `compact_In1.png` … `compact_In4.png`, `compact_B.png`, `compact_top.png`, `compact_bottom.png`, `compact_bat_hole.png` (B round the XIAO battery + hole) |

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

- U2 (x 10.5 to 15.9, y 11.75 to 16.75) and L1 (y 6.95 to 11.55) sit on B under the XIAO, east of the antenna
  keep-out (x −1 to 5). Neither is under the antenna end. North of them is the XIAO's battery + hole (next section).
- The switch-node current path, U2 pins 26/28 to L1, is on B only (2.0 mΩ each).
- The bootstrap legs of SW1 and SW2 (0.25 mm, to C13 and C14) do not run on B only: SW1 goes 4.5 mm on In2 and SW2
  goes 4.6 mm on In3. The BTST pins are on U2's east and west sides and the SW pins on its north side, so a B-only
  route would have to go round the pad ring. Both runs lie between GND planes (In1 above In2, In4 below In3). They
  carry only gate-charge pulses.
- In1 and In4 under U2 and L1: 90 % copper. The rest is the clearance round 14 vias.

## XIAO battery + hole (2026-12-24, not yet reviewed)

The XIAO's battery + pad (BAT0) is on the back of the module, so once the module lies flat on the board it cannot be
reached with an iron. Its land on this board is a plated hole, soldered from the back of this board (bringup.md §1).
Picture: `img/compact_bat_hole.png`.

- Footprint `WPT_RX:XIAO_nRF52840_SMD_BATHOLE` (`tools/make_footprint_xiao.py`; on the compact board only, by
  `fp_override` in `tools/variants.py`; dev keeps `XIAO_nRF52840_SMD`). Pad 15: 0.9 mm plated hole at (10.82, 5.65),
  0.405 mm north of the centre of BAT0, so the F land (1.2 × 2.0 mm under BAT0) keeps a ring of 0.15 mm or more round
  the hole; on B a bare round land of 1.7 mm (0.4 mm ring); 1.2 mm on the inner layers, which carry XIAO_BAT on In2.
  BAT− (GND0) stays a land without a hole: two bare B rings would be 0.2 mm apart under the iron.
- Round the hole on B, from its centre: part bodies (B.Fab) 1.51 mm (L1) and 1.77 mm (C18); bare copper of other
  nets 1.59 mm (C18's PMID pad); SW1 / SW2 / BTST copper 1.89 mm (L1's SW2 pad), 1.04 mm from the edge of the ring;
  masked tracks (REGN, TS) 0.7 mm from the ring. A B rule area (`iron_15`, 2.5 × 2.5 mm) keeps tracks and vias off.
  The courtyards of L1 and C18 reach to 1.31 and 1.19 mm.
- To make the room, the charger block (U2, L1 and their parts) moved 5.25 mm south as one piece, so the loop
  distances of U2's capacitors are unchanged. Parts that sat in the way went to the freed north of B (R22, R23 of the
  TS divider, C38, C41, C42, R16, R25, JP1, JP2, Q4) or off the block: R30, R31 (SDA / SCL pull-ups) and R43 to F on the
  west edge (x 2.51, y 37.9–40.3), U3 (the fuel gauge) to F (11.0, 55.0) with TP10 at (10.0, 52.6), TP9 (QON)
  to B (11.75, 20.05). PROG (R19), TS_FIX (R24), the ILIM divider (R20, R21) and the STAT LED (D8, R28) stayed with
  the block.
- The charger's slow signals were routed again by hand and with `tools/grid_route.py`: In2, F under the module (no
  parts there, and no vias under its pads), and short hops on In3 outside the BAT and SYS pours. SDA and SCL run on F
  under the module. SW1 to C13 is 4.5 mm on In2. CHG_INT reaches R29 by In2 east of U2 and one via (14.6 mm); on In2
  it runs 0.4 mm beside the SW1 bootstrap leg for about 2.5 mm (an open-drain interrupt with a 10 k pull-up).
  EN_G_MON goes round the east of the board on In2 (41 mm), the only free way from its pin to XIAO pin 4.
- DC resistance with 17.5 µm inner copper (`tools/copper_res.py --inner 0.0175`): BAT U2 to R46 16.0 mΩ, SYS U2 to
  U4 / L2 13.6 mΩ, VRECT Q1 to U2 pins 2/3 15.8 mΩ, +5V U4 to R45 12.5 mΩ, SYS U2 to U7 47.0 mΩ, XIAO_BAT U7 to the
  XIAO 96.3 mΩ (29 mV at 0.3 A).
- The GND planes In1 and In4 carry no tracks; 204 vias in all.

## Hand edits after the router

These are recorded in `boards/compact/result.json` (`hand_edits`). A rerun of `make_board.py` does not repeat them.

- U4 pin 6 (+5V): a short F stub to a via at (15.41, 33.95), then In3 to the +5V trunk at x 14.19. The router had
  left pin 6 apart from pin 9. A GND via of Q3 was there before. The router then reconnected Q3 pin 2.
- TP2 (VRECT) moved to F (20.1, 28.0), beside the VRECT trunk. TP11 (SPARE_D10) moved to B (7.75, 26.1); later
  replaced by R44 (see the USB current item below).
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
- USB current advertisement (`tools/usb_chg.py compact`, 2026-12-23, not yet reviewed): CHG of U5 (pin 3) to XIAO D10,
  net USB_CHG_1A5, with R44 100 k to GND. Pin 3 was closed in on F by +5V (pins 2 and 4 and the feed round the west of
  U5), and B under that region held VB and Q1. Q1 moved 0.9 mm east to (14.65, 38.75), so a via fits at
  (9.725, 40.79): 0.5 mm from VB on B, 0.5 mm from Q1's gate pad, between CC2 and USB_FAULT on In2, and between +3V3
  and the BAT trunk on In3, where CHG runs north to the D10 via at (8.93, 27.28). The strap over U5 pins 1–4 and the
  pin-3 stub went; pins 1 and 2 keep the bus, EN (pin 4) is fed from the south by a 0.25 mm track. The USB_FAULT via
  moved to (13.27, 41.43) and the +5V feed on In3 turns at y 41.99 instead of 41.50, to keep 0.5 mm from the gate
  pad. TP11 gave way to R44 on B at (7.5, 26.5); R44 pin 1 is the D10 probe point, pin 2 goes to the GND via at
  (7.355, 25.13).
- VBUS_OUT (`tools/vbus_out.py`, 2026-12-23, not yet reviewed): the whole path from U5 to J5 was 0.25 mm (In2, then
  F), 72 mΩ with 17.5 µm inner copper. Now: from U5's OUT bar 0.5 mm on F to two vias at (13.25, 36.45) and
  (13.25, 37.15); a VBUS_OUT pour on In2 between there and J5, at least 1 mm wide everywhere (it stays one piece when
  shrunk by 0.5 mm on each side); two vias (0.45 / 0.2) in J5's A9/B4 pad, at (7.0, 31.4) and (7.47, 31.4), which
  need filling and capping. Room for the pour: the In2 SYS branch to the via at (8.10, 35.21) removed (the via sits
  on the F SYS trunk too, so the branch only doubled it; SYS from U2 to U7 goes from 42.1 to 47.9 mΩ, 24 mV at
  0.5 A). Room for the pad vias: CC1 on In3 under the pad moved from x 7.84 to 7.92. The old 0.25 mm route from the
  A9/B4 pad round the west of J5 stays: it ties the A4/B9 pad (and TP6) in.
- Current monitor (`tools/current_monitor.py`, then `tools/current_monitor_route.py`, 2026-12-23, not yet
  reviewed; the schematic, design_spec §3.9 and bringup §7 describe the circuit):
  - U8 (INA3221) on F at (6.3, 53.6), west of the J4 housing, over D4 on B; C43 (100 nF on VS) at (3.0, 55.65).
    Two GND vias in U8's exposed pad, which is also D4's GND pad on B. VS and VPU from the +3V3 via north of U8.
  - R45 (20 mΩ) on F at (11.66, 42.75), 180°. The +5V feed on In3 now ends in two vias in R45 pad 1
    (12.95 / 13.45, 43.2); pad 2 is +5V_USB and feeds U5 through the old F loop (U5 pins 1, 2 and EN pin 4).
  - R46 (10 mΩ) on F at (9.65, 46.8), −90°, just east of the J4 housing. J4 pin 1 (BAT_PACK) reaches pad 1 by a
    1 mm F strap; pad 2 goes down two vias at (8.35, 49.35 / 49.9) into the In3 BAT trunk, which was re-ended: 1.8 mm
    from the north to y 42.3, a 0.6 mm neck past the Q1_G via, 1.8 mm again to the R46 vias. TP4 is BAT_PACK, TP5
    +5V_USB.
  - Kelvin lines 0.15 mm, each from the far end of its shunt pad. Seen from U8, IN+ lies west of IN− on both
    channels, so the channel-1 pair splits round the Q1_G via on In2: IN+1 east of it, IN−1 round the west. IN+1
    taps the via in R45 pad 1, so its barrel (about 0.2 mΩ of the 20 mΩ) is inside the measurement: about 1 % high
    on channel 1, inside the shunt's own tolerance. The channel-2 lines run on F, IN+2 round the west of R46.
  - SDA and SCL by `tools/grid_route.py` (A* on a 0.05 mm grid, 0/45/90, the DRC clearances, no pour cut).
    Freerouting finished SCL but not SDA. SCL: In2 down the west edge (x 0.4) to a via south of U8, 54 mm, 1 via.
    SDA: from the SDA track at the XIAO along F, In2 down the east edge (x 20.34), F into U8 pin 7, 69 mm, 2 vias.
    The jog near (16, 4.3) on F is forced by a GND via and VRECT_SENSE. The west edge holds one track; the middle of
    the board is closed on In2 by the VBUS_OUT pour and the XIAO_BAT / CC / USB_FAULT bundle, on In3 by the BAT
    and SYS pours. Both lines run on In2 under the In1 GND plane, 0.5 mm from all HV copper. At 100–400 kHz the
    length (some 10 pF more on SDA, a 0.15 mm line between planes) is harmless with the 4.7 kΩ pull-ups.
- M2 mounting hole (`tools/mount_hole.py`, 2026-12-24, not yet reviewed): one, H1 (2.2 mm NPTH) at (2.5, 60.5),
  2.5 mm from the west and south edges. Nothing moved, no copper touched. From the hole edge: nearest copper 2.5 mm
  (D4's VB pad on B), nearest courtyard 2.85 mm on F and 1.6 mm on B (D4), so a 4 mm screw head and an M2 nut or a
  4 mm spacer clear on both sides (a 5 mm spacer leaves 0.2 mm to D4's courtyard on B). Mechanically it holds
  one corner only. Two other places were checked and do not fit without a larger change:
  - West edge below J5 (x about 2, y 37–41): a 2.2 mm hole needs a 2.8 mm disc of no copper on every layer (radius
    1.4 mm); there the largest is 0.7 mm in radius. In that strip are D6 (B) with the EN_G pads and track, R9, J5's GND
    stitch vias, SCL on In2 at x 0.4, IN−1 on In2 at x 2.8 and the VBUS_OUT trunk on In3 at x 3.1. A hole would
    mean moving D6 and the VBUS_OUT trunk.
  - Beside the "USB" silk (x about 17, y 10.5): that is under the XIAO module, which is soldered flat across the
    whole width of the board from y 0 to 21 (the 3D render does not show the module). Just outside the module
    (y 21–26, east side) the largest free disc is 0.6 mm in radius.
  The hole is not on a 5 mm grid: the nearest grid point, (5, 60), is 0.1 mm from D4's copper on B.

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
VBUS_OUT was widened on 2026-12-23 (4.7 mΩ, table below); XIAO_BAT is unchanged.

Solved again on 2026-12-23 after the USB current change (Q1 moved) and the VBUS_OUT pour, `tools/copper_res.py --inner 0.0175`, pours
included. The "before" column is the board before the changes of 2026-12-23 (d084e77).

| Path | Current | R now, inner 17.5 µm | R before | Hottest track of 1 mm or more (IPC-2221, k 0.048) |
|---|---|---|---|---|
| BAT, U2 pins 22/23 to J4.1 | 2.5 A | 15.0 mΩ | 14.0 mΩ | 14.5 °C, 0.6 mm BAT bar on B |
| SYS, U2 pin 25 to U4 / L2 | 2.5 A | 14.5 mΩ | 14.4 mΩ | 12.1 °C, 1.8 mm SYS trunk on In3 |
| VRECT, Q1 drain to U2 pins 2/3 | 2 A | 18.8 mΩ | 18.8 mΩ | 12.9 °C, 0.6 mm on B |
| VRECT, Q1 drain to U2 pins 8/9 (VAC sense) | — | 35.1 mΩ | 35.1 mΩ | sense line, no load current (see below) |
| VB, D11/D12 to Q1 source | 2 A | 6.6 mΩ | 6.4 mΩ | 12.9 °C, 0.6 mm VB on B |
| VB, D21/D22 to Q1 source | 2 A | 9.7 mΩ | 9.5 mΩ | 15.9 °C, 0.6 mm VB on B |
| VB, D31/D32 to Q1 source | 2 A | 12.6 mΩ | 12.3 mΩ | 15.9 °C, 0.6 mm VB on B |
| +5V, U4 to U5 pins 1/2 | 1.5 A | 19.5 mΩ | 19.4 mΩ | 28 °C, 0.3 mm stub on In3 at U4 pin 6 (1.2 mm) |
| VBUS_OUT, U5 to J5 (after `vbus_out.py`) | 1.5 A | 4.7 mΩ | 72.1 mΩ | 7.7 °C, the 0.5 mm F bar to the U5 vias |
| VBUS_OUT, U5 to the A4/B9 pad alone | — | 42.0 mΩ | 96.7 mΩ | through the 0.25 mm tie round the west (see below) |
| SYS, U2 pin 25 to U7 | 0.5 A | 47.9 mΩ | 42.1 mΩ | 8.0 °C, 0.25 mm on In2 |

Apart from VBUS_OUT and SYS to U7, the changes moved these by 0.3 mΩ or less, except BAT (+1.0 mΩ; the In3 BAT pour
gave up a little room). Q1's
drain copper: B 40.8 mm² (41.7 before), In3 39.7 mm², 12 vias, unchanged otherwise; VB copper on B 20.8 mm².

The VBUS_OUT figure is from U5 to all four VBUS pins of J5. A USB-C plug joins its four VBUS contacts, so the
A9/B4 pad (4.7 mΩ) takes most of the current and the A4/B9 pad, reached only through the 0.25 mm tie round the
west of J5 (42 mΩ), about a tenth (some 0.15 A at 1.5 A). The VRECT run to U2 pins 8/9 is 0.25 mm on In2, but those
pins are VAC2/VAC1, the charger's input-sense pins, with next to no current; the load current enters at VBUS,
pins 2/3. The +5V path keeps a 0.3 mm, 1.2 mm long stub on In3 at U4 pin 6 (0.95 A in the solution).

After the current monitor (2026-12-23), `tools/copper_res.py --inner 0.0175`:

| Path | Current | Copper now | Shunt | Copper before | Hottest track of 1 mm or more (IPC-2221, k 0.048) |
|---|---|---|---|---|---|
| BAT, U2 pins 22/23 to R46 pad 2 | 2.5 A | 18.0 mΩ | | 15.0 mΩ (to J4) | 14.5 °C, 0.6 mm BAT bar on B; 10.6 °C, 1.8 mm In3 into the R46 vias |
| BAT_PACK, R46 pad 1 to J4 pin 1 | 2.5 A | 0.8 mΩ | R46 10 mΩ | | 10.0 °C, the 1 mm F strap |
| +5V, U4 to R45 pad 1 | 1.5 A | 12.5 mΩ | | 19.5 mΩ (to U5) | 28 °C, the same 0.3 mm stub at U4 pin 6 |
| +5V_USB, R45 pad 2 to U5 pins 1/2 | 1.5 A | 4.6 mΩ | R45 20 mΩ | | 3.4 °C, 1 mm on F |
| SYS, U2 pin 25 to U4 / L2 | 2.5 A | 14.5 mΩ | | 14.5 mΩ | 12.1 °C, 1.8 mm SYS trunk on In3 |
| VBUS_OUT, U5 to J5 | 1.5 A | 4.7 mΩ | | 4.7 mΩ | 7.7 °C |
| VRECT, Q1 drain to U2 pins 2/3 | 2 A | 18.8 mΩ | | 18.8 mΩ | |

BAT from U2 to the cell: 18.8 mΩ of copper (3.8 mΩ more than before, from the 0.6 mm neck of the In3 trunk past the
Q1_G via) and 10 mΩ in R46: 72 mV at 2.5 A, 29 mV at 1 A. +5V from U4 to U5: 17.1 mΩ of copper (2.4 mΩ less) and
20 mΩ in R45: 56 mV at 1.5 A, so U5 gets about 5.04 V. The shunts dissipate 63 mW (R46, 2.5 A) and 45 mW (R45,
1.5 A), rated 1 W.

