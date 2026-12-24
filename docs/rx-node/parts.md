# 受電ノード(WPT-RX-NODE)の部品とデータシートの確認

`design_spec.md` v0.1 の［要確認］を、メーカーのデータシートで確かめた結果。回路図(`hardware/kicad/WPT-RX-NODE/`)はこの表の型番と値で書いてある。在庫は確認していない(下の発注型番で別途確認する)。

記号: **[DS]** はデータシートの記述、**[計算]** はデータシートの数値からの計算、**[未確認]** は確かめられなかったこと。

## 1. 型番の一覧(発注用)

| 部品 | 型番 | メーカー | パッケージ / フットプリント |
|---|---|---|---|
| U2 充電 IC | BQ25798RQMR | Texas Instruments | VQFN-HR 29、4 × 4、露出パッドなし / `Package_DFN_QFN:Texas_RQM0029A_VQFN-29_4x4mm_P0.4mm` |
| U4 5 V 昇圧 | TPS61235PRWLR(5.1 V 固定) | Texas Instruments | VQFN-HR 9、2.5 × 2.5 / `WPT_RX:Texas_RWL0009A_VQFN-9_2.5x2.5mm`(データシートの例のランド、§2.9) |
| U5 USB-C 電源側 | TPS25821DSSR | Texas Instruments | WSON-12、3 × 2、露出パッド / `Package_SON:WSON-12-1EP_3x2mm_P0.5mm_EP1x2.65` |
| U3 残量計 | MAX17048G+T10 | Analog Devices | TDFN-8、2 × 2、露出パッド / `Package_DFN_QFN:TDFN-8-1EP_2x2mm_P0.5mm_EP0.8x1.2mm` |
| U7 理想ダイオード | LM66100DCKR | Texas Instruments | SC-70-6 / `Package_TO_SOT_SMD:SOT-363_SC-70-6` |
| U1 過電圧比較器 | TPS3701DDCR(代替 TLV6710DDCR、そのまま置換可) | Texas Instruments | SOT-23-6 / `Package_TO_SOT_SMD:TSOT-23-6` |
| U8 電流モニタ(小型版だけ) | INA3221AIRGVR | Texas Instruments | VQFN-16、4 × 4、露出パッド / `Package_DFN_QFN:Texas_RGV0016A_VQFN-16-1EP_4x4mm_P0.65mm_EP2.1x2.1mm` |
| R45 USB のシャント 20 mΩ(小型版だけ) | ERJ-8CWFR020V | Panasonic | 1206、1 % 1 W / `Resistor_SMD:R_1206_3216Metric` ［未確認: ERJ-8CW のランドは Panasonic の推奨と未照合］ |
| R46 電池のシャント 10 mΩ(小型版だけ) | ERJ-8CWFR010V | Panasonic | 同上 |
| U6 無線マイコン | 102010448(XIAO nRF52840) | Seeed Technology | 自作 `WPT_RX:XIAO_nRF52840_SMD` |
| Q1 受電スイッチ | DMP10H400SE-13 | Diodes Inc. | SOT-223 / `Package_TO_SOT_SMD:SOT-223-3_TabPin2`(§2.3) |
| Q2 | BSS123 | onsemi | SOT-23 |
| Q3、Q4、Q5 | AO3400A | Alpha & Omega Semiconductor | SOT-23 |
| D11–D34 ブリッジ(12 個) | PMEG10020ELRX ［未確認: 末尾 X］ | Nexperia | CFP3 (SOD-123W) / `Diode_SMD:Nexperia_CFP3_SOD-123W` |
| D4 VB の TVS | SMAJ58A-E3/61 | Vishay | SMA |
| D7 VRECT の TVS | SMAJ18A-E3/61 | Vishay | SMA |
| D5 12 V ツェナー | MM3Z12VT1G | onsemi | SOD-323(case 477、`Diode_SMD:D_SOD-323`) |
| D6 5.6 V ツェナー | MM3Z5V6T1G | onsemi | SOD-323(case 477、`Diode_SMD:D_SOD-323`) |
| L1、L2 | 74438356010(1 µH) | Würth Elektronik | WE-MAPI 4020 / `Inductor_SMD:L_Wuerth_MAPI-4020` |
| J5 USB-C | USB4105-GF-A-120 | GCT | 送電基板と同じ系列（シェルの足 1.20 mm、ランドは同じ） |
| J4 電池 | B2B-PH-K-S(LF)(SN) | JST | PH 2 ピン、縦。1 = +、2 = −（DTP605068(PHR) 用） |
| D8 STAT | APTD1608LSURCK | Kingbright | 0603 |
| C4 10 nF 100 V | C1608X7R2A103K080AA | TDK | 0603 |
| C7、C8、C41、C42 10 µF 50 V | C3216X7R1H106K160AC | TDK | 1206 |
| C37–C39 1 µF 25 V | C1608X7R1E105K080AB | TDK | 0603 |
| C16–C18 10 µF 35 V(PMID) | C2012X5R1V106K085AC ［未確認: 型番の特性表は読んでいない］ | TDK | 0805 |
| R1–R3 Cs ランド 0 Ω | RC1206JR-070RL ［未確認: ジャンパの定格 2 A は Yageo のデータシートで未照合］ | Yageo | 1206 |
| R42 10 MΩ(比較器のヒステリシス) | RC1206FR-0710ML | Yageo | 1206(VB がかかるので 200 V 品) |
| C32–C34 22 µF 10 V | C2012X5R1A226M125AB | TDK | 0805 |
| その他の抵抗・コンデンサ | Yageo RC0402 / RC0603、Murata GRM の汎用品 ［未確認: 型番ごとの読み込みはしていない］ | | 0402 / 0603 / 0805 / 1210 |

## 2. ［要確認］ごとの結果

### 2.1 ブリッジのダイオード(§3.1)

- PMEG10020ELR: 100 V、2 A。接合容量 42 pF(4 V)、28 pF(10 V)[DS Table 7]、約 17 pF(30 V、Fig. 6 から読んだ値)。条件の「4 V 以上で 50 pF 以下」を満たす。
- 順電圧 0.64 / 0.71 V(0.5 A)、0.71 / 0.77 V(1 A)(typ / max)。逆電流 70 µA typ、500 µA max(100 V、125 °C)。
- PMEG10010ELR は特性表が同じで 1 A 品。代替は Diodes SDM1U100S1F-7(SOD-123F、4 V で 42 pF)。PMEG10020AELR(4 V で 80 pF)と PMEG100T20ELP(10 V で 60 pF)は容量が大きく不採用。
- パッド 1 = カソード(KiCad のフットプリントとデータシートで一致)。

### 2.2 VB の TVS(§3.1)

- SMAJ58A: 降伏電圧 64.4–71.2 V(1 mA)、クランプ 93.6 V(4.3 A)、漏れ 1 µA(58 V)[DS]。開放時の VB(計算で 39–51 V、最大 60 V)では漏れだけ。クランプは 100 V 未満。
- SMF58A(SOD-123FL)は同じ電圧でピーク電流 2.1 A。メーカーを特定できるデータシートが得られず採用しない。

### 2.3 Q1(§3.2)

- **DMP10H400SE-13(Diodes、SOT-223)を採用**。在庫の確認(`stock.md`、2026-12-22)で Si7113ADN と FDMC86139P が手に入りにくいため。データシート DS37841 Rev. 3-2 は「ADVANCE INFORMATION / NEW PRODUCT」の表示つき。
- −100 V、VGS ±20 V。オン抵抗 0.25 Ω max(−10 V、0.203 typ)、0.30 Ω max(−4.5 V、0.241 typ)。VGS(th) −1.0 / −2.2 / −3.0 V。Ciss 1239 pF、Qg 8.4 nC(−4.5 V)、17.5 nC(−10 V)、Qgd 3.2 nC、Rg 13 Ω [DS]。条件(−4.5 V で 0.3 Ω 以下、しきい値の最大 3 V 以下、±20 V)をぎりぎり満たす。
- 損失: 1.5 A で 0.68 W(25 °C の最大値)、熱いときは 1 W 前後 [計算、温度係数は推定]。RθJA 62 °C/W は 2 oz、1 平方インチの銅箔での値(データシートの注 5)。この基板のドレイン側の銅箔は約 5.5 × 6.4 mm を 2–3 層とビアでつないだもので、RθJA は 80–110 °C/W 程度、1 W で Tj 105–135 °C(周囲 25 °C)と見込む [見積り、Fable のレビュー]。VRECT が低く(VGS 5 V 前後)2 A 近く流れると 1.2–1.8 W になり得るので、ファームで VINDPM を高めに保つ。
- ゲート: Qgd が Si7113ADN の 2.5 nC から 3.2 nC に増える。R7 4.7 kΩ / R8 1 kΩ のままでは、ターンオフのミラー区間が約 5 µs、全体で約 15 µs(R7 に流れる電流 0.6 mA 前後で Qgd を抜く)[見積り、Fable のレビュー]。`sim/gate/` の過渡解析は Si7113ADN のモデルで行ったもので、この部品ではやり直していない。
- ピン: データシートのピン配置(上面図)は 1 = G、2 = D、3 = S、タブ = D。KiCad の `SOT-223-3_TabPin2` はタブも 2 番。ピンの間隔は 2.3 mm(パッドの間 0.8 mm)で、VB と他のネットの間の 0.5 mm はそのまま取れる。
- dev 版に PowerPAK 1212-8 のランドを並べて置く案は採らなかった。同じ参照番号に二つのランドは置けず、置くには回路図に未実装の Q1B を足して両版の回路図を変える必要があり、ランドの間をつなぐ分だけ VB / VRECT の経路も延びるため。前のランド(`make_footprint_q1.py`)は git の履歴に残っている。

### 2.4 Q2、Q3(§3.2)と Q4、Q5

- BSS123: 100 V、VGS(th) 0.8 / 1.7 / 2.0 V、10 Ω max(VGS 4.5 V)[DS]。EN_G(約 5 V)で十分に入る。
- AO3400A: 30 V、VGS(th) 0.65 / 1.05 / 1.45 V、48 mΩ max(VGS 2.5 V)、VGS ±12 V [DS]。3.3 V 駆動の Q3(拒否)、Q4(充電許可)、Q5(昇圧停止)に使う。Q4 と Q5 のドレインは REGN(約 5 V)と SYS(4.4 V 以下)。JLCPCB の Basic 部品(C20917)。以前の DMN2041L-7 は JLCPCB に 2 個しかなかった。2N7002 は VGS(th) が 2.5 V まであり不採用。
- SOT-23 のピンは 1 = G、2 = S、3 = D(BSS123 は DS に記載。AO3400A は AOS の DS にピン番号がなく、外形図の G・S・D の位置からの読み取り。他社の AO3400A の DS には 1 G、2 S、3 D と書かれている)。

### 2.5 ツェナー(§3.2)

- MM3Z12VT1G: 11.4–12.7 V(5 mA)。1.5 mA では 0.1 V ほど低い見込み。
- MM3Z5V6T1G: 5.2–6.0 V(5 mA)、漏れ 1 µA max(2 V)。**EN_G のツェナーに流れる電流は仕様の想定より多く、VB 60 V で (60 − 5.6) / 470 kΩ ≈ 116 µA**。0.5 mA 未満の電圧は規定がなく、図からは 5.0–5.5 V 程度 ［未確認］。Q2 を入れるにも EN_G_MON の分圧にも問題はない。

### 2.6 過電圧比較器(§3.3)

- **TPS3701DDCR を採用**(在庫、`stock.md`)。TPS3700 は不採用(VDD と出力の絶対最大が 20 V で、30 V に足りない)。
- TLV6710DDCR とはそのまま置き換えられる: 両方のデータシート(TPS3701 SBVS240C、TLV6710 SNVSAV4B)を読み、ピン配置(1 OUTA、2 GND、3 INA、4 INB、5 VDD、6 OUTB)、「INB が VIT+(INB) を超えると OUTB が Low」、しきい値 397 / 400 / 403 mV、ヒステリシス 5.2 mV typ が同じことを確かめた。違いは INA / INB の入力範囲(TPS3701 は 6.5 V、TLV6710 は 1.7 V)。UVLO、0.8 V 未満の出力、155 µs の起動遅延、9.9 µs の伝搬遅延、絶対最大(VDD 40 V、出力 28 V)も同じ(レビューで両方の表を照合)。
- ピン: 1 OUTA、2 GND、3 INA、4 INB、5 VDD、6 OUTB。**INB が 400 mV を超えると OUTB が Low** なので、B 側を使う [DS]。
- しきい値 397 / 400 / 403 mV(上昇時)、ヒステリシス約 5 mV、入力バイアス 25 nA max、伝搬遅延 9.9 µs typ [DS]。
- VDD は絶対最大 40 V。出力は絶対最大 28 V で、電源と無関係に引き上げてよい [DS]。EN_G(5.6 V で頭打ち)に直結できる。
- 低い VDD: UVLO(約 1.3–1.7 V)未満で OUTB はハイインピーダンス、0.8 V 未満で両出力ともハイインピーダンス [DS]。**低い電圧で EN_G を落とすことはない**(既定で受電、という仕様のとおり)。VDD が 1.8 V を超えてから 155 µs typ は出力が応答しない。
- 分圧: 866 kΩ / 22.1 kΩ(1 %)で 16.07 V typ、15.65–16.51 V(最悪)で切れる。R42 のヒステリシスがないときの戻りは 15.85 V [計算]。30 V で INB は 0.75 V(入力範囲 6.5 V 以内)。
- **データシート §10 に従い、VDD の前に 100 Ω + 10 nF を入れた**(電源が 1 V/µs より速く立ち上がる場合の指示。VRECT は Q1 が入る瞬間に速く上がり得る)。
- 使わない A 側: データシートに指示がない ［未確認］。INA を GND、OUTA を開放にした(INA を VDD につなぐと INA の絶対最大 7 V を超える)。

### 2.7 VRECT の TVS(§3.3)

- SMAJ20A: 降伏電圧 22.2–24.5 V、クランプ 32.4 V(12.3 A)[DS]。**最大サージ電流では 30 V(BQ25798 の VBUS の絶対最大)を超える**。1 mA で 24.5 V 以下、1 A で 25 V 前後 [計算、線形補間]。受電の余剰電流(1 A 未満)を受ける範囲では 30 V 未満。

### 2.8 BQ25798(§3.4)

- パッケージ RQM0029A は露出パッドがなく、GND はピン 27 の 1 本 [DS]。KiCad 標準のフットプリントの寸法は、読めた寸法とすべて一致(ランドパターンの図 4225253/A と発注前に照合すること)。
- 入力切替 FET なし(単一入力)[DS 7.3.5.2]: VAC1、VAC2 を VBUS へ、ACDRV1、ACDRV2 を GND へ。
- SDRV: 船積みモード FET なしのとき 1 nF 50 V 0402 を GND へ [DS Table 5-1]。
- PROG: 1 セル、1.5 MHz で **3.0 kΩ**(750 kHz なら 4.7 kΩ)[DS Table 7-1]。1.5 MHz は 1 µH でのみ可。
- ILIM_HIZ: V = 1 V + 0.8 Ω × I [DS]。REGN から 93.1 kΩ / 100 kΩ で 1.99 A(REGN 5.0 V)、REGN の公差(4.6–5.2 V)で 1.73–2.12 A [計算]。0.75 V 未満で HIZ(スイッチング停止)。
- TS: REGN から 5.23 kΩ(RT1、DS の値 5.24 kΩ)、GND へ 30.1 kΩ(RT2、DS の値 30.31 kΩ)、NTC を GND へ。0–60 °C [DS]。10 kΩ(25 °C)で REGN の 58.9 %(通常範囲)、**TS 開放で 85.3 %(冷えすぎの側)となり充電停止、SYS は SYSMIN で出る** [DS 7.3.6、計算]。JP1 で 10 kΩ を入れると通常範囲。
  - 注意: JP1 を閉じて電池なしで充電を許可すると、SYS と BAT が最小と過電圧の間で三角波状に振れる [DS]。電池がないときは CE を High(充電停止)に保つ。
- CE: 「High か Low に引くこと、開放にしない」[DS]。REGN へ 10 kΩ(既定は停止)、Q4 で Low(許可)、JP2 でマイコンなしの許可。
- I2C と INT のプルアップは REGN でなく 3.3 V へ [DS 7.3.4.1]。INT 10 kΩ、SDA / SCL 4.7 kΩ(仕様どおり)。
- BATP: 電池 + へ 100 Ω を直列 [DS]。
- STAT: REGN から 2.2 kΩ + LED(DS の例と同じ)。
- QON: 内部 200 kΩ でプルアップ、テストパッドだけ。
- **D+ / D−: データシートに未使用時の指示がない** ［未確認］。電源投入ごとに入力の種類検出が走り(AUTO_INDET_EN = 1)、結果で入力電流上限が 0.5 A(SDP)から 3.25 A(DCP)まで変わる。開放でどうなるかは書かれていない。**D+ と D− を 0 Ω(R27)で短絡して DCP に見せ、上限は ILIM_HIZ(2 A)で決まるようにした**(USB BC1.2 の慣例で、データシートの指示ではない)。0 Ω を外せば開放にできる。ファームウェアで IINDPM を書くことも勧める。
- 外付け部品 [DS 8.2]: VBUS 10 µF × 2 + 0.1 µF(C7、C8、C10。VRECT の平滑を兼ねる)、PMID 10 µF × 3 + 0.1 µF(25 V 以上)、SYS **10 µF × 5 + 0.1 µF**(仕様の「22 µF × 2 以上」をデータシートの推奨に合わせた)、BAT 10 µF × 2、REGN 4.7 µF 10 V、BTST1 / BTST2 47 nF。
- 入力の RC(2 Ω + 2.2 µF)は「15 V を超える入力を差し込む場合」の推奨 [DS]。ランドだけ置いて未実装(R15、C11)。
- 既定値: 1 セルで VREG 4.2 V、ICHG 1 A、VSYSMIN 3.5 V、ウォッチドッグ 40 s。EN_CHG は 1 だが CE が High なので充電しない。電池なしでも SYS は出る。**電池だけのとき REGN は止まる**(CE、TS、ILIM の分圧は電源を失うが、入力がないので問題ない)。
- 絶対最大: VBUS、VAC、PMID、SW1 30 V、SW2、SYS 23 V、BAT、BATP 20 V、TS、CE、ILIM_HIZ、SDA / SCL、INT、STAT、QON、D± 6 V。VBUS の過電圧検出は 25.7 V typ。I2C アドレス 0x6B。
- インダクタ: 1 µH、飽和電流は最大の入力または充電電流 + リプルの半分以上、最低 2 A [DS 8.2.2.2]。Würth 74438356010(5.3 A、−10 %)。

### 2.9 TPS61235P(§3.5)

- 在庫の確認(`stock.md`)で TPS61022RWUR から替えた。5.1 V 固定の版で、帰還の分圧(旧 R32、R33、C31)はなくなった。
- ピン: 1 PGND、2 SW、3 VIN、4 CC、5 AGND、6 FB、7 EN、8 INACT、9 VOUT [DS SLVSCK4A §6]。
  - FB: 固定版では VOUT につなぐ [DS]。
  - CC: AGND につなぐと出力の定電流制限が切れる [DS]。ポートの電流は TPS25821 が制限する。
  - EN: 開放にしない。1 MΩ で SYS へ(既定で動作)、Q5 で Low。
  - INACT: オープンドレイン。動作中(負荷 50 mA 以上)は Low、負荷が軽いとハイインピーダンス。プルアップは外付け(データシートの推奨 1 MΩ)で、ここでは付けず試験点(TP14)だけ。測るときはプルアップを当てる。
- **停止時は出力が入力から切り離される**(True disconnection during shutdown)[DS]。停止時の入力電流 0.01 µA typ。
- 絶対最大: VIN、EN、VOUT、CC、FB 6 V、SW 7 V [DS]。推奨の VIN 上限は VOUT − 0.6 V = 4.5 V で、これを超えると早めにパススルーに入り、出力が 0.4 V 以上下がり得る。短絡保護も 4.5 V 以下でのみ有効 [DS §8.3]。SYS の最大(満充電時、電池なしで SYS が振れるとき)が 4.5 V を超えないかは BQ25798 のデータシートでまだ確かめていない ［未確認］。
- インダクタ: TI は 1 µH 用に最適化と書いている [DS]。3.0 V 入力、1.5 A 出力で平均 2.9 A、リプル 1.65 A(fsw 750 kHz min)、ピーク 3.7 A [計算]。74438356010(5.3 A、−10 %)で足りる。**谷の電流制限は 6.5 / 8 / 9.5 A** で、+5V を短絡するとインダクタが飽和する(下の「疑問点」#4)。
- 入力 10 µF(C30、最低 4.7 µF 実効)、出力 22 µF 10 V × 3(C32–C34、最低 20 µF 実効)[DS]。データシートの例と同じ。
- ランド `WPT_RX:Texas_RWL0009A_VQFN-9_2.5x2.5mm`(`tools/make_footprint_rwl.py`)はデータシート 36 ページの例のとおり。1、2、9 番は例ではソルダーマスクで決まるパッド(銅が 0.07 mm 大きい)だが、ここでは銅をマスクの開口と同じにした(パッドの間を 0.30 / 0.35 mm に保つため)。
- SYS の負担: 3.5 V、1.5 A 出力で約 2.4 A(TPS25821 の制限 1.84 A で約 3.0 A)[計算]。

### 2.10 TPS25821(§3.5)

- 量産品(NRND でない)。ピン: 1–2 IN、3 CHG、4 EN、5 FAULT、6 SINK、7 POL、8 REF、9 CC1、10 GND、11 CC2、12 OUT、露出パッド GND [DS]。
- **CHG: Low で USB 標準の 500 mA、High で 1.5 A を表示** [DS]。VIH 2 V、VIL 0.8 V で、XIAO の 3.3 V で駆動できる。D10 へつなぎ、R44 100 kΩ で GND(既定 500 mA)。電流制限は 1.6 / 1.72 / 1.84 A で、CHG によらず同じ。REF に 100 kΩ 0.5 % を GND へ [DS]。
- EN: High で動作、既定値なし、開放にしない [DS]。IN へ直結した(マイコンでの停止は TPS61235P の EN で行う)。
- **相手がつながるまで VBUS を出さない**:「only applies power to VBUS when it detects a sink is attached」[DS 8.1]。
- FAULT: オープンドレイン、Low で異常、8 ms の不感時間。プルアップは 0–5.5 V の任意の電圧でよい [DS]。100 kΩ で +3V3 へ。過熱停止(155 °C)では開放(異常なしと読める)。IN がないときの状態は ［未確認］。
- SINK、POL: 開放可 [DS]。開放。
- IN: 0.1 µF 以上、**加えて 120 µF 以上のバルクを推奨** [DS]。22 µF × 3 + 100 µF(C35、1210 セラミック)を置いたが、5 V での実効容量はこれより小さい(下の「疑問点」)。OUT: 受け口の近くに 10 µF 未満(1 µF、C37)。
- IN の UVLO 3.9–4.3 V(上昇時)、推奨 4.5–5.5 V、絶対最大 6 V。

### 2.11 MAX17048(§3.6)

- ピン: 1 CTG、2 CELL、3 VDD、4 GND、5 ALRT、6 QSTRT、7 SCL、8 SDA、露出パッド(KiCad のパッド 9)[DS p6]。
- 1 セルの標準回路: VDD と CELL を電池 + へ、CTG と QSTRT を GND へ、VDD に 0.1 µF [DS Fig. 14]。I2C アドレス 0x36(7 ビット)。絶対最大 CELL 12 V、他 6 V。VDD 2.5–4.5 V。ALRT は未使用(テストパッド)。
- データシートは analog.com から取得できず、SparkFun に置かれた同じ Rev 7 を読んだ。

### 2.12 LM66100(§3.7)

- ピン: 1 VIN、2 GND、3 CE、4 N/C、5 ST、6 VOUT [DS]。
- **CE は VIN と比べる**: CE > VIN + 80 mV で確実に切れ、CE < VIN − 250 mV で入る [DS]。XIAO の USB(5 V)で CE は SYS(3.5–4.4 V)より 0.6 V 以上高く、切れる。
- **CE の絶対最大は 6 V(推奨 5.5 V 以下)**。USB の VBUS の跳ね上がりに備え、XIAO_5V と CE の間に 1 kΩ(R41)を入れた。CE の 100 kΩ(R39)との分圧で 5.0 V → 4.95 V、4.75 V → 4.70 V で、SYS 4.4 V + 80 mV より高い。
- **切れているときも IN → OUT はボディダイオードで流れる**(0.1 / 0.5 / 1.1 V)[DS Table 1]。XIAO の USB を挿している間、XIAO の電池端子が SYS より 0.5 V ほど低ければ SYS から流れ込む(逆向き、XIAO → SYS は 1.7 µA 以下)。キャリアへの逆流は止まるので目的には足りる。
- ST: 使わないときは GND へ [DS]。入力に 1 µF(C38)。出力の容量は不要(TI の試験は 100 nF)。C39 1 µF を置いた。

### 2.13 XIAO nRF52840(§3.7)

- フットプリントは Seeed の KiCad プロジェクト V1.1(CC BY-SA 4.0)の基板データから寸法を取った(`tools/make_footprint_xiao.py` に数値と出どころ)。端面 14 個(1.5 × 2.4 mm、モジュールの下に 1.2 mm、外に 1.2 mm)、裏面の BAT+ / BAT− に 1.0 × 2.0 mm。小型版は BAT+ を 0.9 mm のめっき穴にした別名のフットプリント(`XIAO_nRF52840_SMD_BATHOLE`、§3 の 20)。
- 裏面の SWD とリセットのパッドの下、およびアンテナ側(x < −8.4 mm)は全層で銅箔禁止(フットプリント内のルール領域)。
- 技適 211-220207(Sense と無印の両方)。発注は無印(102010448)で足りる。

### 2.14 コンデンサ(TDK の特性表から)

- 10 nF 100 V 0603(C1608X7R2A103K080AA): 30 V で −10 %。0402 品は 50 V で約 −65 % なので使わない。
- 10 µF 50 V 1206(C3216X7R1H106K160AC): 18 V で約 −50 %。VB(60 V まで)には置かない。
- 1 µF 25 V 0603(C1608X7R1E105K080AB): 5 V で −7 %(0402 の 1 µF は 5 V で −60 %)。
- 22 µF 10 V 0805(C2012X5R1A226M125AB): 4–5 V で 60–68 % 減り、7–9 µF しか残らない。

### 2.15 INA3221 とシャント(§3.9、小型版だけ)

- ピン: 1 IN−3、2 IN+3、3 GND、4 VS、5 A0、6 SCL、7 SDA、8 WARNING、9 CRITICAL、10 PV、11 IN−1、12 IN+1、13 TC、14 IN−2、15 IN+2、16 VPU、露出パッド(KiCad のパッド 17)[DS SBOS576]。
- 入力: 同相 0–26 V(VS と無関係)、シャント電圧 ±163.84 mV。1 LSB はシャント 40 µV、バス 8 mV。オフセット最大 ±80 µV、利得誤差最大 0.25 %。IN− の入力電流は 10 µA ‖ 670 kΩ(バス電圧の測定)、パワーダウン中の漏れは最大 0.5 µA。入力の範囲は VS と無関係で、VS が切れていても入力に電圧があってよい [DS]。
- A0 = GND で 7 ビットアドレス 0x40。I2C の 0x36(MAX17048)、0x6B(BQ25798)と重ならない。
- 未使用チャンネル: データシートは PV を使う場合について、未使用の IN− を使用中のチャンネルへつなぎ、IN+ を開放とする。PV を使わないので IN−3 は GND、IN+3 は開放。ファームが設定レジスタ(00h)の CH3en を 0 にする。
- WARNING、CRITICAL、PV、TC はオープンドレインの出力で、使わないので未接続。VPU は PV 用のプルアップ電源で、PV を使わないので `+3V3` へ。
- シャント: Panasonic ERJ-8CW(1206、1 W、1 %)の 20 mΩ と 10 mΩ。1.5 A で 45 mW、2.5 A で 63 mW。JLCPCB の在庫(2026-12-23): C713435 が 24,015、C409086 が 18,285、INA3221AIRGVR(C181255)が 2,564。

## 3. 仕様からの変更と疑問点(レビュー用)

| # | 内容 | 扱い |
|---|---|---|
| 1 | BQ25798 の D+ / D− の処理がデータシートにない | 0 Ω で短絡(DCP)。開放に戻せる |
| 2 | SYS の容量: 仕様 22 µF × 2 → データシートの 10 µF × 5 + 0.1 µF | データシートに合わせた |
| 3 | TPS25821 の IN に 120 µF 以上のバルク推奨 | 22 µF × 3 + 100 µF セラミック。5 V での実効は 50 µF 前後で推奨未満。電解かポリマーを足すか要判断 |
| 4 | TPS61235P のインダクタ: 谷の電流制限 9.5 A max で、過負荷ではその先まで流れ得る | 充電 IC と同じ 5.3 A(−10 %)品のまま。出力は TPS25821 が 1.84 A で制限するので、飽和は +5V の短絡時だけ |
| 5 | LM66100 は切れていても IN → OUT にボディダイオード | キャリアへの逆流は止まるので可 |
| 6 | LM66100 の CE は絶対最大 6 V | 直列 1 kΩ(R41)を追加 |
| 7 | U1 の VDD に 100 Ω + 10 nF(データシート §10) | 追加(R40、C40) |
| 8 | U1 のヒステリシスは約 5 mV(VRECT で約 0.23 V) | R42(10 MΩ、Q2_D → OV_SENSE)を追加。Q1 が切れている間だけ Q2_D が VB まで上がり、INB を持ち上げる。ヒステリシスは VB に比例し、VRECT 換算で VB × 0.097: VB 16 V で 1.6 V、開放の 60 V で 5.8 V(16 V で切れて 10 V 前後で戻る)[計算、分圧のテブナン抵抗 21.6 kΩ]。過渡解析は未実施 |
| 9 | EN_G のツェナー電流は約 116 µA(仕様の想定 50 µA) | 問題なし。EN_G は 5.0–5.5 V 程度 |
| 10 | VRECT の TVS(SMAJ20A)は最大サージで 30 V を超える | レビュー(`review_stage1.md`)で SMAJ18A に変更。比較器のしきい値を 16 V に下げたので通常動作との間隔は保てる。強い磁界での冷えた起動(比較器が働くまでの約 155 µs)はこの TVS だけが受け、最悪で 27 V 前後 [シミュレーション] |
| 11 | VB の分圧 3 MΩ を 1.5 MΩ × 2(0603)に分けた | 抵抗 1 個にかかる電圧を 30 V 以下にするため |
| 12 | Cp の位置 | レビューでコイルの端子の間(COILx_A–COILx_B、Cs より前)に変更。ブリッジの入力に置くとダイオードの容量に足され、直流側を開いたときの周波数のずれが減るため |
| 13 | EN_G_MON: 2.2 MΩ / 2.7 MΩ の分圧(仕様の「100 kΩ 経由」は分圧の上側に含めた) | D6 の最大 6.0 V で 3.3 V、5.6 V で 3.09 V。3.3 MΩ では VDD + 0.3 V ちょうどだったので下げた。ADC で読めるよう XIAO の D3 に移し、CHG_EN を D9 へ(D9 / D10 は ADC 不可) |
| 14 | 入力の RC(2 Ω + 2.2 µF)は未実装 | Q1 が入る瞬間の立ち上がりを実機で見て決める |
| 15 | U1 の A 側の処理がデータシートにない | INA を GND、OUTA 開放 |
| 16 | PMEG10020ELRX の末尾、BSS123 の発注型番の末尾 | 在庫確認のときに確かめる |
| 17 | AO3400A のピン番号は AOS の DS の外形図からの読み取り | 標準の SOT-23(1 G、2 S、3 D)と同じ |
| 18 | 汎用の抵抗・コンデンサの型番は一つずつ確かめていない | 在庫確認のときに同等品へ置き換え可 |
| 19 | 電池なし・JP1 閉で充電を許可すると SYS が振れる | ファームウェアで CE を High に保つ |
| 20 | XIAO の裏面の BAT パッドはモジュールの下に隠れ、手はんだでは届かない | 小型版: BAT+ のランドを 0.9 mm のめっき穴にした(`XIAO_nRF52840_SMD_BATHOLE`、B 面に 1.7 mm の露出ランド)。端面をはんだ付けした後、裏から穴にはんだを流す(`bringup.md` §0)。穴は部品穴で、埋めない・ふさがない。BAT− は穴なし(GND は端面 13 から)。dev 版は従来のランドのまま |
| 21 | Q1 のターンオフ(レビュー): 47 kΩ / 4.7 kΩ ではミラー区間を含め 70–90 µs。余剰電力があると 18 V でのオン・オフが通常動作になり、Q1 に 0.5–1.5 W 出る見込み | R7 47 k → 10 kΩ、R8 4.7 k → 2.2 kΩ(どちらも 0603。その後 #33 で更に変更)。オン中の損失は (VRECT − 12 V) / 2.2 kΩ ≈ 2.7 mA と 12 V / 10 kΩ = 1.2 mA。VB が高いまま Q2 が入った瞬間は R8 に数 W かかる(VRECT が上がるまでの短時間)。**実際のゲート回路での過渡解析はまだ**。定数と Q1 の放熱銅箔はその結果で決める |
| 22 | Cs ランドの電流(レビュー): コイル電流がそのまま流れ、10 W / 6 V で実効 1.85 A。0603 のジャンパは 1 A | R1–R3 を 1206 の 0 Ω(2 A)に。Cs を載せる場合、1–2 A で 100–190 V かかるので、C0G 250 V 以上を 1206 で(仕様 §3.1 の「0603、100 V 以上」から変更) |
| 23 | TVS の記号が双方向(`Device:D_TVS`)で、極性が図から読めない | `Device:D_Zener`(1 = カソード)に替えた。部品は単方向の SMAJ のまま |
| 24 | PMID(= VRECT、通常 18 V)に 25 V 品 | C16–C18 を 35 V 品(0805)に |
| 25 | XIAO なしでは `+3V3`、I2C、INT が浮く(6.78 MHz の磁界中で BQ25798 の入力が浮く) | R43(1 MΩ、`+3V3` → GND)を追加 |
| 26 | R34(SYS → BOOST_EN)100 kΩ は BOOST_OFF 中に 42 µA | 1 MΩ に。電池だけのときも昇圧と TPS25821 は動いたまま(既定)。2026-12-23 に決定: 受電の有無で USB 出力を切らない。BOOST_OFF はファームの任意の制御(電池低下など)だけ |
| 27 | 既定の VINDPM は接続時の VBUS で決まる(BQ25798 §7.3.4.4)。弱い磁界で立ち上がると 4 V 前後に固定される | 回路では直さない。ファームが起動直後に VINDPM を書く。仕様 §3.4 の「6 V 以上」は XIAO 起動後のみ |
| 28 | U1 は VDD < 0.8 V で出力不定(§7.5 注 1)。Q1 がオフのとき VRECT を持ち上げる経路はない | まず起きないと考えるが保証はない。試作で VRECT 0 V、VB 5–60 V で EN_G が上がることを確かめる |
| 29 | VB の開放電圧が 64.4 V(D4 の降伏の下限)を超える結合では D4 が連続で導通して過熱する | コイルと結合の条件で確認 |
| 30 | C4 は 10 nF だけで、13.56 MHz のリプルは Q1 → C9 / C7 / C8 を通る | レイアウトで C9 を Q1 のドレインの直近に置く |
| 31 | J4 は 2 ピン（NTC なし、TS は JP1 経由の固定 10 k）。電池の逆接保護なし | 電池パックの極性を実物で確認 |
| 32 | 比較器のしきい値(レビュー): 18 V では行き過ぎが 1–6 V あり TVS に届く | R13 を 976 k → 866 kΩ に(16.07 V) |
| 33 | Q1 のゲート定数(レビュー、過渡解析 `sim/gate/`) | R7 を 4.7 kΩ、R8 を 1 kΩ(0603)に。#21 の 10 k / 2.2 k から更に下げた。オン中の消費は (VRECT − 12 V) / 1 kΩ、VRECT 16 V で 4 mA、16 mW |
| 34 | VRECT の容量(レビュー) | 10 µF 50 V を 2 個 → 4 個(C41、C42 を追加) |
| 35 | Q1 の損失(レビュー): 強い磁界でのオン・オフで平均 0.75–1.25 W | レイアウトでドレインとソースに 1 W 分の銅箔 |
| 36 | Q1 の Si7113ADN が在庫 0(`stock.md`) | DMP10H400SE-13(SOT-223)に替えた(§2.3)。オン抵抗が増え、損失は 1.5 A で 0.68–1 W |
| 37 | U1 の TLV6710DDCR が在庫 0(`stock.md`) | TPS3701DDCR に替えた(§2.6、ピンと極性は同じ) |
| 38 | U4 の TPS61022RWUR が在庫 0(`stock.md`) | TPS61235PRWLR(5.1 V 固定)に替えた(§2.9)。帰還の分圧 R32、R33、C31 を削除、INACT を TP14 へ |
| 39 | USB の表示が 1.5 A 固定だと、小さい電池でも相手が 1.5 A まで取れる | U5 の CHG を XIAO D10 へ、R44 100 kΩ で GND。既定 500 mA、ファームで 1.5 A。TP11 は R44 に置き換え(R44 の 1 番が D10 の測定点) |
| 40 | 電池の入出力と USB の消費をロガーとして記録したい(小型版) | INA3221(U8)と 20 mΩ(R45、+5V → +5V_USB)、10 mΩ(R46、J4 の + → BAT)を追加。BATP と MAX17048 は BAT(充電 IC 側)のままで、充電中は電池端子の電圧を I·R だけ高く見る(安全側)。VRECT は 26 V を超えうるので INA3221 にはつながない。開発ボードは追加前の回路図で固定 |

## 4. ピンと接続(回路図から自動生成)

`tools/pin_tables.py` が `out/pin_nets.csv` から書く。全部品の表は `hardware/kicad/WPT-RX-NODE/out/pin_nets.csv`。

<!-- pin tables -->

#### J5 OUT 5V 1.5A

| pin | name | net |
|---|---|---|
| A1 | GND | GND |
| A4 | VBUS | VBUS_OUT |
| A5 | CC1 | CC1 |
| A6 | D+ | USB_DP |
| A7 | D- | USB_DM |
| A8 | SBU1 | not connected |
| A9 | VBUS | VBUS_OUT |
| B1 | GND | GND |
| B4 | VBUS | VBUS_OUT |
| B5 | CC2 | CC2 |
| B6 | D+ | USB_DP |
| B7 | D- | USB_DM |
| B8 | SBU2 | not connected |
| B9 | VBUS | VBUS_OUT |
| SH | SHIELD | GND |
| A12 | GND | GND |
| B12 | GND | GND |

#### Q1 DMP10H400SE

| pin | name | net |
|---|---|---|
| 1 | G | Q1_G |
| 2 | D | VRECT |
| 3 | S | VB |

#### U1 TPS3701

| pin | name | net |
|---|---|---|
| 1 | OUTA | not connected |
| 2 | GND | GND |
| 3 | INA | GND |
| 4 | INB | OV_SENSE |
| 5 | VDD | OV_VDD |
| 6 | OUTB | EN_G |

#### U2 BQ25798

| pin | name | net |
|---|---|---|
| 1 | STAT | STAT |
| 2 | VBUS | VRECT |
| 3 | VBUS | VRECT |
| 4 | BTST1 | BTST1 |
| 5 | REGN | REGN |
| 6 | D+ | CHG_DP |
| 7 | D- | CHG_DM |
| 8 | VAC2 | VRECT |
| 9 | VAC1 | VRECT |
| 10 | ACDRV2 | GND |
| 11 | ACDRV1 | GND |
| 12 | QON | QON |
| 13 | CE | CHG_CE |
| 14 | SCL | SCL |
| 15 | SDA | SDA |
| 16 | TS | TS |
| 17 | ILIM_HIZ | ILIM_HIZ |
| 18 | BATP | BATP |
| 19 | BTST2 | BTST2 |
| 20 | PROG | PROG |
| 21 | /INT | CHG_INT |
| 22 | BAT | BAT |
| 23 | BAT | BAT |
| 24 | SDRV | SDRV |
| 25 | SYS | SYS |
| 26 | SW2 | SW2 |
| 27 | GND | GND |
| 28 | SW1 | SW1 |
| 29 | PMID | PMID |

#### U3 MAX17048

| pin | name | net |
|---|---|---|
| 1 | CTG | GND |
| 2 | CELL | BAT |
| 3 | VDD | BAT |
| 4 | GND | GND |
| 5 | /ALRT | GAUGE_ALRT |
| 6 | QSTRT | GND |
| 7 | SCL | SCL |
| 8 | SDA | SDA |
| 9 | EP | GND |

#### U4 TPS61235P

| pin | name | net |
|---|---|---|
| 1 | PGND | GND |
| 2 | SW | SW_B |
| 3 | VIN | SYS |
| 4 | CC | GND |
| 5 | AGND | GND |
| 6 | FB | +5V |
| 7 | EN | BOOST_EN |
| 8 | INACT | BOOST_INACT |
| 9 | VOUT | +5V |

#### U5 TPS25821

| pin | name | net |
|---|---|---|
| 1 | IN | +5V_USB |
| 2 | IN | +5V_USB |
| 3 | CHG | USB_CHG_1A5 |
| 4 | EN | +5V_USB |
| 5 | /FAULT | USB_FAULT |
| 6 | /SINK | not connected |
| 7 | POL | not connected |
| 8 | REF | USB_REF |
| 9 | CC1 | CC1 |
| 10 | GND | GND |
| 11 | CC2 | CC2 |
| 12 | OUT | VBUS_OUT |
| 13 | GND | GND |

#### U6 XIAO nRF52840

| pin | name | net |
|---|---|---|
| 1 | D0/A0/P0.02 | VRECT_SENSE |
| 2 | D1/A1/P0.03 | VB_SENSE |
| 3 | D2/A2/P0.28 | REJECT |
| 4 | D3/A3/P0.29 | EN_G_MON |
| 5 | D4/SDA/P0.04 | SDA |
| 6 | D5/SCL/P0.05 | SCL |
| 7 | D6/TX/P1.11 | CHG_INT |
| 8 | D7/RX/P1.12 | USB_FAULT |
| 9 | D8/SCK/P1.13 | BOOST_OFF |
| 10 | D9/MISO/P1.14 | CHG_EN |
| 11 | D10/MOSI/P1.15 | USB_CHG_1A5 |
| 12 | 3V3 | +3V3 |
| 13 | GND | GND |
| 14 | 5V(VBUS) | XIAO_5V |
| 15 | BAT+ | XIAO_BAT |
| 16 | BAT- | GND |

#### U7 LM66100

| pin | name | net |
|---|---|---|
| 1 | VIN | SYS |
| 2 | GND | GND |
| 3 | /CE | XIAO_CE |
| 4 | NC | not connected |
| 5 | ST | GND |
| 6 | VOUT | XIAO_BAT |

#### U8 INA3221

| pin | name | net |
|---|---|---|
| 1 | IN-3 | GND |
| 2 | IN+3 | not connected |
| 3 | GND | GND |
| 4 | VS | +3V3 |
| 5 | A0 | GND |
| 6 | SCL | SCL |
| 7 | SDA | SDA |
| 8 | WARNING | not connected |
| 9 | CRITICAL | not connected |
| 10 | PV | not connected |
| 11 | IN-1 | +5V_USB |
| 12 | IN+1 | +5V |
| 13 | TC | not connected |
| 14 | IN-2 | BAT |
| 15 | IN+2 | BAT_PACK |
| 16 | VPU | +3V3 |
| 17 | EP | GND |

<!-- /pin tables -->
