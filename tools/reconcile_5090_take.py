#!/usr/bin/env python
"""Reconcile a render pass against what is ACTUALLY on the 5090, and reopen the missing ones.

A ComfyUI queue lives in memory. When the box restarts (or ComfyUI is reloaded) the pending jobs
vanish, `/history` is wiped, and the output files survive on disk — so a state file that says
"queued" is a claim, not evidence. This probes each queued chunk's expected take-03 filename through
/view and reports:

  present  — the file is there (whatever /history says), so the pass really did render it
  missing  — never rendered or lost; the chunk is UN-QUEUED in the state file so the queue driver
             picks it up again on its next run

    .venv/Scripts/python.exe tools/reconcile_5090_take.py --take 3
    .venv/Scripts/python.exe tools/reconcile_5090_take.py --take 3 --dry-run
"""
from __future__ import annotations

import argparse
import json
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(r"E:/FNI")
COMFY = "http://100.104.7.72:8188"


def state_path(take: int) -> Path:
    return ROOT / "runs" / (("yolo3_state.json" if take == 2 else "yolo_t%02d_state.json" % take))


def expected(take: int, cid: str, seed: int) -> list[str]:
    return ["%s_audioOnly_t%02d_s%d_00001_.mp4" % (cid, take, seed),
            "%s_audioOnly_t%02d_00001_.mp4" % (cid, take)]


def exists(fn: str, timeout: float = 12.0) -> bool:
    url = "%s/view?filename=%s&subfolder=video&type=output" % (COMFY, fn)
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return r.status == 200
    except urllib.error.HTTPError:
        return False
    except Exception:  # noqa: BLE001
        return False


def main() -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("--take", type=int, default=3)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    p = state_path(args.take)
    st = json.loads(p.read_text(encoding="utf-8"))
    chunks = st.get("chunks", {})
    todo = [(cid, v) for cid, v in sorted(chunks.items()) if v.get("queued")]
    print("take %02d: %d chunk(s) marked queued in %s" % (args.take, len(todo), p.name))

    present, missing = [], []
    for i, (cid, v) in enumerate(todo, 1):
        seed = v.get("seed") or 0
        if any(exists(fn) for fn in expected(args.take, cid, seed)):
            present.append(cid)
        else:
            missing.append(cid)
        if i % 50 == 0:
            print("  ... %d/%d probed (present %d, missing %d)" % (i, len(todo), len(present), len(missing)), flush=True)

    print("\n  present on the 5090 : %d" % len(present))
    print("  missing (will re-queue): %d" % len(missing))
    if missing:
        print("  first missing:", ", ".join(missing[:8]))

    if args.dry_run:
        print("\ndry run — state file untouched")
        return 0
    for cid in missing:
        v = chunks[cid]
        v["lost"] = v.pop("queued", None)      # keep the timestamp as the record, drop the claim
        v["requeued"] = None
    st["chunks"] = chunks
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(st, indent=1), encoding="utf-8")
    tmp.replace(p)
    print("\nun-queued %d chunk(s) in %s — the queue driver will pick them up" % (len(missing), p.name))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
