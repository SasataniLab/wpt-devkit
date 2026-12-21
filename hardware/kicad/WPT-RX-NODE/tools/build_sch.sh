#!/bin/sh
# Symbols, footprint, schematic -> ERC -> netlist, PDF and PNG pages. Run inside hardware/kicad/WPT-RX-NODE.
set -e
python3 tools/make_symbols.py
python3 tools/make_footprint_xiao.py
python3 tools/make_footprint_rwl.py
python3 tools/gen_sch.py
kicad-cli sch erc --severity-all --exit-code-violations -o out/erc.rpt WPT-RX-NODE.kicad_sch
kicad-cli sch export netlist -o out/WPT-RX-NODE.net WPT-RX-NODE.kicad_sch
kicad-cli sch export pdf -o out/WPT-RX-NODE_schematic.pdf WPT-RX-NODE.kicad_sch
img=../../../docs/rx-node/img
mkdir -p "$img"
pdftoppm -png -r 100 out/WPT-RX-NODE_schematic.pdf "$img/schematic"
python3 tools/crop_blocks.py out/WPT-RX-NODE_schematic.pdf "$img"
python3 tools/pin_tables.py
