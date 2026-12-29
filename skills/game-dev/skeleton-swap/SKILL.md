---
name: skeleton-swap
description: "Rig a new human or retarget clips: choose the skeleton once. Also for twisted arms or broken wrists after a retarget."
---

# Skeleton swap

Read `_reference/SKELETON_SWAP.md` in full and follow it. It is the only copy of the rules, shared with Gemini.

- New human character: swap it onto the Mesh2Motion skeleton once, keep the artist's weights, then play the clips uncorrected.
- Never swap a rig that is already locked in a game, and work on a copy first.
- It is still in test: check "Not proven yet", and tell the person if the job depends on an unproven part.
- After any test, add the result to its "Findings log" and update the sections it changes.

## Body type (13 Dec)
**Clip body type matches the character (person's rule, 13 Dec).** Before choosing a clip, check it was made for this body: a woman's clip (narrow, crossing walk; arms close in; hip sway) on a man's broader body sends the elbows into the torso, crosses the knees and breaks joints, and a man's clip on a slim woman swings the arms wide of the body. Search with the body in the words (`clip_search.py "male walk"`, which marks each `BODY: female/male clip` and ranks the other kind down), use one clip set per body type, and never share a set between men and women. On a skeleton swap or retarget, the clip skeleton's proportions must match the character: `anatomy_gate.py clips` now fails a clip whose skeleton has other shoulder-to-hip proportions, an elbow, forearm or hand more than 30% deep into the torso or hips, or knees that cross. Fix by picking the clip set for this build or re-proportioning the skeleton, never by patching joints.

## Full description (for search)
Load before rigging a new human character, choosing its skeleton, retargeting clips (Mesh2Motion, Quaternius, UE Manny), or when retargeted clips keep coming out wrong (twisted arms, bad lean, broken wrists). Explains how to put the character on the clip pack's skeleton once instead of bending every clip. In test; proven in Blender only.
