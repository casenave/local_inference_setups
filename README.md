# Local inference setups

Reproducible local LLM inference experiments on one consumer workstation: **NVIDIA RTX 3080 (10 GB VRAM) · AMD Ryzen 9 3900X (12 cores / 24 threads) · 64 GB RAM · Windows / WSL2 Debian**.

Focus: long-context inference (64–128K), CPU/GPU hybrid execution, speculative decoding, quantization, vision and agentic coding. These are measurements from this machine, not model-quality rankings or vendor claims.

## Throughput overview

![Observed generation throughput, separated by evidence quality](charts/overview.svg)

The chart includes a mixture of workload sizes and settings. The earlier **~99 tok/s** Qwen4 result is a retrospective WSL2 Strata MTP observation, a different workload from the native Windows standard benchmark. Exact numeric rows were transcribed from terminal output; approximate or unfinished observations remain separate.

| Current finding | Observation |
|---|---|
| Qwen4 35B A3B, Strata MTP | Historical best ~99 tok/s, 62.7% draft acceptance; native Windows IQ4_XS: up to 96.7 tok/s median decode and 4556 tok/s median prefill |
| Mistral 5 Nano, NInfer | 14.90–18.53 tok/s across recorded tests; 128K capacity and prefix reuse demonstrated |
| Mistral 5 Nano, experimental Strata | Up to 30.89 tok/s at 32K prompt / 128K capacity; 1,020.51 tok/s prefill at a different chunk size |
| Muse Glimmer 1.5 30B, llama.cpp | Live snapshots ~3.43 baseline / ~4.19 speculative; no completed timing |

[All benchmark results](benchmarks/results.md) · [Measurement CSV](benchmarks/data/measurements.csv) · [Configurations](benchmarks/data/configs.json) · [Earlier observations](benchmarks/historical.md)

## December 21 runtime update

Operator terminal output confirms Strata 0.2.37, Control 0.1.89 and Qwen4 engine 0.1.89 (Windows CUDA 13 package). NemoChonk engine unchanged. Repeat the 256K MTP campaign with the existing UD-IQ4_XS weights before testing DFlash2. New throughput measurements are pending; all existing figures remain historical. See [reproduction commands](setups/strata/windows.md#december-21-engine-update).

## Native Windows Qwen4 benchmarks

[Four-run comparison and individual performance repeats](benchmarks/strata-windows-2026-12-19.md): IQ4_XS is substantially faster than Q4_K_XL. MTP and DFlash2 are close on SSD, with MTP ahead at 16K decode. These runs are reported separately from the historical chart dataset.

## Qwen4 at 256K configured capacity

[256K campaign results](benchmarks/strata-256k-2026-12-19.md): 14 completed requests, up to 245,721 actual prompt tokens plus 1,024 generated. At that length cold prefill was 3,437.5 tok/s, cold decode 87.9 tok/s and warm decode 89.3 tok/s. Exact replay reduced wall time from 83.387 to 11.678 s. Single repeats; the 258K target has no completed record. The 256K preset is a tested long-context option, not proof of quality at that length.

## OpenCode V2 and serving follow-up

[December 20 follow-up](benchmarks/strata-opencode-2026-12-20.md): one short-prompt API request reached 103.7 tok/s over 8192 generated tokens, with 71.25% draft acceptance. OpenCode v2.6.6 accepts the array-shaped xhigh variant configuration; actual reasoning-effort semantics remain unverified. Separate concurrency observations favor a single inference slot for individual latency. These ad hoc tests are not included in the standardized charts.

## Tuning Mistral 5 Nano on Strata

![Strata Nano prefill and generation speed versus chunk size](charts/strata-chunk-tradeoff.svg)

At the same 32,768-token prompt and 128K configured context, chunk 512 gave the best recorded decode rate (30.89 tok/s), while chunk 2048 gave the best recorded prefill rate (1,020.51 tok/s), with zero permanently resident routed experts. Each setting has one repeat; Windows VRAM availability also affects placement. A decode-oriented setup is not necessarily the fastest for a long *uncached* prompt.

![Strata Nano prefill and generation speed across actual prompt lengths](charts/strata-long-context.svg)

The experimental CLI reached 112K actual prompt tokens with a 128K capacity. In the tested implementation its stdin/stdout protocol reset sequence state for every generation request, and the OpenAI-compatible HTTP and persistent-prefix path was not available. These throughput results do not establish agentic serving readiness.

## Long-context NInfer prefix cache

![NInfer server processing times showing prefix reuse](charts/ninfer-prefix-cache.svg)

Repeating the 101,973-token request reduced the newly evaluated prompt from 44,373 to **1** token. Wall time fell from 210.986 s to 15.038 s; the bars show server processing time, not wall time. The preceding request was already partially cached, so this is not a cold vs. warm benchmark.

## Reproduce the setups

- [Reference hardware](hardware/rtx3080-10gb.md)
- [Strata / Qwen4 native Windows](setups/strata/windows.md) — UD-IQ4_XS versus UD-Q4_K_XL, four completed runs; IQ4_XS preferred
- [Strata / experimental Mistral 5 Nano](setups/strata/nano-experimental.md)
- [NInfer / Mistral 5 Nano](setups/ninfer/mistral5-nano.md)
- [llama.cpp / Muse Glimmer](setups/llama.cpp/glimmer.md)

## Pending evaluation

[Official Strata Nano release](setups/strata/nano-official.md) is available; initial local Compact observations (~27 tok/s) are not yet standardized benchmarks. Long-context allocation, vision and sampling fixes remain to be validated; Ultra is a planned comparison. [Agentic coding protocol](docs/agentic-benchmark-protocol.md) defines the next quality comparison.

## Add a benchmark

1. Record the exact configuration, versions and workload, then sanitize the terminal output.
2. Append rows to [measurements.csv](benchmarks/data/measurements.csv) and new configurations to [configs.json](benchmarks/data/configs.json). Record approximations in [historical.csv](benchmarks/data/historical.csv), not in the measured-log dataset.
3. Run the dependency-free Python reporting script and commit the data plus generated outputs:

   ```bash
   python scripts/render_benchmarks.py
   python scripts/render_benchmarks.py --check
   ```

GitHub Actions checks data integrity and whether chart/report files match the committed source data. The overview includes new measurements automatically; dedicated experimental plots focus on known runs. See the [benchmark protocol](docs/benchmark-protocol.md), [data format](benchmarks/README.md), and [initial evidence notes](benchmarks/evidence/2026-12-18.md).

Never publish credentials, private prompts, network details or weights. No model files are hosted here.
