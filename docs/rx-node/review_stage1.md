# RX node: stage 1 schematic review (Fable)

Reviewed: commit 7e88473 (`out/pin_nets.csv`, `docs/rx-node/parts.md`, block images) plus a transient
simulation of the real receive-switch circuit (`hardware/kicad/WPT-RX-NODE/sim/gate/gate_tran.py`,
results in `final_sweep.txt` and `tvs18_sweep.txt`).

## Result

Polarity of every diode, zener, TVS and bridge, the Q1 orientation (S = VB, D = VRECT) and the IC pin
tables are consistent with the spec. ERC is clean. Five changes are required before layout is frozen.

## Required changes

| # | Change | Why |
|---|---|---|
| 1 | Cp lands C1 to C3: connect across the coil connector (COILx_A to COILx_B), not ACx to COILx_B | A capacitor at the bridge input adds to the diode capacitance. It stays in the tank when the DC side is open and reduces the frequency shift that the detune relies on. Order must be coil, Cp across coil, Cs in series, bridge. |
| 2 | R13 976k to 866k (trip 16.07 V instead of 18.07 V) | Overshoot above the trip point is 1 to 6 V depending on field strength. 16 V keeps the peak under the TVS breakdown in normal bang-bang operation. |
| 3 | R7 10k to 4.7k, R8 2.2k to 1k (0603 or larger for R8) | Faster turn-off of Q1. On-state gate drive is unchanged (9.9 V at VB 12 V, clamped by D5). |
| 4 | VRECT bulk: 4 x 10 uF 50 V (was 2) | Halves overshoot and the bang-bang ripple. The simulation assumes 20 uF effective under bias. |
| 5 | D7 SMAJ20A to SMAJ18A | Cold start in a strong field is caught only by this TVS, because the TLV6710 is blind for about 155 us after its VDD rises. SMAJ18A keeps the worst-case peak near 27 V (BQ25798 VBUS abs max 30 V). |

Layout note for Q1: give drain and source copper pours sized for 1 W. In an extreme field the bang-bang
loss in Q1 reaches 0.75 to 1.25 W average.

## Simulation summary (final values, one axis, coil 1 uH / 0.71 ohm, Cp 300 pF, Cs 253 pF)

| EMF peak | Load | VRECT min / max | Q1 loss avg | Note |
|---|---|---|---|---|
| 9 V | 6 W | 13.07 V steady | 0.03 W | Design point, no cycling |
| 9 V | 0.3 W | 14.2 / 16.1 V | 0 | Light load, slow cycling |
| 15 V | 6 W | 11.9 / 17.1 V | 0.18 W | Cycle 311 us |
| 15 V | 0.3 W | 13.5 / 17.4 V | 0 | |
| 25 V | 6 W | 10.1 / 19.3 V | 0.75 W | Coil loss 9.8 W: this field is far above need, TX must throttle |
| 40 V | 6 W | 9.3 / 22.4 V | 1.25 W | Stress case, VB peak 83 V |
| 25 V cold start | 0.05 W | peak 22.7 to 24.6 V (SMAJ18A min to max) | - | TVS takes one 9 mJ pulse, then the switch opens |
| 40 V cold start | 0.05 W | peak 25.5 to 27.4 V | - | TVS 28 mJ single pulse |

As built in stage 1 (18 V trip, 10k / 2.2k, 10 uF, SMAJ20A): EMF 25 V at light load reached 23.2 V and
cold start at 40 V reached 28.4 V with a typical TVS, 29.6 V with a maximum-tolerance one.

## Firmware notes (no hardware change)

- If EN_G_MON shows continuous cycling, the field is too strong: report it over BLE and assert REJECT.
- Write VINDPM after every plug-in and after every watchdog reset.
- TX side: ramp the field at start-up so that receivers do not cold start into full field.

## Accepted as is

- TPS25821 input bulk is about 50 uF effective against the 120 uF recommendation. Add one more 22 uF
  land on the `dev` variant only if space allows.
- TPS61022 inductor saturation 5.3 A against the 10 A fault limit.
- Models are generic (VDMOS fitted to data-sheet numbers), so the numbers above are estimates to be
  confirmed on the bench with a scope on VRECT and EN_G.

## Addendum: Q1 changed to DMP10H400SE (SOT-223)

Rerun with a model fitted to the DMP10H400SE data sheet (`sim/gate/gate_tran_dmp.py`, `dmp_sweep.txt`).
VRECT limits are unchanged (cold start peak 24.5 V at EMF 25 V, 27.2 V at 40 V). Q1 loss rises with the
higher on-resistance and gate charge: 0.07 W at the design point (EMF 9 V, 6 W), 0.35 W at EMF 15 V,
1.1 W at 25 V, 2.2 W at 40 V. SOT-223 on a drain pour handles about 1 W continuously, so the firmware
rule "continuous cycling on EN_G means assert REJECT" is required, not optional.

## Addendum 2 (2026-12-23): final values, extra cases

`sim/gate/gate_var.py` (final values: R7 4.7k, R8 1k, R13 866k, 20 uF, SMAJ18A, DMP10H400SE model), EMF 9 V, 6 W unless noted.

| Case | Result |
|---|---|
| Nominal | VRECT 12.95 V steady, Q1 0.07 W |
| Two idle axes on the same VB | no change |
| 20 nH in series with the bridge output | no change (13.03 V) |
| Diode Cj 42 pF instead of 75 pF | no change |
| Cs 270 pF (orderable value) | 13.5 V steady |
| Load step 6 W to 0.05 W | VRECT peaks 16.15 V, switch opens, no TVS conduction |
| EMF 25 V, three axes, 20 nH | VRECT 10.5 to 20.0 V, Q1 1.0 W |
| Cold start EMF 25 V, three axes, 20 nH | VRECT peak 24.4 V, single 7.9 mJ pulse in the TVS |
| Cp and Cs both -5 %, or L +/-10 % | constant-power 6 W load cannot be met; VRECT collapses to about 1 V in this model with Q1 partly on (1.4 to 2.2 W). The real load is the BQ25798, which holds VRECT at VINDPM instead; firmware must set VINDPM to 8 V or more so that Q1 stays fully on. Tuning Cs/Cp on the bench is required. |
