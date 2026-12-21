"""Time-domain check with ngspice: real diode bridges, VRECT capacitor, charger as constant-power load,
hysteretic comparator driving the detune switch. Mode A = FETs short bridge inputs; mode C = switch opens DC side.
TX bridge represented by its fundamental (4*VPP/pi sine) into the matched TX network."""
import subprocess, sys, numpy as np, os
f = 6.78e6
mode = sys.argv[1]            # A or C
kA = float(sys.argv[2]) if len(sys.argv) > 2 else 0.03
P_hi, P_lo, t_step, t_end = 6.0, 0.3, 0.3e-3, 1.0e-3
L1, r1, Cp1, Cs1 = 2e-6, 0.426, 188.56e-12, 87.48e-12
L2, r2, Cp2, Cs2 = 1e-6, 0.710, 299.7e-12, 253.5e-12
Vpp = 24.0
V1 = 4 * Vpp / np.pi
von, voff = 14.0, 13.0       # comparator window on VRECT

def rx(n, k_):
    s = f"""
* ---- receiver {n} ----
L{n} c{n}a c{n}r {L2}
R{n}c c{n}r c{n}b {r2}
Cp{n} c{n}a c{n}b {Cp2}
Cs{n} c{n}a x{n}1 {Cs2}
V{n}ref c{n}b x{n}2 0
D{n}1 x{n}1 vb{n} DS
D{n}2 x{n}2 vb{n} DS
D{n}3 0 x{n}1 DS
D{n}4 0 x{n}2 DS
K{n} L1 L{n} {k_}
"""
    if n == 'A' and mode == 'A':
        s += f"""SA1 x{n}1 0 vr{n} 0 SW
SA2 x{n}2 0 vr{n} 0 SW
Rlink{n} vb{n} vr{n} 1m
"""
    elif n == 'A' and mode == 'C':
        s += f"""Cvb{n} vb{n} 0 1n
SC{n} vb{n} vr{n} vr{n} 0 SWINV
Vtvs{n} tva{n} 0 0
Dtvs{n} tva{n} vb{n} TVS
Rleak{n} vb{n} 0 100k
"""
    else:
        s += f"Rlink{n} vb{n} vr{n} 1m\n"
    if n == 'B':
        return s + f"Cr{n} vr{n} 0 10u IC=12\nR{n}load vr{n} 0 24\n"
    s += f"""Cr{n} vr{n} 0 10u IC=12
B{n}load vr{n} 0 I = (time < {t_step} ? {P_hi} : {P_lo if n=='A' else P_hi}) * V(vr{n}) / max(V(vr{n})*V(vr{n}), 16)
"""
    return s

net = f"""* rx detune {mode}
.model DS D(IS=2e-5 N=1.05 RS=0.04 CJO=150p BV=100)
.model TVS D(IS=1e-12 BV=75 IBV=1m RS=0.5 CJO=300p)
.model SW SW(VT={(von+voff)/2} VH={(von-voff)/2} RON=0.02 ROFF=1e6)
.model SWINV SW(VT={(von+voff)/2} VH={(von-voff)/2} RON=1e6 ROFF=0.02)
Vtx in 0 SIN(0 {V1} {f})
Vsense in t1 0
Cs1 t1 t2 {Cs1}
Cp1 t2 0 {Cp1}
L1 t2 t3 {L1}
R1 t3 0 {r1}
{rx('A', kA)}
{rx('B', 0.03)}
.options method=gear reltol=1e-3 abstol=1e-9 vntol=1e-5
.tran 2n {t_end} 0 2n uic
.control
run
let pin = -v(in)*i(vsense)
meas tran PinHi avg pin from=0.25m to=0.3m
meas tran PinLo avg pin from=0.9m to=1.0m
let pcA = i(vAref)*i(vAref)*{r2}
meas tran PcoilA_hi avg pcA from=0.25m to=0.3m
meas tran PcoilA_lo avg pcA from=0.9m to=1.0m
meas tran VrA_max max v(vrA) from=0.3m to=1.0m
meas tran VrA_min min v(vrA) from=0.5m to=1.0m
meas tran VrB_lo avg v(vrB) from=0.9m to=1.0m
meas tran VrB_hi avg v(vrB) from=0.25m to=0.3m
meas tran VbA_max max v(vbA) from=0.3m to=1.0m
meas tran VbA_avg avg v(vbA) from=0.9m to=1.0m
let ptvs = v(vbA)*i(vtvsA)
meas tran PtvsA avg ptvs from=0.9m to=1.0m

meas tran ItxHi rms i(vsense) from=0.25m to=0.3m
meas tran ItxLo rms i(vsense) from=0.9m to=1.0m
meas tran IcoilA_lo rms i(vAref) from=0.9m to=1.0m
meas tran IcoilA_hi rms i(vAref) from=0.25m to=0.3m
meas tran t1 when v(vrA)=13.5 rise=2 from=0.3m
meas tran t2 when v(vrA)=13.5 rise=3 from=0.3m
meas tran PtxPF param='PinLo'

quit
.endc
.end
"""
open(f'rx_{mode}.cir', 'w').write(net)
r = subprocess.run(['ngspice', '-b', f'rx_{mode}.cir'], capture_output=True, text=True)
for line in (r.stdout + r.stderr).splitlines():
    if '=' in line and any(t in line.lower() for t in ['pin', 'pcoil', 'vra', 'vrb', 'vba', 'itx', 'icoil', 't1', 't2', 'ptvs']):
        print(line.strip())
