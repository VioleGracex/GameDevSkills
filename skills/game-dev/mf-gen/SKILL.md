---
name: mf-gen
description: "Make an image with whichever MythicFrame engine is ready."
argument-hint: "<prompt>"
---

# MythicFrame Smart Generator (`/mf-gen`)

When the user runs `/mf-gen [prompt]` or asks to generate an image through MythicFrame:

## Fast path (default, and whenever `autoExecuteGeneration` is `true` in `mythic_project.json`)
1. Do not stop to ask first. Call `mythic_status`; if the server is offline call `mythic_launch_server`.
2. Call `mythic_smart_generate` with:
   - `prompt`: the user's prompt. Plain prompts are wrapped with the project's game context and active art style automatically.
   - `engine`: `'auto'` (BEI when a Gemini/ChatGPT tab is connected, otherwise the Gemini API key).
   - `aspectRatio`: one of `1:1`, `2:3`, `3:2`, `3:4`, `4:3`, `4:5`, `5:4`, `9:16`, `16:9`, `21:9` (default `1:1`).
   - `quality`: `'ultra_original'`.
   - `transparentBackground: true` for a character, prop or sprite that will be cut out. MythicFrame then picks the background color that is easiest to remove: green by default, blue for gold or yellow subjects, magenta for green ones. Do not name a background color in the prompt and do not set `keyColor` unless the user asked for a color. Report the `Key color:` line of the result (color and reason). Then call `mythic_heal_cutout` with the saved image: it writes the transparent PNG and a proof sheet. Look at both, and report its warnings and any thin line that went missing.
   - `rawPrompt: true` if the prompt came from a `prepare_*` tool.
   - `projectId`: a short label for the subject or project (e.g. `'harpy-sniper'`). Keep it while iterating on one subject; pick a new one when the request is unrelated to the previous image, so it starts a new chat.
3. Report: embed the image `![Generated Image](file:///...)`, a clickable `[filename](file:///...)` link, engine used, file size, aspect ratio, and for BEI the active chat name and account.

## Interactive mode (user asks for it, or `autoExecuteGeneration` is `false`)
Use `AskUserQuestion` for each choice:
1. **Engine**: BEI browser session (recommended, no key), Gemini API key, or prompt only (`engine: 'prompt-only'` returns the assembled prompt).
   - BEI with no Gemini tab open: call `mythic_open_tab`.
   - API with no key: ask the user to set `GEMINI_API_KEY` in `.env.local` (https://ai.google.dev/gemini-api/docs/api-key).
2. **Style**: keep the project style, choose another (`mythic_list_art_styles` then `mythic_apply_art_style`), or send the raw prompt (`rawPrompt: true`).
   - No `mythic_project.json` yet: offer to create one with a premise and style, or skip.
3. **Accounts (BEI)**: `dispatchMode: 'single'` (one account) or `'multi'` (spread a batch across idle accounts).

Then call `mythic_smart_generate` (or `mythic_bei_generate` for BEI) with the choices, and report as in the fast path.

## Specialised prompts
For a specific asset type, build the prompt with a `prepare_*` tool first (see `/mf-prompts`), then generate with `rawPrompt: true`.

<!-- mf-references:start -->
## Reference images (never skip)
- Pass every reference image in `images`: an array of absolute file paths, one per image (`images[0]` is the main subject). That exact name only: `referenceImages`, `references`, `refs` and the like are wrong.
- Never only mention a reference in the prompt. A prompt that talks about an attached or reference image while `images` is empty is rejected before sending; pass `noReferences: true` only if no image is meant.
- In the prompt, refer to images by position: "Image 1 is the character, image 2 is the pose".
- After the job, check `References sent: N` in the result. If N is lower than the images you meant, generate again with the right `images`.
- Full argument list, types, response and error formats: call `mythic_help` (or read `docs/AI_MANUAL.md`).
<!-- mf-references:end -->

## Full description (for search)
Smart multi-engine image generator for MythicFrame. Checks which engine is ready (BEI browser session or Gemini API key), aligns the prompt with the project's game premise and art style, and helps set things up if MythicFrame is offline.
