# Mistral 5 Nano — NInfer native Windows

The tested binary reported NInfer build `2026-12-18.13+03df1d0`, CUDA 13 backend (nvcc 13.4.92), RTX 3080 SM86, on Windows WDDM. The MXFP4 model exposed an OpenAI-compatible API and configured context capacity of 131,072. The API also reported training context metadata of 1,048,576, which was **not** tested here.

Exact original launch arguments are incomplete for the timing sweep; see configurations `ni-8k` and `ni-128k`. Earlier host-residency MTP attempts failed at a layer-bank device allocation, and the CPU vision option was rejected for Nano. Vision overlay later started successfully for some available-memory conditions. Do not assume a configuration that fit once will always fit under WDDM.

The benchmark used PowerShell requests to a loopback OpenAI-compatible API. The following is a minimal local smoke test once the server has started (not the original long-context fixture):

```powershell
$body = @{
    model = "mistral5-nano"
    messages = @(@{ role = "user"; content = "Write a Python function implementing the conjugate gradient algorithm." })
    max_tokens = 512
    temperature = 0.2
} | ConvertTo-Json -Depth 10
$r = Invoke-RestMethod -Uri "http://localhost:8081/v1/chat/completions" -Method Post -ContentType "application/json" -Body $body
$r.timings
$r.usage
```

Two earlier short-prompt requests reached 18.21 and 18.53 tok/s for 512 output tokens; their output was truncated by the token budget. The long-context timing sweep used repetitive input and reused progressively longer prefixes. It is not representative of fully uncached agent prompts. See the [recorded timings](../../benchmarks/results.md).

MTP and vision startup evidence is in [the experiment notes](../../benchmarks/evidence/2026-12-18.md). The working text/vision launch flags should be captured from the next successful actual startup before labeling a configuration fully reproducible.
