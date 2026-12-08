# H3 Reddit Threads — index of relevant r/StableDiffusion reading
<!-- spicy-ok: the index quotes Reddit thread titles verbatim from the sources -->

Purpose: a running index of community threads that inform the FNI H3 pipeline. Each entry:
link, why it matters, and the concrete takeaway. Per-thread digests go in their own
`docs/*_thread.md`; this is the map.

Status legend: [READ] digested in a separate doc · [TODO] known useful, not yet pulled.

**Machine catalog: `docs/reddit-threads.jsonl`** (139 rows) — one record per thread mentioned
anywhere in `docs/*.md`: id, subreddit, title, url, author, score, num_comments, created_utc,
`status` (read | todo), the digest docs that carry it, and `mentioned_in`. Rebuild it after any
research pull with `.venv/Scripts/python.exe tools/build_reddit_catalog.py` (public arctic-shift
API, no key). Status is derived from where the id appears, so the catalog cannot drift from the
digests the way this hand-written map did.

Last full re-review: 2026-10-31 → 2026-11-04 (`docs/h3_reddit_research_2026-11-04.md`; the
2026-10-12 sweep is `docs/h3_repull_2026-10-12.md`).

---

## [READ] "Minimax h3 veterans (share your wisdom)"
- https://www.reddit.com/r/StableDiffusion/comments/1x34suo/minimax_h3_veterans_share_your_wisdom/
- Digest: `docs/h3_veterans_thread.md` (re-pulled 2026-10-12 — 35 comments; see Re-pull section)
- Takeaway: seed instability → restart ComfyUI first; don't use the 4-step turbo LoRA at
  strength 1.0 for ref2video (full steps, or 0.4 strength); `max` ref_image_size for identity;
  say what you want not what you don't; state lip/hand behavior or H3 invents it. NEW 10-12:
  possible Comfy 0.35 adherence regression; gen-longer-than-ref makes H3 sing in the tail.

## [READ] "How much VRAM does H3 need? Less than you might think"
- https://www.reddit.com/r/StableDiffusion/comments/1vz2n7y/how_much_vram_does_h3_need_less_than_you_might/
- Digest: `docs/h3_repull_2026-10-12.md` §4. DORMANT (last comment 2026-08-30). Zironic's
  `H3 Memory Optimization` (fit long/hi-res video in VRAM) + `H3 Sparse Attention` (speed) nodes;
  50% attention budget suffices; int8 fine. Relevant to the 4090/5090 split.

## [READ] "Can Qwen Image 2.1 replace multi-stage turnaround?" (1wmgbx9)
- https://www.reddit.com/r/StableDiffusion/comments/1wmgbx9/can_qwen_image_21_replace_multistage_turnaround/
- Digest: `docs/qwen21-turnaround-thread.md`
- Takeaway: Qwen Image 2.1 (7B DiT) holds 4-panel layout + identity coherence 44/44 in
  one T2I pass (~47s on a 3090) — but prompt-only fails framing (dwarfism, camera-distance
  drift, shin cropping). No prompt lever for camera distance/bounding boxes. Cheap wins:
  vertical 3:4/2:3 panels per quadrant, mandatory seed-hunting. Decouple medium emulation
  (style = post-pass, not in the sheet prompt). Directly relevant to FNI's identity-sheet
  work + the edit-model framing fix.

## [READ] Character-sheet 3-way — Krea2 vs Qwen 2.1 vs MiniMax H3 (video App5Rhnn-K0)
- https://www.youtube.com/watch?v=App5Rhnn-K0
- Digest: `docs/charsheet-krea2-qwen21-h3-comparison.md`
- Takeaway: Qwen 2.1 = best identity-holding (face closest to ref); MiniMax H3 = best
  sheet layout but face drifts every time; Krea 2 = mid, turnaround layout. Two cheap
  fixes: full-body reference (head-shots drift women into swimsuits — the Teegra failure)
  and check megapixels before debugging a stalled Qwen job. Sato Dive's H3 sheet workflow
  has style presets (realistic/anime/3D-Pixar/preserve-style).

## [READ] "Mini Video Editor / timeline node for H3 extend"
- https://www.reddit.com/r/StableDiffusion/comments/1wmj6xr/mini_video_editor_timeline_node_for_h3_extend/
- Digest: `docs/h3_repull_2026-10-12.md` §3. obvpm timeline workflow (extend/prepend/bridge/
  cut/loop/upscale) + YouTube tutorial. Refmods can be wired in and referenced by name; clip
  bridging is unreliable; heavy VRAM staging. Correct repo: github.com/chanon/comfyui-obvpm-timeline.

## [READ] Character consistency — sparkleriley "part 2" + portable identity
- https://www.reddit.com/r/StableDiffusion/comments/1wycwqr/minimax_h3_character_consistency_part_2/
- https://www.reddit.com/r/StableDiffusion/comments/1vyymwj/minimax_h3_portable_character_consistency_via/
- Digest: `docs/h3_repull_2026-10-12.md` §5–§6. Part 2 = source of the turbo-LoRA-deep-fries-
  audio rule. Portable identity = the `omnichar/ComfyUI-Omnichar` `.char` node (Comfy workflows
  for FLUX + H3), adjacent to our refmod workstream.

## [READ] "Minimax H3 Refmod Workflow" (1x4auud)
- https://www.reddit.com/r/StableDiffusion/comments/1x4auud/minimax_h3_refmod_workflow/
- Dainamo's two-workflow refmod setup. Mined 2026-10-12; JSONs saved to `explore/refmod-wf/`
  (MH3_Refmod_train_WF.json + MH3_Refmod_WF.json); full recipe folded into the fni-h3-pipeline skill.
- Takeaway: `H3RefModCreateFromFolder` (ComfyUI-MiniMaxH3Mod / Luisacaotica) bakes images +
  optional voice (ceiling 30s) into a `.refmod`; apply via `MiniMaxH3RefModsLoader`/`Apply`.
  Community stack: Singularity ref2va UNet, qwen3vl-32b nvfp4 text encoder, Spectrum forecast
  node (0.5 blend ≈ half gen time, not with turbo LoRA), taeh3 TAE preview.
- Re-pulled 2026-10-12 (new comments): 8192-token ceiling ⇒ ~8 images per refmod; refer to a
  refmod by NAME in the prompt (`<Subject 1> name ...`), multi-image refmod → `<Video x>`,
  audio refmod → `<Audio x>`; use the "Inspect" node to confirm tokens; a 6-min speech sample
  bakes a 1:1 voice clone (vs ~30s apply-time audio ref). Details in §2 of the repull doc.

## [READ] "H3 RefMods are great I highly advice trying it out" (1wclxbj)
- https://www.reddit.com/r/StableDiffusion/comments/1wclxbj/h3_refmods_are_great_i_highly_advice_trying_it/
- Digest: `docs/h3-refmods-thread.md`. The biggest RefMod thread (153 up, 89 comments).
- Takeaway: always `<Subject N>` (never `<Picture N>`/`<Background N>`), subjects defined in loader
  order; the real win is baked latents + freeing `<Picture>` slots (measured speed win only ~7%);
  background bleed from the refmod is the failure mode (fix: strength+retention = 1 plus the
  environment as First Image); voice-in-refmod is NOT proven. FranckyB fork adds audio/video refmods
  + a visual picker.

## [READ] RefMods / "refloras" (malcolmrey thread)
- Original workflow: https://huggingface.co/datasets/malcolmrey/workflows/blob/main/H3/workflow_minimaxh3_refmod.json
- Referenced in the FNI skill: RefMod nodes fed into the text encoder, per-subject tagging,
  audio voice-cloning refs. Concrete recipe now captured via the 1x4auud thread above.

## [READ] Shared 2026-10-12 — field guide, delivery refs, turbo-LoRA roundup
- Digest: `docs/h3_shared_threads_2026-10-12.md`
- **NimbleCloud13 H3 field guide** (post 1x22omv; repo nimblecloud13/ComfyUI-MiniMax-H3-Guide;
  local HTML `explore/h3-field-guide/`) — plain-English settings/file reference: 0.4 MP start,
  0.98 MP native (skip "1.0"), 5 s = 124 frames, voices weakest at 8 steps (usable 12+),
  `res_multistep`/`simple` (beta/normal for heavy Ref2VA), no CFG, dies-after-last-step = video VAE.
- **Delivery-reference technique** (1x1umis, roychodraws) — use a video ref for ACTING (cadence,
  pauses, pitch, emphasis, tone, facial manner) while appearance comes from pictures and the
  source's appearance/voice/words/setting are excluded. Directly applicable to Track A.
- **Turbo-LoRA / base-model roundup** (1x1g4mu) — Singularity > Eros; Kijai rank-reduced DMAD fixes
  shiny skin at ~5 steps; Larry's V4 600-step @ 8 steps is the audio-safe turbo LoRA.
- **Seamless long videos / no colour shift** (r/comfyui 1wz3s0q, wjc_5 "SelfLift Dual Sampling") —
  dual sampling (4 low-res + 4 high-res steps @ lowres scale 0.65), 0.1 noise on pre-seam ref frames
  with a clean last frame, and Color Transfer against the previous segment's last frame; plus the
  `h3_upscaler_lms_v0.1` latent upscaler. Levers for our seam/colour-drift problem.

## [READ] Peer projects — Lumibelle/SparkleRiley + Frameforge (2026-10-12)
- Digest: `docs/h3-peers-2026-10-12.md`. Official MiniMax prompt guides vendored to `docs/h3-official/`.
- **Lumibelle** (github.com/radiatingreverberations/lumibelle; project `sparkleriley`, CC0) — a full
  H3 film studio whose project data model maps ~1:1 onto FNI. Its 2026-09-11 acceleration benchmark
  (RTX 4000 Ada, base pruned W4A8 ref2va, 141 frames) is the best measured comparison we have:
  **Larry v4 step600 EMA @ 6 steps won** (31–34 % faster than Standard, judged Good on motion);
  Turbo 4/8-step and Spectrum gave "weird interiors"; PDD distorted dialogue; Sol-Attn and
  FirstBlockCache failed. Also: an exact stock-node motion-extension contract (39/22/5-frame
  contexts, 17k+5, max 362 @ 24 fps), a 243-frame character-orbit reel plan, and the HyperFlow
  8-step frozen recipe.
- **Frameforge** (github.com/spacesimeco-hue/Chain-Motion-AI-Video-Editor; reddit 1x4fq9m) — single-
  track generative timeline, latent motion continuation at context lengths 22/39/56 (same grid as
  our `core/h3_chain.py`), Speech Studio (LTX 2.3 voice ref), and **Set Studio** (3D staging →
  rendered reference images = a master-plate generator route).

## [READ] Seamless Vlog workflow — roycho87 (1x84uym)
- https://www.reddit.com/r/StableDiffusion/comments/1x84uym/make_perfect_seamless_vlog_videos_with_1_click/
- Digest: `docs/h3_clown_anchoring_overlap.md`
- Takeaway: Clown Anchoring = copy real next-shot latents into end of current shot's latent,
  hold with noise mask 0. No redraw flash (unlike Motion Context pinned frames which redraw
  brighter + 17-frame pulse). Overlap must be 17n+5 frames (5, 22, 39, 56...); default 39.
  Audio overlap is separate from video overlap (H3 audio on distinct timeline). GPL-3.0,
  ComfyUI custom nodes. For continuous content (talking head), not shot-cut content.

## [READ] Audio segmenter — roycho87 (1wtc1jo)
- https://www.reddit.com/r/StableDiffusion/comments/1wtc1jo/new_audio_segmenter_workflow_for_continuous_geiru/
- Digest: `docs/h3_clown_anchoring_overlap.md` §"Audio-side counterpart"
- Takeaway: Explicit 39-frame overlap formula for audio segmentation. Confirms "any 17n+5
  overlap works" and that audio/video overlaps are independent (different H3 timelines).
  Includes FL ChatterboxVC voice swap before splitting.
## [READ] ExactAudioLock — lock audio to exact frames before H3 generation
- https://www.reddit.com/r/StableDiffusion/comments/1wywoon/audio_outputs_differ_from_the_provided_audio_with/
- Repo: github.com/badids/ComfyUI-H3-ExactAudioLock
- Takeaway: build desired audio FIRST, position each line/sound at exact frame, input into
  H3 BEFORE generation. Full lock mode = H3 creates video to match that audio. Dialogue-only
  setting keeps spoken lines accurate while H3 produces ambience/foley/music. Multiple speakers,
  overlapping dialogue, per-event volume. Integrates with H3 Add Guide so audio + visual cues
  sync on same frame. NOT post-hoc audio paste. Directly applicable to FNI's
  dialogue-timeline.tsv.

## [READ] Most successful Ref2VA prompt structure (1x8scrg)
- https://www.reddit.com/r/StableDiffusion/comments/1x8scrg/most_successful_minimax_h3_referencetovideo/
- Takeaway: six-section REF2VA structure (subject_definitions / summary / retention_analysis /
  detailed_description / overall_soundscape / non_diegetic_music) — matches FNI's refrun.py
  grammar. CRITICAL: image ordering = clearest close-up face → image_1, body front → image_2,
  side/quarter → image_3. Trigger phrase: "The target is an [edited] version of [unchanged]".
  LOCAL H3 WEIGHTS: NEVER mention <Video N>, <Audio N>, or <Subject N> in detailed_description —
  define them in subject_definitions and retention_analysis only; use ONLY <Picture N> in
  detailed_description.

## [READ] Comfy Org invited H3 team — official guidance (1vj1czl)
- https://www.reddit.com/r/comfyui/comments/1vj1czl/comfy_org_invited_minimax_h3_team_to_talk_text/
- Takeaway: OFFICIAL — use quotation marks for exact dialogue lines ("...") to sync lip movement
  to audio. Keep prompts simple. Enhance with LLM. Megapixels node (0.4 MP ≈ 864×480). Define
  shots + duration (10s/5 shots = new shot every 2s). Up to 12 reference inputs. Kijai 4-to-8
  step LoRA. Quantized models. Keep ComfyUI updated (fine-grained H3 offloading).

## [READ] H3 first-day testing — ref_image_size=max, re-anchor character (1vemsal)
- https://www.reddit.com/r/comfyui/comments/1vemsal/minimax_h3_first_day_of_testing_mostly_just/
- Takeaway: ref_image_size = max (NOT match) for face/texture consistency across generations —
  slower but worth it. Frame sound as tangible events (impact, tearing, breathing) not vague
  mood — vague mood yields generic ambience. Explicitly re-anchor character in every clip.
  res_multistep + beta for reference-heavy prompts. RTX 5090, 96GB RAM baseline.

## [READ] Clip chaining — motion AND audio continuity (1vhppmv)
- https://www.reddit.com/r/StableDiffusion/comments/1vhppmv/clip_chaining_for_minimax_h3_motion_and_audio/
- Takeaway: Two 6s clips seamlessly combined — no crossfade, no editing tricks. Motion + audio
  flow continuously across junction. Repo: github.com/Niko80/ComfyUI-H3-Motion-Context (GPL-3.0).
  H3 lacks built-in consecutive-latent linking — this is the community solution. Competing
  approach to Clown Anchoring for the seam problem.

## [READ] H3 with heavy dialogue — audio quality update (1vrzu1o)
- https://www.reddit.com/r/StableDiffusion/comments/1vrzu1o/h3_minimax_with_heavy_dialogue/
- Takeaway: No quick fixes for dialogue. Turbo = subpar audio (general rule), BUT one report
  claims latest lightx2v turbo LoRA at 8 steps outperformed 32 steps for ref2v audio. Contradicts
  "more steps = better audio" — test against our setup. Use latest lightx2v LoRAs + latest Comfy.

## [READ] Minimax H3 Lipsync — segment + integrate approach (1wto9m7)
- https://www.reddit.com/r/StableDiffusion/comments/1wto9m7/minimax_h3_lipsync/
- Takeaway: Split audio into 10-15s segments, generate clips with audio, integrate using
  foxdit's minH3EDHTERLatent_v21 workflow. Official dialogue prompt guide exists. H3 has
  tendency to improvise — results significantly improved but not perfect.
- H3 latent upscale / second-pass threads (1w43syg; altoiddealer WF ships a latent upscale pass).

## [READ] Framing is not an instruction — "Why doesn't MiniMax H3 understand simple, direct instructions?" (1xlaj6u)
- https://www.reddit.com/r/StableDiffusion/comments/1xlaj6u/why_doesnt_minimax_h3_understand_simple_direct/
- Digest: `docs/h3_reddit_research_2026-11-04.md` §1. 43 comments, consensus high (64/63).
- Takeaway: the training captions are VLM scene graphs, so "you can see them from head to
  thighs" is vocabulary the model has no meaning for — cover the frame with a described
  action/content ("They are looking directly at the viewer and smiling"), or the part gets
  deprioritised as filler. Filmmaking terms work for camera moves/angles, not composition;
  describing wardrobe ("jeans") is a reliable way to buy a medium shot. Camera motion is
  prompt-text-only over a FIXED 20-phrase vocabulary (§4.3 of the guide we vendor) and every
  move needs a target to land on. Also: "camera" can be read as a literal object in scene —
  say "talking directly to the viewer".

## [READ] Character swap as the identity route — "How are people replacing characters in porn so consistently" (1xl8hgc)
- https://www.reddit.com/r/comfyui/comments/1xl8hgc/how_are_people_replacing_characters_in_porn_so/
- Digest: `docs/h3_reddit_research_2026-11-04.md` §2. 55 comments, 130 up.
- Takeaway: the verified stack is `akatz-ai/MiniMax-H3-Character-Swap-LoRA` (HF, 140k downloads,
  ref2va base) and `D3voz/openjutsu` (1.6k stars, MIT — H3 + SAM 3.1 tracking + Qwen3-VL 8B
  describer, Next.js over a ComfyUI workflow, DMAD 6-step), which the OP called "the actual
  answer". Camera/cuts/motion/audio stay, the person is replaced — i.e. a re-cast of a rendered
  take without sheets. Full-precision text encoder improves adherence; masking is manual for
  best results. OP's inconsistency was prompting, not the LoRA.

## [READ] Re-check — Prompt Visualizer thread comment (1xif258, comment 19rv7151xjqv7)
- Re-pulled 2026-11-04: unchanged (score 6, 0 replies, top-level); thread dead since 2026-10-30.
- xb1n0ry's promised H3 prompt-enhancer node has NOT appeared on his GitHub as of 2026-11-04
  (newest push 2026-10-18) — stop watching for it. Details in `docs/h3_reddit_research_2026-11-04.md` §3.

## [READ] Qwen-Image-Edit prompting cluster (10 threads, 2026-10-27)
- Playbook 1n1n81o · Edit-tips 1wlt9t9 · System prompt 1mudj7i · Drift 1xgpezp ·
  Design template 1wsgrh4 · Multi-ref 1x675fb · 2509 commands 1nuu6k3 ·
  Char-in-environment 1ovaew7 · Face consistency 1p11vaa · 2509 consistency 1o9r8e2
- Digest: `docs/qwen-edit-prompting-guides.md`
- Takeaway: identity-preservation clause AFTER the action instruction; address refs
  as "the person in image 1"; "same person" beats gendered nouns; "this background"
  when a ref supplies the setting; chain small edits; style-source-first; Consistence
  LoRA (civitai 1939453) for big edits; VL-caption the still to seed the video prompt.
  A/B test queued as T0026 against build_scenes.scene_prompt.

---

## [READ] "Generate with H3 Image, decode with Flux.2 VAE (Steppe-H3-to-Flux.2)" (1y9o6m9)
- https://www.reddit.com/r/StableDiffusion/comments/1y9o6m9/generate_with_h3_image_decode_with_flux2_vae/
- Digest: `docs/h3-community-notes-2026-11-28.md` §5 (batch2 §3 carries the VAE critique)
- Takeaway: latent-to-latent translator — H3-Image 24ch/16x latents -> learned 3x3 projection ->
  fine-tuned Steppe-Flux.2 residuals -> Flux.2 latents, so H3 Image decodes through the best VAE
  instead of its own. Best patch_fid of all H3 VAEs+finetunes; latency slightly above native; NO clean
  winner on FID/PSNR/chroma. Nodes: search "steppe" in manager, v1.2.0, weights auto-download.
  Matters because H3 Image now carries our stills/sheets, which are refs for everything else.

## [READ] "Some tips for longer video chains in h3" (1y9f9hy)
- https://www.reddit.com/r/StableDiffusion/comments/1y9f9hy/some_tips_for_longer_video_chains_in_h3/
- Digest: `docs/h3-community-notes-2026-11-28.md` §1
- Takeaway: the author's own recipe for 7 continuous minutes is "standard h3 + **5 frame overlap** +
  **color matching**" — and in ComfyUI that matching is the NATIVE **Transfer Color** node. We pin
  5/22/39/56-frame windows already but never transfer colour between links. Identity drift over a long
  run is unsolved by everyone there; the 5-frame overlap GHOSTS on an over-the-shoulder-to-wide cut.

## [READ] "PromptMaxxing MiniMax H3 — official guide or cargo cult shit?" (1y9gmra)
- https://www.reddit.com/r/comfyui/comments/1y9gmra/promptmaxxing_minimax_h3_do_you_use_the_official/
- Digest: `docs/h3-community-notes-2026-11-28.md` §2
- Takeaway: community consensus CONTRADICTS our editor's dense tagging — labels live in the definitions
  block, then `<Subject N>` only where ambiguous, and only people/characters plus the speaker get a tag:
  "tagging every noun reads badly and in my tests it didn't help". Our editor took S05-c01 from 5 to 20
  mentions. Recorded as an OPEN measurable question; editor rule 3 and tools/prompt_check were changed
  so the mechanical pass stops guessing a multi-subject binding (commit a36768c).

## [READ] "Has anyone else tried out H3 refpacks yet?" (1y8nquy)
- https://www.reddit.com/r/comfyui/comments/1y8nquy/has_anyone_else_tried_out_h3_refpacks_yet/
- Digest: `docs/h3-community-notes-2026-11-28.md` §3
- Takeaway: RefPacks/RefCap cache ENCODED references, and a measured comparison found
  Native/RefPacks/RefCap produced byte-identical images at 640x960 and 1280x1920 — so the saving is
  free where input limits are not in play. We re-encode sheets AND plates for all 494 chunks, and a
  3-sheet chunk costs minutes. Candidate throughput win.

## [READ] "Minimax H3 Image Pose Transfer Lora" (1y50mmr)
- https://www.reddit.com/r/StableDiffusion/comments/1y50mmr/minimax_h3_image_pose_transfer_lora/
- Digest: `docs/h3-community-notes-2026-11-28.md` §4
- Takeaway: `supermansundies/Minimax-H3-Image-Pose-Transfer-Lora`, trained with Fizgig, workflow in the
  HF repo. Useful now H3 Image carries stills and character sheets: one identity, controlled angles.

## [READ] "what's the best unhinged, uncensored finetune for h3?" (1y8ju0u)
- https://www.reddit.com/r/StableDiffusion/comments/1y8ju0u/whats_the_best_unhinged_uncensored_finetune_for_h3/
- Digest: `docs/h3-community-notes-2026-11-28.md` §5
- Takeaway: the thread converges on TenStrip/10Eros-Max — WHICH WE ALREADY RUN (the 5090 carries
  h3/10Eros_Max_* beta4/5/6/7 int8). "1.0 is way different, needs a special workflow"; the betas are the
  safe line. `LokkenJP/TenEros_Max_optimized_learned` is an int8 build if we ever want it smaller.

## [READ] "H3-Motion-Context v0.8 is live. This is the biggest update so far." (1y7x3a3)
- https://www.reddit.com/r/StableDiffusion/comments/1y7x3a3/h3motioncontext_v08_is_live_this_is_the_biggest/
- Digest: `docs/h3-community-notes-2026-11-28-batch2.md` §2
- Takeaway: "make your chain at a resolution your card can handle, then upscale with SEAMLESS joins."
  Chain Upscale locks the PREVIOUS clip's finished upscale into the next clip's head so detail carries
  across the cut and joins stop reopening; decodes straight to disk so a 4x clip need not fit in RAM;
  resumable; player with markers at every join. Needs ComfyUI-Image-Oasis + Comfyui-MMH3-UltimateUpscale.
  WE RUN THIS PACK (an older version) — updating it is the action.

## [READ] "H3-VAE-MT, a new Minimax H3 VAE" (1y4xndx)
- https://www.reddit.com/r/StableDiffusion/comments/1y4xndx/h3vaemt_a_new_minimax_h3_vae/
- Digest: `docs/h3-community-notes-2026-11-28-batch2.md` §3
- Takeaway: decoder-side fine-tune for reconstruction stability across 5-10 encode/decode rounds
  (encoders frozen). SKIP FOR US: its own announcement says it cannot help motion-context chains
  (latents pass through without encode/decode), and a tester concluded native is better. It does explain
  why H3 Image detail suffers — the H3 VAE is video-derived with heavy compression.

## [READ] "H3 Ref2V with 3 subjects swapped at once — how are you keeping the refs from leaking?" (1y4aqaz)
- https://www.reddit.com/r/comfyui/comments/1y4aqaz/h3_reference_to_video_with_3_subjects_swapped_at/
- Digest: `docs/h3-community-notes-2026-11-28-batch2.md` §1  <- OUR EXACT SETUP
- Takeaway: 3 refs on one 5090, ref2va int8_convrot. Their 4-step + **turbo LoRA** run leaked ("human
  hands showed through"); 20 steps held. "Turbo LoRAs always blur the boundary attention and let
  original hands bleed back in." Recommended middle: **8-step acceleration LoRA at 8 steps** — ~440s vs
  ~990s at 20 steps AND cleaner. Writing the **arrival timeline into the prompt** mattered. The ref
  VIDEO gets its own canvas (768 short edge, 768x1344 cap) regardless of the MP setting. VRAM ~31.8GB
  at 0.4MP with 3 refs.
- TEST RUN (2026-11-28, FNI): S03-c01 take 04 vs take 03, SAME seed 3489823577, only LoRA+steps changed
  — `MiniMax-H3-Ref2VA-Acc-8Step` at 8 steps vs our `ref2v_turbo_4step_v0.1` at 4. The builder gained
  `--lora-name`/`--steps` so a pass can change exactly one thing.
- **VERDICT (4 chunks, same-seed A/B): NOT a general fix.** S03-c01 (3 sheets, two speakers): turbo
  showed 2 people where the prompt claims 1 in 2 of 3 shots; the 8-step LoRA was clean 3/3 — montage at
  `runs/experiments/ab_S03-c01.jpg` confirms it by eye. But G02-c01 only improved partially (0/2 -> 1/1),
  S11-c12 went the OTHER way (turbo 1 ok, 8-step 0 ok), and S25-c10 was unchanged in both arms (5 people
  vs 1 claimed, every shot). So the turbo path IS the bleed in the two-speaker dialogue case and is not a
  drop-in improvement generally. S25-c10 shows why: `people_count [1,1,1]` against a cast of
  Larn/Teegra/Darkwolf/Nekron with NO speakers — a four-character action beat renders the cast it is
  given regardless of the per-shot claim (the cast follows the audio/sheets, not the claim). Verdict rows:
  `runs/experiments/vlm_ab.jsonl`.
- MEASUREMENT FIX from the same runs: `shot_midpoints()` uses SOURCE shot boundaries while a chunk is a
  clamped render of them, so 24 of 494 chunks (5%) could seek past the clip end — S11-c12 asked for
  21.33s of a 15.08s clip and returned NO_FRAME. `tools/vlm_cast_check.py` now clamps to the clip's real
  duration and says when it does; 10 chunks already carry NO_FRAME rows in the take-3 corpus.

## [READ] "How First Frame Last Frame H3 work in practice?" (1y0qhon)
- https://www.reddit.com/r/StableDiffusion/comments/1y0qhon/how_first_frame_last_frame_h3_work_in_practice/
- Digest: `docs/h3-community-notes-2026-11-28-batch2.md` §6
- Takeaway: FL2V is cleaner because the BASE model outputs cleaner video than the reference model, and
  hybrid finetunes close that gap; FL2V gives better appearance CONTROL (refs "are only a guide and the
  model can and will drift"). One image is legal in FL2VA but degrades after ~45s (we cap at 15s).
  I2VA = first frame, L2VA = last, FL2VA = both (guide we already hold).

## [READ] "MiniMax H3 Image without the crunchy hair and skin: A/B tests and stock-node workflows" (1y3mbd6)
- https://www.reddit.com/r/comfyui/comments/1y3mbd6/minimax_h3_image_without_the_crunchy_hair_and/
- Digest: `docs/h3-community-notes-2026-11-28-batch2.md` §4
- Takeaway: the OFFICIAL template (euler/simple/6 steps) is not the fix and 6 steps is correct for the
  model; swapping euler for dpmpp_2m or res_multistep "broke the picture completely". Tested path:
  LCM + simple, sample at much higher resolution then downscale, and the author's pick = euler for 1
  step with a blank image then LCM for 5. Too much blank goes plasticky. Tables + stock-node JSONs at
  pixlstash.dev/minimax-h3-image.html. Our sheets are the refs everything else is built from.

## [READ] "H3 Image is a no-brainer for me nowadays, let me explain why" (1y3tdzk)
- https://www.reddit.com/r/StableDiffusion/comments/1y3tdzk/h3_image_is_a_nobrainer_for_me_nowadays_let_me/
- Digest: `docs/h3-community-notes-2026-11-28-batch2.md` §3
- Takeaway: H3 Image works out of the box at very high res and has real editing (vs Krea2's bolted-on
  editing and Moss's LoRA-based). The counter-argument is the useful part: "the H3 VAE is based on the
  requirements of a video model where compression needs to be very high, leading to less detail".
  Practical: generate at 16MP then downscale to 8 (4K) — 8/10/12/16MP cost nearly the same.

## [READ] "krea2-prompting skill with huge references library" (1y2ncnz + 1y2n7g7)
- https://www.reddit.com/r/StableDiffusion/comments/1y2ncnz/krea2prompting_skill_with_huge_references_library/
- https://www.reddit.com/r/comfyui/comments/1y2n7g7/krea2prompting_skill_with_huge_references_library/
- Digest: `docs/h3-community-notes-2026-11-28-batch2.md` §5
- Takeaway: `github.com/rakshazi/krea2-prompting` — a published agent SKILL for Krea 2 Turbo (our sheet
  model): routed references (photoreal, krea2-core, reference-images incl. the 0.25 layout split,
  inpainting, poses with an 11-field schema), "six checks every prompt gets", a table of tested traps.
  A reviewer singled out the ROUTING TABLE as what makes it usable by an agent, versus one big file that
  blends contradictory advice. Its prop-vs-body separation mirrors our "hands empty and hold nothing"
  lesson. Worth mining for sheets/plates.

## [READ] "Minimax H3-videos keep adding nonsense voices and music, how to avoid?" (1xyiigi)
- https://www.reddit.com/r/StableDiffusion/comments/1xyiigi/ (Alex's link was a comment in this thread)
- Digest: `docs/h3-community-notes-2026-11-28-batch3.md` §1
- Takeaway: INDEPENDENT CONFIRMATION of our measured "prohibitions do nothing" result, from a different
  angle: "pink elephant syndrome — you have to phrase in the positive, not the negative: instead of
  *the subject doesn't talk* say *the subject remains silent*", and "minimax doesn't respond well to
  *no voices*, prompt the scene like *Soundscape: birds tweeting in the silence* so it has a positive
  direction". Also: give the subject an ACTION instead of nothing ("doing normal rhythmic continuous
  breathing"), quote dialogue with no leading/trailing spaces, `non_diegetic_music: N/A`, disconnect the
  audio VAE — and the hard lever, a node that LOCKS the audio latent:
  `github.com/badgids/ComfyUI-H3-ExactAudioLock`. Relevant to us because our films reuse the ORIGINAL
  film audio; anything that pins it harder is worth a look.

## [READ] "Has anyone tried the Krea2TextEncoder for reference-based gens?" (1xyixro)
- https://www.reddit.com/r/StableDiffusion/comments/1xyixro/has_anyone_tried_the_krea2textencoder_for/
- Digest: `docs/h3-community-notes-2026-11-28-batch3.md` §2
- Takeaway: ComfyUI-Krea2TextEncoder with Krea 2 Turbo extracts the vision/text embeddings into
  conditioning UP FRONT, so the reference costs zero sampling overhead and prompts need far less
  wrestling. Limits from the thread: it takes EVERYTHING from the reference rather than a chosen
  element; one workaround is to use the ref for only a few steps, another is two prompt enhancers
  (one reads the image and writes a prompt, which feeds a second) for variations from a fixed ref.
  Relevant: Krea2 is our sheet/plate model.

## [READ] "H3 image is pretty good at converting anime images to lifelike photos" (1xyheta)
- https://www.reddit.com/r/StableDiffusion/comments/1xyheta/h3_image_is_pretty_good_at_converting_anime/
- Digest: `docs/h3-community-notes-2026-11-28-batch3.md` §3
- Takeaway: **cel-anime -> lifelike photo**, rendered at 16MP and downscaled to 4MP with LCM/simple at
  6 steps; "it stayed quite close… you can simply prompt for any changes too". This is the restyle
  direction our pipeline needs (the technicolor/live-action look out of 1983 cel frames) demonstrated
  with the same recipe as the crunchy-hair fix. HIGHEST-LEVERAGE item in this batch.

## [READ] "MiniMax H3 Image - Morrigan" (1xy8p5i)
- https://www.reddit.com/r/StableDiffusion/comments/1xy8p5i/minimax_h3_image_morrigan/
- Digest: `docs/h3-community-notes-2026-11-28-batch3.md` §4
- Takeaway: game-art -> realistic with ONE reference, "doesn't even have to be 16MP, 8 is enough".
  Author: "it's not about the workflow; it's basic with one reference. You need to tell the model what's
  required of it and describe the style and scene… the developers have released a prompt system for an
  LLM to convert the request into the correct prompt" -> github.com/MiniMax-AI (official LLM prompt
  conversion). Another data point for one-ref restyle plus an official prompt-conversion system.

## [READ] "I'm in love with MiniMax H3 — a little Emotion Study" (1xxv9qc)
- https://www.reddit.com/r/StableDiffusion/comments/1xxv9qc/im_in_love_with_minimax_h3_a_little_emotion_study/
- Digest: `docs/h3-community-notes-2026-11-28-batch3.md` §5
- Takeaway: many takes of the same character across a wide emotional range, generated for the author's
  film projects — i.e. the "AI acting" use we lean on for performance beats. No technique; the useful
  part is that a large take count per beat is normal practice, not overkill.

## [READ] "Making consistent character creation easier" (1xxv2au)
- https://www.reddit.com/r/StableDiffusion/comments/1xxv2au/making_consistent_character_creation_easier/
- Digest: `docs/h3-community-notes-2026-11-28-batch3.md` §6
- Takeaway: PixlStash 2.0 (same author as the crunchy-hair A/B tests) — character-sheet generation,
  dataset selection and LoRA training in one package, sitting on an image database that already
  computes **facial-likeness pairs across the library**, so clustering a consistent LoRA dataset comes
  practically free. Relevant to roster consistency and to per-character LoRAs later.

## [READ] "Combining LTX audio nodes with Minimax H3" (1xxjvdk)
- https://www.reddit.com/r/StableDiffusion/comments/1xxjvdk/combining_ltx_audio_nodes_with_minimax_h3/
- Digest: `docs/h3-community-notes-2026-11-28-batch3.md` §7
- Takeaway: "MM H3 is not very good at lip-syncing, but you can use LTX nodes to bundle the audio into
  the latent before it generates the video — the result is as good as LTX with lip-sync and you get the
  H3 quality." Supplying an audio file plus a person reference auto-lip-syncs with no prompt at all.
  Workflow included. Directly relevant: our film is dialogue over the ORIGINAL audio, so lip-sync is a
  first-class requirement, not a nicety. Counterpoint in-thread: prompt the dialogue properly (whisper +
  replace-text node) and it is fine.

## [READ] "Minimax Image (Edit) - My Early Thoughts" (1xx8as5)
- https://www.reddit.com/r/StableDiffusion/comments/1xx8as5/minimax_image_edit_my_early_thoughts/
- Digest: `docs/h3-community-notes-2026-11-28-batch3.md` §8
- Takeaway: the GitHub repo (github.com/MiniMax-AI/MiniMax-H3-Image) carries many worked examples with
  the prompts used for reference images — worth reading as documentation rather than a thread. Concrete
  tricks: **label the items inside a reference image** (an unnamed text label in the ref was being
  drawn as lineart; labelling it stopped that), and the model copies the reference's POSE — changing the
  empty latent's aspect ratio away from the reference's breaks that behaviour (a workaround, not a fix).

## [READ] "H3 Image - Model Preview Override vae from KJ" (1xxflum)
- https://www.reddit.com/r/StableDiffusion/comments/1xxflum/h3_image_model_preview_override_vae_from_kj/
- Digest: `docs/h3-community-notes-2026-11-28-batch3.md` §9
- Takeaway: Kijai released a `vae_approx` preview VAE for H3 Image (Model Preview Override) —
  Kijai/MiniMax-H3-experimental discussions/68. Cosmetic/speed only: it makes in-progress previews
  cheap, it does not change the final decode.

## [READ] "Film Auteur Studio — a ComfyUI node that takes a single idea all the way to a complete film" (1y74rcf)
- https://www.reddit.com/r/comfyui/comments/1y74rcf/film_auteur_studio_a_comfyui_node_that_takes_a
- Repo: `github.com/triXope/ComfyUI-triXope` (cloned on the 5090 for inspection, NOT activated)
- Digest: `docs/h3-community-notes-2026-11-28.md` §7 (pack analysis + overlap with our own work)
- **This is the "1-stop H3 concept → movie" post**: one node takes a script (or generates one) through
  cast/prop/location references, storyboard keyframes, per-shot H3 prompts (previewed and editable
  BEFORE rendering), shots rendered with picture+voice carried from shot to shot, a multitrack timeline,
  and a single MP4 export with a poster frame. Supports t2v, i2v, FL2V and ref2v; re-rolls any reference,
  storyboard or clip on a new seed; renders only what is missing.
- Why it mattered to us: two of its nodes overlap hand-built FNI work — `MiniMaxH3AVLatentConcat` (joins
  two H3 audio/video LATENTS, where `core/h3_chain.py` rewrites graphs) and `h3_latent_upscale` (the
  upscaler the motion-context pack expects). Caveats recorded: **no license file in the repo** (all rights
  reserved by default), heavy vendored deps (basicsr, SAM3, DLSS runtime, face-restore models), placeholder
  ffmpeg binaries, ~48 commits from 2 contributors, and its AI writer wants Ollama or a CLIP encoder —
  our Ollama is retired, so the CLIP path or a goldfishbowl endpoint is the route.
- Predecessor post: "Fully automated feature-length MiniMax H3" (1xunyzm) — see next entry.

## [READ] "Fully automated feature-length MiniMax H3" (1xunyzm)
- https://www.reddit.com/r/comfyui/comments/1xunyzm/fully_automated_featurelength_minimaxh3/
- The earlier post the Film Auteur Studio node supersedes/merges ("since I posted the initial post about
  two weeks ago, I've been at work updating and merging nodes"). Read via the Film Auteur Studio post's
  own reference; the surviving, current form is `1y74rcf`.
- Takeaway: this is where the "concept → feature-length film" idea entered the H3 community; the merged
  single-node successor is what we evaluated.

## [TODO] Unread leads (named in digests, never pulled — status `todo` in the catalog)

- `1w43syg` H3 ref2va neural-3D latent upscaling + gentle refinement workflow.
- `1vj8nyp` Forcing H3 multi-speaker dialogue audio in ComfyUI.
- `1vkh2mi` MiniMax H3 speak any language.
- `1vnis23` H3 prompting cheat sheet / structure.
- `1vfnby5` Edited guide for H3 prompt structure, camera, sound.
- `1vxpbo1` + `1viui81` The H3 gibberish problem (two "cures").
- `1vojrzv` (289 up) qwen 3.8 writes better MiniMax prompts than [baseline] — direct A/B input for
  the goldfishbowl rewriter arm ask.
- `1w2wcnh` (149 up) Collection of MiniMax H3 workflows.
- `1w4m8r4` (77 up) Minimax H3 news round-up, 1st Sept 2026.
- `1w5e6pl` Endless MiniMax H3 (with Endless LipSync) v1.0.
- `1wkmopn` H3 "Ultra-Flexible Director's Console" / SelfLift second pass.
- H3 Spectrum speedup threads (xmarre ComfyUI-Spectrum-MiniMax-H3) — no id captured.
- Bakshi Fire & Ice / rotoscope-style LoRA threads — never searched; unknown if any exist.
- `jutsustudio.com/open-source-higgsfield/` #OpenSourceHiggsfield list (102 entries) — re-check
  after 2026-11-06 for the announced winners; see `docs/h3_reddit_research_2026-11-04.md`.
