`timescale 1ns/1ps
module identity_stream_tb;
 logic clk=0,reset=0,omega_start=0,start=0,valid_in=0,last_in=0;
 logic [1:0] mode;
 logic [10:0] index;
 logic [7:0] byte_in;
 wire [7:0] data,byte_out;
 wire valid,busy,valid_out,done,fault,omega_busy,omega_done,consistent;
 logic [7:0] q[0:1316],e[0:1317],seed[0:42];
 logic [15:0] mp,expected_p[0:26];
 logic [1:0] mk,expected_k[0:26];
 logic [31:0] expected_mark[0:26];
 wire [31:0] mark_result;
 wire mark_valid;
 g_mark mark_dut(mp,mk,mark_result,mark_valid);
 g_identity rom(mode,index,data,valid);
 g_omega_full full(clk,reset,omega_start,omega_busy,omega_done,consistent);
 g_decode_stream stream(clk,reset,start,valid_in,last_in,byte_in,busy,valid_out,done,fault,byte_out);
 always #5 clk=~clk;
 task tick; @(negedge clk); endtask
 task begin_stream; begin start=1;tick();start=0;end endtask
 task sendbyte(input logic [7:0] b,input logic last);begin byte_in=b;last_in=last;valid_in=1;tick();valid_in=0;end endtask
 initial begin
  $readmemh("quine.hex",q);$readmemh("self.hex",e);$readmemh("seed.hex",seed);
  $readmemh("mark-p.hex",expected_p);$readmemh("mark-k.hex",expected_k);$readmemh("mark-result.hex",expected_mark);
  tick();reset=1;tick();reset=0;tick();
  for(integer i=0;i<27;i=i+1) begin mp=expected_p[i];mk=expected_k[i];#1;if(!mark_valid||mark_result!==expected_mark[i]) $fatal(1,"mark %0d",i);end
  mp=1;mk=1;#1;if(mark_valid) $fatal(1,"invalid mark p");
  mp=2;mk=3;#1;if(mark_valid) $fatal(1,"invalid mark k");
  mode=0;for(integer i=0;i<1317;i=i+1) begin index=i;#1;if(!valid||data!==q[i]) $fatal(1,"quine %0d",i);end
  index=1317;#1;if(valid) $fatal(1,"quine end");
  mode=1;for(integer i=0;i<1318;i=i+1) begin index=i;#1;if(!valid||data!==e[i]) $fatal(1,"self %0d",i);end
  index=1318;#1;if(valid) $fatal(1,"self end");
  mode=2;for(integer i=0;i<43;i=i+1) begin index=i;#1;if(!valid||data!==seed[i]) $fatal(1,"seed %0d",i);end
  index=43;#1;if(valid) $fatal(1,"seed end");
  tick();omega_start=1;tick();omega_start=0;
  repeat(1320) tick();
  if(omega_busy||!omega_done||!consistent) $fatal(1,"omega");
  begin_stream();sendbyte(e[0],0);if(valid_out||done||fault) $fatal(1,"prefix");
  for(integer i=1;i<1318;i=i+1) begin
    sendbyte(e[i],i==1317);
    if(!valid_out||byte_out!==q[i-1]||fault||done!==(i==1317)) $fatal(1,"decode %0d",i);
  end
  begin_stream();sendbyte(8'h00,1);if(!fault||!done||valid_out) $fatal(1,"invalid sentinel");
  begin_stream();sendbyte(8'h01,1);if(fault||!done||valid_out) $fatal(1,"empty payload");
  begin_stream();sendbyte(8'h01,0);
  for(integer i=0;i<1317;i=i+1) sendbyte(8'h41,0);
  sendbyte(8'h42,1);if(!fault||!done||valid_out) $fatal(1,"oversize accepted");
  $display("ST08A IDENTITY STREAM: 1317 bytes quine, 1318 self, 43 seed, full omega, 1317 decode and 3 edge cases; 27 mark pairs and 2 invalid");$finish;
 end
endmodule
