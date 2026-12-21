#!/usr/bin/env python3
"""A schematic drawn by net names: every pin gets a short wire and a label (or a ground symbol, or a no-connect
flag). Parts are placed block by block in rows; the connections are made by the labels.

This keeps the schematic generated from one table per part (pin -> net), which is what is checked against the data
sheets, and leaves the drawing simple: a reader finds a net by its name. Built on schgen.Sheet.

  ns = NetSheet(sheet)
  ns.block(title, x, y, width)           start a block: parts are placed left to right from (x, y), wrapping at width
  ns.part(lib_id, ref, value, nets, fields, rot=0, dx=None)
                                          nets: {pin number: net name | 'GND' | 'NC'}; every pin of the symbol must be
                                          listed. Returns the pin positions.
  ns.flags()                             PWR_FLAG on every net that has a power input but no power output
  ns.pin_table()                         [(ref, pin, pin name, net)] for the CSV
"""
STUB = 2.54
G = 2.54


def snap(v):
    return round(v / G) * G


class NetSheet:
    def __init__(self, sheet):
        self.sh = sheet
        self.rows = []
        self.table = []
        self.types = {}            # net -> set of electrical types of its pins
        self.x0 = self.y0 = self.x = self.y = self.width = 0
        self.row_h = 0

    def block(self, title, x, y, width):
        self.x0, self.y0, self.width = x, y, width
        self.x, self.y = x, y + 10.16
        self.row_h = 0
        self.sh.text(title, (x, y), size=2.0)

    def _extent(self, lib_id, rot):
        s = self.sh.lib(lib_id)
        xs = [p[0] for p in s.pins.values()] or [0]
        ys = [p[1] for p in s.pins.values()] or [0]
        if rot in (90, 270):
            xs, ys = ys, xs
        return min(xs), max(xs), min(ys), max(ys)

    def part(self, lib_id, ref, value, nets, fields=None, rot=0, **kw):
        xmin, xmax, ymin, ymax = self._extent(lib_id, rot)
        label_room = 15.24                                   # labels stick out on both sides
        w = (xmax - xmin) + 2 * label_room
        h = (ymax - ymin) + 12.7
        top = 10.16
        if xmax - xmin == 0:                                 # upright two-pin part: its labels stand above and below it
            vlab = max([len(n) for n in nets.values() if n not in ('GND', 'NC')] or [0]) * 1.05 + 3.81
            top = max(top, vlab)
            h = (ymax - ymin) + 2 * top - 2.54
        if self.x + w > self.x0 + self.width and self.x > self.x0:
            self.x = self.x0
            self.y += self.row_h
            self.row_h = 0
        cx = snap(self.x + label_room - xmin)
        cy = snap(self.y + top + ymax)
        sh = self.sh
        s = sh.lib(lib_id)
        missing = set(s.pins) - set(nets)
        extra = set(nets) - set(s.pins)
        assert not missing and not extra, (ref, 'missing', sorted(missing), 'extra', sorted(extra))
        if 0 < xmax - xmin <= 5.08 and ymax > 0:     # a transistor: pins left, top and bottom; text to the right
            ref_at, val_at = (cx + xmax + 2.54, cy - 1.27), (cx + xmax + 2.54, cy + 1.27)
        elif xmax > 0:                     # a part with pins to the sides: reference and value above its body
            ref_at, val_at = (cx + xmin + 2.54, cy - ymax - 6.35), (cx + xmin + 2.54, cy - ymax - 3.81)
        else:                              # a two-pin part standing upright: beside it
            ref_at, val_at = (cx + 2.54, cy - 1.27), (cx + 2.54, cy + 1.27)
        pins = sh.place(lib_id, ref, value, cx, cy, rot, fields=fields, ref_at=ref_at, val_at=val_at, **kw)
        dirs = dict(sh.last_dirs)
        done = {}
        for num, p in pins.items():
            net = nets[num]
            name, etype = s.pins[num][2], s.pins[num][3]
            self.table.append((ref, num, name, net))
            if p in done:                                        # a stacked pin: drawn once
                assert done[p] == net, (ref, num, 'stacked pins on different nets')
                self.types.setdefault(net, set()).add(etype)
                continue
            done[p] = net
            if net == 'NC':
                sh.nc(p)
                continue
            self.types.setdefault(net, set()).add(etype)
            dx, dy = dirs[num]
            q = (round(p[0] + dx * STUB, 4), round(p[1] + dy * STUB, 4))
            sh.wire(p, q)
            if net == 'GND':
                rot_g = {(0, 1): 0, (1, 0): 90, (0, -1): 180, (-1, 0): 270}[(dx, dy)]
                sh.npwr += 1
                sh.place('power:GND', '#PWR%03d' % sh.npwr, 'GND', q[0], q[1], rot_g, in_bom=False, hide_ref=True,
                         ref_at=q, val_at=(q[0] + 2.54 * dx, q[1] + (3.81 if dy >= 0 else -3.81)), hide_value=True)
            else:
                lrot = {(1, 0): 0, (-1, 0): 180, (0, -1): 90, (0, 1): 270}[(dx, dy)]
                sh.label(net, q, lrot)
        self.x = cx + xmax + label_room + 2.54
        self.row_h = max(self.row_h, h + 7.62)
        return pins

    def flags(self, x, y):
        """PWR_FLAG on every net with a power input and no power output: a column of flags at (x, y)"""
        x, y = snap(x), snap(y)
        need = sorted(n for n, t in self.types.items() if 'power_in' in t and 'power_out' not in t and n != 'GND')
        sh = self.sh
        for i, net in enumerate(need):
            p = (x, y + i * 7.62)
            sh.npwr += 1
            sh.place('power:PWR_FLAG', '#FLG%03d' % sh.npwr, 'PWR_FLAG', p[0], p[1], 0, in_bom=False, hide_ref=True,
                     ref_at=(p[0], p[1] - 2.54), val_at=(p[0], p[1] - 3.81), hide_value=True)
            sh.wire(p, (p[0] + 5.08, p[1]))
            sh.label(net, (p[0] + 5.08, p[1]), 0)
        # ground: one flag
        p = (x, y + len(need) * 7.62 + 2.54)
        sh.npwr += 1
        sh.place('power:PWR_FLAG', '#FLG%03d' % sh.npwr, 'PWR_FLAG', p[0], p[1], 0, in_bom=False, hide_ref=True,
                 ref_at=(p[0], p[1] - 2.54), val_at=(p[0], p[1] - 3.81), hide_value=True)
        sh.wire(p, (p[0], p[1] + 2.54))
        sh.npwr += 1
        sh.place('power:GND', '#PWR%03d' % sh.npwr, 'GND', p[0], p[1] + 2.54, 0, in_bom=False, hide_ref=True,
                 ref_at=p, val_at=(p[0], p[1] + 6.35), hide_value=True)
        return need
