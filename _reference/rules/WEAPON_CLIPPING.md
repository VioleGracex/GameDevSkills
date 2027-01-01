# Long weapons, stretched arms, dashes and rolls never clip (person's rule, 30 Dec)

For every third-person fighter, hero and enemy, in every engine. First person has its own guard (`_shared/FPHoldGuard`).
Read with `MOTION_AND_CONTACT.md` 2, 5b and 6. Code: `_shared/ReachGuard`. Skill: `combat-feel`.

**The rule in one line:** the capsule only protects the trunk. Anything that reaches past it (weapon, arm, lunge, dash, roll) is tested on its own, before and while it moves.

## The cases
| Case | What goes wrong | Do this | Numbers |
|---|---|---|---|
| Holding a spear near a wall, corner or ramp | the tip goes in before the body stops | trace from the fist to both ends each frame: slide it back through the hands, then turn it up along the wall | starts 0.1 s early, stays up 0.35 s after the wall is gone |
| Holding a sword or axe near a wall | the hand cannot slide on a hilt | turn it only; the hand bone turns with it | same |
| Jumping | the tip hits a ceiling, a ledge or the wall you jump at | the guard runs in the air too, both ends, ceilings included | a leap attack asks for room first (`HasRoom`, `Up`) |
| Arm stretched out | the hand goes through, and turning the weapon does not help | trace chest to hand; the body steps back, swept | at most 360 cm/s, never a teleport |
| Swinging in a narrow place | the blade cuts through a wall for the whole swing | ask before the swing: swing, else thrust, else short jab, else a shove | `PickMove`; a lane every 15 degrees |
| A swing meets a wall or post | the blade passes through | sweep the blade between frames; at first contact stop the clip and play the recoil, with sparks and sound at that point | same frame; the game never plays the hit-on-body cue |
| Holding a spear with an enemy close | the shaft lies inside them | bodies count as solid for the hold: it lifts or turns away | trunk = 62% of the capsule radius |
| Stabbing an enemy close up | the spear comes out of the back | the target stops the point | at most 5 cm into the target (13 cm if the point visibly sticks in) |
| Lunge at an enemy | the attacker ends inside the target | stop distance is set per attack, before it starts | both radii + 10 cm |
| Dash into enemies | same, and the pushing apart looks like a jump | cut the dash short in front of the first body | `SafeTravel(dir, cm)` |
| Roll through enemies | the roll ends inside somebody when the safe time runs out | test the END point first: go past if there is room, else stop in front | `SafeTravel(dir, cm, true)`, up to 35% further |
| Still overlapping (moved by something else) | a snap apart in one frame | push apart sideways, swept | at most 360 cm/s |
| Grab, execution, throw | two clips that do not know each other | one paired move with one shared root; check room for both first | `paired-move` skill |

**Safe frames are not a licence to clip.** Taking no damage and passing through a body are two separate switches. Default: a roll takes no damage and still goes round people. Only a move that is meant to pass through (a small, fast hero past a big enemy) switches the body block off, only for the frames where the body is really crossing, and switches it back on when the capsules are apart.

**A weapon longer than its owner** (tip over 1.2 x body height from the fist) needs all of these before its first playable build: a raised or shouldered carry for running, a thrust that works in a corridor, a guard stance with the point pulled in, and level corridors at least as wide as the short attack needs.

## Order when it still touches
1. Slide the weapon through the hands (shafts only).
2. Turn it: along the wall and up, then the nearest free lean.
3. Against a wall: step the body back, swept. **Against an enemy: the enemy gives way (swept, with its own step or flinch), never the player.** An enemy too heavy to move stays; the player gets a short close-range attack and a small overlap is accepted in the live frames.
4. Never: shrink the weapon, hide it, draw it on top of the wall, or make the capsule as wide as the spear. The capsule covers the body's own widest pose; the weapon has the guard.

**The guard never costs the player a hit (person, 31 Dec: "it pushes me so i cant land hit").** ExampleGame walked its hero back up to 70 cm before each blow and up to 260 cm/s during it. Only a landed enemy hit moves the player. Hits are tested from the chest outward, so a body closer than the blade still counts. Chest to chest: 10 of 10 blows land, and he moves back 0 cm.

## Prove it (a check that can fail)
- `clip_room.py --weapon <cm past the fist>` for every attack clip, then `HasRoom` with those numbers. Directions come from the hips on the first frame: in a side-on stance the thrust shows under left or right, so use the largest one as the reach.
- The guard logs `QA-VIOLATION weapon-clip` (over 2 cm in a wall), `weapon-body` (over 6 cm in a body) and `arm-clip` (over 2 cm), each after 3 frames in a row. Zero in the run.
- Play these with real keys, longest weapon, side camera: tap W fast at a wall and on a ramp; spin in the narrowest corridor; jump at a wall and under the lowest ceiling; walk chest to chest with an enemy; attack from there; dash and roll into one enemy, into three, and into one with a wall behind.
- Enemies too: the biggest enemy with the longest weapon in the smallest room it can enter.

## What shipped games do (researched 30 Dec)
No game found solves it in one way; they combine these.
- **Test ahead and lift the weapon.** Unreal developers trace in front of the weapon, switch to an up or down pose and block the attack until it is clear ([Epic forum](https://forums.unrealengine.com/t/how-can-i-prevent-a-third-person-mesh-from-clipping-into-walls-and-stuff/604237), [GameDev.tv](https://community.gamedev.tv/t/weapon-clipping-through-walls-solutions/230541)).
- **Let the wall stop the blade.** In Mordhau a halberd swung in a corridor catches on walls and ceiling ([bit-tech](https://bit-tech.net/reviews/gaming/pc/mordhau-review/1/)), so spears are for thrusting there ([review](https://gamearchitect.home.blog/2019/06/20/mordhau-review/)). Several rays along the weapon do the test ([paper](https://assets.ctfassets.net/y4twieuxp19i/2wqlZuwkIgg86cCckQcQYY/25e752b714b77289fa2262400a3c99db/Paper.pdf)). Players complain when only the strike collides and the wind-up does not ([Steam](https://steamcommunity.com/app/629760/discussions/0/3088885996481710788/?ctp=2)): keep the guard on during the wind-up.
- **Keep trunks apart, not arms.** Street Fighter's collision boxes sit on the torso only. Some moves have none, so fighters pass; if they still overlap when it ends, they are pushed off to one side ([Capcom](https://game.capcom.com/cfn/sfv/column/131422?lang=en)).
- **Plan the distance before the hit.** CryEngine slides both fighters to an ideal attack distance ([docs](https://docs.cryengine.com/plugins/viewsource/viewpagesrc.action?pageId=1048783)). The Last of Us Part II plays matched attacker and defender clips with target tracking ([GDC slides](https://media.gdcvault.com/GDC+2021/Melee+AI+in+The+Last+of+Us+Part+II.pdf)). In Unreal, Motion Warping moves the root to a named point ([Epic](https://dev.epicgames.com/documentation/unreal-engine/motion-warping-in-unreal-engine)): put that point in front of the target, never on it.
- **Root motion alone is not enough:** the capsule slides along the enemy during the lunge, so forward motion stops on contact ([Epic forum](https://forums.unrealengine.com/t/character-movement-and-collision/455069)).
- **Safe frames** in souls-like rolls remove damage only; they say nothing about the body on screen ([Elden Ring wiki](https://eldenring.wiki.fextralife.com/Dodging)).

Not confirmed: how FromSoftware moves rolling bodies past each other, and the exact numbers in God of War. Our numbers above are our own, from ExampleGame's pike and the ReachGuard test, not from those games.
