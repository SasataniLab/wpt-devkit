"""Routing helpers for make_board.py: Specctra DSN export with the settings KiCad does not write, a Freerouting run,
an own SES reader, vias in plane pads, no-via areas on surface pads and removal of dangling track.

Adapted from the layout study of MiniscopeZero mk2 (pcb/feasibility/lib.py of SasataniLab/MiniscopeZero_mk2, same
owner); only through vias are used here.
Freerouting: command-line release (https://github.com/freerouting/freerouting/releases); set FREEROUTING to its path.
"""
import collections
import math
import os
import re
import subprocess

import pcbnew

MM = pcbnew.FromMM
FREEROUTING = os.environ.get('FREEROUTING', os.path.expanduser('~/GitHub/mk2-tools/freerouting/freerouting-cli'))
_GRAVE = []          # removed items stay referenced: freeing their wrappers while pcbnew runs crashes it


def V(x, y):
    return pcbnew.VECTOR2I(MM(x), MM(y))


def add_via(board, net, x, y, dia, drill, locked=False):
    v = pcbnew.PCB_VIA(board)
    v.SetPosition(V(x, y))
    v.SetNet(board.FindNet(net) if isinstance(net, str) else net)
    v.SetViaType(pcbnew.VIATYPE_THROUGH)
    v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
    v.SetWidth(pcbnew.F_Cu, MM(dia))
    v.SetDrill(MM(drill))
    v.SetLocked(locked)
    board.Add(v)
    return v


def add_track(board, net, layer, pts, width, locked=False):
    ni = board.FindNet(net)
    assert ni is not None, net
    out = []
    for a, b in zip(pts[:-1], pts[1:]):
        dx, dy = abs(b[0] - a[0]), abs(b[1] - a[1])
        assert dx < 1e-6 or dy < 1e-6 or abs(dx - dy) < 1e-3, ('not 0/45/90 degrees', net, a, b)
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(V(*a)); t.SetEnd(V(*b)); t.SetWidth(MM(width)); t.SetLayer(board.GetLayerID(layer)); t.SetNet(ni)
        t.SetLocked(locked)
        board.Add(t)
        out.append(t)
    return out


def add_keepout(board, layers, pts, tracks=True, vias=True, pour=False, footprints=False, name=''):
    z = pcbnew.ZONE(board)
    z.SetIsRuleArea(True)
    ls = pcbnew.LSET()
    for l in layers:
        ls.AddLayer(board.GetLayerID(l))
    z.SetLayerSet(ls)
    o = z.Outline(); o.NewOutline()
    for x, y in pts:
        o.Append(MM(x), MM(y))
    z.SetDoNotAllowTracks(tracks); z.SetDoNotAllowVias(vias); z.SetDoNotAllowZoneFills(pour)
    z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(footprints)
    z.SetZoneName(name)
    board.Add(z)
    return z


def add_zone(board, net, layer, pts, clearance=0.2, minw=0.2, priority=0, name='', thermal=False):
    z = pcbnew.ZONE(board)
    z.SetLayer(board.GetLayerID(layer))
    z.SetNet(board.FindNet(net))
    o = z.Outline(); o.NewOutline()
    for x, y in pts:
        o.Append(MM(x), MM(y))
    z.SetLocalClearance(MM(clearance)); z.SetMinThickness(MM(minw))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL if thermal else pcbnew.ZONE_CONNECTION_FULL)
    z.SetThermalReliefGap(MM(0.25)); z.SetThermalReliefSpokeWidth(MM(0.35))
    z.SetAssignedPriority(priority)
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    z.SetZoneName(name)
    board.Add(z)
    return z


def fill(board):
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())


def pad_via_keepouts(board, margin=0.0):
    """A no-via rule area over every surface-mount pad: Freerouting sets vias on SMD pads although the DSN says
    via_at_smd off. Returns the areas (remove them before saving the finished board)."""
    out = []
    for fp in board.GetFootprints():
        side = 'F.Cu' if fp.GetLayer() == pcbnew.F_Cu else 'B.Cu'
        for p in fp.Pads():
            if p.GetAttribute() != pcbnew.PAD_ATTRIB_SMD:
                continue
            bb = p.GetBoundingBox()
            x0, y0, x1, y1 = bb.GetLeft() / 1e6 - margin, bb.GetTop() / 1e6 - margin, bb.GetRight() / 1e6 + margin, bb.GetBottom() / 1e6 + margin
            out.append(add_keepout(board, [side], [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], tracks=False, vias=True, name='_padvia'))
    return out


def remove_rule_areas(board, name):
    for z in list(board.Zones()):
        if z.GetIsRuleArea() and z.GetZoneName() == name:
            board.Remove(z)
            _GRAVE.append(z)


def export_dsn(board, path, edge, clearance, track, via_at_smd=False, power_layers=(), class_clearance=(), class_layers=None):
    """class_clearance: (class a, class b, mm) pairs written as Specctra class_class rules (Freerouting otherwise
    keeps a class's clearance also between two nets of that class)"""
    if os.path.exists(path):
        os.remove(path)
    if not pcbnew.ExportSpecctraDSN(board, path):
        raise RuntimeError('DSN export failed')
    s = open(path).read()
    s = s.replace('    (rule\n      (width', '    (control (via_at_smd ' + ('on' if via_at_smd else 'off') + '))\n    (rule\n      (width', 1)
    # boundary pulled in from the board edge, so that the router's copper keeps the edge clearance
    ps = pcbnew.SHAPE_POLY_SET()
    board.GetBoardPolygonOutlines(ps, False)
    ps.Deflate(MM(max(0.0, edge - clearance - track / 2 + 0.01)), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, MM(0.005))
    if ps.OutlineCount() == 1:
        o = ps.Outline(0)
        pts = '  '.join(f'{o.CPoint(k).x / 1000:.1f} {-o.CPoint(k).y / 1000:.1f}' for k in list(range(o.PointCount())) + [0])
        s, nrep = re.subn(r'\(boundary\s*\(path pcb 0 [^)]*\)\s*\)', '(boundary\n      (path pcb 0  ' + pts + ')\n    )', s, count=1)
        if nrep != 1:
            raise RuntimeError('DSN boundary not found')
    s = re.sub(r'\(clearance (\d+(?:\.\d+)?)\)', lambda m: '(clearance %g)' % (float(m.group(1)) + 4), s)
    for l in power_layers:
        s = s.replace(f'(layer {l}\n      (type signal)', f'(layer {l}\n      (type power)', 1)
    # class_layers: {class: [layer, ...]} the layers a class may use (Specctra use_layer)
    for cls, lys in (class_layers or {}).items():
        m = re.search(r'\(class ' + re.escape(cls) + r'\s[^(]*\(circuit\n', s)
        if m:
            s = s[:m.end()] + '        (use_layer ' + ' '.join(lys) + ')\n' + s[m.end():]
    if class_clearance:
        i = s.index('\n  (wiring')
        j = s.rindex('\n  )', 0, i)
        add = ''.join(f'\n    (class_class (classes {a} {b}) (rule (clearance {c * 1000 + 4:g})))' for a, b, c in class_clearance)
        s = s[:j] + add + s[j:]
    open(path, 'w').write(s)


def route(dsn, ses, passes=20, threads=8, timeout=1800, log=None, extra=()):
    if os.path.exists(ses):
        os.remove(ses)
    cmd = [FREEROUTING, '-de', dsn, '-do', ses, '--router.autorouter.max_passes=%d' % passes, '--router.max_threads=%d' % threads] + list(extra)
    f = open(log or os.devnull, 'w')
    try:
        subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT, timeout=timeout)
    except subprocess.TimeoutExpired:
        f.write('\nTIMEOUT\n')
    f.close()


def _tok(s):
    return re.findall(r'"[^"]*"|\(|\)|[^\s()]+', s)


def _parse(tokens):
    stack = [[]]
    for t in tokens:
        if t == '(':
            stack.append([])
        elif t == ')':
            x = stack.pop(); stack[-1].append(x)
        else:
            stack[-1].append(t.strip('"'))
    return stack[0]


def import_ses(board, ses, via):
    tree = _parse(_tok(open(ses).read()))[0]

    def find(node, key):
        return [c for c in node if isinstance(c, list) and c and c[0] == key]
    routes = find(tree, 'routes')[0]
    res = find(routes, 'resolution')[0]
    unit = {'um': 1e-3, 'mm': 1.0, 'mil': 0.0254, 'inch': 25.4}[res[1]] / float(res[2])
    nw = nv = 0
    for net in find(find(routes, 'network_out')[0], 'net'):
        ni = board.FindNet(net[1])
        if ni is None:
            continue
        for w in find(net, 'wire'):
            for p in find(w, 'path'):
                layer = p[1]; width = float(p[2]) * unit
                xy = [float(v) for v in p[3:]]
                pts = [(xy[i] * unit, -xy[i + 1] * unit) for i in range(0, len(xy), 2)]
                for a, b in zip(pts[:-1], pts[1:]):
                    if a == b:
                        continue
                    t = pcbnew.PCB_TRACK(board)
                    t.SetStart(V(*a)); t.SetEnd(V(*b)); t.SetWidth(MM(width)); t.SetLayer(board.GetLayerID(layer)); t.SetNet(ni)
                    board.Add(t); nw += 1
        for v in find(net, 'via'):
            m = re.search(r'_(\d+):(\d+)_um', v[1])        # the padstack the router chose, e.g. Via[0-3]_450:200_um
            dia, drill = (int(m.group(1)) / 1000, int(m.group(2)) / 1000) if m else via
            add_via(board, ni, float(v[2]) * unit, -float(v[3]) * unit, dia, drill); nv += 1
    return nw, nv


def clear_unlocked(board):
    for t in list(board.GetTracks()):
        if not t.IsLocked():
            board.Remove(t)
            _GRAVE.append(t)


def unrouted(board):
    board.BuildConnectivity()
    return board.GetConnectivity().GetUnconnectedCount(False)


def angle_report(board):
    bad = tot = 0
    for t in board.GetTracks():
        if t.Type() == pcbnew.PCB_VIA_T:
            continue
        dx = t.GetEnd().x - t.GetStart().x; dy = t.GetEnd().y - t.GetStart().y
        if dx == 0 and dy == 0:
            continue
        tot += 1
        a = math.degrees(math.atan2(dy, dx)) % 45
        if min(a, 45 - a) > 0.5:
            bad += 1
    return bad, tot


def plane_vias(board, nets, via, clearance, skip_refs=(), offsets=(0.0,), wide_nets=(), wide=0.5):
    """A locked through via beside (not in) every surface pad on a net with a plane, as a hand layout would place
    them first: decoupling capacitors and ground pins reach the plane by the shortest way. The via is put just
    outside the pad's outer end (the end away from the part's other pad), joined by a short track; a pad where
    it would come too close to other copper is left to the router. wide_nets keep `wide` mm (the 100 V nets).
    Returns (placed, left)."""
    dia, drill = via
    need = dia / 2 + clearance + 0.01
    placed = left = 0
    pads_all = [(q, q.GetBoundingBox(), f.GetReference()) for f in board.GetFootprints() for q in f.Pads()]
    for fp in board.GetFootprints():
        if fp.GetReference() in skip_refs:
            continue
        layer = 'F.Cu' if fp.GetLayer() == pcbnew.F_Cu else 'B.Cu'
        fc = fp.GetPosition(); ref = fp.GetReference()
        for p in fp.Pads():
            net = p.GetNetname()
            if net not in nets or p.GetAttribute() != pcbnew.PAD_ATTRIB_SMD:
                continue
            pc = p.GetPosition(); bb = p.GetBoundingBox()
            px, py = pc.x / 1e6, pc.y / 1e6
            w, h = bb.GetWidth() / 1e6, bb.GetHeight() / 1e6
            # outward direction: from the footprint centre through the pad (axis-aligned)
            dx, dy = px - fc.x / 1e6, py - fc.y / 1e6
            dirs = []
            if abs(dx) >= abs(dy) and abs(dx) > 1e-3:
                dirs.append((math.copysign(1, dx), 0))
            elif abs(dy) > 1e-3:
                dirs.append((0, math.copysign(1, dy)))
            dirs += [d for d in ((1, 0), (-1, 0), (0, 1), (0, -1)) if d not in dirs]
            done = False
            for ux, uy in dirs:
                reach = (w / 2 if ux else h / 2) + dia / 2 + 0.12
                x, y = px + ux * reach, py + uy * reach
                ok = True
                for q, qb, qref in pads_all:
                    if q.GetNetname() == net and qref == ref:     # (SWIG proxies: `is` never matches)
                        continue
                    cx = min(max(x, qb.GetLeft() / 1e6), qb.GetRight() / 1e6); cy = min(max(y, qb.GetTop() / 1e6), qb.GetBottom() / 1e6)
                    qn = q.GetNetname()
                    gap = (dia / 2 + wide + 0.01 if qn in wide_nets else need) if qn != net else dia / 2 + clearance + 0.01
                    if math.hypot(x - cx, y - cy) < gap:
                        ok = False; break
                if ok:
                    for t in board.GetTracks():
                        if t.Type() == pcbnew.PCB_VIA_T:
                            d = math.hypot(x - t.GetPosition().x / 1e6, y - t.GetPosition().y / 1e6)
                            if d < drill + 0.3 or (t.GetNetname() != net and d < (dia / 2 + wide + 0.01 if t.GetNetname() in wide_nets else need) + t.GetWidth(pcbnew.F_Cu) / 2e6):
                                ok = False; break
                        elif t.GetNetname() != net:
                            ax, ay, bx2, by2 = t.GetStart().x / 1e6, t.GetStart().y / 1e6, t.GetEnd().x / 1e6, t.GetEnd().y / 1e6
                            L2 = (bx2 - ax) ** 2 + (by2 - ay) ** 2
                            u = 0 if L2 == 0 else max(0, min(1, ((x - ax) * (bx2 - ax) + (y - ay) * (by2 - ay)) / L2))
                            if math.hypot(x - ax - u * (bx2 - ax), y - ay - u * (by2 - ay)) < (dia / 2 + wide + 0.01 if t.GetNetname() in wide_nets else need) + t.GetWidth() / 2e6:
                                ok = False; break
                if ok:
                    edge_ok = True
                    ps = pcbnew.SHAPE_POLY_SET(); board.GetBoardPolygonOutlines(ps, False)
                    if not ps.Contains(V(x, y)) or ps.Outline(0).SquaredDistance(V(x, y), True) < MM(dia / 2 + 0.3) ** 2:
                        edge_ok = False
                    if not edge_ok:
                        continue
                    add_via(board, net, x, y, dia, drill, locked=True)
                    tw = min(w, h, 0.4)
                    add_track(board, net, layer, [(px, py), (x, y)], max(tw, 0.25), locked=True)
                    placed += 1; done = True
                    break
            if not done:
                left += 1
    return placed, left


def remove_dangling(board, max_iter=20, nets=None):
    """Remove unlocked track stubs and vias that end on nothing (left over by the autorouter); only on `nets` if given."""
    def seg_dist(px, py, t):
        x1, y1, x2, y2 = t.GetStart().x, t.GetStart().y, t.GetEnd().x, t.GetEnd().y
        dx, dy = x2 - x1, y2 - y1
        L2 = dx * dx + dy * dy
        u = 0 if L2 == 0 else max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / L2))
        return math.hypot(px - (x1 + u * dx), py - (y1 + u * dy))
    removed = 0
    for _ in range(max_iter):
        bynet = collections.defaultdict(list)
        for t in board.GetTracks():
            bynet[t.GetNetCode()].append(t)
        pads = collections.defaultdict(list)
        for fp in board.GetFootprints():
            for p in fp.Pads():
                pads[p.GetNetCode()].append(p)
        dead = []
        for code, items in bynet.items():
            if nets is not None and items and items[0].GetNetname() not in nets:
                continue
            for t in items:
                if t.IsLocked():
                    continue
                if t.Type() == pcbnew.PCB_VIA_T:
                    hits = set()
                    p0 = t.GetPosition(); r = t.GetWidth(pcbnew.F_Cu) / 2
                    for o in items:
                        if o is t or o.Type() == pcbnew.PCB_VIA_T:
                            continue
                        if seg_dist(p0.x, p0.y, o) <= r + o.GetWidth() / 2:
                            hits.add(o.GetLayer())
                    for p in pads[code]:
                        if p.HitTest(p0):
                            hits.add(pcbnew.F_Cu if p.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu)
                    zone_net = any((not z.GetIsRuleArea()) and z.GetNetCode() == code for z in board.Zones())
                    if len(hits) + (1 if zone_net else 0) < 2:
                        dead.append(t)
                    continue
                ends = 0
                for (ex, ey) in ((t.GetStart().x, t.GetStart().y), (t.GetEnd().x, t.GetEnd().y)):
                    hit = False
                    for o in items:
                        if o is t:
                            continue
                        if o.Type() == pcbnew.PCB_VIA_T:
                            if math.hypot(ex - o.GetPosition().x, ey - o.GetPosition().y) <= o.GetWidth(pcbnew.F_Cu) / 2:
                                hit = True; break
                        elif o.GetLayer() == t.GetLayer() and seg_dist(ex, ey, o) <= o.GetWidth() / 2:
                            hit = True; break
                    if not hit:
                        for p in pads[code]:
                            if p.IsOnLayer(t.GetLayer()) and p.HitTest(pcbnew.VECTOR2I(ex, ey)):
                                hit = True; break
                    ends += hit
                if ends < 2:
                    dead.append(t)
        if not dead:
            break
        for t in dead:
            board.Remove(t)
            _GRAVE.append(t)
        removed += len(dead)
    return removed


def drc(path, out, parity=True):
    cmd = ['kicad-cli', 'pcb', 'drc', '--format', 'json', '--severity-all', '-o', out, path]
    if parity:
        cmd.insert(3, '--schematic-parity')
    subprocess.run(cmd, capture_output=True, text=True)
    import json
    d = json.load(open(out))
    return d


def widen(board, targets, clearance_of, edge, steps=(1.0, 0.8, 0.6)):
    """Widen the tracks of some nets after routing, each as far as the copper around it allows.
    targets: net -> wanted width (mm); clearance_of(net_a, net_b) -> mm. A track keeps its width when even the
    smallest step collides. Returns (widened, kept)."""
    items = []
    for t in board.GetTracks():
        items.append(t)
    for fp in board.GetFootprints():
        for p in fp.Pads():
            items.append(p)
    ps = pcbnew.SHAPE_POLY_SET()
    board.GetBoardPolygonOutlines(ps, False)
    edge_ln = ps.Outline(0)
    done = kept = 0
    for t in list(board.GetTracks()):
        if t.Type() == pcbnew.PCB_VIA_T or t.IsLocked() and False:
            continue
        net = t.GetNetname()
        if net not in targets:
            continue
        w0 = t.GetWidth()
        layer = t.GetLayer()
        ok_w = None
        for f in steps:
            w = int(round(MM(targets[net]) * f))
            if w <= w0:
                break
            t.SetWidth(w)
            sh = t.GetEffectiveShape(layer)
            bb = t.GetBoundingBox()
            hit = False
            for o in items:
                if o is t or o.GetNetname() == net or not o.IsOnLayer(layer):
                    continue
                ob = o.GetBoundingBox()
                cl = MM(clearance_of(net, o.GetNetname()))
                if ob.GetRight() < bb.GetLeft() - cl or ob.GetLeft() > bb.GetRight() + cl or ob.GetBottom() < bb.GetTop() - cl or ob.GetTop() > bb.GetBottom() + cl:
                    continue
                if sh.Collide(o.GetEffectiveShape(layer), cl - 1):
                    hit = True; break
            if not hit:
                # the board edge
                for pt in (t.GetStart(), t.GetEnd()):
                    if edge_ln.SquaredDistance(pt, True) < (MM(edge) + w / 2) ** 2:
                        hit = True
            if not hit:
                ok_w = w; break
        t.SetWidth(ok_w if ok_w else w0)
        if ok_w:
            done += 1
        else:
            kept += 1
    return done, kept


def stitch_vias(board, net, box, via, clearance, pitch=1.0, margin=0.4):
    """locked through vias of `net` on a grid inside box (x0, y0, x1, y1) wherever they keep `clearance` from
    copper of other nets on every layer (pads, tracks, vias) and stay off pads; returns how many"""
    dia, drill = via
    ni = board.FindNet(net)
    items = [p for f in board.GetFootprints() for p in f.Pads()] + list(board.GetTracks())
    n = 0
    x = box[0] + margin + dia / 2
    while x <= box[2] - margin - dia / 2 + 1e-9:
        y = box[1] + margin + dia / 2
        while y <= box[3] - margin - dia / 2 + 1e-9:
            c = pcbnew.SHAPE_CIRCLE(V(x, y), MM(dia / 2))
            ok = True
            for o in items:
                same = o.GetNetname() == net
                if same and o.Type() != pcbnew.PCB_PAD_T and o.Type() != pcbnew.PCB_VIA_T:
                    continue
                need = MM(0.25) if same else MM(clearance)      # same-net pads: no via in a pad; vias: spacing
                for layer in board.GetEnabledLayers().CuStack():
                    if not o.IsOnLayer(layer):
                        continue
                    if same and o.Type() == pcbnew.PCB_VIA_T:
                        if math.hypot(o.GetPosition().x / 1e6 - x, o.GetPosition().y / 1e6 - y) < dia + 0.25:
                            ok = False
                        break
                    if o.Type() == pcbnew.PCB_PAD_T and o.GetNetname() == 'GND' and layer in (pcbnew.In1_Cu, pcbnew.In4_Cu):
                        continue
                    if o.GetEffectiveShape(layer).Collide(c, need):
                        ok = False; break
                if not ok:
                    break
            if ok:
                items.append(add_via(board, ni, x, y, dia, drill, locked=True))
                n += 1
            y += pitch
        x += pitch
    return n


def twin_vias(board, nets, via, clearance_of, edge, step=None):
    """Load-current nets change layer through two vias (layout review round 1, item 1): beside every single via of
    these nets a second one, joined to it on each layer where the first has a track, wherever it keeps the
    clearance (clearance_of(net_a, net_b) -> mm) to all other copper. Returns (added, left single)."""
    dia, drill = via
    step = step or dia + 0.3
    CU = tuple(board.GetEnabledLayers().CuStack())
    ps = pcbnew.SHAPE_POLY_SET(); board.GetBoardPolygonOutlines(ps, False)
    tracks = list(board.GetTracks())
    pads = [p for f in board.GetFootprints() for p in f.Pads()]
    vias = [t for t in tracks if t.Type() == pcbnew.PCB_VIA_T and t.GetNetname() in nets and not t.IsLocked()]
    added = left = 0
    for v in vias:
        net = v.GetNetname()
        c = v.GetPosition()
        x0, y0 = c.x / 1e6, c.y / 1e6
        if any(o is not v and o.Type() == pcbnew.PCB_VIA_T and o.GetNetname() == net and
               math.hypot(o.GetPosition().x / 1e6 - x0, o.GetPosition().y / 1e6 - y0) < 2.0 for o in tracks):
            continue                                            # already has a neighbour of its own net
        ends = {}                                               # layer -> width of a track ending at the via
        for t in tracks:
            if t.Type() == pcbnew.PCB_VIA_T or t.GetNetname() != net:
                continue
            for e in (t.GetStart(), t.GetEnd()):
                if abs(e.x - c.x) < 1000 and abs(e.y - c.y) < 1000:
                    ends[t.GetLayer()] = max(ends.get(t.GetLayer(), 0), t.GetWidth())
        done = False
        for ux, uy in ((1, 0), (-1, 0), (0, 1), (0, -1), (0.7071, 0.7071), (-0.7071, 0.7071), (0.7071, -0.7071), (-0.7071, -0.7071)):
            x, y = x0 + ux * step, y0 + uy * step
            if not ps.Contains(V(x, y)) or ps.Outline(0).SquaredDistance(V(x, y), True) < MM(dia / 2 + edge) ** 2:
                continue
            seg = pcbnew.SHAPE_SEGMENT(V(x0, y0), V(x, y), max(ends.values()) if ends else MM(dia))
            circ = pcbnew.SHAPE_CIRCLE(V(x, y), MM(dia / 2))
            ok = True
            for o in pads + tracks:
                on = o.GetNetname()
                if on == net:
                    if o.Type() == pcbnew.PCB_PAD_T and o.GetEffectiveShape(pcbnew.F_Cu if o.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu).Collide(circ, MM(0.1)):
                        ok = False; break                       # not into a pad of its own net
                    continue
                cl = MM(clearance_of(net, on))
                for L in CU:
                    if not o.IsOnLayer(L):
                        continue
                    sh = o.GetEffectiveShape(L)
                    if sh.Collide(circ, cl) or (L in ends and sh.Collide(seg, cl)):
                        ok = False; break
                if not ok:
                    break
            if not ok:
                continue
            nv = add_via(board, net, x, y, dia, drill)
            nv.SetWidth(pcbnew.F_Cu, v.GetWidth(pcbnew.F_Cu)); nv.SetDrill(v.GetDrillValue())
            tracks.append(nv)
            for L, w in ends.items():
                t = pcbnew.PCB_TRACK(board)
                t.SetStart(V(x0, y0)); t.SetEnd(V(x, y)); t.SetWidth(w); t.SetLayer(L); t.SetNet(v.GetNet())
                board.Add(t); tracks.append(t)
            added += 1; done = True
            break
        if not done:
            left += 1
    return added, left


def tent_vias(board, box):
    """vias inside box (x0, y0, x1, y1) tented on both sides (under the XIAO, whose underside has bare pads)"""
    n = 0
    for t in board.GetTracks():
        if t.Type() == pcbnew.PCB_VIA_T:
            x, y = t.GetPosition().x / 1e6, t.GetPosition().y / 1e6
            if box[0] <= x <= box[2] and box[1] <= y <= box[3]:
                t.SetFrontTentingMode(pcbnew.TENTING_MODE_TENTED)
                t.SetBackTentingMode(pcbnew.TENTING_MODE_TENTED)
                n += 1
    return n


def narrow_report(board, nets, width):
    """per net: total length of track narrower than width (mm), by width"""
    out = {}
    for t in board.GetTracks():
        if t.Type() == pcbnew.PCB_VIA_T or t.GetNetname() not in nets:
            continue
        w = t.GetWidth() / 1e6
        if w < width - 1e-3:
            d = out.setdefault(t.GetNetname(), {})
            d['%.2f' % w] = round(d.get('%.2f' % w, 0) + t.GetLength() / 1e6, 1)
    return out


def join_adjacent_pads(board, max_pitch=0.66):
    """locked short tracks between neighbouring SMD pads of one part on the same net (fine-pitch pins such as
    VBUS 2/3 or BAT 22/23 of the charger): the autorouter, which keeps a net's class width, often fails to join
    them itself. Returns how many."""
    n = 0
    for fp in board.GetFootprints():
        pads = [p for p in fp.Pads() if p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD and p.GetNetname()]
        for i, a in enumerate(pads):
            for b in pads[i + 1:]:
                if a.GetNetname() != b.GetNetname() or a.GetLayer() != b.GetLayer():
                    continue
                pa, pb = a.GetPosition(), b.GetPosition()
                dx, dy = abs(pa.x - pb.x) / 1e6, abs(pa.y - pb.y) / 1e6
                if not ((dx < 1e-3 or dy < 1e-3) and 1e-3 < max(dx, dy) <= max_pitch):
                    continue
                w = min(a.GetSize().x, a.GetSize().y, b.GetSize().x, b.GetSize().y) / 1e6
                t = pcbnew.PCB_TRACK(board)
                # (GetPrincipalLayer gives F.Cu also for the pads of a part flipped to B)
                t.SetStart(pa); t.SetEnd(pb); t.SetWidth(MM(w)); t.SetLayer(pcbnew.B_Cu if fp.GetLayer() == pcbnew.B_Cu else pcbnew.F_Cu)
                t.SetNet(a.GetNet())
                t.SetLocked(True)
                board.Add(t)
                n += 1
    return n
