# Strata / OpenCode follow-up — 2026-12-20

Reference workstation: RTX 3080 10 GB, Ryzen 9 3900X, 64 GB RAM, native Windows. Qwen4 35B A3B UD-IQ4_XS, MTP, 256K configured capacity (operator-reported). Exact engine build for this request was not captured.

## API smoke test

A direct OpenAI-compatible chat completion with `reasoning_effort: "xhigh"`, `max_tokens: 8192`, non-streaming, returned successfully while an OpenCode task was ongoing. This does not establish simultaneous execution or prove that xhigh changes the model's reasoning budget.

| Metric | Recorded value |
|---|---:|
| Prompt tokens | 36 |
| Cached tokens | 0 |
| Completion tokens | 8192 |
| Reasoning tokens | 6161 |
| Other completion tokens | 2031 |
| Prompt processing ms | 3627.9 |
| Decode ms | 78832.8 |
| Engine-reported decode tok/s | 103.7 |
| Draft tokens | 6147 |
| Accepted draft tokens | 4380 |
| Draft acceptance | 71.25% |
| Finish reason | length |

Single short-prompt request, not a standardized benchmark or a 256K actual-context measurement. The mathematical answer was incorrect and truncated; this is a serving/throughput result, not a quality success. Raw response omitted to avoid publishing private prompt content. The reported timing excludes any unmeasured queueing.

## Concurrency

Separate 1024-token-per-agent tests reported 72.41 tok/s for one agent (14.14 s; wall aggregate 70.58 tok/s) and 43.17 / 43.26 tok/s for two agents (23.72 / 23.67 s). Another single-agent run reported 86.44 tok/s (wall aggregate 83.56 tok/s). These are individual observations, not controlled repeated comparisons; the full two-agent wall timing was not retained here. The current operational choice is one inference slot and sequential agent calls, prioritizing individual task latency over aggregate throughput.

## OpenCode v2.6.6

The V1 object-shaped variants configuration caused the entire custom provider to disappear from `opencode models`. Removing it restored the provider. The V2 array-shaped variant configuration below was then accepted and xhigh was visibly selected in the interactive UI. Merge this fragment into the existing model definition; preserve other provider settings.

```json
{
  "limit": {"context": 262144, "output": 32768},
  "variants": [
    {"id": "low", "settings": {"reasoningEffort": "low"}},
    {"id": "medium", "settings": {"reasoningEffort": "medium"}},
    {"id": "high", "settings": {"reasoningEffort": "high"}},
    {"id": "xhigh", "settings": {"reasoningEffort": "xhigh"}}
  ]
}
```

The 32768 output limit is a client configuration, not a verified server generation limit. Compare high and xhigh on fixed tasks with identical sampling and output budgets before claiming a quality improvement. Keep credentials and private MCP endpoints out of published configs.

These ad hoc observations are deliberately separate from the standardized measurement CSV and generated charts.
