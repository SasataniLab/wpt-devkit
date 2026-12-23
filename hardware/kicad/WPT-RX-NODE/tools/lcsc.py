"""JLCPCB / LCSC part numbers for the BOM, by the manufacturer part number of the schematic.
Read from the JLCPCB parts index (jlcparts, built 2026-12-22) and checked on each LCSC product page on 2026-12-22;
the active parts from docs/rx-node/stock_jlcpcb.md. Stock moves quickly: check again on the day of ordering.
For resistors and capacitors a JLCPCB Basic part is taken where value, package, tolerance, voltage and dielectric
match or are better; the 100 V and 50 V capacitors keep their voltage and X7R/X5R dielectric.
Each entry: MPN -> (LCSC number, maker and part JLCPCB places, class, note)."""

LCSC = {
    # capacitors
    'C1608X7R2A103K080AA': ('C342523', 'TDK C1608X7R2A103KT000N', 'Extended', 'same TDK part, new code; 100 V X7R'),
    'GRM155R71H102KA01D': ('C1523', 'FH 0402B102K500NT', 'Basic', '1 nF 50 V X7R 0402'),
    'C3216X7R1H106K160AC': ('C89632', 'Samsung CL31B106KBHNNNE', 'Extended', '10 uF 50 V X7R 1206; the TDK part is not stocked'),
    'GRM155R71H104KE14D': ('C307331', 'Samsung CL05B104KB54PNC', 'Basic', '100 nF 50 V X7R 0402'),
    'GRM188R61H225KE11D': ('C162273', 'Murata GRM188R61H225KE11D', 'Extended', 'same part; DNP'),
    'GRM155R71E473KA88D': ('C77017', 'Murata GRM155R71E473KA88D', 'Extended', 'same part'),
    'GRM188R61A475KE15D': ('C19666', 'Samsung CL10A475KO8NNNC', 'Basic', '4.7 uF 16 V X5R 0603'),
    'C2012X5R1V106K085AC': ('C440198', 'Murata GRM21BR61H106KE43L', 'Basic', '10 uF 50 V X5R 0805, 1.25 mm high'),
    'GRM21BR61E106KA73L': ('C15850', 'Samsung CL21A106KAYNNNE', 'Basic', '10 uF 25 V X5R 0805'),
    'C2012X5R1A226M125AB': ('C45783', 'Samsung CL21A226MAQNNNE', 'Basic', '22 uF 25 V X5R 0805'),
    'GRM32ER60J107ME20L': ('C88154', 'Murata GRM32ER60J107ME20L', 'Extended', 'same part'),
    'C1608X7R1E105K080AB': ('C76619', 'TDK C1608X7R1E105KT000N', 'Extended', 'same TDK part, new code; X7R'),
    'GRM155R71H103KA88D': ('C15195', 'Samsung CL05B103KB5NNNC', 'Basic', '10 nF 50 V X7R 0402'),
    # resistors
    'RC1206JR-070RL': ('C17888', 'Uniroyal 1206W4F0000T5E', 'Basic', '0 ohm 1206 jumper'),
    'RC0603FR-071M5L': ('C4172', 'Uniroyal 0603WAF1504T5E', 'Extended', 'Preferred Extended (no feeder fee); 1%'),
    'RC0402FR-07100KL': ('C25741', 'Uniroyal 0402WGF1003TCE', 'Basic', '1%'),
    'RC0603FR-074K7L': ('C23162', 'Uniroyal 0603WAF4701T5E', 'Basic', '1%'),
    'RC0603FR-071KL': ('C21190', 'Uniroyal 0603WAF1001T5E', 'Basic', '1%'),
    'RC0603FR-07470KL': ('C23178', 'Uniroyal 0603WAF4703T5E', 'Basic', '1%'),
    'RC0402FR-072M2L': ('C11490', 'Uniroyal 0402WGF2204TCE', 'Extended', '1%'),
    'RC0402FR-072M7L': ('C270621', 'Uniroyal 0402WGF2704TCE', 'Extended', '1%'),
    'RC0402FR-07866KL': ('C27020', 'Uniroyal 0402WGF8663TCE', 'Extended', '1%'),
    'RC0402FR-0722K1L': ('C163478', 'Yageo RC0402FR-0722K1L', 'Extended', 'same part'),
    'RC0603FR-072RL': ('C22977', 'Uniroyal 0603WAF200KT5E', 'Basic', '1%; DNP'),
    'RC0402FR-071ML': ('C26083', 'Uniroyal 0402WGF1004TCE', 'Basic', '1%'),
    'RC0402FR-07100RL': ('C25076', 'Uniroyal 0402WGF1000TCE', 'Basic', '1%'),
    'RC0402FR-073KL': ('C137987', 'Yageo RC0402FR-073KL', 'Extended', 'same part'),
    'RC0402FR-0793K1L': ('C185386', 'Yageo RC0402FR-0793K1L', 'Extended', 'same part'),
    'RC0402FR-075K23L': ('C2933105', 'FOJAN FRC0402F5231TS', 'Extended', '1% 100 ppm'),
    'RC0402FR-0730K1L': ('C2076806', 'Panasonic ERJ2RKF3012X', 'Extended', '1% 100 ppm'),
    'RC0402FR-0710KL': ('C25744', 'Uniroyal 0402WGF1002TCE', 'Basic', '1%'),
    'RC0402JR-070RL': ('C17168', 'Uniroyal 0402WGF0000TCE', 'Basic', '0 ohm'),
    'RC0402FR-072K2L': ('C25879', 'Uniroyal 0402WGF2201TCE', 'Basic', '1%'),
    'RC0402FR-074K7L': ('C25900', 'Uniroyal 0402WGF4701TCE', 'Basic', '1%'),
    'RT0402DRE07100KL': ('C469655', 'Yageo RT0402DRE07100KL', 'Extended', 'same part, 0.5% thin film'),
    'RC0402FR-071KL': ('C11702', 'Uniroyal 0402WGF1001TCE', 'Basic', '1%'),
    'RC1206FR-0710ML': ('C26119', 'Uniroyal 1206W4F1005T5E', 'Extended', '1% 1206 200 V'),
    # semiconductors
    'SMAJ58A-E3/61': ('C10762', 'SMAJ58A (other maker)', 'Extended', ''),
    'MM3Z12VT1G': ('C236177', 'onsemi MM3Z12VT1G', 'Extended', ''),
    'MM3Z5V6T1G': ('C82071', 'onsemi MM3Z5V6T1G', 'Extended', ''),
    'SMAJ18A-E3/61': ('C118306', 'Brightking SMAJ18A', 'Extended', 'other maker; 387 in stock'),
    'APTD1608LSURCK': ('C5342734', 'Kingbright APTD1608LSURCK', 'Extended', ''),
    'PMEG10020ELRX': ('C456130', 'Nexperia PMEG10020ELRX', 'Extended', ''),
    'DMP10H400SE-13': ('C156277', 'Diodes DMP10H400SE-13', 'Extended', '84 in stock'),
    'BSS123': ('C8491', 'LRC LBSS123LT1G', 'Extended', 'other maker'),
    'AO3400A': ('C20917', 'AOS AO3400A', 'Basic', ''),
    'TPS3701DDCR': ('C132788', 'TI TPS3701DDCR', 'Extended', ''),
    'BQ25798RQMR': ('C2876593', 'TI BQ25798RQMR', 'Extended', ''),
    'MAX17048G+T10': ('C2682616', 'ADI MAX17048G+T10', 'Extended', ''),
    'TPS61235PRWLR': ('C544673', 'TI TPS61235PRWLR', 'Extended', ''),
    'TPS25821DSSR': ('C2861545', 'TI TPS25821DSSR', 'Extended', ''),
    'LM66100DCKR': ('C2869734', 'TI LM66100DCKR', 'Extended', ''),
    '74438356010': ('C5366194', 'Wurth 74438356010', 'Extended', ''),
    'INA3221AIRGVR': ('C181255', 'TI INA3221AIRGVR', 'Extended', '2,564 at JLC on 2026-12-23'),
    'ERJ-8CWFR020V': ('C713435', 'Panasonic ERJ8CWFR020V', 'Extended', '20 mohm 1 % 1 W 1206; 24,015 at JLC on 2026-12-23'),
    'ERJ-8CWFR010V': ('C409086', 'Panasonic ERJ8CWFR010V', 'Extended', '10 mohm 1 % 1 W 1206; 18,285 at JLC on 2026-12-23'),
    # connectors
    'B2B-PH-K-S(LF)(SN)': ('C131337', 'JST B2B-PH-K-S(LF)(SN)', 'Extended', 'through-hole: JLCPCB through-hole assembly; 414,443 at JLC on 2026-12-23'),
    'USB4105-GF-A-120': ('C5184243', 'GCT USB4105-GF-A-120', 'Extended', '1.20 mm shell stakes (one GCT land pattern for every stake length); 3,464 at JLC on 2026-12-23, the 0.95 mm USB4105-GF-A only 741 and pre-order'),
}

# not placed by JLCPCB
HAND = {'102010448': 'XIAO nRF52840: soldered by hand', '5000': 'test point: by hand', '5001': 'test point: by hand'}
