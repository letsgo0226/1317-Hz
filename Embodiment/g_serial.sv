module g_serial(input logic clk,reset,shift,commit,capture,serial_in,output logic serial_out);
logic [383:0] rx,cmd;
logic execute;
logic [127:0] tx;
logic [31:0] result;
logic valid,busy,halted,fault;
logic [15:0] q,tape_out;
logic [7:0] head;
assign serial_out=tx[127];
always_ff @(posedge clk) begin
if(reset) begin rx<=0; cmd<=0; tx<=0; execute<=0; end
else begin
if(shift) begin rx<={rx[382:0],serial_in}; tx<={tx[126:0],1'b0}; end
execute<=commit;
if(commit) cmd<=rx;
if(capture) tx<={52'b0,result,valid,busy,halted,fault,q,tape_out,head};
end
end
g_top core(.clk(clk),.reset(reset),.start(execute && cmd[3]),.load_tape(execute && cmd[4]),.load_rule(execute && cmd[5]),
.command(cmd[2:0]),.index(cmd[16:6]),.data_in(cmd[24:17]),.encoded_in(cmd[33:25]),
.p(cmd[49:34]),.k(cmd[51:50]),.addr(cmd[59:52]),.initial_head(cmd[67:60]),
.tape_in(cmd[83:68]),.initial_q(cmd[99:84]),.steps(cmd[115:100]),.rule_q(cmd[131:116]),.rule_symbol(cmd[147:132]),.next_q(cmd[163:148]),.next_symbol(cmd[179:164]),.move(cmd[181:180]),
.result(result),.valid(valid),.busy(busy),.halted(halted),.fault(fault),.q(q),.tape_out(tape_out),.head(head));
endmodule
