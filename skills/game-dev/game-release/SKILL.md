---
name: game-release
description: "Release a game: market check, Steam, Google Play and itch page, capsule sizes, trailer, build check, purchases, ads, publisher offer."
---
# Game release

Market check, store page, build check, purchases and publisher offers. Use only the part that is asked for.
**Never upload, publish, contact anyone, accept terms, spend money or make store accounts.** Prepare the files; the person sends them.

## 1. Is there a market?
- Name platform, country, price, budget and time first. A chart without them says nothing.
- Three groups: games with the same main action, games that compete for the same evening and money, and new or unknown ones. Charts alone show only winners.
- Note the date, page and country of every number. Reviews are not buyers; a language is not a country.
- Read recent bad reviews of similar games: they show what is missing.
- End with the cheapest test that could prove the idea wrong, or a reason to wait.

## 2. Store page
- The first line says what the player does and what happens because of it. No "epic", "unique" or "immersive".
- Every claim is something the current build really does, languages included.
- First picture and first 5 seconds of the trailer: real play, hero and goal readable. No fake screens, no old build, no mock-ups.
- Look at the small capsule at 120×45 and the icon as a small circle. If the title can't be read, change the art, not only its size.
- Change one thing at a time. Before-and-after numbers alone don't prove the change did it.

Picture sizes: [references/store_images.md](references/store_images.md). Check files:
```
python scripts/check_image.py steam-small capsule.png
```

## 3. Build check before release
| Check | How |
|---|---|
| Clean start | Another PC or a new user account, no old files |
| Saves | New save, save from the last version, quit while saving |
| Interruptions | Pause, alt-tab, sleep, pad unplugged, no internet |
| Nothing left over | No test keys, cheats, fake shops, debug text or private notes |
| Credits | Every asset's source and licence in `CREDITS.md` |
| Way back | The last good build is kept, and its saves still load |
| Speed | On the weakest PC you promise: average and worst 1% of frames, peak memory |

Mark each line passed, failed or not tested. "Not tested" is an honest answer. Phone, Steam Deck (1280×800, readable text, full pad control, sleep and wake) and console count only on the real device.

## 4. Purchases and ads
- Base game only: no shop code in the game at all.
- Give the item only after the store confirms it, checked on a server for anything valuable. "Window closed" is not a purchase.
- Save the delivery before telling the store it is done. The same receipt twice gives one item.
- Test: pending payment, crash between paying and delivery, refund after the item is used, restore on a new device, wrong account.
- Reward ads: one view, one reward, even if it arrives late. Skipped gives nothing. Give sound and pause back exactly as they were. The game works without ads and without consent.
- Test modes only. Never a real payment or a real ad click.

## 5. Publisher offer
Ask for a worked example with real numbers, and one with almost no sales. Check:
- what is taken off before the split, and with what limit
- whether their costs come back from the whole or from your part
- who owns the game, sequels, ports and merchandise
- which countries and platforms, for how long, and how you get the rights back
- what they must do and spend, by when, and how you can leave
- payment dates, reports, and who keeps the store account

**Why the split alone misleads:** sales of $100,000 after fees, split 60/40 your way, $30,000 of costs to recover.
- Costs first, then the split: you get 60% of $70,000 = **$42,000**.
- Costs from your part only: $60,000 - $30,000 = **$30,000**.

Same split, $12,000 apart. A lawyer reads the real contract; this list only finds the questions.

## Report
What is ready, what fails, what nobody has tested, and what only the person can do.

## Full description (for search)
x
