# AKIL3333/UE-Games vs our setup (2 Dec 2026)

Clone: `_reference/UE-Games/` (read only, nothing installed or run).

## Do NOT run `install_skills.sh` as-is
- It copies 21 skills into a game's `.claude/skills/` (overwrites same names) and adds `@ue-skills-workflow.md` to the game's `.claude/CLAUDE.md`.
- That workflow conflicts with our CLAUDE.md:
  - `ue-asset-modifier`: MetaHuman variants, **Meshy AI retexture (paid)**. Banned for us (MetaHuman, AI, paid).
  - `ue-asset-sources`: Sketchfab / BlenderKit fetchers. Licences must be checked per model.
  - Lighting skill: Lumen + hardware ray tracing. We use no Lumen by default.
  - Filming every take with clip checks. You told me no films and no autoplay runs unless asked.
  - Its own `Docs/asset_plan.md` and `PLAN_OK` gate, beside our kanban.
- `ue-character-movement` and `ue-procedural-generation` duplicate our user-level skills (differing versions). Its own script warns about this.

## Worth taking (copy pieces into `_tools/` or `_reference/`, not install)
| Piece | Why | Our gap |
|---|---|---|
| `ue-character-locomotion/scripts/PoseLog.h` + `motion_checks.py` | per-frame foot/pelvis log, foot slide and float check | rule "foot slide < 2 cm" has no tool |
| `ue-tool-control-rig-grips` (`contact_check.py`, `ArmLimits`, `GripHand`, `handjerk.py`, `gripflick.py`) | measured hand-to-prop contact, arm reach limits | "hand >10 cm from grip" / "IK beyond 90% reach" rules; FP Hand Studio is Blender-only |
| `ue-visual-quality/scripts/checks` (`check_cam_jumps`, `framing_check`, `exposure_curve`, `zfight_audit`, `passthrough_check`) | camera cut, framing, exposure, z-fight scans on a film | we have flicker + near-black only |
| `ue-tool-coacd` | convex collision for hollow props (cups, rings) | none |
| `ue-tool-surge-xt` | synth for SFX/music (GPL tool, output ours) | sound is ad-hoc |
| `ue-character-locomotion/references/animals.md` + WP* code | quadruped gait/steering | fits our non-human-hero advice |
| `ue-tool-rigify`, `ue-tool-instant-meshes`, `ue-tool-material-maker`, `ue-tool-unreal-insights` | tool how-tos | optional |

## Skip
`ue-asset-modifier` (MetaHuman/Meshy), `ue-game-setup` (bash/Linux paths, `/opt/UnrealEngine`; we have editor_ready.py), the workflow CLAUDE.md.

## Possible bounty PRs (public, need your OK each)
- `install_skills.sh` overwrites same-name skills silently: add a `--dry-run` / skip-if-exists.
- `ue-asset-modifier` lists paid AI (Meshy) and MetaHuman without a licence/contest warning up front.
- Windows: the scripts are bash with Linux engine paths; `references/windows.md` only partly covers it.
