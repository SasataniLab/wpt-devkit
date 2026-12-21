import sys, json
import numpy as np
sys.path.insert(0, '.')
from fund_model import *

# ---- assumptions (labelled in README) ----
L1, Q1 = 2.0e-6, 200      # TX coil
L2, Q2 = 1.0e-6, 60       # RX coil, one axis
k_nom = 0.03
Vpp = 24.0
R_dc = 12.0**2 / 10.0     # VRECT 12 V, 10 W into BQ25798
R_ac = 8 / np.pi**2 * R_dc
tx_coil, rx_coil = coil(L1, Q1), coil(L2, Q2)
r1, r2 = tx_coil['r'], rx_coil['r']
R_opt = r2 * np.sqrt(1 + k_nom**2 * Q1 * Q2)

rx_designs = {
    'S (Cs only)': dict(L=L2, r=r2, Cp=None, Cs=1 / (w**2 * L2)),
    'L (Cp+Cs, opt. load)': dict(L=L2, r=r2, **match_lmatch(L2, r2, R_ac, R_opt)),
    'P (Cp only)': dict(L=L2, r=r2, Cp=1 / (w**2 * L2), Cs=None),
}

print(f'R_dc={R_dc:.1f}  R_ac={R_ac:.2f}  r1={r1:.3f}  r2={r2:.3f}  R_opt(loop)={R_opt:.2f}')
for name, rx in rx_designs.items():
    cp = rx['Cp'] or 0; cs = rx['Cs'] or 0
    print(f'{name}: Cp={cp*1e12:.0f} pF  Cs={cs*1e12:.0f} pF')

rows = []
for name, rx in rx_designs.items():
    # TX matched to 25 ohm with this node on at k_nom
    Zr_nom, _ = reflected([dict(rx=rx, k=k_nom, state='on', R_ac=R_ac)], L1)
    tx = tx_lmatch(L1, r1, 25.0, Zr_nom)
    for st in ['on', 'short_in', 'open_dc', 'short_coil', 'noload']:
        if st == 'noload':
            nodes = [dict(rx=rx, k=k_nom, state='on', R_ac=R_ac * 30)]  # charger nearly stops drawing
        else:
            nodes = [dict(rx=rx, k=k_nom, state=st, R_ac=R_ac)]
        # second node B always on, same k, to see the effect on a neighbour
        nodes.append(dict(rx=rx, k=k_nom, state='on', R_ac=R_ac))
        o = solve(tx, nodes, Vpp)
        a, b = o['nodes']
        rows.append(dict(design=name, state=st, Zin=f"{abs(o['Zin']):.1f} ohm {o['phase_deg']:+.0f} deg",
                         Pin=o['Pin'], Icoil_tx=o['Icoil'], A_Pload=a['Pload'], A_Pcoil=a['Pcoil'],
                         A_I2=a['I2'], A_Vbr=a['Vbr_pk'], B_Pload=b['Pload']))

hdr = ['design', 'state', 'Zin', 'Pin', 'Icoil_tx', 'A_Pload', 'A_Pcoil', 'A_I2', 'A_Vbr', 'B_Pload']
print('\t'.join(hdr))
for r in rows:
    print('\t'.join(f'{r[h]:.2f}' if isinstance(r[h], float) else str(r[h]) for h in hdr))
json.dump(rows, open('study_rows.json', 'w'), indent=1, default=str)
