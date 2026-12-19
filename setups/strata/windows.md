# Strata — native Windows

Planned comparison, not yet validated. Strata CLI 0.2.34 was installed during preparation.

Run one model at a time. Stop the previous server with `strata launch --stop`. Set STRATA_API_KEY locally; never commit its value.

```powershell
strata launch --family qwen4-35b-a3b --model UD-Q4_K_XL --data-dir "C:\LLM\Strata" --context 128k --kv int8 --parallel 1 --mtp on --drafting mtp --vision cpu --effort high --backend nvidia --tune skip --access local --port 8080 --api-key-env STRATA_API_KEY --save-preset "Qwen4-Q4KL-128K-MTP" --yes
```

```powershell
strata launch --family qwen4-35b-a3b --model UD-IQ4_XS --data-dir "E:\LLM\Strata" --context 128k --kv int8 --parallel 1 --mtp on --drafting mtp --vision cpu --effort high --backend nvidia --tune skip --access local --port 8080 --api-key-env STRATA_API_KEY --save-preset "Qwen4-IQ4XS-128K-MTP" --yes
```

Use `--plan` instead of `--yes` to preview. Strata appends models/family to the data root. Prepared files can add substantial disk usage. Manually moving weights was not sufficient to make launch's download plan recognize the existing installation; a clean reinstall was chosen.

Record actual engine and CUDA versions after installation.
