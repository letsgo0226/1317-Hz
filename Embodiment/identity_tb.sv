module identity_tb;
logic [1:0] mode;
logic [10:0] index;
logic [7:0] data;
logic valid;
g_identity dut(.*);
integer f;
initial begin
for(integer m=0;m<3;m=m+1) begin
mode=m;
case(m)
0:f=$fopen("quine.bin","wb");
1:f=$fopen("self.bin","wb");
2:f=$fopen("seed.bin","wb");
endcase
for(integer i=0;i<2048;i=i+1) begin index=i; #1; if(valid) $fwrite(f,"%c",data); end
$fclose(f);
end
$finish;
end
endmodule
