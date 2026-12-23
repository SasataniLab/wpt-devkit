#!/usr/bin/env python3
"""Parts of the receiver node: symbol, footprint, value, maker and part number (used by gen_sch.py).

Where each choice comes from (data sheet, section) is in docs/rx-node/parts.md. Discrete transistors carry a small
function pins(...) that maps their roles to the pin numbers of the symbol, so that gen_sch.py says what is meant
(gate, source, drain) and this file says how the package numbers it.
"""
YAGEO, MURATA, TDK, SAMSUNG = 'Yageo', 'Murata Electronics', 'TDK', 'Samsung Electro-Mechanics'
R0402, R0603, R1206 = 'Resistor_SMD:R_0402_1005Metric', 'Resistor_SMD:R_0603_1608Metric', 'Resistor_SMD:R_1206_3216Metric'
C0402, C0603, C0805, C1206, C1210 = ('Capacitor_SMD:C_0402_1005Metric', 'Capacitor_SMD:C_0603_1608Metric', 'Capacitor_SMD:C_0805_2012Metric',
                                     'Capacitor_SMD:C_1206_3216Metric', 'Capacitor_SMD:C_1210_3225Metric')


def r(value, mpn, fp=R0402, descr=''):
    return dict(sym='Device:R', fp=fp, value=value, mfr=YAGEO, mpn=mpn, descr=descr)


def c(value, mpn, fp=C0402, mfr=MURATA, descr=''):
    return dict(sym='Device:C', fp=fp, value=value, mfr=mfr, mpn=mpn, descr=descr)


def sot23_fet(g, s, d):
    """SOT-23 MOSFET: 1 gate, 2 source, 3 drain (symbol Q_xMOS_GSD)"""
    return {'1': g, '2': s, '3': d}


P = {
    # ---- resistors (Yageo RC series, 1 %); 0603 where a resistor sees VB (up to 60 V; 0603 is rated 75 V, 0402 50 V)
    'r0_0603': r('0R', 'RC0603JR-070RL', R0603),
    'r0_1206': r('0R', 'RC1206JR-070RL', R1206, descr='Cs land: 0 ohm jumper (Yageo RC1206 jumper, 2 A); a C0G capacitor of 250 V or more may replace it'),
    'r2k2_0603': r('2.2k', 'RC0603FR-072K2L', R0603),
    'r10k_0603': r('10k', 'RC0603FR-0710KL', R0603),
    'r10m_1206': r('10M 1%', 'RC1206FR-0710ML', R1206, descr='hysteresis of the over-voltage comparator (sees up to VB: 1206, 200 V)'),
    'r2m7': r('2.7M', 'RC0402FR-072M7L'),
    'r0_0402': r('0R', 'RC0402JR-070RL'),
    'r2r_0603': r('2R', 'RC0603FR-072RL', R0603),
    'r100r': r('100R', 'RC0402FR-07100RL'),
    'r2k2': r('2.2k', 'RC0402FR-072K2L'),
    'r3k0': r('3.0k 1%', 'RC0402FR-073KL'),
    'r4k7': r('4.7k', 'RC0402FR-074K7L'),
    'r4k7_0603': r('4.7k', 'RC0603FR-074K7L', R0603),
    'r5k23': r('5.23k 1%', 'RC0402FR-075K23L'),
    'r10k': r('10k', 'RC0402FR-0710KL'),
    'r30k1': r('30.1k 1%', 'RC0402FR-0730K1L'),
    'r47k_0603': r('47k', 'RC0603FR-0747KL', R0603),
    'r93k1': r('93.1k 1%', 'RC0402FR-0793K1L'),
    'r100k': r('100k', 'RC0402FR-07100KL'),
    'r100k_1': r('100k 1%', 'RC0402FR-07100KL'),
    'r100k_05': r('100k 0.5%', 'RT0402DRE07100KL', descr='REF of TPS25821: 100 k 0.5 %'),
    'r470k_0603': r('470k', 'RC0603FR-07470KL', R0603),
    'r750k': r('750k 1%', 'RC0402FR-07750KL'),
    'r1m': r('1M 1%', 'RC0402FR-071ML'),
    'r976k': r('976k 1%', 'RC0402FR-07976KL'),
    'r866k': r('866k 1%', 'RC0402FR-07866KL'),
    'r1k_0603': r('1k', 'RC0603FR-071KL', R0603),
    'r22k1': r('22.1k 1%', 'RC0402FR-0722K1L'),
    'r100r_0402': r('100R', 'RC0402FR-07100RL'),
    'r1k': r('1k', 'RC0402FR-071KL'),
    'r1m5_0603': r('1.5M 1%', 'RC0603FR-071M5L', R0603),
    'r2m2': r('2.2M', 'RC0402FR-072M2L'),
    'r3m3': r('3.3M', 'RC0402FR-073M3L'),
    # ---- capacitors
    'c100p': c('100p', 'GRM1555C1H101JA01D'),
    'c1n': c('1n', 'GRM155R71H102KA01D'),
    'c1n_50v_0402': c('1n 50V', 'GRM155R71H102KA01D'),
    'c10n_100v': c('10n 100V', 'C1608X7R2A103K080AA', C0603, mfr=TDK),
    'c10n': c('10n 50V', 'GRM155R71H103KA88D'),
    'c47n': c('47n 25V', 'GRM155R71E473KA88D'),
    'c100n': c('100n 50V', 'GRM155R71H104KE14D'),
    'c1u_25v': c('1u 25V', 'C1608X7R1E105K080AB', C0603, mfr=TDK),
    'c2u2_50v': c('2.2u 50V', 'GRM188R61H225KE11D', C0603),
    'c4u7_10v': c('4.7u 10V', 'GRM188R61A475KE15D', C0603),
    'c10u_25v': c('10u 25V', 'GRM21BR61E106KA73L', C0805),
    'c10u_35v': c('10u 35V', 'C2012X5R1V106K085AC', C0805, mfr=TDK),
    'c10u_50v': c('10u 50V', 'C3216X7R1H106K160AC', C1206, mfr=TDK),
    'c22u_10v': c('22u 10V', 'C2012X5R1A226M125AB', C0805, mfr=TDK),
    'c100u_6v3': c('100u 6.3V', 'GRM32ER60J107ME20L', C1210),
    'cp_0603': c('DNP', '', C0603, mfr='', descr='Cp land: C0G, 100 V or more, value from the coil'),
    # ---- connectors, jumpers, test points
    'coil_conn': dict(sym='Connector_Generic:Conn_01x02', fp='Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical', value='COIL',
                      mfr='', mpn='', no_bom=True, descr='Two plated holes, 2.54 mm: the coil wires soldered in (a pin header only for bench tests, not in the BOM)'),
    'batt_conn': dict(sym='Connector_Generic:Conn_01x02', fp='Connector_JST:JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical', value='BATT +/-',
                      mfr='JST', mpn='B2B-PH-K-S(LF)(SN)',
                      descr='Battery, 2-wire pack with a PHR-2 plug (DATA POWER DTP605068(PHR)): 1 = BAT+ (red), 2 = BAT- (black); check the pack with a meter'),
    'jumper': dict(sym='Jumper:SolderJumper_2_Open', fp='Jumper:SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm', value='JP', mfr='', mpn='', no_bom=True),
    'jumper_closed': dict(sym='Jumper:SolderJumper_2_Bridged', fp='Jumper:SolderJumper-2_P1.3mm_Bridged_RoundedPad1.0x1.5mm', value='JP', mfr='', mpn='',
                          no_bom=True, descr='Solder jumper closed by a copper strip; cut it to open'),
    'tp': dict(sym='Connector:TestPoint', fp='TestPoint:TestPoint_Pad_D1.0mm', value='TP', mfr='', mpn='', no_bom=True),
    'led': dict(sym='Device:LED', fp='LED_SMD:LED_0603_1608Metric', value='STAT', mfr='Kingbright', mpn='APTD1608LSURCK'),
    'usbc': dict(sym='Connector:USB_C_Receptacle_USB2.0_16P', fp='Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal',
                 value='USB-C', mfr='GCT', mpn='USB4105-GF-A-120', ds='https://gct.co/files/drawings/usb4105.pdf'),
    'max17048': dict(sym='WPT_RX:MAX17048', fp='Package_DFN_QFN:TDFN-8-1EP_2x2mm_P0.5mm_EP0.8x1.2mm', value='MAX17048', mfr='Analog Devices',
                     mpn='MAX17048G+T10', ds='https://www.analog.com/media/en/technical-documentation/data-sheets/MAX17048-MAX17049.pdf',
                     pins=lambda vdd, cell, gnd, sda, scl, alrt, qstrt, ctg: {'3': vdd, '2': cell, '4': gnd, '9': gnd, '8': sda, '7': scl,
                                                                               '5': alrt, '6': qstrt, '1': ctg}),
    'ovcomp': dict(sym='WPT_RX:TPS3701', fp='Package_TO_SOT_SMD:TSOT-23-6', value='TPS3701', mfr='Texas Instruments', mpn='TPS3701DDCR',
                   ds='https://www.ti.com/lit/ds/symlink/tps3701.pdf',
                   # TPS3701 (SBVS240C) has the pins, thresholds (VIT+ 400 mV, hysteresis 5.2 mV) and output senses of
                   # TLV6710DDCR (SNVSAV4B), which stays a drop-in alternative
                   # channel B: OUTB low when INB > 0.4 V. Channel A unused: INA to GND, OUTA open
                   pins=lambda vdd, gnd, sense, out: {'5': vdd, '2': gnd, '4': sense, '6': out, '3': gnd, '1': 'NC'},
                   div={'R13': 'r866k', 'R14': 'r22k1'}),
    # ---- small transistors and zeners (SOT-23: 1 G, 2 S, 3 D; SOD-323: 1 cathode)
    'q2': dict(sym='Transistor_FET:Q_NMOS_GSD', fp='Package_TO_SOT_SMD:SOT-23', value='BSS123', mfr='onsemi', mpn='BSS123',
               ds='https://www.onsemi.com/download/data-sheet/pdf/bss123-d.pdf', descr='N-MOSFET 100 V, 0.17 A', pins=lambda g, s, d: sot23_fet(g, s, d)),
    # AO3400A in place of DMN2041L-7 (JLCPCB had 2 of those): SOT-23, 1 G, 2 S, 3 D as the AOS outline shows it
    'q3': dict(sym='Transistor_FET:Q_NMOS_GSD', fp='Package_TO_SOT_SMD:SOT-23', value='AO3400A', mfr='Alpha & Omega Semiconductor', mpn='AO3400A',
               ds='https://www.aosmd.com/res/datasheets/AO3400A.pdf', descr='N-MOSFET 30 V, Vth 1.45 V max, 48 mohm max at 2.5 V',
               pins=lambda g, s, d: sot23_fet(g, s, d)),
    'z12': dict(sym='Device:D_Zener', fp='Diode_SMD:D_SOD-323', value='12V', mfr='onsemi', mpn='MM3Z12VT1G',
                ds='https://www.onsemi.com/download/data-sheet/pdf/mm3z2v4t1-d.pdf'),
    'z5v6': dict(sym='Device:D_Zener', fp='Diode_SMD:D_SOD-323', value='5.6V', mfr='onsemi', mpn='MM3Z5V6T1G',
                 ds='https://www.onsemi.com/download/data-sheet/pdf/mm3z2v4t1-d.pdf'),
    # ---- integrated circuits and modules (symbols drawn from the data sheets: tools/make_symbols.py)
    'xiao': dict(sym='WPT_RX:XIAO_nRF52840', fp='WPT_RX:XIAO_nRF52840_SMD', value='XIAO nRF52840', mfr='Seeed Technology',
                 mpn='102010448', ds='https://wiki.seeedstudio.com/XIAO_BLE/'),
    'bq25798': dict(sym='WPT_RX:BQ25798', fp='Package_DFN_QFN:Texas_RQM0029A_VQFN-29_4x4mm_P0.4mm', value='BQ25798', mfr='Texas Instruments',
                    mpn='BQ25798RQMR', ds='https://www.ti.com/lit/ds/symlink/bq25798.pdf'),
    'tps61235p': dict(sym='WPT_RX:TPS61235P', fp='WPT_RX:Texas_RWL0009A_VQFN-9_2.5x2.5mm', value='TPS61235P', mfr='Texas Instruments',
                      mpn='TPS61235PRWLR', ds='https://www.ti.com/lit/ds/symlink/tps61235p.pdf'),
    'tps25821': dict(sym='WPT_RX:TPS25821', fp='Package_SON:WSON-12-1EP_3x2mm_P0.5mm_EP1x2.65', value='TPS25821', mfr='Texas Instruments',
                     mpn='TPS25821DSSR', ds='https://www.ti.com/lit/ds/symlink/tps25821.pdf'),
    'lm66100': dict(sym='WPT_RX:LM66100', fp='Package_TO_SOT_SMD:SOT-363_SC-70-6', value='LM66100', mfr='Texas Instruments',
                    mpn='LM66100DCKR', ds='https://www.ti.com/lit/ds/symlink/lm66100.pdf'),
}
P['q4'] = P['q3']

# ---- power discretes (docs/rx-node/parts.md, section D)
P['q1'] = dict(sym='WPT_RX:DMP10H400SE', fp='Package_TO_SOT_SMD:SOT-223-3_TabPin2', value='DMP10H400SE', mfr='Diodes Incorporated',
               mpn='DMP10H400SE-13', ds='https://www.diodes.com/assets/Datasheets/DMP10H400SE.pdf',
               pins=lambda s, g, d: {'1': g, '2': d, '3': s})
P['bridge'] = dict(sym='Device:D_Schottky', fp='Diode_SMD:Nexperia_CFP3_SOD-123W', value='PMEG10020ELR', mfr='Nexperia', mpn='PMEG10020ELRX',
                   ds='https://assets.nexperia.com/documents/data-sheet/PMEG10020ELR.pdf', descr='Schottky 100 V 2 A, 42 pF at 4 V')
P['schottky_alt'] = dict(sym='Device:D_Schottky', fp='Diode_SMD:D_SOD-123F', value='DNP', mfr='', mpn='',
                         descr='lands for a low-forward-voltage Schottky in place of U7 (not fitted)')
P['tvs_vb'] = dict(sym='Device:D_Zener', fp='Diode_SMD:D_SMA', value='SMAJ58A', mfr='Vishay', mpn='SMAJ58A-E3/61',
                   ds='https://www.vishay.com/docs/88390/smaj50a.pdf', descr='TVS 58 V standoff, unidirectional')
P['tvs_vrect'] = dict(sym='Device:D_Zener', fp='Diode_SMD:D_SMA', value='SMAJ18A', mfr='Vishay', mpn='SMAJ18A-E3/61',
                      ds='https://www.vishay.com/docs/88390/smaj50a.pdf', descr='TVS 18 V standoff, unidirectional')
P['l_chg'] = dict(sym='Device:L', fp='Inductor_SMD:L_Wuerth_MAPI-4020', value='1uH', mfr='Wurth Elektronik', mpn='74438356010',
                  ds='https://www.we-online.com/components/products/datasheet/74438356010.pdf', descr='1 uH, Isat 5.3 A (-10 %), 4.1 x 4.1 x 2.1')
P['l_boost'] = dict(P['l_chg'])

# ---- current monitor (logger): INA3221, channel 1 the USB output, channel 2 the battery (docs/rx-node/parts.md, section 2.11)
P['ina3221'] = dict(sym='Power_Management:INA3221', fp='Package_DFN_QFN:Texas_RGV0016A_VQFN-16-1EP_4x4mm_P0.65mm_EP2.1x2.1mm', value='INA3221',
                    mfr='Texas Instruments', mpn='INA3221AIRGVR', ds='https://www.ti.com/lit/ds/symlink/ina3221.pdf')
P['rs20m'] = dict(sym='Device:R', fp=R1206, value='20m 1%', mfr='Panasonic', mpn='ERJ-8CWFR020V',
                  descr='current shunt 20 mohm 1 % 1 W 1206 (75 ppm/K): USB output, channel 1 of U8')
P['rs10m'] = dict(sym='Device:R', fp=R1206, value='10m 1%', mfr='Panasonic', mpn='ERJ-8CWFR010V',
                  descr='current shunt 10 mohm 1 % 1 W 1206 (75 ppm/K): battery, channel 2 of U8')
