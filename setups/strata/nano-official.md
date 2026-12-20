# Mistral 5 Nano — official Strata (local validation ongoing)

Release 0.2.35, 2026-12-19, Nano engine 0.1.85. [Official release notes](https://www.stratat.com/en/releases/v0.2.35). Vendor reports CUDA 13 support for RTX 20 and newer (driver >=580.65), Ultra 47.22 GiB and Compact 35.53 GiB packs, optional DMTP-5 1.00 GiB and vision 1.62 GiB. [Weights](https://huggingface.co/strata-engine/NemoChonk-Nano-95B-A7B-Preview-Strata). A subsequent operator-reported Compact test reached approximately 27 tok/s; full configuration and raw timing are not archived, so this is not a standardized measurement. No controlled quality comparison yet. Do not conflate this with experimental engine 0.1.83.

Start with `strata update` and inspect `strata launch --help`; discover supported model/preset flags before launching. Compare Ultra and Compact only if memory permits, first without drafting, then with drafting. Record 16K, 64K and 112K cold and warm timings, memory, tool-call validity and failures. Preserve Qwen4 as the reference until validated. Vendor results on other GPUs are not RTX 3080 measurements.

## Follow-up — 2026-12-20

Operator-reported blockers: long-context allocation at 256K, Windows VRAM management, vision and MTP/sampling behavior. Candidate upstream changes to monitor: [#10403](https://github.com/Niko1221/Strata/pull/10403), [#10371](https://github.com/Niko1221/Strata/pull/10371), [#10332](https://github.com/Niko1221/Strata/pull/10332), [#10363](https://github.com/Niko1221/Strata/pull/10363), [#10407](https://github.com/Niko1221/Strata/pull/10407). Merge/release status and performance gains on this workstation are not verified.

After fixes are available, validate Compact first, then Ultra at 128K and 256K. Ultra adds 11.69 GiB of weights; the working hypothesis is that most additional weights are CPU-resident experts rather than GPU allocations. Verify actual placement, system RAM headroom, paging, VRAM and throughput before drawing conclusions. Do not assume identical VRAM use or quality improvements. Compare both variants on fixed agentic tasks with vision and drafting enabled after basic serving is stable.
