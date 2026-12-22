#!/bin/sh
# Pictures and DRC reports of the finished boards. Run inside hardware/kicad/WPT-RX-NODE after make_board.py.
#   docs/rx-node/img/<v>_placement.png, <v>_F/In1/.../B.png (copper per layer), <v>_top/bottom.png (3D render)
#   out/drc_<v>.rpt and out/drc_<v>.json (DRC with schematic parity, all severities)
set -e
img=../../../docs/rx-node/img
mkdir -p "$img" out
for v in ${*:-compact dev}; do
    b=boards/$v/WPT-RX-NODE-$v.kicad_pcb
    python3 tools/board_images.py "$b" "$img" "$v" --render
    kicad-cli pcb drc --schematic-parity --severity-all --format report -o out/drc_$v.rpt "$b" || true
    kicad-cli pcb drc --schematic-parity --severity-all --format json -o out/drc_$v.json "$b" || true
done
