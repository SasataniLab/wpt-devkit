import sys, warnings
import numpy as np
warnings.filterwarnings('ignore')
sys.path.insert(0, '.')
from fund_model import *
L1, Q1, L2, Q2, Vpp = 2.0e-6, 200, 1.0e-6, 60, 24.0
R_ac = 8 / np.pi**2 * 14.4
r1, r2 = coil(L1, Q1)['r'], coil(L2, Q2)['r']
k_nom = 0.03
R_opt = r2 * np.sqrt(1 + k_nom**2 * Q1 * Q2)
designs = {'S': dict(L=L2, r=r2, Cp=None, Cs=1 / (w**2 * L2)),
           'L': dict(L=L2, r=r2, **match_lmatch(L2, r2, R_ac, R_opt))}
print('design k   | on: PloadA  PcoilA | short_in: PcoilA ZinPhase B_Pload | open_dc: PcoilA VbrA Zin B_Pload | noload VbrA')
for name, rx in designs.items():
    Zr, _ = reflected([dict(rx=rx, k=k_nom, state='on', R_ac=R_ac)] * 2, L1)
    tx = tx_lmatch(L1, r1, 25.0, Zr)
    for k in [0.01, 0.02, 0.03, 0.05, 0.08, 0.12]:
        res = {}
        for st in ['on', 'short_in', 'open_dc', 'noload']:
            A = dict(rx=rx, k=k, state='on' if st == 'noload' else st, R_ac=R_ac * (100 if st == 'noload' else 1))
            B = dict(rx=rx, k=k_nom, state='on', R_ac=R_ac)
            res[st] = solve(tx, [A, B], Vpp)
        on, sh, op, nl = res['on'], res['short_in'], res['open_dc'], res['noload']
        print(f"{name} {k:.2f} | {on['nodes'][0]['Pload']:5.2f} {on['nodes'][0]['Pcoil']:5.2f} {on['phase_deg']:+4.0f} B{on['nodes'][1]['Pload']:5.2f} | "
              f"{sh['nodes'][0]['Pcoil']:5.2f} {sh['phase_deg']:+4.0f} {sh['nodes'][1]['Pload']:5.2f} | "
              f"{op['nodes'][0]['Pcoil']:5.2f} {op['nodes'][0]['Vbr_pk']:5.1f} {op['phase_deg']:+4.0f} {op['nodes'][1]['Pload']:5.2f} | {nl['nodes'][0]['Vbr_pk']:5.1f}")
