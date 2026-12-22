# Player options, loot presets and endings

Start at the [modding root](README.md). These are optional top-level keys in a format 2 `mod.yml`.
Declare only the [Lua features](LUA.md) your scripts call.

```yaml
api: "1.1"
lua_api:
  version: "1.1"
  features: {settings: 1, endings: 1}
settings:
  - {id: clues, name: Show puzzle clues, type: toggle, default: 1}
  - {id: allies, name: Extra allies, type: integer, max: 4}
  - {id: route, name: Route, type: choice, choices: [Coast, Hills, Forest]}
  - {id: blades, name: Common swords and daggers, type: loot, types: [Sword, Dagger]}
endings:
  - id: dawn
    headline: The siege has ended
    text: The river road is open again.
    video: true
```

Use at most 32 entries in each list. IDs follow the same rules as mod IDs. Keep them stable across releases.
They identify saved values inside the owning mod. A different mod can use the same local ID.

## Settings

Open Settings in a running game and scroll down the Rules tab. Apply commits changes to that playthrough.
If a display change needs confirmation, select Keep to commit the mod choices. A failed Apply or reverted
preview leaves the previous values in use. Restore defaults restores each declared default. Save the game
to keep the selection.
A missing or out-of-range value reads as the default. The game never edits the mod's files.

Read a selection inside a handler with `mod.setting("clues")`. It returns an integer. Compare toggles to
`1` explicitly because Lua treats zero as true. Re-read inside the handler so a changed setting takes effect.

| Type | Values |
|---|---|
| `toggle` | 0 off, 1 on |
| `integer` | 0 through the inclusive `max`. Specify a maximum from 1 through 100. |
| `choice` | An index starting at zero into 2 through 32 labels in `choices` |
| `loot` | 0 off, 1 turn into gold, 2 leave on the ground. Always defaults to off. |

The default is 0 if omitted. A name has at most 80 bytes, a choice 64. Keep labels short enough for the
menu. Append new choices at the end so old saves keep their meaning. Scripts have read-only access.
Use `mod.get` and `mod.set` for script-owned progression.

## Loot

Specify the exact item types in `types`. Valid names are `Sword`, `Dagger`, `Axe`, `Spear`, `Mace`, `Club`,
`Staff`, `Bow`, `Throwing`, `Leather`, `Chain`, `Plate`, `Shield`, `Helm`, `Belt`, `Cloak`, `Gauntlets`,
`Boots`, `Ring`, `Amulet`, `Wands`, `Scrolls`, `Potions`, `Reagents` and `Gems`.

The player's active ruleset filter takes precedence, including individual MAW categories when the rarity
preset is Off. Otherwise the first enabled matching rule wins in
mod order, then declaration order. The mod rules apply only to random monster and chest drops. They skip
placed items, player drops, quest items, artifacts, relics, special gear, sets, items with effect profiles
and items without a positive valuation. Standard skips enchanted gear. MAW uses its own facts and
protections and takes at most Common gear. Ground leaves the item in its container. Gather Loot, automatic
corpse pickup and Take All skip it. Open the corpse again or select the item in the chest to take it by
hand. No Lua runs on a drop.

## Ending presentation

Place a PNG at `assets/endings/dawn.png` inside the mod. Use the ending ID as the stem. Compose a **light** 1536 by
1024 background, because the completion screen writes in dark ink. Keep x 330 to 1206, y 236 to 690 plain for the
centered headline and text, and put something dark under the game's gold seal, a circle of radius 70 round (768, 132).
The example's [make_ending.py](../../examples/mods/bloodmoon_isle/source/make_ending.py) draws such a sheet and its movie. Studio decodes
the PNG during `oymap mod check` and rejects damaged artwork. The headline
is required and takes up to 120 bytes. The optional text takes up to 2048 bytes. Extract translatable
strings with `oymap mod pot`. The contexts are `ending:dawn` for both strings and `setting:clues` for an
option's name and choices. Translate through the owning mod's catalogue.

With `video: true`, also ship `assets/videos/dawn.ogv`. Otherwise omit the flag and movie. Use one Ogg
Theora stream and optionally one Vorbis stream. Stay within 64 MiB, 1920 by 1088 coded pixels, 10 minutes,
2 MiB per packet, mono or stereo at 8–48 kHz. Use ordinary interleaving and a modest frame rate.
Check with the [media rules](SECURITY.md) and with the exact build your players use.

Call from an ordinary event handler after the quest has finished.

```lua
RegisterEvent(401, "End of the siege", function()
    mod.ending("dawn")
end)
```

Bind that file to your map and use a free event number. An ending is presented once per save. Skipping
the movie, failing to play it or a player's *Skip event cutscenes* setting still leads to the certificate. Closing it returns to play. A mod ending
does not award the base campaign's completion or change its quest bits. An undeclared ID is a script error.
[Combat observers](COMBAT.md) cannot open endings.

## Agent acceptance checks

Run `oymap mod check` as in the [root guide](README.md). In a fresh game verify the defaults and confirm
that drops remain untouched. Change a choice, apply, save, reload, then check a second playthrough.
Test an ordinary drop, a placed reward and a quest item under both rulesets. Try the ending with video
on and skipped. Reload after closing the certificate and trigger the same event again. Check text fit
in the languages you support.
