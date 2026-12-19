#!/usr/bin/env python3
"""Validate benchmark data and deterministically regenerate SVGs and Markdown.

No third-party packages. Run from any directory; --check never writes files.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
from collections import defaultdict
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "benchmarks/data"
COLORS = {
    "ink": "#17283c", "muted": "#536579", "grid": "#dae2ea",
    "blue": "#2468a2", "teal": "#007d83", "orange": "#bd5c25",
    "purple": "#7658a8", "light": "#f0f5f9", "white": "#ffffff",
}
MEASURED = "transcript_log"
HISTORICAL = {"retrospective_approx", "live_snapshot"}


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def num(row, key):
    value = row.get(key, "")
    if value == "":
        return None
    number = float(value)
    if not math.isfinite(number) or number < 0:
        raise ValueError(f"{row.get('run_id', row.get('observation_id'))}: invalid {key}")
    return number


def load_data():
    configs = json.loads((DATA / "configs.json").read_text(encoding="utf-8"))
    rows = read_csv(DATA / "measurements.csv")
    historical = read_csv(DATA / "historical.csv")
    seen = set()
    for row in rows:
        ident = row["run_id"]
        if not ident or ident in seen:
            raise ValueError(f"duplicate or empty run ID: {ident}")
        seen.add(ident)
        config = configs[row["config_id"]]
        for field in ("model", "engine", "os", "quantization", "context_capacity"):
            if not config.get(field):
                raise ValueError(f"{row['config_id']}: missing {field}")
        if row["evidence"] != MEASURED:
            raise ValueError(f"{ident}: use historical.csv for approximate or partial evidence")
        for field in ("prompt_tokens", "output_tokens", "cached_prompt_tokens",
                      "evaluated_prompt_tokens", "mtp_accepted", "mtp_drafted", "promotes", "reasoning_tokens"):
            n = num(row, field)
            if n is not None and not n.is_integer():
                raise ValueError(f"{ident}: {field} must be an integer")
        prompt, cached, evaluated, output = (num(row, key) for key in
            ("prompt_tokens", "cached_prompt_tokens", "evaluated_prompt_tokens", "output_tokens"))
        if not prompt or not output or prompt + output > config["context_capacity"]:
            raise ValueError(f"{ident}: token counts exceed configured capacity or are absent")
        if (cached is None) != (evaluated is None):
            raise ValueError(f"{ident}: enter both cached and evaluated prompt counts or neither")
        if cached is not None and cached + evaluated != prompt:
            raise ValueError(f"{ident}: cached + evaluated != prompt")
        if not num(row, "decode_tps") or not num(row, "prefill_tps"):
            raise ValueError(f"{ident}: missing throughput")
        for key in ("wall_seconds", "prefill_ms", "decode_ms"):
            num(row, key)
        for key in ("vram_hit_pct",):
            value = num(row, key)
            if value is not None and value > 100:
                raise ValueError(f"{ident}: {key} > 100")
        accepted, drafted = num(row, "mtp_accepted"), num(row, "mtp_drafted")
        if (accepted is None) != (drafted is None) or (drafted is not None and accepted > drafted):
            raise ValueError(f"{ident}: invalid MTP counts")
        reasoning = num(row, "reasoning_tokens")
        if reasoning is not None and reasoning > output:
            raise ValueError(f"{ident}: reasoning exceeds output")
    for row in historical:
        ident = row["observation_id"]
        if not ident or ident in seen:
            raise ValueError(f"duplicate or empty observation ID: {ident}")
        seen.add(ident)
        if row["evidence"] not in HISTORICAL:
            raise ValueError(f"{ident}: invalid historical evidence")
        for prefix in ("prefill", "decode"):
            lo, hi = num(row, f"{prefix}_low_tps"), num(row, f"{prefix}_high_tps")
            if (lo is None) != (hi is None) or (lo is not None and lo > hi):
                raise ValueError(f"{ident}: invalid {prefix} range")
        if num(row, "decode_low_tps") is None:
            raise ValueError(f"{ident}: missing decode observation")
        acceptance = num(row, "mtp_acceptance_pct")
        if acceptance is not None and acceptance > 100:
            raise ValueError(f"{ident}: invalid acceptance")
    return configs, rows, historical


def fmt(value, digits=1):
    return "—" if value is None else f"{value:,.{digits}f}"


def integer(value):
    return "—" if value is None else f"{int(value):,}"


def nice_max(value, target=5):
    raw = value / target
    unit = 10 ** math.floor(math.log10(raw)) if raw > 0 else 1
    step = next(x * unit for x in (1, 2, 2.5, 5, 10) if x * unit >= raw)
    return math.ceil(value / step) * step, step


class SVG:
    def __init__(self, width, height, title, description):
        self.width, self.height = width, height
        self.out = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title description">',
            f'<title id="title">{escape(title)}</title><desc id="description">{escape(description)}</desc>',
            f'<rect width="{width}" height="{height}" fill="{COLORS["white"]}"/>',
            '<g font-family="Arial, Helvetica, sans-serif">',
        ]

    def text(self, x, y, value, size=15, color="ink", anchor="start", bold=False):
        self.out.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" fill="{COLORS.get(color, color)}" text-anchor="{anchor}" font-weight="{700 if bold else 400}">{escape(str(value))}</text>')

    def line(self, x1, y1, x2, y2, color="grid", width=1, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.out.append(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{COLORS.get(color,color)}" stroke-width="{width}"{d}/>')

    def rect(self, x, y, w, h, color, radius=0):
        self.out.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{max(0,w):.2f}" height="{h:.2f}" rx="{radius}" fill="{COLORS.get(color,color)}"/>')

    def dot(self, x, y, color, radius=4):
        self.out.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{radius}" fill="{COLORS.get(color,color)}"/>')

    def heading(self, title, subtitle):
        self.text(30, 35, title, 25, bold=True)
        self.text(30, 61, subtitle, 14, "muted")

    def finish(self):
        return "\n".join(self.out + ["</g></svg>", ""])


def group_measured(configs, rows):
    groups = defaultdict(list)
    for row in rows:
        c = configs[row["config_id"]]
        key = (c["model"], c["engine"], c["os"], c["quantization"])
        groups[key].append(row)
    return sorted(groups.items())


def overview(configs, rows, historical):
    # Rows are grouped by evidence, not ranked as like-for-like alternatives.
    sections = [
        ("Exact values transcribed from benchmark logs",
         [(key[0], f"{key[1]} · {key[2]} · {key[3]}",
           min(num(r, "decode_tps") for r in grp),
           max(num(r, "decode_tps") for r in grp), "teal")
          for key, grp in group_measured(configs, rows)]),
        ("Earlier observations — approximate or unfinished",
         [(r["model"], f"{r['engine']} · {r['quantization']} · {r['variant']}",
           num(r,"decode_low_tps"), num(r,"decode_high_tps"),
           "orange" if r["evidence"] == "live_snapshot" else "blue") for r in historical]),
    ]
    n = sum(len(items) for _, items in sections)
    height = 200 + n * 52 + len(sections) * 47
    svg = SVG(1120, height, "Generation throughput observations",
              "Measured-log and historical ranges, not a standardized comparison.")
    svg.heading("Local generation throughput", "RTX 3080 10 GB · Ryzen 9 3900X · different workloads and settings")
    x0, x1 = 520, 960
    hi, step = nice_max(max(item[3] for _, items in sections for item in items) * 1.08)
    def x(v): return x0 + (x1-x0)*v/hi
    y = 116
    for label, items in sections:
        svg.rect(22, y-21, 1076, 32, "light", 4)
        svg.text(34, y, label, 15, bold=True)
        y += 37
        top = y-12
        bottom = y+52*len(items)-12
        for i in range(round(hi/step)+1):
            t = i*step
            svg.line(x(t), top, x(t), bottom)
        for title, sub, lo, high, color in items:
            svg.text(34,y,title,15,bold=True)
            svg.text(34,y+19,sub,12,"muted")
            yy=y+5
            svg.line(x(lo),yy,x(high),yy,color,7)
            svg.dot(x(lo),yy,color,5)
            svg.dot(x(high),yy,color,5)
            val = fmt(lo,2).rstrip("0").rstrip(".")
            if high != lo:
                val += "–" + fmt(high,2).rstrip("0").rstrip(".")
            svg.text(x(high)+10, yy+5,val,13,color,bold=True)
            y += 52
        y += 10
    for i in range(round(hi/step)+1):
        t=i*step
        svg.text(x(t),y+9,f"{t:g}",13,"muted","middle")
    svg.text((x0+x1)/2,y+33,"Generated tokens / second",14,"muted","middle")
    svg.text(34,y+59,"Range = observed minimum–maximum, not an uncertainty interval. Orange = live snapshot.",13,"muted")
    return svg.finish()


def strata_tradeoff(configs, rows):
    # Same 128K capacity, 24 CPU threads, no MTP, same staging settings.
    # Exclude profile variant; compare 32K prompts, single repeat per configuration.
    sel = sorted((r for r in rows if r["config_id"] in {"st-i","st-j","st-k","st-l"}
                  and num(r,"prompt_tokens")==32768),
                 key=lambda r: configs[r["config_id"]]["chunk"])
    svg=SVG(1040,458,"Strata Nano prefill and decode trade-off",
            "At 32,768 prompt tokens, larger prefill chunks trade resident expert slots and decode speed for prefill throughput.")
    svg.heading("Strata Nano: chunk size trade-off", "32,768 prompt · 128 output · 128K capacity · 24 CPU threads · MTP off")
    for x0,key,title,color in [(70,"prefill_tps","Prefill (tok/s)","blue"),(568,"decode_tps","Generation (tok/s)","teal")]:
        w=410
        y0,y1=112,330
        upper,step=nice_max(max(num(r,key) for r in sel)*1.12)
        svg.text(x0,y0-14,title,17,bold=True)
        for i in range(round(upper/step)+1):
            val=i*step; yy=y1-(y1-y0)*val/upper
            svg.line(x0,yy,x0+w,yy)
            svg.text(x0-8,yy+4,f"{val:g}",12,"muted","end")
        for i,r in enumerate(sel):
            cfg=configs[r["config_id"]]; value=num(r,key)
            cx=x0+(i+.5)*w/len(sel)
            hh=(y1-y0)*value/upper
            svg.rect(cx-31,y1-hh,62,hh,color,3)
            svg.text(cx,y1-hh-9,fmt(value,1),13,color,"middle",True)
            svg.text(cx,y1+22,str(cfg["chunk"]),14,"ink","middle",True)
            svg.text(cx,y1+41,f'{cfg["expert_slots_prefill"]} slots',12,"muted","middle")
        svg.text(x0+w/2,y1+66,"Prefill chunk / resident slots per MoE layer",12,"muted","middle")
    svg.text(30,433,"One repeat per setting; Windows VRAM availability also affects placement. Not a statistical result.",13,"muted")
    return svg.finish()


def ninfer_cache(rows):
    sel=[r for r in rows if r["config_id"]=="ni-128k" and r["workload"]=="progressive-prefix"]
    svg=SVG(1040,464,"NInfer progressive prompt and exact-prefix cache",
            "Stacked server prefill and generation times for five requests. The last repeats the preceding prompt and evaluates one new prompt token.")
    svg.heading("NInfer: long-context prefix reuse", "Mistral 5 Nano · 128K capacity · 256 generated tokens per request")
    svg.rect(30,82,18,11,"blue",2);svg.text(56,92,"Prefill",13,"muted")
    svg.rect(146,82,18,11,"teal",2);svg.text(172,92,"Decode",13,"muted")
    upper,step=nice_max(max((num(r,"prefill_ms")+num(r,"decode_ms"))/1000 for r in sel)*1.07)
    x0,x1=306,920
    def x(v): return x0+(x1-x0)*v/upper
    for i in range(round(upper/step)+1):
        t=i*step;svg.line(x(t),111,x(t),357)
        svg.text(x(t),382,f"{t:g}",13,"muted","middle")
    for i,r in enumerate(sel):
        y=131+i*49
        p=num(r,"prompt_tokens"); c=num(r,"cached_prompt_tokens")
        svg.text(30,y-2, f"{integer(p)} prompt tokens",15,bold=True)
        pct = f"{100*c/p:.3f}" if 99.9 < 100*c/p < 100 else f"{100*c/p:.1f}"
        svg.text(30,y+17,f"{integer(c)} cached · {pct}%",12,"muted")
        pp=num(r,"prefill_ms")/1000;tg=num(r,"decode_ms")/1000
        svg.rect(x0,y-16,x(pp)-x0,25,"blue")
        svg.rect(x(pp),y-16,x(pp+tg)-x(pp),25,"teal")
        svg.text(x(pp+tg)+9,y+2,f"{pp+tg:.1f} s",14,"ink",bold=True)
    svg.text((x0+x1)/2,406,"Server processing time (seconds)",14,"muted","middle")
    svg.text(30,442,"Final row repeats the previous prompt; only one token was evaluated. Not a cold-prefill comparison.",13,"muted")
    return svg.finish()


def context_scaling(rows):
    sel=sorted((r for r in rows if r["config_id"]=="st-e"),key=lambda r:num(r,"prompt_tokens"))
    svg=SVG(1040,426,"Strata Nano long-context scaling",
            "One repeat at each input length, with 128K context and MTP depth 3.")
    svg.heading("Strata Nano: long-context scaling","128K capacity · 12 CPU threads · chunk 1,024 · MTP depth 3")
    for left,key,title,color in [(74,"prefill_tps","Prefill (tok/s)","blue"),(574,"decode_tps","Generation (tok/s)","teal")]:
        width=405;top,bottom=110,310
        upper,step=nice_max(max(num(r,key) for r in sel)*1.12)
        svg.text(left,top-12,title,17,bold=True)
        for i in range(round(upper/step)+1):
            val=i*step; yy=bottom-(bottom-top)*val/upper
            svg.line(left,yy,left+width,yy);svg.text(left-8,yy+4,f"{val:g}",12,"muted","end")
        prev=None
        for i,r in enumerate(sel):
            p0, p1 = num(sel[0],"prompt_tokens"), num(sel[-1],"prompt_tokens")
            cx=left+width*(.05+.9*(num(r,"prompt_tokens")-p0)/(p1-p0));value=num(r,key);yy=bottom-(bottom-top)*value/upper
            if prev is not None: svg.line(*prev,cx,yy,color,2)
            svg.dot(cx,yy,color,5)
            svg.text(cx,yy-11,fmt(value,1),12,color,"middle",True)
            svg.text(cx,bottom+23,f'{int(num(r,"prompt_tokens")/1024)}K',13,"muted","middle")
            prev=(cx,yy)
        svg.text(left+width/2,bottom+49,"Actual prompt length (tokens)",12,"muted","middle")
    svg.text(30,397,"Observed single repeats; the final prompt is 112K tokens, not the full configured 128K.",13,"muted")
    return svg.finish()


def markdown(configs, rows, historical):
    out=["# Benchmark results", "", "<!-- Generated by scripts/render_benchmarks.py; edit the data, not this file. -->","",
         f"{len(rows)} exact transcript measurements, {len(configs)} configurations, {len(historical)} earlier observations.",
         "", "## Measured-log results by configuration", "",
         "Throughput is engine-reported; workload and settings differ. Unknown fields are shown as —.", "",
         "| Run | Configuration | Prompt | Cached | Output | Prefill tok/s | Decode tok/s | Wall s | Expert hit | MTP accept |",
         "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for r in rows:
        accepted,drafted=num(r,"mtp_accepted"),num(r,"mtp_drafted")
        pct=fmt(100*accepted/drafted)+"%" if drafted else "—"
        hit=num(r,"vram_hit_pct")
        out.append(f"| {r['run_id']} | {r['config_id']} | {integer(num(r,'prompt_tokens'))} | {integer(num(r,'cached_prompt_tokens'))} | {integer(num(r,'output_tokens'))} | {fmt(num(r,'prefill_tps'),2)} | {fmt(num(r,'decode_tps'),2)} | {fmt(num(r,'wall_seconds'),2)} | {fmt(hit)+'%' if hit is not None else '—'} | {pct} |")
    out+=["", "See [configuration registry](data/configs.json) for flags and observed allocation; [CSV](data/measurements.csv) for precise values and more counters.",
          "", "## Earlier observations", "", "| ID | Model | Engine | Evidence | Prompt | Prefill tok/s | Decode tok/s | Notes |",
          "|---|---|---|---|---:|---:|---:|---|"]
    def rng(row,key):
        lo,hi=num(row,key+"_low_tps"),num(row,key+"_high_tps")
        if lo is None:return "—"
        return fmt(lo,2) if lo==hi else f"{fmt(lo,2)}–{fmt(hi,2)}"
    for r in historical:
        out.append(f"| {r['observation_id']} | {r['model']} | {r['engine']} | {r['evidence']} | {integer(num(r,'prompt_tokens'))} | {rng(r,'prefill')} | {rng(r,'decode')} | {r['notes']} |")
    return "\n".join(out)+"\n"


def outputs():
    configs,rows,hist=load_data()
    return {
        ROOT/"charts/overview.svg":overview(configs,rows,hist),
        ROOT/"charts/strata-chunk-tradeoff.svg":strata_tradeoff(configs,rows),
        ROOT/"charts/ninfer-prefix-cache.svg":ninfer_cache(rows),
        ROOT/"charts/strata-long-context.svg":context_scaling(rows),
        ROOT/"benchmarks/results.md":markdown(configs,rows,hist),
    }


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true",help="Validate data and fail if committed outputs are stale")
    args=parser.parse_args()
    stale=[]
    for path,content in outputs().items():
        if args.check:
            if not path.exists() or path.read_bytes()!=content.encode("utf-8"):
                stale.append(str(path.relative_to(ROOT)))
        else:
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(content.encode("utf-8"))
            print(path.relative_to(ROOT))
    if stale:
        parser.exit(1,"Stale generated files: "+", ".join(stale)+"\nRun python scripts/render_benchmarks.py and commit the outputs.\n")
    if args.check:
        print("Benchmark data valid; generated outputs up to date.")


if __name__=="__main__":
    main()
