// Finite semantic candidate. This is not a replacement of the historical core.
// Signed logical tape -128..127, 16 rules, 16-bit state/symbol, <=100000 steps.
module g_run_strict(
 input logic clk,reset,start,load_tape,load_rule,
 input logic [7:0] addr, input logic [15:0] tape_in,initial_q,
 input logic signed [8:0] initial_head,
 input logic [16:0] steps,
 input logic [15:0] rule_q,rule_symbol,next_q,next_symbol,
 input logic signed [1:0] move,
 output logic [15:0] q, output logic signed [8:0] head,
 output logic [15:0] tape_out, output logic tape_present,
 output logic busy,halted,fault,output logic [16:0] executed
);
 logic [15:0] tape[0:255],rq[0:15],rs[0:15],nq[0:15],ns[0:15];
 logic signed [1:0] mv[0:15];
 logic [255:0] present;
 logic [15:0] enabled;
 logic [16:0] remaining;
 logic [7:0] tape_index;
 logic [15:0] symbol;
 integer hit;
 logic duplicate;
 assign tape_index=head[7:0]^8'h80;
 assign symbol=present[tape_index] ? tape[tape_index] : 0;
 assign tape_out=present[addr]?tape[addr]:0;
 assign tape_present=present[addr];
 always_comb begin
   hit=-1;duplicate=0;
   for(integer i=0;i<16;i=i+1) begin
     if(enabled[i] && rq[i]==q && rs[i]==symbol) hit=i;
     if(enabled[i] && rq[i]==rule_q && rs[i]==rule_symbol) duplicate=1;
   end
 end
 always_ff @(posedge clk) begin
   if(reset) begin
     q<=0;head<=0;busy<=0;halted<=0;fault<=0;enabled<=0;present<=0;
     remaining<=0;executed<=0;
   end else if(fault) begin busy<=0; end
   else if(busy) begin
     if(start || load_tape || load_rule) begin fault<=1;busy<=0;halted<=0;end
     else if(hit<0) begin busy<=0;halted<=1;end
     else if(remaining==0) begin busy<=0;halted<=0;end
     else if(mv[hit]==-2 || (head==-9'sd128 && mv[hit]==-1) ||
                           (head==9'sd127 && mv[hit]==1)) begin fault<=1;busy<=0;halted<=0;end
     else begin
       q<=nq[hit];tape[tape_index]<=ns[hit];present[tape_index]<=1;
       head<=head+{{7{mv[hit][1]}},mv[hit]};
       remaining<=remaining-1'b1;executed<=executed+1'b1;
     end
   end else begin
     if((start && (load_tape || load_rule)) || (load_tape && load_rule)) begin fault<=1;halted<=0;end
     else if(load_tape) begin tape[addr]<=tape_in;present[addr]<=1;end
     else if(load_rule) begin
       if(addr>=16 || duplicate || enabled[addr[3:0]] || move==-2) begin fault<=1;halted<=0;end
       else begin rq[addr[3:0]]<=rule_q;rs[addr[3:0]]<=rule_symbol;
         nq[addr[3:0]]<=next_q;ns[addr[3:0]]<=next_symbol;mv[addr[3:0]]<=move;enabled[addr[3:0]]<=1;end
     end else if(start) begin
       if(initial_head < -9'sd128 || initial_head > 9'sd127 || steps>17'd100000)
         begin fault<=1;halted<=0;end
       else begin q<=initial_q;head<=initial_head;remaining<=steps;executed<=0;busy<=1;halted<=0;end
     end
   end
 end
endmodule
