import os
import subprocess

CN = "custom_nodes/ComfyUI-triXope"
REPO = "https://github.com/triXope/ComfyUI-triXope.git"
bits = []

if not os.path.isdir(CN):
    r = subprocess.run(["git", "clone", "--depth", "1", REPO, CN],
                       capture_output=True, text=True, timeout=900)
    bits.append("clone rc=%d %s" % (r.returncode, (r.stderr or r.stdout or "").strip()[-120:]))
else:
    bits.append("clone: already present")

# what is it actually shipping? (weigh it before letting it load)
bits.append("has_license=" + str(any(f.lower().startswith("licen") for f in os.listdir(CN))))
top = sorted(os.listdir(CN))
bits.append("top=%d entries" % len(top))
bits.append("sample=" + ", ".join(top[:14]))

size = 0
for root, dirs, files in os.walk(CN):
    for f in files:
        try:
            size += os.path.getsize(os.path.join(root, f))
        except OSError:
            pass
bits.append("size=%.1f MB" % (size / 1e6))

req = os.path.join(CN, "requirements.txt")
if os.path.exists(req):
    txt = open(req).read().strip().splitlines()
    bits.append("requirements=%d: %s" % (len(txt), " | ".join(txt[:12])))
else:
    bits.append("requirements=absent")

# the two nodes that overlap our own work
for fn in ("h3_latent_upscale.py", "core.py", "film_auteur_camera.py"):
    p = os.path.join(CN, fn)
    bits.append("%s=%s" % (fn, os.path.exists(p)))

result = "TRIX| " + " | ".join(bits)
