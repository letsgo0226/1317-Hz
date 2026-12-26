# Educational Nangate45 model, not a foundry-qualified production PDK.
export DESIGN_NAME = g_serial
export DESIGN_NICKNAME = g_serial
export PLATFORM = nangate45
export VERILOG_FILES = /input/g_serial.sv /input/g_top.sv /input/g_identity.sv /input/g_codec.sv /input/g_run.sv
export SDC_FILE = /input/constraint.sdc
export CORE_UTILIZATION = 40
export PLACE_DENSITY_LB_ADDON = 0.10
export GPL_PLACE_IOS = 1
export SYNTH_REPEATABLE_BUILD = 1
export NUM_CORES = 2
