# Repairs

1. **Black breast and collar on corpses.** Parts of the other wraiths were hidden with an alpha-tested material. Corpses are drawn depth first, then colour at equal depth, so a hidden twin at the same place painted itself dark. `Hidden` is now BLEND with alpha 0.
2. **Black patches in the far hair.** The far maps took the black colour of transparent hair texels; those are left out now (`wfarmap.py`).
3. **Shadow meshes refused** ("dedicated shadow LODs require opaque geometry"): one opaque shadow for all three.
4. **Brown edge between neck and breast.** Both take one colour by height (`skin_of` in `wcompose.py`).
5. **Grey smudges in B's satin.** Shine from a smoothed relief, dark spots keep their violet.
6. **B's eyes glowed red.** Single-channel mask, now RGB.
7. **Holes under the collars and beside the V** (seen from below and behind; B up to 9,918 rays on LOD3). Faces seen from their back get a reversed twin with the same UVs at export (`twins.py`): 82 rays left there.
8. **B's satin had no broad shine.** White ringed streaks down all four sides, patches on the back, bright shoulders (`sheen` in `wcompose.py`). On the sprite the shine follows the viewer; painted, it stays in place.
