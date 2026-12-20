`timescale 1ns/1ps
module timing;
  reg clk=0, reset=1;
  reg [7:0] a=0,b=0;
  wire [23:0] acc;
  reg [23:0] expected=0;
  integer i,wraps=0;
  time changed=0,edge_t=0;
  mac dut(clk,reset,a,b,acc);
  always #5 clk=~clk;
  always @(a,b,reset) begin
    if($time>0 && $time-edge_t<1) $fatal(1,"stimulus hold violation");
    changed=$time;
  end
  always @(posedge clk) begin
    if($time-changed<2) $fatal(1,"stimulus setup violation");
    edge_t=$time;
  end
  initial begin
    $dumpfile("signals.vcd"); $dumpvars(1,timing);
    #6;
    if(acc!==0) $fatal(1,"reset");
    for(i=0;i<2048;i=i+1) begin
      @(negedge clk);
      reset=(i==511 || i==1023);
      a=i<300?255:(i*17+1); b=i<300?255:(i*93+3);
      if(reset) expected=0;
      else begin
        if(expected+32'd1*a*b>16777215) wraps=wraps+1;
        expected=expected+32'd1*a*b;
      end
      @(posedge clk); #1;
      if($isunknown(acc)||acc!==expected) $fatal(1,"unknown or mismatch at %d",i);
      $display("%0d,%0d,%0d,%0d,%0d,%0d,%0d",i,$time,reset,a,b,acc,expected);
    end
    if(!wraps) $fatal(1,"overflow not covered");
    $finish;
  end
endmodule
