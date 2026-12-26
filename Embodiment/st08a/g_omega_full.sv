// Verify complete finite ROM sentinel + payload relation, not a universal Quine theorem.
module g_omega_full(input logic clk,reset,start, output logic busy,done,consistent);
 logic [10:0] index;
 logic [7:0] source_byte,encoded_byte,sentinel;
 logic source_valid,encoded_valid,sentinel_valid;
 g_identity source_rom(2'd0,index,source_byte,source_valid);
 g_identity encoded_rom(2'd1,index+11'd1,encoded_byte,encoded_valid);
 g_identity sentinel_rom(2'd1,11'd0,sentinel,sentinel_valid);
 always_ff @(posedge clk) begin
   if(reset) begin busy<=0;done<=0;consistent<=0;index<=0;end
   else if(!busy && start) begin
     busy<=1;done<=0;index<=0;consistent<=sentinel_valid && sentinel==8'd1;
   end else if(busy) begin
     consistent<=consistent && source_valid && encoded_valid && source_byte==encoded_byte;
     if(index==1316) begin busy<=0;done<=1;end
     else index<=index+1'b1;
   end
 end
endmodule
