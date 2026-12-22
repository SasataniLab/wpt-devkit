#!/usr/bin/env python3
"""Vias in clearance violations set to the variant's smaller via (via_min). Boards imported before
pcbroute.import_ses kept the router's via sizes got every via at the large size, although the router had used
the small one in places. usage: shrink_vias.py <variant>  (changes scratch/<v>/WPT-RX-NODE-<v>.kicad_pcb)"""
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
dia, drill = cfg.get('via_min', cfg['via'])
for it in range(3):
    d = R.drc(path, os.path.join(scratch, 'drc_shrink.json'), parity=False)
    pos = set()
    for x in d['violations']:
        if x['type'] in ('clearance', 'hole_clearance', 'hole_to_hole', 'shorting_items'):
            for i in x['items']:
                if i['description'].startswith('Via'):
                    pos.add((round(i['pos']['x'], 3), round(i['pos']['y'], 3)))
    b = pcbnew.LoadBoard(path)
    n = 0
    for t in b.GetTracks():
        if t.Type() == pcbnew.PCB_VIA_T and not t.IsLocked():
            p = (round(t.GetPosition().x / 1e6, 3), round(t.GetPosition().y / 1e6, 3))
            if p in pos and t.GetWidth(pcbnew.F_Cu) > R.MM(dia) + 1000:
                t.SetWidth(pcbnew.F_Cu, R.MM(dia)); t.SetDrill(R.MM(drill)); n += 1
    R.fill(b)
    pcbnew.SaveBoard(path, b)
    print('pass', it, 'shrunk', n, flush=True)
    if n == 0:
        break
sys.stdout.flush()
os._exit(0)
