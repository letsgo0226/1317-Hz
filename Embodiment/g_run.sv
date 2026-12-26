module g_run(input logic clk, reset, start, load_tape, load_rule,
input logic [7:0] addr, input logic [15:0] tape_in, initial_q, steps,
input logic [7:0] initial_head,
input logic [15:0] rule_q, rule_symbol, next_q, next_symbol,
input logic signed [1:0] move,
output logic [15:0] q, output logic [7:0] head,
output logic [15:0] tape_out, output logic busy, halted, fault);
logic [15:0] tape[0:255], rq[0:15], rs[0:15], nq[0:15], ns[0:15];
logic signed [1:0] mv[0:15];
logic [15:0] enabled, remaining;
integer hit;
always_comb begin
hit=-1;
for(integer i=15;i>=0;i=i-1)
if(enabled[i] && rq[i]==q && rs[i]==tape[head]) hit=i;
tape_out=tape[addr];
end
always_ff @(posedge clk) begin
if(reset) begin
q<=0; head<=0; busy<=0; halted<=0; fault<=0; enabled<=0; remaining<=0;
for(integer i=0;i<256;i=i+1) tape[i]<=0;
end else if(!busy) begin
if(load_tape) tape[addr]<=tape_in;
if(load_rule && addr<16) begin
rq[addr[3:0]]<=rule_q; rs[addr[3:0]]<=rule_symbol;
nq[addr[3:0]]<=next_q; ns[addr[3:0]]<=next_symbol; mv[addr[3:0]]<=move; enabled[addr[3:0]]<=1;
end
if(start) begin q<=initial_q; head<=initial_head; remaining<=steps; busy<=1; halted<=0; fault<=0; end
end else begin
if(hit<0) begin busy<=0; halted<=1; end
else if(remaining==0) busy<=0;
else if(mv[hit]==-2 || (head==0 && mv[hit]==-1) || (head==255 && mv[hit]==1)) begin busy<=0; fault<=1; end
else begin q<=nq[hit]; tape[head]<=ns[hit]; head<=head+{{6{mv[hit][1]}},mv[hit]}; remaining<=remaining-1; end
end
end
endmodule
