# Part brief: Archdevil (`rob_archdevil`), V of the Baa devil

Lane L2 to lane L1, 2026-12-11. Kind V (ORCHESTRATOR.md §4.1, §4.3): new parts on the installed `rob_devil` mesh
and rig. L1 makes the masters per [HD master references](../../CLAUDE_HD_MASTER_REFERENCES.md) with its own
`CODEX_BRIEF.md`; three reviewers pass them; then L2 builds. This file says what the masters must show.

- MonList row 672 "Arch A" (boss), Maestro set `xm1430`, one tier (no B/C masters).
- Native: `rise_of_baa/native/xm1430/` (`standing_views.png`, `attack_front.png`, `shoot/`, `stand/`).

## Inputs (§4.1, V)

1. `native/xm1430/standing_views.png`: design, outfit and palette authority.
2. `rob_devil_claude/references_hd/00_three_quarter.png`, labelled **"body shape and pose: keep"**. Same for
   01-04 in RUN 2, view for view.
3. `native/xm1430/attack_front.png`: arms uncrossed, chest sigil, bracers and pauldrons seen clearly.

## The body and pose must fit the devil mesh

The new parts are skinned to the `rob_devil` rig, so the figure under the armour is the devil masters' figure:
- same proportions, stance, arm angle and open five-finger hands, same camera and canvas (1024 x 1536);
- the figure's outline at the hands, feet and head should lie within a few pixels of the matching devil master
  when the two are overlaid at the same scale. Gate this beside the devil masters, as well as beside Maestro.
- **Do not copy Maestro's crossed arms.** The standing clip is chosen later; the masters keep the devil's arms-down
  pose so the armour can be modelled and skinned.
- **No whip, no prop.** Both hands empty.

## New parts, from `xm1430`

| Part | What Maestro shows |
|---|---|
| Horns (replace the devil's) | Large pale grey-ivory **ram horns**: from the temples they curl back, down and forward into a full spiral beside each side of the head, ridged. Clearly bigger than the devil's: each coil is about two-thirds of the head's height. No crown of small spikes. |
| Hair, face | Black hair swept straight back to the nape. Long thin black chin beard (goatee). Pointed ears. Yellow glowing eyes with orange flame marks rising over the brows. Same crimson skin as the devil. |
| Pauldrons | Wide black leather pauldrons in layered ridges, edged in orange-gold, sweeping out and up to a point past the shoulder. Rigid: they ride the clavicle and upper arm. |
| Cuirass | Black glossy leather vest, chest to waist, orange-gold trim. Chest: a large red circular sigil (a figure in a ring). Back: a red winged sigil with a skull-like crest. A round red pentagram buckle at the waist. |
| Bracers | Silver chain wrapped round both forearms, wrist to elbow. |
| Tabard | A long black leather front panel and back panel from the waist to the knee, orange-gold edges, a red sigil on the panel's right half (front and back). Moving cloth: it gets bones and weights. Keep a clear gap between panel and thighs at the sides. |
| Tassets | At each hip, layered short brown-tan leather strips with small silver pendants hanging from them. |
| Legs | Black tight leggings from the waist to the knee. Black shin greaves with orange-red flame filigree and a pointed knee cap, front only; the bare red calves behind them wrapped with silver chains. Bare red feet, same as the devil's. |

## Head turnaround (large face, §4.1)

After the body masters pass: front, three-quarter, profile, back of the head with the ram horns, the hair, the beard
and the eye flames, at the same horn size as the body masters (the devil's head set came out about 10 % short in the
horns; check against the body masters).

## How L2 will use them

A Meshy Smart Topology of the armoured figure (from 00), rig transfer from `rob_devil` (same body), cloth bones for
the tabard panels, one retexture with 01-04 on new UVs (§4.6). The devil's r5 stance (upright, 20° toe-in) and its
MM9 clips carry over.
