# servant close-up review

The grip closes properly in Standing, Walking, at contact and in Hit. The robe-flap pass-through in Walking is accepted (README).

| # | Severity | Tier(s) | Sheet, panel | What | Likely cause | Fix |
|---|---|---|---|---|---|---|
| 1 | blocker | A | motion_misc, Death end and Dead quarter/right | The staff, still in the hand, passes about half its length down through the floor. This is likely the 57.7 deg grip-fix hand turn, applied in every clip, sending the shaft downward when the body lies flat. | prop binding | Exempt Death/Dead from the hand turn, or re-key their last frames so the staff lies on the floor beside the body. Gate with a "prop above floor" check. **fixed (F2, 00a8c6e6). The staff rests on the right sleeve with its low end 0.23 cm above the floor.** |
| 2 | minor | A | hands, both forearms left/right; body, right | The plaid on the cape's side panel is stretched into streaks and smears. | UV | Relax the side-panel UV chart (raise its texel density, or split it), then repaint or re-project that panel. |
| 3 | minor | A | motion_misc, Walking right 1 | A beard braid end hangs in front of the chest and reads as detached from the beard in the side view. | weights | Weight the braid tip to the head/neck chain like the rest of the beard. |
| 4 | minor | A | feet, walk front | A pale triangular fold in the cream front panel, and a thin pale seam line along the staff texture. | UV | Gutter re-fill on the staff chart, and smooth the fold in the front-panel paint. |
