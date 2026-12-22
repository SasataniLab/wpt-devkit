"""Additive Freerouting: every track on the board is held fixed; only the open connections are routed.
IN1=1 lets the router use In1 (the GND plane) as a signal layer for them.
usage: add_route.py <board.kicad_pcb (with .kicad_pro/.kicad_dru beside)> <variant> [passes]"""
import os, sys
TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS)
import pcbnew
import make_board as M
import pcbroute as R
import variants

path, v = sys.argv[1], sys.argv[2]
passes = int(sys.argv[3]) if len(sys.argv) > 3 else 20
cfg = variants.CONFIG[v]
d = os.path.dirname(path)
b = pcbnew.LoadBoard(path)
print('before', R.unrouted(b), flush=True)
unlocked = set()
boxes = [tuple(float(v) for v in bx.split(',')) for bx in os.environ.get('UNLOCK_BOX', '').split(';') if bx]
inbox = lambda t: any(min(t.GetStart().x, t.GetEnd().x) / 1e6 >= x0 and max(t.GetStart().x, t.GetEnd().x) / 1e6 <= x1 and
                      min(t.GetStart().y, t.GetEnd().y) / 1e6 >= y0 and max(t.GetStart().y, t.GetEnd().y) / 1e6 <= y1 for x0, y0, x1, y1 in boxes)
free = []
for t in b.GetTracks():
    if not t.IsLocked():
        if inbox(t):
            free.append(t.m_Uuid.AsString())
        else:
            unlocked.add(t.m_Uuid.AsString()); t.SetLocked(True)
print('free in boxes', len(free), flush=True)
fills = []
for z in list(b.Zones()):
    if z.GetZoneName() in ('GND_F', 'GND_In2', 'GND_In3', 'GND_B') + (('GND_In1',) if os.environ.get('IN1') else ()):
        fills.append(z.GetZoneName()); b.Delete(z)
R.remove_rule_areas(b, '_padvia')
R.pad_via_keepouts(b)
pcbnew.SaveBoard(path, b)
b = pcbnew.LoadBoard(path)
dsn = os.path.join(d, 'add.dsn'); ses = os.path.join(d, 'add.ses')
R.export_dsn(b, dsn, cfg['edge'], cfg['clearance'], cfg['track'], power_layers=tuple(l for l in M.stack(cfg)['planes'] if not (os.environ.get('IN1') and l == 'In1.Cu')),
             class_clearance=[(a, cc, cfg['clearance']) for a, cc in (('HV', 'HV'), ('HV', 'HVSIG'), ('HVSIG', 'HVSIG'))] + M.HV_APART)
SIG = ' '.join(l for l in M.stack(cfg)['all'] if l not in M.stack(cfg)['planes'])
slow = [n for n in os.environ.get('IN1_NETS', '').split(',') if n]
if slow:
    import re
    t = open(dsn).read()
    t = t.replace('        (use_via "Via[0-3]_500:250_um")\n      )',
                  '        (use_via "Via[0-3]_500:250_um")\n        (use_layer ' + SIG + ')\n      )')
    for n in slow:
        done = 0
        for cls in ('kicad_default', 'Power'):
            i = t.index('(class ' + cls); j = t.index('(circuit', i)
            head, k = re.subn(r'(?<=\s)/' + re.escape(n) + r'(?=\s)', '', t[i:j])
            t = t[:i] + head + t[j:]; done += k
        assert done == 1, n
    k = t.index('    (class_class')
    t = t[:k] + '    (class SLOW ' + ' '.join('/' + n for n in slow) + '\n      (circuit\n        (use_via "Via[0-3]_500:250_um")\n        (use_layer In1.Cu ' + SIG + ')\n      )\n      (rule\n        (width %d)\n        (clearance 154)\n      )\n    )\n' % int(os.environ.get('SLOW_W', '150')) \
        + '    (class_class (classes HV SLOW) (rule (clearance 504)))\n    (class_class (classes HVSIG SLOW) (rule (clearance 504)))\n' + t[k:]
    open(dsn, 'w').write(t)
R.route(dsn, ses, passes=passes, threads=4, timeout=1500, log=os.path.join(d, 'add.log'),
        extra=['--router.optimizer.enabled=false', '--router.copper_to_edge_clearance_um=%d' % round(cfg['edge'] * 1000)])
key = lambda t: (t.GetStart().x // 1000, t.GetStart().y // 1000, t.GetEnd().x // 1000, t.GetEnd().y // 1000,
                 -1 if t.Type() == pcbnew.PCB_VIA_T else t.GetLayer())
if os.path.exists(ses):
    for t in [t for t in b.GetTracks() if t.m_Uuid.AsString() in set(free)]:
        b.Delete(t)
    have = {key(t) for t in b.GetTracks()}
    n0 = len(list(b.GetTracks()))
    R.import_ses(b, ses, cfg['via'])
    added = 0
    for t in list(b.GetTracks()):
        if not t.IsLocked() and key(t) in have:
            b.Delete(t)
        elif not t.IsLocked():
            added += 1
    print('added', added, flush=True)
for t in b.GetTracks():
    if t.m_Uuid.AsString() in unlocked:
        t.SetLocked(False)
R.remove_rule_areas(b, '_padvia')
W, H = cfg['size']
box = [(-1, -1), (W + 1, -1), (W + 1, H + 1), (-1, H + 1)]
for name in fills:
    if name == 'GND_In1':
        R.add_zone(b, 'GND', 'In1.Cu', box, clearance=cfg['clearance'], minw=0.2, name='GND_In1')
    else:
        R.add_zone(b, 'GND', name.split('_')[1] + '.Cu', box, clearance=cfg['clearance'] + 0.05, minw=0.2, priority=0, name=name)
R.fill(b)
R.remove_dangling(b)
R.fill(b)
pcbnew.SaveBoard(path, b)
print('after', R.unrouted(b), flush=True)
sys.stdout.flush()
os._exit(0)
