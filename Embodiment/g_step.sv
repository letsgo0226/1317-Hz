module g_step(input logic [15:0] q, symbol, rule_q, rule_symbol, next_q, next_symbol,
 input logic signed [15:0] head, input logic signed [1:0] move,
 output logic [15:0] q_out, symbol_out, output logic signed [15:0] head_out,
 output logic matched, overflow);
 always_comb begin
 matched=(q==rule_q && symbol==rule_symbol);
 overflow=matched && ((move==1 && head==32767)||(move==-1 && head==-32768)||(move==-2));
 q_out=q; symbol_out=symbol; head_out=head;
 if(matched && !overflow) begin q_out=next_q; symbol_out=next_symbol; head_out=head+{{14{move[1]}},move}; end
 end
endmodule
