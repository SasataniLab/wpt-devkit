# WPT-RX-NODE: first power-on (not yet reviewed, not yet tried on a board)

Written before any board exists. The expected values come from the datasheets and from the
calculations in `parts.md`; nothing here has been measured. Tags: [DS] is from a datasheet, [calc] is a
calculation, [est] is an estimate.

Do the steps on the dev board first. Its test points are wire loops and every one has a label, some on the
back. On the compact board most test points are bare 1 mm pads without labels; use the maps
`img/compact_testpoints.png` and `img/dev_testpoints.png` and the table below.

## Test points

| Net | dev | compact (side, x, y in mm, from the top-left corner of the outline) | Expected in normal use |
|---|---|---|---|
| VB | TP1 | TP1 (B, 7.50, 60.75) | rectified coil output; 39–51 V open circuit at full field [calc], ≤ 93.6 V while D4 clamps [DS] |
| VRECT | TP2 | TP2 (F, 20.10, 28.00) | charger input; OV cut at 16.07 V typ (15.65–16.51) [calc] |
| SYS | TP3 | TP3 (B, 1.50, 46.50) | 3.5 V (SYSMIN) with no battery; battery + ~0.1 V with one [DS] |
| BAT | TP4 | R46 pin 2 (F, 9.65, 48.26); TP4 (B, 3.75, 49.00) is BAT_PACK, the cell side of R46 | about 2.5 V with no battery and charging off [DS]; BAT_PACK is the cell voltage, 0 V with no battery |
| +5V | TP5 | R45 pin 1 (F, 13.12, 42.75); TP5 (B, 1.50, 48.75) is +5V_USB, U5's supply after R45 | 5.1 V (TPS61235P, fixed) [DS]; +5V_USB is lower by I × 20 mΩ |
| VBUS_OUT | TP6 | TP6 (B, 3.75, 51.25) | 0 V with nothing plugged in; 5.1 V into a USB-C sink [DS] |
| EN_G | TP7 | TP7 (B, 1.25, 51.00) | 5.0–5.5 V while receiving (D6 clamp), 0 V when cut [est] |
| +3V3 | TP8 | TP8 (B, 3.50, 53.50) | 3.3 V (XIAO's regulator) |
| QON | TP9 | TP9 (B, 11.75, 20.05) | charger's ship-mode exit pin; leave alone |
| GAUGE_ALRT | TP10 | TP10 (F, 10.00, 52.60) | open drain; needs a pull-up to read |
| USB_CHG_1A5 | R44 pin 1 (no TP11) | R44 pin 1 (B, 7.50, 27.01) | XIAO D10 = CHG of U5; 0 V by default (R44 100 kΩ), 3.3 V when the firmware asks for 1.5 A |
| GND | TP12, TP13 | TP12 (B, 1.25, 53.25), TP13 (B, 3.50, 55.75) | |
| BOOST_INACT | TP14 | TP14 (F, 19.50, 36.75) | open drain; needs a 1 MΩ pull-up to read [DS] |

Dividers into the XIAO's ADC: VB_SENSE = VB / 31 (D1), VRECT_SENSE = VRECT / 11 (D0), EN_G_MON = 0.551 × EN_G (D3) [calc].

## 0. Before any power

1. Look at the polarity of D4 and D7 (SMA, band = cathode at VB and VRECT), of the twelve rectifier diodes
   (CFP3: band = cathode; D11/D21/D31 and D12/D22/D32 have their cathode on VB), of D5/D6 (band at VB and EN_G),
   and of the LED D8 (cathode at STAT).
2. JP1 as delivered (closed by its copper strip: 10 kΩ on TS), JP2 open. No battery, no coils, no USB on either
   connector.
3. With an ohmmeter to GND: VB, VRECT, SYS, BAT, +5V, VBUS_OUT and +3V3 must not read as a short. VB to GND
   reads about 3.1 MΩ (R4 + R5 + R6) once the meter's own voltage has charged the capacitors [calc].
4. Compact board, the XIAO (U6, fitted by hand): lay it flat on its footprint and solder the 14 castellations
   first. Then turn the board over and feed solder into the plated hole of the XIAO's battery + pad (the bare ring
   on B north of U2, `img/compact_bat_hole.png`) until it wets the module's pad through the hole. The module's
   battery − pad has no hole and stays unsoldered; nothing needs it (the XIAO's GND comes in by castellation 13).
   Before any power, with an ohmmeter: XIAO_BAT (the ring) to GND must not read as a short (a solder bridge to
   GND would short U7's output); it rises as the meter charges the capacitors on that net.

## 1. Bench supply into VRECT, no field

Supply into TP2 (VRECT) and TP12 (GND), current limit 100 mA, starting at 0 V.

- VB follows VRECT through Q1's body diode, about 0.5 V lower, until Q1 turns on; then VB ≈ VRECT.
- Ramp to 6 V, then to 12 V. Expected:
  - EN_G 5.0–5.5 V, rising with VB until D6 clamps [est]. Q1 is on; VB within about 0.1 V of VRECT.
  - SYS 3.5 V, BAT about 2.5 V. Charging is off (CE held high by R25) [DS]. TS reads about 59 % of REGN
    (R22, R23 and R24 through JP1: "normal", 25 °C) [calc].
  - +5V 5.1 V (the boost runs by default: R34 pulls EN up to SYS) [DS].
  - +3V3 3.3 V; XIAO powered from SYS through U7.
  - VBUS_OUT 0 V. TPS25821 switches on only when a USB-C sink is attached [DS].
  - The supply current depends on the XIAO's firmware; tens of mA at 12 V [est].
- With the XIAO running: read the charger over I2C (address 0x6B), the gauge (0x36) and, on the compact board,
  the current monitor (0x40, §7). Read VBUS from the
  charger's ADC and VRECT_SENSE from the XIAO's ADC. They should agree within a few percent.

## 2. Overvoltage cut (U1, TPS3701)

Still on the bench supply into VRECT, current limit 100 mA. Watch EN_G on TP7.

- Ramp VRECT slowly from 12 V to 17 V. EN_G drops to about 0 V at 15.65–16.51 V (16.07 V typical) [calc].
- Ramp back down. EN_G returns at about 14.6 V. With VRECT fed from the bench, VB ≈ 15.5 V, and R42 gives a
  hysteresis of about VB × 0.097 ≈ 1.5 V [calc].
- Do not go above 18 V. D7 (SMAJ18A) starts to conduct from 20 V and its standoff voltage is 18 V [DS].

## 3. Bench supply into VB: the switch Q1, REJECT and the cut

Supply into TP1 (VB) and GND, current limit 200 mA, with a 1 kΩ load on VRECT (TP2–GND). This stands in for the
bridge.

- Ramp VB from 0 V to 12 V. VRECT follows VB once EN_G is up, within about 0.1 V [est].
- REJECT: set XIAO D2 high in firmware. Expected: EN_G goes to 0 V, Q1 turns off, VRECT falls (the 1 kΩ load
  discharges the VRECT capacitors) [DS]. Set D2 low and VRECT comes back.
- Overvoltage with the source on VB: ramp VB to 17 V. VRECT follows up to about 16 V, then Q1 turns off. VRECT
  then falls to about 14.5 V, Q1 turns on again, and the cycle repeats. This is the hysteretic limit of the
  design, so expect a sawtooth on VRECT, not a fault.
- Keep VB at 18 V or less with a stiff bench supply. Each time Q1 turns on, VRECT jumps to VB, and U1 needs
  about 155 µs to respond [DS].
- With VB high, R8 (1 kΩ, 0603) takes (VB − 12 V)² / 1 kΩ for the moment Q1 takes to turn on [calc]. That is
  0.025 W at 17 V and 2.3 W at 60 V. A pulse of a few tens of µs is within a thick-film chip's short-time
  overload rating, but repeated cycling at high VB is not checked (parts.md #21, #33).

## 4. Battery and charging

- The pack: DATA POWER DTP605068(PHR), 3.7 V 2000 mAh, two wires with a JST PHR-2 plug, protection board
  (DW01 + 8205), no thermistor. Its data sheet (E-SPE-0307-04 ver 2.0): charge to 4.20 V, standard 0.2C
  (400 mA), at most 0.5C (1000 mA) continuous; discharge at most 1C (2 A); charge only at 0–45 °C.
- J4 is a JST B2B-PH-K: pin 1 = BAT+ (silk "+"), pin 2 = BAT− (silk "−"). The pack's drawing shows red (+) and
  black (−) but no pin numbers, and 2-pin PH packs are made both ways round. Before plugging the first pack in,
  measure the plug with a meter: + must meet the pin marked "+". If it is the other way round, swap the two
  contacts in the PHR-2 housing (lift each latch and pull the wire out), never the board.
- With the fixed 10 kΩ (JP1 closed) the charger sees 25 °C at all times and does no temperature checks. For a
  pack with a 10 kΩ NTC (103AT): cut the strip of JP1 and solder the thermistor wire to JP1 pad 1 (TS); the
  thermistor goes from TS to BAT−.
- BAT reads the cell voltage, and SYS reads the cell voltage plus about 0.1 V (at least 3.5 V) [DS].
- Enable charging: XIAO D9 (CHG_EN) high, or close JP2. With VRECT 12 V from the bench (current limit 1.5 A),
  the charge current is at most 1 A (the default ICHG), and the input current is at most 2 A (ILIM_HIZ,
  1.73–2.12 A) [calc]. 1 A is the DTP605068's maximum (0.5C) and 2C for a 500 mAh pack.
- Firmware, before it sets CHG_EN high: write ICHG = 250 mA (the default for any pack; raise it only for a
  larger one, at most 0.5C of the pack), then either set WATCHDOG = 0 (off) or set STOP_WD_CHG = 1 and write
  WD_RST well within 40 s. If the watchdog expires, every register returns to its default, ICHG back to 1 A (the
  1-cell default of the 3.0 kΩ PROG, data sheet table 7-2), while EN_CHG stays as it was [DS].
- Before the firmware runs, nothing charges: R25 holds CE at REGN, and the BQ25798 charges only with CE low and
  EN_CHG = 1 [DS]. R26 holds CHG_EN low while the XIAO is in reset or not fitted. STAT (D8) lights while charging [DS].
- Never enable charging with no battery (JP1 is closed by default, so TS does not stop it): SYS and BAT
  oscillate [DS].

## 5. USB-C output (J5)

- Connect a USB-C sink, for example an electronic load behind a USB-C trigger or a phone. VBUS_OUT is 5.1 V. The
  sink sees the USB default current (500 mA) advertised on CC: CHG of U5 is held low by R44 while XIAO D10 is not
  driven, also with no XIAO fitted. D10 high advertises 1.5 A; check both with the sink's CC readout or a USB-C
  meter. The current limit is 1.6–1.84 A either way, 1.72 A typical [DS]. The advertisement is an upper bound: a
  USB 2.0 device draws only what it needs. Advertise 1.5 A only with a pack that can give it (about 2.4 A from the
  battery at 3.5 V); with a 500 mAh pack keep D10 low.
- The output stays on from the battery alone, with or without the field: the boost runs by default (R34) and
  nothing in hardware ties it to the received power. Check this with the bench supply off and a charged pack on J4.
- Optional firmware control: stop the boost with XIAO D8 (BOOST_OFF) high, for example at low battery. +5V falls to 0 V, because the TPS61235P disconnects its output in
  shutdown [DS]. TPS25821 then switches VBUS_OUT off.

## 6. Low field

Only after steps 1–5 pass.

- The coil boards go on J1–J3 (1 = coil A, 2 = coil B). The series capacitor Cs goes at R1–R3 in place of the
  0 Ω (1206, C0G, 630 V). The parallel capacitor Cp goes at C1–C3 (0603, C0G, 250 V or more). Two starting
  points for a 1 µH coil at 6.78 MHz (`preorder_audit.md` §4):
  - A, matched (default): Cp 300 pF (KEMET C0603C301JAGACAUTO, LCSC C1864761, 250 V) and Cs 270 pF (Murata
    GRM31A5C2J271JW01D, 630 V). The simulated point is Cp 300 pF + Cs 253 pF (`sim/README.md`); 270 pF is the
    nearest 630 V part found.
  - B, series only: Cs 560 pF (Murata GRM31A5C2J561JW01D, 630 V), Cp not fitted.
  - Worst case: Cs carries about 120 V rms at 1.3 A coil current and up to about 350 V rms (495 V peak) at
    3.7 A. Cp sees the coil voltage, about 55–160 V rms (up to 226 V peak, close to 250 V: keep the coil
    current low until the voltage is measured).

  Tune by measurement.
- Lowest transmitter power first, VRECT loaded with 1 kΩ, no battery. Watch VB (TP1) on a scope with a 10:1
  probe: VB must stay well below 60 V. Raise the power in steps.
- REJECT with field: D2 high. EN_G goes to 0 V, VRECT falls, and VB rises to the open-circuit voltage. VB must
  stay below the 64.4 V breakdown of D4 at the field level used [DS].
- OV with field: raise the field until VRECT reaches about 16 V. The cut and the return should match step 3.

## 7. Current monitor (compact board only)

U8 (INA3221, I2C address 0x40) logs two currents and two voltages. The dev board does not have it: its TP4 is BAT
and its TP5 is +5V.

| Channel | Shunt | IN+ / IN− | Current positive when | Bus voltage (at IN−) | 1 LSB | Offset (max) |
|---|---|---|---|---|---|---|
| 1 | R45 20 mΩ | +5V / +5V_USB | current flows to the USB-C output (U5) | +5V_USB, U5's supply | 2 mA | ±4 mA |
| 2 | R46 10 mΩ | BAT_PACK / BAT | the battery discharges; negative while it charges | BAT, the charger side | 4 mA | ±8 mA |
| 3 | not used | open / GND | | | | |

- Registers [DS]: configuration 00h (reset 7127h); shunt voltage 01h / 03h / 05h and bus voltage 02h / 04h / 06h for
  channels 1 / 2 / 3; manufacturer ID FEh = 5449h ("TI"), die ID FFh = 3220h. Read these two IDs first.
- Write 00h = 6127h: channel 3 off (CH3en = 0), the rest as after reset (average of 1, 1.1 ms conversions,
  shunt and bus continuous). For a quieter log, raise AVG (bits 11–9) instead of averaging in firmware.
- Shunt registers: 16-bit two's complement, the value in bits 15–3. Shift right by 3 (keeping the sign), then
  × 40 µV. Current = that / R: channel 1 = n × 2 mA, channel 2 = n × 4 mA. Bus registers: bits 15–3 as well,
  n × 8 mV.
- Accuracy: the offset (±80 µV, ±4 mA / ±8 mA) dominates at small currents; the 1 % of the shunts and the 0.25 %
  gain error at large ones. Currents under a few mA read as noise, as intended. Zero the offset in firmware if
  needed: read with no load (USB unplugged; battery with charging off and the XIAO on the bench supply).
- What is not on U8: the rectified side. VRECT and VB are read by the XIAO's ADC (VRECT_SENSE, VB_SENSE); the
  input current (IBUS), VBUS, VBAT and VSYS by the BQ25798's own ADC (enable it in its ADC control register; see
  its data sheet for the register map). The BQ25798 also reports IBAT; it should agree with channel 2 to within
  their offsets.
- Check: with a pack on J4 and the bench supply off, an electronic load on the USB-C output at 0.5 A. Channel 1
  about +0.5 A; channel 2 about +(5.1 V × 0.5 A) / (cell voltage × boost efficiency), roughly +0.8 A at 3.7 V
  [calc]. Then supply VRECT, enable charging at 250 mA with the USB load off: channel 2 about −250 mA (the charger
  regulates the battery current itself; the XIAO's draw comes from VRECT through SYS).
- Voltage between the meter points: R46 pin 1 (BAT_PACK) to pin 2 (BAT) is I × 10 mΩ, 25 mV at 2.5 A; R45 pin 1
  to pin 2 is I × 20 mΩ, 30 mV at 1.5 A.
- The charger senses the battery at BAT, not at the cell: while charging at 1 A the cell sits about 11 mV under
  BAT (R46 and its copper). The error is on the safe side and goes away as the charge current tapers.

