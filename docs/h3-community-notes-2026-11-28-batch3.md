# H3 community notes — batch 3 (2026-11-28)

Nine threads. The ledger (`docs/h3_reddit_threads.md`) carries the one-line takeaways; this file keeps
the detail. Verdict first.

## 1. Prohibitions still do nothing — and the thread offers the levers that work

`r/StableDiffusion/1xyiigi` — "Minimax H3-videos keep adding nonsense voices and music, how to avoid?"

Alex's link was a comment inside this thread. It is the same defect our own skill records, described by
people who have never seen our notes:

- `LadyZaryss`: "It's **pink elephant syndrome**. 'Don't think of pink elephants no matter what'
  naturally makes you think of pink elephants. You have to phrase in the **positive** not the negative.
  So instead of *the subject doesn't talk* (now you have mentioned talking, which makes it more likely)
  say *the subject remains silent*. Also try giving the subject something to do when they're not
  speaking."
- `Traditional-Squash36`: "minimax doesn't respond well to 'no voices' — prompt the scene like
  *Soundscape: birds tweeting in the silence* so it has a positive direction to try create." Also:
  `non_diegetic_music: N/A` is their way of handling the music field.
- `MajesticInnerWild9`: "Have the person do something instead of just being quiet: *person is doing
  normal rhythmic continuous breathing.*"
- `costaman1316`: quoting the spoken line with **no leading or trailing spaces** helps.
- `ChubbyLilWolfsAlpha`: disconnect the audio VAE (blunt, but it stops generated audio entirely).
- `Slight-Living-8098` built the hard lever: **`github.com/badgids/ComfyUI-H3-ExactAudioLock`** — "the
  only way to truly prevent it is to lock the audio latent with your own audio."

**For us:** our measured rule ("write the constraint as a description of the wanted frame") is confirmed
by a second, independent community. Two levers here are new to us: the *action instead of silence*
formulation for non-speaking beats, and an **audio-latent lock** — which matters because our pipeline
reuses the ORIGINAL film audio and any node that pins it harder is worth evaluating.

## 2. Krea2TextEncoder for reference-based generation

`r/StableDiffusion/1xyixro`

`ComfyUI-Krea2TextEncoder` + Krea 2 Turbo extracts the vision/text embeddings into conditioning before
sampling, so the reference adds **zero sampling overhead** and the prompt needs far less scene
description. Caveats from the replies: it takes *everything* from the reference rather than a chosen
element (`fauni-7`, whose workaround is to apply the ref for only a few steps); `lamardoss` runs two
prompt enhancers in series — one reads the image and writes a prompt, the second rewrites that prompt —
for real variations from a fixed reference, at the cost of a few seconds per run.

## 3. Cel animation → lifelike photo (the one that matters most for us)

`r/StableDiffusion/1xyheta` — "H3 image is pretty good at converting anime images to lifelike photos"

"Rendered at **16MP and downscaled to 4MP, LCM/simple x 6 steps**." The author confirms composition was
"quite close" to the originals and that changes can simply be prompted. That is:
- the same recipe the crunchy-hair A/B landed on (LCM + simple, sample high, downscale), and
- **exactly the transformation this project needs** — 1983 cel frames → the live-action 80s look the
  technicolor direction asks for.

Our earlier naive technicolor attempt failed because FL2VA pinned the source cel frames. This says the
image model, not the video model, is where the restyle should happen — then the restyled still becomes
the reference/first frame for the video pass.

## 4. Game art → realistic with one reference

`r/StableDiffusion/1xy8p5i`. "It's not about the workflow; it's basic with one reference… you need to
tell the model what's required of it and describe the style and scene. The more changes, the more
difficult it is to coordinate." The author points at an **official prompt system for an LLM to convert a
request into the correct prompt** (MiniMax-AI GitHub) — the same shape as our editor stage, shipped by
the model's authors. "Doesn't even have to be 16MP, 8 is enough."

## 5. Emotion study

`r/StableDiffusion/1xxv9qc`. Same character across a wide emotional range, "from a much larger set of AI
acting tests… for my film projects", each beat rendered as many takes with subtle micro-expression
variation. No technique to steal; the useful signal is that a large take count per performance beat is
normal for people doing this seriously.

## 6. PixlStash 2.0 — character sheets, dataset selection and LoRA training in one box

`r/StableDiffusion/1xxv2au`. Same author as the crunchy-hair A/B tests. The interesting mechanism is
under the hood: an image database that already computes **facial-likeness pairs across the whole
library**, so finding a consistent dataset for a character LoRA "comes practically for free". Runs as a
desktop app or a self-hosted server (pip/docker) with a web UI, and absorbs ComfyUI output.

**For us:** relevant when roster consistency moves from "one good sheet per character" to trained
per-character LoRAs — the clustering is the part that is normally painful.

## 7. LTX audio nodes inside H3 for lip-sync

`r/StableDiffusion/1xxjvdk` — workflow included.

"MM H3 is not very good at lip-syncing, but you can use **LTX nodes to bundle the audio into the latent
before it generates the video**. The result is as good as LTX with lip-sync and you get the H3 quality —
best of both worlds." And: give the LTX nodes an audio file plus a person reference and "even without a
prompt the AI will auto lipsync to whatever is in the audio".

Counterpoint from `roychodraws`: it is only bad if the dialogue is not prompted — "use whisper and add a
replace-text node for the prompt and it's fine."

**For us:** lip-sync against the ORIGINAL film audio is a first-class requirement, so this is the most
directly useful technique in the batch after §3.

## 8. H3 Image (Edit): label the items in your references

`r/StableDiffusion/1xx8as5`. The most useful part is a pointer: the **GitHub** repo
(`github.com/MiniMax-AI/MiniMax-H3-Image`) has far more worked examples than the HuggingFace page,
including the prompts used for reference images. Two concrete findings:
- text in a reference image was being reproduced as lineart until the item was **labelled** — labels
  told the model what the region was for;
- the model copies the reference's **pose**; changing the empty latent's aspect ratio away from the
  reference's stopped that (a workaround, acknowledged as such by the author).

## 9. Kijai's preview VAE

`r/StableDiffusion/1xxflum` — a `vae_approx` preview VAE for H3 Image (Model Preview Override),
`Kijai/MiniMax-H3-experimental` discussions/68. Cosmetic and speed only: cheap in-progress previews; the
final decode is unchanged.
