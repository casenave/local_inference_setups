# Local inference setups

Reproducible local LLM inference experiments on a consumer workstation: RTX 3080 (10 GB VRAM), Ryzen 9 3900X (12 cores / 24 threads), 64 GB RAM, Windows and WSL2 Debian.

Focus: long-context inference (64–128K), CPU/GPU hybrid execution, quantization, speculative decoding, vision and agentic coding.

## Historical observations

These are preliminary, rounded observations from previous local experiments, not controlled cross-engine comparisons. Exact logs and versions are not yet archived.

| Model | Engine | Prefill (tok/s) | Decode (tok/s) |
|---|---|---:|---:|
| Qwen4 35B A3B IQ4_NL | NInfer | ~3,600–4,100 | ~55–97 |
| Qwen4 35B A3B UD-IQ4_XS | Strata, MTP | ~3,700 | ~99 |
| Inkling 2 Mini | NInfer | ~1,900–2,000 | ~60–79 |
| Mistral 5 Nano MXFP4 | NInfer | ~230–270 | ~15–17 |
| Glimmer Muse 1.5 30B | llama.cpp | — | ~3.43 baseline / ~4.19 speculative |

See [historical notes](benchmarks/historical.md), [benchmark protocol](docs/benchmark-protocol.md) and [Windows Strata setup](setups/strata/windows.md).

New measurements should include raw logs (sanitized), exact versions, context and generated token counts. Never publish credentials, private prompts or personal network details.
