module codec_tb;
logic [7:0] data,decoded;
logic [8:0] encoded_in,encoded;
logic valid,omega;
logic [15:0] p;
logic [1:0] k;
logic [31:0] result;
logic mark_valid;
g_codec c(.*);
g_mark m(p,k,result,mark_valid);
initial begin
for(integer i=0;i<256;i=i+1) begin
data=i; encoded_in=256+i; #1;
if(!valid || !omega || decoded!==data || encoded!==encoded_in) $fatal(1,"codec");
encoded_in=i; #1; if(valid || omega) $fatal(1,"sentinel");
end
for(integer j=2;j<65536;j=j+1) begin
p=j; k=0; #1; if(!mark_valid || result!==32'(j)) $fatal(1,"mark0");
k=1; #1; if(!mark_valid || result!==32'(j)*32'(j)) $fatal(1,"mark1");
k=2; #1; if(!mark_valid || result!==32'd1) $fatal(1,"mark2");
end
$display("256 codec cases and 196602 mark cases passed"); $finish;
end
endmodule
