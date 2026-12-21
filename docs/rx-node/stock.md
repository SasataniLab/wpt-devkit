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

Not yet read (the site started a bot check after several quick queries, which was not bypassed):
PMEG10020ELRX, XIAO nRF52840 (102010448), 74438356010, USB4105-GF-A, DMN2041L-7, BSS123, SMAJ18A, SMAJ58A,
zeners, B3B-PH-K-S, passives, and the two alternatives above.

FDMC86139P needs VB of about 8 V or more for full enhancement (the gate sees 0.82 x VB, clamped at 12 V).
Normal operation is at VRECT of about 12 V, so this is acceptable, but SI7113ADN stays the first choice if it
can be bought.
