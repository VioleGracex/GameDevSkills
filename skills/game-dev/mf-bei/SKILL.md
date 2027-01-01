---
name: mf-bei
description: "Make images with Gemini or ChatGPT in the browser (MythicFrame, no API key). The default for concept art."
argument-hint: "<prompt>"
---

# MythicFrame BEI Generator (`/mf-bei`)

When the user runs `/mf-bei [prompt]` or asks to generate an image using BEI:

## Account rule (from the user)
- **Never use `your old account@gmail.com` (account slot 0)**: its quota is finished, and it returns the reference image instead of following the prompt.
- Default to `accountSlot: 1` with `preferredEmail: "your account@gmail.com"`. Fall back to slot 2 (your second account) or slot 5 (your third account). Never fall back to slot 0.

## Save to the project (rule from the user, 9 Dec)
- Every image made for a game is copied at once to `<Game>/Concept/<kind>/<name>_v<N>.jpg` (kinds: hero, level, props, ui, mood), with its prompt, date and account appended to `<Game>/Concept/prompts.md`. Ideas with no project go to `D:/UnrealProjects/IdeaConcepts/`. Never leave an image only in the MythicFrame outputs folder or Downloads. The images may be used in the game itself (the user's rule, 28 Dec): copy the cleaned, chosen file into the game's own assets (`Content/` in Unreal, `Assets/` in Unity) and note it in the project's credits.

## Reference sheets for 3D modelling (rule from the user)
- Any character, creature, prop or vehicle **reference / turnaround / model sheet** meant for building a 3D model is generated as a **stylised 3D render** (soft studio light, clay-like shading with the final colours, real volume and depth), never as flat 2D line art. Flat sheets hide the forms.
- Add to the prompt: "rendered as a stylised 3D game model in a 3D viewport, soft studio lighting, ambient occlusion, clear volumes and forms, orthographic camera, plain light grey background".
- Views: front, three-quarter front, side, back, three-quarter back (creatures: add top view and a head close-up). Same scale, neutral A-pose, no text.
- If the only reference is 2D, attach it and ask for the 3D remake of the same design.

## Fast Auto-Execute Pipeline (Default)
When `autoExecuteGeneration` is `true` in `mythic_project.json` (or default `/mf-bei` execution):
1. **Direct Execution Without Halting**:
   - Do NOT halt to ask pre-generation questions.
   - Do NOT dump argument specifications before calling the tool.
2. **Inherit Settings Directly**:
   - Quality: `'ultra_original'` (full-resolution master; `'high'` is 2K, `'standard'` a preview).
   - Style: plain prompts are wrapped with the project's game context and `activeArtStyle` automatically; pass `style` only to override it.
   - Dispatch mode: `'single'` (or active setting).
   - Target: `'gemini'`.
3. **Dispatch Tool Immediately**:
   - Call `mythic_bei_generate` with `prompt`, `images` (if provided), `aspectRatio` (`1:1`, `2:3`, `3:2`, `3:4`, `4:3`, `4:5`, `5:4`, `9:16`, `16:9`, `21:9`), `quality: 'ultra_original'`.
   - Subject to be cut out (character, prop, sprite): add `transparentBackground: true`. MythicFrame then picks the background color that is easiest to remove: green by default, blue for gold or yellow subjects, magenta for green ones. Do not name a background color in the prompt and do not set `keyColor` unless the user asked for a color. Report the `Key color:` line of the result (color and reason). Then call `mythic_heal_cutout` with the saved image: it writes the transparent PNG and a proof sheet. Look at both, and report its warnings and any thin line that went missing.
   - Prompt that came from a `prepare_*` tool: add `rawPrompt: true` so it is sent unchanged.
   - Use `chatSessionMode: 'new_chat'` for an unrelated subject or after a refusal; keep `'same_chat'` for iterations.
   - `projectId`: a short label for the subject or project (e.g. `'harpy-sniper'`). Keep it while iterating on one subject; pick a new one when the request is unrelated to the previous image, so it starts a new chat.
4. **Report Result & Parameters Together**:
   - Embed the generated image: `![Generated Image](file:///...)`.
   - Provide clickable file link: `[filename](file:///...)`.
   - Report: File size (MB), dimensions, job ID, parameters used, and the active chat name and account (email, tier) from the result.

## Interactive Configuration Mode (When requested or `autoExecuteGeneration: false`)
If the user explicitly requests interactive tuning (e.g. `--interactive`) or `autoExecuteGeneration` is `false`:
- Ask with `AskUserQuestion`: which account / `dispatchMode` (`'single'`, or `'multi'` to spread a batch across idle accounts), then whether to keep the project style, pick another (`mythic_list_art_styles`, `mythic_apply_art_style`) or send the raw prompt.

<!-- mf-references:start -->
## Reference images (never skip)
- Pass every reference image in `images`: an array of absolute file paths, one per image (`images[0]` is the main subject). That exact name only: `referenceImages`, `references`, `refs` and the like are wrong.
- Never only mention a reference in the prompt. A prompt that talks about an attached or reference image while `images` is empty is rejected before sending; pass `noReferences: true` only if no image is meant.
- In the prompt, refer to images by position: "Image 1 is the character, image 2 is the pose".
- After the job, check `References sent: N` in the result. If N is lower than the images you meant, generate again with the right `images`.
- Full argument list, types, response and error formats: call `mythic_help` (or read `docs/AI_MANUAL.md`).
<!-- mf-references:end -->

## Full description (for search)
Generate images via MythicFrame BEI (Browser Extension Interface) with ZERO API key required. Uses active Google Gemini or ChatGPT browser sessions in Chrome, aligned with the project's game premise and art style.
