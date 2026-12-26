# ST06H candidate reproducibility and bitstream transform

ST06F run 51977261967 succeeded. Downloaded archive SHA-256:
0900e49f30a7b5e5d0ef614392cde79b63561c6c3d9dde767dd13a5c200b24d7.
Three file-specific checksums verified independently. The input and unpacked configuration text have differing lengths (302850 and 218695 lines); both declare LFE5U-45F. Nonempty reverse parse is not equality. The earlier artifact was unconstrained and explicitly NOT for programming.

ST06G run 51978017477 succeeded at commit 694502fd7339457ff309d802d91f2cc7cf9244db. Actual simulation prints ST06G BOARD GUARD: PASS. Candidate route uses all ten constrained onboard ports; post-route timing 28.28 MHz PASS at 25.00 MHz (pre-route estimate 20.14 MHz FAIL, retained as intermediate evidence). 16,788 TRELLIS_COMB/43,848, 5,280 TRELLIS_FF/43,848, 10/245 I/O, 1 DSP, 0 block RAM. Package is CABGA381 / 45k / speed 6. No hardware present. Yosys 0.52-2, nextpnr-ecp5 0.9-3, iverilog 12.0-3 per apt installation logs.

The following workflow repeats constrained synthesis and placement, checks exact device metadata, packs, unpacks, repacks and unpacks again. It requires byte-identical second decoded configuration (or fails without hiding the raw SHA). If the original packed and repacked binaries differ, the workflow reports that difference separately; semantic fidelity is not promoted to arbitrary physical correctness. No artifact upload, paid service or physical programming command. Full digital bitstream preservation requires a separately verified free storage route; exact recipe and SHA remain reproducible evidence. No unreviewed deployment.

ST07 preliminary generic synthesis statistics are NOT ASIC place-and-route: a specific free PDK/liberty, tech LEF, process/design rules, verified OpenROAD flow, clocks, timing and physical checks must be resolved before ASIC physical validation.
