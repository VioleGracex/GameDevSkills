# Patch for `.claude/skills/game-clothes/SKILL.md`

Written 7 Dec 2026 from PatchTheColossus keeper v3. It is not applied yet: a side session can't write inside `.claude/`. Apply it from the main session, or by hand.

## 1. After the line "Load `human-anatomy` and `depth-fighting` too." add

> For a character sculpted by script (SDF, claymation), also read `_reference/rules/SDF_CLAY_PIPELINE.md` and the section "Procedural / SDF garments" below.

## 2. Append to "Failures already paid for"

- **Whole character as one smooth-blended SDF field** (PatchTheColossus keeper, 7 Dec): hair melted into the beanie, the scarf into the chin, mitts into sleeves, and the person called it "liquified". Each garment group is its own mesh with crisp seams.
- **Bucket beanie:** a flat-topped cylinder with 30 fine ribs and hanging capsule locks under it read as a flowerpot with chocolate drips. Use a rounded dome hugging the skull, a turned-up cuff, a pom-pom, broad ribs, and fat side-swept locks.
- **Fine knit ribbing at grid scale:** zigzag moiré on the scarf. Keep rib width ≥ 8× the mesh step.
- **Hard painted masks** (mouth, brows, laces): stair-stepped edges. Use 5 mm soft-edged masks.

## 3. New section before "Where this came from"

## Procedural / SDF garments (code-made characters, claymation games)
When a character is sculpted by script (signed-distance fields → marching cubes) rather than built from a body mesh in Blender, follow `_reference/rules/SDF_CLAY_PIPELINE.md`. The parts that matter for clothes:
1. **One mesh per garment group** (`GROUPS` in `PatchTheColossus/Tools/ptc_keeper2.py`; the meshing loop in `ptc_sdf.py`):
   skin · hair · beanie · cuff · pom-pom · scarf · coat · hem band · pocket · knit cuffs · mitts · mitt cuffs · trousers · boots · soles · boot cuffs · apron · belt · pouch.
   Smooth blends happen only inside a group. Save each group alone in `parts/` and show the new ones.
2. **Layer offsets still apply.** Each garment sits on the layer under it with a visible seam (≥ 3 mm gap or a clean overlap), never blended into it. Cuffs, hems and collars have real thickness.
3. **Realistic material read first** (knit, quilted nylon, leather, felt), then the clay stylisation as material and shape softening on the same layout.
4. **Rig:** bone heat plus a nearest-weighted-vertex fallback for hidden shells (`blender/ptc_rig.py`). The head zone stays rigid on the head bone.
5. **Check:** the five-view sheet (front, ¾, side, ¾ back, back) plus a head crop at full size. Look for melting, drips, moiré, jagged paint and silhouette faults before the person sees it.
