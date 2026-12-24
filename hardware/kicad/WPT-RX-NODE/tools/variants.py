"""Placement of the two board variants (design_spec.md §4); used by make_board.py.

Coordinates in mm, origin at the top left corner of the board, y downwards, seen from the top (F side). Parts on
B are given in the same top view.

compact  21 x 63 mm, 6 layers, parts on both sides.
  - The XIAO lies across the north end, its antenna end on the west edge (the module is 20.96 mm long, the board
    21.0 mm wide: the antenna end and the USB end are both at an edge, so a USB cable plugs in and nothing of the
    carrier lies in front of the antenna).
  - Coil terminals J1..J3 (2 holes each) on the east edge below the XIAO's USB, as far from the antenna as the
    board allows. The 12 bridge diodes lie on B right beside them in rows: per axis one row per bridge input,
    VB pads on the west end of the rows (one straight VB rail), GND pads on the east end next to the terminals.
  - USB-C output on the west edge (not the edge of the XIAO's USB), battery connector on the south edge.
  - B side under the XIAO: the charger. B side below: receive switch, comparator, VRECT capacitors.
  - F side below the XIAO: 5 V boost and USB-C source, Cs / Cp lands.

dev      50 x 70 mm (the XIAO on a 21 mm wide tab at the north-west, as on compact; see below), parts on F only.
"""

import math
import pcbnew

R_GRAVE = []

# the XIAO's antenna end overhangs the board: a notch in the west edge between the castellation rows (the module's
# footprint asks for the edge at module x = -8.6 or further in, no copper at x < -8.4, i.e. x < 2.1 here)
ANT_NOTCH = [(0, 17.8), (2.1, 17.8), (2.1, 3.2), (0, 3.2)]

# ------------------------------------------------------------------ compact
def _rect(x0, y0, x1, y1):
    return (x0, y0, x1, y1, 'keepout')


CONFIG = {
    'compact': dict(size=(21.0, 63.0), layers=6, thickness=1.6, track=0.15, clearance=0.15, via=(0.5, 0.25), via_min=(0.45, 0.2), power=0.25, power_final=1.0, edge=0.3, no_plane_vias=('U2',),
                    gap=0.2, corner=1.0, power_first=True, trunks='COMPACT_TRUNKS', cells_first=True, cell_override={'U2': 'COMPACT_CHARGER'},
                    power_first_exclude=('SYS', 'BAT', 'PMID', 'XIAO_BAT'), escape_free={'U2': (-4.6, -1.3, 5.5, 5.5)}, power_keepout={'U5': [('F.Cu', (-4.2, 0.4, -0.75, 1.1))]},
                    # the XIAO's antenna end (west edge, x = 0), as on dev: no copper within 5 mm between its pad
                    # rows, no pour under its whole end, no part on B there
                    copper_keepout=[(('F.Cu', 'In1.Cu', 'In2.Cu', 'In3.Cu', 'In4.Cu', 'B.Cu'), (-1, 3.2, 5.0, 17.8), True),
                                    (('F.Cu', 'In1.Cu', 'In2.Cu', 'In3.Cu', 'In4.Cu', 'B.Cu'), (-1, -1, 5.0, 21.0), False)],
                    keepout={'F': [], 'B': [_rect(-1, -1, 5.0, 21.0)]},
                    # the XIAO's battery + pad through a plated hole, soldered from the back (layout_compact.md)
                    fp_override={'U6': 'WPT_RX:XIAO_nRF52840_SMD_BATHOLE'},
                    override_parts={'U6': ('Seeed Technology', '102010448')}),
    'dev': dict(sch_frozen=True, power_first=True, trunks='DEV_TRUNKS', escape_free={'U2': (-4.6, -1.3, 5.5, 5.5)}, power_keepout={'U5': [('F.Cu', (-4.2, 0.4, -0.75, 1.1))]}, size=(45.0, 68.0), thickness=1.6, track=0.15, clearance=0.15, via=(0.6, 0.3), via_min=(0.45, 0.2), power=0.25, power_final=1.0, edge=0.3, no_plane_vias=('U2',),
                gap=0.3, corner=1.0, q1_both_sides=True,
                # the XIAO's antenna end (west edge, x = 0): no copper within 5 mm of it on any layer between its
                # pad rows, and no pour under its whole end (its corner pads 7 / 8 keep their tracks)
                copper_keepout=[(('F.Cu', 'In1.Cu', 'In2.Cu', 'B.Cu'), (-1, 3.2, 5.0, 17.8), True),
                                (('F.Cu', 'In1.Cu', 'In2.Cu', 'B.Cu'), (-1, -1, 5.0, 21.0), False)],
                keepout={'F': [_rect(21.0, -1, 46, 20.0)], 'B': [_rect(21.0, -1, 46, 20.0), _rect(-1, -1, 2.3, 21.0)]},
                fp_override={'TP%d' % i: 'TestPoint:TestPoint_Keystone_5000-5004_Miniature' for i in range(1, 15)},
                # Keystone miniature test loops: 5000 red, 5001 black (GND: TP12, TP13)
                override_parts={'TP%d' % i: ('Keystone Electronics', '5001' if i in (12, 13) else '5000') for i in range(1, 15)}),
}


def _bridge(L, xs, ys_axes, side='B'):
    """12 bridge diodes on one side (B on compact): per axis rows A (ACn) and B (COILn_B); pin 1 (cathode) on the west of each diode.
    xs = (left diode pin 1 x, right diode pin 1 x); pitch of the two pads 2.8 mm."""
    xl, xr = xs
    for n, (ya, yb) in zip((1, 2, 3), ys_axes):
        L.put_pads('D%d1' % n, side, {'1': (xl, ya), '2': (xl + 2.8, ya)})       # VB  <- ACn
        L.put_pads('D%d3' % n, side, {'1': (xr, ya), '2': (xr + 2.8, ya)})       # ACn <- GND
        L.put_pads('D%d2' % n, side, {'1': (xl, yb), '2': (xl + 2.8, yb)})       # VB  <- COILn_B
        L.put_pads('D%d4' % n, side, {'1': (xr, yb), '2': (xr + 2.8, yb)})       # COILn_B <- GND


def pad_xy(fp, *nums):
    """mean position of the given pads (the largest pad of each number)"""
    pads = {p.GetNumber(): (p.GetPosition().x / 1e6, p.GetPosition().y / 1e6)
            for p in sorted(fp.Pads(), key=lambda q: q.GetSize().x * q.GetSize().y)}
    pts = [pads[n] for n in nums]
    return sum(x for x, _ in pts) / len(pts), sum(y for _, y in pts) / len(pts)


def outward(fp, at, d):
    """the point d mm from `at`, away from the part's centre along the nearer axis"""
    c = fp.GetPosition()
    dx, dy = at[0] - c.x / 1e6, at[1] - c.y / 1e6
    if abs(dx) >= abs(dy):
        return at[0] + (d if dx > 0 else -d), at[1]
    return at[0], at[1] + (d if dy > 0 else -d)


def near(L, ref, ic, pins, side, d=1.4, r=2.2, rots=(0, 90, 180, 270)):
    """place ref close to the given pins of ic: inside a box of +-r around the point d mm out from the pins"""
    if ref in L.placed:
        return True
    fp = L.fps[ic]
    at = outward(fp, pad_xy(fp, *pins), d)
    for rr in (r, r + 1.5, r + 3.0, r + 5.0, r + 8.0):
        if L.auto(ref, side, (at[0] - rr, at[1] - rr, at[0] + rr, at[1] + rr), rots=rots, anchor=at):
            return True
    return False


def q1_boxes(fp, drain=(1.9, 7.4, -3.2, 3.2), source=(-4.8, -1.4, 1.8, 5.6)):
    """the copper areas for Q1's heat (review_stage1.md: about 1 W) as board rectangles (x0, y0, x1, y1): one over and
    beyond the drain tab, one over and beyond the source pin. The areas are given in the SOT-223 footprint's own
    frame (pins at x -3.15, y -2.3 / 0 / +2.3 = G / D / S, tab at x +3.15) and carried to the board through the
    pads, so that rotation and the bottom side come out right."""
    pads = {}
    for p in sorted(fp.Pads(), key=lambda q: q.GetSize().x * q.GetSize().y):
        pads.setdefault(p.GetNumber(), []).append((p.GetPosition().x / 1e6, p.GetPosition().y / 1e6))
    tab = pads['2'][-1]            # the largest pad numbered 2
    p2 = pads['2'][0]
    p3 = pads['3'][0]
    ex = ((tab[0] - p2[0]) / 6.3, (tab[1] - p2[1]) / 6.3)
    ey = ((p3[0] - p2[0]) / 2.3, (p3[1] - p2[1]) / 2.3)
    o = ((tab[0] + p2[0]) / 2, (tab[1] + p2[1]) / 2)

    def box(x0, x1, y0, y1):
        pts = [(o[0] + x * ex[0] + y * ey[0], o[1] + x * ex[1] + y * ey[1]) for x in (x0, x1) for y in (y0, y1)]
        xs = [q[0] for q in pts]; ys = [q[1] for q in pts]
        return (min(xs), min(ys), max(xs), max(ys))
    return box(*drain), box(*source)


def reserve_q1(L):
    """no other part on Q1's side over its copper areas"""
    fp = L.fps['Q1']
    side = 'B' if fp.GetLayer() == pcbnew.B_Cu else 'F'
    for bx in q1_boxes(fp):          # with the 0.5 mm of the 100 V nets and a little more around it
        L.occ[side].append((bx[0] - 0.6, bx[1] - 0.6, bx[2] + 0.6, bx[3] + 0.6, 'Q1 copper'))


def power_core(L, side):
    """the hot loops first, by hand rules (placement review): the 100 nF and one 10 uF of PMID and of SYS right at
    U2's pins 29 / 27 / 25, L1 with its pads along the pin row (SW1 pin 28, SW2 pin 26) beyond them, 100 nF of
    VRECT at the VBUS pins 2 / 3"""
    bad = []
    rot = L.placed['U2'][2] if 'U2' in L.placed else 0
    for ref, pins in (('C19', ('29', '27')), ('C25', ('25', '27')), ('L1', ('26', '28')), ('C16', ('29', '27')),
                      ('C20', ('25', '27')), ('C10', ('2', '3'))):
        if ref == 'L1':
            ok = near(L, 'L1', 'U2', pins, side, d=4.2, r=2.8, rots=(rot % 180, rot % 180 + 180))
        else:
            ok = near(L, ref, 'U2', pins, side, d=1.3)
        if not ok:
            bad.append(ref)
    return bad


# U4 TPS61235P and its power parts as one cell, in U4's own frame (RWL0009A pads, y down, U4 at rotation 0):
# the output capacitors across VOUT (pin 9) and PGND (pin 1) right north of them, on U4's layer (data sheet
# section 11: the switch -> rectifier -> output capacitor -> PGND loop is the critical one); L2 at the west end of
# the SW bar (pin 2, which can only be left at its ends) with its SYS pad away from U4; the input capacitor at
# VIN (pin 3); the third output capacitor at the east end of VOUT.
BOOST_CELL = {
    'C32': {'1': (0.9, -2.55), '2': (-1.0, -2.55)},
    'C33': {'1': (0.9, -4.75), '2': (-1.0, -4.75)},
    'L2': {'2': (-2.95, -0.17), '1': (-5.32, -0.17)},
    'C30': {'1': (-2.25, 3.3), '2': (-0.35, 3.3)},
    'C34': {'1': (2.85, -1.45), '2': (2.85, 0.45)},
}


# U2 BQ25798 and its power parts as one cell, in U2's frame (rotation 0, y down), after the data sheet's layout
# example: L1 straight north of the power pin row (SW1 pin 28 / SW2 pin 26 under its two pads), PMID's capacitors
# to the north-west and SYS's to the north-east at pins 29 / 25, BAT's beside pins 22 / 23 (east), VRECT's 100 nF at
# the VBUS pins 2 / 3 (west). The copper between the pins and these pads is CHARGER_COPPER, drawn before routing.
CHARGER_CELL = {
    'L1': {'1': (-1.185, -5.0), '2': (1.185, -5.0)},
    'C19': {'1': (-3.05, -2.55), '2': (-3.05, -3.51)},
    'C16': {'1': (-4.7, -2.55), '2': (-4.7, -4.45)},
    'C25': {'1': (3.05, -2.55), '2': (3.05, -3.51)},
    'C20': {'1': (4.7, -2.55), '2': (4.7, -4.45)},
    'C26': {'1': (4.45, -0.9), '2': (4.45, 1.0)},   # 1.4 mm from the east pins: a channel for four of their tracks
    'C29': {'1': (7.3, -1.0), '2': (7.3, -0.04)},
    'C10': {'1': (-5.1, -1.0), '2': (-5.1, -0.04)},
    # the parts of the signal pins, each where its pin's escape ends (round 3: the router left 5 to 7 of U2's pins
    # open in every run)
    'C13': {'1': (-4.15, -0.15), '2': (-4.15, 0.81)},       # BTST1 - SW1
    'R27': {'1': (-3.0, 0.6), '2': (-3.0, 1.62)},         # CHG_DP - CHG_DM
    'C15': {'1': (-3.725, 2.85), '2': (-5.275, 2.85)},    # REGN
    'C9': {'1': (-2.0, 3.27), '2': (-2.0, 4.23)},         # VRECT at pins 8 and 9
    'C14': {'1': (2.06, 4.1), '2': (1.1, 4.1)},           # BTST2 - SW2
    'R18': {'1': (2.97, 0.6), '2': (2.97, -0.42)},        # BATP - BAT
    'R21': {'1': (2.97, 1.9), '2': (2.97, 2.92)},         # ILIM_HIZ - GND
    'R20': {'2': (3.99, 2.4), '1': (5.01, 2.4)},          # REGN - ILIM_HIZ   # west end of the VRECT track: pins 4-7 escape west under it
}
# (net, points, width) on U2's layer; necks from the 0.4 mm-pitch pins are 0.2 mm and under 1.5 mm long
CHARGER_COPPER = [
    ('PMID', [(-0.9, -2.0), (-0.9, -2.3), (-1.15, -2.55)], 0.2), ('PMID', [(-1.15, -2.55), (-2.0, -2.55)], 0.3), ('PMID', [(-2.0, -2.55), (-4.7, -2.55)], 0.6),
    ('SYS', [(0.9, -2.0), (0.9, -2.3), (1.15, -2.55)], 0.2), ('SYS', [(1.15, -2.55), (2.0, -2.55)], 0.3), ('SYS', [(2.0, -2.55), (4.7, -2.55)], 0.6),
    ('SW1', [(-0.45, -2.0), (-0.45, -2.7)], 0.2), ('SW1', [(-0.45, -2.7), (-1.1, -3.35)], 0.3),
    ('SW1', [(-1.1, -3.35), (-1.1, -4.0)], 0.6),
    ('SW2', [(0.45, -2.0), (0.45, -2.7)], 0.2), ('SW2', [(0.45, -2.7), (1.1, -3.35)], 0.3),
    ('SW2', [(1.1, -3.35), (1.1, -4.0)], 0.6),
    ('BAT', [(1.9, -1.0), (7.3, -1.0)], 0.6),
    ('VRECT', [(-1.9, -1.0), (-5.6, -1.0)], 0.6),
    ('GND', [(0.0, -1.4), (0.0, -0.5)], 0.2), ('GND', [(-1.0, 1.7), (-0.6, 1.7)], 0.2), ('GND', [(-0.8, 1.7), (-0.8, 0.9)], 0.2),
    # signal escapes (0.15 mm, 0.15 mm from everything; vias 0.45 / 0.2). West: STAT to a via over the VRECT track,
    # BTST1 to C13, REGN between C13 and R27 down to C15, DP and DM straight to R27, VRECT 8 + 9 south to C9
    ('STAT', [(-1.9, -1.6), (-2.05, -1.75), (-2.6, -1.75)], 0.15),
    ('BTST1', [(-1.9, -0.4), (-3.95, -0.4)], 0.15),
    ('SW1', [(-4.15, 0.81), (-4.15, 1.6)], 0.25),
    ('REGN', [(-1.9, 0.0), (-3.57, 0.0), (-3.57, 2.6)], 0.15),
    ('CHG_DP', [(-1.9, 0.4), (-2.5, 0.4), (-2.75, 0.65)], 0.15),
    ('CHG_DM', [(-1.9, 0.8), (-2.45, 0.8), (-2.45, 1.4), (-2.7, 1.65)], 0.15),
    ('VRECT', [(-1.75, 1.2), (-1.4, 1.55), (-1.4, 1.85)], 0.2), ('VRECT', [(-1.4, 1.85), (-1.4, 3.6)], 0.25),
    ('VRECT', [(-1.4, 3.27), (-1.75, 3.27)], 0.25),
    # south: QON, CE, SCL, SDA to staggered vias; TS from the corner pin to a via
    ('QON', [(-0.2, 1.9), (-0.2, 2.4), (-0.6, 2.8)], 0.15),
    ('CHG_CE', [(0.2, 1.9), (0.2, 2.7), (0.05, 2.85)], 0.15),
    ('SCL', [(0.6, 1.9), (0.6, 3.3)], 0.15),
    ('SDA', [(1.0, 1.9), (1.0, 2.3), (1.3, 2.6)], 0.15),
    ('TS', [(1.85, 1.6), (1.85, 2.2), (2.1, 2.45)], 0.15),
    # east: INT, PROG, BTST2 to vias under the package; BATP to R18 (whose other end is on the BAT track), ILIM to
    # the R21 / R20 divider; SDRV along the gap between the BAT and SYS tracks to a via
    ('CHG_INT', [(1.9, -0.4), (1.35, -0.4), (1.1, -0.65)], 0.15),
    ('PROG', [(1.9, 0.0), (1.05, 0.0)], 0.15),
    ('BTST2', [(1.9, 0.4), (1.35, 0.4), (1.0, 0.75)], 0.15),
    ('BATP', [(1.9, 0.8), (2.45, 0.8), (2.65, 0.6), (2.8, 0.6)], 0.15),
    ('BAT', [(2.97, -0.42), (2.97, -1.0)], 0.3),
    ('ILIM_HIZ', [(1.9, 1.2), (2.5, 1.2), (2.97, 1.67)], 0.15),
    ('ILIM_HIZ', [(2.97, 1.9), (3.47, 2.4), (3.99, 2.4)], 0.15),
    ('GND', [(2.97, 2.92), (3.6, 2.92), (3.6, 3.15)], 0.2),
    ('REGN', [(5.01, 2.4), (5.01, 3.15)], 0.15),
    ('SDRV', [(1.86, -1.6), (2.0, -1.74), (3.4, -1.74)], 0.15),
]
CHARGER_VIAS = [('GND', (0.0, -0.5)), ('GND', (-0.8, 0.9)),
                ('STAT', (-2.6, -1.75)), ('SW1', (-4.15, 1.6)), ('VRECT', (-1.4, 2.8)), ('VRECT', (-1.4, 3.6)),
                ('QON', (-0.6, 2.8)), ('CHG_CE', (0.05, 2.85)), ('SCL', (0.6, 3.3)), ('SDA', (1.3, 2.6)), ('TS', (2.1, 2.45)),
                ('CHG_INT', (1.1, -0.65)), ('PROG', (1.05, 0.0)), ('BTST2', (1.0, 0.75)),
                ('GND', (3.6, 3.15)), ('REGN', (5.01, 3.15)), ('SDRV', (3.4, -1.74))]
BOOST_COPPER = [
    ('SW_B', [(-1.2, -0.17), (-2.95, -0.17)], 0.5),
    ('+5V', [(0.9, -0.97), (0.9, -4.75)], 0.8), ('+5V', [(0.9, -1.45), (2.85, -1.45)], 0.6),
    ('GND', [(-0.9, -0.87), (-0.9, -2.55)], 0.6),
    ('SYS', [(-1.15, 0.475), (-1.5, 0.475)], 0.25), ('SYS', [(-1.5, 0.475), (-1.5, 3.3), (-2.25, 3.3)], 0.4),
]
BOOST_VIAS = []
# U5 TPS25821 (WSON-12, rotation 0): pins 1-4 (+5V, west) joined into one landing west of the body; VBUS_OUT pin
# 12 (north-east) out to the north
USB_COPPER = [
    ('+5V', [(-0.95, -1.25), (-0.95, 0.25)], 0.25),
    ('+5V', [(-0.95, -1.25), (-1.9, -1.25)], 0.25), ('+5V', [(-0.95, -0.75), (-1.9, -0.75)], 0.25),
    ('+5V', [(-0.95, -0.25), (-1.9, -0.25)], 0.25), ('+5V', [(-0.95, 0.25), (-1.9, 0.25)], 0.25),
    ('+5V', [(-2.1, -1.4), (-2.1, 0.0)], 0.8),
    ('VBUS_OUT', [(0.95, -1.25), (1.3, -1.25)], 0.25), ('VBUS_OUT', [(1.3, -1.25), (1.3, -2.4)], 0.5),
    # FAULT out west under the +5V pins (the load copper keeps off this lane: power_keepout in CONFIG['dev'])
    ('USB_FAULT', [(-0.95, 0.75), (-2.6, 0.75)], 0.15),
]
# compact: the XIAO lies over U2 there, and its SWD pads (a via keep-out on F) cover the west of the cell; the
# SW1 via for C13 goes south between C15's pads, past the keep-out
COMPACT_CHARGER = ([c for c in CHARGER_COPPER if c != ('SW1', [(-4.15, 0.81), (-4.15, 1.6)], 0.25)]
                   + [('SW1', [(-4.15, 0.81), (-4.15, 1.6), (-4.5, 1.95), (-4.5, 3.8)], 0.25)],
                   [v if v != ('SW1', (-4.15, 1.6)) else ('SW1', (-4.5, 3.8)) for v in CHARGER_VIAS])
CELL_COPPER = {'U2': (CHARGER_COPPER, CHARGER_VIAS), 'U4': (BOOST_COPPER, BOOST_VIAS), 'U5': (USB_COPPER, [])}


def reserve_cell_copper(L, ic):
    """no other part over the copper of ic's cell (CELL_COPPER), on ic's side"""
    x0, y0, _, side = L.placed[ic]
    sx = -1 if side == 'B' else 1                # a cell on B is the mirror image (x -> -x) of the drawn one
    copper, vias = CELL_COPPER[ic]
    for net, pts, w in copper:
        xs = [sx * x for x, _ in pts]; ys = [y for _, y in pts]
        L.occ[side].append((x0 + min(xs) - w / 2, y0 + min(ys) - w / 2, x0 + max(xs) + w / 2, y0 + max(ys) + w / 2, ic + ' copper'))
    for net, (x, y) in vias:                     # through vias: on both sides
        x = sx * x
        for sd in ('F', 'B'):
            L.occ[sd].append((x0 + x - 0.3, y0 + y - 0.3, x0 + x + 0.3, y0 + y + 0.3, ic + ' via'))


def fixed_cell(L, ic, cell, side):
    """the parts of cell at their offsets from ic (placed before, at rotation 0). The offsets are drawn for ic on
    F; on B the cell is mirrored (x -> -x), as the footprints are."""
    MMn = 1e6
    x0, y0 = L.placed[ic][0], L.placed[ic][1]
    sx = -1 if side == 'B' else 1
    bad = []
    for ref, want in cell.items():
        want = {k: (sx * v[0], v[1]) for k, v in want.items()}
        fp = L.fps.get(ref) or L.load(ref)
        for rot in (0, 90, 180, 270):
            L._orient(fp, rot, side); fp.SetPosition(pcbnew.VECTOR2I(0, 0))
            got = {p.GetNumber(): (p.GetPosition().x / MMn, p.GetPosition().y / MMn) for p in fp.Pads()}
            k0 = next(iter(want))
            ox, oy = want[k0][0] - got[k0][0], want[k0][1] - got[k0][1]
            if all(abs(got[k][0] + ox - v[0]) < 0.01 and abs(got[k][1] + oy - v[1]) < 0.01 for k, v in want.items()):
                break
        else:
            raise AssertionError(ref)
        L.commit(ref, x0 + ox, y0 + oy)
    return bad


def boost_core(L, side, region, anchor=None, step=0.25):
    """U4 with BOOST_CELL placed as one block at the free spot of region nearest to anchor (default: its centre)"""
    import numpy as np
    MMn = 1e6
    parts = {}
    fp = L.fps.get('U4') or L.load('U4'); L._orient(fp, 0, side); fp.SetPosition(pcbnew.VECTOR2I(0, 0))
    parts['U4'] = (fp, 0.0, 0.0, L.geometry(fp)[0])
    for ref, want in BOOST_CELL.items():
        fp = L.fps.get(ref) or L.load(ref)       # (a second call reuses the parts of a first that found no room)
        for rot in (0, 90, 180, 270):
            L._orient(fp, rot, side); fp.SetPosition(pcbnew.VECTOR2I(0, 0))
            got = {p.GetNumber(): (p.GetPosition().x / MMn, p.GetPosition().y / MMn) for p in fp.Pads()}
            k0 = next(iter(want))
            ox, oy = want[k0][0] - got[k0][0], want[k0][1] - got[k0][1]
            if all(abs(got[k][0] + ox - v[0]) < 0.01 and abs(got[k][1] + oy - v[1]) < 0.01 for k, v in want.items()):
                break
        else:
            raise AssertionError(ref)
        parts[ref] = (fp, ox, oy, L.geometry(fp)[0])
    boxes = [(ox + bx[0], oy + bx[1], ox + bx[2], oy + bx[3]) for _, ox, oy, bx in parts.values()]
    for i in range(len(boxes)):                    # the cell itself must not overlap
        for j in range(i):
            A, B = boxes[i], boxes[j]
            if A[0] < B[2] and B[0] < A[2] and A[1] < B[3] and B[1] < A[3]:
                print('boost cell: courtyards overlap', list(parts)[i], list(parts)[j], flush=True)
    gap = L.cfg['gap']
    W, H = L.cfg['size']
    m = L.cfg['edge'] - 0.1
    x0, y0 = max(region[0], m), max(region[1], m)
    x1, y1 = min(region[2], W - m), min(region[3], H - m)
    lo = (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))
    xs = np.arange(x0 - lo[0], x1 - lo[2] + 1e-9, step)
    ys = np.arange(y0 - lo[1], y1 - lo[3] + 1e-9, step)
    if len(xs) == 0 or len(ys) == 0:
        return ['U4'] + list(BOOST_CELL)
    ok = np.ones((len(ys), len(xs)), bool)
    for (ox0, oy0, ox1, oy1, _) in L.occ[side] + L.cfg['keepout'][side]:
        for bx in boxes:
            okx = (xs + bx[0] < ox1 + gap) & (xs + bx[2] > ox0 - gap)
            oky = (ys + bx[1] < oy1 + gap) & (ys + bx[3] > oy0 - gap)
            ok &= ~(oky[:, None] & okx[None, :])
    if not ok.any():
        return ['U4'] + list(BOOST_CELL)
    ax, ay = anchor if anchor else ((x0 + x1) / 2, (y0 + y1) / 2)
    cost = np.hypot((xs - ax)[None, :], (ys - ay)[:, None])
    cost[~ok] = np.inf
    k = np.unravel_index(np.argmin(cost), cost.shape)
    X, Y = float(xs[k[1]]), float(ys[k[0]])
    for ref, (fp, ox, oy, _) in parts.items():
        L.commit(ref, X + ox, Y + oy)
    return []


def vrect_chain(L, side, refs=('D7', 'C7', 'C8', 'C41', 'C42'), slots=None):
    """the VRECT bulk capacitors and the VRECT TVS on the straight way from Q1's drain tab to U2's VBUS pins
    (2, 3), so that the 2 A path is short (layout review round 1, item 5)"""
    bad = []
    a = pad_xy(L.fps['Q1'], '2')
    b = pad_xy(L.fps['U2'], '2', '3')
    for i, ref in enumerate(refs):
        t = 0.3 + 0.4 * i / max(1, (slots or len(refs)) - 1)
        at = (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]))
        for rr in (2.0, 3.5, 5.0, 7.0, 10.0):
            if L.auto(ref, side, (at[0] - rr, at[1] - rr, at[0] + rr, at[1] + rr), anchor=at):
                break
        else:
            bad.append(ref)
    return bad


def ov_core(L, side):
    """the comparator input node at U1 pin 4 (INB, 400 mV through about 21 kohm): R13, R14 and R42 right there"""
    bad = []
    for ref, pins in (('R14', ('4',)), ('R13', ('4',)), ('R42', ('4',)), ('C40', ('5',)), ('R40', ('5',))):
        if not near(L, ref, 'U1', pins, side, d=1.2):
            bad.append(ref)
    return bad


def switch_core(L, side):
    """at Q1: the gate network, the VB capacitor C4 at the source, C9 at the drain; C6 at Q2's gate"""
    bad = []
    for ref, ic, pins in (('C9', 'Q1', ('2',)), ('C4', 'Q1', ('3',)), ('R7', 'Q1', ('1',)), ('D5', 'Q1', ('1',)),
                          ('R8', 'Q1', ('1',)), ('Q2', 'Q1', ('1',)), ('C6', 'Q2', ('1',))):
        if ic not in L.placed:
            continue
        if not near(L, ref, ic, pins, side, d=1.6, r=2.6):
            bad.append(ref)
    return bad


def _usbc_west(L, x_edge, yc):
    """USB-C receptacle with its opening on the west edge at x_edge, centred at yc"""
    xp = x_edge + 3.675 + 3.68
    for a, b in (((yc - 3.2), (yc + 3.2)), ((yc + 3.2), (yc - 3.2))):
        try:
            return L.put_pads('J5', 'F', {'A1': (xp, a), 'A12': (xp, b)})
        except AssertionError:
            fp = L.fps.pop('J5'); L.b.Remove(fp); R_GRAVE.append(fp)
    raise AssertionError('J5')


def place_compact(L):
    """compact: 21 x 63, 6 layers, parts on both sides. North: the XIAO (antenna end on the west edge) with the charger on B
    under it. Middle (y 21..43): the logic and 5 V output (USB-C on the west edge, boost, USB-C source controller).
    At 21 x 58 the middle did not hold its parts (6-layer run c6-1: Q4, U7 and test points went into the 100 V band,
    21 nets open). South (y 43..63): the 100 V part as one strip, so that no logic line has to cross it: coil terminals on the
    east edge, Cp/Cs on F, the bridge and the receive switch on B; the battery connector on F at the west."""
    W, H = L.cfg['size']
    failed = []
    hv = 43.0
    L.put('U6', 10.5, 10.5, 0, 'F')
    ys = (hv + 2.0, hv + 8.5, hv + 15.0)          # 6.5 mm apart: the header courtyards are 6.18 mm long
    for n, y in zip((1, 2, 3), ys):
        L.put_pads('J%d' % n, 'F', {'1': (19.4, y), '2': (19.4, y + 2.54)})
    _usbc_west(L, 0.0, 29.0)
    _bridge(L, (9.7, 14.3), tuple((y, y + 2.54) for y in ys))     # GND pads of Dn3/Dn4 0.85 mm from the terminals
    # the charger on B under the XIAO, as the dev board's cell mirrored: BAT to the west, VRECT to the east, L1
    # north. x = 13 keeps the cell's west end (C29) 5 mm off the antenna end
    L.put('U2', 13.0, 9.0, 180, 'B')              # on B at 180 degrees: the mirror image (x -> -x) of its F view
    # without C29: at the BAT bar's end it would sit in the BAT / SYS lane west of U2 (COMPACT_TRUNKS)
    failed += fixed_cell(L, 'U2', {k: v for k, v in CHARGER_CELL.items() if k != 'C29'}, 'B')
    reserve_cell_copper(L, 'U2')
    # the B copper of the trunks first (their vias and F copper later, after the boost has its place)
    reserve_trunks(L, [(n, [t for t in tr if t[0] == 'B.Cu'], []) for n, tr, _ in COMPACT_TRUNKS])
    # the bulk capacitors of PMID, SYS and BAT and the parts of U2's east pins at their pins, as on dev (run c2 had
    # PMID's C17 / C18 on F 13 mm away, with a 2 mm PMID loop round the XIAO)
    for ref, pins, d in (('C17', ('29',), 3.0), ('C18', ('29',), 3.0), ('C21', ('25',), 3.0), ('C27', ('22', '23'), 3.0),
                         ('C28', ('24',), 1.6), ('R19', ('20',), 1.6), ('R22', ('16',), 1.6), ('R23', ('16',), 2.6)):
        if not (near(L, ref, 'U2', pins, 'B', d=d, r=2.2) or near(L, ref, 'U2', pins, 'B', d=d + 1.5, r=3.5)):
            print('not near U2:', ref, flush=True)
    logic = (0, 21.0, W, hv)
    failed += L.auto_group(['C1', 'C2', 'C3', 'R1', 'R2', 'R3'], 'F', (8.0, hv, 17.6, H))
    failed += L.auto_group(['J4'], 'F', (0, hv, 8.5, H), rots=(0, 90, 180, 270))
    failed += boost_core(L, 'F', logic)
    if 'U4' in L.placed:
        reserve_cell_copper(L, 'U4')
    # Q1 where the VRECT trunk ends in its drain tab, then the trunks kept free of parts
    L.put('Q1', 13.75, 38.75, 0, 'B')
    reserve_q1(L)
    reserve_trunks(L, COMPACT_TRUNKS, skip_b=[(15.9, 36.85, 17.9, 40.65)])
    cu = [(x, y, w) for _, pts, w in USB_COPPER for x, y in pts]
    L.extra_box = {'U5': (min(x - w / 2 for x, _, w in cu) - 0.15, min(y - w / 2 for _, y, w in cu) - 0.15,
                          max(x + w / 2 for x, _, w in cu) + 0.15, max(y + w / 2 for _, y, w in cu) + 0.15)}
    # U5 south of the boost, between its +5V and the USB-C: run c4 put it at the east edge, 12 mm from J5, and
    # left VBUS_OUT, CC1, CC2 open (its cell copper is drawn at rotation 0)
    if L.auto('U5', 'F', (8.0, 34.0, 15.0, 42.0), rots=(0,), anchor=(11.0, 38.0)) or L.auto('U5', 'F', logic, rots=(0,)):
        reserve_cell_copper(L, 'U5')
    else:
        failed.append('U5')
    failed += L.auto_group(['R38', 'C37', 'R36', 'R37', 'C36'], 'F', logic)
    failed += L.auto_group(['U4', 'L2', 'C30', 'C32', 'C33', 'C34', 'C35', 'R34', 'Q5', 'R35'], 'F', logic)
    # the pull-ups of SDA, SCL and CHG_INT on F south of the XIAO: under it, on B, they sat on the east edge beside
    # the VRECT trunk and left SDA, SCL and CHG_INT open in every run of c9
    failed += L.auto_group(['R29', 'R30', 'R31'], 'F', (0, 20.5, W, 30.0))
    whole_b = (0, 0, W, H)
    failed += L.auto_group(['D4'], 'B', (2.0, hv - 1.0, 18.6, H))
    failed += switch_core(L, 'B')
    failed += L.auto_group(['Q1', 'C9', 'R7', 'D5', 'R8', 'Q2', 'R9', 'D6', 'C6', 'Q3', 'R10', 'R11', 'R12', 'R4', 'R5', 'R6', 'C5'],
                           'B', (0, 30.0, W, H))
    failed += vrect_chain(L, 'B')
    failed += L.auto_group(['L1', 'C20', 'C21', 'C22', 'C23', 'C24', 'C16', 'C17', 'C18', 'C26', 'C27', 'C13', 'C14', 'C15', 'C19', 'C25',
                            'C28', 'R18', 'R19', 'R20', 'R21', 'R22', 'R23', 'R24', 'R25', 'R26', 'R27', 'R28', 'R43',
                            'JP1', 'JP2', 'Q4', 'D8', 'U3'], 'B', (0, 0, W, 24.0))
    failed += L.auto_group(['C29'], 'B', (0, 0, W, H))
    failed += L.auto_group(['U1'], 'B', (0, 18.0, W, 36.0))
    failed += ov_core(L, 'B')
    # the snubber's C at its R, and the XIAO_BAT diode and capacitor at U7, before the rest fills the space: placed
    # by their nets alone (one end on GND) they went 10 mm and 21 mm away in run c11, and their nets stayed open
    failed += L.auto_group(['R15'], 'B', (0, 18.0, W, H))
    failed += L.auto_group(['U7'], 'B', whole_b)
    for ref, ic, pins in (('C11', 'R15', ('2',)), ('D9', 'U7', ('6',)), ('C39', 'U7', ('6',))):
        if not near(L, ref, ic, pins, 'B'):
            failed.append(ref)
    failed += L.auto_group(['C7', 'C8', 'C41', 'C42', 'D7', 'U1', 'R40', 'C40', 'R13', 'R14', 'R42', 'C10', 'R16', 'R17', 'C12'],
                           'B', (0, 18.0, W, H))
    failed += L.auto_group(['R39', 'R41', 'C38'], 'B', whole_b)
    # what did not fit goes to the other side
    retry, failed = failed, []
    for r in retry:
        if not (L.auto(r, 'F', (0, 21.0, W, H)) or L.auto(r, 'B', whole_b)):
            failed.append(r)
    # the test points of logic nets (QON, GAUGE_ALRT, SPARE_D10, BOOST_INACT) in the middle band on F, not in the
    # south-west probe field (from there they were 30 to 50 mm lines, open in runs c9, c10 and c6-3)
    for t in ('TP9', 'TP10', 'TP11', 'TP14'):
        if not (L.auto(t, 'F', (0, 20.5, W, hv)) or L.auto(t, 'B', whole_b)):
            failed.append(t)
    # VRECT's test point by its capacitors (in the probe field it was a 0.5 mm-class line across the board, open in c11)
    if not (L.auto('TP2', 'F', (0, 20.5, W, hv), anchor=(17.0, 30.0)) or L.auto('TP2', 'B', whole_b)):
        failed.append('TP2')
    tps = ['TP%d' % i for i in range(1, 15) if i not in (2, 9, 10, 11, 14)]
    for t in tps:
        if not (L.auto(t, 'B', whole_b) or L.auto(t, 'F', (0, 0, W, H))):
            failed.append(t)
    # outline, text
    L.edge([(0, 0), (W, 0), (W, H), (0, H)] + ANT_NOTCH, radius=L.cfg['corner'])
    return failed


def place_dev(L):
    """dev: 45 x 68, parts on F only. The XIAO sits on a 21 mm wide tab at the north-west (antenna end on the west
    edge, USB end on the tab's east edge; the cable plug lies over the notch east of the tab). Body below the tab
    (y 20..68) with M2 holes 5 mm in from its corners. Blocks by function: east = coil terminals, bridge; middle =
    receive switch with the VRECT capacitors on the way to the charger; west = charger and gauge; south = 5 V boost,
    USB-C output (south edge), battery. The comparator stays west of the bridge's AC nodes."""
    W, H = L.cfg['size']
    failed = []
    L.put('U6', 10.5, 10.5, 0, 'F')
    for i, (x, y) in enumerate(((5, 25), (W - 5, 25), (5, H - 5), (W - 5, H - 5)), 1):
        L.hole('H%d' % i, x, y)
    ys = (30.0, 36.5, 43.0)
    for n, y in zip((1, 2, 3), ys):
        L.put_pads('J%d' % n, 'F', {'1': (W - 1.8, y), '2': (W - 1.8, y + 2.54)})
    _bridge(L, (W - 18.6, W - 13.6), tuple((y, y + 2.54) for y in ys), side='F')
    L.put('J5', 14.0, H - 3.675, 0, 'F')
    L.put('U2', 13.5, 31.0, 0, 'F')            # its cell clear of H1 (west) and of Q1's drain copper (south-east)
    failed += fixed_cell(L, 'U2', CHARGER_CELL, 'F')
    reserve_cell_copper(L, 'U2')
    for ref, pins, d in (('C17', ('29',), 3.0), ('C21', ('25',), 3.0)):
        if not (near(L, ref, 'U2', pins, 'F', d=d, r=2.2) or near(L, ref, 'U2', pins, 'F', d=d + 1.5, r=3.5)):
            print('not near U2:', ref, flush=True)
    west = (0, 20.0, 20.0, 50.0)
    south = (0, 48.0, W, H)
    for n, y in zip((1, 2, 3), ys):        # Cp across the terminals, then Cs: one small loop per axis
        failed += L.auto_group(['C%d' % n, 'R%d' % n], 'F', (W - 9.8, y - 2.6, W - 3.2, y + 5.2))
    # VB at the bridge outputs (west ends of the diode rows, x = W - 18.6): the TVS there; C4 comes with Q1's source
    failed += L.auto_group(['D4'], 'F', (W - 25.0, 45.5, W - 9.0, 53.5), rots=(0, 90, 180, 270))
    # Q1 with its source pin row against the VB ends of the diode rows and its drain tab facing west, towards
    # the charger's VBUS pins
    L.put('Q1', W - 24.5, 38.0, 180, 'F')
    reserve_q1(L)
    failed += switch_core(L, 'F')
    failed += vrect_chain(L, 'F', refs=('D7', 'C7', 'C8', 'C41'), slots=5)
    # C42 beside the other VRECT bulk capacitors (review round 3: it sat 12 mm north-east of them)
    if not near(L, 'C42', 'C41', ('1',), 'F', d=1.5, r=1.5):
        print('not near C41: C42', flush=True)
    # the 100 V divider's two 1.5 M in a line north of the bridge's VB end (D11.1): VB straight up into R4, VB_DIV
    # (HVSIG, 0.5 mm from everything) a 1.4 mm link to R5; runs 17 to 19 placed them 7 to 8 mm apart, the link open
    xb = W - 18.6
    L.put_pads('R4', 'F', {'1': (xb, ys[0] - 1.9), '2': (xb, ys[0] - 3.55)})
    L.put_pads('R5', 'F', {'1': (xb, ys[0] - 4.86), '2': (xb, ys[0] - 6.51)})
    # the parts on U2's east and south-east pins (TS, ILIM_HIZ, BATP, PROG, SDRV) beside those pins, as on the EVM,
    # before the boost and the rest take the room: run 7 had them 10 mm west of U2, across the SYS and BAT copper
    for ref, pins, d in (('C27', ('22', '23'), 3.0), ('C28', ('24',), 1.6), ('R19', ('20',), 1.6), 
                         ('R22', ('16',), 1.6), ('R23', ('16',), 2.6), ('JP1', ('16',), 3.5)):
        if not near(L, ref, 'U2', pins, 'F', d=d, r=2.0):
            print('not near U2:', ref, flush=True)
    # the boost as close to the charger as the south allows: SYS carries 3 A from U2 to it (round 2 of the review)
    bad = boost_core(L, 'F', (0, 40.0, W, H), anchor=(13.0, 46.0))
    if bad:                                      # the cell is about 10 x 10 mm: anywhere in the body, near the south
        bad = boost_core(L, 'F', (0, 20.0, W, H), anchor=(W / 3, H - 8))
    failed += bad
    if 'U4' in L.placed:
        reserve_cell_copper(L, 'U4')
    # R9 (VB to the high-impedance EN_G node, 470 k) at Q2's gate, between it and the VB of D5 / R7 (review round 3:
    # it sat 22 mm away under the XIAO, with VB run round the board edge to it). After the boost, which keeps its
    # place at the SYS trunk's end. With it the monitor divider R11 / R12, so that only the divided EN_G_MON leaves
    for ref, ic, pins in (('R9', 'Q2', ('1',)), ('R11', 'Q2', ('1',)), ('R12', 'R11', ('2',))):
        if not near(L, ref, ic, pins, 'F', d=1.5, r=1.5):
            print('not near %s: %s' % (ic, ref), flush=True)
    failed += L.auto_group(['U1'], 'F', (10.0, 20.0, W - 21.0, 50.0))
    failed += ov_core(L, 'F')
    mid = (10.0, 20.0, W - 19.5, 52.0)
    # the gauge and the I2C pull-ups north-east, beside its BAT, +3V3 and ALRT test points (TP4, TP8, TP10): in the
    # west block they left its BAT and I2C lines no way out (runs 13 to 15)
    failed += L.auto_group(['U3', 'R30', 'R31'], 'F', (24.0, 20.5, 41.0, 28.5))
    # the 100 V divider's top resistor R4 and R5 side by side: VB_DIV (HVSIG, 0.5 mm from everything) stays a short
    # link (run 17 had them 8 mm apart, and the link found no way)
    failed += L.auto_group(['Q1', 'R7', 'D5', 'R8', 'C9'], 'F', mid)
    failed += L.auto_group(['R6', 'C5', 'D6', 'C6', 'Q3', 'R10',
                            'U1', 'R40', 'C40', 'R13', 'R14', 'R42', 'C10', 'R15', 'C11', 'R16', 'R17', 'C12'], 'F', mid)
    failed += L.auto_group(['L1', 'C20', 'C21', 'C22', 'C23', 'C24', 'C16', 'C17', 'C18', 'C26', 'C27', 'C13', 'C14', 'C15', 'C19', 'C25',
                            'C28', 'R18', 'R19', 'R20', 'R21', 'R22', 'R23', 'R24', 'R25', 'R26', 'R27', 'R28', 'R29', 'R43',
                            'JP1', 'JP2', 'Q4', 'D8', 'C29'], 'F', west)
    failed += L.auto_group(['U7', 'R39', 'R41', 'D9', 'C38', 'C39'], 'F', west)
    failed += L.auto_group(['J4'], 'F', (20.0, H - 9, W - 7, H), rots=(0, 180))
    cu = [(x, y, w) for _, pts, w in USB_COPPER for x, y in pts]
    L.extra_box = {'U5': (min(x - w / 2 for x, _, w in cu) - 0.15, min(y - w / 2 for _, y, w in cu) - 0.15,
                          max(x + w / 2 for x, _, w in cu) + 0.15, max(y + w / 2 for _, y, w in cu) + 0.15)}
    L.put('U5', 16.5, H - 11.25, 0, 'F')         # where the CC2 hand route (DEV_TRUNKS) expects it
    if 'U5' in L.placed:
        reserve_cell_copper(L, 'U5')
    failed += L.auto_group(['R38', 'C37', 'R36', 'R37', 'C36'], 'F', south)
    failed += L.auto_group(['U4', 'L2', 'C30', 'C32', 'C33', 'C34', 'C35', 'R34', 'Q5', 'R35'], 'F', south)
    body = (0, 20.0, W, H)
    # the test points are through-hole: none on the trunks of B and In2 (run 22 put TP5 on the BAT trunk)
    for net, tracks, vias in DEV_TRUNKS:
        for layer, pts, w in tracks:
            if layer != 'F.Cu':
                for (xa, ya), (xb_, yb) in zip(pts, pts[1:]):
                    L.occ['B'].append((min(xa, xb_) - w / 2, min(ya, yb) - w / 2, max(xa, xb_) + w / 2, max(ya, yb) + w / 2, net + ' trunk'))
    for t in ['TP%d' % i for i in range(1, 15)]:
        if not L.auto(t, 'F', body):
            failed.append(t)
    retry, failed = failed, []
    for r in retry:
        if not (L.auto(r, 'F', body, gap=0.2) or (r.startswith('TP') and (L.auto(r, 'B', body) or L.auto(r, 'F', body, gap=0.05)))):
            failed.append(r)
    L.edge([(0, 0), (21.0, 0), (21.0, 20.0), (W, 20.0), (W, H), (0, H)] + ANT_NOTCH, radius=L.cfg['corner'])
    return failed


# compact: the load copper drawn before routing, in board coordinates. Nothing passes under U2 (its escape vias), so
# the load nets go round it, in the 2.5 mm between the antenna keep-out (x < 5) and U2's west escapes: SYS on F
# (under the XIAO, where no part can sit), BAT on In3 below it. South of U2, BAT turns east on In3 and SYS follows
# west of it to L2 (the boost's 3 A input); BAT goes on to J4. VRECT on In3 along the east edge into Q1's drain
# tab. B carries only short stubs, so that its parts keep the room (run c3: a BAT lane on B pushed 23 parts to F).
COMPACT_TRUNKS = [
    ('BAT', [('B.Cu', [(7.5, 8.0), (7.5, 8.75)], 0.6),
             ('In3.Cu', [(6.6, 8.0), (6.6, 14.0), (11.6, 19.0), (11.6, 41.5), (7.6, 45.5), (6.25, 45.5)], 1.8)],
     [(7.5, 8.0, 0.6, 0.3), (7.5, 8.75, 0.6, 0.3)]),
    ('SYS', [('B.Cu', [(8.3, 6.45), (6.95, 6.45), (6.95, 5.75)], 0.6),
             ('F.Cu', [(9.33, 6.45), (6.1, 6.45)], 0.6),
             ('F.Cu', [(6.1, 5.75), (6.1, 16.3)], 1.8),
             ('In3.Cu', [(6.1, 16.3), (6.1, 19.0), (9.2, 22.1), (9.2, 25.3)], 1.8),
             ('In3.Cu', [(9.2, 25.3), (9.84, 25.94)], 0.9),
             # into L2's SYS pad from the north, so that VBUS_OUT can pass between L2 and J5
             ('F.Cu', [(9.84, 25.94), (9.84, 27.6)], 0.9)],
     [(9.33, 6.45), (6.95, 6.45), (6.95, 5.75), (5.75, 16.3), (6.45, 16.3), (6.1, 17.0), (9.84, 25.94), (9.84, 26.64)]),
    # VB from Q1's source pin (north end of its pin row) down its west side to the bridge's VB rail (D11.1), 0.7 mm
    # from the drain pin: the router left it open (run c6)
    ('VB', [('B.Cu', [(10.6, 36.45), (8.65, 36.45), (8.65, 43.95), (9.7, 45.0)], 0.6)], []),
    ('VRECT', [('B.Cu', [(18.6, 8.0), (19.3, 8.0)], 0.6),
               ('In3.Cu', [(19.3, 7.3), (19.3, 35.25), (17.4, 37.15), (16.2, 37.15)], 1.8)],
     # the drain tab's vias along its north end: U5 (F) lies over the rest of the tab
     [(19.3, 8.0), (19.3, 7.3), (17.6, 37.15), (16.9, 37.15), (16.2, 37.15)]),
]


def reserve_trunks(L, trunks, skip_b=()):
    """no part over the trunks' outer-layer copper (boxes along each segment) or their vias (both sides); vias inside
    a skip_b box (a pad on B they land in) are left out on B"""
    for net, tracks, vias in trunks:
        for layer, pts, w in tracks:
            if layer not in ('F.Cu', 'B.Cu'):
                continue
            side = layer[0]
            for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
                n = max(1, int(math.hypot(xb - xa, yb - ya) / 0.5))
                for i in range(n + 1):
                    x, y = xa + (xb - xa) * i / n, ya + (yb - ya) * i / n
                    L.occ[side].append((x - w / 2, y - w / 2, x + w / 2, y + w / 2, net + ' trunk'))
        for v in vias:
            x, y = v[0], v[1]
            inpad = any(a <= x <= c and b <= y <= d for a, b, c, d in skip_b)
            for sd in (('F',) if inpad else ('F', 'B')):
                L.occ[sd].append((x - 0.3, y - 0.3, x + 0.3, y + 0.3, net + ' via'))


def place(variant, L):
    return {'compact': place_compact, 'dev': place_dev}[variant](L)


# dev: the SYS trunk from the charger (U2.25 and its capacitors C25/C20) to the boost inductor L2 and C22, drawn
# before routing on B.Cu (no parts on that side) at 2.5 mm, north and west of U2's escape vias, with via columns at both ends: about 30 mm of outer
# copper, near 6 mOhm. Board coordinates; they follow the dev placement (U2 at 13.5, 31; L2 at 8.78, 50.59).
DEV_TRUNKS = [
    # ACX: R1 straight to the bridge on B (run 23's router went 25 mm round by In2, 15 mOhm)
    ('ACX', [('B.Cu', [(38.0, 29.2875), (30.8, 29.2875)], 1.0)], [(38.0, 29.2875), (30.8, 29.2875)]),   # via on the bar's north edge: 0.5 mm from SYS on In2
    ('SYS', [('B.Cu', [(19.35, 27.6), (7.5, 27.6), (7.5, 45.8), (6.4, 46.9), (6.4, 52.5)], 2.5),
             ('F.Cu', [(15.7, 26.9), (15.7, 28.45)], 0.6),
             ('F.Cu', [(18.2, 28.45), (19.35, 28.45)], 0.6),
             ('F.Cu', [(19.3, 27.7), (19.3, 28.45)], 0.6),
             ('F.Cu', [(6.4, 48.0), (6.4, 52.5)], 0.8),
             ('F.Cu', [(5.0, 49.2), (6.4, 49.2)], 1.0),
             ('F.Cu', [(6.4, 50.6), (7.59, 50.6)], 1.0)],
     [(15.7, 26.9), (15.7, 27.75), (19.3, 27.7), (19.4, 28.7),
      (6.4, 48.0), (6.4, 48.9), (6.4, 49.8), (6.4, 50.7), (6.4, 51.6), (6.4, 52.5)]),
    # BAT from the charger's BAT bar (two vias between C26 and C29) to the battery connector J4.1 on B.Cu: east under
    # U2's BAT capacitors, south between the VB copper of Q1 / TP1 and the rectifier column (0.5 mm from both), then
    # 2 mm down to J4. About 35 mm of outer copper.
    ('BAT', [('B.Cu', [(20.2, 30.65), (26.4, 30.65)], 2.2),
             ('B.Cu', [(26.65, 30.65), (26.65, 40.4), (24.7, 42.35)], 1.6),
             ('B.Cu', [(24.7, 42.35), (24.7, 57.0), (22.5, 59.2)], 2.0),
             ('B.Cu', [(22.5, 59.2), (22.5, 61.25)], 1.2),
             ('B.Cu', [(19.13, 30.0), (20.2, 30.0)], 0.6)],
     [(19.13, 30.0), (19.95, 30.0)]),
    # VRECT from the two vias under U2's west pins (cell vias, inside U2's escape area where the router lays no
    # load copper) into Q1's drain area on In2 and B
    # BTST2 from its cell via under U2 to C14 (south of U2, inside the escape area): on B round the TS and SDA vias
    # (a 0.45 mm via at C14.1's north edge: Q1's drain copper on In2 / B begins 0.4 mm further south)
    ('BTST2', [('B.Cu', [(14.5, 31.75), (15.6, 31.75), (16.1, 32.25), (16.1, 34.05), (15.75, 34.4)], 0.15),
               ('F.Cu', [(15.75, 34.4), (15.56, 34.59)], 0.15)], [(15.75, 34.4, 0.45, 0.2)]),
    # the gauge's BAT pins (U3 at 28.75, 26.75) down through a via to TP4.1 on In2, past the gauge's GND vias
    ('BAT', [('F.Cu', [(28.75, 27.74), (28.75, 28.55)], 0.25),
             ('In2.Cu', [(28.75, 28.55), (28.75, 27.65), (30.9, 27.65)], 0.25)], [(28.75, 28.55, 0.45, 0.2)]),
    # CC2 from U5.11 (U5 at 16.5, 56.75) east to a via, under U5 on B, up beside J5's A8 to B5: the router found
    # no way between the VBUS_OUT copper and the CC1 / USB data lines (runs 19, 20)
    ('CC2', [('F.Cu', [(17.45, 56.0), (18.3, 56.0)], 0.15),
             ('B.Cu', [(18.3, 56.0), (17.2, 56.0), (15.2, 58.0), (15.2, 59.4)], 0.15),
             ('F.Cu', [(15.2, 59.4), (15.75, 59.95), (15.75, 60.2)], 0.15)], [(18.3, 56.0, 0.45, 0.2), (15.2, 59.4, 0.45, 0.2)]),
    ('VRECT', [('B.Cu', [(12.1, 33.8), (12.1, 34.6), (13.6, 36.1)], 0.8),
               ('In2.Cu', [(12.1, 33.8), (12.1, 34.6), (13.6, 36.1)], 0.8)], []),
]
