# Mistral 5 Nano — official Strata (pending local validation)

Release 0.2.35, 2026-12-19, Nano engine 0.1.85. [Official release notes](https://www.stratat.com/en/releases/v0.2.35). Vendor reports CUDA 13 support for RTX 20 and newer (driver >=580.65), Ultra 47.22 GiB and Compact 35.53 GiB packs, optional DMTP-5 1.00 GiB and vision 1.62 GiB. [Weights](https://huggingface.co/strata-engine/NemoChonk-Nano-95B-A7B-Preview-Strata). No local throughput or quality measurement yet. Do not conflate this with experimental engine 0.1.83.

Start with `strata update` and inspect `strata launch --help`; discover supported model/preset flags before launching. Compare Ultra and Compact only if memory permits, first without drafting, then with drafting. Record 16K, 64K and 112K cold and warm timings, memory, tool-call validity and failures. Preserve Qwen4 as the reference until validated. Vendor results on other GPUs are not RTX 3080 measurements.
