`timescale 1ns/1ps
module board_tb;
logic clk=0,reset=0,shift=0,commit=0,capture=0,data=0;
wire serial_out,ready,reject,reset_led;
g_ulx3s_lab #(.DB_BITS(2)) dut(clk,reset,shift,commit,capture,data,serial_out,ready,reject,reset_led);
always #5 clk=~clk;
task cycles(input integer n); repeat(n) @(negedge clk); endtask
task push(input integer b);
begin
case(b) 0:shift=1;1:commit=1;2:capture=1;3:reset=1;endcase
cycles(10);
case(b) 0:shift=0;1:commit=0;2:capture=0;3:reset=0;endcase
cycles(10);
end endtask
initial begin
cycles(30);
if(reset_led || ready || reject) $fatal(1,"power-on");
push(1); if(!reject || dut.core.execute) $fatal(1,"short commit");
push(3); if(reject || ready) $fatal(1,"reset");
shift=1;cycles(1);shift=0;cycles(10);
if(dut.frame_count!=0) $fatal(1,"bounce");
for(integer i=0;i<384;i=i+1) push(0);
if(!ready || reject) $fatal(1,"frame ready");
push(1); if(ready || reject || dut.frame_count!=0) $fatal(1,"commit");
push(2); if(dut.frame_count!=0) $fatal(1,"capture");
push(1); if(!reject) $fatal(1,"repeat commit");
push(3);
shift=1;commit=1;cycles(10);shift=0;commit=0;cycles(10);
if(!reject || dut.frame_count!=0) $fatal(1,"overlap");
push(3);
for(integer i=0;i<385;i=i+1) push(0);
if(ready || !reject || dut.frame_count!=385) $fatal(1,"overlong");
push(1);if(dut.frame_count!=385) $fatal(1,"overlong commit");
$display("ST06G BOARD GUARD: PASS");
$finish;
end
endmodule
