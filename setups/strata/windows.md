# Strata — native Windows / Qwen4 35B A3B

Four standard benchmarks completed; see [results](../../benchmarks/strata-windows-2026-12-19.md). Strata CLI 0.2.34 (build 0.1.84) was installed during preparation. The historical WSL2 optimized MTP run reached about 99 tok/s; this is the reference, not a native Windows result.

Run one model at a time. Stop an existing inference server before another launch uses the same port or memory.

## Smaller model (HDD)

```powershell
strata launch `
    --family qwen4-35b-a3b `
    --model ud-iq4_xs `
    --data-dir "E:\LLM\Strata" `
    --context 128k `
    --kv int8 `
    --parallel 1 `
    --mtp on `
    --drafting mtp `
    --vision cpu `
    --effort high `
    --backend nvidia `
    --tune skip `
    --access local `
    --port 8080
```

Plan reported 34.6 GB download (32.0 GB model, 1.7 GB draft, 0.9 GB vision). Storage can exceed the download size because of engine-prepared model material.

## Larger model (SSD)

```powershell
strata launch `
    --family qwen4-35b-a3b `
    --model ud-q4_k_xl `
    --data-dir "C:\LLM\Strata" `
    --context 128k `
    --kv int8 `
    --parallel 1 `
    --mtp on `
    --drafting mtp `
    --vision cpu `
    --effort high `
    --backend nvidia `
    --tune skip `
    --access local `
    --port 8080
```

Plan reported 38.8 GB download (36.2 GB model, 1.7 GB draft, 0.9 GB vision). Append `--plan` to preview without changing anything. Strata appends models/family to the data root; moving only the visible weights did not make launch recognize the earlier installation, so a clean reinstall was chosen.

Both quantizations were tested. IQ4_XS is now preferred and installed on SSD; the HDD and larger-model commands above are historical. Configure any API key locally, never in the repository. Record the actual engine/CUDA versions, placement, RAM, VRAM and disk activity. Different drives are a comparison confounder; measure load times separately and check whether inference is memory-resident.

## 128K reference (SSD)

```powershell
strata launch --preset "Qwen4-128K-MTP" --data-dir "C:\LLM\Strata\models" --plan
```

Check that no unexpected download is planned, then replace `--plan` with `--restart --yes`. For DFlash2 use preset `Qwen4-128K-DFlash2` with the same data directory. Keep credentials in the local environment. Engine 0.1.84 / CUDA 13.4 was confirmed by the reports.

## 256K long-context option

The 256K MTP preset was subsequently used on this workstation. Inspect the launch plan with `strata launch --preset "Qwen4-256K-MTP" --data-dir "E:\LLM\Strata\models" --plan` (operator-reported path; adjust locally). See [actual 256K campaign results](../../benchmarks/strata-256k-2026-12-19.md). Keep 128K when the larger capacity is unnecessary; the 256K setup has a smaller conversation cache and expert cache. No controlled quality comparison establishes a universal preference.

## December 21 engine update

Operator terminal output confirms Strata 0.2.37 / Control 0.1.89 and Qwen4 engine 0.1.89 (Windows CUDA 13 package), upgraded from engine 0.1.84. NemoChonk unchanged. [Release notes](https://github.com/Niko1221/Strata/releases/tag/v0.2.37). No new local performance measurements yet.

```powershell
strata launch --stop
strata update
strata update
strata --version
strata launch --preset "Qwen4-256K-MTP" --data-dir "E:\LLM\Strata\models" --plan
strata launch --preset "Qwen4-256K-MTP" --data-dir "E:\LLM\Strata\models"
```

In a second terminal, from the repository root, with STRATA_API_KEY already set locally:

```powershell
python scripts/benchmark_long_context.py --contexts 16384 38080 65536 114688 196608 229376 245760 --output-tokens 1024 --repeat 1 --out benchmarks/2026-12-21-strata-0189-mtp-256k
```

Compare actual prompt lengths, cache reuse, finish reasons and engine timings against the December 19 campaign. Keep MTP, weights, context capacity and single-slot operation fixed. Review metadata and sanitize logs before publishing. Test DFlash2 separately. No speedup is assumed.
