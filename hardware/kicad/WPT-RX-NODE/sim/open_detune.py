"""How far the RX resonance moves when the DC side is opened, under several assumptions.
Open DC side: bridge diodes stop conducting, so Cs no longer reaches ground except through the diodes'
junction capacitance. Effective series capacitance Cs_eff = Cs*Cj_eff/(Cs+Cj_eff).
Cj_eff: from one bridge input to the other through the off bridge = roughly Cj (two diodes in series, two paths).
Loop at open: L with Cp || Cs_eff. Coil current ratio open/on computed with fixed EMF and with the matched TX."""
import sys, warnings, numpy as np
warnings.filterwarnings('ignore'); sys.path.insert(0, '.')
from fund_model import *

def lmatch_for(L, Q, R_ac, k, Q1=200):
    r = w * L / Q
    R_t = r * np.sqrt(1 + k**2 * Q1 * Q)
    return r, match_lmatch(L, r, R_ac, R_t)

print('L_uH Q  P_W VR  k    | Cp_pF Cs_pF Cs/Cp | f_open/f0 (Cj=0) (Cj=50p) (Cj=150p) | I_open/I_on fixedEMF (Cj=0, 50p, 150p)')
for L in [0.5e-6, 1.0e-6, 2.0e-6]:
    for (P, VR) in [(10, 12), (5, 12), (2, 9)]:
        R_ac = 8/np.pi**2 * VR**2 / P
        for k in [0.02, 0.05]:
            Q = 60
            try:
                r, m = lmatch_for(L, Q, R_ac, k)
            except ValueError:
                print(f'{L*1e6:.1f} {Q} {P:>3} {VR:>2} {k:.2f} | no match'); continue
            Cp, Cs = m['Cp'], m['Cs']
            row = []
            cur = []
            Z_on = r + 1j*w*L + par(1/(1j*w*Cp), R_ac + 1/(1j*w*Cs))
            for Cj in [0, 50e-12, 150e-12]:
                Cse = 0 if Cj == 0 else Cs*Cj/(Cs+Cj)
                Ctot = Cp + Cse
                row.append(np.sqrt((Cp+Cs)/Ctot))  # f_open / f0 (since L*(Cp+Cs)≈1/w0^2 approx); exact below
                f_open = 1/(2*np.pi*np.sqrt(L*Ctot))/f0
                row[-1] = f_open
                Z_open = r + 1j*w*L + 1/(1j*w*Ctot)
                cur.append(abs(Z_on)/abs(Z_open))
            print(f'{L*1e6:.1f} {Q} {P:>3} {VR:>2} {k:.2f} | {Cp*1e12:5.0f} {Cs*1e12:5.0f} {Cs/Cp:5.2f} | '
                  + ' '.join(f'{x:6.3f}' for x in row) + ' | ' + ' '.join(f'{x:6.3f}' for x in cur))
