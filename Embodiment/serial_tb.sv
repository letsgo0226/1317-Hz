module serial_tb;
logic clk=0; always #5 clk=~clk;
logic reset=1,shift=0,commit=0,capture=0,serial_in=0,serial_out;
g_serial dut(.*);
task send(input logic [383:0] frame);
for(integer i=383;i>=0;i=i-1) begin
@(negedge clk); shift=1; serial_in=frame[i];
end
@(negedge clk); shift=0; commit=1;
@(negedge clk); commit=0;
repeat(3) @(negedge clk);
endtask
task readback(output logic [127:0] frame);
capture=1;
@(negedge clk); capture=0;
for(integer i=127;i>=0;i=i-1) begin
frame[i]=serial_out; shift=1; serial_in=0;
@(negedge clk);
end
shift=0;
endtask
logic [383:0] cmd;
logic [127:0] reply;
initial begin
@(negedge clk); reset=0;
cmd=0; send(cmd); readback(reply);
if(reply[75:44]!==32'd101 || !reply[43]) $fatal(1,"quine");
cmd=0; cmd[2:0]=1; send(cmd); readback(reply);
if(reply[75:44]!==32'd1 || !reply[43]) $fatal(1,"self");
cmd=0; cmd[2:0]=4; send(cmd); readback(reply);
if(reply[75:44]!==32'd67 || !reply[43]) $fatal(1,"seed");
cmd=0; cmd[2:0]=5; cmd[49:34]=17; cmd[51:50]=1; send(cmd); readback(reply);
if(reply[75:44]!==32'd289 || !reply[43]) $fatal(1,"mark");
cmd=0; cmd[2:0]=2; cmd[33:25]=9'h1ab; send(cmd); readback(reply);
if(reply[75:44]!==32'hab || !reply[43]) $fatal(1,"decode");
cmd[2:0]=3; cmd[24:17]=8'hab; send(cmd); readback(reply);
if(reply[75:44]!==32'd1 || !reply[43]) $fatal(1,"omega");
$display("Six serial command smoke tests passed"); $finish;
end
initial begin #100000; $fatal(1,"timeout"); end
endmodule
