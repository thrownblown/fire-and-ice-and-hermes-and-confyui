"""Install the H3 text-encoder substitution pack on the 5090, without restarting ComfyUI.

Run this ON the render box through tools/5090_exec.py --front --file.

Why this shape:
  * the box has no SSH, but GODMT_Exec runs Python inside the ComfyUI process, so the install is a
    remote-exec job — and it must be --front, or it queues behind every pending render;
  * it only ever WRITES FILES: clone, pip, mkdir, download. Nothing takes effect until ComfyUI
    restarts, so this can run while a pass is rendering without disturbing it;
  * the box can reach huggingface.co directly, so multi-GB encoders are fetched there rather than
    pushed from mh370;
  * the heavy encoder download is backgrounded and polled by size (tools/5090_exec.py --poll),
    because a single exec job will not survive a 10 GB transfer.
"""
import json
import os
import shutil
import subprocess
import sys

REPO = "https://github.com/alisson-anjos/ComfyUI-H3-Text-Encoders.git"
CN = "custom_nodes/ComfyUI-H3-Text-Encoders"
HF = "https://huggingface.co/Alissonerdx/TE-PK-Minimax-H3/resolve/main"
ENC = "https://huggingface.co/Comfy-Org/Qwen3.5/resolve/main/text_encoders"

# keys are small (20-275 MB): take both, so the A/B can pick per scene
KEYS = {
    "models/clip_projections/minimax_h3_32b_pk_ridge_qwen3.5_9b.safetensors":
        "%s/qwen3.5/minimax_h3_32b_pk_ridge_qwen3.5_9b.safetensors" % HF,
    "models/clip_projections/minimax_h3_32b_pk_ridge_qwen3.5_2b.safetensors":
        "%s/qwen3.5/minimax_h3_32b_pk_ridge_qwen3.5_2b.safetensors" % HF,
}
# the encoder itself is the big one; 9B int8 keeps the same tokenizer as native 32B (their docs put
# same-tokenizer Qwen 3.5/3.8 first for crisp dialogue, which is what this film is made of)
ENCODERS = {
    "models/text_encoders/qwen3.5_9b_int8_convrot.safetensors":
        "%s/qwen3.5_9b_int8_convrot.safetensors" % ENC,
}

steps = []
if not os.path.isdir(CN):
    r = subprocess.run(["git", "clone", "--depth", "1", REPO, CN],
                       capture_output=True, text=True, timeout=600)
    steps.append("clone rc=%d %s" % (r.returncode, (r.stderr or r.stdout or "").strip()[-140:]))
else:
    r = subprocess.run(["git", "-C", CN, "pull", "--ff-only"], capture_output=True, text=True, timeout=300)
    steps.append("pull rc=%d %s" % (r.returncode, (r.stdout or "").strip()[-80:]))

os.makedirs("models/clip_projections", exist_ok=True)
steps.append("clip_projections=%s" % os.path.isdir("models/clip_projections"))

req = os.path.join(CN, "requirements.txt")
if os.path.exists(req):
    r = subprocess.run([sys.executable, "-m", "pip", "install", "-r", req],
                       capture_output=True, text=True, timeout=900)
    steps.append("pip rc=%d %s" % (r.returncode, (r.stderr or r.stdout or "").strip()[-160:]))
else:
    steps.append("pip: no requirements.txt")

st = shutil.disk_usage(".")
steps.append("disk free=%.1f GB" % (st.free / 1e9))

# start the downloads detached so the exec job can return
started = []
for dest, url in list(KEYS.items()) + list(ENCODERS.items()):
    if os.path.exists(dest) and os.path.getsize(dest) > 1024:
        steps.append("%s already present" % os.path.basename(dest))
        continue
    log = "/tmp/dl_%s.log" % os.path.basename(dest)
    p = subprocess.Popen(["nohup", "curl", "-sL", "--fail", "-o", dest + ".part", url],
                         stdout=open(log, "w"), stderr=subprocess.STDOUT, start_new_session=True)
    started.append({"file": os.path.basename(dest), "pid": p.pid, "url": url})

steps.append("downloads started: %d" % len(started))
result = " | ".join(steps) + "\n" + json.dumps(started, indent=1)
