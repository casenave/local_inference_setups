# Mistral 5 Nano — experimental Strata native Windows

## Tested environment

- Engine output: `strata-nemochonk 0.1.83` (experimental native Nano engine).
- Built for RTX 3080 SM86 with CUDA 12.6 and the MSVC 14.44 x64 toolchain.
- `nc_unit_test.exe`: all applicable unit tests passed; the multi-GPU peer test was skipped on the single-GPU workstation.
- HF checkpoint layout with MXFP4 experts; `q6all` quantizes dense components. Exact model revision and source commit were not recorded in the retained output.

## Best observed decode-oriented configuration at 128K capacity

This is configuration `st-l`. The command below uses generic model/build paths; adjust to the local installation.

```powershell
.\build\nano-sm86\strata-nemochonk.exe `
  --model "C:\LLM\models\mistral5-nano" `
  --placement split `
  --dense-quant q6all `
  --split-fast `
  --split-early-cpu `
  --cpu-q8 `
  --cpu-threads 24 `
  --vram-reserve-gb 0.75 `
  --ctx 131072 `
  --chunk 512 `
  --stage-min 5 `
  --stage-batch 16 `
  --cache-warm 4 `
  --cache-budget 4 `
  --route-packet `
  --split-segments `
  --mtp 0 `
  --bench `
  --pp 4096,32768 `
  --tg 128 `
  --repeats 1
```

Observed: 26 expert slots per layer (5.1% of experts resident), 44.62 GiB host experts; 422.91/28.13 tok/s prefill/decode at 4K prompt and 449.67/30.89 at 32K. In the chunk sweep, increasing chunk to 2048 raised 32K prefill to 1,020.51 tok/s and reduced decode to 22.97 tok/s with zero resident routed experts. On-the-fly staging still occurs; zero permanent expert residence does not mean GPU compute is unused.

Enabling MTP, varying CPU threads and warming the expert cache produced mixed results. The tested static synthetic expert profile did not improve throughput. A reclaim attempt initially failed because live cache admission is incompatible with reclamation.

## Serving limitation

The tested `--serve` was a line protocol over stdin/stdout, not HTTP. Source inspection showed `eng.reset_state()` on every `GEN` request, and the MTP path was taken only with greedy sampling in that implementation. The results are therefore **benchmark-only**, not a verified OpenAI-compatible or persistent-prefix harness setup.

See [all flags and allocations](../../benchmarks/data/configs.json) and [initial evidence](../../benchmarks/evidence/2026-12-18.md).
