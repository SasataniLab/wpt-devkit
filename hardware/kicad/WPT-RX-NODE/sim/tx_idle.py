"""What the TX does when every node opens its DC side (nobody accepts power)."""
import sys, warnings, numpy as np
warnings.filterwarnings('ignore'); sys.path.insert(0, '.')
from fund_model import *
L1, Q1, L2, Q2, Vpp = 2.0e-6, 200, 1.0e-6, 60, 24.0
r1, r2 = coil(L1, Q1)['r'], coil(L2, Q2)['r']
R_ac = 8/np.pi**2*14.4
for k in [0.02, 0.03, 0.05]:
    R_opt = r2*np.sqrt(1+k**2*Q1*Q2)
    rx = dict(L=L2, r=r2, **match_lmatch(L2, r2, R_ac, R_opt))
    for nn in [1, 2]:
        on = [dict(rx=rx, k=k, state='on', R_ac=R_ac)]*nn
        Zr, _ = reflected(on, L1)
        for Rin in [25.0, 50.0]:
            tx = tx_lmatch(L1, r1, Rin, Zr)
            a = solve(tx, on, Vpp)
            b = solve(tx, [dict(rx=rx, k=k, state='open_dc', R_ac=R_ac)]*nn, Vpp)
            # TX coil loss
            la = 0.5*a['Icoil']**2*r1; lb = 0.5*b['Icoil']**2*r1
            pl = sum(n['Pload'] for n in a['nodes'])
            print(f'k={k:.2f} nodes={nn} match={Rin:.0f}ohm | on: Zin {abs(a["Zin"]):6.1f} {a["phase_deg"]:+4.0f}deg Pin {a["Pin"]:5.1f} W, loads {pl:4.1f} W, TXcoil {la:4.1f} W'
                  f' | all open: Zin {abs(b["Zin"]):7.1f} {b["phase_deg"]:+4.0f}deg Pin {b["Pin"]:5.2f} W, TXcoil {lb:5.2f} W, Icoil {b["Icoil"]:.1f} A pk (on {a["Icoil"]:.1f})')
