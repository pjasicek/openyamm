# blooddrinker close-up review

Reviewed every panel of the head, hands, feet, body, attack_strip and motion_misc sheets of a_installed, against
xm1217 and `rob_blooddrinker_claude/README.md`. The user accepted these departures: back wings, the base's snarling
face, the torn shirt and the cropped trousers. The blood-red hands are the coordinator's choice. Crops in
`review_work/`.

| # | Severity | Tier(s) | Sheet, panel | What | Likely cause | Fix |
|---|---|---|---|---|---|---|
| 1 | visible | A | body right; attack_strip quarter 1.429 s, right 0.286-2.0 s; motion_misc Walk2 right ×4, contact right wings | The base's shoulder fins are still on, painted as beige wing membrane. They are flat square panels hanging over each shoulder and upper arm, with spiky lower edges. They are not connected to the new back wings, which are rooted on B_Spine2, so they read as patches stuck on the shirt (`review_work/att5_shoulder.png`). | mesh, paint | Delete the shoulder fins, since the back wings replace them. Otherwise, shrink them into short membrane roots that meet the wing's leading edge. **fixed (F4, 32d33879). Removed all four shoulder panels, 408 triangles at LOD0. Both back wings, all 12 clips and the painted maps are unchanged.** |
| 2 | minor | A | head front, quarter | White, unshaded patches of shirt paint on the bare skin of the upper arms. | paint | Repaint those texels with the neighbouring arm skin. |
| 3 | minor | A | head front (`review_work/mouth.png`) | The teeth are smeared vertical streaks with a grey-green cast. The fangs have no clean edges. | paint | Repaint the teeth: ivory fangs over a dark mouth interior. |
| 4 | minor | A | head quarter, back | A dark and white sliver along the rear rim of the right ear. | UV | Fill the ear-rim seam from the ear skin (gutter, or a small repaint). |

Hands, claws, feet and wings close cleanly. Walk2 feet stay on the floor. Death and Dead lie flat, with the wings on
the floor and no mesh breaking.
