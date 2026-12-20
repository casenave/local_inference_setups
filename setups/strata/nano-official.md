# Mistral 5 Nano — official Strata (local validation ongoing)

Release 0.2.35, 2026-12-19, Nano engine 0.1.85. [Official release notes](https://www.stratat.com/en/releases/v0.2.35). Vendor reports CUDA 13 support for RTX 20 and newer (driver >=580.65), Ultra 47.22 GiB and Compact 35.53 GiB packs, optional DMTP-5 1.00 GiB and vision 1.62 GiB. [Weights](https://huggingface.co/strata-engine/NemoChonk-Nano-95B-A7B-Preview-Strata). A subsequent operator-reported Compact test reached approximately 27 tok/s; full configuration and raw timing are not archived, so this is not a standardized measurement. No controlled quality comparison yet. Do not conflate this with experimental engine 0.1.83.

Start with `strata update` and inspect `strata launch --help`; discover supported model/preset flags before launching. Compare Ultra and Compact only if memory permits, first without drafting, then with drafting. Record 16K, 64K and 112K cold and warm timings, memory, tool-call validity and failures. Preserve Qwen4 as the reference until validated. Vendor results on other GPUs are not RTX 3080 measurements.

## Follow-up — 2026-12-20

Operator-reported blockers: long-context allocation at 256K, Windows VRAM management, vision and MTP/sampling behavior. Candidate upstream changes to monitor: [#10403](https://github.com/Niko1221/Strata/pull/10403), [#10371](https://github.com/Niko1221/Strata/pull/10371), [#10332](https://github.com/Niko1221/Strata/pull/10332), [#10363](https://github.com/Niko1221/Strata/pull/10363), [#10407](https://github.com/Niko1221/Strata/pull/10407). Merge/release status and performance gains on this workstation are not verified.

After fixes are available, validate Compact first, then Ultra at 128K and 256K. Ultra adds 11.69 GiB of weights; the working hypothesis is that most additional weights are CPU-resident experts rather than GPU allocations. Verify actual placement, system RAM headroom, paging, VRAM and throughput before drawing conclusions. Do not assume identical VRAM use or quality improvements. Compare both variants on fixed agentic tasks with vision and drafting enabled after basic serving is stable.


## Validated Windows setup — 2026-12-20 evening

Strata CLI 0.2.36, NemoChonk and Control 0.1.87, CUDA 13, RTX 3080 10 GB, 64 GB system RAM. Compact weights 35.53 GiB, DMTP5 1 GiB and vision 1.62 GiB already present. The standard launcher attempted a redundant download despite its plan reporting installed weights. Explicit model path resolved the issue without junctions or moving weights.

```powershell
strata launch --family nemochonk --model Compact --model-path "C:\LLM\Strata\models\models\nemochonk\NemoChonk-Nano-95B-A7B-Compact.strata" --context 256k --vision cpu --mtp auto --parallel 1 --access local --port 8080 --api-key-env STRATA_API_KEY --save-preset "Nano-256K-Auto" --restart
# Subsequent starts
strata launch --preset "Nano-256K-Auto" --api-key-env STRATA_API_KEY
# Clean stop
strata launch --stop
```

Check preset with --plan before launch. At idle: 9.6/10 GB VRAM, 54.3/64 GB system RAM, 1241 experts cached. 256K configured, not yet tested fully occupied. Vision configured on CPU, actual image inference not validated.

### Measured performance

Short prompt (36 tokens), 1024 output, temperature 0: first run 16.8 decode tok/s, 60.86 s wall; after restart requesting MTP on, 35.6 tok/s, 29.14 s wall (35.15 tok/s wall). Both runs reported zero drafts and 527 reasoning tokens; acceleration cannot be attributed to MTP.

Repeated synthetic prompt, 256 output tokens, temperature 0, same server configured for 256K:

| Prompt tokens | Cached tokens | Prefill tok/s | Prefill s | Decode tok/s | Wall s |
|---:|---:|---:|---:|---:|---:|
| 30616 | 0 | 972.7 | 31.48 | 30.1 | 40.13 |
| 30616 | 28672 | 953.4 | 2.04 | 30.2 | 10.66 |
| 61192 | 28672 | 394.5 | 82.43 | 23.5 | 93.77 |
| 61192 | 57344 | 671.0 | 5.73 | 31.9 | 14.06 |
| 122358 | 57344 | 850.0 | 76.49 | 27.3 | 86.18 |
| 122358 | 118784 | 972.6 | 3.67 | 27.8 | 13.21 |

All six runs reported zero drafts. Increasing prompt sizes reuse previous prefixes, so only the first row is genuinely cold. Synthetic repeated text is not a representative agentic workload. Prefill throughput varies; no monotonic context-length degradation established.

### OpenCode 2.6.6

Use the existing OpenAI-compatible local provider at localhost:8080/v1, with API key from environment. Model configuration:

```json
{
  "modelID": "nemochonk-compact",
  "name": "Mistral 5 Nano Compact - Strata",
  "capabilities": {"tools": true, "input": ["text", "image"], "output": ["text"]},
  "limit": {"context": 262144, "output": 32768},
  "variants": [
    {"id": "low", "settings": {"reasoningEffort": "low"}},
    {"id": "high", "settings": {"reasoningEffort": "high"}},
    {"id": "max", "settings": {"reasoningEffort": "max"}}
  ]
}
```

Variants low/high/max are operator-reported model-supported levels; this mapping is proposed, not yet verified end-to-end in Strata. Do not reuse Qwen medium/xhigh variants. PowerShell profile should launch the saved preset rather than the old 128K serve JSON. OpenCode model alias local/nemochonk-compact.

One OpenCode session produced raw special tokens and repetitive text. Direct API tests at temperature 0.7 produced correct Fibonacci code and a valid structured read_file tool call. A fresh OpenCode session subsequently generated coherent text at 32 tok/s, loaded Unreal skills and invoked MCP discovery tools. Full task completion and image input remain unverified. An unsupported medium effort setting is a hypothesis, not an established cause.

Upstream status from operator API output earlier on Dec 20: #10363, #10407, #10371 and #10138 open/unmerged. #10332 and #10403 closed without merge, with related concepts credited in 0.2.36 release notes. No fresh status verification at time of this update. Do not extrapolate upstream performance claims to this GPU.
