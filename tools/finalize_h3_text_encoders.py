import json
import os
import urllib.request

# The installer downloads to <name>.part and renames only on success — otherwise a half-transfer
# looks like a model. Verified against the remote Content-Length, renamed with os.replace (atomic).
JOBS = [
    ("models/clip_projections/minimax_h3_32b_pk_ridge_qwen3.5_9b.safetensors",
     "https://huggingface.co/Alissonerdx/TE-PK-Minimax-H3/resolve/main/qwen3.5/minimax_h3_32b_pk_ridge_qwen3.5_9b.safetensors"),
    ("models/clip_projections/minimax_h3_32b_pk_ridge_qwen3.5_2b.safetensors",
     "https://huggingface.co/Alissonerdx/TE-PK-Minimax-H3/resolve/main/qwen3.5/minimax_h3_32b_pk_ridge_qwen3.5_2b.safetensors"),
    ("models/text_encoders/qwen3.5_9b_int8_convrot.safetensors",
     "https://huggingface.co/Comfy-Org/Qwen3.5/resolve/main/text_encoders/qwen3.5_9b_int8_convrot.safetensors"),
]

bits = []
for dest, url in JOBS:
    part = dest + ".part"
    if os.path.exists(dest) and os.path.getsize(dest) > 1024:
        bits.append(os.path.basename(dest) + "=already-final")
        continue
    if not os.path.exists(part):
        bits.append(os.path.basename(dest) + "=no-part")
        continue
    have = os.path.getsize(part)
    try:
        req = urllib.request.Request(url, method="HEAD")
        with urllib.request.urlopen(req, timeout=30) as r:
            want = int(r.headers.get("Content-Length") or 0)
    except Exception as e:
        want = -1
        bits.append(os.path.basename(dest) + "=head-failed:" + type(e).__name__)
    if want > 0 and have == want:
        os.replace(part, dest)
        bits.append(os.path.basename(dest) + "=DONE %dMB" % (have // 1000000))
    else:
        bits.append("%s=%d/%d MB (still running)" % (os.path.basename(dest), have // 1000000, want // 1000000 if want > 0 else -1))

result = "FINAL| " + " | ".join(bits)
