#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
dest=$PWD/out
tmp=$(mktemp -d)
cp timing.sv mac.v "$tmp"
cd "$tmp"
yosys -q -p 'read_verilog mac.v; synth -top mac; check -assert; write_verilog -noattr -noexpr gates.v'
for kind in rtl gates; do
  if [ "$kind" = rtl ]; then files=mac.v; else files="gates.v /usr/share/yosys/simcells.v"; fi
  iverilog -g2012 -s timing -o test timing.sv $files
  vvp test > trace
  echo 'cycle,ns,reset,a,b,actual,expected' > "$kind.csv"
  grep '^[0-9]*,' trace >> "$kind.csv"
  test "$(wc -l < "$kind.csv")" = 2049
done
cmp rtl.csv gates.csv
cp gates.csv "$dest/signal_check.csv"
cp signals.vcd "$dest/signals.vcd"
echo 'RTL and generic gates agree on 2048 cycles'
