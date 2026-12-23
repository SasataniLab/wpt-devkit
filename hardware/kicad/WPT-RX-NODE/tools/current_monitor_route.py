#!/usr/bin/env python3
"""SDA and SCL from U8 (tools/current_monitor.py) to the I2C bus, compact board, in place.

Run inside hardware/kicad/WPT-RX-NODE after tools/current_monitor.py:
    python3 tools/current_monitor_route.py

Freerouting (passes up to 60, with and without its optimizer, VBUS_OUT pour open to vias) routed SCL but never SDA
on the full board, so both are laid by tools/grid_route.py, SDA first:
  SDA  from the SDA copper by U6 along F, down the east edge on In2 (x 20.34), to U8 pin 7 on F
       (about 69 mm, 2 vias). The only path that crosses no power pour; the west edge holds one track only.
  SCL  from the SCL via by U2 (12.4, 12.3) down the west edge on In2 (x 0.4) to U8 pin 6 on F (about 54 mm, 1 via).
Both run on In2 between the In1 GND plane and In3, at 0.5 mm from every HV copper item (the .kicad_dru rule).
"""
import sys

sys.path.insert(0, 'tools')
import pcbnew  # noqa: E402
import grid_route as G  # noqa: E402

path = 'boards/compact/WPT-RX-NODE-compact.kicad_pcb'
b = pcbnew.LoadBoard(path)
u8 = b.FindFootprintByReference('U8')
assert not any(t.GetNetname() in ('/SDA', '/SCL') and t.GetY() > 50e6 for t in b.GetTracks()), 'already routed'
pin = lambda n: tuple(x / 1e6 for x in (u8.FindPadByNumber(n).GetPosition().x, u8.FindPadByNumber(n).GetPosition().y))
for net, start, n in (('/SDA', (14.093, 23.958), '7'), ('/SCL', (12.4, 12.3), '6')):
    out, vias = G.route(b, net, start, pin(n), soft=('BAT_pour',))
    for ly, poly in out:
        print(net, ly, poly)
    print(net, 'vias', vias)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(path, b)
