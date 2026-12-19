# Native Windows Strata comparison — 2026-12-19

Four completed standard-v1 runs on RTX 3080 10 GiB / Ryzen 3900X / 64 GB RAM. Engine 0.1.84, CUDA 13.4, driver 617.14, Windows 10.0.26300. Protocol strata-qwen38-thinking-v1-draft.1, commit eb6613fa60b2cf8ce565bd240950988ff67baf22. All runs used 131072 configured context, concurrency 1; benchmark sampling temperature 1, top_p .95, top_k 20, reasoning_effort xhigh. INT8 KV, CPU vision and drafting labels are operator-declared: the running-server reports leave effective KV, MTP, offloading and prefill settings null.

| Configuration | Prefill 4K | Prefill 16K | Decode short | Decode 4K | Decode 16K | TTFT 16K (s) | Total 16K (s) | Sanity | Duration (s) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| IQ4_XS MTP HDD | 3939.1 | 4556.0 | 96.7 | 94.3 | 96.0 | 3.64 | 9.0 | 11/12 | 89.469 |
| Q4_K_XL MTP SSD | 1983.8 | 2075.6 | 67.8 | 60.2 | 65.7 | 7.95 | 15.7 | 10/12 | 143.172 |
| IQ4_XS DFlash2 SSD | 3885.6 | 4449.9 | 93.2 | 91.1 | 79.9 | 3.75 | 10.3 | 11/12 | 95.625 |
| IQ4_XS MTP SSD | 3910.3 | 4395.5 | 92.1 | 85.4 | 89.8 | 3.77 | 9.4 | 10/12 | 93 |

Throughput in tokens/s; medians of three repeats. All nine performance requests per run hit the 512-token cap (reasoning plus answer). All 21 required requests per run finished without transport failures.

## Individual performance repeats

Each cell lists three rates in run order (tokens/s).

| Configuration | Decode short | Prefill 4K | Decode 4K | Prefill 16K | Decode 16K |
|---|---|---|---|---|---|
| IQ4_XS MTP HDD | 106.708906,86.574231,96.684040 | 3960.627619,3820.626116,3939.129592 | 85.749217,94.341361,97.979179 | 4336.116634,4586.055118,4556.038324 | 92.170876,98.607553,95.950226 |
| Q4_K_XL MTP SSD | 66.859061,68.845890,67.837032 | 2030.984508,1983.793810,1886.021905 | 60.155323,57.803468,70.947538 | 2075.572248,2045.875231,2239.778733 | 65.671335,65.445528,69.019439 |
| IQ4_XS DFlash2 SSD | 107.092807,93.194270,84.046028 | 4011.054086,3885.648724,3636.038293 | 94.811303,91.143747,76.424754 | 4449.945593,4456.006538,4289.835309 | 85.640211,76.761619,79.858999 |
| IQ4_XS MTP SSD | 92.092956,93.201056,75.671362 | 3907.692308,3996.066863,3910.324257 | 82.564665,90.424217,85.427303 | 4432.341625,4395.539433,4354.469467 | 89.835594,85.197018,93.415315 |

## Provenance and conclusions

Run IDs in table order: 20261219T080135Z-91baeace, 20261219T080943Z-8549cbee, 20261219T084401Z-e19fb91e (DFlash2), and the MTP SSD run from the supplied archive. IQ4_XS trunk SHA256 2d1d1cd54a2020ada6740f8b629ab2a82348f710751d67750ba477958e6fe7f7; Q4_K_XL trunk SHA256 669b6a058dc58f8e8c69c2ac5597c3fc0ce663fda92ce9901a6e1582fd5d7ab3.

Prefer IQ4_XS on this hardware. On SSD, MTP is 12.4% faster in 16K decode than DFlash2, but DFlash2 is faster at 4K. Neither quality ranking nor a general long-context advantage is established. HDD/SSD comparisons are confounded by run-to-run variation and unknown effective engine settings. The 128K capacity is configured, not tested at full prompt length. The historical WSL2 99 tok/s result used a different workload. Raw response streams and local metadata are not published in this summary.

Next: inspect effective engine configuration, compare CUDA 12.6 if available, tune, then test actual 38K/64K/112K/near-128K prompts and prefix reuse.
