# RX node: JLCPCB parts library check

Read from the JLCPCB parts search on 2026-12-22 about 22:45 JST. Stock moves quickly; check again on the day of ordering. On 2026-12-23 every part of the JLC BOM was checked again
for 5 assembled boards (JLCPCB parts API): all have enough; Q1 84, D7 373.

| Ref | Part | JLC # | Class | Stock | Note |
|---|---|---|---|---|---|
| U2 | BQ25798RQMR | C2876593 | Extended | 6,358 | |
| U4 | TPS61235PRWLR | C544673 | Extended | 2,394 | |
| U5 | TPS25821DSSR | C2861545 | Extended | 1,061 | |
| U3 | MAX17048G+T10 | C2682616 | Extended | 34,934 | |
| U7 | LM66100DCKR | C2869734 | Extended | 27,375 | |
| U8 | INA3221AIRGVR | C181255 | Extended | 2,564 | compact only; read 2026-12-23 |
| R45 | ERJ-8CWFR020V (20 mΩ) | C713435 | Extended | 24,015 | compact only; read 2026-12-23 |
| R46 | ERJ-8CWFR010V (10 mΩ) | C409086 | Extended | 18,285 | compact only; read 2026-12-23 |
| U1 | TPS3701DDCR | C132788 | Extended | 19,407 | TLV6710DDCR (C2863066) also has 4,771 |
| Q1 | DMP10H400SE-13 | C156277 | Extended | 84 | Enough for prototypes only. SI7113ADN: 0 |
| D11-D34 | PMEG10020ELRX | C456130 | Extended | 14,149 | |
| L1 L2 | 74438356010 | C5366194 | Extended | 1,000 | |
| Q3-Q5 | DMN2041L-7 | C154903 | Extended | **2** | Replaced with AO3400A (C20917, Basic, 1.3 M in stock; SOT-23, same pinout, Vth 0.65-1.45 V) in the schematic and both boards |
| Q2 | BSS123 | C8491 (LRC) | Extended | 26,951 | Other maker than the BOM, same part |
| D4 | SMAJ58A | C10762 | Extended | 6,677 | Other maker |
| D7 | SMAJ18A | C118306 (Brightking) | Extended | 387 | Other maker |
| D5 | MM3Z12VT1G | C236177 | Extended | 6,848 | Corrected: C891576 is MM3Z12VB (200 mW, ±2 %) |
| D6 | MM3Z5V6T1G | C82071 | Extended | 29,231 | |
| D8 | APTD1608LSURCK | C5342734 | Extended | 6,318 | |
| J4 | B2B-PH-K-S | C131337 | Extended | 414,443 (2026-12-23) | Through-hole assembly; 2-pin since 2026-12-23 (was B3B, C131339) |
| J5 | USB4105-GF-A-120 | C5184243 | Extended | 3,464 (2026-12-23) | Since 2026-12-23. Same GCT land pattern; 1.20 mm shell stakes. USB4105-GF-A (C3020560) had 741 that day and is pre-order |
| U6 | XIAO nRF52840 | - | - | - | Not checked at JLCPCB; plan to solder by hand (Digi-Key 623) |

TPS61022RWUR is available at JLCPCB (C915088, 452 pcs, 6.67 USD), but the design now uses TPS61235P.
Passives were not checked one by one; choose JLCPCB Basic parts for them when preparing the assembly BOM.
