module run_tb;
logic clk=0; always #5 clk=~clk;
logic reset,start,load_tape,load_rule;
logic [7:0] addr,initial_head,head;
logic [15:0] tape_in,initial_q,steps,rule_q,rule_symbol,next_q,next_symbol,q,tape_out;
logic signed [1:0] move;
logic busy,halted,fault;
g_run dut(.*);
initial begin
reset=1; start=0; load_tape=0; load_rule=0; addr=0; tape_in=0; initial_q=0; initial_head=0; steps=3;
rule_q=0; rule_symbol=0; next_q=0; next_symbol=1; move=1;
@(negedge clk); reset=0; load_rule=1;
@(negedge clk); load_rule=0; start=1;
@(negedge clk); start=0;
wait(!busy); @(negedge clk);
if(q!=0 || head!=3 || halted || fault) $fatal(1,"state");
for(integer i=0;i<4;i=i+1) begin addr=i; #1; if(tape_out!=(i<3?1:0)) $fatal(1,"tape"); end
$display("Three-step tape transition passed"); $finish;
end
initial begin #1000; $fatal(1,"timeout"); end
endmodule
