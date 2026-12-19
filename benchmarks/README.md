# Benchmark data

The CSV/JSON files in `data/` are the source of truth for generated results.

- `measurements.csv`: exact numeric measurements copied from completed terminal/API timing output (`transcript_log`). This describes provenance, not independent replication. Each row represents one workload measurement. Repeated output copied twice in a conversation is not a second run.
- `configs.json`: one record per identified configuration, keyed by `config_id`. It includes model, quantization, OS, engine/version, configured context capacity, flags where available, and observed placement. When original arguments were not preserved, `config_completeness` explicitly says so.
- `historical.csv`: retrospective rounded observations or unfinished live snapshots. These are not treated as exact completed runs.
- `evidence/`: sanitized excerpts and caveats from available logs, plus future archived run records. The initial data are transcribed, not original log files.
- `results.md` and `../charts/*.svg`: generated; do not edit directly.

## Measured row schema

| Column | Meaning |
|---|---|
| run_id | Unique stable ID; use the next unused ID |
| config_id | Reference to configs.json |
| evidence | transcript_log |
| workload | Workload identifier; explain new workloads in the evidence notes |
| prompt_tokens | Actual prompt tokens, not requested context size |
| cached_prompt_tokens | Tokens reused from prior state; blank if not reported |
| evaluated_prompt_tokens | Newly evaluated prompt tokens; blank if not reported |
| output_tokens | Actual generated tokens (including reasoning if counted by the engine) |
| prefill_tps, decode_tps | Engine-reported tokens/second; prefill can exclude cached tokens |
| wall_seconds | End-to-end request time, if measured |
| prefill_ms, decode_ms | Engine-reported time per phase in milliseconds, if available |
| vram_hit_pct | Reported routed-expert cache hit percentage, not fraction of resident experts |
| mtp_accepted, mtp_drafted | Raw accepted/drafted token counts; percentage is derived |
| promotes | Reported expert cache promotions |
| reasoning_tokens | Reasoning token count when exposed |
| notes | Caveats and workload details |

Blank means **unknown or unreported**, not zero. Both cached and evaluated prompt counts must be present together. A range is a historical observation span, not a confidence interval. Do not assign retrospective observations to a specific engine build, OS, quant or prompt when that mapping was not retained.

## Future runs

For each new test, add configuration metadata and one or more measured rows. Keep independent repeat rows; use an evidence note containing a sanitized command, prompt definition or public fixture identifier, and output. Record failures separately, without inventing a throughput of zero for a server that could not start.

Where timing fields are unavailable, leave them blank. A decode-only unfinished snapshot goes in historical.csv. Actual memory allocation and storage activity can go into the configuration record or evidence file; note the measurement method and units.

Run `python scripts/render_benchmarks.py` from the repository root (or invoke it via its full path) to regenerate the overview and tables. Specialized Mistral charts intentionally reference the historic test IDs, not arbitrary future settings.
