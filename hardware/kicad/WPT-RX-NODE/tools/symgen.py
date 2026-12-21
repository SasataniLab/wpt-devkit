#!/usr/bin/env python3
"""Write a KiCad 10 symbol library from pin tables: one rectangle per part, pins on its four sides.

Used for the integrated circuits and modules of this board, whose pin tables are copied from the data sheets
(docs/rx-node/parts.md). Drawing them from the tables keeps the pin numbers in one place that can be checked line
by line against the data sheet, instead of trusting a library symbol of unknown origin.

  sym = Symbol(name, ref='U', value=name, footprint='', datasheet='', description='')
  sym.pin(number, name, type, side)      side: 'L', 'R', 'T', 'B'; type: KiCad electrical type
                                         (input, output, bidirectional, passive, power_in, power_out,
                                         open_collector, no_connect); pins with the same name on the same
                                         side and type are drawn as one stack (only the first is visible)
  sym.gap(side)                          leave one pin place free
  write_lib(path, [sym, ...])
"""

PITCH = 2.54
LEN = 2.54


def _f(v):
    return ('%.4f' % v).rstrip('0').rstrip('.') if abs(v) > 1e-9 else '0'


def _esc(s):
    return s.replace('\\', '\\\\').replace('"', '\\"')


class Symbol:
    def __init__(self, name, ref='U', value=None, footprint='', datasheet='', description='', min_width=7.62):
        self.name, self.ref, self.value = name, ref, value or name
        self.footprint, self.datasheet, self.description = footprint, datasheet, description
        self.sides = {'L': [], 'R': [], 'T': [], 'B': []}
        self.min_width = min_width

    def pin(self, number, name, etype, side):
        self.sides[side].append((str(number), name, etype))

    def gap(self, side):
        self.sides[side].append(None)

    def _slots(self, side):
        """group stacked pins (same name and type, consecutive) into one slot"""
        slots = []
        for p in self.sides[side]:
            if False:      # no stacking: a hidden power input pin would make a global net of its name
                slots[-1].append(p)
            else:
                slots.append([p] if p is not None else None)
        return slots

    def text(self):
        sl = {s: self._slots(s) for s in 'LRTB'}
        nv = max(len(sl['L']), len(sl['R']), 1)
        nh = max(len(sl['T']), len(sl['B']), 0)
        longest = max([len(p[1]) for s in 'LR' for slot in sl[s] if slot for p in slot] or [2])
        w = max(self.min_width, (nh + 1) * PITCH, 2 * (longest * 0.75 + 1.5))
        w = PITCH * 2 * round(w / (2 * PITCH) + 0.49)      # even multiple of the pitch: pin ends land on the grid
        h = PITCH * 2 * round((nv + 1) * PITCH / (2 * PITCH) + 0.49)
        x0, x1, y0, y1 = -w / 2, w / 2, h / 2, -h / 2
        pins = []

        def emit(slot, x, y, ang):
            for k, (num, name, etype) in enumerate(slot):
                pins.append((num, name, etype, x, y, ang, k > 0))

        for side, ang in (('L', 0), ('R', 180)):
            x = x0 - LEN if side == 'L' else x1 + LEN
            n = len(sl[side])
            ytop = (n - 1) * PITCH / 2
            ytop = PITCH * round(ytop / PITCH)
            for i, slot in enumerate(sl[side]):
                if slot:
                    emit(slot, x, ytop - i * PITCH, ang)
        for side, ang in (('T', 270), ('B', 90)):
            y = y0 + LEN if side == 'T' else y1 - LEN
            n = len(sl[side])
            xl = -(n - 1) * PITCH / 2
            xl = PITCH * round(xl / PITCH)
            for i, slot in enumerate(sl[side]):
                if slot:
                    emit(slot, xl + i * PITCH, y, ang)

        def prop(k, v, x, y, hide=False, just=None):
            o = ['\t\t(property "%s" "%s"' % (k, _esc(v)), '\t\t\t(at %s %s 0)' % (_f(x), _f(y)), '\t\t\t(show_name no)', '\t\t\t(do_not_autoplace no)']
            if hide:
                o.append('\t\t\t(hide yes)')
            o += ['\t\t\t(effects', '\t\t\t\t(font', '\t\t\t\t\t(size 1.27 1.27)', '\t\t\t\t)']
            if just:
                o.append('\t\t\t\t(justify %s)' % just)
            o += ['\t\t\t)', '\t\t)']
            return o

        top = y0 + (LEN + 1.27 if sl['T'] else 1.27)
        bot = y1 - (LEN + 1.27 if sl['B'] else 1.27)
        o = ['\t(symbol "%s"' % self.name, '\t\t(exclude_from_sim no)', '\t\t(in_bom yes)', '\t\t(on_board yes)', '\t\t(in_pos_files yes)',
             '\t\t(duplicate_pin_numbers_are_jumpers no)']
        o += prop('Reference', self.ref, x0, top, just='left')
        o += prop('Value', self.value, x0, bot, just='left')
        o += prop('Footprint', self.footprint, 0, 0, hide=True)
        o += prop('Datasheet', self.datasheet or '~', 0, 0, hide=True)
        o += prop('Description', self.description, 0, 0, hide=True)
        o += ['\t\t(symbol "%s_0_1"' % self.name, '\t\t\t(rectangle', '\t\t\t\t(start %s %s)' % (_f(x0), _f(y0)), '\t\t\t\t(end %s %s)' % (_f(x1), _f(y1)),
              '\t\t\t\t(stroke', '\t\t\t\t\t(width 0.254)', '\t\t\t\t\t(type default)', '\t\t\t\t)', '\t\t\t\t(fill', '\t\t\t\t\t(type background)',
              '\t\t\t\t)', '\t\t\t)', '\t\t)', '\t\t(symbol "%s_1_1"' % self.name]
        for num, name, etype, x, y, ang, hidden in pins:
            o += ['\t\t\t(pin %s line' % etype, '\t\t\t\t(at %s %s %d)' % (_f(x), _f(y), ang), '\t\t\t\t(length %s)' % _f(LEN)]
            if hidden:
                o.append('\t\t\t\t(hide yes)')
            o += ['\t\t\t\t(name "%s"' % _esc(name), '\t\t\t\t\t(effects', '\t\t\t\t\t\t(font', '\t\t\t\t\t\t\t(size 1.27 1.27)', '\t\t\t\t\t\t)',
                  '\t\t\t\t\t)', '\t\t\t\t)', '\t\t\t\t(number "%s"' % num, '\t\t\t\t\t(effects', '\t\t\t\t\t\t(font', '\t\t\t\t\t\t\t(size 1.27 1.27)',
                  '\t\t\t\t\t\t)', '\t\t\t\t\t)', '\t\t\t\t)', '\t\t\t)']
        o += ['\t\t)', '\t\t(embedded_fonts no)', '\t)']
        return '\n'.join(o)


def write_lib(path, syms):
    t = '\n'.join(['(kicad_symbol_lib', '\t(version 20251024)', '\t(generator "kicad_symbol_editor")', '\t(generator_version "10.0")']
                  + [s.text() for s in syms] + [')', ''])
    assert t.count('(') == t.count(')')
    with open(path, 'w', encoding='utf-8') as f:
        f.write(t)
