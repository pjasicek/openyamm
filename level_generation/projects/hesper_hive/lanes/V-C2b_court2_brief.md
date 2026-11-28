# V-C2b-court2: finish the six named winged bosses (sub-agent of V-C2b, after V-C2b-court)

Repository `/home/pjasicek/github/OpenYAMM`. Your brief is [V-C2b_court_brief.md](V-C2b_court_brief.md) unchanged (read it
first, fully, with its "Read first" list and Rules), with the state and rulings below. The resume point is the section
"V-C2b-court" in `level_generation/creatures/hh_nobles_claude/README.md` and `hh_noble_bosses_claude/README.md`.

## State (V-C2b-court, stopped 15:38)

- Noble A-C done: Noble_* 4/7, 7/7 with listed exceptions; `hh_noble.glb` installed 15:30 via kc_apply; the nobles'
  `make_binding.py` has a `HOLD` set keeping Ssekh, Mraal, Xith and the Gatekeeper on their stand-ins.
- Gate config fixed (`hh_nobles_claude/gates.json`: grip boxes where the six-digit hand sits). Tools (copies):
  `scripts/grip_polish6.py`, `motion_fix_court.py`, `court_specs.py`, `court_build.sh`, `corpse_head.py`,
  `copy_channels.py`; LOD0 probe `output/hesper_hive/V-C2/court/tools/mg.sh` (about 5 s per clip).
- Open: Ssekh 0/8 (new fists stretch the skin between the last two fingers 10.5x: re-polish so finger 5 follows
  finger 4's curl); Gatekeeper 0/7 (apply the Noble's fixes, then horns and halberd against the wings, one arm
  12.9 mm); Mraal 0/10 and Xith 0/8 (restart from c1); Conductor 0/7 (staff thumb 5.0 mm into the staff; copy the
  Noble's final choices); Hierarch 0/7.

## Lead rulings (record them in the READMEs; lanes/V-C2.md has them too)

1. Mraal's and Xith's left hands are free (their clips never hold the haft or rifle): accepted.
2. Grip boxes where the six-digit hand actually sits: accepted.
3. Pauldrons, tail-cloth, gorget, collar and mantle sinking into the body at their mounts: accepted as deliberately
   sunk mounts (an allowed kind), as long as nothing visible pokes through at fighting distance.
4. The 10 deg right-wing fold in Noble_AttackMelee: accepted.
5. The fang's blade_edge_share (0.35) in Noble_AttackMelee/Cast and arm_stretch_p99 2.03 in Cast (skin weights,
   unchanged by the fix): listed exceptions, no fit change.
6. **The Hierarch's and the Conductor's "arm stretch 200x+" is a shell mesh artefact, not a clip fault:** their
   shell primitive (`Hierarch_Shell`, `Conductor_Shell`) has degenerate triangles with zero or sub-millimetre rest
   edges (Hierarch 45 triangles with any edge stretched over 3x at Noble_Flight 0.5 s, 14 of them on edges under
   0.04 mm; Conductor similar, up to 469x), inherited from the old hes_* models. Allowed fix (in your chain, on the
   exports `hh_noble_bosses_claude/export/hh_conductor.glb`, `hh_hierarch.glb`, all LODs): weld shell vertices
   closer than 0.1 mm and drop the triangles that become degenerate (zero area); keep every other attribute; record
   counts; check winding 0 and that kc_apply build still works. The remaining real 3-5x stretches on about 30 shell
   triangles are old skin weights: fix them by copying the nearest body vertex's weights to those shell vertices if
   that removes them without visible change; otherwise list them.

## Order and finish

Gatekeeper, Ssekh, Conductor, Hierarch, Mraal, Xith (cheapest first). Install each descriptor as soon as it passes
(kc_apply build + install for `hh_noble.glb` / `hh_conductor.glb` / `hh_hierarch.glb`; its parts with
`tools/install_model.py ... --world hesper --root output/hesper_hive/root`; take its row out of `HOLD`; run
`hh_noble_bosses_claude/scripts/make_binding.py` for the Conductor/Hierarch; the map-2 stand-ins `make_binding.py`;
`build.py`), each followed by the windowed load check of a map that places it (D10 Conductor, D11 Gatekeeper, D12 the
court three, D13 Hierarch). Work until done or about 300k tokens; final message as the court brief's.

## Update for V-C2b-court3 (lead, 16:30)

V-C2b-court2 stopped (context) with nothing passing yet; resume from the "V-C2b-court2" sections of both READMEs
(shell weld done: `scripts/weld_shell.py`, `smooth_shell_weights.py`, `work/weld/`, `court/hh_*_c3.glb`; the kc_apply
build was not re-run on the welded files: do it before install). Its NEXT list is the order: Hierarch (head fix, 5 mm
target, Cast and Hit), Conductor (old v2 fist, thumb as authored, wider wrist turn), Ssekh (fingers 4 and 5 inside the
fist solve), Gatekeeper, Mraal, Xith.

7. **Gatekeeper horns against the cloak wing (ruling):** keep the H-73 swept-back horns. Take the tilted refit and
   accept the residual horn-tip contact with the wing membrane root as a listed exception **only if** a close-up at
   fighting distance (the viewer at 48 fps and one in-game shot) shows nothing poking through; if it shows, shorten
   the horns along their sweep (size 0.78 -> about 0.66) and re-check. Do not change the wing pose for this.

## Update for V-C2b-court4 (lead, 17:20)

V-C2b-court3 passed and installed the Hierarch (8/8), the Conductor (8/8) and Lady Ssekh (8/8) at 17:06-17:14
(windowed loads clean). Resume from the "court3" sections of both READMEs. Remaining, in order:

1. **Hierarch mantle from behind (C3-1), ruling 8:** the spine ridge and a swinging foot show through the mantle.
   Fix it (it is a visible fault, so ruling 3 does not cover it): delete the Hierarch shell/body triangles that lie
   fully under the mantle on the back ridge (hidden surface only; record counts; winding 0), and damp the Hierarch's
   leg swing under the mantle in the clips that show it (`clip_edit.py` damp on the thighs/calves, or a smooth
   correction that keeps the feet inside the mantle's skirt), then re-gate and reinstall.
2. Gatekeeper: gate the shortened horn variants (ruling 7), fix the halberd into the head and right wing and the L arm.
3. Lord Mraal and Lord Xith with the court3 tools (`web_relax.py` fists, authored arms, `elbow_plane_fix.py`).

Every later hh_noble.glb build applies, in order: c5 -> ssekh -> elbow -> the new group (court3 README).

## Update for V-C2b-court5 (lead, 18:40)

V-C2b-court4 fixed and reinstalled the Hierarch (8/8; back pipes culled under the mantle, legs tucked; 18:34). Resume
from the "V-C2b-court4" sections of both READMEs. Rulings on its questions:

9. **C4-1 Gatekeeper horns:** the horns may rise: rotate them so they sweep back AND up (tips 35-45 deg above the
   horizontal from the side), same size, so their middle clears the cloak-wing roots; they still read as two great
   swept-back horns. If that alone does not clear, ruling 7's "no wing-pose change" is lifted for the wing roots only
   (lower/forward up to 15 deg, keeping the half-spread cloak). Show the side silhouette before/after in the README.
10. **C4-2 Hierarch leg remnants:** accepted as installed (he faces the party; the remnants show from behind only in
   Cast, WingSpread, AttackMelee and the first 0.3 s of Death); listed.

Order: Gatekeeper (horns, the 45 deg wrist turn for the halberd, the halberd along the right wing in Cast, the L arm
in AttackMelee), Mraal (from `court/hh_noble_c11.glb`), Xith. Install each as soon as it passes.

## Update for V-C2b-court6 (lead, 19:15)

Resume from the "V-C2b-court5" sections of both READMEs (build `court/hh_noble_c14.glb`; build order c5 -> ssekh ->
elbow -> gk -> mraal). Rulings:

11. **C5-1 Gatekeeper horns: option (b).** A compact pair (about 0.45-0.5 m, the same part scaled), swept back and up,
   inside the head-and-wing-root outline so nothing crosses a membrane; check the H-73 side silhouette still shows two
   horns (README before/after). Then fix the L forearm in the L wing (AttackMelee) and install.
12. **Mraal's cleaver thumb web (3.93 mm, limit 3.0):** re-polish once more further along the straight haft or with
   an open thumb; if the best stays at or under 4.0 mm and only the thumb web skin is involved (no visible digit in
   the haft in a close-up), list it as an exception and move on to his arm and cleaver-into-body rows.
13. Xith from the v5 rifle fist as planned. Install each descriptor as soon as it passes.

## Update for V-C2b-court7 (lead, 20:30)

V-C2b-court6 installed the Gatekeeper without horns (c15, 7/7 with exceptions, 19:44). Resume from the "V-C2b-court6"
sections. Rulings:

14. **C6-1 Gatekeeper horns: option (c).** H-73 needs the horns. Use the 0.45 m pair (swept back and up) and hold the
   wings below head height in the clips where they cross (AttackMelee, Cast, Hit; smooth, low-passed edits that keep
   the half-spread cloak); re-gate, add the horns back to his binding, reinstall from c15 (+ the new edits).
15. **C6-2 Xith's crest:** first make the crest compact and vertical (smaller, spikes up, inside the head's width) so
   it clears the wing roots; if it still crosses, lower the wings in the crossing clips as for the Gatekeeper, keeping
   Flight's high spread wings. A crown of spikes must remain visible in the side silhouette.
16. Mraal and Xith per the court6 NEXT list. Install each as soon as it passes.

## Update for V-C2b-court8 (lead, 21:10)

The Gatekeeper is installed with his horns (c19, 21:00). Resume from the "V-C2b-court7" sections. Rulings:

17. **C7-1 Gatekeeper horns 3-4 cm off the skull:** (a) kept, listed as an open item for the orchestrator (about 5 cm at
   his scale, readable only close up). Do not spend more on it.
18. **C7-2 Xith's crest: option (b).** Keep the crest; lower his wings in the seven non-Flight clips (attacks, cast,
   charged shot, hit, death, dead) as smooth edits, so Flight (standing, walking, fidget) keeps the high spread wings
   H-73 asks for.
19. Then Xith's rifle (per-clip wrist turns, arm paths for Cast, ChargedShot, Dead, Death) and Mraal (rebuild the
   Cleave L arm, then the other failing clips). Base build c19. Install each as soon as it passes.

## Update for V-C2b-court9 (lead, 23:05)

Lord Mraal passes (10/10 with exceptions) and is installed (c24, 22:57). Only Lord Xith remains. Resume from the
"V-C2b-court8" sections. Rulings:

20. **C8-1 Xith's crest:** cut off the ring's back arc behind the head centre (the 64 % front crown); it still reads as
   a crown of spikes from the front and side (show the side silhouette before/after). Then ruling 18's wing lowering
   and arm fixes for AttackMelee, Dead, Death and Hit.
21. **C8-2 Xith's rifle:** a new grip solve (hand lower on the grip, or the thumb along the stock), then per-clip wrist
   turns and arm paths for Cast, ChargedShot, Dead and Death. Base c24; build order c5 -> ssekh -> elbow -> gk ->
   mraal -> xith. Install as soon as he passes.
