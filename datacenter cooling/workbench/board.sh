#!/bin/bash
set -eu
cd "$(dirname "$0")"
python3 board.py
kicad-cli pcb drc carrier.kicad_pcb --severity-error --exit-code-violations -o out/board_drc.rpt || { head -28 out/board_drc.rpt; exit 1; }
kicad-cli pcb export pdf -l F.Cu,F.Silkscreen,Edge.Cuts --black-and-white -o out/board.pdf carrier.kicad_pcb
kicad-cli pcb render -w 1200 -h 1200 -o out/carrier.png carrier.kicad_pcb
