---
name: game-ui-craft
description: "UI guide: margins, spacing, theme, icons before words, HUD, menus. Load before any game UI."
---

# Game UI Craft

Apply design-director visual standards and responsive design-engineering motion rules to game interfaces. Pair with engine-specific skills (`game-ui-workflow`, `ue-ui-umg-slate`, `ui-ugui`, `ui-uitk`, `fetch-9slice`) for implementation.

## Core Principles

- **The game world wins.** Match the game's genre, era, material language, and lighting. Never impose generic dark-SaaS web UI onto a game.
- **Perceived speed beats spectacle.** Unseen details (snappy timing, interruptible tweens, crisp focus states, tabular digits) compound into interfaces that feel responsive under gameplay pressure.
- **Refinement preserves; redesign replaces.** When refining an existing HUD or menu, tighten spacing, contrast, typography, and motion in place. When redesigning, commit to a coherent visual language rather than slapping glows or borders onto an old layout.
- **Judge on live gameplay.** Never evaluate HUD contrast or clutter on a flat solid background; verify over bright sky, dark interiors, and combat VFX.

## Anti-Slop Refuse List

Reject these generic AI UI defaults unless the game's art direction explicitly calls for them:

- **Generic neon/glass slop:** Frosted glass blur + zero-offset colored glow halos around every panel. Use intentional material framing (beveled metal, parchment, crisp flat tactical borders, subtle scrims) with offset soft shadows for depth.
- **Nested card boxes:** Cards inside cards inside cards. Flatten hierarchy with alignment, spacing, subtle dividers, or slight tonal shifts.
- **Decorative chrome noise:** Floating eyebrow/kicker labels above headings, meaningless `01 / 02 / 03` section numbers, and fake sparklines/rings that carry no gameplay data.
- **Gradient text:** Hurts legibility over gameplay. Use font weight, size, color contrast, and crisp outline/drop shadow instead.
- **System fallback fonts & emoji icons:** Never ship Arial/Roboto/Segoe UI as a game's display voice, and never use Unicode emoji as game icons. Use one intentional icon family at its native display scale with consistent optical weight.
- **Jittering numbers:** Any ticking counter (HP, ammo, timer, gold, DPS, cooldown) must use **tabular / monospaced numerals** so digits never shift horizontally mid-combat.
- **Interrupting modals for minor info:** Use non-blocking toasts, corner feeds, or diegetic indicators instead of modal dialogs whenever player flow does not need to stop.

## Visual Craft Floor

Check these on every HUD or menu pass:

- **Contrast over 3D scenes:** Maintain ≥4.5:1 effective contrast for body/labels and ≥3:1 for large numbers/icons across both bright and dark gameplay frames. Use subtle localized scrims, soft offset drop shadows, or clean 1–2px outlines. On tinted panels, tint secondary text from that surface's hue instead of flat muddy gray.
- **Sightlines & safe zones:** Keep the center viewport clear during active gameplay. Respect 5% console/TV overscan safe margins and verify scaling at 16:9, 21:9 ultrawide, and 1280×800 (Steam Deck / handheld).
- **Spacing & hierarchy:** Tight grouping for related stats, generous separation between unrelated clusters, and more space above a heading than below it. Test long localized strings (1.3–1.5× English length) to catch clipping and overflow.
- **Complete interaction states:** Define **Idle, Hover, Gamepad/Keyboard Focus, Pressed, Selected, Disabled, Cooldown/Loading, Empty, and Overflow** for every interactive widget. Focus rings/highlights must be unmistakable without a mouse cursor.

## Game UI Motion & Feel Framework

### 1. Frequency Rule — Should It Animate?

| Usage Frequency | Game Examples | Motion Rule |
| :--- | :--- | :--- |
| **100+ times/session** | Hotbar switch, pause toggle, quick-inventory, radial wheel, map toggle | **Instant or ≤100ms.** Never block input while animating. |
| **Tens of times/session** | Slot hover, list focus, tab switch, item selection | **Instant or 80–120ms** crisp highlight. |
| **Occasional** | Character sheet, shop, crafting menu, settings modal | **150–250ms** clean entrance/exit. |
| **Rare / celebratory** | Level-up, boss banner, quest complete, rare loot reveal | **300–600ms+** authored moment. |

Never put slow entrance animations on keyboard/gamepad-triggered toggles players spam during gameplay.

### 2. Easing Rules

- **Entrances & exits:** Strong **`ease-out`** (e.g., cubic-bezier `(0.23, 1, 0.32, 1)` or exponential out). Starts fast, settles cleanly, feels immediate. **Never use `ease-in` for UI entrances** — it delays initial motion and feels laggy.
- **On-screen movement / reordering:** **`ease-in-out`** (`(0.77, 0, 0.175, 1)`).
- **Progress / resource bars:** **`linear`** for continuous fills; health and damage bars ease too, in 0.2 to 0.8 s, with an optional slower ghost bar behind (never a jump).

### 3. Concrete Micro-Interaction Rules

- **Tactile press feedback:** Scale pressable buttons and inventory slots to **`0.95–0.97`** on press (`100–150ms ease-out`), paired with a crisp UI click SFX.
- **Never animate from `scale(0)`:** Start pop-ins from **`scale(0.92–0.96)` + `opacity: 0`**. Elements popping from `0` feel artificial.
- **Origin-aware popovers & tooltips:** Scale item tooltips, context menus, and dropdowns from their **slot/anchor pivot**, not screen center. Keep center pivot for full-screen modals.
- **Instant tooltip hopping:** Use a short initial hover delay (`200–300ms`) so grazing the HUD doesn't flash tooltips, then **0ms instant swap** (no delay, no fade-in) while moving across adjacent inventory/skill slots.
- **Always interruptible:** UI transitions must retarget smoothly from their current value when spam-clicked or cancelled mid-motion:
  - **Unreal (UMG/Slate):** Drive micro-states with `FMath::FInterpTo` / `CommonUI` transitions or interruptible reverse-from-current-time playback, not fire-and-forget animations that lock input.
  - **Unity (uGUI/UI Toolkit):** Kill-and-retarget tweens (`DOTween`/`PrimeTween`/`Mathf.SmoothDamp`) or USS transitions — avoid Animator state machines for simple UI hover/press states.
  - **Godot:** Store and `kill()` the active `Tween` before calling `create_tween()`, interpolating from current property values.
- **Restrained springs:** Use lightly damped springs (bounce `0.1–0.25`) for drag-and-drop snaps, loot cards, and juicy badges. Keep tactical lists, settings, and HUD readouts crisp without bouncy overshoot.

## Review Output Format

When reviewing existing game UI (screenshots, widget trees, or UI code), report findings as one concise markdown table before editing:

| Before | After | Why |
| :--- | :--- | :--- |
| `Pause menu fades in over 450ms (ease-in)` | `Instant or 90ms ease-out, input active on frame 1` | High-frequency toggle; ease-in feels laggy |
| `Tooltip scales from 0 at screen center` | `Scale 0.95 → 1.0 + alpha from slot pivot (120ms)` | Feels anchored to the hovered item |
| `Variable-width font on ammo counter` | `Tabular numerals + 1px dark outline` | Prevents horizontal jitter and preserves contrast over bright VFX |

## Picture first, spacing and theme (person's rule, 30 Dec)
Pictures of right and wrong: `the UI picture guide (PDF, not in this kit)` in the `game-ui-craft` skill. In `D:/UnrealProjects` the full text is `_reference/rules/UI_RULES.md`, and it wins over this skill.
- **Picture first, few words:** every action, item, goal, upgrade and warning has its own picture with one or two words. Icon alone only for play, pause, close, sound, settings, heart, arrow. Upgrades show before and after with an arrow.
- **Test:** hide all text for 3 seconds; prompts, goals and upgrades must still work. Icons differ as black shapes at 48 px.
- **Spacing at 1920x1080:** only 8, 16, 24, 32, 48, 64. Card padding 24 on all sides, 32 between groups, 64 from the screen edge. Inside a group is always tighter than around it. One left edge per panel.
- **Text:** at most four sizes, each at least 1.25 times the next one down, nothing under 28 px, 30% room for longer words.
- **Theme:** two materials, one shape, one ornament, two fonts, four colours, all from the game's world. Hide the logo: if the UI fits another game, it is not done.

## Full description (for search)
Anti-slop visual craft, layout hierarchy, and responsive micro-interaction principles for game UI (HUDs, menus, inventories, tooltips, dialogs, and pause screens) across Unreal (UMG/Slate/CommonUI), Unity (uGUI/UI Toolkit), Godot (Control), and Web/Canvas games. Use when designing, polishing, animating, or reviewing game interfaces so they feel crisp, cohesive, and free of generic AI UI slop.
