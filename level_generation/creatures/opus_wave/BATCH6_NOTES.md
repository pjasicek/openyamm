# Sixth batch (lead F), started 2026-12-26: Astra workers

Characters: `mm6_mer1`, `mm7_m470`, `mm7_m430`, `mm7_m438`, `mm8_m440`. Projects: `<model>_astra/` (`<P>` below). Binding for their workers.
Lead E runs at the same time with `mm6_natf`, `mm8_m632`, `mm7_m214`, `mm7_7m452`, `mm7_m302`: leave those projects alone.

## What is new

- **You are Astra (Codex), and the user asked for that by name (26 December).** "You are a Claude agent" and "do not start Astra" in `BRIEF.md`, and every "Claude subagent" line in the guides, do not apply to you. Everything else in `BRIEF.md` does.
  Do the work yourself: no further agents and no further `codex exec` sessions, except the image generation calls that the guides describe.
- **[BATCH5_NOTES.md](BATCH5_NOTES.md) applies to you too**, from "Order of authority" to "Machine" (stops, reports, clips, gates, triangles, disk), with lead F for lead E and this batch's five for theirs. Lead E's five are the ones you leave alone. Below, this file wins.
- **Heavy jobs only through `opus_wave/leadf_heavy.sh <model> <cap GB> <command...>`** (Blender 6, bake 8 to 12, game 6). It lets one job per model and three models at once through, tries the bench server first (`on_server.sh`), then this PC (`heavy3.sh`).
  `LOCAL=1` in front keeps a job on this PC: the game, GPU work, anything over 30 minutes. It waits when all places are taken; that is no error. Put a chain of small Blender steps into one script and one call.
- **Nothing into `assets_dev` or `assets_source`, no test install, no git writes.** The candidate waits in `<P>/ready/` until the user has seen it. The game sees it through a private copy: `mm6_natm_opus/scripts/private_game.sh`, copied into `<P>/scripts/`.
- **Held things that other models use too are new files** (`<model>_<thing>_astra.glb`); the old file stays untouched. The dagger of `mm7_m430` is bound by three Rise of Baa rows, the forearm of `mm7_m438` by three Xeen rows.
- **Gait limits are made for healthy people.** A deliberate shamble (`mm7_m438`, `mm7_m470`) or the roll of a heavy body (`mm8_m440`) may exceed a sway or bob limit if the report says which limit, by how much and why, and the film looks right. **Sliding feet and jitter may never exceed anything.** `mm6_mer1` has no such exception.
- **Undead move with intent.** Slow, crooked or broken, but every blow still has a wind-up from the hips and energy that runs through to the hand ([attack rules](BATCH3_NOTES.md)).
- **Bone, wounds and teeth are modelled forms**, not dark paint on a smooth tube: ribs, shin bones, finger joints, bared teeth and eye sockets have depth in the game mesh wherever they show in the outline or from 3 m, the rest in the detailed mesh.
- If the image service refuses a wound, word it as dark red stain, torn cloth and pale bone, and put the wound's colour on in your own paint step. Say so in the report. Do not weaken the design.
- Donor clip names of the audition: `<P>/work/lead_donors.md` (not tracked). Start there. In tracked files name the donor type and rig only.

## The body is not built from tubes (added after the first two STOP A, 26 December)

The first ghoul and zombie were made of smooth primitives stuck together: balloon arms with a separate shoulder ball, a ball for a head with brows, lips and cheeks laid on, trunk and trousers as shells. No accepted character is made like that.

1. **Start from a real anatomy:** the MPFB (MakeHuman, CC0) body with this figure's build, posed and fitted to the sprite's proportions; its closed hands, feet, ears, eyelids and mouth; its joints and weights as the first guess. Examples: `mm6_natm_opus/scripts/{macro.json,dump_body.py,body.py,headfit.py}`, `mm8_m656_opus/scripts/{mh.py,body.py,facefit.py}`, `mm7_m422_opus/scripts/{dump_body.py,body.py,head.py}`.
   Copy and adapt. Undead and the ogre too: push the same skin into a skull face, bone hands or a hump. A wound is cut into this skin, its edge belongs to it.
2. **Then a detailed skin** of 50,000 points or more with muscles, tendons, folds, wrinkles and scars: `mm6_natm_opus/scripts/sculpt.py`. The game mesh takes the large forms from it, the bake takes the rest. Clothing likewise: thick cloth or leather with folds from gravity, tension and seams, not a tube offset from the leg.
3. **Skin is one closed surface** wherever it is one on the sprite: neck to shoulder to arm, wrist to hand. No visible joins in any pose, also with raised arms.
4. **STOP A shows the detailed mesh** (`detailed.png`: whole figure in four views, head and hands large) beside the game mesh, in plain grey, and the head in perspective from 1 m.
5. Also from lead E's batch: a real wind-up with the weapon back behind shoulder or head; a fidget of 2 to 3 s; a fall of 1.2 to 1.5 s; film cells at least 320 px high, at most eight per row.

## Before you start

Open at full size: `<P>/review/lead_native/*.png` (sprite, enlarged by the lead; `masters.png` shows the HD masters), then `mm7_m422_opus/review`, `mm7_m154_opus/review`, `mm8_m656_opus/review` (newest accepted characters), `mm7_m406_astra/review` (materials) and
`mm8_m456_opus/review/attack2` (attack). Then write in `<P>/README.md` ten lines on what makes this character recognisable from 10 m.

## The lead at the stops

He opens every picture at full size, films every clip himself, and sends a numbered list into `lead_messages/<model>.md`. A stop report that shows only the good views comes back. Name your own faults first.

**The lead's films:** `opus_wave/leadf_film.sh <model> [glb]` (all clips from the side and at 35 degrees plus arm close-ups, about 12 s, through `leadf_heavy.sh` with `LOCAL=1`, or `heavy3.sh` when the worker holds its lock). It writes to `<P>/work/film/lead/`; workers leave that folder alone.

**Hands under cuffs (from the merchant, 26 December):** the skin of the hand runs at least 10 cm into the sleeve as one closed surface with the forearm, and the distance between hand and forearm joint is the same in every key. Look at both wrists in every frame of Attack, Hit and Death: a hand that floats off its sleeve passed all gates and was not in the report.
