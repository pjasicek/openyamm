# MM6 minimaps with the Arcane guilds (2026-12-09)

All 15 MM6 outdoor minimaps rendered again from the installed maps with the approved Blender recipe and light noise
(byte-identical `approved_recipe.json` and `approved_noise.json`), as in the [ship revision](../mm6_ships_20261004/README.md).
13 came out byte-identical; New Sorpigal (`oute3`: the Initiate Guild beside the Elemental guild) and Free Haven
(`outc2`: the Adept Guild with its cobble spur) changed, only at the guild sites. Validation: zero projection error.

Published with `publish.py --workspace level_generation/minimaps/mm6_arcane_20261209 --apply`; installed with the MM7/MM8
overlay revision's targeted install ([mm78_arcane_20261209](../mm78_arcane_20261209/README.md), `installed.json`),
because `deploy_icons.py --install` refused on unrelated runtime icon drift.

Commands (from the repository root): `prepare.py --world mm6`, `render.py -- --world mm6` (Blender through
`tools/heavy.sh 16`), `finish.py`, `validate.py`, each with `--workspace level_generation/minimaps/mm6_arcane_20261209`.
