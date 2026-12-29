# 2D Character Traits & Expectation Contract (`--spec`)

This module turns `anatomy-2d-sheets` into a **complete 2D character QA skill** (not just anatomy):
1. **Anatomy** — species-aware & art-style / chibi-tier aware pose, joint, and proportion checks.
2. **Traits Contract** — checks every image against an expected `spec.json` (what the character *must* have, *must not* have, and what is *missing or broken*).
3. **Static vs Anim QA** — `--mode static` for still art/cards/CGs vs `--mode anim` for GIFs/sprite sheets.
4. **Red-Pen Annotation** — numbered contact sheets, callout boxes/arrows, and `.md` fix lists via `annotate_2d.py`.

## Spec Schema (`spec.json`)
Copy [../spec_example.json](../spec_example.json) and fill in the character's design contract before reviewing:

| Field | Required | Meaning |
|---|---|---|
| `name` | yes | Character name (stamped in header & fix list) |
| `species` | yes | One of the 9 species keys in `species_profiles.md` |
| `race` | yes | In-game race label (e.g. `Horned Demon`, `Slime`, `Mech`) |
| `humanoid` | yes | `true` / `false` (explicit gate so non-humanoids never get humanoid rules) |
| `style` | yes | Primary art style (`exaggerated_cartoon`, `monstrous_zombie`, `anime_stylized`, `chibi`, `pixel_art`, `realistic`) |
| `chibi_tier` | optional | `chibi_sd` (1.5–2 heads), `chibi_classic` (2.5–3 heads), or `chibi_tall` (3.5–4 heads) |
| `limb_count` | optional | Expected visible limb count (e.g. `4`, `6`, `8`, `0` for slime) |
| `expected_traits` | yes | Object of `{trait_name: expected description}` — each must match unless marked `"none"` |
| `optional_traits` | optional | Traits that may appear or be omitted without failing |
| `forbidden_traits` | optional | Traits that must **never** appear (e.g. `deleted irises`, `unexpected wings`, `extra fingers`) |

## Standard Trait Defect Labels
- **`MISSING TRAIT: <name>`** — spec requires it (e.g. `horns: 2 curved horns`), but it is missing on the image/frame.
- **`EXTRA TRAIT: <name>`** — spec says `"none"` or lists it in `forbidden_traits`, but it appeared (e.g. accidental wings/tail).
- **`DELETED IRISES`** — eyes are blank/smeared/hollow or irises disappeared (common AI-generation defect).
- **`TRAIT DRIFT: <name>`** — trait exists on some views/frames but changes shape, side, count, or disappears on others (e.g. pointed ear visible on Chibi, hidden on FullBody).
- **`WRONG LIMB COUNT`** — limb/finger count does not match `limb_count` (e.g. spider drops from 8 legs to 6).
- **`PALETTE DRIFT`** — hair, eye, skin, or outfit colors shifted away from the reference/spec.
- **`MISSING INFO`** — the spec itself is incomplete for a trait the reviewer needs to judge; flag it in the `.md` report and **ask the user** instead of guessing.
