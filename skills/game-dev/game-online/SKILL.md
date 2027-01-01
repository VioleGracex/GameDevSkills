---
name: game-online
description: "Multiplayer and accounts: co-op, host or server, lobby, rejoin, host leaves, login, cloud saves, cheating. Load before network code."
---
# Online play and accounts

Decide this before writing network code. Engine code: `ue-networking-replication` (Unreal), `unity:setup-multiplayer-services` (Unity).

## 1. Who runs the match

| Game | Start with | Main cost |
|---|---|---|
| Friends on one sofa | One PC, no network | None |
| Friends online, match can be lost | One player hosts, store invites (Steam or Epic lobby and relay) | Host leaves = match ends, unless you build recovery |
| Ranked, trading, prizes | Dedicated server | Hosting, updates, attacks |
| A world that lives without players | Dedicated server and database | Same, plus backups |
| Turns taken hours apart | Saved turns with version numbers, no running room | Conflict rules |

Write down one owner for each: login, lobby, matchmaking, transport, world state, permanent progress. Changing the lobby leader does not move the match.

## 2. Rules that hold
- A player sends what they want to do. The host or server decides the result.
- Each command carries player, match and a rising number. A repeat is ignored. A gap asks for a fresh state.
- No answer does not mean "failed". Read the state before sending again, with the same number.
- A player host can cheat. They never give out permanent rewards.
- Check game version and content when someone joins.
- When the host leaves, choose one: end cleanly, go back to a checkpoint, or continue on a new host. Say how much time can be lost. Two hosts at once must be impossible.

## 3. Data use, before choosing a service
Per room and second with one host: `(players - 1) × (input bytes × input rate + state bytes × state rate)`. A relay carries it in and out again. Add headers, resends and voice. Services bill different things (peak players, hours, outgoing data): check the current price page.

## 4. Accounts
- Ask first if the game needs one. A store or platform login is often enough.
- The player's identity comes from a checked login token, never from a name, e-mail, device ID or a value the client sends.
- No secrets inside the game.
- Guest turning into an account: if that account already has a save, stop, keep both and let the player choose. Never merge purchases or money silently.
- On a shared device, sign-out clears that user's data, open requests and waiting saves.
- Each save has an owner and a version. An older one never overwrites a newer one.
- Players can delete their account, guests too.

## 5. Test
Two machines on two networks, not only this PC:
join late · leave and return · host quits · pull the cable in the middle of an action · old version joins · the same reward sent twice · the old host comes back · 150 ms delay and 3% loss.
Both sides must show the same world and score afterwards. A test on one PC proves the rules, not the internet.

Opening ports, renting servers and making service accounts need the person's OK.

## Full description (for search)
x
