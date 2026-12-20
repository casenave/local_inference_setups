# Historical observations

Retrospective notes, approximate values; raw logs not yet archived.

- Qwen4 35B A3B, NInfer IQ4_NL: 38,080 prompt tokens + 256 generated, ~3.6–4.1k prefill and ~55–97 decode tok/s; 114,688 + 1,024: ~3.7–3.8k prefill and ~64–78 decode.
- Qwen4 35B A3B, Strata UD-IQ4_XS: optimized MTP run, ~99 decode tok/s, 62.7% acceptance, ~3.7k prefill; 38,080 + 256. Earlier acceptance ~28.6%, decode ~65.5 tok/s. CUDA 12.6 was observed faster than 13.4 in prior tests; controlled rerun pending.
- Inkling 2 Mini, NInfer: 128K configured context, ~60–79 decode and ~1.9–2.0k prefill, ~9.7 GB VRAM. Multiple quantizations tested; per-run mapping pending.
- Mistral 5 Nano 95B A7B MXFP4, native NInfer: ~15–17 decode and ~230–270 prefill, 128K configured context. Vision and MTP encountered VRAM limitations. Exact-prefix cache reuse observed; not comparable to cold prefill.
- Experimental Strata Mistral 5 Nano: chunk 512 ~422–450 prefill and ~28–31 decode; chunk 2048 ~1,000 prefill and ~23 decode. Experimental CLI lacked persistent HTTP serving and prefix reuse in tested setup.
- Glimmer Muse 1.5 30B, llama.cpp, 32K configured context: ~3.43 decode baseline, ~4.19 with speculative decoding. Not retained as primary setup.

## Subsequent experiments

The Windows comparison is complete: see [four-run comparison](strata-windows-2026-12-19.md) and [256K campaign](strata-256k-2026-12-19.md). Historical raw logs and per-variant mappings remain unavailable; do not reconstruct exact flags from approximate observations.

The original rounded observations are preserved here for context. The machine-readable historical data are in [historical.csv](data/historical.csv). Exact numeric logs available from subsequent experiments are now transcribed separately in [measurements.csv](data/measurements.csv).
