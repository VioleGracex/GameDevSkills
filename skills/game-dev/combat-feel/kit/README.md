# ReachGuard 1.0.0: long weapons, arms, dashes and rolls never end up inside walls or people

For every third-person fighter, hero and enemy. Plain C++, no Blueprint. First person uses `FPHoldGuard`.
Rules and the case table: `_reference/rules/WEAPON_CLIPPING.md`. Edit only the copy here, then re-stamp.

## Add it
1. `python _tools/stamp_kit.py <Game> <Prefix> ReachGuard`, and add the folder to `PublicIncludePaths` if the game needs it.
2. In the character:
```cpp
// when the weapon mesh is set. Grip and axis in the weapon's own space, axis towards the tip
Guard.Init(this, TEXT("hero"));
Guard.SetWeapon(Weapon, GripLocal, FVector::ForwardVector, E<Prefix>ReachHold::Shaft); // Hilt for swords
// Tick, last, after the pose (tick group TG_PostPhysics or after the mesh): where the hand would put it
Guard.Place(Dt, WantedWeaponWorldTransform);   // moves the weapon; do not set it yourself
// the fist follows: rotate hand_r by Guard.HandTurn() in the AnimInstance, at most the wrist limit, the arm takes the rest
```
3. Attacks:
```cpp
const int32 M = Guard.PickMove(Rooms, GetActorForwardVector()); // swing, thrust, jab; INDEX_NONE = shove
Guard.SetTarget(Foe); Guard.SetSwinging(true);                  // strike frames only, not the wind-up
if (Guard.HitWorld(&At, &N)) { /* stop the clip, recoil, sparks and clang at At */ }
Guard.SetSwinging(false); Guard.SetTarget(nullptr);
```
4. Dash, lunge and leap: `Dist = Guard.SafeTravel(Dir, 400)`. Roll that passes people: `Guard.SafeTravel(Dir, 400, true)`. Scale the clip or its speed to that distance.
5. Respawn, teleport or weapon swap: `Guard.Reset()`.

## Good to know
- The world must block `ECC_Visibility`; it tests the drawn triangles (`bTraceComplex`).
- People are tested as trunks (62% of the capsule radius). Set `TrunkShare` for very wide or thin bodies.
- Two-handed weapons: after `Place`, put the second hand on its own spot of the shaft (IK, reach at most 90%).
- Cost: a few sweeps per fighter in the open, more beside a wall. For crowds, run it on the nearest 8 fighters.
- It logs `QA-VIOLATION weapon-clip`, `weapon-body` and `arm-clip`.
- Test project: `_shared/_built/ReachGuardTest` (`run.sh build`, `run.sh test`).
