# Benchmark protocol

Record model revision and quantization, engine build, CUDA runtime and driver, OS, context capacity, actual prompt and output token counts, KV format, batching, speculative settings, vision, sampling and memory residency.

Use fixed sanitized prompts and compare cold prefill separately from cached requests. Suggested workloads: 38,080 + 256 and 114,688 + 1,024 tokens, with actual counts recorded. Report prefill and decode throughput, time to first token, total latency, peak VRAM/RAM, acceptance rate and load time. Repeat where practical; report variation and failures. Test tool calling and vision separately from throughput. Do not equate configured context capacity with actual prompt length.

Keep raw sanitized logs alongside results. Mark retrospective observations, estimates and external measurements explicitly.
