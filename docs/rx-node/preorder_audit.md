# WPT-RX-NODE: audit before ordering (2026-12-22, not yet reviewed)

Both boards (compact, 6 layers; dev, 4 layers) checked against the manufacturers' drawings, read-only. The
changes this audit made are in `tools/preorder_fixes.py` and are listed in the last column.

After the changes:
- DRC with all severities and schematic parity: 0 violations, 0 unconnected, 0 parity issues on both boards.
- ERC: 0 errors, 0 warnings.
- The fab files were exported again. Reading the Gerbers back showed no copper difference wider than 40 µm,
  and every hole matched: 201/201 on compact, 262/262 on dev.

Sources: the datasheet PDFs were downloaded from the manufacturers on 2026-12-22, apart from the parts noted
"earlier download", which come from the stock and part checks of 2026-12-21/22.

How the footprints were compared:
- Every footprint on both boards was first compared pad by pad (number, position, size, drill) with its library
  footprint. All match, with the bottom side unflipped.
- Each library footprint was then compared with the maker's drawing.

## 1. Footprints against the manufacturers' drawings

| Item | Source checked | Result | Action |
|---|---|---|---|
| U2 BQ25798 RQM (VQFN-HR 29, 4 × 4) | TI SLUSDV2C, RQM0029A outline and example board layout (pp. 148–149) | KiCad `Texas_RQM0029A`: all 29 lands match the example layout in position and size. This includes the L-shaped corner pads 1, 9, 16 and 24, the long pads 17–19 and 25–29, and pin 1 at the top-left. | none |
| U4 TPS61235P RWL (VQFN 9, 2.5 × 2.5) | TI SLVSCK4A, RWL0009A example board layout (p. 36) | Own footprint `WPT_RX:Texas_RWL0009A`: pins 1, 2 (with its tongue) and 9 and pins 3–8 match. Pins 1, 2 and 9 are drawn as the mask opening, not as TI's solder-mask-defined metal, which TI draws 0.07 mm larger (as the footprint script says). Pin table: CC to AGND disables the current loop, FB to VOUT on the fixed version [DS]; both are as wired. | none |
| U5 TPS25821 DSS (WSON 12, 3 × 2) | TI SLVSE24C, DSS0012B example board layout (p. 33); pin table | KiCad `WSON-12-1EP_3x2mm_P0.5mm_EP1x2.65`: lands 0.5 × 0.25 at 1.9 mm pitch across the body and 0.5 mm along it, EP 1 × 2.65, pin 12 opposite pin 1. All match. | none |
| U3 MAX17048G+T10 (8-TDFN-EP 2 × 2, T822+3) | MAX17048/9 data sheet rev 7 (LCSC copy): T822+3, outline 21-0168, land 90-0065. Outline 21-0168 rev M and land pattern 90-0065 rev E (Maxim pdfserv copies on the Internet Archive, 2020; analog.com did not answer) | Pins 1 CTG, 2 CELL, 3 VDD, 4 GND, 5 ALRT, 6 QSTRT, 7 SCL, 8 SDA, EP GND: as wired (CTG, QSTRT, EP to GND; CELL and VDD to BAT). Land, Maxim against KiCad `TDFN-8-1EP_2x2mm_P0.5mm_EP0.8x1.2mm`: pitch 0.50 / 0.50; row centres 1.98 / 1.975; pads 0.70 × 0.30 / 0.775 × 0.25 (KiCad 0.05 narrower, equal to the lead width b, and 0.035 further out and 0.04 further in per side); EP 0.80 × 1.38 / 0.80 × 1.20, long side along the rows in both; EP to pad gap 0.24 / 0.20. The package (21-0168, T822-3): leads b 0.20–0.30, L 0.20–0.40, EP 0.80 × 1.20 nominal, so KiCad's EP is the package's own pad and every lead lands fully on its pad. The 90-0065 code list on rev E names T822-2, -2C, -3C, -5, -5C, not plain -3; all T822 variants have the same dimensions in 21-0168 and the data sheet gives 90-0065 for T822+3. | none: the differences are within 0.18 mm and on the safe side (IPC-type land). |
| U1 TPS3701 DDC (SOT-23-6) | TI TPS3701 datasheet, pin table | 1 OUTA (unused, open), 2 GND, 3 INA (to GND, comparator A unused), 4 INB = OV_SENSE, 5 VDD, 6 OUTB = EN_G. KiCad `TSOT-23-6`: 0.95 mm pitch, standard. | none |
| U7 LM66100 DCK (SC-70-6) | TI SLVSEZ8A, pin table | 1 VIN = SYS, 2 GND, 3 CE, 4 N/C (open), 5 ST to GND ("connect to GND if not required"), 6 VOUT. KiCad `SOT-363_SC-70-6`. | none |
| U8 INA3221 RGV (VQFN 16, 4 × 4), compact only, added after this audit (2026-12-23) | TI SBOS576, pin table | 11/12 IN−1/IN+1 = +5V_USB/+5V, 14/15 IN−2/IN+2 = BAT/BAT_PACK, 1 IN−3 = GND, 2 IN+3 open, 4 VS and 16 VPU = +3V3, 5 A0 = GND (0x40), 6/7 SCL/SDA, 8–10, 13 open (open-drain alerts, unused), EP = GND. KiCad `Texas_RGV0016A_VQFN-16-1EP_4x4mm_P0.65mm_EP2.1x2.1mm` (TI's package name); its land has not been compared with TI's example board layout. R45/R46 (ERJ-8CW 1206) are on KiCad's standard R_1206, not compared with Panasonic's land either. | none |
| Q1 DMP10H400SE (SOT-223) | Diodes DS37841, outline and suggested pad layout (p. 6) | Diodes suggests 1.2 × 1.6 mm pads and a 3.3 × 1.6 mm tab, 6.4 mm centre to centre. KiCad uses 1.5 × 2.0, 3.8 × 2.0 and 6.3 mm. The KiCad lands cover Diodes' lands. Pins 1 G, 2 and tab D = VRECT, 3 S = VB, as the P-FET switch needs. | none |
| Q2 BSS123, Q3–Q5 AO3400A (SOT-23) | onsemi BSS123, AOS AO3400A (earlier downloads) | 1 G, 2 S, 3 D on both, the same as KiCad `SOT-23`. | none |
| D11–D34 PMEG10020ELR (CFP3 / SOD-123W) | Nexperia PMEG10020ELR, reflow footprint (Fig. 17, p. 10); pinning | Nexperia's reflow land is 1.2 × 1.2 mm at 2.8 mm centres. KiCad `Nexperia_CFP3_SOD-123W` has 1.2 × 1.2 at ±1.4 mm, which matches. Pin 1 = cathode. | none |
| D4 SMAJ58A, D7 SMAJ18A (SMA) | Vishay 88390, SMA outline and mounting pad layout (p. 5) | Vishay: pads at least 1.68 mm high and at least 1.52 mm long, gap at most 1.88 mm. KiCad `D_SMA`: 1.8 × 2.5 mm pads with a 1.5 mm gap, within all three. The band marks the cathode, which is pad 1 = VB / VRECT. | none |
| D5 MM3Z12V, D6 MM3Z5V6 | onsemi MM3Z datasheet, case 477 (SOD-323, gull-wing leads, H 2.30–2.70) | **The footprint was `D_SOD-323F` (for flat leads).** onsemi recommends 0.63 × 0.83 mm lands at 2.23 mm. SOD-323F lands end exactly at the lead tips and leave no heel. | **changed to `Diode_SMD:D_SOD-323`** (`tools/parts.py`, both boards). Same place, nets and silk; DRC 0. |
| D8 APTD1608LSURCK (0603 LED) | Kingbright spec DSAO7433 V.6A, package and soldering pattern | Kingbright recommends 0.8 × 0.8 mm lands with a 0.85 mm gap. KiCad `LED_0603_1608Metric` has 0.875 × 0.95 at ±0.787. Pin 1 = cathode, wired to STAT (open drain). | none |
| L1, L2 WE-MAPI 4020 74438356010 | Würth datasheet, recommended land pattern | Würth's land is 0.98 × 3.7 mm with a 1.39 mm gap (3.35 mm across). KiCad `L_Wuerth_MAPI-4020` matches. Height is 2.1 mm max. | see §3: copper under the body |
| J5 GCT USB4105-GF-A-120 | GCT drawing USB4105 rev B4, recommended PCB layout | The KiCad footprint matches the drawing: signal pads 0.3 × 1.15, power pads 0.6, 6.40 / 4.80 / 3.50 mm across. The pegs are Ø 0.65 at 5.78 mm, the slots at 8.64 mm, 2.10 / 1.70 front and 1.80 / 1.40 rear. The footprint's "PCB edge" line is on the board edge on both boards. | **changed to USB4105-GF-A-120** (C5184243, 3,464 at JLC on 2026-12-23; the 0.95 mm GF-A had 741 and is pre-order). The drawing has one land pattern for every stake length: only the shell stakes differ (S = 0.95 mm standard, 1.20 mm for -120). On the 1.6 mm board the 1.20 mm stake reaches further into the plated slot and still does not come out of the bottom. Footprint unchanged. |
| J4 JST B2B-PH-K-S | JST PH catalogue (p. 3) | 2.0 mm pitch, 2 pins, body 6.0 × 4.5, 6.0 mm above the board. KiCad `JST_PH_B2B-PH-K` matches. | **changed from B3B** (`tools/battery_2pin.py`): the packs on sale in Japan have 2 wires (below). The two pins sit where the old pins 1 and 2 were; the TS track to the old pin 2 is removed. |
| U6 XIAO nRF52840 | Seeed KiCad project of the module V1.1 (2025-12-19), as recorded in `tools/make_footprint_xiao.py` | Castellations 2.54 mm, rows 17.78 apart, BAT and GND lands under the module's back pads. The antenna end overhangs the cut-out, and the module's USB end reaches the board edge (x 20.98 of 21.0). Taken from Seeed's board file in the earlier stage, not compared again today. | none |

## 2. Polarity and orientation

| Item | Source checked | Result | Action |
|---|---|---|---|
| Diode bands | footprints, pictures `img/<v>_top.png`, `<v>_bottom.png` | The KiCad silk outline closes on the pad 1 (cathode) side for SMA, CFP3 and SOD-323. Every pad 1 is on the intended net: cathodes on VB, VRECT, EN_G, and on the AC nodes for the low-side diodes. | none |
| LED D8 | Kingbright: pin 1 = cathode | Pad 1 = STAT (BQ25798 open drain), pad 2 to REGN through R28. | none |
| IC pin 1 marks | pictures | U1–U5 and U7 show the KiCad pin 1 mark on the silk. | none |
| J4 battery | DATA POWER DTP605068(PHR) specification E-SPE-0307-04 ver 2.0 (p. 9 drawing); JST PH catalogue | The pack has 2 wires (red +, black −), a PHR-2 plug, a protection board (DW01 + 8205) and no thermistor. Its drawing gives no pin numbers. Read against JST's PHR front view (circuit 1 marked), red is in cavity 1; a Digi-Key forum note and SparkFun's convention agree, but makers differ. J4: pin 1 BAT+ (silk "+"), pin 2 BAT− (silk "−"). JP1 is now a bridged jumper, so TS has the fixed 10 k by default (58.9 % of REGN, inside 34.2–73.3 % [DS]); with JP1 open, TS would read 85 % ("cold") and charging would not start. JP2 stays open: charging starts only when the XIAO drives CHG_EN (or JP2 is closed). | **changed**. Open: check the first pack with a meter (`bringup.md` §4); if reversed, swap the contacts in the plug. |
| J5 USB-C | GCT drawing: receptacle front on the PCB edge | compact: front face at x = 0.00 (edge 0.00), facing west. dev: front face at y = 68.005 (edge 68.0), facing south. The plug's overmould is off the board on both. | none |
| XIAO USB | Seeed board file | The module's USB end is at the board edge (compact and dev, x 20.98 / 21.0) and faces east, free. Silk "USB" marks that end. | none |

## 3. Heights and collisions

| Item | Source checked | Result | Action |
|---|---|---|---|
| Courtyards | DRC (courtyard overlap is in the rule set) | No overlap on either side of either board. | none |
| Tallest parts | drawings | Top: J4 6.0 mm (plus the PHR-2 housing when plugged), XIAO module with its USB receptacle (height not checked), J5 3.31, L2 2.1. Bottom of compact: D4/D7 SMA 2.29 max, L1 2.1, Q1 1.65, C16–C18 1.25 (Basic part). C35 (1210 100 µF) is about 2.5 mm by its Murata code "E" (not read from its datasheet). | none (no enclosure given) |
| B-side parts under the XIAO (compact) | placement | The XIAO is on F; the parts under its area are on B, on the other side of the board. No F-side part sits under the module. Only tented vias and the two battery lands are under it. | none |
| Copper under L1/L2 | Würth land pattern note: "no vias and traces underneath the inductor" | compact L1 (B): a GND stitching via and the REJECT via sit between the pads under the body, and three vias touch the body edge. dev L1/L2 (F): the GND pour runs under the bodies. All vias are tented (board setup: tenting front and back), so the solder mask insulates them. On compact In2 is full at that spot, so moving the REJECT via would mean re-routing it. Coupling into REJECT through the via is negligible: 0.05 pF × 16 V / 600 pF gate ≈ µV [est]. | **kept**, with this reason. For the next revision, keep the area between the inductor pads free. |

## 4. Passive ratings

Worst-case voltages:
- VB: 60 V open circuit, 93.6 V while D4 clamps.
- VRECT: ≤ 18 V in use, about 27 V at a cold start in a strong field (simulated), 29.2 V at D7's clamp.
- PMID ≈ VRECT. SYS ≤ 4.6 V. BAT ≤ 4.35 V. +5V and VBUS_OUT 5.1 V. REGN 5 V. EN_G ≤ 6.0 V.

| Item | Source checked | Result | Action |
|---|---|---|---|
| C4 (VB) | BOM (JLC part C342523, 100 V) | 100 V against 93.6 V at the TVS clamp. | none |
| C7, C8, C41, C42 (VRECT), C9, C10, C40 | BOM, JLC parts | 50 V against ≤ 29 V. | none |
| C16–C18 (PMID) | BOM: TDK 35 V; JLC part C440198 50 V | Both above 29 V. | none |
| C5, C12 (sense dividers) | | VB / 31 ≤ 3.0 V and VRECT / 11 ≤ 2.7 V, both on 50 V parts. | none |
| C13, C14 (bootstrap) | | About 5 V across them, 25 V parts. | none |
| C15 (REGN) | JLC part, 16 V | 5 V. | none |
| SYS, BAT, XIAO_BAT capacitors | 25 V parts | ≤ 4.6 V. | none |
| C32–C35 (+5V) | BOM: 10 V and 6.3 V; JLC parts for C32–C34 are 25 V | C35 6.3 V at 5.1 V (81 %); its X5R capacitance at 5 V is well below 100 µF (parts.md). | none |
| C37 (VBUS_OUT) | 25 V | 5.1 V. | none |
| C28 (SDRV) | 50 V | below 10 V. | none |
| R4, R5 1.5 MΩ 0603 (VB divider) | thick-film 0603: typically 75 V working (Yageo RC series); the Uniroyal part's sheet not read | At most 45 V each at 93.6 V. | none |
| R7 4.7 kΩ 0603 (VB to Q1_G) | | D5 holds it to ≤ 12 V: 31 mW while Q2 is on, against 0.1 W. | none |
| R8 1 kΩ 0603 (Q1_G to Q2_D) | | Steady state (VRECT − 12) / 1 kΩ: 4.5 mA and 20 mW at 16.5 V. In a cold start at 27 V, 0.23 W for the time VRECT is high. When Q2 turns on with VB at 60 V, 2.3 W for the few tens of µs Q1 takes to turn on [calc]. The pulses are within a thick-film chip's short overload, but repeated cycling is not analysed (parts.md #21, #33). | open: kept at 0603. On 2026-12-22 I tried 0805 and 1206 on both boards: neither fits without rerouting (compact 0805: the pads short a VB track on B.Cu; dev 0805: pad 1 shorts a Q2_D track on F.Cu; 1206 also overlaps R5/R9). If bench tests show cycling at high VB, fit a pulse-proof 0603 on the same land (for example Panasonic ERJ-PA3F1001V, 0.25 W) |
| R9 470 kΩ 0603 (VB to EN_G) | thick-film 0603: typically 75 V working, 150 V overload (Yageo RC series); the Uniroyal part's sheet not read | 54 V at 60 V; 88 V only while D4 clamps (above the working voltage, within the overload voltage); 16 mW. | none; a 0805 (150 V) would give margin in the next revision |
| R13 866 kΩ 0402 (VRECT) | thick-film 0402: typically 50 V working | ≤ 29 V. | none |
| R42 10 MΩ 1206 (Q2_D to OV_SENSE) | 200 V part | Up to 93.6 V. | none |
| R1–R3 0 Ω 1206 (coil current) | Uniroyal general table (via search): 1206 jumper 2 A rated, 10 A overload; the C17888 datasheet itself would not download | The input current is at most about 2 A (ILIM_HIZ), so the AC coil current is of that order. | open: confirm the C17888 rating. These are also the Cs lands (below). |
| Cs lands (R1–R3, 1206, in series with each coil) | Digi-Key, RS and LCSC listings | Option A, matched (default): Cs 240–270 pF C0G 630 V with Cp 300 pF; the simulated point is Cp 300 pF + Cs 253 pF (`sim/README.md`). Part: Murata GRM31A5C2J271JW01D (270 pF, 630 V; no LCSC listing found). No 240 pF 1206 630 V part was found (KEMET C1206C241JCGACTU is only 500 V). Option B, series only: Cs 560 pF C0G 630 V (Murata GRM31A5C2J561JW01D; at LCSC GCM31A5C2J561GX01D, C17295027, ±2 %), Cp not fitted. Voltage: 253 pF is 92.8 Ω at 6.78 MHz, so about 120 V rms at 1.3 A coil current and about 350 V rms (495 V peak) at 3.7 A [calc]; 630 V is needed. | none on the board: the 0 Ω parts stay fitted; fit Cs by hand when tuning |
| Cp lands (C1–C3, 0603, across each coil) | JLC/LCSC and Digi-Key listings | DNP. Option A: Cp 300 pF C0G 250 V, KEMET C0603C301JAGACAUTO (LCSC C1864761, listed at 250 V; C1864804 is the 50 V C0603C301J5GACAUTO, not this one). Option B: not fitted. Voltage: the coil voltage, ωL·I = 42.6 Ω × I, about 55–160 V rms [calc]; 160 V rms is 226 V peak, a thin margin on 250 V. | none (DNP) |

## 5. Test points and silkscreen

| Item | Source checked | Result | Action |
|---|---|---|---|
| Rails reachable | test point list (`bringup.md`) | Both boards have VB, VRECT, SYS, BAT, +5V, VBUS_OUT, EN_G, +3V3 and two GND, plus QON, GAUGE_ALRT and BOOST_INACT. D10 (USB_CHG_1A5) is probed at R44 pin 1; TP11 gave way to R44. On the compact board TP4 is BAT_PACK (cell side of R46) and TP5 +5V_USB (U5 side of R45); BAT and +5V are probed at R46 pin 2 and R45 pin 1. | none |
| Labels | silkscreen | Before: no test point had a label, and no reference designators are printed. | **added** (`tools/preorder_fixes.py`): a net-name label beside each test point where it fits without touching pads, holes, other silk or parts, and nearer to its own point than to any other. dev: all 14 (TP2–TP9 and TP13 on the back, beside the loop's pad). compact: TP1, TP6, TP10, TP13, TP14; the others are in `img/compact_testpoints.png` and the table in `bringup.md`. |
| Voltage limits on silk (design_spec §5) | design_spec.md | Missing before. | **added on dev**: "VB<100V VRECT<24V". There is no room on compact. |
| Board name, variant, revision | silkscreen | The name and variant were there ("WPT-RX-NODE compact" / "dev"), the revision was not. | **added** "rev A 2026-12" on the back of both boards. |

## 6. Bring-up procedure

`docs/rx-node/bringup.md`. The order is: checks before power; a bench supply into VRECT; the overvoltage cut;
a bench supply into VB (switch, REJECT, cut); battery and charging; the USB-C output; then low field. Each step
gives its expected values.

## Open before ordering

1. R1–R3: the jumper current rating of C17888.
2. R8: stays 0603 (0805 and 1206 do not fit without rerouting). Pulse rating only matters if the bench shows repeated cycling at high VB; then fit ERJ-PA3F1001V on the same land.
3. Stock (JLC, 2026-12-23, for 5 assembled boards): every part has enough. Thin: Q1 DMP10H400SE 84 (need 5 + attrition), D7 SMAJ18A 373, L1/L2 74438356010 exactly 1,000 (no LCSC record; check on the JLC page). J5 is now the -120 (3,464).
4. J4 polarity: the DTP605068(PHR) drawing shows red/black but no pin numbers; pin 1 = + is my reading of it against JST's drawing. Check the first pack with a meter before plugging it in.
6. USB advertisement: done on 2026-12-23 (`tools/usb_chg.py`), not yet reviewed. CHG of U5 now goes to XIAO D10 (net USB_CHG_1A5) with R44 100 k to GND: 500 mA advertised by default, 1.5 A with D10 high; the 1.6–1.84 A limit is unchanged. On compact, U5 pin 3 was closed in by the +5V pins and copper on F and no via fitted west of U5 (VB and Q1 on B). Q1 moved 0.9 mm east on B, which opened a via site at (9.725, 40.79) between VB (0.5 mm kept) and Q1's pads, and between CC2 and USB_FAULT on In2; CHG then runs north on In3 to the D10 via. The USB_FAULT via moved 0.36 mm and the +5V feed on In3 turns 0.5 mm lower to keep 0.5 mm from Q1's gate pad. Q1's drain copper on B is 40.8 mm² (41.7 before), In3 and the 12 vias unchanged. On dev the same schematic change, with a via next to pin 3 and a Freerouting route on In2 and F. TP11 gave way to R44 on both boards. The earlier fixed-1.5 A board is commit d084e77.
