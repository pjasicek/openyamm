# Discord triage handoff (2026-12-22)

For the next agent working on reported bugs and requests. Read [README.md](README.md) first (schema, statuses,
running a check); this file is the state of the work.

## State

- Every channel is triaged up to 2026-12-22 (10,403 messages since 2026-11-15); the checkpoint is in
  [state.yml](state.yml). OY-680 to OY-1362 are new, and all 317 items that were active before were checked against the
  commits since v2.5.
- [ledger.yml](ledger.yml) holds 1362 items: 565 done, 119 open (69 bugs, 50 accepted features and feedback),
  103 new, 341 needs-decision, 123 needs-info. [STATUS.md](STATUS.md) is the overview.
- [DECISIONS_2026-12-22.md](DECISIONS_2026-12-22.md): every open decision with its recommendation.
- [WORKLIST_2026-12-22.md](WORKLIST_2026-12-22.md): the proposed work list (fix, build, reject) with lanes; not approved yet.
- [REPRO_2026-12-22.md](REPRO_2026-12-22.md): the 139 stage 1 entries of that list, run in the game: 110 are real (82 as
  reported, 28 in part). Read it before fixing one of them; several causes differ from the ledger notes.
- [GITHUB_2026-12-22.md](GITHUB_2026-12-22.md): the open GitHub issues and pull requests of that day. They have no OY items.
- Verdicts come from reading code, data and commits; nothing was built or run. Confirm a bug (scenario, unit test or
  game run) before or while fixing it. Weakest closures: OY-491, OY-532, OY-29.
- Some fixes are only in the working tree of 2026-12-22: OY-682, part of OY-681, the mod save compatibility item, and
  GitHub issues 204, 205 and 213. Give the items their commit once it exists.
- Results of the first full triage: [INVESTIGATION_2026-11-07.md](INVESTIGATION_2026-11-07.md).

## Suggested fix order

1. Release: 8c970ff4a5 (Android does not start after updating from 3.27, GitHub issue 216) came after the v3.28 tag.
2. Wrong behaviour in many places from one cause: OY-683 (MM6 event scripts name conditions shifted by two), GitHub issue
   117 (the Lua exporter loses a jump). Fix the exporter once, regenerate, diff all maps.
3. Blocked progress with a known cause: OY-680 (MM6 Hive ending), OY-1177 (MM9 Dungeon of Secrets), GitHub issue 219
   (skill list cut to five rows), OY-1253 and OY-1254 (Free Haven Sewer).
4. OY-681 (flying monsters in walls), OY-860 (MM9 undead), OY-690 (Raise Dead on the living), OY-470 (MM6 skull piles),
   OY-1180 (untranslated texts, with pull request 220).
5. Items that wait for a save or log (needs-info, high priority) need a message to the reporters; the bot cannot post.

## Known interaction

`tests/scenarios/rulesets/maw_bow_disabled.yml` (step 20) and `tests/scenarios/turn_based/single_press_one_member.yml`
(step 12) failed on 2026-11-07 because headless scenarios read the local `settings.ini`, where `smart_click=true` had
been turned on: Smart Click ignores an Attack bound to the left button unless the button itself is down, and scenarios
press the action alone. Scenarios now turn Smart Click off (ScenarioRuntimeDriver); OY-354, OY-376 and OY-434 stand.

## When fixing an item

- Put `OY-<n>` in the commit message; the next check closes it. Updating the ledger yourself is welcome but not
  required: set `status: done`, `commit`, `resolution`, `updated`, then run
  `python3 tools/discord_triage/discord_triage.py check` (validates and rewrites STATUS.md).
- Do not fix bugs during a check unless asked, never post to Discord, and keep author names and quotes out of the
  committed files.
