# RX node: stock check

Digi-Key Japan, read on 2026-12-22 about 02:00 JST. Mouser could not be read (bot check).

| Ref | Part | Digi-Key stock | Lead time | Note |
|---|---|---|---|---|
| U2 | BQ25798RQMR | 13,975 | 26 wk | OK. 992 yen at qty 1 |
| U4 | TPS61022RWUR | **0** | 26 wk | 3,000 due 2027-02-09. No pin-compatible alternative. Check Mouser or the TI store |
| U5 | TPS25821DSSR | 1,832 | 26 wk | OK |
| U3 | MAX17048G+T10 | 21,214 | 11 wk | OK |
| U7 | LM66100DCKR | 29,161 | 26 wk | OK |
| U1 | TLV6710DDCR | **0** | 26 wk | 3,000 due 2027-05-25. Drop-in: TPS3701DDCR (same pinout, thresholds, 36 V supply, delays; data sheet checked). Its stock is not yet checked |
| Q1 | SI7113ADN-T1-GE3 | **0** | 55 wk | Alternative on the same land pattern: onsemi FDMC86139P (-100 V, 67 mohm at -10 V, 89 mohm at -6 V, Vth -2 to -4 V, Ciss 1 nF, S = 1-3, G = 4, D = 5-8; data sheet checked). Its stock is not yet checked |

| D11-D34 | PMEG10020ELRX | 223,933 | 16 wk | OK |
| U6 | XIAO nRF52840 (102010448) | 623 | 4 wk | OK |

## Second pass (about 02:45 JST): alternatives that can be bought now

| Ref | New first choice | Digi-Key stock | Why it fits |
|---|---|---|---|
| U1 | TPS3701DDCR | 21,464 | Drop-in for TLV6710DDCR: same pinout, thresholds, 36 V supply and delays (data sheet checked) |
| U4 | TPS61235PRWLR | 3,076 | Fixed 5.1 V boost, 8 A typ valley limit, 1 uH, true load disconnect, EN logic input. VIN must stay below about 4.5 V: SYS of a 1S pack is at most about 4.4 V. Different package (9-pin VQFN 2.5 x 2.5), so the schematic block changes: no FB divider, FB to VOUT, CC to AGND, INACT open or test point |
| Q1 | DMP10H400SE-13 (SOT-223) | 428 | -100 V, 0.25 ohm at -10 V, 0.30 ohm at -4.5 V, Vth -1 to -3 V, Ciss 1.24 nF, 2 W. Larger than PowerPAK 1212 but the only suitable -100 V logic-level P-FET found in stock |

Checked and rejected: FDMC86139P (stock 0, 78 wk), SI7113DN (discontinued), SI7115DN (stock 0),
ZXMP10A18G (discontinued).

Not yet read: USB4105-GF-A, 74438356010, DMN2041L-7, BSS123, SMAJ18A, SMAJ58A, zeners, B3B-PH-K-S, passives.
These are common parts with many equivalents.
