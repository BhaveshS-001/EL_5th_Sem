#!/bin/bash
set -eu
cd "$(dirname "$0")"
root=$PWD
d=${PLATFORM:-/opt/twin}
cd "$(mktemp -d)"
cp "$root"/{mac.v,chip.tcl} .
cp "$d"/NangateOpenCellLibrary.{lib,tech.lef,macro.lef} .
yosys -q -p 'read_verilog mac.v; synth -top mac -noabc; dfflibmap -liberty NangateOpenCellLibrary.lib; abc -liberty NangateOpenCellLibrary.lib; clean; write_verilog -noattr -noexpr net.v'
export LD_LIBRARY_PATH=$d/lib:$d/usr/lib/x86_64-linux-gnu:$d/opt/or-tools/lib
"$d/usr/bin/openroad" -no_init -exit chip.tcl > chip.log 2>&1 || { tail -22 chip.log; exit 1; }
tail -16 chip.log
head -8 cells.rpt
cp cells.rpt "$root/out/cells.rpt"
cp positions.csv "$root/out/positions.csv"
cp voltage.rpt "$root/out/voltage.rpt"
head -3 voltage.rpt
grep -E 'violations|drop|voltage' chip.log | tail -8
cp mac.def "$root/out/mac.def"
cp setup.rpt hold.rpt "$root/out/"
grep -E 'violations|IR drop|slack' chip.log > "$root/out/routing.rpt"
grep 'slack' setup.rpt hold.rpt
