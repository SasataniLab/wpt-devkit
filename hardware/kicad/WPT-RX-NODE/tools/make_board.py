#!/usr/bin/env python3
"""Board of the receiver node from the netlist, in two variants (design_spec.md §4).

usage (inside hardware/kicad/WPT-RX-NODE):  make_board.py VARIANT [--place-only] [--passes N] [--tries N] [--rounds N] [--resume] [--finish SECONDS]
  VARIANT  compact | dev
writes boards/VARIANT/WPT-RX-NODE-VARIANT.kicad_pcb (+ .kicad_pro, .kicad_dru, a copy of the schematic for the
parity check) and boards/VARIANT/result.json.

Both variants take the same netlist (out/WPT-RX-NODE.net) and so the same BOM, except that dev has wire loops
(Keystone 5000/5001) as test points: its copy of the schematic carries those footprints and parts. Four copper layers: In1 is a solid
GND plane, In2 carries a few tracks and is filled with GND; F and B are filled with GND after routing.

Placement: the connectors, the XIAO, the ICs, the inductors, Q1 and the bridge diodes are placed here by
coordinates (variants.py); every other part is placed by a small greedy placer: within the region given for its
group, on a 0.25 mm grid, at the free spot where its pads are closest to the already placed pads of the same nets.
Routing: Freerouting (tools/pcbroute.py), with a locked via beside every GND pad first; several attempts from
scratch (optional continuation rounds from the best one: --rounds, which closed nothing so far), then the finishing
maze router of the mk2 study (tools/finish_open.py) on the best one. Between two HV/HVSIG nets the router gets the default clearance
through Specctra class_class rules, as the board rules allow. Then tracks of the power and HV nets are widened where
there is room, GND fills on In2/F/B, copper for Q1, and tools/labels.py puts the silkscreen labels.

Netclasses (both variants, widths per variant):
  HV      VB, coil terminals, bridge inputs          wide, 0.5 mm from every other net (spec §4)
  HVSIG   VB_DIV, Q1_G, Q2_D (follow VB)            narrow, 0.5 mm from every other net
  Power   VRECT, PMID, SYS, BAT, switch nodes, +5V, VBUS_OUT, XIAO_BAT
  Default the rest
The 0.5 mm applies between HV/HVSIG and the other classes (boards/*/…kicad_dru); between HV nets themselves the
default clearance (inside Q1 the gate pad sits 0.25 mm from the source pads).
"""
import json
import re
import math
import os
import shutil
import subprocess
import sys

import numpy as np
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pcbroute as R          # noqa: E402
import variants               # noqa: E402
import labels                 # noqa: E402
import finish_open            # noqa: E402

PROJ = os.path.dirname(HERE)
STOCK = '/usr/share/kicad/footprints'
LOCAL = os.path.join(PROJ, 'lib', 'footprints')
MM = 1e6
V = lambda x, y: pcbnew.VECTOR2I(int(round(x * MM)), int(round(y * MM)))

HV = ['VB', 'COILX_A', 'COILX_B', 'COILY_A', 'COILY_B', 'COILZ_A', 'COILZ_B', 'ACX', 'ACY', 'ACZ']
HVSIG = ['VB_DIV', 'Q1_G', 'Q2_D']
# the 0.5 mm of the 100 V nets to every other class, spelled out for Freerouting (run c5: with only the classes'
# own clearance it kept 0.15 mm between HV pads on B and signal tracks)
HV_APART = [(a, c, 0.5) for a in ('HV', 'HVSIG') for c in ('kicad_default', 'Power')]
POWER = ['VRECT', 'PMID', 'SYS', 'BAT', 'BAT_PACK', 'SW1', 'SW2', 'SW_B', '+5V', '+5V_USB', 'VBUS_OUT', 'XIAO_BAT']


def bare(net):
    """net name without the sheet path ('/VB' -> 'VB'): the schematic uses local labels"""
    return net[1:] if net.startswith('/') else net


# ------------------------------------------------------------------ netlist
def parse(s):
    out, stack, i, n = None, [], 0, len(s)
    while i < n:
        c = s[i]
        if c == '(':
            stack.append([]); i += 1
        elif c == ')':
            top = stack.pop()
            if stack:
                stack[-1].append(top)
            else:
                out = top
            i += 1
        elif c == '"':
            j = i + 1; buf = []
            while s[j] != '"':
                if s[j] == '\\':
                    j += 1
                buf.append(s[j]); j += 1
            stack[-1].append(''.join(buf)); i = j + 1
        elif c.isspace():
            i += 1
        else:
            j = i
            while j < n and not s[j].isspace() and s[j] not in '()':
                j += 1
            stack[-1].append(s[i:j]); i = j
    return out


def kids(n, name):
    return [x for x in n if isinstance(x, list) and x and x[0] == name]


def val(n, name, default=''):
    k = kids(n, name)
    return k[0][1] if k and len(k[0]) > 1 else default


def read_netlist(path):
    root = parse(open(path, encoding='utf-8').read())
    comps = {}
    for c in kids(kids(root, 'components')[0], 'comp'):
        props = {val(p, 'name'): val(p, 'value') for p in kids(c, 'property')}
        fields = {val(f, 'name'): (f[2] if len(f) > 2 else '') for f in (kids(kids(c, 'fields')[0], 'field') if kids(c, 'fields') else [])}
        comps[val(c, 'ref')] = {'value': val(c, 'value'), 'footprint': val(c, 'footprint'),
                                'path': val(kids(c, 'sheetpath')[0], 'tstamps') + kids(c, 'tstamps')[0][1],
                                'sheetname': props.get('Sheetname', ''), 'sheetfile': props.get('Sheetfile', ''),
                                'dnp': 'dnp' in props, 'no_bom': 'exclude_from_bom' in props, 'description': val(c, 'description'), 'datasheet': val(c, 'datasheet'),
                                'fields': fields, 'pins': {}}
    for nn in kids(kids(root, 'nets')[0], 'net'):
        for node in kids(nn, 'node'):
            comps[val(node, 'ref')]['pins'][val(node, 'pin')] = val(nn, 'name')
    return comps


# ------------------------------------------------------------------ copper layers
def stack(cfg):
    """the copper layers by role. 4 layers (dev): F, In1 GND plane, In2 tracks and load copper, B. 6 layers (compact):
    F, In1 GND plane, In2 signals, In3 the load-current trunks, In4 GND plane, B"""
    if cfg.get('layers', 4) == 6:
        return dict(all=['F.Cu', 'In1.Cu', 'In2.Cu', 'In3.Cu', 'In4.Cu', 'B.Cu'], planes=['In1.Cu', 'In4.Cu'], power='In3.Cu',
                    inner_tracks=['In2.Cu', 'In3.Cu'], fills=['In2.Cu', 'In3.Cu', 'F.Cu', 'B.Cu'])
    return dict(all=['F.Cu', 'In1.Cu', 'In2.Cu', 'B.Cu'], planes=['In1.Cu'], power='In2.Cu',
                inner_tracks=['In2.Cu'], fills=['In2.Cu', 'F.Cu', 'B.Cu'])


# ------------------------------------------------------------------ board and placer
class Layout:
    def __init__(self, cfg, comps):
        self.cfg, self.comps = cfg, comps
        b = self.b = pcbnew.BOARD()
        b.SetCopperLayerCount(cfg.get('layers', 4))
        ds = b.GetDesignSettings()
        ds.SetBoardThickness(int(cfg['thickness'] * MM))
        self.occ = {'F': [], 'B': []}
        self.netpads = {}                     # net -> list of (x, y, side)
        self.placed = {}
        self.fps = {}

    def net(self, name):
        n = self.b.FindNet(name)
        if n is None:
            n = pcbnew.NETINFO_ITEM(self.b, name)
            self.b.Add(n)
        return n

    # --- footprints
    def load(self, ref):
        c = self.comps[ref]
        fpid = self.cfg.get('fp_override', {}).get(ref, c['footprint'])
        nick, name = fpid.split(':')
        lib = os.path.join(LOCAL, nick + '.pretty') if os.path.isdir(os.path.join(LOCAL, nick + '.pretty')) else os.path.join(STOCK, nick + '.pretty')
        fp = pcbnew.FootprintLoad(lib, name)
        assert fp is not None, fpid
        fp.SetFPIDAsString(fpid)
        fp.SetReference(ref)
        fp.SetValue(c['value'])
        fp.SetPath(pcbnew.KIID_PATH(c['path']))
        fp.SetSheetname(c['sheetname']); fp.SetSheetfile(c['sheetfile'])
        fp.SetDNP(c['dnp'])
        if c['no_bom'] and ref not in self.cfg.get('override_parts', {}):
            fp.SetExcludedFromBOM(True)
        if c['description']:
            fp.SetField('Description', c['description'])
            fp.GetField('Description').SetVisible(False)
        if c['datasheet'] not in ('', '~'):
            fp.GetField('Datasheet').SetText(c['datasheet'])
        for k, v in c['fields'].items():
            if k in ('Footprint', 'Datasheet', 'Description'):
                continue
            fp.SetField(k, v)
            fp.GetField(k).SetVisible(False)
        if ref in self.cfg.get('override_parts', {}):          # as in the variant's schematic (write_project)
            for k, v in zip(('Manufacturer', 'Manufacturer Part Number'), self.cfg['override_parts'][ref]):
                fp.SetField(k, v)
                fp.GetField(k).SetVisible(False)
        self.b.Add(fp)
        for pad in fp.Pads():
            nm = c['pins'].get(pad.GetNumber())
            if nm is not None:
                pad.SetNet(self.net(nm))
        fp.Reference().SetVisible(False)
        fp.Value().SetVisible(False)
        self.fps[ref] = fp
        return fp

    def geometry(self, fp):
        """courtyard box and pads, relative to the footprint position, as it stands now"""
        px, py = fp.GetPosition().x / MM, fp.GetPosition().y / MM
        box = None
        for it in fp.GraphicalItems():
            if it.GetLayer() in (pcbnew.F_CrtYd, pcbnew.B_CrtYd):
                bb = it.GetBoundingBox()
                r = (bb.GetLeft() / MM, bb.GetTop() / MM, bb.GetRight() / MM, bb.GetBottom() / MM)
                box = r if box is None else (min(box[0], r[0]), min(box[1], r[1]), max(box[2], r[2]), max(box[3], r[3]))
        for p in fp.Pads():
            bb = p.GetBoundingBox()
            r = (bb.GetLeft() / MM, bb.GetTop() / MM, bb.GetRight() / MM, bb.GetBottom() / MM)
            box = r if box is None else (min(box[0], r[0]), min(box[1], r[1]), max(box[2], r[2]), max(box[3], r[3]))
        # copper drawn with the part before routing (variants.CELL_COPPER, at rotation 0) counts as part of it
        ext = getattr(self, 'extra_box', {}).get(fp.GetReference())
        if ext and fp.GetLayer() == pcbnew.B_Cu:
            ext = (-ext[2], ext[1], -ext[0], ext[3])
        if ext and abs(abs(fp.GetOrientationDegrees()) - (180.0 if fp.GetLayer() == pcbnew.B_Cu else 0.0)) < 0.01:
            box = (min(box[0], px + ext[0]), min(box[1], py + ext[1]), max(box[2], px + ext[2]), max(box[3], py + ext[3]))
        pads = []
        for p in fp.Pads():
            pads.append((p.GetNetname(), p.GetPosition().x / MM - px, p.GetPosition().y / MM - py,
                         p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH), p))
        return (box[0] - px, box[1] - py, box[2] - px, box[3] - py), pads

    def _orient(self, fp, rot, side):
        if (side == 'B') != (fp.GetLayer() == pcbnew.B_Cu):
            fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        fp.SetOrientationDegrees(rot)

    def commit(self, ref, x, y):
        fp = self.fps[ref]
        fp.SetPosition(V(x, y))
        side = 'B' if fp.GetLayer() == pcbnew.B_Cu else 'F'
        box, pads = self.geometry(fp)
        self.occ[side].append((x + box[0], y + box[1], x + box[2], y + box[3], ref))
        other = 'F' if side == 'B' else 'B'
        for net, dx, dy, tht, p in pads:
            bb = p.GetBoundingBox()
            if tht:
                self.occ[other].append((bb.GetLeft() / MM - 0.25, bb.GetTop() / MM - 0.25, bb.GetRight() / MM + 0.25, bb.GetBottom() / MM + 0.25, ref))
            if net:
                self.netpads.setdefault(net, []).append((x + dx, y + dy, 'A' if tht else side))
        self.placed[ref] = (x, y, fp.GetOrientationDegrees(), side)

    def put(self, ref, x, y, rot=0, side='F'):
        fp = self.load(ref)
        self._orient(fp, rot, side)
        self.commit(ref, x, y)
        return fp

    def put_pads(self, ref, side, want):
        """a part placed so that its pads land where `want` = {pad: (x, y)} says (rotation found by trial)"""
        fp = self.load(ref)
        for rot in (0, 90, 180, 270):
            self._orient(fp, rot, side)
            fp.SetPosition(V(0, 0))
            got = {p.GetNumber(): (p.GetPosition().x / MM, p.GetPosition().y / MM) for p in fp.Pads()}
            k0 = next(iter(want))
            ox, oy = want[k0][0] - got[k0][0], want[k0][1] - got[k0][1]
            if all(abs(got[k][0] + ox - v[0]) < 0.01 and abs(got[k][1] + oy - v[1]) < 0.01 for k, v in want.items()):
                self.commit(ref, ox, oy)
                return fp
        raise AssertionError((ref, want, got))

    def auto(self, ref, side, region, rots=(0, 90), step=0.25, gap=None, anchor=None):
        """greedy: the free spot in region (x0, y0, x1, y1; the courtyard must lie inside) closest to its nets"""
        gap = self.cfg['gap'] if gap is None else gap
        fp = self.fps.get(ref) or self.load(ref)
        best = None
        W, H = self.cfg['size']
        m = self.cfg['edge'] - 0.1                     # courtyards keep this far inside the outline
        x0, y0, x1, y1 = max(region[0], m), max(region[1], m), min(region[2], W - m), min(region[3], H - m)
        for rot in rots:
            self._orient(fp, rot, side)
            fp.SetPosition(V(0, 0))
            box, pads = self.geometry(fp)
            xs = np.arange(math.ceil((x0 - box[0]) / step) * step, x1 - box[2] + 1e-9, step)
            ys = np.arange(math.ceil((y0 - box[1]) / step) * step, y1 - box[3] + 1e-9, step)
            if len(xs) == 0 or len(ys) == 0:
                continue
            ok = np.ones((len(ys), len(xs)), bool)
            for (ox0, oy0, ox1, oy1, _) in self.occ[side] + self.cfg['keepout'][side]:
                bx = (xs + box[0] < ox1 + gap) & (xs + box[2] > ox0 - gap)
                by = (ys + box[1] < oy1 + gap) & (ys + box[3] > oy0 - gap)
                ok &= ~(by[:, None] & bx[None, :])
            tht = any(t for _, _, _, t, _ in pads)
            if tht:
                other = 'F' if side == 'B' else 'B'
                for net, dx, dy, t, p in pads:
                    if not t:
                        continue
                    for (ox0, oy0, ox1, oy1, _) in self.occ[other] + self.cfg['keepout'][other]:
                        hw = max(p.GetSize().x, p.GetSize().y) / MM / 2 + 0.6   # the pad on the other side, and 0.5 mm of the 100 V nets
                        bx = (xs + dx - hw < ox1) & (xs + dx + hw > ox0)
                        by = (ys + dy - hw < oy1) & (ys + dy + hw > oy0)
                        ok &= ~(by[:, None] & bx[None, :])
            if not ok.any():
                continue
            cost = np.zeros(ok.shape)
            for net, dx, dy, t, p in pads:
                if not net or net == 'GND' or net.startswith('unconnected'):
                    continue
                tg = self.netpads.get(net)
                if not tg:
                    continue
                d = None
                for tx, ty, ts in tg:
                    dd = np.hypot((xs + dx - tx)[None, :], (ys + dy - ty)[:, None]) + (0 if ts in (side, 'A') else 1.5)
                    d = dd if d is None else np.minimum(d, dd)
                # the 0.5 mm nets are the hardest to route: keep them shortest
                w = 3.0 if bare(net) in HVSIG else 2.0 if bare(net) in POWER or bare(net) in HV else 1.0
                cost += w * d
            if anchor is not None:
                cost += 0.05 * np.hypot((xs - anchor[0])[None, :], (ys - anchor[1])[:, None])
            else:
                cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
                cost += 0.01 * np.hypot((xs - cx)[None, :], (ys - cy)[:, None])
            cost[~ok] = np.inf
            k = np.unravel_index(np.argmin(cost), cost.shape)
            c = cost[k]
            if best is None or c < best[0]:
                best = (c, rot, xs[k[1]], ys[k[0]])
        if best is None:
            return False
        _, rot, x, y = best
        self._orient(fp, rot, side)
        self.commit(ref, float(x), float(y))
        return True

    def auto_group(self, refs, side, region, rots=(0, 90), gap=None):
        """place a group; at each step the part with the most pads on nets already placed"""
        left = [r for r in refs if r not in self.placed]
        failed = []
        for r in [r for r in left if r[0] in 'UQLJ']:     # ICs, transistors, inductors, connectors first, in the order given
            left.remove(r)
            if not self.auto(r, side, region, rots=rots, gap=gap):
                failed.append(r)
        while left:
            def score(r):
                pins = self.comps[r]['pins']
                return min(1, sum(1 for n in pins.values() if n != 'GND' and n in self.netpads))   # connected first, then the order given
            left.sort(key=lambda r: -score(r))
            r = left.pop(0)
            if not self.auto(r, side, region, rots=rots, gap=gap):
                failed.append(r)
        return failed

    # --- drawing
    def edge(self, pts, radius=0.0):
        n = len(pts)
        if radius <= 0:
            for i in range(n):
                s = pcbnew.PCB_SHAPE(self.b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(pcbnew.Edge_Cuts)
                s.SetStart(V(*pts[i])); s.SetEnd(V(*pts[(i + 1) % n])); s.SetWidth(int(0.05 * MM)); self.b.Add(s)
            return
        # rounded corners on a polygon of axis-parallel edges
        segs = []
        for i in range(n):
            p0, p1, p2 = pts[i - 1], pts[i], pts[(i + 1) % n]
            d0 = ((p1[0] - p0[0]), (p1[1] - p0[1])); l0 = math.hypot(*d0)
            d1 = ((p2[0] - p1[0]), (p2[1] - p1[1])); l1 = math.hypot(*d1)
            a = (p1[0] - d0[0] / l0 * radius, p1[1] - d0[1] / l0 * radius)
            e = (p1[0] + d1[0] / l1 * radius, p1[1] + d1[1] / l1 * radius)
            # arc mid point: corner pulled towards the inside
            cxy = (a[0] + d1[0] / l1 * radius, a[1] + d1[1] / l1 * radius)
            m = (cxy[0] + (p1[0] - cxy[0]) / math.hypot(p1[0] - cxy[0], p1[1] - cxy[1]) * radius,
                 cxy[1] + (p1[1] - cxy[1]) / math.hypot(p1[0] - cxy[0], p1[1] - cxy[1]) * radius)
            segs.append((a, m, e))
        for i in range(n):
            a, m, e = segs[i]
            s = pcbnew.PCB_SHAPE(self.b); s.SetShape(pcbnew.SHAPE_T_ARC); s.SetLayer(pcbnew.Edge_Cuts)
            s.SetArcGeometry(V(*a), V(*m), V(*e)); s.SetWidth(int(0.05 * MM)); self.b.Add(s)
            nxt = segs[(i + 1) % n][0]
            s = pcbnew.PCB_SHAPE(self.b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(pcbnew.Edge_Cuts)
            s.SetStart(V(*e)); s.SetEnd(V(*nxt)); s.SetWidth(int(0.05 * MM)); self.b.Add(s)

    def text(self, s, x, y, layer='F.SilkS', size=0.8, rot=0.0):
        t = pcbnew.PCB_TEXT(self.b)
        t.SetText(s)
        t.SetLayer(self.b.GetLayerID(layer))
        t.SetTextSize(V(size, size))
        t.SetTextThickness(int(0.15 * MM * size / 1.0))
        t.SetPosition(V(x, y))
        t.SetTextAngleDegrees(rot)
        if layer.startswith('B.'):
            t.SetMirrored(True)
        self.b.Add(t)
        return t

    def hole(self, ref, x, y, name='MountingHole_2.2mm_M2'):
        fp = pcbnew.FootprintLoad(os.path.join(STOCK, 'MountingHole.pretty'), name)
        fp.SetReference(ref); fp.SetValue('M2')
        fp.SetAttributes(pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
        fp.Reference().SetVisible(False)
        self.b.Add(fp)
        fp.SetPosition(V(x, y))
        for side in ('F', 'B'):
            self.occ[side].append((x - 2.6, y - 2.6, x + 2.6, y + 2.6, ref))
        return fp


# ------------------------------------------------------------------ rules
def set_rules(b, cfg):
    ds = b.GetDesignSettings()
    ds.m_TrackMinWidth = int(cfg['track'] * MM)
    ds.m_MinClearance = int(cfg['clearance'] * MM)
    ds.m_ViasMinSize = int(cfg['via'][0] * MM)
    ds.m_MinThroughDrill = int(cfg['via'][1] * MM)
    ds.m_ViasMinAnnularWidth = int(0.1 * MM)
    ds.m_HoleToHoleMin = int(0.25 * MM)
    ds.m_HoleClearance = int(0.2 * MM)
    ds.m_CopperEdgeClearance = int(cfg['edge'] * MM)
    ns = ds.m_NetSettings
    dc = ns.GetDefaultNetclass()
    dc.SetTrackWidth(int(cfg['track'] * MM)); dc.SetClearance(int(cfg['clearance'] * MM))
    dc.SetViaDiameter(int(cfg['via'][0] * MM)); dc.SetViaDrill(int(cfg['via'][1] * MM))
    for name, width, clear, nets in (('HV', cfg['power'], 0.5, HV), ('HVSIG', cfg['track'], 0.5, HVSIG), ('Power', cfg['power'], cfg['clearance'], POWER)):
        nc = pcbnew.NETCLASS(name)
        nc.SetTrackWidth(int(width * MM)); nc.SetClearance(int(clear * MM))
        nc.SetViaDiameter(int(cfg['via'][0] * MM)); nc.SetViaDrill(int(cfg['via'][1] * MM))
        ns.SetNetclass(name, nc)
        for n in nets:
            ns.SetNetclassPatternAssignment('/' + n, name)


DRU = """(version 1)
# spec §4: the 100 V nets (VB, coil terminals, bridge inputs and the nets that follow VB) 0.5 mm from every other net
(rule "HV to other nets"
\t(constraint clearance (min 0.5mm))
\t(condition "(A.hasNetclass('HV') || A.hasNetclass('HVSIG')) && !(B.hasNetclass('HV') || B.hasNetclass('HVSIG')) && B.Type != 'Zone'"))
(rule "HV to fills"
\t(constraint clearance (min 0.5mm))
\t(condition "(A.hasNetclass('HV') || A.hasNetclass('HVSIG')) && B.Type == 'Zone'"))
# between HV nets: the netclass clearance of the board
(rule "HV among themselves"
\t(constraint clearance (min %(cl)smm))
\t(condition "(A.hasNetclass('HV') || A.hasNetclass('HVSIG')) && (B.hasNetclass('HV') || B.hasNetclass('HVSIG'))"))
# Q1 (SOT-223): 0.8 mm between the pads of the pin row, 2.3 mm from the pins to the tab
# J5 (GCT USB4105 from the KiCad library): its GND pads are 0.194 mm from its own plastic-post holes
(rule "J5 own holes"
	(constraint hole_clearance (min 0.15mm))
	(condition "A.memberOfFootprint('J5') && B.memberOfFootprint('J5')"))
"""


def write_project(dirn, base, cfg):
    """the .kicad_pro of a variant: the main project's file with this board's rules and net classes"""
    d = json.load(open(os.path.join(PROJ, 'WPT-RX-NODE.kicad_pro')))
    r = d['board']['design_settings']['rules']
    r.update(min_clearance=cfg['clearance'], min_track_width=cfg['track'], min_via_diameter=cfg.get('via_min', cfg['via'])[0],
             min_through_hole_diameter=cfg.get('via_min', cfg['via'])[1], min_copper_edge_clearance=cfg['edge'], min_via_annular_width=0.1,
             min_hole_clearance=0.2, min_hole_to_hole=0.25)
    base_cls = d['net_settings']['classes'][0]
    base_cls.update(clearance=cfg['clearance'], track_width=cfg['track'], via_diameter=cfg['via'][0], via_drill=cfg['via'][1])
    cls = [base_cls]
    for name, width, clear in (('HV', cfg['power'], 0.5), ('HVSIG', cfg['track'], 0.5), ('Power', cfg['power'], cfg['clearance'])):
        c = dict(base_cls); c.update(name=name, track_width=width, clearance=clear, priority=len(cls) - 1)
        cls.append(c)
    d['net_settings']['classes'] = cls
    d['net_settings']['netclass_patterns'] = ([{'netclass': 'HV', 'pattern': '/' + n} for n in HV] + [{'netclass': 'HVSIG', 'pattern': '/' + n} for n in HVSIG]
                                              + [{'netclass': 'Power', 'pattern': '/' + n} for n in POWER])
    d['meta']['filename'] = base + '.kicad_pro'
    if 'schematic' in d and 'top_level_sheets' in d['schematic']:
        for s in d['schematic']['top_level_sheets']:
            s['filename'] = base + '.kicad_sch'
    json.dump(d, open(os.path.join(dirn, base + '.kicad_pro'), 'w'), indent=2)
    open(os.path.join(dirn, base + '.kicad_dru'), 'w').write(DRU % {'cl': cfg['clearance']})
    if cfg.get('sch_frozen'):
        # this variant keeps the schematic it was laid out from (dev: without the current monitor of 2026-12-23)
        return
    sch = open(os.path.join(PROJ, 'WPT-RX-NODE.kicad_sch')).read()
    # the variant's own schematic: footprints that this variant replaces (dev: test points as wire loops, which are
    # bought parts and so go into its bill of materials)
    if cfg.get('fp_override'):
        blocks = re.split(r'(?=\n\t\(symbol\n\t\t\(lib_id )', sch)
        for i, blk in enumerate(blocks):
            m = re.search(r'\(property "Reference" "([^"]+)"', blk)
            if m and m.group(1) in cfg['fp_override']:
                ref = m.group(1)
                fp = cfg['fp_override'][ref]
                blk = re.sub(r'\(property "Footprint" "[^"]*"', '(property "Footprint" "%s"' % fp, blk, count=1)
                blk = blk.replace('(in_bom no)', '(in_bom yes)', 1)
                mfr, mpn = cfg.get('override_parts', {}).get(ref, ('', ''))
                blk = re.sub(r'\(property "Manufacturer" "[^"]*"', '(property "Manufacturer" "%s"' % mfr, blk, count=1)
                blk = re.sub(r'\(property "Manufacturer Part Number" "[^"]*"', '(property "Manufacturer Part Number" "%s"' % mpn, blk, count=1)
                blocks[i] = blk
        sch = ''.join(blocks)
    open(os.path.join(dirn, base + '.kicad_sch'), 'w').write(sch)
    for t, kind in (('sym-lib-table', 'sym'), ('fp-lib-table', 'fp')):
        s = open(os.path.join(PROJ, t)).read().replace('${KIPRJMOD}/lib', '${KIPRJMOD}/../../lib')
        open(os.path.join(dirn, t), 'w').write(s)


# ------------------------------------------------------------------ main
def build(variant, place_only=False, passes=25, tries=3, rounds=0, resume=False, finish_tmax=30.0):
    comps = read_netlist(os.path.join(PROJ, 'out', 'WPT-RX-NODE.net'))
    cfg = variants.CONFIG[variant]
    L = Layout(cfg, comps)
    set_rules(L.b, cfg)
    failed = variants.place(variant, L)
    missing = [r for r in comps if r not in L.placed]
    print('placed', len(L.placed), 'failed', failed, 'missing', missing, flush=True)

    dirn = os.path.join(PROJ, 'boards', variant)
    os.makedirs(dirn, exist_ok=True)
    base = 'WPT-RX-NODE-' + variant
    scratch = os.path.join(PROJ, 'scratch', variant)
    os.makedirs(scratch, exist_ok=True)
    W, H = cfg['size']
    box = [(-1, -1), (W + 1, -1), (W + 1, H + 1), (-1, H + 1)]
    for pl in stack(cfg)['planes']:
        R.add_zone(L.b, 'GND', pl, box, clearance=cfg['clearance'], minw=0.2, name='GND_' + pl.split('.')[0])
    # copper keep-outs that stay on the board (antenna): (layers, rectangle, tracks and vias too, else pours only)
    for layers, (x0, y0, x1, y1), all_copper in cfg.get('copper_keepout', []):
        R.add_keepout(L.b, list(layers), [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], tracks=all_copper, vias=all_copper,
                      pour=True, name='antenna')
    res = dict(variant=variant, size=cfg['size'], placed=len(L.placed), failed=failed, missing=missing)
    path = os.path.join(scratch, base + '.kicad_pcb')
    if place_only or failed or missing:
        pcbnew.SaveBoard(path, L.b)
        finish(L.b, path, dirn, base, cfg, res, route_done=False)
        return res

    # Q1's copper first (its wide locked tracks are obstacles), then vias beside GND pads, then the router
    if cfg.get('cells_first'):                   # compact: Q1's stitching vias must see the cells and trunks
        res['cell_copper'] = cell_copper(L.b, cfg)
        res['q1_vias'] = q1_copper(L.b, cfg)
    else:
        res['q1_vias'] = q1_copper(L.b, cfg)
        res['cell_copper'] = cell_copper(L.b, cfg)
    if cfg.get('power_first'):
        pcbnew.SaveBoard(path, L.b)
        # the 3 A nets alone first (on an empty board they always find a wide way), then the other load nets
        if cfg.get('power_first_exclude'):       # compact: SYS and BAT are drawn trunks, the rest at once
            res['power_first'] = [power_first(path, scratch, cfg)]
        else:
            res['power_first'] = [power_first(path, scratch, cfg, only={'/SYS', '/BAT'}), power_first(path, scratch, cfg)]
        L.b = pcbnew.LoadBoard(path)
    res['joined_pads'] = R.join_adjacent_pads(L.b)
    placed, left = R.plane_vias(L.b, {'GND'}, cfg['via'], cfg['clearance'], skip_refs=cfg.get('no_plane_vias', ()),
                                wide_nets={'/' + n for n in HV + HVSIG})
    res['gnd_vias'] = placed; res['gnd_pads_left'] = left
    keep = R.pad_via_keepouts(L.b)
    pcbnew.SaveBoard(path, L.b)
    best = None
    if resume:                                   # go on from the best board of an earlier run
        b = pcbnew.LoadBoard(os.path.join(scratch, 'best.kicad_pcb')); R.fill(b)
        best = (R.unrouted(b), -1); tries = 0
        print('resume from', best[0], flush=True)
    for k in range(tries):
        b = pcbnew.LoadBoard(path)
        dsn = os.path.join(scratch, 'route.dsn'); ses = os.path.join(scratch, 'route.ses')
        R.export_dsn(b, dsn, cfg['edge'], cfg['clearance'], cfg['track'], power_layers=tuple(stack(cfg)['planes']),
                     class_clearance=[(a, c, cfg['clearance']) for a, c in (('HV', 'HV'), ('HV', 'HVSIG'), ('HVSIG', 'HVSIG'))] + HV_APART)
        R.route(dsn, ses, passes=passes + 3 * k, threads=4, log=os.path.join(scratch, f'route{k}.log'),
                extra=['--router.optimizer.enabled=false', '--router.copper_to_edge_clearance_um=%d' % round(cfg['edge'] * 1000)])
        if not os.path.exists(ses):
            print('try', k, 'no session', flush=True); continue
        R.import_ses(b, ses, cfg['via'])
        R.remove_dangling(b)
        R.fill(b)
        u = R.unrouted(b)
        print('try', k, 'unrouted', u, flush=True)
        if best is None or u < best[0]:
            best = (u, k)
            pcbnew.SaveBoard(os.path.join(scratch, 'best.kicad_pcb'), b)
        if u == 0:
            break
    # continuation: the router starts again from the best wiring (its tracks are in the DSN), which closes the
    # last connections that the attempts from scratch leave open
    for k in range(rounds if best and best[0] > 0 else 0):
        b = pcbnew.LoadBoard(os.path.join(scratch, 'best.kicad_pcb'))
        dsn = os.path.join(scratch, 'cont.dsn'); ses = os.path.join(scratch, 'cont.ses')
        R.export_dsn(b, dsn, cfg['edge'], cfg['clearance'], cfg['track'], power_layers=tuple(stack(cfg)['planes']),
                     class_clearance=[(a, c, cfg['clearance']) for a, c in (('HV', 'HV'), ('HV', 'HVSIG'), ('HVSIG', 'HVSIG'))] + HV_APART)
        R.route(dsn, ses, passes=passes, threads=4, log=os.path.join(scratch, f'cont{k}.log'),
                extra=['--router.optimizer.enabled=false', '--router.copper_to_edge_clearance_um=%d' % round(cfg['edge'] * 1000)])
        if not os.path.exists(ses):
            print('round', k, 'no session', flush=True); continue
        R.clear_unlocked(b)
        R.import_ses(b, ses, cfg['via'])
        R.remove_dangling(b)
        R.fill(b)
        u = R.unrouted(b)
        print('round', k, 'unrouted', u, flush=True)
        if u < best[0]:
            best = (u, 'c%d' % k)
            pcbnew.SaveBoard(os.path.join(scratch, 'best.kicad_pcb'), b)
        if u == 0:
            break
    # the finishing maze router for what is still open (tools/finish_open.py); it needs the net classes, which
    # live in the .kicad_pro beside the board
    if best and best[0] > 0 and finish_tmax > 0:
        bp = os.path.join(scratch, 'best.kicad_pcb')
        shutil.copy(bp, os.path.join(scratch, 'best_router.kicad_pcb'))
        write_project(scratch, 'best', cfg)
        f = finish_open.run(bp, cfg, finish_tmax)
        print('finishing router', f, flush=True)
        res['finishing_router'] = dict(before=f['before'], after=f['after'], failed=f['failed'])
    b = pcbnew.LoadBoard(os.path.join(scratch, 'best.kicad_pcb'))
    R.remove_rule_areas(b, '_padvia')
    hvn = set('/' + n for n in HV + HVSIG)
    clr = lambda a, c: 0.5 if (a in hvn) != (c in hvn) else cfg['clearance']
    tg = {'/' + n: cfg['power_final'] for n in POWER + HV}
    res['widened'] = R.widen(b, tg, clr, cfg['edge'])
    res['twin_vias'] = R.twin_vias(b, set(tg), cfg['via'], clr, cfg['edge'])
    u6 = b.FindFootprintByReference('U6')
    ub = u6.GetBoundingBox(False)
    res['tented_under_xiao'] = R.tent_vias(b, (ub.GetLeft() / 1e6, ub.GetTop() / 1e6, ub.GetRight() / 1e6, ub.GetBottom() / 1e6))
    # fills: GND on the track layers after routing
    for layer in stack(cfg)['fills']:
        R.add_zone(b, 'GND', layer, box, clearance=cfg['clearance'] + 0.05, minw=0.2, priority=0, name='GND_' + layer.split('.')[0])
    R.fill(b)
    res['unrouted_after_route'] = best[0] if best else None
    pcbnew.SaveBoard(path, b)
    labels.main(path)
    b = pcbnew.LoadBoard(path)
    R.fill(b)
    pcbnew.SaveBoard(path, b)
    finish(b, path, dirn, base, cfg, res, route_done=True)
    return res


def cell_copper(b, cfg):
    """the copper of the IC cells (variants.CELL_COPPER: necks from the fine-pitch pins to the capacitors and
    inductors placed against them), locked, before any routing"""
    n = 0
    for ic, (copper, vias) in {**variants.CELL_COPPER, **{k: getattr(variants, v) for k, v in cfg.get('cell_override', {}).items()}}.items():
        fp = b.FindFootprintByReference(ic)
        if fp is None:
            continue
        x0, y0 = fp.GetPosition().x / MM, fp.GetPosition().y / MM
        layer = 'B.Cu' if fp.GetLayer() == pcbnew.B_Cu else 'F.Cu'
        # a cell on B is the mirror image (x -> -x) of the drawn one: the IC sits there at 180 degrees (a footprint
        # flipped to B and set to 0 degrees is mirrored in y)
        want = 180.0 if layer == 'B.Cu' else 0.0
        assert abs(abs(fp.GetOrientationDegrees()) - want) < 0.01, (ic, 'cells are drawn at rotation 0 (180 on B)')
        sx = -1 if layer == 'B.Cu' else 1
        for net, pts, w in copper:
            R.add_track(b, '/' + net if net != 'GND' else 'GND', layer, [(x0 + sx * x, y0 + y) for x, y in pts], w, locked=True)
            n += 1
        for net, (x, y) in vias:
            R.add_via(b, '/' + net if net != 'GND' else 'GND', x0 + sx * x, y0 + y, *cfg.get('via_min', cfg['via']), locked=True)
    # trunks of the load-current nets, in board coordinates (variants.<cfg['trunks']>)
    for net, tracks, vias in getattr(variants, cfg.get('trunks') or '', None) or []:
        for layer, pts, w in tracks:
            R.add_track(b, '/' + net, layer, pts, w, locked=True); n += 1
        for v in vias:                           # (x, y) at the board's via size, or (x, y, diameter, drill)
            R.add_via(b, '/' + net, v[0], v[1], *(v[2:] or cfg['via']), locked=True)
    return n


def power_first(path, scratch, cfg, passes=12, only=None):
    """the load-current nets routed first, alone, at their final width (Freerouting on a copy of the board in which
    every other pad, and the small pads of these nets, carry no net); the result goes into the board locked. The
    fine-pitch pins are already joined to their capacitors by the cell copper; the small pads join later at
    signal width."""
    wide = {'/' + n: cfg['power_final'] for n in POWER + HV}
    wide.update({'/VBUS_OUT': 0.6, '/XIAO_BAT': 0.6})
    for n in cfg.get('power_first_exclude', ()):  # nets left to the signal routing (their trunks are drawn)
        wide.pop('/' + n, None)
    if only:                                     # the 3 A nets: 2 mm (the way from U2 to the boost is about 40 mm)
        wide = {n: 2.0 for n in wide if n in only}
    b = pcbnew.LoadBoard(path)
    nn = b.FindNet('')
    for fp in b.GetFootprints():
        for p in fp.Pads():
            n = p.GetNetname()
            sz = p.GetSize()
            big = min(sz.x, sz.y) >= MM * 0.85 or (n == '/VBUS_OUT' and fp.GetReference() == 'J5')
            if fp.GetReference().startswith('TP'):    # test points join later: the load path must not detour through them
                big = False
            if n not in wide or not big:
                if n.lstrip('/') in HV + HVSIG and (n not in wide or fp.GetReference().startswith('TP')):
                    # a 100 V pad left without its net: the load copper still keeps 0.5 mm from it (a keep-out
                    # 0.35 mm beyond the pad, plus the router's own clearance)
                    bb = p.GetBoundingBox(); m = 0.35
                    x0, y0, x1, y1 = bb.GetLeft() / MM - m, bb.GetTop() / MM - m, bb.GetRight() / MM + m, bb.GetBottom() / MM + m
                    lys = [l for l in stack(cfg)['all'] if l not in stack(cfg)['planes'] and p.IsOnLayer(b.GetLayerID(l))]
                    if lys:
                        R.add_keepout(b, lys, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], tracks=True, vias=True, name='_hvpad')
                p.SetNet(nn)
    ds = b.GetDesignSettings(); ns = ds.m_NetSettings
    nc = pcbnew.NETCLASS('PowerNarrow'); nc.SetTrackWidth(int(0.6 * MM)); nc.SetClearance(int(cfg['clearance'] * MM))
    nc.SetViaDiameter(int(cfg['via'][0] * MM)); nc.SetViaDrill(int(cfg['via'][1] * MM))
    ns.SetNetclass('PowerNarrow', nc)
    for n in ('/VBUS_OUT', '/XIAO_BAT'):
        ns.SetNetclassPatternAssignment(n, 'PowerNarrow')
    for name in ('HV', 'Power'):
        c = pcbnew.NETCLASS(name); c.SetTrackWidth(int((2.0 if only else cfg['power_final']) * MM))
        c.SetClearance(int((0.5 if name == 'HV' else cfg['clearance']) * MM))
        c.SetViaDiameter(int(cfg['via'][0] * MM)); c.SetViaDrill(int(cfg['via'][1] * MM))
        ns.SetNetclass(name, c)
    # the inner and back layers under and around the charger stay free of load copper: its 0.4 mm pitch signal pins
    # escape through vias there (runs 7 and 8 left 16 to 20 of them open under the BAT and SYS copper)
    for ic, (dx0, dy0, dx1, dy1) in cfg.get('escape_free', {}).items():
        fp = b.FindFootprintByReference(ic)
        x, y = fp.GetPosition().x / MM, fp.GetPosition().y / MM
        layers = stack(cfg)['inner_tracks'] + ['B.Cu']
        if fp.GetLayer() == pcbnew.B_Cu:         # the escapes of an IC on B come out on the inner track layers and F
            layers = stack(cfg)['inner_tracks'] + ['F.Cu']; dx0, dx1 = -dx1, -dx0
        R.add_keepout(b, layers, [(x + dx0, y + dy0), (x + dx1, y + dy0), (x + dx1, y + dy1), (x + dx0, y + dy1)],
                      tracks=True, vias=True, name='_escape')
    # lanes kept free of load copper for a signal pin hemmed in by it (boxes in the IC's frame, at rotation 0)
    for ic, boxes in cfg.get('power_keepout', {}).items():
        fp = b.FindFootprintByReference(ic)
        x, y = fp.GetPosition().x / MM, fp.GetPosition().y / MM
        for layer, (dx0, dy0, dx1, dy1) in boxes:
            R.add_keepout(b, [layer], [(x + dx0, y + dy0), (x + dx1, y + dy0), (x + dx1, y + dy1), (x + dx0, y + dy1)],
                          tracks=True, vias=True, name='_lane')
    pp = os.path.join(scratch, 'power.kicad_pcb')
    pcbnew.SaveBoard(pp, b)
    # net classes live in the .kicad_pro: write one beside the copy, with the widths of this stage, before reloading
    write_project(scratch, 'power', dict(cfg, power=2.0 if only else cfg['power_final']))
    pj = os.path.join(scratch, 'power.kicad_pro'); d = json.load(open(pj))
    cls = d['net_settings']['classes']
    c = dict(cls[-1]); c.update(name='PowerNarrow', track_width=0.6, priority=0)
    for q in cls: q['priority'] = q.get('priority', 0) + 1 if q is not cls[0] else q.get('priority')
    cls.append(c)
    d['net_settings']['netclass_patterns'] = [{'netclass': 'PowerNarrow', 'pattern': n} for n in ('/VBUS_OUT', '/XIAO_BAT')] + \
        [q for q in d['net_settings']['netclass_patterns'] if q['pattern'] not in ('/VBUS_OUT', '/XIAO_BAT')]
    json.dump(d, open(pj, 'w'), indent=2)
    b = pcbnew.LoadBoard(pp)
    dsn = os.path.join(scratch, 'power.dsn'); ses = os.path.join(scratch, 'power.ses')
    # on 6 layers the load copper keeps off In2, the signal layer (run c6-2: +5V and SYS on In2 cut the way from the
    # USB-C to U5, and VBUS_OUT, CC2 stayed open)
    keep = [l for l in stack(cfg)['all'] if l not in stack(cfg)['planes'] and l != 'In2.Cu'] if cfg.get('layers', 4) == 6 else None
    R.export_dsn(b, dsn, cfg['edge'], cfg['clearance'], cfg['power_final'], power_layers=tuple(stack(cfg)['planes']),
                 class_clearance=[(a, c, cfg['clearance']) for a, c in (('HV', 'HV'), ('HV', 'HVSIG'), ('HVSIG', 'HVSIG'))] + HV_APART,
                 class_layers={c: keep for c in ('Power', 'PowerNarrow', 'HV')} if keep else None)
    R.route(dsn, ses, passes=passes, threads=4, timeout=900, log=os.path.join(scratch, 'power.log'),
            extra=['--router.optimizer.enabled=false', '--router.copper_to_edge_clearance_um=%d' % round(cfg['edge'] * 1000)])
    if not os.path.exists(ses):
        return 'no session'
    b = pcbnew.LoadBoard(path)
    nw, nv = R.import_ses(b, ses, cfg['via'])
    # the session may hold the fixed copper too: keep only new items that do not duplicate locked ones
    def key(t):
        v = t.Type() == pcbnew.PCB_VIA_T
        return (t.GetStart().x // 1000, t.GetStart().y // 1000, t.GetEnd().x // 1000, t.GetEnd().y // 1000, -1 if v else t.GetLayer())
    locked = {key(t) for t in b.GetTracks() if t.IsLocked()}
    seen = set(); dup = 0
    for t in list(b.GetTracks()):
        if t.IsLocked():
            continue
        k = key(t)
        if k in locked or k in seen:
            b.Delete(t); dup += 1; continue
        seen.add(k)
        t.SetLocked(True)
    pcbnew.SaveBoard(path, b)
    return dict(wires=nw, vias=nv, duplicates=dup)


def q1_copper(b, cfg):
    """copper for Q1's loss (about 1 W, review_stage1.md), laid before the router: on Q1's side a VRECT area over and
    beyond the drain tab and a VB area beyond the source pin (variants.q1_boxes, kept free of other parts by the
    placement); the same two areas on In2 (and on the other outer layer where it is free of parts), each as a zone
    and as one wide locked track that the router sees as an obstacle, joined by locked through vias"""
    fp = b.FindFootprintByReference('Q1')
    side = 'B.Cu' if fp.GetLayer() == pcbnew.B_Cu else 'F.Cu'
    other = 'F.Cu' if side == 'B.Cu' else 'B.Cu'
    W, H = cfg['size']
    e = cfg['edge'] + 0.2
    clip = lambda bx: (max(bx[0], e), max(bx[1], e), min(bx[2], W - e), min(bx[3], H - e))
    dbox, sbox = (clip(bx) for bx in variants.q1_boxes(fp))
    rect = lambda bx: [(bx[0], bx[1]), (bx[2], bx[1]), (bx[2], bx[3]), (bx[0], bx[3])]
    layers = [side, stack(cfg)['power']] + ([other] if cfg.get('q1_both_sides') else [])
    # the through vias first: an area on another layer is laid only where vias join it to Q1's side (an area
    # without them would be an island)
    # the drain pin in the pin row (2) joined to the tab (also 2) under the package
    pads = sorted([p for p in fp.Pads() if p.GetNumber() == '2'], key=lambda q: q.GetSize().x * q.GetSize().y)
    a, t = pads[0].GetPosition(), pads[-1].GetPosition()
    R.add_track(b, '/VRECT', side, [(a.x / 1e6, a.y / 1e6), (t.x / 1e6, t.y / 1e6)], 1.0, locked=True)
    nv = {}
    for net, bx in (('/VRECT', dbox), ('/VB', sbox)):
        nv[net] = R.stitch_vias(b, net, bx, cfg['via'], 0.5, pitch=1.0)
    for net, bx, name in (('/VRECT', dbox, 'Q1_drain'), ('/VB', sbox, 'Q1_source')):
        w, h = bx[2] - bx[0], bx[3] - bx[1]
        cx, cy = (bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2
        tw = min(w, h)
        ends = [(cx - (w - tw) / 2, cy), (cx + (w - tw) / 2, cy)] if w >= h else [(cx, cy - (h - tw) / 2), (cx, cy + (h - tw) / 2)]
        if ends[0] == ends[1]:
            ends[1] = (ends[1][0] + 0.001, ends[1][1])
        for layer in layers:
            if layer != side and nv[net] == 0:
                continue
            lid = b.GetLayerID(layer)
            m = 0.6
            if any(p.IsOnLayer(lid) and p.GetNetname() != net and p.GetBoundingBox().Intersects(pcbnew.BOX2I(
                    R.V(bx[0] - m, bx[1] - m), R.V(bx[2] - bx[0] + 2 * m, bx[3] - bx[1] + 2 * m)))
                   for f in b.GetFootprints() for p in f.Pads()):
                print('Q1 copper: parts in the way on', layer, name, flush=True)
                continue
            R.add_zone(b, net, layer, rect(bx), clearance=0.5, minw=0.2, priority=2, name=name)
            R.add_track(b, net, layer, ends, tw, locked=True)
    return '%d drain, %d source' % (nv['/VRECT'], nv['/VB'])


def write_bom(b, path, res):
    from lcsc import LCSC, HAND
    """bill of materials of the board as placed (layout review round 1, item 6): one line per part number"""
    import csv
    groups = {}
    missing = []
    for fp in b.GetFootprints():
        ref = fp.GetReference()
        if fp.IsExcludedFromBOM() or ref.startswith('H'):
            continue
        get = lambda k: fp.GetFieldText(k) if fp.HasField(k) else ''
        mpn, mfr = get('Manufacturer Part Number'), get('Manufacturer')
        if not mpn and not fp.IsDNP():           # DNP parts (tuning capacitors, options) need none
            missing.append(ref)
        key = (fp.GetValue(), mfr, mpn, fp.GetFPIDAsString(), 'DNP' if fp.IsDNP() else '')
        groups.setdefault(key, []).append(ref)
    def nat(r):
        import re
        m = re.match(r'([A-Z]+)(\d+)', r)
        return (m.group(1), int(m.group(2))) if m else (r, 0)
    rows = sorted(groups.items(), key=lambda kv: nat(sorted(kv[1], key=nat)[0]))
    with open(path, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['References', 'Value', 'Manufacturer', 'Manufacturer Part Number', 'Footprint', 'Quantity', 'Fitted',
                    'LCSC', 'JLCPCB part', 'JLCPCB class', 'JLCPCB note'])
        for (val, mfr, mpn, fpid, dnp), refs in rows:
            refs = sorted(refs, key=nat)
            lc = LCSC.get(mpn, ('', '', '', HAND.get(mpn, '')))
            w.writerow([' '.join(refs), val, mfr, mpn, fpid, len(refs), 'no' if dnp else 'yes'] + list(lc))
    res['bom_without_part_number'] = missing


def finish(b, path, dirn, base, cfg, res, route_done):
    out = os.path.join(dirn, base + '.kicad_pcb')
    shutil.copy(path, out)
    write_project(dirn, base, cfg)
    b = pcbnew.LoadBoard(out)
    res['unrouted'] = R.unrouted(b)
    bad, tot = R.angle_report(b)
    res['off_angle'] = f'{bad}/{tot}'
    res['vias'] = sum(1 for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T)
    d = R.drc(out, os.path.join(dirn, 'drc.json'))
    counts = {}
    for kind in ('violations', 'unconnected_items', 'schematic_parity'):
        for v in d.get(kind, []):
            key = f"{kind}:{v.get('type')}"
            counts[key] = counts.get(key, 0) + 1
    res['drc'] = counts
    res['narrow_load_tracks'] = R.narrow_report(b, {'/' + n for n in POWER + HV}, 1.0)
    write_bom(b, os.path.join(PROJ, 'out', 'bom_%s.csv' % res['variant']), res)
    json.dump(res, open(os.path.join(dirn, 'result.json'), 'w'), indent=1)
    print(json.dumps(res, indent=1), flush=True)


if __name__ == '__main__':
    args = sys.argv[1:]
    v = args[0]
    po = '--place-only' in args
    passes = int(args[args.index('--passes') + 1]) if '--passes' in args else 25
    tries = int(args[args.index('--tries') + 1]) if '--tries' in args else 3
    rounds = int(args[args.index('--rounds') + 1]) if '--rounds' in args else 0
    ft = float(args[args.index('--finish') + 1]) if '--finish' in args else 30.0
    build(v, po, passes, tries, rounds, resume='--resume' in args, finish_tmax=ft)
    sys.stdout.flush()
    os._exit(0)
