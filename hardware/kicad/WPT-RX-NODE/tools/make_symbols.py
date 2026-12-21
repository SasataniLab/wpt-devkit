#!/usr/bin/env python3
"""Symbols of this board's integrated circuits and modules: writes lib/symbols/WPT_RX.kicad_sym
(run inside hardware/kicad/WPT-RX-NODE).

Each pin table is copied from the data sheet named next to it; docs/rx-node/parts.md repeats them with the nets.
Pin numbers here are the package's pin numbers, which are the pad numbers of the stock KiCad footprints named.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from symgen import Symbol, write_lib  # noqa: E402

S = []


def sym(name, ref, fp, ds, descr, pins, value=None):
    """pins: (number, name, type, side) or None for a gap; side L/R/T/B"""
    s = Symbol(name, ref=ref, value=value, footprint=fp, datasheet=ds, description=descr)
    for p in pins:
        if p[0] is None:
            s.gap(p[1])
        else:
            s.pin(*p)
    S.append(s)


# Seeed XIAO nRF52840 (Sense): pin numbers of Seeed's own symbol (castellations 1..14, pin 1 = D0 at the USB end);
# 15 / 16 are the battery pads on the back (BAT0 = +, GND0 = -). Seeed KiCad project V1.1, netlist read 2026-12-22.
sym('XIAO_nRF52840', 'U', 'WPT_RX:XIAO_nRF52840_SMD', 'https://wiki.seeedstudio.com/XIAO_BLE/',
    'Seeed Studio XIAO nRF52840 / nRF52840 Sense, soldered flat (castellated contacts, battery pads on the back)', [
        ('14', '5V(VBUS)', 'power_in', 'L'), ('15', 'BAT+', 'power_in', 'L'), ('12', '3V3', 'power_out', 'L'),
        (None, 'L'), ('13', 'GND', 'power_in', 'L'), ('16', 'BAT-', 'power_in', 'L'),
        ('1', 'D0/A0/P0.02', 'bidirectional', 'R'), ('2', 'D1/A1/P0.03', 'bidirectional', 'R'), ('3', 'D2/A2/P0.28', 'bidirectional', 'R'),
        ('4', 'D3/A3/P0.29', 'bidirectional', 'R'), ('5', 'D4/SDA/P0.04', 'bidirectional', 'R'), ('6', 'D5/SCL/P0.05', 'bidirectional', 'R'),
        ('7', 'D6/TX/P1.11', 'bidirectional', 'R'), ('8', 'D7/RX/P1.12', 'bidirectional', 'R'), ('9', 'D8/SCK/P1.13', 'bidirectional', 'R'),
        ('10', 'D9/MISO/P1.14', 'bidirectional', 'R'), ('11', 'D10/MOSI/P1.15', 'bidirectional', 'R')])

# TI TPS61235P, VQFN-HR RWL0009A (SLVSCK4A, section 6 pin functions); fixed 5.1 V: FB to VOUT, CC to AGND
sym('TPS61235P', 'U', 'WPT_RX:Texas_RWL0009A_VQFN-9_2.5x2.5mm', 'https://www.ti.com/lit/ds/symlink/tps61235p.pdf',
    'Synchronous boost converter, 5.1 V fixed, 8 A valley switch current limit, output current limit by CC, VQFN-HR 9 2.5 x 2.5', [
        ('3', 'VIN', 'power_in', 'L'), ('7', 'EN', 'input', 'L'), ('4', 'CC', 'passive', 'L'), ('8', 'INACT', 'open_collector', 'L'),
        ('2', 'SW', 'passive', 'R'), ('9', 'VOUT', 'power_out', 'R'), ('6', 'FB', 'input', 'R'),
        ('1', 'PGND', 'power_in', 'B'), ('5', 'AGND', 'power_in', 'B')])

# TI TPS25821, WSON-12 DSS0012B (SLVSE24C, section 6 pin functions); exposed pad = GND
sym('TPS25821', 'U', 'Package_SON:WSON-12-1EP_3x2mm_P0.5mm_EP1x2.65', 'https://www.ti.com/lit/ds/symlink/tps25821.pdf',
    'USB Type-C source controller with 1.84 A power switch, 1.5 A / default advertisement, WSON-12 3 x 2', [
        ('1', 'IN', 'power_in', 'L'), ('2', 'IN', 'power_in', 'L'), ('4', 'EN', 'input', 'L'), ('3', 'CHG', 'input', 'L'),
        ('8', 'REF', 'passive', 'L'),
        ('12', 'OUT', 'power_out', 'R'), ('9', 'CC1', 'bidirectional', 'R'), ('11', 'CC2', 'bidirectional', 'R'),
        ('5', '~{FAULT}', 'open_collector', 'R'), ('6', '~{SINK}', 'open_collector', 'R'), ('7', 'POL', 'open_collector', 'R'),
        ('10', 'GND', 'power_in', 'B'), ('13', 'GND', 'power_in', 'B')])

# TI BQ25798, VQFN-HR RQM0029A, no exposed pad (SLUSDV2C, table 5-1)
sym('BQ25798', 'U', 'Package_DFN_QFN:Texas_RQM0029A_VQFN-29_4x4mm_P0.4mm', 'https://www.ti.com/lit/ds/symlink/bq25798.pdf',
    'I2C buck-boost charger, 1-4 cells, 5 A, dual input selector (unused here), VQFN-HR 29 4 x 4', [
        ('2', 'VBUS', 'power_in', 'L'), ('3', 'VBUS', 'power_in', 'L'), ('9', 'VAC1', 'passive', 'L'), ('8', 'VAC2', 'passive', 'L'),
        ('11', 'ACDRV1', 'passive', 'L'), ('10', 'ACDRV2', 'passive', 'L'), ('29', 'PMID', 'passive', 'L'), (None, 'L'),
        ('6', 'D+', 'bidirectional', 'L'), ('7', 'D-', 'bidirectional', 'L'), ('13', 'CE', 'input', 'L'), ('17', 'ILIM_HIZ', 'input', 'L'),
        ('16', 'TS', 'input', 'L'), ('20', 'PROG', 'passive', 'L'), ('12', 'QON', 'input', 'L'),
        ('28', 'SW1', 'passive', 'R'), ('4', 'BTST1', 'passive', 'R'), ('26', 'SW2', 'passive', 'R'), ('19', 'BTST2', 'passive', 'R'),
        ('25', 'SYS', 'power_out', 'R'), ('22', 'BAT', 'passive', 'R'), ('23', 'BAT', 'passive', 'R'), ('18', 'BATP', 'input', 'R'),
        ('24', 'SDRV', 'passive', 'R'), ('5', 'REGN', 'power_out', 'R'), ('1', 'STAT', 'open_collector', 'R'),
        ('21', '~{INT}', 'open_collector', 'R'), ('15', 'SDA', 'bidirectional', 'R'), ('14', 'SCL', 'input', 'R'),
        ('27', 'GND', 'power_in', 'B')])

# Analog Devices (Maxim) MAX17048, TDFN-8 2 x 2 with exposed pad (data sheet rev 7, pin description p6); EP = pad 9
sym('MAX17048', 'U', 'Package_DFN_QFN:TDFN-8-1EP_2x2mm_P0.5mm_EP0.8x1.2mm', 'https://www.analog.com/media/en/technical-documentation/data-sheets/MAX17048-MAX17049.pdf',
    '1-cell fuel gauge with ModelGauge, I2C 0x36, TDFN-8 2 x 2', [
        ('3', 'VDD', 'power_in', 'L'), ('2', 'CELL', 'input', 'L'), ('1', 'CTG', 'passive', 'L'), ('6', 'QSTRT', 'input', 'L'),
        ('8', 'SDA', 'bidirectional', 'R'), ('7', 'SCL', 'input', 'R'), ('5', '~{ALRT}', 'open_collector', 'R'),
        ('4', 'GND', 'power_in', 'B'), ('9', 'EP', 'passive', 'B')])

# TI TPS3701, SOT-23-6 DDC (SBVS240C, pin functions; the same pins and thresholds as TLV6710): OUTB goes low when
# INB rises above 0.4 V
sym('TPS3701', 'U', 'Package_TO_SOT_SMD:TSOT-23-6', 'https://www.ti.com/lit/ds/symlink/tps3701.pdf',
    'Window comparator with 400 mV reference, 1.8-36 V supply, open-drain outputs, SOT-23-6', [
        ('5', 'VDD', 'power_in', 'L'), ('3', 'INA', 'input', 'L'), ('4', 'INB', 'input', 'L'),
        ('1', 'OUTA', 'open_collector', 'R'), ('6', 'OUTB', 'open_collector', 'R'),
        ('2', 'GND', 'power_in', 'B')])

# TI LM66100, SC-70-6 DCK (SNOSD17, pin functions). Drawn here rather than taken from the stock library so that ST,
# an open-drain status output that this board ties to GND as the data sheet asks for an unused ST, is passive for ERC.
sym('LM66100', 'U', 'Package_TO_SOT_SMD:SOT-363_SC-70-6', 'https://www.ti.com/lit/ds/symlink/lm66100.pdf',
    'Ideal diode, 1.5-5.5 V, 1.5 A, CE compared with VIN, SC-70-6', [
        ('1', 'VIN', 'power_in', 'L'), ('3', '~{CE}', 'input', 'L'), ('4', 'NC', 'no_connect', 'L'),
        ('6', 'VOUT', 'power_out', 'R'), ('5', 'ST', 'passive', 'R'),
        ('2', 'GND', 'power_in', 'B')])

# Diodes Inc. DMP10H400SE, SOT-223 (DS37841 Rev. 3-2, pin-out top view: 1 G, 2 D, 3 S, tab D; the stock footprint
# SOT-223-3_TabPin2 numbers the tab 2)
sym('DMP10H400SE', 'Q', 'Package_TO_SOT_SMD:SOT-223-3_TabPin2', 'https://www.diodes.com/assets/Datasheets/DMP10H400SE.pdf',
    'P-channel MOSFET -100 V, 0.30 ohm max at -4.5 V, 0.25 ohm max at -10 V, SOT-223', [
        ('3', 'S', 'passive', 'L'), ('1', 'G', 'input', 'L'),
        ('2', 'D', 'passive', 'R')])

if __name__ == '__main__':
    path = os.path.join('lib', 'symbols', 'WPT_RX.kicad_sym')
    write_lib(path, S)
    print('written', path, len(S), 'symbols')
