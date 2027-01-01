---
name: combat-feel
description: "Combat you can read, with no clipping: attack warnings, block, parry, dodge, roll, dash; long weapons, spears, arms and jumps that never go through walls or enemies. Load before making or judging any fight or attack clip."
---

# Combat feel: readable fights, nothing clips

Works for Unreal and Unity, hero and enemies. Load with it: `human-anatomy` for any clip, `fp-hand-posing` for any grip.

| Read | When |
|---|---|
| `references/signals.md` | choosing how the player is warned and answered (16 signals, 10 shipped games, complaints and fixes) |
| `the visual picture guide (PDF, not in this kit)`, pages 53 to 58 | pictures of each signal, for a concept or to show the person. Do not load the whole file |
| `_reference/rules/WEAPON_CLIPPING.md` | any weapon, lunge, jump, dash or roll: the case table, numbers and tests |
| `_reference/rules/MOTION_AND_CONTACT.md` | hit contact, stop distance, knockdowns, fast taps, room per clip |

## Order of work for each attack
1. **Answer first.** Write what the player should do: block, parry, dodge, jump, step away. One clear answer per attack.
2. **Wind-up pose.** The last frame before the strike reads as a black shape from the play camera. Same warning = same answer in the whole game.
3. **One extra warning at most,** light and sound together, at least 0.5 s before contact on normal enemies. Never colour alone.
4. **Windows.** Parry about 0.17 s before contact at `normal`, dodge safe frames about 0.3 s, block any time. Then a pause where the player can hit back. Tune in the game, these are starting values.
5. **Room.** `clip_room.py --weapon <cm>` on the clip, then the attack table gets reach, arc and height. In play: swing, else thrust, else jab, else shove.
6. **Contact.** The hit starts only when the blade really reaches the body. Stop distance is set before the lunge, never corrected after.
7. **Result.** Block, parry, dodge, perfect dodge and being hit each look and sound different.

## Nothing clips
- Third person: `python _tools/stamp_kit.py <Game> <Prefix> ReachGuard` in the first playable build (wiring: `_shared/ReachGuard/README.md`, copy in `kit/`). First person: `FPHoldGuard`.
- Unity: same method, `Physics.SphereCast` from fist to both ends, `CapsuleCast` for the dash end point. Port the logic from `kit/PFXReachGuard.cpp`.
- Taking no damage in a roll never means passing through bodies. Test where the move ends before it starts.

## Done only when
- A stranger looking at the wind-up frame can say the answer.
- The run has 0 `QA-VIOLATION weapon-clip`, `weapon-body`, `arm-clip`, `body-wall`.
- These were played with real keys, longest weapon, seen from the side: fast W taps at a wall and on a ramp, a spin in the narrowest corridor, a jump at a wall and under the lowest ceiling, an attack chest to chest, a dash and a roll into one enemy, three enemies, and one with a wall behind.
- 12 frames at 30 fps of each attack, parry, dodge and hit were looked at full size.

## Hook
`hooks/combat_hook.py` reminds the AI of this skill when a request or a code edit is about fighting. On another computer add its two lines (top of the file) to `.claude/settings.json`. Test: `python hooks/combat_hook.py test`.
