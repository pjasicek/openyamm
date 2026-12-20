# Second independent review of the content mod work (2026-12-20, evening)

You are one of five independent reviewers. The user asked for a critical review of OpenYAMM's content mods
("format 2"), the example mod, the mod registry and the plans for what remains. A first round of five reviews ran
this afternoon; its findings, verdicts and owners are in `devdocs/plans/modding_finish/reviews_astra/FINDINGS.md`,
and packages EF-A, EF-B, SP, RX, RT, MT, DM, MA and VR have since worked on them. Your job: find what is still wrong
or missing, judge whether the fixes hold, and find new problems the fixes introduced. Be concrete and skeptical;
praise is not needed.

## Ground rules

- Read only. Do not edit, create or delete files in any repository, do not build, do not run the game, do not run
  `git add/commit/stash/reset/restore`. Reading files, `git status`, `git diff`, `git log`, `grep`/`rg`, `ls` and `cat`
  are fine. Your sandbox may enforce this.
- Everything is uncommitted in /home/pjasicek/github/OpenYAMM (`git status`, `git diff`; new files are untracked).
  Two more repositories belong to it: /home/pjasicek/github/openyamm-mods (the registry; its changes are uncommitted
  and unpushed) and /home/pjasicek/github/openyamm-mod-bloodmoon-isle (the example's public repository).
- One package, DF, is still editing while you read: defeat respawn on mod maps (a continent row for every new map),
  the Lua `map_enter` `cause`, `evt.AskQuestion` and the PlayerBit family in the mod Lua contract, the installer's
  per-type size cap, the example's ZIP contents, `engine.pot`. Do not report those six as missing; do report if the
  approach for them looks wrong.
- Start with `devdocs/plans/modding_finish/HANDOFF.md`, `FINISH_PLAN.md` (decisions, packages and the hand-over
  notes at the bottom: each "X done" note says what a package built and left open), `reviews_astra/FINDINGS.md`,
  `devdocs/NAMED_MODS.md` "Content mods", `devdocs/modding/README.md`, then your focus below. `AGENTS.md` holds the
  project's rules (architecture, no hack fallbacks, MM6-MM8 must not regress, no cost without mods, coding style);
  judge against them.
- Decisions the user made (FINISH_PLAN "Settled with the user", paragraphs marked "user") may be called risky once,
  then move on. Work still planned (X docs, Y release criteria, wave 8 continents) is not a gap by itself.

## Report

Write your report as your final message (it is saved to a file). Format:

1. **First-round findings in your area**: one line each for the accepted findings of FINDINGS.md that touch your
   focus: fixed (with the evidence you checked), partly fixed (what is missing), not fixed, or made worse.
2. **New findings** (at most 12), most important first. Each: a title, severity (blocker / major / minor), what is
   wrong or missing, evidence (file:line or doc section), why it matters, a concrete fix.
3. **Approach** (at most 5 bullets): where the approach should change.
4. **Confidence**: what you checked thoroughly and what you only skimmed.

Plain English, short sentences, no filler. Under 1600 words.
