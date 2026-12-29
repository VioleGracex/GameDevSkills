# Hiding body parts under clothes and armour (every character; person's rule, 15 Dec)

**The rule:** where clothes or armour cover the body completely, that part of the body is not drawn. A body that stays under its clothes always pokes through somewhere: a knee in a stride, a shoulder in a swing. The other cause of see-through clothes is a garment with inside-out faces: TerracottaTail's kilt let the thighs show from behind. Shipped games solve this by hiding the covered body, never by hoping the gap holds.

## How games do it (research, 15 Dec)
| Method | How it works | Used in | When we use it |
|---|---|---|---|
| **Delete covered faces** | Body faces under the outfit are removed from the mesh before export. | Character Creator "Hide Inner Mesh" and auto-hide, which ray-casts from the body to the outer layer; most single-outfit games | **Default.** The character wears one outfit for the whole game. |
| **Body split into regions + hide by region** | The body is cut into material sections (head, torso, arms, hands, legs, feet). Each armour piece lists the regions it covers, and the game hides those sections while it is worn. | Modular-armour RPGs and MMOs ("body slots"); the inZOI masking system; UE `ShowMaterialSection` | Gear goes on or comes off during play: armour picked up, a cloak thrown off, a helmet knocked away. |
| **Opacity mask in the skin material** | A mask texture on the body's UVs cuts covered pixels with a Masked blend; one parameter per region switches it. | Character Creator texture masking; DAZ masks | The covered edge doesn't follow the mesh edges, or many outfits share one body. |
| **Shrink morph under tight clothes** | Body vertices under tight cloth move 3 to 5 mm inward, so the skin stays a little under the cloth. | Common fix in forum threads and Character Creator | Near openings (collar, cuffs, hem) where deleting would open a hole. |
| Mutable "Remove Unseen" / Clip Mesh with Mesh | Unreal's customization plugin removes hidden geometry at runtime. | UE 5.8 Mutable sample | **Not for us:** a plugin system with Blueprint-style graphs, and it breaks Chaos cloth. Listed only so nobody reaches for it. |

**Never:**
- `HideBoneByName` or scaling a bone to 0: it collapses every child bone and stretches the skin.
- Hiding the whole body.
- A gap pushed wider by code.

## Default method: delete covered faces (one fixed outfit)
Use `clothes_lib.Ctx.hide_body` in `.claude/skills/game-clothes/scripts/`. Like Character Creator, it casts a ray along each body face's normal to the garments.
1. **Only fully covered faces go.** A face is deleted only when all its corners are under cloth within `reach` (7 cm; 13 cm for loose skirts). This must hold in every pose of every clip, not just at rest. Test the widest poses: stride, swing, crouch, arms up.
2. **Keep 2 to 3 cm of skin past every opening** (neck, cuffs, hem, the open front of a coat, between armour plates), so you never see into a hollow body from the play camera.
3. **Loose openings get an under-layer:**
   - Under skirts, kilts, robes and wide sleeves, keep the body there but recolour it to the garment's inner colour and sink it 5 mm (`under_fn` / `under_mat`). A stride then shows cloth, never skin or an empty leg.
   - Under armour gaps (armpit, elbow, between plates), keep a dark cloth layer (gambeson, mail) instead of skin.
4. **Shoes and helmets:** feet inside a shoe built on a last, and the scalp under a full helmet, are always deleted (`drop`).
5. **Check the garment itself is drawn from both sides that a camera can see.** Faces must point outward (recalculate normals after any mirror). Openings a camera looks into (hood, sleeve, hem) need a back face or a two-sided material.

## Runtime method: regions and `ShowMaterialSection` (gear that changes in play)
1. In Blender, split the body into material slots along seams that a garment edge will cover:
   - `Head`, `Neck`, `TorsoUpper`, `TorsoLower`, `UpperArm_L`/`_R`, `Forearm_L`/`_R`, `Hand_L`/`_R`, `Thigh_L`/`_R`, `Shin_L`/`_R`, `Foot_L`/`_R`.
   - All the slots use the same skin material, so the seams don't show.
   - Cut each seam 2 cm inside where the covering garment's edge will be.
2. Each armour or garment class declares the regions it covers, as a bitmask in C++.
3. When gear changes, call `Body->ShowMaterialSection(SlotIndex, SectionIndex, bShow, LOD)` for every LOD. Do it in the same frame the gear attaches or detaches, so no frame shows the hole or the poke-through. Use `ShowAllMaterialSections(LOD)` to reset.
4. Keep Nanite off on skeletal meshes: Nanite ignores `ShowMaterialSection` (UE-369410).

## Checks before calling it done
- **In game, not Blender** (TerracottaTail: the kilt looked solid in Blender and was see-through in game). Check the play camera, front, side, back, from above and below, plus the widest pose of each clip.
- `clothes_lib.poke_through` on 6 to 7 frames of every clip reports 0 body vertices outside the cloth.
- Look into every opening from the play camera: no hollow body, no missing back faces.
- With runtime regions, take one still before and one after each gear change: no hole, no poke-through, no frame where both show.

## Sources
- Reallusion, hiding inner meshes (delete covered faces): https://manual.reallusion.com/Character-Creator-4/Content/ENU/4.0/08_Cloth/Hiding_Inner_Meshes.htm
- Reallusion, automatically hiding inner meshes (ray cast to the outer layer): https://manual.reallusion.com/character-creator-4/content/enu/4.0/08_Cloth/Automatically_Hiding_Inner_Meshes.htm
- Reallusion, texture masking method: https://manual.reallusion.com/Character-Creator-4/Content/ENU/4.0/08_Cloth/Using_Texture_Masking_Method.htm
- Reallusion, hiding body meshes by faces: https://manual.reallusion.com/Character-Creator-4/Content/ENU/4.0/08_Cloth/Hiding_Body_Meshes_by_Faces.htm
- inZOI mod kit, masking system (body regions per outfit): https://mod-docs.playinzoi.com/ModKit/project/CAZ/Guide/03.%20Masking%20System.html
- UE forum, do games hide the body under clothing (modular body pieces): https://forums.unrealengine.com/t/do-video-games-hide-the-player-model-underneath-the-clothing/33335
- UE forum, poke-through advice (opacity mask, shrink morph): https://forums.unrealengine.com/t/please-little-help-or-advise-when-dealing-with-poke-through-issue/253814
- UE API, ShowMaterialSection: https://dev.epicgames.com/documentation/unreal-engine/BlueprintAPI/Components/SkinnedMesh/ShowMaterialSection
- UE forum, hide specific body parts on a mesh: https://forums.unrealengine.com/t/hide-specific-body-parts-on-a-mesh/461476
- UE issue UE-369410, Nanite skeletal meshes ignore ShowMaterialSection: https://issues.unrealengine.com/issue/UE-369410
- Epic, Mutable sample for UE 5.8 (Remove Unseen): https://www.unrealengine.com/news/mutable-sample-for-runtime-character-customization-now-updated-for-ue-5-8
- UE forum, Mutable Clip Mesh with Mesh breaks Chaos cloth: https://forums.unrealengine.com/t/2854407
