#!/bin/sh
# Fabrication outputs of the finished boards (run inside hardware/kicad/WPT-RX-NODE), nothing is ordered:
#   fab/<v>/gerber/  Gerbers of every copper layer, mask, paste, silk and the edge, with the Excellon drill files
#                    (PTH and NPTH apart) and a drill map
#   fab/<v>/<v>-pos.csv   pick and place, both sides, mm (KiCad's origin, so y is negative); only the parts the
#                         BOM fits (no DNP parts, no coil-wire pads J1-J3)
#   fab/<v>/<v>-bom.csv   the BOM (copied from out/bom_<v>.csv), with the LCSC numbers of tools/lcsc.py
#   fab/<v>/<v>-jlc-bom.csv, <v>-jlc-cpl.csv   the same in JLCPCB's assembly format, only the parts JLCPCB places
#   fab/<v>/gerber_check.txt and fab/<v>/check/*.png   the Gerbers read back and compared with the board
#                         (tools/gerber_check.py)
set -e
for v in ${*:-compact dev}; do
    b=boards/$v/WPT-RX-NODE-$v.kicad_pcb
    d=fab/$v
    rm -rf "$d"; mkdir -p "$d/gerber"
    n=$(python3 -c "import pcbnew; print(pcbnew.LoadBoard('$b').GetCopperLayerCount())" 2>/dev/null)
    cu=F.Cu; i=1; while [ $i -le $((n - 2)) ]; do cu=$cu,In$i.Cu; i=$((i + 1)); done; cu=$cu,B.Cu
    kicad-cli pcb export gerbers --check-zones --subtract-soldermask \
        -l $cu,F.Mask,B.Mask,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts -o "$d/gerber/" "$b"
    kicad-cli pcb export drill --format excellon --excellon-separate-th --generate-map --map-format gerberx2 \
        --excellon-units mm -o "$d/gerber/" "$b"
    kicad-cli pcb export pos --format csv --units mm --side both --exclude-dnp -o "$d/$v-pos.csv" "$b"
    cp out/bom_$v.csv "$d/$v-bom.csv"
    python3 - "$d/$v-pos.csv" "$d/$v-bom.csv" <<'PY'
import csv, sys
fit = set()
for r in csv.DictReader(open(sys.argv[2])):
    if r['Fitted'] == 'yes':
        fit |= set(r['References'].split())
rows = list(csv.reader(open(sys.argv[1])))
w = csv.writer(open(sys.argv[1], 'w', newline=''))
w.writerow(rows[0])
for r in rows[1:]:
    if r[0] in fit:
        w.writerow(r)
# JLCPCB assembly files: only the parts that have an LCSC number (not the XIAO, not the test points)
lc, comment, fp = {}, {}, {}
for r in csv.DictReader(open(sys.argv[2])):
    if r['Fitted'] == 'yes' and r['LCSC']:
        for ref in r['References'].split():
            lc[ref], comment[ref], fp[ref] = r['LCSC'], r['Value'], r['Footprint'].split(':')[-1]
base = sys.argv[1][:-len('-pos.csv')]
groups = {}
for ref in lc:
    groups.setdefault((comment[ref], fp[ref], lc[ref]), []).append(ref)
with open(base + '-jlc-bom.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['Comment', 'Designator', 'Footprint', 'LCSC Part #'])
    import re
    nat = lambda r: (re.match(r'[A-Z]+', r).group(0), int(re.search(r'\d+', r).group(0)))
    for (c, foot, n), refs in sorted(groups.items(), key=lambda kv: min(nat(r) for r in kv[1])):
        w.writerow([c, ','.join(sorted(refs, key=nat)), foot, n])
with open(base + '-jlc-cpl.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['Designator', 'Mid X', 'Mid Y', 'Layer', 'Rotation'])
    for r in rows[1:]:
        if r[0] in lc:
            w.writerow([r[0], r[3] + 'mm', r[4] + 'mm', 'Top' if r[6] == 'top' else 'Bottom', r[5]])
PY
    mkdir -p "$d/check"
    python3 -u tools/gerber_check.py $v "$d/check" 2>/dev/null > "$d/gerber_check.txt"
done
