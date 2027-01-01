# Combat signals: how the player knows what to do

From chapter 15 of `the visual picture guide (PDF, not in this kit)` (pages 53 to 58), where every signal has a picture. Load only when choosing signals.

## Warning

| Signal | What the player sees | Use it for |
|---|---|---|
| Readable wind-up | The enemy pulls the weapon far back and holds the pose for a moment. The body alone tells you what is coming. | Every attack. All other warnings are extras on top of this one. |
| Weapon glint | One small star of light on the blade, just before the strike. | Attacks the player can answer with a parry. |
| Danger mark | A red sign over the hero for a moment, with its own sound. It says "a normal block will not work". | Special attacks: thrust, sweep, grab. |
| Closing ring | A circle shrinks onto the weapon. When it closes, the hit lands. | Teaching the timing. Also an easy-mode helper. |
| Delayed swing | The weapon stops in the air longer than you expect, then falls fast. It catches players who press too early. | Bosses, after the player has learned the normal rhythm. Add a second cue when it finally falls. |
| Red body glow | The whole enemy lights up, not only the weapon. You see it even in a crowd. | The biggest attack an enemy has. |
| Open-hand grab | Empty hands, fingers wide, arms open. No weapon means: do not block, get away. | Attacks that go through a block. |
| Low sweep | The enemy drops low and dust shows the path at foot height. | Attacks the player should jump over. |

## Answer

| Signal | What the player sees | Use it for |
|---|---|---|
| Plain block | Small dull sparks, a thud, and the hero slides back. It worked, but it cost something. | The safe answer. Keep it weaker than a parry in every way. |
| Perfect parry | A bright star where the blades cross, a thin ring, long sparks, a loud clear ring and a short freeze. | The best answer. It must look and sound like a win. |
| Guard break | The shield arm flies open and the hero stumbles. The player sees why the next hit will hurt. | Too many blocks, or blocking a heavy attack. |
| Open for a big hit | The enemy drops to one knee and one glowing point says "strike here now". | The reward after good parries. Hold it long enough to walk up. |
| Dodge roll | A fast tumble with low dust. For a short part of it the hero cannot be hurt. | Grabs, huge weapons and anything you cannot block. |
| Perfect dodge | The world slows and turns cold, and only the hero keeps full colour. A ghost copy stays where he stood. | A reward for dodging at the very last moment. |
| Spear stamp | The hero pins the spear to the floor with one boot and the enemy is pulled forward. | A special answer to a thrust. |
| Jump the sweep | The hero goes over the weapon, and a pale trail under his feet proves it missed. | The answer to a low sweep. |

## The body tells the answer

| Enemy pose | Answer | Why |
|---|---|---|
| Weapon pulled back to the side or over the shoulder | Block or parry | A normal swing. The body shows the direction. |
| Point of a spear or sword aimed at you, elbow pulled back | Parry, side step or stamp | It is narrow, so stepping back does not help. |
| Very low body, weapon near the floor | Jump | It hits the feet and is wide to the sides. |
| Empty hands, arms open | Dodge away | A grab ignores the shield. |
| Slow, huge raise of a heavy weapon | Dodge to the side | Too heavy to block without a price. |
| Mark on the floor | Leave the marked place | The floor shows where, the body shows when. |

## How shipped games do it

| Game | Signal | Meaning |
|---|---|---|
| Sekiro | Red danger sign over the hero, with its own sound | A block will not work. The same sign is used for every kind, so you read the body: thrust, sweep or grab. |
| Dark Souls 3, Elden Ring | Mostly the enemy's body and weapon | No colour code. You learn each swing. Bosses also hold a swing to catch early rolls. |
| Lies of P | Enemy glows red | Only a perfect guard stops it, or being out of reach. |
| God of War Ragnarök | Yellow, red or double blue ring | Yellow: parry it, a plain block breaks. Red: dodge. Blue: hit first with the shield. |
| Ghost of Tsushima | Blue or red glint on the weapon | Blue: can be parried once you have the skill. Red: dodge. Players hear the red sound a moment before they see the light. |
| Stellar Blade | Yellow, blue or purple flash | Yellow: dodge. Blue: dodge towards the enemy. Purple: dodge backwards and strike back. |
| Nioh 2 | Red glow on the enemy | Use the special counter just before it lands. |
| Bayonetta 2 | Flash of light or a clear pose | Dodge at the last moment and time slows down. |
| Monster Hunter Wilds | The monster's big body movement | A perfect guard answers with a flash and its own sound. |
| Clair Obscur: Expedition 33 | The sound of the attack itself | The whoosh is loudest at the moment to press. The team chose this over a "press now" beep. |

## The result must look and sound different

| Result | See | Hear | Freeze and shake |
|---|---|---|---|
| Plain block | Small dull sparks, hero slides back | Low thud | 2 to 4 frames, tiny shake |
| Perfect parry | Bright star, thin ring, long sparks, enemy's weapon thrown back | Loud, high, clear ring | 10 to 16 frames, small zoom |
| Dodge | Dust at the feet, weapon trail misses | Cloth and a whoosh going past | No freeze |
| Perfect dodge | World dims and slows, hero keeps his colour | Deep drop, then quiet | Slow time for about 1 second |
| Guard break | Arm thrown open, pale shards | Crack, then a gasp | 6 to 10 frames, medium shake |
| You were hit | Body bends away, red edge on the screen | Wet or heavy hit, a grunt | 6 to 8 frames, short shake |

## Player complaint and fix

| Complaint | Fix |
|---|---|
| I never saw it coming | Give the wind-up a bigger pose and hold it. The last frame before the strike must read as a black shape. |
| I saw it, but had no time | Move the flash and sound earlier: at least 0.5 seconds before contact on normal enemies. |
| I pressed and still got hit | Show the parry window on screen while testing. Start the hit only when the blade really reaches the body. |
| Did I block or parry? | Make the block smaller, darker and lower in sound. Freeze time only on the parry. |
| Too many effects, I lost the enemy | One warning at a time. Clear old sparks before the next wind-up. Never cover the enemy's arms. |
| Hit from behind, off screen | Enemies outside the view wait, or show a small arrow at the edge and play their sound from that side. |

## Sources

- [Sekiro: combat and dangerous attacks](https://sekiroshadowsdietwice.wiki.fextralife.com/Combat)
- [Sekiro: deflect timing](https://sekiroshadowsdietwice.wiki.fextralife.com/Deflection)
- [Dark Souls 3: frame sheet](https://github.com/gastevens/dark-souls-3-mechanics-cheat-sheet/blob/master/ds3mechanicscheatsheet.md)
- [Elden Ring: safe frames in a roll](https://eldenring.wiki.gg/wiki/Invincibility_Frames)
- [Elden Ring: delayed attacks](https://automaton-media.com/en/?p=10577)
- [Lies of P: red attacks](https://segmentnext.com/lies-of-p-red-attack)
- [God of War Ragnarök: ring colours](https://www.gamepressure.com/god-of-war-ragnarok/how-to-react-to-colored-enemy-attacks/z11056e)
- [Ghost of Tsushima: combat tips](https://gamesradar.com/ghost-of-tsushima-tips)
- [Stellar Blade: flash colours](https://game8.co/games/Stellar-Blade/archives/452395)
- [Nioh 2: burst counter](https://attackofthefanboy.com/guides/nioh-2-how-to-burst-counter/)
- [Bayonetta: slow time after a dodge](https://bayonetta.fandom.com/wiki/Witch_Time)
- [Monster Hunter Wilds: perfect guard](https://destructoid.com/how-to-perfect-guard-and-power-clash-in-monster-hunter-wilds)
- [Expedition 33: parry sound (GDC talk)](https://tech.yahoo.com/gaming/articles/parrying-not-easy-clair-obscur-152202997.html)
- [Enemy attacks and telegraphing](https://gamedeveloper.com/design/enemy-attacks-and-telegraphing)
- [Reaction times to light and sound](https://bionumbers.hms.harvard.edu/bionumber.aspx?id=110800)
- [Hit feedback in frames](https://gamedesignerx.com/blog/hit-feedback-in-frames-designing-impact-with-hit-stop-shake-and-knockback)
- [Xbox guideline 103: not by colour alone](https://devdocs.xbox.com/gaming/accessibility/xbox-accessibility-guidelines/103)
