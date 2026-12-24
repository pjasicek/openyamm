# Lighter distance versions, lead B's characters (24 Dec 2026)

User, 24 Dec: agreed to the lead's proposal for these characters and said "spawn 3 agents and let them decide". So **each agent decides for its own character which level goes lower and how far**; the measure is that
nobody can see a difference at the size the game shows. "Nothing can go" is a good result too.

Read first: `../REDUCTION_BRIEF.md` (method, test, rules, disk space), then `../REDUCTION_BATCH2.md` with its lessons (lead A's file, do not edit), then `HANDOFF.md` and `README.md` of the project.
**LOD0 stays bit for bit** (geometry, UVs, normals, weights, textures); clips, sockets, bounds, variants and `actors.yml` too.

Installed now, triangles LOD0 / 1 / 2 / 3:

| Character | Body | Shadow | Held weapon | Try |
|---|---|---|---|---|
| `mm7_m226` bandit | 11,956 / 5,399 / 2,664 / 1,577 | 2,361 / 2,361 / 1,436 / 1,436 | 596 / 280 / 160 / 110 | all three far levels, shadows, falchion |
| `mm7_m294` necromancer woman | 11,911 / 5,647 / 2,548 / 1,621 | 11,899 / 5,557 / 2,370 / 1,451 | none | **shadows first** (nearly full copies of the body), then the three far levels |
| `mm8_m444` wererat, human form | 11,860 / 5,000 / 2,099 / 1,200 | 1,599 / 1,599 / 849 / 499 | 658 / 278 / 106 / 50 | already light: decide from the numbers and pictures whether an attempt is worth it, LOD1 first |

- Directions, not targets: LOD1 4,800 then 4,300; LOD2 2,250 then 1,900; LOD3 1,300 then 1,000; shadows about 1,600 / 1,250-1,600 / 850 / 500, outline only, never sticking out of the body or leaking light.
- At most two candidates per level, a third only when the fault of the second sits in one or two small parts. A gain under about 8 % of a level is not worth a change. Hold face, outline of head and hair, hands, buckles
  and weapon tips at the installed triangles from the first candidate on.
- Known weak spots: bandit: LOD3 carries LOD2's face, boot tops are closed rings of their own; necromancer woman: crown and headband, ragged cape, hair masses, covered open faces; wererat: hands at LOD3, beard, cuffs.
- Backup of this step: `work/before_reduce/`. Never touch `work/before_install/` (the user's way back to the old model). Work in `work/reduce/`.
- Heavy jobs only through `../heavy3.sh`, one at a time per agent. The disk is 95 % full: one reused run folder for films. Time: about one hour per character.
- **No install by the agent:** the lead installs, because the install turn is shared with another session. No git changes, no builds, no shared files, no other agents, no names of clip donors in tracked files.
- Afterwards: a note in the project's `README.md` (how the lighter levels are built, so that a rebuild does not bring the heavy ones back) and `HANDOFF.md`; the candidate at `work/reduce/<name>.glb`.

Report, short: your decision per level and why; table old and new (body, shadow, weapon); difference numbers; what stopped each level; gates as printed; proof that LOD0 is unchanged; candidate path and one sheet per
changed level (installed left, candidate right, shown size and enlarged); what you did not check.

**`mm8_m472` and `mm6_thf`** (their own workers, before the first install): try LOD1 only, 4,800 then 4,300, same test against the unreduced LOD1; their workers decide. Shadows as in the table for the wererat.
