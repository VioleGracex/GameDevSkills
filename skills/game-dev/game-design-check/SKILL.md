---
name: game-design-check
description: "Game design check: is it fun, a new idea, one rule or mechanic, a small prototype test, boss and enemy fights, economy and upgrades, first minutes, control feel, camera for the genre. Load before building a new game's core or when play feels dull."
---
# Game design check

Use it on an idea, a prototype, a fight, an economy or a first level. Pick only the parts that fit the question. Work from the brief and the newest playable build, not from a genre label.

## 1. The promise (new idea, or "why is it not fun")
1. Write what the player does in one sentence with a verb, a cost and a visible result. No genre names, no praise words.
2. Write a second, truly different version of the same starting situation. Compare the two.
3. Name the habit you borrow from other games, the one you break, and what teaches the new one.
4. Name one attractive feature to cut and the most expensive guess to test first.

## 2. The rule (mechanics)
Build five situations around one rule in which the best move changes, without adding rules.

| Ask | Fails when |
|---|---|
| What can the player know before acting? | The right move has no readable sign: it is a guess |
| Is there one move that is always safe? | The player never needs the rest of the game |
| Can you win without the new action? | The mechanic is decoration |
| What does doing nothing cost? | Waiting is the best plan |

## 3. The smallest test (prototype)
- Write the guess, what would prove it wrong, and the one thing that changes between version A and B.
- Keep the old build. Never replace it with the test.
- Play both with real input: early press, late release, pause, restart, failure, recovery.
- Try to win without the new action.
- Bots, the maker and returning players are not new players. Say who really tested it. With a handful of people, report counts and reasons, never percentages.

## 4. A fight or threat
1. For each attack: intent → visible warning → last moment it still tracks → hit area and time → recovery. Measure the time left to react at the play camera. `combat-feel` has the numbers.
2. Teach each answer alone. Then combine one threat that takes space with one that takes time.
3. Check that two fair attacks together don't need two dodges before the dodge is ready.
4. Try the cheap tricks: wait at the door, circle one prop, pull one enemy at a time, repeat the cheapest move, save during the warning.
5. Make it harder by changing one thing the player relies on, not only health.
6. Play it with sound off, and once with the attacker partly hidden. The warning must still come through.
7. Horror and stealth: let the player watch one cause and its result in safety first. Some safe places must be truly safe, or players stop exploring.

## 5. Progress and money in the game
- List starting items, sources, costs, caps, losses and what a restart resets.
- Play four players on the same time budget: a beginner buying the first nice thing, a hoarder, a spender, an unlucky one. Report the slowest ones too, including those who never finish.
- Spend the last needed resource. There must be a way back without paying.
- Look for loops that make profit (craft, sell, buy) at the smallest and largest amounts.
- Load a save just after a purchase, and just after a reward. Nothing vanishes or is given twice.
- Compare two builds. One that is always better removes the choice.
- Helpers and upgrades: `_reference/rules/HELPERS_AND_UPGRADES.md`.

## 6. First minutes and confusion
Find the first thing that broke, and change only that.

| What happened | Change |
|---|---|
| Never saw the sign | Remove what competes with it |
| Saw it, expected the opposite | Show direction and result before they commit |
| Understood, but too late | Show the danger earlier, or split the demands |
| Could not do it | Remap, hold or toggle, more time |
| Did it without noticing | Show the changed world |
| Understood and did not want to | Look at the cost and the goal, not at the hint |

Teach one action at low risk, then the same rule with one thing changed, then together with an older rule. Ask people what they expected before you explain anything.

## 7. Controls feel wrong
- Write down separately: key pressed, accepted, first visible reaction, effect, when it can be cancelled, next accepted action.
- Replay the same input at 30 and 60 fps and with one hitch. The result must match.
- Change one cause at a time: missed jump after a ledge = grace time; early press = input buffer; overshoot = braking.
- Turn off shake, flash and sound once. The action must still read.

## 8. A level on paper
- Draw the place first: who works here, how goods come in, the way out in an emergency. Then the player's route and a second one.
- At each fork sketch three views: arriving, the last point to turn back, and coming back.
- Walk it both ways, out of order, after dying, and after loading a save in a doorway.
- Measure widths from the real character and what they carry. Then `world-logic` and `nav-check`.

Camera choice by kind of game: [references/cameras.md](references/cameras.md).

## Report
What breaks first, the smallest change, what it could make worse, and how to test it. Say what was checked by reading, by playing and by real players. Design choices belong to the person: recommend one, don't swap the premise silently.

## Full description (for search)
x
