# Strata standard benchmark comparison

- Baseline: qwen4-35b-a3b-ud-iq4_xs, engine 0.1.84 (run 20261219T080135Z-91baeace)
- Candidate: qwen4-35b-a3b-ud-q4_k_xl, engine 0.1.84 (run 20261219T080943Z-8549cbee)

| Case | Metric | Baseline | Candidate | Change | Better |
| --- | --- | --- | --- | --- | --- |
| short | Decode tok/s | 96.7 | 67.8 | -29.8 % | baseline |
| short | TTFT s | 0.64 | 0.86 | +34.0 % | baseline |
| short | Total s | 6.5 | 8.3 | +26.6 % | baseline |
| prompt-4k | Prompt tok/s | 3939.1 | 1983.8 | -49.6 % | baseline |
| prompt-4k | Decode tok/s | 94.3 | 60.2 | -36.2 % | baseline |
| prompt-4k | TTFT s | 1.08 | 2.11 | +95.6 % | baseline |
| prompt-4k | Total s | 6.5 | 10.5 | +61.6 % | baseline |
| prompt-16k | Prompt tok/s | 4556.0 | 2075.6 | -54.4 % | baseline |
| prompt-16k | Decode tok/s | 96.0 | 65.7 | -31.6 % | baseline |
| prompt-16k | TTFT s | 3.64 | 7.95 | +118.4 % | baseline |
| prompt-16k | Total s | 9.0 | 15.7 | +75.6 % | baseline |

- the model differs between the two runs (qwen4-35b-a3b-ud-iq4_xs and qwen4-35b-a3b-ud-q4_k_xl)
- the quantization differs between the two runs (UD-IQ4_XS and UD-Q4_K_XL)
