# Moved from CLAUDE.md on 2026-12-06 (same rules, loaded only when needed)

## 3D character and clothing mesh rules (strict)
When making or changing 3D characters, outfits or props (Blender, Python or Unreal):
1. **No detached limbs or sleeves.** Never build sleeves or arms as separate cylinders or capsules stuck onto a torso. Extrude sleeves continuously from the torso's shoulder loops, or weld the vertices and smooth normals across the seam, so outline and cel shaders draw no black rings at the shoulders.
2. **Clothes come from the body mesh.** Build shirts, jackets, dresses and belts by duplicating and offsetting faces of the base body (or shrinkwrap with a clean positive offset), never from floating primitive shapes placed round the character.
3. **No skin clipping.** Hide the body where clothes or armour cover it fully, by the method in `_reference/rules/HIDE_COVERED_BODY.md`: delete covered faces for a fixed outfit, or use body regions with `ShowMaterialSection` for gear that changes in play. Keep under-layers at openings, and judge it in game. Give collars, cuffs and belts real thickness (solidify) with slight clearance, so they never clip into the neck, wrists or torso.
4. **Weights transferred at the joints.** Transfer skin weights from the rigged base mesh to every clothing piece and accessory (nearest-surface interpolation), and smooth the weights across the clavicle, shoulder and elbow, so nothing tears or gaps in animation.
5. **Held props.** Put each prop's pivot at its grip point, attach it to the hand socket, and check finger and palm clearance, so no mesh clips through the hand.
