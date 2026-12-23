#!/usr/bin/env python3
"""Schematic of the receiver node (run inside hardware/kicad/WPT-RX-NODE): writes WPT-RX-NODE.kicad_sch and
out/pin_nets.csv.

Specification: docs/rx-node/design_spec.md (v0.1). Parts, the data sheet facts behind every value and the pin
tables: docs/rx-node/parts.md. The drawing is made by net names (tools/netsheet.py): each pin carries a short wire
and the label of its net. Blocks, left to right and top to bottom:

  1 coil inputs and rectifiers (three axes)       2 receive switch Q1 and its control node EN_G
  3 over-voltage comparator, VRECT                4 charger BQ25798, battery, fuel gauge
  5 5 V boost and USB-C output                    6 XIAO nRF52840 and its supply
  7 test points
"""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import netsheet  # noqa: E402
import schgen  # noqa: E402
from parts import P  # noqa: E402

PRJ = 'WPT-RX-NODE'
sh = schgen.Sheet(PRJ, 'WPT receiver node', '2026-12-22', '0.1', paper='A1', local_dir='lib/symbols',
                  comment='docs/rx-node/design_spec.md v0.1; parts and pin tables in docs/rx-node/parts.md')
ns = netsheet.NetSheet(sh)


def part(key, ref, nets, value=None, dnp=False, note=None, rot=0):
    """place the part P[key]; nets: {pin: net}"""
    p = P[key]
    fields = {'Footprint': p['fp'], 'Manufacturer': p.get('mfr', ''), 'Manufacturer Part Number': p.get('mpn', '')}
    if p.get('ds'):
        fields['Datasheet'] = p['ds']
    if p.get('descr'):
        fields['Description'] = p['descr']
    if note:
        fields['Assembly Note'] = note
    # test points and solder jumpers are copper only: out of the bill of materials, as their footprints are
    return ns.part(p['sym'], ref, value or p['value'], nets, fields=fields, dnp=dnp, rot=rot, in_bom=not p.get('no_bom'))


def two(key, ref, a, b, value=None, dnp=False, note=None):
    """two-pin part from net a (pin 1) to net b (pin 2)"""
    return part(key, ref, {'1': a, '2': b}, value=value, dnp=dnp, note=note)


def diode(key, ref, anode, cathode, dnp=False, note=None):
    return part(key, ref, {'1': cathode, '2': anode}, dnp=dnp, note=note)


# ------------------------------------------------------------------ 1 coil inputs and rectifiers
ns.block('1  Coil inputs (X, Y, Z) and rectifiers -> VB', 20, 20, 180)
for n, ax in enumerate('XYZ', 1):
    a, b, ac = 'COIL%s_A' % ax, 'COIL%s_B' % ax, 'AC%s' % ax
    part('coil_conn', 'J%d' % n, {'1': a, '2': b}, value='COIL_%s' % ax)
    two('r0_1206', 'R%d' % n, a, ac, value='0R', note='Cs of axis %s: 0 ohm jumper (2 A) by default; a C0G capacitor of 250 V or more may replace it' % ax)
    two('cp_0603', 'C%d' % n, a, b, value='DNP', dnp=True, note='Cp of axis %s across the coil terminals (before Cs): not fitted by default (C0G, 100 V or more)' % ax)
    for k, (an, ca) in enumerate(((ac, 'VB'), (b, 'VB'), ('GND', ac), ('GND', b))):
        diode('bridge', 'D%d' % (10 * n + k + 1), an, ca)
two('c10n_100v', 'C4', 'VB', 'GND')
diode('tvs_vb', 'D4', 'GND', 'VB')
two('r1m5_0603', 'R4', 'VB', 'VB_DIV')
two('r1m5_0603', 'R5', 'VB_DIV', 'VB_SENSE')
two('r100k', 'R6', 'VB_SENSE', 'GND')
two('c1n', 'C5', 'VB_SENSE', 'GND')

# ------------------------------------------------------------------ 2 receive switch
ns.block('2  Receive switch: Q1 opens VB -> VRECT; EN_G low = open', 210, 20, 180)
part('q1', 'Q1', P['q1']['pins'](s='VB', g='Q1_G', d='VRECT'))
two('r4k7_0603', 'R7', 'VB', 'Q1_G')
diode('z12', 'D5', 'Q1_G', 'VB')
two('r1k_0603', 'R8', 'Q1_G', 'Q2_D')
part('q2', 'Q2', P['q2']['pins'](g='EN_G', s='GND', d='Q2_D'))
two('r470k_0603', 'R9', 'VB', 'EN_G')
diode('z5v6', 'D6', 'GND', 'EN_G')
two('c1n', 'C6', 'EN_G', 'GND', note='C_EN: delay of the recovery, to be tuned on the bench')
part('q3', 'Q3', P['q3']['pins'](g='REJECT', s='GND', d='EN_G'))
two('r100k', 'R10', 'REJECT', 'GND')
two('r2m2', 'R11', 'EN_G', 'EN_G_MON')
two('r2m7', 'R12', 'EN_G_MON', 'GND')

# ------------------------------------------------------------------ 3 over-voltage comparator and VRECT
ns.block('3  VRECT: over-voltage comparator (trip 16 V), TVS, capacitors, sense', 400, 20, 170)
part('ovcomp', 'U1', P['ovcomp']['pins'](vdd='OV_VDD', gnd='GND', sense='OV_SENSE', out='EN_G'))
two('r100r', 'R40', 'VRECT', 'OV_VDD', note='TPS3701 data sheet (as TLV6710 section 10): 100 ohm + 10 nF ahead of VDD when the supply slews faster than 1 V/us')
two('c10n', 'C40', 'OV_VDD', 'GND')
for r, (a, b) in zip(('R13', 'R14'), (('VRECT', 'OV_SENSE'), ('OV_SENSE', 'GND'))):
    two(P['ovcomp']['div'][r], r, a, b)
two('r10m_1206', 'R42', 'Q2_D', 'OV_SENSE', note='hysteresis: while Q1 is off, Q2_D sits at VB and lifts INB (about 1.7 V at VRECT)')
diode('tvs_vrect', 'D7', 'GND', 'VRECT')
two('c10u_50v', 'C7', 'VRECT', 'GND')
two('c10u_50v', 'C8', 'VRECT', 'GND')
two('c10u_50v', 'C41', 'VRECT', 'GND')
two('c10u_50v', 'C42', 'VRECT', 'GND')
two('c100n', 'C9', 'VRECT', 'GND')
two('c100n', 'C10', 'VRECT', 'GND', note='0.1 uF at the VBUS pins of U2')
two('r2r_0603', 'R15', 'VRECT', 'VRECT_SNB', dnp=True, note='input snubber of BQ25798 (data sheet 8.2.2: 2 ohm + 2.2 uF for hot plugging above 15 V); not fitted')
two('c2u2_50v', 'C11', 'VRECT_SNB', 'GND', dnp=True, note='see R15')
two('r1m', 'R16', 'VRECT', 'VRECT_SENSE')
two('r100k', 'R17', 'VRECT_SENSE', 'GND')
two('c1n', 'C12', 'VRECT_SENSE', 'GND')

# ------------------------------------------------------------------ 4 charger, battery, fuel gauge
ns.block('4  Charger BQ25798 (1 cell), battery, fuel gauge MAX17048', 20, 240, 270)
part('bq25798', 'U2', {
    '2': 'VRECT', '3': 'VRECT', '9': 'VRECT', '8': 'VRECT', '11': 'GND', '10': 'GND', '29': 'PMID',
    '6': 'CHG_DP', '7': 'CHG_DM', '13': 'CHG_CE', '17': 'ILIM_HIZ', '16': 'TS', '20': 'PROG', '12': 'QON',
    '28': 'SW1', '4': 'BTST1', '26': 'SW2', '19': 'BTST2', '25': 'SYS', '22': 'BAT', '23': 'BAT', '18': 'BATP',
    '24': 'SDRV', '5': 'REGN', '1': 'STAT', '21': 'CHG_INT', '15': 'SDA', '14': 'SCL', '27': 'GND'})
part('l_chg', 'L1', {'1': 'SW1', '2': 'SW2'})
two('c47n', 'C13', 'BTST1', 'SW1')
two('c47n', 'C14', 'BTST2', 'SW2')
two('c4u7_10v', 'C15', 'REGN', 'GND')
for i in range(3):
    two('c10u_35v', 'C%d' % (16 + i), 'PMID', 'GND')
two('c100n', 'C19', 'PMID', 'GND')
for i in range(5):
    two('c10u_25v', 'C%d' % (20 + i), 'SYS', 'GND')
two('c100n', 'C25', 'SYS', 'GND')
two('c10u_25v', 'C26', 'BAT', 'GND')
two('c10u_25v', 'C27', 'BAT', 'GND')
two('c1n_50v_0402', 'C28', 'SDRV', 'GND', note='ship FET not used: 1 nF 50 V 0402 (data sheet table 5-1)')
two('r100r', 'R18', 'BATP', 'BAT')
two('r3k0', 'R19', 'PROG', 'GND', note='PROG 3.0 k 1 %: 1 cell, 1.5 MHz (table 7-1)')
two('r93k1', 'R20', 'REGN', 'ILIM_HIZ')
two('r100k_1', 'R21', 'ILIM_HIZ', 'GND')
two('r5k23', 'R22', 'REGN', 'TS')
two('r30k1', 'R23', 'TS', 'GND')
part('jumper_closed', 'JP1', {'1': 'TS', '2': 'TS_FIX'}, value='TS 10k', note='closed: the fixed 10 k stands in for the thermistor (TS 58.9 % of REGN). For a pack with a 10 k NTC: cut JP1, NTC from pad 1 (TS) to BAT-')
two('r10k', 'R24', 'TS_FIX', 'GND')
two('r10k', 'R25', 'REGN', 'CHG_CE')
part('q4', 'Q4', P['q4']['pins'](g='CHG_EN', s='GND', d='CHG_CE'))
two('r100k', 'R26', 'CHG_EN', 'GND')
part('jumper', 'JP2', {'1': 'CHG_CE', '2': 'GND'}, value='CHARGE', note='close to charge without the MCU')
two('r0_0402', 'R27', 'CHG_DP', 'CHG_DM', note='D+ shorted to D-: the input looks like a dedicated charger (BC1.2), the limit is ILIM_HIZ')
two('r2k2', 'R28', 'REGN', 'STAT_LED')
diode('led', 'D8', 'STAT_LED', 'STAT')
two('r10k', 'R29', '+3V3', 'CHG_INT')
two('r4k7', 'R30', '+3V3', 'SDA')
two('r4k7', 'R31', '+3V3', 'SCL')
two('r1m', 'R43', '+3V3', 'GND', note='holds +3V3, I2C and the pull-up nets at 0 V when no XIAO is fitted')
part('batt_conn', 'J4', {'1': 'BAT_PACK', '2': 'GND'})
two('rs10m', 'R46', 'BAT_PACK', 'BAT', note='battery shunt at J4 pin 1: discharge reads positive on channel 2 of U8, charge negative')
part('max17048', 'U3', P['max17048']['pins'](vdd='BAT', cell='BAT', gnd='GND', sda='SDA', scl='SCL', alrt='GAUGE_ALRT', qstrt='GND', ctg='GND'))
two('c100n', 'C29', 'BAT', 'GND')

# ------------------------------------------------------------------ 5 boost and USB-C output
ns.block('5  5.1 V boost TPS61235P and USB-C source TPS25821 (1.5 A)', 300, 240, 270)
# fixed 5.1 V version: FB to VOUT; CC to AGND turns the output current limit off (TPS25821 limits the port);
# INACT (open drain: low while the converter is active, open at light load; no pull-up fitted) to a test point
part('tps61235p', 'U4', {'3': 'SYS', '7': 'BOOST_EN', '2': 'SW_B', '9': '+5V', '6': '+5V', '4': 'GND', '5': 'GND', '1': 'GND',
                         '8': 'BOOST_INACT'})
part('l_boost', 'L2', {'1': 'SYS', '2': 'SW_B'})
two('c10u_25v', 'C30', 'SYS', 'GND', note='input capacitor of U4, next to its VIN pin')
for i in range(3):
    two('c22u_10v', 'C%d' % (32 + i), '+5V', 'GND')
two('c100u_6v3', 'C35', '+5V', 'GND', note='bulk at IN of U5 (TPS25821 data sheet recommends 120 uF or more)')
two('r1m', 'R34', 'SYS', 'BOOST_EN')
part('q4', 'Q5', P['q4']['pins'](g='BOOST_OFF', s='GND', d='BOOST_EN'))
two('r100k', 'R35', 'BOOST_OFF', 'GND')
two('rs20m', 'R45', '+5V', '+5V_USB', note='USB output shunt between the boost output and IN of U5: channel 1 of U8')
part('tps25821', 'U5', {'1': '+5V_USB', '2': '+5V_USB', '4': '+5V_USB', '3': 'USB_CHG_1A5', '8': 'USB_REF', '12': 'VBUS_OUT', '9': 'CC1', '11': 'CC2',
                        '5': 'USB_FAULT', '6': 'NC', '7': 'NC', '10': 'GND', '13': 'GND'})
two('c100n', 'C36', '+5V', 'GND', note='0.1 uF at IN of U5')
two('r100k_05', 'R36', 'USB_REF', 'GND')
two('c1u_25v', 'C37', 'VBUS_OUT', 'GND')
two('r100k', 'R37', '+3V3', 'USB_FAULT')
two('r100k', 'R44', 'USB_CHG_1A5', 'GND', note='CHG of U5: low (default) = USB default 500 mA advertised, XIAO D10 high = 1.5 A')
part('usbc', 'J5', {'A1': 'GND', 'A12': 'GND', 'B1': 'GND', 'B12': 'GND', 'A4': 'VBUS_OUT', 'A9': 'VBUS_OUT', 'B4': 'VBUS_OUT', 'B9': 'VBUS_OUT',
                    'A5': 'CC1', 'B5': 'CC2', 'A6': 'USB_DP', 'B6': 'USB_DP', 'A7': 'USB_DM', 'B7': 'USB_DM', 'A8': 'NC', 'B8': 'NC', 'SH': 'GND'},
     value='OUT 5V 1.5A')
two('r0_0402', 'R38', 'USB_DP', 'USB_DM', note='D+ shorted to D- at the receptacle: dedicated charging port')

# current monitor (logger), I2C address 0x40 (A0 to GND); compact board only: dev keeps its schematic of 2026-12-23
# without U8, R45, R46, C43 (variants.CONFIG['dev']['sch_frozen']).
# Inputs: channel 1 IN+ boost side, IN- U5 side (bus voltage = the supply of U5; USB current positive); channel 2
# IN+ pack side, IN- charger side (bus voltage = BAT; discharge positive, charge negative). Kelvin tracks from the
# shunt pads. Not on VRECT: the inputs stop at 26 V.
# Channel 3 unused (data sheet SBOS576, power-valid alert: unused IN+ floating; IN- here to GND, as the power-valid output is not used); disable it.
part('ina3221', 'U8', {'12': '+5V', '11': '+5V_USB', '15': 'BAT_PACK', '14': 'BAT', '2': 'NC', '1': 'GND',
                       '4': '+3V3', '3': 'GND', '17': 'GND', '5': 'GND', '6': 'SCL', '7': 'SDA', '16': '+3V3',
                       '8': 'NC', '9': 'NC', '10': 'NC', '13': 'NC'}, note='current monitor, I2C 0x40')
two('c100n', 'C43', '+3V3', 'GND', note='VS of U8')

# ------------------------------------------------------------------ 6 XIAO
ns.block('6  XIAO nRF52840 and its supply (LM66100 off while the XIAO USB is plugged)', 590, 20, 230)
part('xiao', 'U6', {'1': 'VRECT_SENSE', '2': 'VB_SENSE', '3': 'REJECT', '4': 'EN_G_MON', '5': 'SDA', '6': 'SCL', '7': 'CHG_INT',
                    '8': 'USB_FAULT', '9': 'BOOST_OFF', '10': 'CHG_EN', '11': 'USB_CHG_1A5', '12': '+3V3', '13': 'GND',
                    '14': 'XIAO_5V', '15': 'XIAO_BAT', '16': 'GND'})
part('lm66100', 'U7', {'1': 'SYS', '2': 'GND', '3': 'XIAO_CE', '4': 'NC', '5': 'GND', '6': 'XIAO_BAT'})
two('r1k', 'R41', 'XIAO_5V', 'XIAO_CE', note='limits current into CE of U7 (abs. max. 6 V) on a USB overshoot')
two('r100k', 'R39', 'XIAO_CE', 'GND', note='keeps CE of U7 low when the XIAO is not fitted')
diode('schottky_alt', 'D9', 'SYS', 'XIAO_BAT', dnp=True, note='alternative to U7 (lands only)')
two('c1u_25v', 'C38', 'SYS', 'GND', note='input capacitor of U7')
two('c1u_25v', 'C39', 'XIAO_BAT', 'GND', note='output capacitor of U7')

# ------------------------------------------------------------------ 7 test points
ns.block('7  Test points', 590, 240, 230)
# TP4: the pack side of R46 (the cell at J4); TP5: the supply of U5 (after R45)
for i, net in enumerate(('VB', 'VRECT', 'SYS', 'BAT_PACK', '+5V_USB', 'VBUS_OUT', 'EN_G', '+3V3', 'QON', 'GAUGE_ALRT', None, 'GND', 'GND', 'BOOST_INACT')):
    if net is None:       # TP11 (D10) gave way to R44, whose pad 1 is the probe point
        continue
    part('tp', 'TP%d' % (i + 1), {'1': net}, value=net)

need = ns.flags(600, 360)
sh.write(PRJ + '.kicad_sch')
os.makedirs('out', exist_ok=True)
with open('out/pin_nets.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['ref', 'pin', 'pin_name', 'net'])
    for row in sorted(ns.table, key=lambda r: (r[0][:1], int(''.join(c for c in r[0] if c.isdigit()) or 0), r[0], r[1])):
        w.writerow(row)
print('written', PRJ + '.kicad_sch with', len(sh.refs), 'symbols; PWR_FLAG on', need)
