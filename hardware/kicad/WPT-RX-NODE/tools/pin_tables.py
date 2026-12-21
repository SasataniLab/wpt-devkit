#!/usr/bin/env python3
"""Pin tables of the integrated circuits, modules, Q1 and the USB-C receptacle from out/pin_nets.csv, written into
docs/rx-node/parts.md between the markers <!-- pin tables --> and <!-- /pin tables --> (run inside
hardware/kicad/WPT-RX-NODE after gen_sch.py)."""
import csv
import re
import sys

sys.path.insert(0, 'tools')
DOC = '../../../docs/rx-node/parts.md'
rows = list(csv.DictReader(open('out/pin_nets.csv', encoding='utf-8')))
values = {}
for line in open('WPT-RX-NODE.kicad_sch', encoding='utf-8').read().split('\n\t(symbol\n')[1:]:
    ref = re.search(r'\(property "Reference" "([^"]+)"', line)
    val = re.search(r'\(property "Value" "([^"]+)"', line)
    if ref and val:
        values[ref.group(1)] = val.group(1)
want = [r for r in sorted({x['ref'] for x in rows}) if r.startswith('U') or r in ('Q1', 'J5')]
want.sort(key=lambda r: (r[0], int(r[1:])))
out = ['<!-- pin tables -->', '']
for ref in want:
    out += ['#### %s %s' % (ref, values.get(ref, '')), '', '| pin | name | net |', '|---|---|---|']
    pins = [x for x in rows if x['ref'] == ref]
    pins.sort(key=lambda x: (len(x['pin']), x['pin']))
    for x in pins:
        out.append('| %s | %s | %s |' % (x['pin'], x['pin_name'].replace('~{', '/').replace('}', ''), 'not connected' if x['net'] == 'NC' else x['net']))
    out.append('')
out.append('<!-- /pin tables -->')
doc = open(DOC, encoding='utf-8').read()
doc = re.sub(r'<!-- pin tables -->.*<!-- /pin tables -->', lambda m: '\n'.join(out), doc, flags=re.S)
open(DOC, 'w', encoding='utf-8').write(doc)
print('pin tables of', ', '.join(want))
