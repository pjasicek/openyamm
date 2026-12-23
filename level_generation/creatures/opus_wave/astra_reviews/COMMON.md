# Review by Astra: the Opus wave of 2026-12-22

You are an independent reviewer. The user asked for three Astra reviewers to look at all the work and the workflows and to
say how to make them better. You built the best characters of the previous batch, so your experience counts: disagree openly,
also with the lead's instructions, and say what you would do differently.

**Read only.** Thirteen agents are working in these folders right now. Write only inside your own current folder
(`work/` for crops and contact sheets). Do not start Blender bakes, the game, Meshy or image generation, do not run agents'
build scripts, do not edit, install, stage or commit. Reading, measuring a GLB or npz with Python, and making picture sheets
is fine. Files change while you read: note the time of what you judged. Keep each command under about a minute.

Everything is under `/home/pjasicek/github/OpenYAMM/level_generation/creatures/`:
- The contract of the wave: `opus_wave/BRIEF.md`; machine helpers `opus_wave/on_server.sh`, `heavy3.sh`, `shared.sh`.
- Finished by the lead (Opus): `mm8_m412_opus` (MM8 pirate, installed): `README.md`, `scripts/`, `review/`.
- In work (Opus agents), each with `README.md`, `scripts/`, `review/`, masters in `references_hd`, `references_head`,
  sprite views usually in `review/inputs`:
  `mm7_m246_opus` goblin soldier, `mm7_m274_opus` sorcerer, `mm8_m620_opus` ragged human,
  `mm8_lizardman_peasant_opus` lizardman (these four go to textures now);
  `mm7_m442_opus` goblin woman, `mm7_m170_opus` Cleric of the Moon, `mm8_m424_opus` dark elf man, `mm8_m428_opus` dark elf
  woman, `mm7_m312_opus` dwarf woman, `mm8_m464_opus` vampire townswoman (reworking shapes after the lead's first look);
  `mm6_lch_opus` lich, `mm7_m190_opus` dwarven soldier, `mm6_arc1_opus` archer woman (not reviewed yet).
- The previous batch, built by Astra under Claude as lead: listed in `astra_prompts/README.md`; route in
  `CLAUDE_ASTRA_BLENDER_ROUTE.md`. The lead rates the MM7 swordsman `m406` best.
- Shared guides: `CLAUDE_HUMANOID_NPC_PLAYBOOK.md`, `ANIM_LIBRARY.md`, `claude_shared/TEXTURE_QUALITY_PASS.md`,
  `claude_shared/anim_library/donors/DONORS.md`, `../GAME_ASSET_MODELLING_GUIDELINES.md`.

Look at the pictures yourself, at full size, before you read what an agent or the lead claims about them. Judge against the
original sprite first, then the master. Separate what you saw or measured from what you suspect. Do not pad: an area that is
good gets one line.

## Your answer (your last message, Markdown, at most about 1,300 words)

1. **Verdict** in three sentences.
2. **Ranked tips**, at most ten, the most useful first. Each: what to change, why (evidence with an absolute picture or
   file path and line), how in concrete steps, what it costs, and whether it helps the characters in work now or only the next.
3. **Per character**, one line each for those you looked at: the one or two things that matter most now, or "good".
4. **What works and must stay.**
5. **Where you disagree with the lead or the brief.**
