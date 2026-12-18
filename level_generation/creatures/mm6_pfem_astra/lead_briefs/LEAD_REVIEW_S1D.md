# Lead interrupt during stage 1d (Claude, 2026-12-17 22:15)

I stopped your run on purpose before the UV freeze. The Death/Dead skirt fix is good (no lining or cut leg from
eye height): keep it.

The 1d hair (`clay_06`–`09`, 22:06) does not pass: the locks read as **shards / flaky bark** — flat plates with
hard edges sticking out at different angles, gaps showing the scalp between them, ragged ends, and the white band
breaks into separate pieces under the locks. Meshy will paint over the shape but cannot hide those edges; at game
distance they will flicker as a spiky outline. Do not freeze this.

Target: **smooth, clean, stylised game hair** (think a modern RPG NPC at ~2k triangles), one continuous surface
with soft lock relief:
1. Start from the smooth volume (the 1b shell had the cleanest surface; the 1c/1d outline volume is closer to the
   masters). One closed, smooth-shaded hair shell over the scalp: middle parting, side masses covering the top of
   the ears, the nape gathered into the braid's start.
2. Lock relief as **broad, rounded, flowing ridges** of the shell itself (follow curves from the parting back and
   down; grooves 3–6 mm deep with rounded profiles, created by moving shell rows along the normal with a smooth
   cosine profile across each lock), never separate plates. No open edges visible, no scalp visible between locks.
3. Hair silhouette: smooth outline; a few soft wave bumps on the side masses only.
4. Band: one continuous closed ring, sitting on the hair surface all round (offset 2–3 mm), never broken by locks.
5. Temple locks: 2 per side as smooth rounded tubes (not flat blades), tapering, gently S-curved to the jaw.
6. Braid: keep the 1c/1d three-strand plait if its lobes are smooth; it must grow out of the shell at the nape with
   the tie covering the joint.
7. Gate: open boundary edges on the hair = 0 (except where it is fused into the skin), max dihedral angle between
   neighbouring hair faces ≤ 35° outside the parting line and lock ends, head silhouette IoU ≥ 0.93, triangles
   hair + band + braid 1,600–2,200. Render 06–09 and look at them at full size against `references_hd/06–09` before
   you move on.

Then continue exactly as `LEAD_REVIEW_S2.md` says: rerun the clip checks for hair contacts, then stage 3 (UVs,
Meshy, textures) and stop after `review/STAGE3_REPORT.md`.
