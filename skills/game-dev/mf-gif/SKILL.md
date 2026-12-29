---
name: mf-gif
description: "Make an animated GIF."
argument-hint: "<prompt> [reference image path]"
---

# MythicFrame BEI `/mf-gif`

When the user runs `/mf-gif [prompt]`:

1. Call `mythic_status`. If the server is offline call `mythic_launch_server`; if no Gemini tab is open call `mythic_open_tab` with `target: 'gemini'`.
2. Call `mythic_bei_generate` right away (do not stop to confirm) with:
   - `prompt`: the user's text, verbatim
   - `mode`: `'gif'`
   - `images`: any reference image paths the user gave
   - `chatSessionMode`: `'same_chat'` for follow-up tweaks, `'new_chat'` for an unrelated subject
   - `timeoutSeconds`: `600` (animated output takes longer than a still image)
   - `loop`: `'once'` when the action should end (default loops, except for actions such as dying). `cameraLock: false` only when the camera should move.
   - `transparentBackground: true` when the user wants the subject without a background; the color is picked for you. The file keeps the flat color: `mythic_heal_cutout` works on single pictures, not on GIFs.
   - Do not add loop, camera or consistency rules to the prompt: MythicFrame writes them. To see or edit the full prompt first, call `prepare_animation_prompt`, then send its text with the same `mode` and `rawPrompt: true`.
   - For frames in one still picture (a sprite strip), use `prepare_sprite_strip_prompt` instead.
   - GIF results are saved as is. Do not convert them to PNG.
   - With a reference image (character, sprite), say what it should do, for example: "taking out an arrow and shooting".
3. Report the saved file path as a clickable link, its size in MB, the mode, and the active chat name and account (email, tier) from the result.

<!-- mf-references:start -->
## Reference images (never skip)
- Pass every reference image in `images`: an array of absolute file paths, one per image (`images[0]` is the main subject). That exact name only: `referenceImages`, `references`, `refs` and the like are wrong.
- Never only mention a reference in the prompt. A prompt that talks about an attached or reference image while `images` is empty is rejected before sending; pass `noReferences: true` only if no image is meant.
- In the prompt, refer to images by position: "Image 1 is the character, image 2 is the pose".
- After the job, check `References sent: N` in the result. If N is lower than the images you meant, generate again with the right `images`.
- Full argument list, types, response and error formats: call `mythic_help` (or read `docs/AI_MANUAL.md`).
<!-- mf-references:end -->

## Full description (for search)
Make an animated GIF with Gemini through MythicFrame BEI (no API key). Saves the raw animated file (.gif, animated .webp or .mp4) in outputs/bei without flattening it.
