#!/usr/bin/env python3
"""Second finishing pass on a routed board, after make_board.py (run inside hardware/kicad/WPT-RX-NODE):
    python3 tools/post_board.py <variant> [seconds per net for the finishing router]
- the finishing maze router (tools/finish_open.py) again on what is still open, with more time;
- tracks narrower than the variant's track width (left by the finishing router's necking) widened back where
  they fit;
- labels again (tools/labels.py), fills, then the same DRC, BOM and result.json as make_board.py.
Works on scratch/<v>/WPT-RX-NODE-<v>.kicad_pcb (the routed board make_board.py leaves there) and writes boards/<v>."""
import json
import re
import os
import shutil
import sys

import pcbnew

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import finish_open  # noqa: E402
import labels  # noqa: E402
import make_board as M  # noqa: E402
import pcbroute as R  # noqa: E402
import variants  # noqa: E402


def fix_narrow(b, width, clearance_of):
    """tracks under `width` set to `width` where that collides with nothing; returns (fixed, left)"""
    items = [p for f in b.GetFootprints() for p in f.Pads()] + list(b.GetTracks())
    fixed = left = 0
    for t in list(b.GetTracks()):
        if t.Type() == pcbnew.PCB_VIA_T or t.GetWidth() >= R.MM(width) - 1000:
            continue
        seg = pcbnew.SHAPE_SEGMENT(t.GetStart(), t.GetEnd(), R.MM(width))
        ok = True
        for o in items:
            if o.GetNetname() == t.GetNetname() or not o.IsOnLayer(t.GetLayer()):
                continue
            if o.GetEffectiveShape(t.GetLayer()).Collide(seg, R.MM(clearance_of(t.GetNetname(), o.GetNetname()))):
                ok = False
                break
        if ok:
            t.SetWidth(R.MM(width)); fixed += 1
        else:
            left += 1
    return fixed, left


def remove_flagged(b, d):
    """delete the vias and track stubs DRC calls dangling, locked ones too (cell vias whose escape the router did
    not use, pieces of the load copper the router doubled); returns how many"""
    gone = 0
    for v in d['violations']:
        if v['type'] not in ('via_dangling', 'track_dangling'):
            continue
        for it in v['items']:
            net = re.search(r'\[(.*?)\]', it['description']).group(1)
            m = re.search(r'length ([0-9.]+) mm', it['description'])
            length = float(m.group(1)) if m else None
            x, y = R.MM(it['pos']['x']), R.MM(it['pos']['y'])
            for t in list(b.GetTracks()):
                if t.GetNetname() != net or (t.Type() == pcbnew.PCB_VIA_T) != (v['type'] == 'via_dangling'):
                    continue
                if t.Type() == pcbnew.PCB_VIA_T:
                    hit = abs(t.GetStart().x - x) < 2000 and abs(t.GetStart().y - y) < 2000
                else:
                    a, c = t.GetStart(), t.GetEnd()
                    if length is not None and abs(t.GetLength() / 1e6 - length) > 0.002:
                        continue                 # another track of the net that happens to share the point
                    hit = any(abs(px - x) < 2000 and abs(py - y) < 2000
                              for px, py in ((a.x, a.y), (c.x, c.y), ((a.x + c.x) // 2, (a.y + c.y) // 2)))
                if hit:
                    b.Delete(t); gone += 1
                    break
    return gone


def remove_covered(b):
    """delete tracks that lie wholly inside the copper of another track of their net on their layer (pieces the
    routers laid again over a trunk); returns how many"""
    import math
    def dist(px, py, t):
        a, c = t.GetStart(), t.GetEnd()
        dx, dy = c.x - a.x, c.y - a.y
        l2 = dx * dx + dy * dy
        u = 0 if l2 == 0 else max(0.0, min(1.0, ((px - a.x) * dx + (py - a.y) * dy) / l2))
        return math.hypot(px - (a.x + u * dx), py - (a.y + u * dy))
    tracks = [t for t in b.GetTracks() if t.Type() != pcbnew.PCB_VIA_T]
    by = {}
    for t in tracks:
        by.setdefault((t.GetNetCode(), t.GetLayer()), []).append(t)
    gone = []
    for t in tracks:
        a, c = t.GetStart(), t.GetEnd()
        pts = ((a.x, a.y), (c.x, c.y), ((a.x + c.x) / 2, (a.y + c.y) / 2))
        for o in by[(t.GetNetCode(), t.GetLayer())]:
            if o is t or o in gone or o.GetWidth() <= t.GetWidth() and o.GetLength() <= t.GetLength():
                continue
            if all(dist(x, y, o) <= o.GetWidth() / 2 for x, y in pts):
                gone.append(t)
                break
    for t in gone:
        b.Delete(t)
    return len(gone)


def main(v, tnet=20.0):
    cfg = variants.CONFIG[v]
    base = 'WPT-RX-NODE-' + v
    scratch = os.path.join('scratch', v)
    path = os.path.join(scratch, base + '.kicad_pcb')
    dirn = os.path.join('boards', v)
    res = json.load(open(os.path.join(dirn, 'result.json')))
    M.write_project(scratch, base, cfg)          # the rules (100 V clearances) must be beside the board for the fills
    b = pcbnew.LoadBoard(path)
    comps = M.read_netlist(os.path.join('out', 'WPT-RX-NODE.net'))
    for fp in b.GetFootprints():                 # parts kept out of the BOM in the schematic
        c = comps.get(fp.GetReference())
        if c and c['no_bom'] and fp.GetReference() not in cfg.get('override_parts', {}):
            fp.SetExcludedFromBOM(True)
    pcbnew.SaveBoard(path, b)
    d = R.drc(path, os.path.join(scratch, 'drc_pre.json'), parity=False)
    dang = {re.search(r'\[(.*?)\]', it['description']).group(1) for v in d['violations'] if v['type'] == 'track_dangling'
            for it in v['items'] if '[' in it['description']}
    dang -= {z.GetNetname() for z in b.Zones() if not z.GetIsRuleArea()}   # stubs may end in a pour there
    res['covered_removed'] = remove_covered(b)
    res['dangling_removed'] = (sorted(dang), R.remove_dangling(b, nets=dang))
    for _ in range(3):                           # then what is left, locked or not, until DRC finds none
        pcbnew.SaveBoard(path, b)
        d = R.drc(path, os.path.join(scratch, 'drc_pre.json'), parity=False)
        n = remove_flagged(b, d)
        res['dangling_removed_flagged'] = res.get('dangling_removed_flagged', 0) + n
        if not n:
            break
    if R.unrouted(b) > 0 and tnet > 0:
        pcbnew.SaveBoard(path, b)
        fcfg = dict(cfg, via=cfg.get('via_min', cfg['via']))     # smaller vias where the open nets are, at U2's 0.4 mm pitch
        f = finish_open.run(path, fcfg, tnet, ripup=3)
        res['finishing_router_2'] = dict(before=f['before'], after=f['after'], failed=f['failed'])
        print('finishing router', f, flush=True)
        b = pcbnew.LoadBoard(path)
    hvn = set('/' + n for n in M.HV + M.HVSIG)
    clr = lambda a, c: 0.5 if (a in hvn) != (c in hvn) else cfg['clearance']
    res['narrow_fixed'] = fix_narrow(b, cfg['track'], clr)
    res['narrow_fixed_to_min'] = fix_narrow(b, 0.15, clr)   # the DRC minimum, for necked pad entries
    R.fill(b)
    pcbnew.SaveBoard(path, b)
    labels.main(path)
    b = pcbnew.LoadBoard(path)
    R.fill(b)
    pcbnew.SaveBoard(path, b)
    M.finish(b, path, dirn, base, cfg, res, route_done=True)


if __name__ == '__main__':
    main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 20.0)
    sys.stdout.flush()
    os._exit(0)
