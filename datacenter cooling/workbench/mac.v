module mac(input clk, input reset, input [7:0] a,b, output reg [23:0] acc);
  always @(posedge clk)
    if (reset) acc <= 0;
    else acc <= acc + a*b;
endmodule
