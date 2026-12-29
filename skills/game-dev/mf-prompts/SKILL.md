---
name: mf-prompts
description: "Special prompts: clothes, pose, map grid, frame, props, art styles."
argument-hint: "<asset type> <description>"
---

# MythicFrame specialised prompts (`/mf-prompts`)

## Build, then render
1. Call the matching `prepare_*` tool. It only returns a prompt and the aspect ratio to use; nothing is generated.
   - `prepare_illustration_prompt`: characters, creatures, scenes. Options: `framing`, `viewpoint`, `characterPose`, `lookTarget`, `expression`, `chibiMode` + `chibiRatio`, `noCharacters`, `biologicalEraser`, `backgroundMode`.
   - `prepare_clothes_prompt`: outfits worn (`renderMode: 'character'`) or hollow garment assets (`'asset'`).
   - `prepare_pose_studio_prompt`: a pose, optionally with `joints` as 0-100 percentages.
   - `prepare_character_bible_prompt`: the same character in many pictures. Send the same `traits`, `proportions`, `signatureItems` and `palette` every time; change only `prompt` and `outfit`.
   - `prepare_turnaround_prompt`: four-view model sheet (`view: 'sheet'`) or a new camera angle of image 1 (`view: 'angle'`, `angle`, `tilt`, `distance`).
   - `prepare_animation_prompt`: animated GIF (`mode`, `loop`, `cameraLock`). Send it with the same `mode`.
   - `prepare_sprite_strip_prompt`: 3-8 animation frames in one row (`action`, `frameCount`, `direction`).
   - `prepare_map_grid_prompt`: `mapType` map, tileset or seamless texture (`viewMode`, `gridWidth`, `gridHeight`, `preset`, colors, light, detail).
   - `prepare_frame_prompt`: card frames / UI borders (`elements`).
   - `prepare_background_asset_prompt`: backgrounds and patterns (`patternType`).
   - `prepare_ui_reimagine_prompt`: restyle a UI screenshot (pass the screenshot as `images`).
   - `prepare_extract_clothes_prompt`: strip the body from a character image, keep the outfit (pass the image as `images`).
2. Call `mythic_bei_generate` with that prompt, `rawPrompt: true`, the returned `aspectRatio`, any reference `images`, and `transparentBackground: true` when the prompt targets a cutout background (the tool's note says so; pass on the `keyColor` it names, if any).

## Text helpers (answer these yourself; no image)
- `prepare_sprite_sheet_prompts` (`frameCount` 1-32): a list of sprite poses.
- `prepare_card_suggestions_prompt` (`artPrompt`): card names and effects.

## Other tools
- `mythic_heal_cutout` (`image`): turns a picture on a flat green, blue or magenta background into a clean transparent PNG with a proof sheet. Run it after every cutout.
- `mythic_extract_props` (`image`): JSON breakdown of a character's props and garments, with a prompt per item.
- `mythic_bei_editor_action`: Gemini editor edits (`isolate_object` with `coordinates`, `brush_edit` with `maskStrokes`, `split_layers`, `transparent_cutout`, `recolor_hex` with `hexColor`). Slower than a normal generation; use only for local edits.
- `mythic_list_art_styles`, `mythic_apply_art_style`, `mythic_create_art_style`: read and change the active style in the project's `mythic_project.json`.

Report generated images as an embedded image plus a clickable file link, with file size, aspect ratio, and the active chat name and account from the result.

<!-- mf-references:start -->
## Reference images (never skip)
- Pass every reference image in `images`: an array of absolute file paths, one per image (`images[0]` is the main subject). That exact name only: `referenceImages`, `references`, `refs` and the like are wrong.
- Never only mention a reference in the prompt. A prompt that talks about an attached or reference image while `images` is empty is rejected before sending; pass `noReferences: true` only if no image is meant.
- In the prompt, refer to images by position: "Image 1 is the character, image 2 is the pose".
- After the job, check `References sent: N` in the result. If N is lower than the images you meant, generate again with the right `images`.
- Full argument list, types, response and error formats: call `mythic_help` (or read `docs/AI_MANUAL.md`).
<!-- mf-references:end -->

## Full description (for search)
Build specialised MythicFrame image prompts (illustration, clothes, pose, character bible, turnaround, animation, sprite strip, map grid, tileset, seamless texture, frame, background, UI reimagine, outfit extraction), extract props from a character image, run Gemini editor actions, and manage project art styles. Use when an asset type needs MythicFrame's dedicated prompt rules before generating.
