read_lef NangateOpenCellLibrary.tech.lef
read_lef NangateOpenCellLibrary.macro.lef
read_liberty NangateOpenCellLibrary.lib
read_verilog net.v
link_design mac
create_clock -period 10 [get_ports clk]
initialize_floorplan -utilization 40 -aspect_ratio 1 -core_space 5 -site FreePDK45_38x28_10R_NP_162NW_34O
make_tracks
add_global_connection -net VDD -pin_pattern {^VDD$} -power
add_global_connection -net VSS -pin_pattern {^VSS$} -ground
global_connect
set_voltage_domain -name CORE -power VDD -ground VSS
define_pdn_grid -name grid -voltage_domains CORE
add_pdn_stripe -grid grid -layer metal1 -width 0.17 -pitch 2.8 -offset 0 -followpins
add_pdn_stripe -grid grid -layer metal4 -width 0.48 -pitch 10 -offset 2
add_pdn_stripe -grid grid -layer metal7 -width 1.4 -pitch 15 -offset 2
add_pdn_connect -grid grid -layers {metal1 metal4}
add_pdn_connect -grid grid -layers {metal4 metal7}
pdngen
place_pins -hor_layers metal3 -ver_layers metal2
global_placement -density 0.65
detailed_placement
check_placement
set_power_activity -input -activity 0.2 -duty 0.5
set_routing_layers -signal metal2-metal10
global_route
detailed_route -output_drc drc.rpt -droute_end_iter 20
write_def mac.def
set_pdnsim_net_voltage -net VDD -voltage 1.1
analyze_power_grid -net VDD -voltage_file voltage.rpt
report_power
report_power -instances [get_cells *] > cells.rpt
set block [ord::get_db_block]
set die [$block getCoreArea]
set fp [open positions.csv w]
puts $fp "instance,x,y"
foreach inst [$block getInsts] {
    lassign [$inst getLocation] x y
    puts $fp "[$inst getName],[expr {double($x-[$die xMin])/[$die dx]}],[expr {double($y-[$die yMin])/[$die dy]}]"
}
close $fp
# Interface assumptions in ns and fF for the single typical corner.
set_input_delay -clock clk -max 1.0 [get_ports {a[*] b[*] reset}]
set_input_delay -clock clk -min 0.2 [get_ports {a[*] b[*] reset}]
set_output_delay -clock clk -max 1.0 [all_outputs]
set_output_delay -clock clk -min -0.02 [all_outputs]
set_load 5 [all_outputs]
set_wire_rc -layer metal3
estimate_parasitics -global_routing
report_checks -path_delay max -digits 5 > setup.rpt
report_checks -path_delay min -digits 5 > hold.rpt
report_worst_slack -max
report_worst_slack -min
