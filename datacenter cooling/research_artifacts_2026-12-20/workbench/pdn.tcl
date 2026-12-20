# Source after loading a powered, placed OpenROAD design and its timing constraints.
set net $::env(POWER_NET)
check_power_grid -net $net
analyze_power_grid -net $net -voltage_file voltages.csv -enable_em -em_outfile currents.csv
report_power
set block [ord::get_db_block]
set die [$block getDieArea]
set fp [open placement.tsv w]
puts $fp "instance\tx\ty"
foreach inst [$block getInsts] {
    if {![$inst isPlaced]} {continue}
    lassign [$inst getLocation] x y
    puts $fp "[$inst getName]\t[expr {double($x-[$die xMin])/[$die dx]}]\t[expr {double($y-[$die yMin])/[$die dy]}]"
}
close $fp
