"""delete the unlocked tracks/vias that DRC flags (clearance/shorting/crossing/width), then dangling copper of their nets"""
import json, subprocess, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pcbnew, pcbroute as R
p = sys.argv[1]
subprocess.run(['kicad-cli', 'pcb', 'drc', '--format', 'json', '-o', p + '.k.json', p], capture_output=True)
d = json.load(open(p + '.k.json'))
bad = set()
for v in d['violations']:
    if v['type'] in ('clearance', 'shorting_items', 'tracks_crossing', 'track_width', 'hole_clearance', 'items_not_allowed', 'copper_edge_clearance'):
        for i in v['items']:
            bad.add(i['uuid'])
b = pcbnew.LoadBoard(p)
nets = set(); n = 0
for t in list(b.GetTracks()):
    if t.m_Uuid.AsString() in bad and not t.IsLocked():
        nets.add(t.GetNetname()); b.Delete(t); n += 1
R.remove_dangling(b, nets=list(nets - {'GND'}))
pcbnew.SaveBoard(p, b)
print('deleted', n, sorted(nets))
