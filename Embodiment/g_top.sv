module g_top(input logic clk,reset,start,load_tape,load_rule,
input logic [2:0] command,input logic [10:0] index,
input logic [7:0] data_in, input logic [8:0] encoded_in,
input logic [15:0] p,input logic [1:0] k,
input logic [7:0] addr,initial_head,
input logic [15:0] tape_in,initial_q,steps,rule_q,rule_symbol,next_q,next_symbol,
input logic signed [1:0] move,
output logic [31:0] result,output logic valid,busy,halted,fault,
output logic [15:0] q,tape_out,output logic [7:0] head);
logic [7:0] identity_data,decoded;
logic identity_valid,codec_valid,omega,mark_valid;
logic [8:0] encoded;
logic [31:0] mark_result;
logic [1:0] mode;
assign mode=command==4 ? 2 : command[1:0];
g_identity id(mode,index,identity_data,identity_valid);
g_codec codec(data_in,encoded_in,encoded,decoded,codec_valid,omega);
g_mark mark(p,k,mark_result,mark_valid);
g_run runner(clk,reset,start && command==6,load_tape && command==6,load_rule && command==6,addr,tape_in,initial_q,steps,initial_head,rule_q,rule_symbol,next_q,next_symbol,move,q,head,tape_out,busy,halted,fault);
always_comb begin
result=0; valid=0;
case(command)
0,1,4: begin result={24'b0,identity_data}; valid=identity_valid; end
2: begin result={24'b0,decoded}; valid=codec_valid; end
3: begin result={31'b0,omega}; valid=1; end
5: begin result=mark_result; valid=mark_valid; end
6: begin result={16'b0,tape_out}; valid=!busy && !fault; end
default: begin result=0; valid=0; end
endcase
end
endmodule
