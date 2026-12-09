# Writing a lane document for Kore's production (2026-12-04)

You write one lane's document: `level_generation/projects/web_world2/kore/lanes/<lane>.md`. A worker agent that has
never seen this project will be started with that file and must be able to do the lane's whole job from it, wave
after wave, without asking what to do. Eight writers work in parallel, one per lane; the orchestrator's plan is
written after them.

## Read, in this order

1. `AGENTS.md` and `CLAUDE.md` at the repository root (`/home/pjasicek/github/OpenYAMM`): the project's rules and
   the playbooks they name. Your lane's worker is bound by them.
2. `level_generation/projects/web_world2/kore/PLAN_FRAME.md`: the lanes, the waves, the interfaces, the budgets,
   and the nine-part shape your document must have.
3. `kore/BASELINE.md`, `kore/DECISIONS.md` (K-1 to K-32, settled) and `kore/baseline/systems/BUILD_ORDER.md`.
4. The baseline files of your lane, and the Hesper lane files that did the same job (both listed in your prompt).
   Hesper is the first planet and the precedent for everything; its lane files record what went wrong.

## What makes the document good

- **Concrete.** Real paths, real tool names and commands, counts per wave, file names of results. Before you write
  a path or a command, check it exists. If a tool Kore needs does not exist yet (Hesper's is Hesper-only), say so
  and say which lane makes it and when.
- **Complete for the lane.** Every item of the baseline that belongs to your lane appears in a wave, with where it
  comes from and how it is known to be done. Use the baseline's own names and ids.
- **Honest about order.** Say what must exist before each task and what the worker does while it waits (stand-ins,
  placeholders, the written fallback).
- **Lessons carried over.** From the Hesper lane files: what failed, what the user corrected, what a later lane
  had to redo. One line each, where it applies.
- **Plain prose for a new reader.** Short sentences, defined terms, no shorthand of your own. Tables for lists.
- Rules common to all lanes are the orchestrator's and go in `PLAN.md`; do not restate them, but do list in your
  reply any common rule your lane depends on that the frame does not mention.
- Length: about 1,500 to 2,500 words. If your lane needs a long table (an inventory, a work list), put it in a
  second file beside the lane document and say so.

## Rules for you

Write only your lane document (and its one optional companion file) in `kore/lanes/`. Read anything. No git
commands of any kind, no builds, no game runs, no paid services, no scratch files outside `kore/lanes/`.

Reply with at most 150 words: the file or files written, and anything the orchestrator's plan must settle that you
could not (a gap between lanes, a missing tool, a rule the frame lacks).
