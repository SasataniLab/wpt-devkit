#!/usr/bin/env python3
"""Rip up the unlocked copper of the given nets, and of every net still open, and let Freerouting route them
again on the board as it is (everything else stays). usage: reroute_nets.py <variant> NET [NET ...]
(changes scratch/<v>/WPT-RX-NODE-<v>.kicad_pcb)"""
import os
import sys

import pcbnew

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_board as M  # noqa: E402
import pcbroute as R  # noqa: E402
import variants  # noqa: E402

v = sys.argv[1]
nets = {('/' + n if not n.startswith('/') else n) for n in sys.argv[2:]}
cfg = variants.CONFIG[v]
scratch = os.path.join('scratch', v); base = 'WPT-RX-NODE-' + v
path = os.path.join(scratch, base + '.kicad_pcb')
M.write_project(scratch, base, cfg)
d = R.drc(path, os.path.join(scratch, 'drc_reroute.json'), parity=False)
for u in d['unconnected_items']:
    for it in u['items']:
        if '[' in it['description']:
            nets.add(it['description'].split('[')[1].split(']')[0])
b = pcbnew.LoadBoard(path)
nets.discard('GND')
print('rerouting', sorted(nets), flush=True)
gone = 0
for t in list(b.GetTracks()):
    if t.GetNetname() in nets and not t.IsLocked():
        b.Delete(t); gone += 1
# the GND fills of F, In2 and B (added after routing) out while routing; the via keep-outs on SMD pads in
fills = []
for z in list(b.Zones()):
    if z.GetZoneName() in ('GND_F', 'GND_In2', 'GND_In3', 'GND_B'):
        fills.append(z.GetZoneName()); b.Delete(z)
R.pad_via_keepouts(b)
pcbnew.SaveBoard(path, b)
b = pcbnew.LoadBoard(path)
dsn = os.path.join(scratch, 'reroute.dsn'); ses = os.path.join(scratch, 'reroute.ses')
R.export_dsn(b, dsn, cfg['edge'], cfg['clearance'], cfg['track'], power_layers=tuple(M.stack(cfg)['planes']),
             class_clearance=[(a, cc, cfg['clearance']) for a, cc in (('HV', 'HV'), ('HV', 'HVSIG'), ('HVSIG', 'HVSIG'))] + M.HV_APART)
R.route(dsn, ses, passes=int(os.environ.get('PASSES', 20)), threads=4, timeout=1500, log=os.path.join(scratch, 'reroute.log'),
        extra=['--router.optimizer.enabled=false', '--router.copper_to_edge_clearance_um=%d' % round(cfg['edge'] * 1000)])
if os.path.exists(ses):
    for t in list(b.GetTracks()):            # the session holds every wire: start again from the locked copper
        if not t.IsLocked():
            b.Delete(t)
    print('imported', R.import_ses(b, ses, cfg['via']), flush=True)
    key = lambda t: (t.GetStart().x // 1000, t.GetStart().y // 1000, t.GetEnd().x // 1000, t.GetEnd().y // 1000,
                     -1 if t.Type() == pcbnew.PCB_VIA_T else t.GetLayer())
    locked = {key(t) for t in b.GetTracks() if t.IsLocked()}
    for t in list(b.GetTracks()):
        if not t.IsLocked() and key(t) in locked:
            b.Delete(t)
    R.remove_dangling(b)
R.remove_rule_areas(b, '_padvia')
W, H = cfg['size']
box = [(-1, -1), (W + 1, -1), (W + 1, H + 1), (-1, H + 1)]
for name in fills:
    R.add_zone(b, 'GND', name.split('_')[1] + '.Cu', box, clearance=cfg['clearance'] + 0.05, minw=0.2, priority=0, name=name)
R.fill(b)
pcbnew.SaveBoard(path, b)
print('removed', gone, 'unrouted', R.unrouted(b), flush=True)
sys.stdout.flush()
os._exit(0)
