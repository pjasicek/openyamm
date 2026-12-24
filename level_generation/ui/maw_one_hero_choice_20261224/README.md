# Starting alone in MAW: mockups (2026-12-24, issue 218)

Since 3.16 every MAW party of one started MAW's one-hero challenge without asking, and recruitment was locked. MAW itself
makes it an opt-in button. Approved by the user and built on 2026-12-24 (uncommitted); captures of the game: `ingame/`.

- Party creation: one choice of three for a party of one, **Open party** (default), **Solo run**, **Lone hero** (the
  challenge, MAW only), with a Compare table. Alternative: two checkboxes.
- The choice is made once and stays (user, 2026-12-24: no way out, no handling of older saves). The Adventurer's Inn shows no
  Hire to a Lone hero or a Solo run and says why.
- Lone hero is played in first person with the solo HUD and action bar (user, 2026-12-24). Talents stay in Solo run only;
  Lone hero has MAW's own bonuses. Older saves are not asked anything on loading.
- `native/play_fp.png` is a real one-hero game with `debug.solo_hud=true` (its action bar is not prefilled).
- Emblems: painted by Codex (`art/BRIEF.md`, `art/paint.sh`, `art/cut.py`) for party creation, the Load screen and the
  certificates; installed as `hud_x2/menus/omenu_emblem_*.png`.
- HUD badge: the user asked five designers to try styles and places and agree (`art/explore/BRIEF.md`, `VOTE.md`, `c1/` to
  `c5/` with notes). All five ranked the corner crest (c1-1) first: 15 points; corner medal (c5-1) 8, heraldic cell (c3-1)
  6, portrait crest (c2-1) 1. As all five asked, it took c5-1's simpler wolf and sword.
  The user disliked how the border bent back into the frame's right side, so the badge now stands flush with that side. Final art and its generator:
  `art/explore/winner/winner.py`; installed as `assets_source/engine/icons_x2/obsidian_crest_*.png`, cooked with
  `tools/cook_ui_textures.py`; geometry `SoloUnitFrameLayout::crest`. `art/corner.py` drew the two drafts before the vote.

`viewer.html` shows every state (serve the folder; fonts do not load from `file://`). `mock.js` holds the states, `native/`
the game captures under them, `prepare_plates.py` makes `assets/*.jpg` from those, `check_mockups.mjs` checks and captures.
