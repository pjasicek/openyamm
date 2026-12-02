# AU brief (2026-12-02): monster sound sets for the remade models

The user: "we have new models and I think many of them warrant having their own voices rather than reusing ones from
the mm6-mm8 models ... we have elevenlabs credits". That approves the ElevenLabs spend for the sets below, about
1.5-2k credits (the lane's sets cost 140-250 each). Report the charged total.

Repo `/home/pjasicek/github/OpenYAMM`. Read `AGENTS.md`, then follow lane AU's way of working exactly:
- `devdocs/xeen/AUDIO.md` (hooks, ids 62000-62499 in blocks of ten per family, the loudness rules, pitched tier sets
  as `derived` jobs, batch 1/2 tables and the re-prompt lessons);
- `devdocs/xeen/lanes/AU.md`;
- `tools/audio/README.md` and `tools/run_elevenlabs.sh`;
- the project `level_generation/sounds/xeen_20261120/` (`jobs.yml`, `picks.yml`, `install.yml`, `ledger.json`,
  `install.py`, `analyze.py`, `review/`).

No git commands. Heavy jobs (game runs) through `tools/heavy.sh 6`.

## Sets

The monster ids, the models (viewer `level_generation/creatures/xeen_tiers_claude/remake_viewer/`) and the review
sheets in each model's project show what each one looks like now.

**Generate** (one set each: attack, death, wince, idle fidget; a bigger tier is the same set pitched down, a
`derived` job):

| Family | Rows | The body now | Today's borrowed set |
|---|---|---|---|
| Annihilator | 11611 | six-legged spider walker, two six-barrel gatlings (`xeen_annihilator_claude`) | MM6 sphere robot (BRobot) |
| Demon heads | 11630 Demon, 11631 Devil (pitched) | a huge floating horned demon head with interlocking teeth (`xeen_demonhead_claude`) | MM7 Demon |
| Giants | 11081-11085 (Elder Giant pitched) | a 3 m bearded man with two hooks; tiers E/F throw rocks (`xeen_giant_claude`) | Cyclops |
| Jester | 11231 Mad Fool; 11260 Polter-Fool | a juggling jester: giggles, bells. The Polter-Fool is its see-through spectral tier: a processed (pitched, reverbed or filtered) `derived` copy of the jester set, no new generation unless the processing reads wrong | madman set; ghost |
| Beholder Bat | 11312 | a big yellow eyeball with red bat wings; fires from the pupil (`xeen_beholderbat_claude`) | bat |
| Snow Beast | 11412 | a white-furred yeti, 2.15 m (`xeen_bf`, R5) | dire wolf |
| Screamer | 11632 | a shirtless, bloodied undead man (MM7 zombie body, `remake_b`) | MM7 demon |

**Reuse Xeen sets, no credits** (a `derived` job or the existing ids; name them in monsters.yml):
- Yak Master 11213 and Power Lich 11284: floating skulls on the Guardian's body, so the Guardian's set
  (`xeen_guardian`, 62050-62053). Use a pitched `derived` copy if a boss should sound bigger.
- Sewer Stalkers 11401/11402: now on the toad body, so the toad set (62000-62007) or a pitched or wetter `derived`
  copy.
- Bat Queen 11310: on the harpy body, so the Harpy Queen's pitched set (62124-62127).

Keep every other remade family's sounds: the lane's survey found them fine.

## Steps

1. Pick free id blocks from `install.yml`, and write the jobs (prompts in the lane's style, fitted to each body).
   Generate, and pick by `analyze.py`'s measures and the spectrogram sheets. Re-prompt where a take fails the
   lane's known traps: sub-bass-only fidgets, hiss with nothing under 600 Hz, tonal whistles.
2. Install with `install.py` (it refuses name clashes).
3. Name the sets in `assets_dev/worlds/xeen/source/monsters.yml` with `sounds:` per family or tier, as the existing
   rows do, holding `flock output/xeen_locks/bindings.lock`: re-read, make exact edits, write a temp file and rename.
   Then `python3 tools/xeen/build_world.py --check` (only your change), `build_world.py`, `--check` at 0 differ.
4. Check in the game that the descriptor columns play: the lane's hook check (AUDIO.md "Hooks checked in the
   game"), or a headless scenario that spawns each row.
5. Update AUDIO.md with a new session section in the lane's table format (sets, ids, tiers, credits), and the review
   page.

## Report (under 300 words)

- per family: set name, ids, tiers, credits charged;
- what was re-prompted and why;
- the monsters.yml edits;
- the build_world and in-game checks;
- the review page path for the user to listen.
