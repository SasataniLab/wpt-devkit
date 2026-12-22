#!/usr/bin/env python3
"""Widen what is still narrow on the load-current nets as far as the copper around allows, and twin their single
vias. usage: widen_power.py <variant>  (changes scratch/<v>/WPT-RX-NODE-<v>.kicad_pcb)"""
import os
import sys

import pcbnew

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_board as M  # noqa: E402
import pcbroute as R  # noqa: E402
import variants  # noqa: E402

v = sys.argv[1]
cfg = variants.CONFIG[v]
scratch = os.path.join('scratch', v); base = 'WPT-RX-NODE-' + v
path = os.path.join(scratch, base + '.kicad_pcb')
M.write_project(scratch, base, cfg)
b = pcbnew.LoadBoard(path)
hvn = set('/' + n for n in M.HV + M.HVSIG)
clr = lambda a, c: 0.5 if (a in hvn) != (c in hvn) else cfg['clearance']
tg = {'/' + n: cfg['power_final'] for n in M.POWER + M.HV}
print('widened', R.widen(b, tg, clr, cfg['edge'], steps=(1.0, 0.8, 0.6, 0.5, 0.4)), flush=True)
# the 3 A nets (SYS, BAT) further, to 2.5 mm where the copper around allows
big = {'/SYS': 2.5, '/BAT': 2.5}
print('widened 3 A nets', R.widen(b, big, clr, cfg['edge'], steps=(1.0, 0.8, 0.64, 0.48)), flush=True)
print('twin vias', R.twin_vias(b, set(tg), cfg['via'], clr, cfg['edge']), flush=True)
R.fill(b)
pcbnew.SaveBoard(path, b)
sys.stdout.flush()
os._exit(0)
