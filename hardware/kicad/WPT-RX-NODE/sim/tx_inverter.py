"""TX matching as an impedance inverter (T: series L, shunt C, then coil tuned to +jX0).
Coil current = V1/X0 regardless of what the nodes do. Compare all-on vs all-open."""
import sys, warnings, numpy as np
warnings.filterwarnings('ignore'); sys.path.insert(0, '.')
from fund_model import *
L1, Q1, L2, Q2, Vpp = 2.0e-6, 200, 1.0e-6, 60, 24.0
r1, r2 = coil(L1, Q1)['r'], coil(L2, Q2)['r']
R_ac = 8/np.pi**2*14.4
V1 = 4*Vpp/np.pi
XEXTRA = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0
for k in [0.02, 0.03, 0.05]:
    R_opt = r2*np.sqrt(1+k**2*Q1*Q2)
    rx = dict(L=L2, r=r2, **match_lmatch(L2, r2, R_ac, R_opt))
    for nn in [1, 2]:
        on = [dict(rx=rx, k=k, state='on', R_ac=R_ac)]*nn
        Zr, pre = reflected(on, L1)
        X0 = np.sqrt(25.0*(r1+Zr.real))
        for label, nodes in [('on', on), ('open', [dict(rx=rx, k=k, state='open_dc', R_ac=R_ac)]*nn)]:
            Zr2, pre2 = reflected(nodes, L1)
            Zc = r1 + Zr2 + 1j*X0          # coil loop incl. its series C, tuned to +jX0
            Zsh = -1j*X0
            Zin = 1j*X0 + 1j*XEXTRA + Zsh*Zc/(Zsh+Zc)
            Iin = V1/Zin
            Icoil = Iin*Zsh/(Zsh+Zc)
            Pin = 0.5*(V1*np.conj(Iin)).real
            Ptxc = 0.5*abs(Icoil)**2*r1
            Pl = 0
            for n, (Z2, frac, M) in zip(nodes, pre2):
                if n['state'] == 'on':
                    I2 = w*M*abs(Icoil)/abs(Z2); Pl += 0.5*(abs(I2*frac))**2*R_ac
            print(f'k={k:.2f} nodes={nn} {label:4s}: Zin {abs(Zin):7.1f} ohm {np.degrees(np.angle(Zin)):+4.0f}deg  Pin {Pin:5.1f} W  loads {Pl:4.1f} W  TXcoil {Ptxc:4.1f} W  Icoil {abs(Icoil):4.1f} A pk')
