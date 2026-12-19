# Muse Glimmer 1.5 30B — llama.cpp Windows

Model: INT4 Q4_K GGUF. Windows CUDA 12.4 distribution, llama.cpp b13494, 32K configured context, CPU/GPU split. Earlier tests yielded live generation snapshots of about 3.43 tok/s and 4.19 tok/s with speculative decoding. These were not finalized completed measurements; the experiment was stopped because interactive latency was excessive for this workstation.

A draft-model memory fitting warning appeared: `dflash requires ctx_other to be set` and fitting proceeded without measuring the extra model. This warning alone does not establish whether the final request used the intended speculation settings. Actual offload allocation, acceptance and final timing were not retained.

The model is not a primary setup. A complete command, final timings and memory allocations would be required before making a controlled speculative-speedup claim.
