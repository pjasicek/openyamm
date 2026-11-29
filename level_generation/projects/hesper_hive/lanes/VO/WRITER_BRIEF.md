# Lantern voice: writers' brief (round 1, 2026-11-28)

You are one of three independent writers. The others get this same brief. Round 2 has all three of you review the
three drafts and agree line by line, so write your own draft without looking for theirs.

Repo /home/pjasicek/github/OpenYAMM. This is read-only, except your own draft file. No git, no audio generation.

## The user's words

"go through the "sounds" e.g. from the beacon or how its called like the quest giver in hesper in the followers, and
check like if it isnt cringe or something. like the "welcome" sound when going to hesper first, the sound in the "web
of worlds", and others. what my intention behind it is the voice - should be like ironic/sarcastic "funny", like dry
humor or like idk how to call it, not to be cringe, companion, can have like sounds for when entering dungeons,
entering the 2 hesper odm worlds, killing special bosses, completing the quests/special objectives etc."

## Read first

- `level_generation/projects/hesper_hive/lanes/VO/inventory.md`:
  - every current Lantern line with its trigger, text and audio (copies in `current_audio/`);
  - the 28 triggers that have no line;
  - the problems found;
  - the Lantern's lore and character notes;
  - the engine's limits for voiced lines.
- The lore sources it names, so you keep the Lantern's history and knowledge consistent.

## The voice to write for

- **Dry, deadpan, ironic, quietly sarcastic.** It's a companion that has seen too much, not a jester. Think
  understatement, a raised eyebrow in words, and humour that comes from calm observation of horror and of the party's
  habits.
- **Never cringe:**
  - no wink-wink meta jokes or modern slang;
  - no "epic", no "let's go", no exclamation spam;
  - no puns for their own sake;
  - no fourth-wall breaks about game mechanics, except a very rare, very dry nod;
  - no repeating the same joke shape.
- **Still a real companion:** it cares in its own way, it remembers what the party did, and its humour sits on top of
  genuine stakes. Bosses are frightening, the Kreegan are a real threat, and the finale can land with feeling under the
  dryness.
- **Short:** 1-7 s spoken, one or two sentences. Subtitles show the exact spoken words, so write exactly what gets
  said.
- **Lore stays consistent:** the right names (Kreegfall, Vharakesh, Glassfall, the Gap, the Crown, Hornholt, the dungeon
  names) and what the Lantern can know at each point of the campaign.

## Your draft

Write `lanes/VO/draft_<your id>.md` as a table, one row per trigger, covering every row of the inventory's Lantern
lines and every trigger with no line:

| Trigger id (from the inventory) | Current text | Verdict: keep / rewrite / new / cut | Your line (exact words) | Delivery note for the voice (pace, tone) | Why |
|---|---|---|---|---|---|

Cover:
- first arrival on Hesper, and the Web of Worlds;
- the first entry of each of D01-D14;
- first arrival on Kreegfall and on Vharakesh;
- each named boss kill, including the 13 whose map text currently overwrites the line;
- each Directive and special objective's completion;
- the implant lines, counters, topics and hints where they are spoken or should be;
- the finale.

Keep the unvoiced dialogue texts and hints that work as text. Rewrite them only if they clash with the voice.

At the end, a short list of 3-5 alternatives for the lines you're least sure of, and any technical notes:
- the "Cinder Reach" leftovers;
- the overlaps the inventory found;
- the volume channel.

## Answer

Reply in under 150 words: your draft file path, how many lines you kept, rewrote, added and cut, and your own top 5
lines.
