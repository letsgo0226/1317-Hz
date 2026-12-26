// Byte-stream portion of finite decode; host checks hex syntax and UTF-8 text semantics.
module g_decode_stream #(parameter integer MAX_PAYLOAD=1317)(
 input logic clk,reset,start,valid_in,last_in,
 input logic [7:0] byte_in,
 output logic busy,valid_out,done,fault,
 output logic [7:0] byte_out
);
 logic seen_sentinel;
 integer count;
 always_ff @(posedge clk) begin
   if(reset) begin busy<=0;valid_out<=0;done<=0;fault<=0;seen_sentinel<=0;count<=0;byte_out<=0;end
   else begin
     valid_out<=0;done<=0;
     if(start && busy) begin busy<=0;fault<=1;done<=1;end
     else if(start) begin busy<=1;fault<=0;seen_sentinel<=0;count<=0;end
     else if(busy && valid_in) begin
       if(!seen_sentinel) begin
         if(byte_in!=1) begin busy<=0;fault<=1;done<=1;end
         else begin seen_sentinel<=1;if(last_in)begin busy<=0;done<=1;end end
       end else if(count>=MAX_PAYLOAD) begin busy<=0;fault<=1;done<=1;end
       else begin
         byte_out<=byte_in;valid_out<=1;count<=count+1;
         if(last_in) begin busy<=0;done<=1;end
       end
     end
   end
 end
endmodule
