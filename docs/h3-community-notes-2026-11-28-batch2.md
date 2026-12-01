# H3 community notes — batch 2 (2026-11-28)

Eight more threads. Verdict first, then the evidence. Ordered by what it costs us to ignore.

## 1. Our 4-step turbo LoRA is a prime suspect for the cast bleed

`r/comfyui/1y4aqaz` — "H3 Ref2V with 3 subjects swapped at once, how are you keeping the refs from leaking?"

This is our exact configuration: **three references at once, ref2va int8_convrot, one 5090.** Their runs:

| run | MP | steps | total | result |
|---|---|---|---|---|
| R1 | 0.40 | 4 + turbo LoRA | 7:26 | **bad — human hands showed through** |
| R2 | 0.60 | 20 | 43:18 | held up, no human parts left |

- `Nepleron_lab`: "**turbo LoRAs always blur the boundary attention and let original hands bleed back in**."
- `purelawan`: the 4-step setup leaks source texture; what worked was the **8-step acceleration LoRA
  (`H3_Ref2VA_Acc_8step`) at 8 steps, shift 12:3, euler** — clean subject, ~440 s for 768×1344 on a
  5090 versus ~990 s at 20 steps. Cheaper AND cleaner.
- Writing the **arrival timeline into the prompt** mattered: "the other 2 walk in around 1.2–2.3 s …
  in R2 they walk in on time."
- Overlapping subjects held in R2; but "over a 260-frame clip the attention still slowly mixes
  similar-looking subjects".
- The **reference video gets its own canvas** (768 short edge, capped at 768×1344) regardless of the
  MP setting — the node does not scale it with your resolution choice.
- VRAM: **~31.8 GB at 0.4 MP** with 3 refs + ref video. Our 5090 sits at 0.5 GB free.

**We run `minimax_h3_ref2v_turbo_4step_v0.1_comfyui_bf16` at 4 steps.** Every symptom we have measured
— extra people in shots the ledger says hold one, cast bleeding between subjects — is what this thread
attributes to the turbo path. The 8-step acc LoRA is a concrete, cheap A/B on a 3-sheet chunk
(S03-c01), and it is the single highest-value change on this page.

### RESULT — measured 2026-11-28. The turbo LoRA IS the bleed in the dialogue case, but it is NOT a general fix

**Run 1 (S03-c01, 3 sheets, two speakers, one shot per person).**

| arm | shot 00067 | shot 00068 | shot 00069 | result |
|---|---|---|---|---|
| turbo 4-step (take 03) | claims 1, shows **2** [5/5] | claims 1, shows **2** [5/5] | claims 1, shows 1 [5/5] | 2 of 3 bleed |
| acc 8-step (take 04) | claims 1, shows **1** [5/5] | claims 1, shows **1** [5/5] | claims 1, shows 1 [5/5] | **3/3 OK** |

Confirmed by eye as well as by the reader — side-by-side montage at `runs/experiments/ab_S03-c01.jpg`,
row 1 and row 2 each drop from two figures to one. Verdict row: `runs/experiments/vlm_ab.jsonl`.

**What this does and does not prove.** It proves the turbo path was bleeding the second subject into
one-person shots, and that the 8-step acceleration LoRA stops it at the same seed on a genuine
three-reference chunk. It does NOT prove the right speaker is in frame: the ledger records the per-shot
COUNT (1/1/1), the chunk's cast (Juliana, Nekron, envoys) and its speakers (JULIANA, NEKRON) but no
per-shot identity — so identity assignment remains unverified and would need per-shot cast data. Also
n=1 chunk, and 8 steps costs real time: the take-04 render ran for tens of minutes where the 4-step arm
took a few.

**Run 2 — three more multi-sheet chunks, same seeds, and the fix does NOT generalise:**

| chunk | sheets | turbo 4-step | acc 8-step | winner |
|---|---|---|---|---|
| S03-c01 | 3 | this run 1 ok / 2 mismatch | **3 ok / 0 mismatch** | **8-step** |
| G02-c01 | 2 | 0 ok / 2 mismatch | 1 ok / 1 mismatch | 8-step (partial) |
| S11-c12 | 2 | **1 ok / 0 mismatch** | 0 ok / 1 mismatch (claims 2, shows 3) | **turbo** |
| S25-c10 | 2 | 0 ok / 3 mismatch | 0 ok / 3 mismatch (5 vs 1 in every shot) | tie — both wrong |

Two favour the 8-step LoRA, one favours turbo, one is a tie. **My first write-up ("the turbo path was
the bleed") was over-confident from n=1, and the confirmation runs refuted it** — which is what they
were for. The 8-step acceleration LoRA is not a drop-in improvement.

**What the failures actually look like.** S25-c10 is the informative one: it claims **1 person per shot**
and renders **5 in all three shots, identically in both arms** — and its ledger entry shows the reason
is not the LoRA at all. `people_count [1,1,1]`, `stamped_names [DARKWOLF, LARN]`, `cast Larn, Teegra,
Darkwolf, Nekron`, **`speakers []`** (no dialogue), location "Ice Peak, dragonhawks, lava". A
four-character action beat whose per-shot claim says one person, with two sheets attached, renders the
cast it is given. That is the mechanism we found before — **the cast follows the audio/sheets, not the
per-shot claim** — and no LoRA choice addresses it.

**A measurement hole found on the way (and fixed).** `shot_midpoints()` uses the SOURCE shot boundaries
from `shots.jsonl`, but a chunk is a clamped render of them (our cap is 15 s). S11-c12's single source
shot runs ~42 s, its midpoint computes to 21.33 s, the clip is 15.08 s — so ffmpeg seeked past the end
and returned NO_FRAME with no explanation. Scope: **24 of 494 chunks (5%)** have a source shot exceeding
the clamp, and 10 chunks already carry NO_FRAME rows in the take-3 corpus (their verdicts measured
nothing). `tools/vlm_cast_check.py` now probes the clip duration and clamps sample times into range, and
says so when it does. Note the residual weakness: for those chunks the sample lands at the clip's tail
rather than the shot's midpoint, so their verdicts are valid but weaker.

**Run 3 — the EDITOR stage, which is the biggest lever found so far.**

S25-c10 again, same LoRA, same 8 steps, **same seed 651565165** as take 04 — the only change is `--edit`
(the composed prompt goes through the editor before queueing). This is the first take in the project
that renders an edited prompt.

| arm | shot 01208 | shot 01209 | shot 01210 | result |
|---|---|---|---|---|
| take 04 raw writer | shows **5** | shows **5** | shows **5** | 0 ok / 3 mismatch |
| take 05 edited | shows **2** | shows **1** | shows **1** | **2 ok / 1 mismatch** |

What the editor changed, and why it is the right lever: it removed the unbound plural (`"the figures"`
×2 → ×0) and made **each shot declare a single subject in frame** (`[Shot 1] <Subject 1> is in frame…`),
which is exactly what the 1-person-per-shot claim needed. No LoRA swap moved this chunk at all — both
arms rendered five — so the party was a prompt defect, not a sampling one.

Caveat: the editor picked `<Subject 1>` for all three shots, and the ledger records a per-shot COUNT
without a per-shot IDENTITY. Shot 01208 still shows 2 (and the second figure is reported "unclear"), so
the count is right in 2 of 3 and the casting remains unverified. A clean count result confirms the
editor fixes the **count**, not that the right character appears per shot.

**Run 4 — the editor across six chunks of the cast-vs-claim class. 3 wins, 3 ties, 0 losses.**

take 06 = take 03 + `--edit`, nothing else (same seed, same turbo/4-step LoRA, same sheets/plate/audio).

| chunk | take 03 raw writer | take 06 edited | outcome |
|---|---|---|---|
| S02-c01 | 0 ok / 3 mismatch | 0 ok / 3 mismatch | tie |
| S03-c01 | 1 ok / 2 mismatch | **3 ok / 0** | editor wins |
| S05-c01 | 0 ok / 2 mismatch | **1 ok / 1** | editor wins |
| S06-c07 | 1 ok / 2 mismatch | 1 ok / 2 mismatch | tie |
| S07-c01 | 0 ok / 3 mismatch | **2 ok / 1** | editor wins |
| S09-c04 | 3 ok / 0 mismatch | 3 ok / 0 mismatch | tie |

**Zero losses** — unlike the LoRA swap, which lost a chunk. Against S25-c10's 5→1 it is the strongest
lever we have measured, and it never made anything worse on this sample. The dense-tagging worry from
the community thread is also answered here: the editor raised subject mentions in all six (×2→×5–12)
and nothing regressed, so density alone is not harmful on this evidence.

**The residual failures changed shape, which is the useful part.** After the editor, 5 of the 7
remaining bad shots are the SAME kind: `claims 0, shows 1` — one lone figure in a shot the ledger says
holds nobody. Not crowds; a single extra body in an empty shot. That is a much more specific target
than "extra people".

**Fleet profile (the 697 take-3 mismatch rows), for scale:**

| shape | rows | share |
|---|---|---|
| overshoot (shows more than claimed) | 352 | 51% |
| **undershoot (shows FEWER than claimed)** | 238 | 34% |
| claims 0, shows 1 | 64 | 9% |
| claims 0, shows 2+ | 43 | 6% |

Two conclusions fall out. First, the corpus is not uniformly "too many people" — a third of mismatches
are the model rendering FEWER than claimed, which no amount of crowd-suppression addresses. Second,
`people_count` is a VLM's reading of the SOURCE 1983 frames, which are full of crowds, extras and
background figures the remake may not want at all: part of both the over- and under-shoot is the ledger
disagreeing with the intent, not the render failing. That distinction needs deciding before the counts
are treated as a pass/fail gate.

54 chunks carry at least one `claims 0, shows 1` shot (G01-c04, G01-c14, G02-c02, G03-c03…), which makes
it the most tractable next target.

## 2. Motion-Context v0.8 — a pack we already run, upgraded for our exact problem

`r/StableDiffusion/1y7x3a3`

"Make your chain at a resolution your card can handle, then upscale the whole thing with **seamless
joins**." The headline feature is **Chain Upscale**: each clip is refined with **the previous clip's
finished upscale locked into its head**, so detail carries across the cut instead of each upscale
inventing its own detail and reopening the join.

- upscale + refine + decode + encode in one node, one clip per run
- **decodes straight to disk**, so a 4x clip never has to fit in RAM (what makes big upscales possible
  on low VRAM)
- resumable; a redone clip marks the next one stale
- built-in player: markers at every join, frame stepping, join looping, slow motion
- H.264/H.265/ProRes, GPU encode on NVIDIA with CPU fallback; movie joined by stream copy

Needs two extra repos to run as-is: `NikoDemon80/ComfyUI-Image-Oasis` (viewer node) and
`bbaudio-2025/Comfyui-MMH3-UltimateUpscale` (ported upscale code).

**We already run this pack** (its nodes are on the 5090) but an older version. v0.8 is aimed directly at
our problem — joins reopening, long chains, and upscaling without destroying continuity.

## 3. H3-Image VAE: why it is weak, and what is NOT the fix

`r/StableDiffusion/1y4xndx` (H3-VAE-MT) and `1y3tdzk` (H3 Image advocacy thread)

- The root cause, from the advocacy thread: other image models "have much better VAEs tailored for
  image generation whereas **the H3 VAE is based on the requirements of a video model where compression
  needs to be very high**, leading to less detail and it shows."
- H3-VAE-MT is a decoder-side fine-tune (encoders frozen, latent space preserved) to reduce
  audio-visual degradation across 5–10 encode/decode rounds. **The author of the announcement notes it
  would make no difference to long continuation videos, because motion-context chains use the latent
  directly without encoding/decoding.** And a commenter who tested it concluded "native is better".
- High-resolution trick from the advocacy thread: generate at 16 MP and downscale to 8 (4K), because
  "generating at 8, 10, 12 or 16 MP doesn't make a huge difference on time or resources".

**So: skip H3-VAE-MT.** Our chains are latent-level, where it cannot help, and its own thread rates it
below native. The image-decode fix remains the Steppe→Flux.2 translator (previous notes).

## 4. H3 Image "crunchy hair" — a tested fix we can apply to sheets today

`r/comfyui/1y3mbd6` — A/B tested against stock nodes, for character-sheet generation specifically.

- The **official ComfyUI template (euler, simple, 6 steps) is not the fix** — it produces the same
  over-sharpened crunchy look, and "6 steps is correct for the model".
- Swapping euler for `dpmpp_2m` or `res_multistep` **breaks the picture completely**.
- What the community found: **LCM + simple**; sampling at drastically higher resolution then
  downscaling; and an "empty image" pass to break the crunch — with the author's preferred combination
  being **euler for 1 step with the blank, then LCM for the remaining 5** ("Euler 1 + LCM 5").
- Counterpoint worth keeping: taken too far (blank on every step) it goes plasticky and artificial —
  "better to have a sharper image and soften in post".
- Full tables + stock-node workflow JSONs: `pixlstash.dev/minimax-h3-image.html`.

**Our sheets and plates are the references everything else is built from**, so this is high leverage
even though it is an image-model setting: one sheet regenerated both ways at a fixed seed is a
watchable test.

## 5. A published Krea2 prompting SKILL — closest sibling to our own skill

`r/StableDiffusion/1y2ncnz` + `r/comfyui/1y2n7g7` → `github.com/rakshazi/krea2-prompting`

Targets **Krea 2 Turbo** (our sheet/plate model). Structure: `SKILL.md` + routed references —
`photoreal.md` (camera/lens/film/light/texture), `krea2-core.md` (poster text, speech bubbles, staged
props, **character replacement, character consistency**, composition modules, **negative families**,
resolution table, reference reverse-engineering), `reference-images.md` (**Picture N prompts, the 0.25
layout split**, reference-sheet rules, failure table), `inpainting.md`, `poses.md` (**11-field pose
schema**, staged props).

Why it is worth mining rather than dismissing:
- `purelawan` on its design: "the *table of tested traps that points at the right reference* is the part
  that makes this actually useful for an agent. Most prompt skills dump everything into one file and the
  model blends advice that contradicts itself. **Routing to inpainting.md only when there's an existing
  picture is smart.**"
- On props vs body: keep a clear distinction — either `hand_position` with an open palm plus the object
  described in prose, or the object entirely separate. That is the same lesson we learned the hard way
  ("her hands are empty and hold nothing").
- It carries a **negative families** section — worth reading against our own finding that prohibitions
  are ignored on H3, since Krea2 is a different model and may behave differently.

## 6. FF-LF2V in practice — for the "audio + ff-lf2v + refs" mode

`r/StableDiffusion/1y0qhon`

- FL2V is reported as **better quality because the base model outputs cleaner video than the reference
  model** — and "people fixed that issue with the hybrid model and other fine-tunes".
- FL2V gives **better control over appearance**: "with a reference model and workflows your reference
  photos are only a guide and the model can and will drift." That is the argument for anchoring frames
  rather than trusting refs — the same conclusion our own continuity work reached.
- You do not need a second model for the two images: MMH3 itself can generate them (ref→img workflow),
  and **one** image is legal in FL2VA ("wing it") — but a single image "will start degrading after about
  **45 seconds**".
- `I2VA` = first frame, `L2VA` = last frame, `FL2VA` = both (official guide — we already hold it at
  `docs/h3-official/VIDEO_PROMPT_WRITING_GUIDE_base_en.md`).

**Consequence for us:** keep chunks well under 45 s (we already cap at 15 s), and treat FL2V's appeal as
control, not fidelity — the hybrid finetunes are what close the fidelity gap.
