// Digital candidate only. No external GPIO, clocks, actuators or programming commands.
module g_ulx3s_lab #(parameter integer DB_BITS=18)(
 input logic clk_25mhz, btn_reset, btn_shift, btn_commit, btn_capture, sw_data,
 output logic led_serial, led_ready, led_reject, led_reset
);
 logic [3:0] raw_btn, sync1=0, sync2=0, stable=0, prior=0;
 logic [DB_BITS-1:0] wait_count[0:3];
 logic data1=0,data2=0;
 logic [3:0] por=0;
 logic [8:0] frame_count=0;
 logic rejected=0;
 logic [3:0] rise;
 logic reset,shift,commit,capture,serial_out;
 integer i;
 assign raw_btn={btn_reset,btn_capture,btn_commit,btn_shift};
 initial begin
   for(integer j=0;j<4;j=j+1) wait_count[j]=0;
 end
 always_ff @(posedge clk_25mhz) begin
   if(!(&por)) por<=por+1'b1;
   sync1<=raw_btn; sync2<=sync1;
   data1<=sw_data; data2<=data1;
   prior<=stable;
   for(i=0;i<4;i=i+1) begin
     if(sync2[i]==stable[i]) wait_count[i]<=0;
     else if(&wait_count[i]) begin stable[i]<=sync2[i]; wait_count[i]<=0; end
     else wait_count[i]<=wait_count[i]+1'b1;
   end
 end
 assign rise=stable & ~prior;
 assign reset=!(&por) || stable[3];
 assign shift=!reset && stable==4'b0001 && rise[0] && frame_count<385;
 assign commit=!reset && stable==4'b0010 && rise[1] && frame_count==384;
 assign capture=!reset && stable==4'b0100 && rise[2];
 always_ff @(posedge clk_25mhz) begin
   if(reset) begin frame_count<=0; rejected<=0; end
   else begin
     if(capture || commit) frame_count<=0;
     else if(shift) frame_count<=frame_count+1'b1;
     if((rise!=0 && stable!=1 && stable!=2 && stable!=4) ||
        (rise[1] && frame_count!=384) || (shift && frame_count==384))
        rejected<=1;
   end
 end
 g_serial core(.clk(clk_25mhz),.reset(reset),.shift(shift),.commit(commit),
   .capture(capture),.serial_in(data2),.serial_out(serial_out));
 assign led_serial=reset ? 1'b0 : serial_out;
 assign led_ready=!reset && frame_count==384;
 assign led_reject=rejected;
 assign led_reset=reset;
endmodule
