#!/usr/bin/env python
"""Wait for an experiment render to land, pull it, measure it, and print the A/B verdict.

Built for the turbo-vs-8step test (r/comfyui 1y4aqaz): the baseline take already exists on disk, so the
only thing missing is the experimental arm. This watches the 5090's /history for the take's output,
pulls it, runs the multi-sample cast check on both arms, and writes one row to
runs/experiments/vlm_ab.jsonl so the result survives the session.

    .venv/Scripts/python.exe tools/watch_experiment.py --chunk S03-c01 --take 4 --baseline runs/yolo_output3/S03-c01_audioOnly_t03_s3489823577_00001_.mp4
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(r"E:/FNI")
COMFY = os.environ.get("FNI_COMFY", "http://100.104.7.72:8188").rstrip("/")
OUTDIR = ROOT / "runs" / "experiments"
LEDGER = OUTDIR / "vlm_ab.jsonl"


def history_take(take: int) -> list[str]:
    try:
        with urllib.request.urlopen(f"{COMFY}/history", timeout=30) as r:
            h = json.load(r)
    except Exception:  # noqa: BLE001
        return []
    tag = "_t%02d_" % take
    out = []
    for v in h.values():
        for o in (v.get("outputs") or {}).values():
            for k in ("images", "videos", "gifs"):
                for f in (o.get(k) or []):
                    fn = f.get("filename") if isinstance(f, dict) else None
                    if fn and tag in fn:
                        out.append(fn)
    return out


def pull(fn: str, dest: Path) -> Path | None:
    url = f"{COMFY}/view?filename={fn}&subfolder=video&type=output"
    try:
        with urllib.request.urlopen(url, timeout=300) as r:
            data = r.read()
    except Exception as e:  # noqa: BLE001
        print("  pull failed:", str(e)[:120])
        return None
    dest.write_bytes(data)
    print("  pulled %s (%.1f MB)" % (dest.name, len(data) / 1e6))
    return dest


def measure(clip: Path, chunk: str, take: int) -> dict:
    """Run the multi-sample cast check and count ONLY the rows this run appended.

    First version counted every row in the ledger for that chunk+take, so a re-run reported the
    historical runs too (a clean 3-shot pass read as '3 ok / 6 mismatch' because an earlier baseline
    run was still in the file). Snapshot the length first.
    """
    led = ROOT / "runs" / "vlm_cast_check.jsonl"
    before = len(led.read_text(encoding="utf-8").splitlines()) if led.exists() else 0
    cmd = [sys.executable, str(ROOT / "tools" / "vlm_cast_check.py"),
           "--clip", str(clip), "--chunk", chunk, "--take", str(take)]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=3600)
    print(r.stdout[-1500:] if r.stdout else r.stderr[-600:])
    lines = led.read_text(encoding="utf-8").splitlines() if led.exists() else []
    rows = [json.loads(l) for l in lines[before:] if l.strip()]
    rows = [d for d in rows if d.get("chunk") == chunk]
    ok = sum(1 for d in rows if d["verdict"] == "OK")
    bad = sum(1 for d in rows if d["verdict"] == "MISMATCH")
    unst = sum(1 for d in rows if d["verdict"] == "UNSTABLE")
    return {"rows": rows, "ok": ok, "mismatch": bad, "unstable": unst}


def main() -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("--chunk", required=True)
    ap.add_argument("--take", type=int, required=True)
    ap.add_argument("--baseline", default="", help="already-rendered clip of the OTHER arm")
    ap.add_argument("--baseline-take", type=int, default=3,
                    help="take number the baseline clip belongs to (the checker keys its ledger row on it)")
    ap.add_argument("--max-wait", type=float, default=2400)
    args = ap.parse_args()

    OUTDIR.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    fn = None
    while time.time() - t0 < args.max_wait:
        names = [n for n in history_take(args.take) if n.startswith(args.chunk)]
        if names:
            fn = sorted(names)[-1]
            break
        time.sleep(30)
    if not fn:
        print("EXPERIMENT: no take-%d output for %s within %.0f min" % (args.take, args.chunk, args.max_wait / 60))
        return 1

    print("EXPERIMENT: %s landed as %s" % (args.chunk, fn))
    clip = pull(fn, OUTDIR / ("%s_t%02d.mp4" % (args.chunk, args.take)))
    if not clip:
        return 1

    print("\n--- experimental arm (take %02d) ---" % args.take)
    exp = measure(clip, args.chunk, args.take)
    base = None
    if args.baseline and Path(args.baseline).exists():
        print("\n--- baseline arm ---")
        base = measure(Path(args.baseline), args.chunk, args.baseline_take)

    row = {"chunk": args.chunk, "experiment_take": args.take, "file": fn,
           "exp": {"ok": exp["ok"], "mismatch": exp["mismatch"], "unstable": exp["unstable"],
                   "shots": [{k: r.get(k) for k in ("shot", "claimed", "observed", "verdict", "agreement")}
                             for r in exp["rows"]]},
           "baseline": None if not base else
                       {"ok": base["ok"], "mismatch": base["mismatch"], "unstable": base["unstable"],
                        "shots": [{k: r.get(k) for k in ("shot", "claimed", "observed", "verdict", "agreement")}
                                  for r in base["rows"]]}}
    with LEDGER.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(row) + "\n")

    print("\n=== VERDICT, %s ===" % args.chunk)
    if base:
        print("  baseline (take %02d): %d ok / %d mismatch / %d unstable"
              % (args.baseline_take, base["ok"], base["mismatch"], base["unstable"]))
    print("  experiment (take %02d): %d ok / %d mismatch / %d unstable"
          % (args.take, exp["ok"], exp["mismatch"], exp["unstable"]))
    print("  ledger row -> %s" % LEDGER)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
