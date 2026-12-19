import json
import os
import time
import random
import argparse
import urllib.request
from pathlib import Path
from datetime import datetime

parser = argparse.ArgumentParser()
parser.add_argument("--url", default="http://127.0.0.1:8080")
parser.add_argument("--model", default="qwen4-35b-a3b-ud-iq4_xs")
parser.add_argument("--contexts", nargs="+", type=int,
                    default=[4096, 16384, 38080, 65536, 114688, 129024])
parser.add_argument("--output-tokens", type=int, default=1024)
parser.add_argument("--repeat", type=int, default=3)
parser.add_argument("--out", required=True)
args = parser.parse_args()

headers = {
    "Authorization": "Bearer " + os.environ["STRATA_API_KEY"],
    "Content-Type": "application/json",
}

out = Path(args.out)
out.mkdir(parents=True, exist_ok=False)


def request(endpoint, body=None):
    req = urllib.request.Request(
        args.url.rstrip("/") + endpoint,
        data=json.dumps(body).encode() if body is not None else None,
        headers=headers,
    )
    start = time.perf_counter()
    with urllib.request.urlopen(req, timeout=1800) as response:
        result = json.load(response)
    return result, time.perf_counter() - start


def complete(prompt, tokens):
    return request("/v1/chat/completions", {
        "model": args.model,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": tokens,
        "temperature": 1.0,
        "top_p": 0.95,
        "top_k": 20,
        "reasoning_effort": "xhigh",
        "stream": False,
    })


def metrics():
    return request("/metrics")[0]


def make_prompt(size, seed):
    rng = random.Random(seed)
    lines = []
    length = 0

    while length < size:
        i = len(lines)
        line = (
            f"Record {i}: simulation {rng.randrange(1000000)} "
            f"has pressure {rng.randrange(10000)} and "
            f"temperature {rng.randrange(1000)}. "
            "Analyze the numerical consistency of the results.\n"
        )
        lines.append(line)
        length += len(line)

    return "".join(lines)[:size] + (
        "\nProvide a detailed technical analysis of these records, "
        "including statistical and numerical considerations."
    )


def measure(prompt, target, repetition, condition):
    before = metrics()
    result, elapsed = complete(prompt, args.output_tokens)
    after = metrics()

    usage = result.get("usage", {})
    timing = result.get("timings", {})
    latest = next(iter(after.get("requests", [])), {})

    offered = timing.get("draft_n", 0)
    accepted = timing.get("draft_n_accepted", 0)

    row = {
        "target_context": target,
        "repetition": repetition,
        "condition": condition,
        "prompt_tokens": usage.get("prompt_tokens"),
        "completion_tokens": usage.get("completion_tokens"),
        "cached_tokens": usage.get(
            "prompt_tokens_details", {}
        ).get("cached_tokens"),
        "reasoning_tokens": usage.get(
            "completion_tokens_details", {}
        ).get("reasoning_tokens"),
        "wall_s": elapsed,
        "ttft_s": latest.get("first_engine_token_s"),
        "prefill_tok_s": timing.get("prompt_per_second"),
        "decode_tok_s": timing.get("predicted_per_second"),
        "drafts_offered": offered,
        "drafts_accepted": accepted,
        "draft_acceptance": accepted / offered if offered else None,
        "expert_hit_rate": latest.get("hit_rate"),
        "pcie_share": latest.get("pcie_share"),
        "finish_reason": result["choices"][0]["finish_reason"],
        "timings": timing,
        "engine": after.get("engine"),
        "hardware_before": before.get("hardware"),
        "hardware_after": after.get("hardware"),
    }

    print(json.dumps({
        k: v for k, v in row.items()
        if not isinstance(v, dict)
    }), flush=True)

    with (out / "results.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps(row) + "\n")


initial = metrics()

(out / "metadata.json").write_text(
    json.dumps({
        "date": datetime.now().isoformat(),
        "arguments": vars(args),
        "engine": initial.get("engine"),
        "hardware": initial.get("hardware_static"),
    }, indent=2),
    encoding="utf-8",
)

capacity = initial["engine"]["max_context"]

# Estimate the character/token ratio on a short calibration prompt.
sample = make_prompt(16000, 0)
result, _ = complete(sample, 1)
ratio = len(sample) / result["usage"]["prompt_tokens"]

print(f"Calibration: {ratio:.3f} characters/token", flush=True)

for target in args.contexts:
    if target + args.output_tokens + 256 > capacity:
        raise ValueError(f"Context too large: {target}")

    for repetition in range(args.repeat):
        seed = target * 100 + repetition + 1
        size = int(target * ratio)

        # Calibrate with a different seed to avoid warming
        # the exact prefix used in the measured request.
        for attempt in range(4):
            calibration = make_prompt(size, seed + 100000000)
            result, _ = complete(calibration, 1)
            actual = result["usage"]["prompt_tokens"]

            if abs(actual - target) <= 64:
                break

            size = int(size * target / actual)

        prompt = make_prompt(size, seed)

        print(
            f"\nContext {target}, repetition {repetition + 1}",
            flush=True,
        )

        measure(prompt, target, repetition, "cold_prefix")
        measure(prompt, target, repetition, "warm_prefix")

print(f"\nResults saved in {out}", flush=True)