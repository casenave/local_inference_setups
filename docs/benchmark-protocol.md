# Benchmark protocol

Record model revision and quantization, engine build, CUDA runtime and driver, OS, context capacity, actual prompt and output token counts, KV format, batching, speculative settings, vision, sampling and memory residency.

Use fixed sanitized prompts and compare cold prefill separately from cached requests. Suggested workloads: 38,080 + 256 and 114,688 + 1,024 tokens, with actual counts recorded. Report prefill and decode throughput, time to first token, total latency, peak VRAM/RAM, acceptance rate and load time. Repeat where practical; report variation and failures. Test tool calling and vision separately from throughput. Do not equate configured context capacity with actual prompt length.

Keep raw sanitized logs alongside results. Mark retrospective observations, estimates and external measurements explicitly.

## Minimal comparison plan

For the upcoming native Windows Qwen4 comparison:

- Keep model family, context capacity (131,072), KV int8, concurrency 1, MTP, vision CPU and prompt workload fixed. Vary quantization (UD-IQ4_XS versus UD-Q4_K_XL).
- Start one server at a time; capture actual runtime/build/config and model load duration.
- Compare identical prompts and completion budgets; record *actual* prompt, cached, evaluated, output and reasoning tokens. A requested generation budget is not the generated count.
- Test cold prefill and full-prefix replay separately. Restart or explicitly clear state when a cold comparison is required; confirm cached count rather than assuming reset.
- Aim for three repeats per important case if time allows; keep individual runs and summarize median/range, not just the fastest.
- Check peak dedicated and shared GPU memory, system RAM availability and disk read throughput/page faults while generating. The two models are currently planned for different drives; isolate storage effects or explicitly record them as a confounder.
- Report MTP accepted/drafted counts and request timing. Users care about end-to-end latency and useful answer/tool tokens, not only raw decode rate.
- Separately test tool calls, output validity, vision and reasoning behavior using harmless fixed tasks. Throughput does not measure correctness or agent efficiency.

## Reporting workflow

Use [the data format](../benchmarks/README.md). Archive sanitized evidence; append results without rounding engine-reported numeric fields. Then regenerate and check:

```bash
python scripts/render_benchmarks.py
python scripts/render_benchmarks.py --check
```

A green report check validates format and reproducibility of the generated files, not hardware correctness or experimental reproducibility.
