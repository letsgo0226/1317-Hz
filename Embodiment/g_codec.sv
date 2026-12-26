module g_codec #(parameter N=8)(input logic [N-1:0] data, input logic [N:0] encoded_in, output logic [N:0] encoded, output logic [N-1:0] decoded, output logic valid, omega);
assign encoded={1'b1,data};
assign decoded=encoded_in[N-1:0];
assign valid=encoded_in[N];
assign omega=valid && decoded==data;
endmodule
module g_mark(input logic [15:0] p,input logic [1:0] k,output logic [31:0] result,output logic valid);
always_comb begin
valid=p>1 && k<3;
case(k)
0: result={16'b0,p};
1: result=32'(p)*32'(p);
2: result=1;
default: result=0;
endcase
end
endmodule
