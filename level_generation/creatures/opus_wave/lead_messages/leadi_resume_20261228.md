# Lead I: paused at a checkpoint by the user (28 December 2026, 14:24). How to go on

Read [../waves/lead_i.md](../waves/lead_i.md) and [../waves/RULES.md](../waves/RULES.md) first; this page says where the work stands. The user's word was "stop at a checkpoint, make a handoff to continue". Nothing is installed, nothing is committed, no model of the five has been built yet.

## Done

- Claims checked (all five free, no lead touched them), own table "State (lead I)" in `../HANDOFF.md` (`shared.sh python3 leadi_table.py <model> "<state>"`).
- `<model>_opus/` for `mm6_ogr`, `mm8_m540`, `mm8_m436`, `mm8_m480`, `mm8_m476`: enlarged original sprites in `review/lead_native/` (MM7 troll: `mm8_m480_opus/review/lead_native_mm7/`), installed models in the game in `review/ingame/before*`, films of the installed clips in `review/lead_old/` (not for m436, a civilian).
- I looked at all sprite sheets, the old HD masters (sheets in `../work/leadi/*_masters.png`) and the installed models, and wrote:
  - [../LEADI_NOTES.md](../LEADI_NOTES.md): rules for the five workers, with the user's remarks of 28 December,
  - the five tasks: [mm6_ogr.md](mm6_ogr.md), [mm8_m480.md](mm8_m480.md), [mm8_m476.md](mm8_m476.md), [mm8_m540.md](mm8_m540.md), [mm8_m436.md](mm8_m436.md).
- Five Claude workers started at 14:22 and asked for a checkpoint a few minutes later. Ids: `../waves/state/leadi_agents.txt`. **All five had only read and looked at sprites: no measurement, script, mesh, film or picture of theirs exists, no credits spent, no job running.** Each `<model>_opus/HANDOFF.md` says what was read, what is unread and the first commands.

## Tools ready (`opus_wave/`)

`leadi_film.sh` (films front, three-quarter, side), `leadi_old.sh`, `leadi_before.sh`, `leadi_sheets.py`, `leadi_contact.py` (contact sheets), `leadi_energy.py` (speed and weight of an attack), `leadi_table.py`. Used and working.
`leadi_review.sh` (panel of three Astra) and `leadi_freeze.py` are copies for our letter, only checked for syntax, never run. Still to make: `leadi_tasks/<model>.md` (panel text for each character, example `leadg_tasks/mm6_ske.md`), `viewer/build_leadi.py` (from `viewer/build_leadg.py`), `compare_viewer.sh` needs `SET=leadi` in front.

## Findings worth keeping

- Installed attacks: `mm6_ogr` 2.27 s, about half of it standing still; `mm8_m480` stands .7 s, then the trunk turns about 250 degrees in two or three frames; `mm8_m476` holds the arm in the air for half the clip; `mm8_m540` waves both arms and hits nobody. `mm8_m436` must have no attack (user).
- The old masters invent much; each task names it. Worst: chain-mail sleeves on `m476` (bare grey skin on the sprite), a waistcoat on `m540` (open mantle over a bare trunk), an open vest on `m436` (closed laced shirt, bare back), plate hair and scales on `m480`.
- `lomm/TROLL` strikes with the left hand: the right donor for the left-handed `m476`.
- Weapons used by other rows get new `_opus` files: ogre sword, `m476` club, `mm7_m461` club.
- Reviewers: three Astra (decided for F, G and H by the user; assumed for this batch).

## Go on, in this order

1. Start the five workers again. In the same session: SendMessage to the ids in `leadi_agents.txt` with "go on from your HANDOFF.md". In a new session: five new `general-purpose` agents, model opus, effort high, background, with the same limits as below; write the new ids into `leadi_agents.txt`.
   `mm6_ogr` and `mm8_m480` go straight to STOP A. The other three do preparation only (new masters, donors, rig plan, held things, gear, material briefs) and get the body findings after I have reviewed the first of their family.
2. Review STOP A of `mm6_ogr` and `mm8_m480` beside sprite and installed model, write the review into the task file, pass the findings on (`mm6_ogr` to `m540` and `m436`; `m480` to `m476`).
3. STOP B, panel, repairs, reduction, viewer `?set=leadi`, ledger, and last of all `../waves/state/done_i.md` (not written; must not exist before the end).

Limits given to every worker: write only in the own project; nothing into `assets_dev` or `assets_source`; no git writes; heavy jobs only through `wave_heavy.sh i`; no builds; deletes only of own files by absolute path; Meshy at most 60 credits as a fallback; Codex pictures through `claude_shared/codex_slot.sh`; no further agents; no questions to the user, those go on the lead's list for the end.
