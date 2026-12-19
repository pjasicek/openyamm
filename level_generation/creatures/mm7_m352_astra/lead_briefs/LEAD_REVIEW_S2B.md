# Lead review of stage 2b (Claude, 2026-12-19)

**Accepted, do not touch:** crown, hairline and the flow of the hair down to the collar; Hit; Death and the corpse; head turns at 45/20; garment stretch; everything accepted before.
Three steps in this run: A hair ends, B thumb, C UVs. **No Meshy job and no credits in this run.**

## A. Hair ends (my mistake in the last review: tips too narrow, and locks over the front of the shoulders)

`hair.png` 135-225°: seven separate spikes hang below the collar like tentacles. 45°, 270°, 315°: the two front locks are thin straps that bridge the shoulder with a hole under them.
**Truth:** sprite `m352sa0-sa4` (`review/inputs/native_standing.png`) and body masters 00-04 (`masters_body.png`). His hair is **one closed mass**: down behind the ears, resting on the back of the shoulders, ending on the upper back in one rounded lower edge. Neither source shows hair on the front of the shoulder.

1. **Remove the two front locks.** From the front the mass shows on both sides of the neck, behind the collar's front half, and comes to rest on top of the shoulders as in 01 and `sa0`. Its front edge runs from behind the ear down to the shoulder's top as in 03 and 04, without a horizontal flap and without a sharp point.
2. **Close the gaps between the locks.** Neighbouring locks stay joined, or overlap, down to the last 12 to 25 mm. The notches are shallow, uneven in depth and position, three to five of them in all. Seen from behind no cloth shows between locks above the notches.
3. **Lower edge:** one rounded line as in 02, lowest in the middle of the back, rising to the shoulders, uneven by the notches. Lock ends are 20 to 45 mm wide, rounded, and thin out to 3 to 5 mm at the edge, so that there is no thick cut rim. Fine strands come from the paint.
4. The ridges above run on into the ends, with different widths. No horizontal ring. The mass lies on the cloth: gap at most 8 mm at the edge.
5. Triangles you save go to the crown's outline from behind (09 shows corners). At most 12,000 in all.

Gates: depth of every notch at most 25 mm; width of the mass from behind at collar height within 5 % of master 02, lower edge within 15 mm of 02; head IoU to the collar at least .93 in 06, 07, 08 and 10; 0 crossings in all clips and in the 45/20 head turns. In Death it still spreads, in Hit it still flies.
Pictures: `hair.png` again, plus `hair_masters.png`: your 00-04 beside the body masters, cropped to head and shoulders, 700 px each.

## B. Thumb

`fist.png`: the fingers are better, but the thumb now stands off in the air like a hitchhiker's. Lay it across the outside of the index finger's middle joint, gap at most 4 mm, and close the round hole between thumb and index finger. Both hands, in Standing, Walking, Jog and the ends of the one-shots.

## C. UVs (after A and B pass your own look)

As in stage 3 of `BRIEF.md`: clay close-up of head and hands, then `uv_atlas.unwrap` and `texture_quality.py`.
- Body set and separate head set (face, beard, neck, hair). Atlas at least 65 %, stretch p90 at most 1.5, fragments at most 3 %.
- Seams: none on face or beard front, none on the visible middle of the hair's back, none across the chest; sleeve seam underneath, trouser seam inside, tunic seams at the sides.
- Enough texels for the face: the face proper at least 35 % of the head atlas.
- Region mask as a first version: tunic with tabs, hem insides and cuff linings / hair / beard with brows / rest. Check it by painting the regions in four flat colours on the model: `review/regions.png`, front, back, side and head.
- `review/uv_body.png`, `review/uv_head.png`, and a checker picture of body and head.
- Prepare the upload files and the order of the masters for the two retexture jobs, and a dry run of the command if the wrapper has one. Do not claim the workspace, do not start a job.

Run independent steps side by side where the memory rules allow it, and re-run only the gates your changes can affect; state in the report which you did not repeat and why.
Write `review/STAGE2C_REPORT.md`. Stop.
