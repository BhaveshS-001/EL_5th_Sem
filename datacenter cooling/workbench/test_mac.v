module test;
  reg clk=0,reset=1;
  reg [7:0] a=0,b=0;
  wire [23:0] acc;
  integer i;
  reg [23:0] expected=0;
  mac dut(clk,reset,a,b,acc);
  always #5 clk=~clk;
  initial begin
    $display("cycle,a,b,acc");
    for(i=0;i<1024;i=i+1) begin
      @(negedge clk);
      reset=0; a=i*13; b=i*79+11;
      expected=expected+a*b;
      @(posedge clk); #1;
      if(acc!==expected) $fatal(1,"MAC mismatch");
      $display("%0d,%0d,%0d,%0d",i,a,b,acc);
    end
    $finish;
  end
endmodule
