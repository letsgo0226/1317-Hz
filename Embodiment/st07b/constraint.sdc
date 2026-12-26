# Synchronous lab protocol assumptions only. Physical package, pads and IO standards not designed.
create_clock -name clk -period 40.0 [get_ports clk]
set_input_delay -clock clk 2.0 [get_ports {reset shift commit capture serial_in}]
set_output_delay -clock clk 2.0 [get_ports serial_out]
