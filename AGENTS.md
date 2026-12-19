# Repository instructions

Maintain reproducible inference setups and benchmark records. Never invent measurements. Separate historical approximate observations from verified runs and external results. Preserve failed experiments and exact commands when available. Do not commit credentials, private prompts, personal paths containing usernames, network addresses or model weights. Sanitize logs before committing. Update the README summary when validated results change.

## Updating benchmark data

- Append exact reported values to `benchmarks/data/measurements.csv` with a configuration in `configs.json`. Use `historical.csv` for approximate or unfinished observations.
- Keep unknown fields blank. Do not silently upgrade a retrospective observation to a measured result.
- Add sanitized evidence, retain failure information, and distinguish configured capacity from actual tokens.
- Regenerate `charts/*.svg` and `benchmarks/results.md` with `python scripts/render_benchmarks.py`; run `python scripts/render_benchmarks.py --check` and `python -m unittest discover -s scripts -p 'test_*.py'`.
- Review the README conclusions and specialized charts when new controlled comparisons are available. The general overview automatically incorporates new measured configurations.
