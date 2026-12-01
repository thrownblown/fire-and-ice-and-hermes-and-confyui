# H3 community notes — 2026-11-28

Five threads Alex flagged, read through a real browser (web_extract refuses Reddit). Each entry says
what it claims, what it costs us to act on, and what we already have. Verdict first.

## 1. Longer video chains in H3 — the recipe is 5-frame overlap + Transfer Color

`r/StableDiffusion/1y9f9hy` (u/Rehablyte, 7-minute continuous example)

The post is a video, so the content is in the replies. The author's own summary:

> "honestly the workflow is so simple — standard h3 + **5 frame overlap** and **color matching** —
> nothing fancy."

- Color matching: automatic in studio.no.dev chains; **in ComfyUI it is the native `Transfer Color`
  node**. That is the fix for the colour drift we have been fighting on multi-shot chains.
- **Identity drift is still unsolved** and everyone in the thread says so: "by the end of the video
  she looks more like the sister of the woman at the beginning" — 7 minutes was "too long", and the
  author agrees.
- Ghosting/duplication is the known failure of the overlap: a cut from an over-the-shoulder close-up
  to a wide frame makes the 5-frame overlap ghost the previous shot. **Unanswered in the thread**,
  i.e. nobody has a clean fix.
- Seams are reported as drastically better than the earlier chain era.

**For us:** our motion-context pack pins 5/22/39/56-frame windows, which is this family. What we do
NOT do is `Transfer Color` between links — that is a cheap, native node and a candidate for the next
chain A/B. And our own finding (identity drift over long runs) is the known unsolved part, so treat
long chains as a last resort rather than the default.

## 2. PromptMaxxing: tag ONLY where ambiguous

`r/comfyui/1y9gmra` (u/oodelay)

The OP uses a local LLM to reformat prompts into the official `<Subject N>` / `<Picture N>` structure
and asks whether people really write like that. The consensus in the replies contradicts our editor's
current rule:

- `purelawan`: "The labels live in the definitions block … then the description is plain prose and
  **only says Subject 1 where it would be ambiguous. Tagging every noun reads badly and in my tests
  it didn't help.**"
- `RobertoPaulson`: "**Only a person or other character gets the `<subject x>` tag.** Anything else
  gets a plain description … your dialogue will leak less and be more accurate if you tag it
  properly."
- `SRhyse`: most Ref2VA problems are prompting problems, not model problems — structure matters, but
  over-tagging is not structure.

**For us:** our prompt editor binds references aggressively (it took S05-c01 from 5 to 20 `<Subject N>`
mentions). That is a *measurable* hypothesis, not a settled rule — and the community's answer is the
opposite. Worth an A/B: same chunk, same seed, "tag every reference" vs "tag people and the speaker
only", judged with the multi-sample reader.

## 3. RefPacks / RefCap: cache the encoded references

`r/comfyui/1y8nquy` (ComfyUI-RefPacks by BExplains; RefCap by AEmotionStudio)

- Bundles a character + voice + outfit into one `.safetensors`; no 8192-token limit; **handles the H3
  prompt formatting behind the scenes** (natural prompts, no `subject_definitions` /
  `retention_analysis` sections).
- `BilbaoBobbins` ran a Claude-driven comparison: **Native, RefPacks and RefCap produced byte-identical
  images** (pixel for pixel) at 640×960 and 1280×1920; only RefMod differed. So when you are not
  hitting input limits, these cost nothing in quality.
- The real win, per `Apprehensive_Sky892` and `tempedbyfate`: they **cache the encoded inputs**, so
  you stop re-encoding references on every generation. `crinklypaper` counters that encode is ~30 s.
- Sceptic view worth keeping: `boobkake22` — "if you're not hitting input limits, don't use these
  hacks … in exchange for lowering reliability and quality."

**For us:** we re-encode sheets **and** plates for all 494 chunks, and a 3-sheet chunk (S03-c01) costs
minutes. Caching encoded refs is a throughput win on a pass we run repeatedly. The 30 s counterpoint
does not apply — our cost is per *chunk*, not per session, over hundreds of chunks.

## 4. H3 Image pose transfer LoRA

`r/StableDiffusion/1y50mmr` (u/supermansundies) → `huggingface.co/supermansundies/Minimax-H3-Image-Pose-Transfer-Lora`

Trained with Fizgig because no H3-Image pose LoRA existed. "Still has issues here and there, but
worked well enough to be worth sharing." Workflow is in the HF repo.

**For us:** relevant the moment H3 Image carries our stills — pose transfer is exactly what character
sheets need (one identity, controlled angles/poses). Alex has said H3 Image is now in use for stills
that seed videos and for character sheets.

## 5. Uncensored H3 finetune: 10Eros-Max — which we already run

`r/StableDiffusion/1y8ju0u`

- Answer in the thread: `TenStrip/10Eros-Max`. "Eros is the best, but 1.0 is way different, needs a
  special workflow — try the last beta if you have issues."
- `LokkenJP/TenEros_Max_optimized_learned` — same model, **int8, slightly smaller**, plus text encoders
  and workflows.

**For us:** no action needed on the base — the 5090 already carries `h3/10Eros_Max_h3_8stepTURBO_beta6_int8`,
`…TURBO-hybrid_beta4_int8_convrot`, `…raw_beta7_int8` and more, i.e. we are on the recommended
finetune's beta line. Worth checking LokkenJP's int8 build only if we need the space.

## Related reading the threads surfaced (not yet read)

- `pi-H3: 2–4 steps without a VAE decoder` — a decode-free sampling route for H3 Image.
- `New H3-image VAE from ostris` — the fine-tuned native VAE.
- `MiniMax H3 X2 Detail VAE` — an earlier attempt, reported as a failure by its own author.
- `Steppe-H3-to-Flux.2` — latent-to-latent translator so H3-Image latents decode through Flux.2's VAE
  (see `docs/` note; the translator wins on `patch_fid`, has no clean win on every metric, and is the
  reason the H3-Image decode path is worth revisiting at all).
