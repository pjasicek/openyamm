# Lead review of the installed sorcerer: the slit looks like a hole (Claude, 2026-12-19)

Colours and everything else are accepted. The user played him and found one fault: **through the open front one sees bright ground between the legs, like an empty hole.** Pictures: `review/slit/now.png` (party's eye height at 1.45, 0.9 and 2.6 m, green = ground). Measured through the slit's centre from eye height 1.5 m: ground shows
below z 0.45–0.60 m at 0.9–1.6 m distance, below 0.30 m at 2.5 m and below 0.20 m at 4 m. The hem itself is whole. In the sprite (`sor1sta0`) the slit is **dark down to the shoes**.

## Build

An **inner robe panel** behind the slit: a dark navy, nearly black under-robe, as if he wore a long plain tunic under the coat.
- From under the belt to 2–4 cm above the outer hem (never below it), 1.5–3 cm behind the brocade bands, reaching at least 8 cm past each slit edge behind the coat, so that no angle looks past it. A few long soft folds, not a flat board. Closed shell or both sides drawn; it must also hide the inside when he is seen from the side, in Death and in Dead.
- Colour: the trousers' navy at about half of their brightness, same cloth grain, darker towards the top; the same in all three tiers. Reuse the trousers' area of the atlas or free texels. No other texel changes, no Meshy.
- In the game it must read as **shadowed cloth**: luma 8–20 in the close shot, never pure black, never brighter than the coat.
- It moves with the robe: weights from the existing robe chains and legs, no new joint (110 is the limit). Where a leg steps forward through the slit, the panel drapes over the knee and shin in front of the leg; it may widen with the opening and never shows a gap at its edges. If the coat's own edges must open a little less in Walking, Jog, Attack or Cast, leave them: change the panel, not the coat.
- Budget: LOD0 stays ≤ 12,000 triangles (you have 11,966: take the rest from hidden faces such as the thighs behind the panel, not from head, hands or bands). All levels and shadow levels get it: LOD1 ≤ 5,200, LOD2 ≤ 2,400, LOD3 ≤ 1,250.
- **Frozen:** every other surface, UVs, textures, clips, names, sockets, staff.

## Gates

- **Slit gate (new):** from eye height 1.5 m at 0.9, 1.2, 1.6, 2.5 and 4 m, from −50° to +50° in steps of 10°, and looking along the whole slit: no ray that enters between the two bands reaches the ground or the coat's inside before it meets panel, leg or shoe, except the last 4 cm above the outer hem line. All ten clips, every 2nd frame, all four levels. In Death and Dead from eight directions.
- No leg, knee or shoe through the panel, no panel through coat or bands (all poses, half frames), hem and winding checks, LOD comparison at 450/180/72 px, colours of every other region unchanged.
- Look at it yourself: Standing, Walking (four phases), Jog (four), Attack, Cast, Strike, Hit, Dead, from the front, ±35° and from 1.2 m looking down.

## Install and deliver

You may reinstall exactly **one** file, at most three times: `tools/heavy.sh 8 python3 tools/install_model.py <P>/export/mm6_sor1_astra.glb --world mm6 --name mm6_sor1.glb`. Nothing else outside the project folder. Then `lead_ingame.py … after3 --world mm6 --ids 631,632,633`, `after3_look --look` and `after3_fight --fight`.
Deliver `review/s6/` (before and after from the same cameras, the clips above, levels, game crops) and `review/STAGE6_REPORT.md` with the gate numbers and the sha256 of export and `assets_source` file. Stop.
