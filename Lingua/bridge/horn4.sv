// Four-bit finite rule transition; no network, authority or physical IO.
module horn4(input logic clk, reset, load, apply_rule, allowed,
 input logic [3:0] initial_facts, premises, conclusion,
 output logic [3:0] facts);
 always_ff @(posedge clk) begin
   if (reset) facts <= 4'b0;
   else if (allowed && load) facts <= initial_facts;
   else if (allowed && apply_rule && premises != 0 &&
            (conclusion == 1 || conclusion == 2 || conclusion == 4 || conclusion == 8) &&
            ((facts & premises) == premises)) facts <= facts | conclusion;
 end
endmodule
