"""Fundamental-frequency (phasor) model: class-D TX + series-tuned TX coil + N receiver nodes.

Rectifier+charger is a linear R_ac = 8/pi^2 * R_dc in the "on" state.
Detune states per node:
  'on'        : normal
  'short_in'  : FETs short both bridge inputs to GND  -> Z_load = 0   (review doc proposal, option A)
  'open_dc'   : switch opens DC side                   -> Z_load = inf (option C)
  'short_coil': switch across coil in front of Cs     (option E)
All values are assumptions for a 6.78 MHz small node; see README.
"""
import numpy as np
from scipy.optimize import fsolve

f0 = 6.78e6
w = 2 * np.pi * f0


def coil(L, Q):
    return dict(L=L, r=w * L / Q)


def par(a, b):
    if a is None:
        return b
    if b is None:
        return a
    if a == 0 or b == 0:
        return 0
    return a * b / (a + b)


def match_lmatch(L, r, R_load, R_target):
    """Cp across coil, Cs in series to load. Loop sees r + jwL + Z' with Z' = R_target - jwL."""
    X = w * L

    def eq(v):
        Xp, Xs = np.exp(v)
        Zp = -1j * Xp
        Zb = R_load - 1j * Xs
        Z = Zp * Zb / (Zp + Zb)
        return [Z.real - R_target, Z.imag + X]

    best = None
    for gp in np.linspace(0, 6, 13):
        for gs in np.linspace(0, 8, 17):
            sol, info, ier, _ = fsolve(eq, [gp, gs], full_output=True)
            if ier == 1 and np.max(np.abs(eq(sol))) < 1e-6:
                best = sol
                break
        if best is not None:
            break
    if best is None:
        raise ValueError('no L-match solution')
    Xp, Xs = np.exp(best)
    return dict(Cp=1 / (w * Xp), Cs=1 / (w * Xs))


def rx_impedance(rx, state, R_ac):
    """Impedance of the RX loop seen by the induced EMF, and the split of the coil current.
    Returns Z_loop, function giving (I_load / I_coil)."""
    L, r, Cp, Cs = rx['L'], rx['r'], rx.get('Cp'), rx.get('Cs')
    ZL = 1j * w * L + r
    Zp = None if not Cp else 1 / (1j * w * Cp)
    Zs = 0 if not Cs else 1 / (1j * w * Cs)
    if state == 'on':
        Zb = Zs + R_ac
    elif state == 'short_in':
        Zb = Zs + 0
    elif state == 'open_dc':
        Zb = None  # open
    elif state == 'short_coil':
        return ZL + 1e-3, 0.0  # coil terminals shorted (switch 1 mOhm)
    else:
        raise ValueError(state)
    Zx = par(Zp, Zb) if Zb is not None else Zp
    if Zx is None:  # open, no Cp
        return np.inf, 0.0
    if Zb is None:
        frac = 0.0
    elif Zp is None:
        frac = 1.0
    else:
        frac = Zp / (Zp + Zb)  # current divider
    return ZL + Zx, frac


def tx_lmatch(L, r, R_in, Z_reflect_nom=0):
    """Bridge -> Cs1 (series) -> node; Cp1 across the coil loop (r + jwL + reflected).
    Designed so that Zin = R_in at the nominal reflected impedance."""
    X = w * L

    def eq(v):
        Xp, Xs = np.exp(v)
        Zc = r + 1j * X + Z_reflect_nom
        Zp = -1j * Xp
        Z = -1j * Xs + Zp * Zc / (Zp + Zc)
        return [Z.real - R_in, Z.imag]

    for gp in np.linspace(0, 8, 33):
        for gs in np.linspace(0, 8, 33):
            sol, info, ier, _ = fsolve(eq, [gp, gs], full_output=True)
            if ier == 1 and np.max(np.abs(eq(sol))) < 1e-6:
                Xp, Xs = np.exp(sol)
                return dict(L=L, r=r, Cp=1 / (w * Xp), Cs=1 / (w * Xs))
    raise ValueError('no TX match')


def reflected(nodes, L1):
    Zr = 0
    pre = []
    for n in nodes:
        Z2, frac = rx_impedance(n['rx'], n['state'], n['R_ac'])
        M = n['k'] * np.sqrt(L1 * n['rx']['L'])
        if not np.isinf(Z2):
            Zr += (w * M) ** 2 / Z2
        pre.append((Z2, frac, M))
    return Zr, pre


def solve(tx, nodes, Vpp):
    """tx: dict(L, r, Cp, Cs) from tx_lmatch (Cp=None -> series tuned with Cs only)."""
    V1 = 4 * Vpp / np.pi  # fundamental peak of the differential square wave
    Zr, pre = reflected(nodes, tx['L'])
    Zc = tx['r'] + 1j * w * tx['L'] + Zr
    Zs = 1 / (1j * w * tx['Cs'])
    if tx.get('Cp'):
        Zp = 1 / (1j * w * tx['Cp'])
        Zin = Zs + Zp * Zc / (Zp + Zc)
        Icoil = V1 / Zin * Zp / (Zp + Zc)
    else:
        Zin = Zs + Zc
        Icoil = V1 / Zin
    Iin = V1 / Zin
    out = dict(Zin=Zin, Iin=abs(Iin), Icoil=abs(Icoil), Pin=0.5 * (V1 * np.conj(Iin)).real,
               phase_deg=np.degrees(np.angle(Zin)), nodes=[])
    for n, (Z2, frac, M) in zip(nodes, pre):
        emf = -1j * w * M * Icoil
        if np.isinf(Z2):
            I2 = 0
        else:
            I2 = emf / Z2
        Iload = I2 * frac
        rx = n['rx']
        # voltage at the bridge input (across Cp if present), useful for the open case
        if n['state'] == 'open_dc':
            if rx.get('Cp'):
                Vbr = abs(I2 / (1j * w * rx['Cp']))
            else:
                Vbr = abs(emf)
        elif n['state'] == 'on':
            Vbr = abs(Iload) * n['R_ac']
        else:
            Vbr = 0.0
        out['nodes'].append(dict(I2=abs(I2), Pcoil=0.5 * abs(I2) ** 2 * rx['r'],
                                 Pload=0.5 * abs(Iload) ** 2 * (n['R_ac'] if n['state'] == 'on' else 0),
                                 Vbr_pk=Vbr, emf_pk=abs(emf)))
    return out
