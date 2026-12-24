#!/usr/bin/env python3
"""Close the connections Freerouting left open with the finishing maze router of the MiniscopeZero mk2 layout
study (finish.py and lib.py in MiniscopeZero_mk2/pcb/feasibility; set MK2_FEASIBILITY if it is elsewhere).

It routes each open net at the width and clearance of its net class, read from the .kicad_pro beside the board,
on F, In2 and B (In1 is the GND plane; on 6 layers also In3, with In1 and In4 the planes), with through vias, and keeps to rule areas (the no-via areas on SMD pads).
It does not know the 0.5 mm that other nets keep from the HV class: make_board.py checks the result with DRC and
drops it if it brings a clearance violation.

usage: finish_open.py <board.kicad_pcb> <variant> [seconds per net]   (the board is changed in place)
"""
import collections
import os
import sys

MK2 = os.environ.get('MK2_FEASIBILITY', os.path.expanduser('~/GitHub/MiniscopeZero_mk2/pcb/feasibility'))


class Rules:
    def __init__(self, cfg):
        self.track = cfg['track']; self.clearance = cfg['clearance']; self.edge = cfg['edge']
        self.via = cfg['via']; self.uvia = cfg['via']; self.uvia_spans = []
        self.desc = 'rx-node'; self.six = cfg.get('layers', 4) == 6

    def layer_names(self):                         # 6 layers (compact): In1 and In4 are the GND planes
        return ['F.Cu', 'In1.Cu', 'In2.Cu', 'In3.Cu', 'In4.Cu', 'B.Cu'] if self.six else ['F.Cu', 'In1.Cu', 'In2.Cu', 'B.Cu']

    def plane_layers(self):
        return ['In1.Cu', 'In4.Cu'] if self.six else ['In1.Cu']


def run(path, cfg, tmax=60.0, ripup=3):
    if MK2 not in sys.path:
        sys.path.insert(0, MK2)
    import finish                                  # noqa: E402  (MiniscopeZero_mk2/pcb/feasibility)
    rules = Rules(cfg)
    f = finish.finish(path, rules, tmax, verbose=False)
    tried = collections.Counter()
    for _ in range(ripup):
        if not f['failed']:
            break
        if not finish.ripup_pass(path, rules, f['failed'], tmax=40.0, verbose=False, tried=tried):
            break
        f = finish.finish(path, rules, tmax, verbose=False)
    return f


if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import variants
    print(run(sys.argv[1], variants.CONFIG[sys.argv[2]], float(sys.argv[3]) if len(sys.argv) > 3 else 60.0))
    sys.stdout.flush()
    os._exit(0)
