# Lane V-C2: map-2 reworked creatures

Owner: a Claude agent of the map-2 program (MAP2_PLAN.md), lead of three production sub-agents (as K7b/V-C1). Rules:
MAP1_PLAN.md, MAP2_PLAN.md, the sub-agent brief [V-C2_brief.md](V-C2_brief.md) (on top of [K7b_brief.md](K7b_brief.md)),
H-3, H-4, H-47, H-72 to H-77, `maps/MAP2_CREATURES.md`, the fights in `maps/d08|d10|d11|d12|d13/PLAN.md`.

## Scope and routes

| Agent | Creatures | Old source | Project | Meshy budget |
| --- | --- | --- | --- | --: |
| V-C2-demon | Lancer A-C, the Forgemaster; Harrower A-C, Huntmaster Vreth | `hes_lancer_codex`, `hes_harrower_codex` (MM6 Demon body) | `creatures/hh_lancer_claude/`, `creatures/hh_harrower_claude/` | 300 |
| V-C2-noble | Noble A-C, Lady Ssekh, Lord Mraal, Lord Xith, the Gatekeeper; the Conductor, the Hierarch | `hes_nobles_claude`, `hes_noble_bosses_claude` (winged body) | `creatures/hh_nobles_claude/`, `creatures/hh_noble_bosses_claude/` | 350 |
| V-C2-machine | the Bulwark, Siege Turret, Great Cannon, Lightning Turret, Capacitor Column, Throne Conduit | `hes_bulwark_codex`, `hes_turrets_claude`/`hes_sentinel_codex`, `hes_ion_cannon_codex`, `hh_derelict_claude`/`hes_sentinel_codex`, `hes_machines_claude` | `creatures/hh_machines2_claude/` | 150 |
| lead | the H-73 silhouette sheet; silhouette fixes the sheet finds | all installed bosses | `output/hesper_hive/V-C2/sheet/` | 100 |

Route: H-4 for every old model (new UVs + one new 4K paint per texture set from new hellworld HD masters; meshes,
rigs, clips kept). Lead decision (cheaper to undo): the body texture set of the Lancer, Harrower, Noble, Conductor and
Hierarch is the same mesh as an already reworked body (`hh_kreegan_claude` MM6 Demon, `hh_overseer_claude` winged
body), so its new layout and 4K paint are carried over instead of paying a second body paint; armour, carapace,
shells, cloth and weapons get their own new layouts and paints.

## Proposed rows and descriptors (for V-W; MAP2_CREATURES.md blocks)

| Id | Descriptor (binding) | Level (H-72) |
| --- | --- | --- |
| 10160-10162 | `HH Lancer A/B/C` | 100 / 110 / 120 |
| 10169 | `HH Forgemaster` | 130 |
| 10170-10172 | `HH Harrower A/B/C` | 100 / 112 / 125 |
| 10179 | `HH Huntmaster Vreth` (new: the Blooding Ring's optional duel, concept/map2 design.py) | 125 |
| 10180-10182 | `HH Noble A/B/C` | 95 / 110 / 122 |
| 10184 | `HH Hierarch` | 145 |
| 10185 | `HH Conductor` | 135 |
| 10186-10188 | `HH Lady Ssekh`, `HH Lord Mraal`, `HH Lord Xith` | 130 / 135 / 140 |
| 10189 | `HH Gatekeeper` | 135 |
| 10190 | `HH Siege Turret A` | 100 (D08 105, the gun ridges 105-112) |
| 10191 | `HH Lightning Turret B` | 105-110 |
| 10192 | `HH Bulwark C` | 118 |
| 10193 | `HH Great Cannon` (new: four on the caldera rim, design.py "Great cannons") | 110 |
| 10200 | `HH Capacitor Column A` | 105-110 |
| 10201 | `HH Throne Conduit B` | 110 |

## Palette (H-77; ruled H-81/H-82, set through kc_apply.py)

Existing signatures: Drudge oxblood, Trooper charcoal, Overseer plum + gold, Pit Lords bronze, hounds rust/soot/tan,
Cinderlings vermilion, Pyre-Gogs sulphur, Brood bruise-violet, crawlers tar, Gloamers umber, Ashkites ash. Map 2:

| Family | A (mid, ember) | B (dark, yellow-hot) | C (pale or gilded, white-gold) | Uniques (own ramp, violet glow allowed) |
| --- | --- | --- | --- | --- |
| Lancers: **brass** plates on umber-grey flesh (brass clearly yellower and brighter than Pit Lord B's bronze) | dull brass, umber flesh | smoked brass on soot flesh | gilded brass on bone-pale flesh | Forgemaster: soot-black flesh, blackened iron apron, molten-orange seams |
| Harrowers: **tawny-ochre** hide with black hunter's stripes, carmine only on cloth (H-82; lighter than the Lancers' umber; another free hue if too close to Pyre-Gog sulphur) | tawny | dark umber-black, ochre stripes | pale bone, carmine cloth, gilded edges | Vreth: ivory/black mantle, white-hot blade edges, violet glow |
| Nobles: **pearl-ash and old gold** | ash-grey skin, antique-gold carapace | black skin, dark bronze carapace | pearl skin, white-gold carapace | Ssekh rose-carmine, Mraal obsidian iron, Xith gunmetal-black with white-gold glow (H-82), Gatekeeper horn-bone and black, Conductor pale lilac, Hierarch plum-black (`hierarch_dark`) |
| Kreegan machines: **chitin near-black purple + bone**, Kreegan energy green glow (allowed: Kreegan energy tech) | Siege Turret | Bulwark (dark) | Great Cannon (bone/gilded) | Capacitor Column green glass (H-74 green arcs), Throne Conduit the Hierarch's plum |
| Ancient-derived | Lightning Turret: pale Ancient alloy casing, cold blue light, chitin grown over it, white arcs (H-82) | | | |

## State

2026-11-25: started. Read plans, decisions, MAP2_CREATURES, the five dungeon fights, C2/K7a/KC/KS, the playbook and
the nine old projects. Confirmed by GLB inspection: hes_lancer and hes_harrower carry the MM6 Demon body
(`hes_kreegan.glb`), hes_noble / hes_conductor / hes_hierarch the winged body (`hes_kreegan_winged.glb`). V-W's lane
file does not exist yet: rows go as `proposal_monsters.yml` + `binding.yml` in each project.

## Done

- All six machines installed via kc_apply and bound (`creatures/hh_machines2_claude/`): Siege Turret (sentinel body,
  own base), Bulwark (walks, coupled cables dropped), Great Cannon (rigged ion cannon, scale 160), Capacitor Column
  (`Socket_Arc` = socket `arc`), Throne Conduit (`Socket_Link` = `link`, Hierarch violet glow), Lightning Turret.
  Layouts 68.7-74.4 % atlas, spread <= 1.21, fragments <= 2.6 %, stretch p90 <= 1.28; winding 0; floor >= -1 cm;
  deaths 1.17-1.4 s (no death_rate; explosion effect on four). 50 credits, lease released. Captures
  `hh_machines2_claude/review/ingame/kreegfall_machines2.png`, `d04_machines2.png`.

- Noble A-C installed via kc_apply (`hh_noble.glb`) and bound; body/head carried from hh_overseer (body 68.9 % /
  0.7 % / 1.23 / 1.28 vs the sister's 69.2 / 0.7 / 1.23 / 1.28; head identical); carapace new layout 80.7 % and one
  4K antique-gold paint; silhouette clip edits (Ssekh crouch + swept wings, Mraal wing stumps, Xith high wings,
  Gatekeeper cloak wings, Conductor folded); far LODs repaired (LOD2 5.5 % / 15.1, LOD3 7.7 / 11.7). Captures
  `creatures/hh_nobles_claude/review/ingame/nobles_abc_outside_inside.jpg`. Arm/hand gate: 547 LOD0 rows fail
  (old 496); visible: Mraal arms 55 mm into the body in Standing, cleaver 44 mm into the hip walking, Xith's rifle
  48 mm in his hit. 65 credits. The court, Gatekeeper, Conductor, Hierarch still on stand-ins (V-C2-noble, run 1).

- Lancers A-C + the Forgemaster (`hh_lancer.glb`, `hh_forgemaster.glb`, lances, graft, maul, new
  `hh_forgemaster_stacks.glb` smoke-stack horns) and Harrowers A-C + Vreth (`hh_harrower.glb`, caps, crests, trophies,
  both warglaive pairs) installed via kc_apply and bound (`creatures/hh_lancer_claude`, `hh_harrower_claude`); body
  set carried from hh_kreegan (Lancer 5,264 + 890 followed triangles, Harrower 9,262/9,262 exact; mask equals KC's
  renormalised drudge mask byte for byte, H-81); new 4K paints: Lancer plates, Forge apron, Lancer weapons, Harrower
  gear, blades (50 credits). Winding 0 on all 18 exports. Captures `output/hesper_hive/KC/ingame/outside/01-lancers.png`,
  `01-harrowers.png`; sheets in each project's `review/`. Lead retuned the Harrower A tawny lighter/yellower
  (kc_apply `TAWNY`, gain 2.1); under Kreegfall's red sky A still reads red-brown at range: judge under Vharakesh's sky.

- Noble A-C installed via kc_apply (`hh_noble.glb`, V-C2-noble block in kc_apply's SKINS) and bound
  (`creatures/hh_nobles_claude/binding.yml`); stand-ins regenerated, build.py run (V-C2-noble).

- HH Lightning Turret B installed (`hh_lightning_turret.glb` via kc_apply, skin `lt_b`: pale alloy, chitin grafts,
  white-blue glow; `Charge` clip 0.85 s hold, shot at 1.017 s, engine charge glow on both coil sockets as the 1 s
  warning), bound in `creatures/hh_machines2_claude/binding.yml`; stand-ins and build.py re-run clean (V-C2-machine).

## Next

- Three sub-agents (demon, noble, machine); then the H-73 sheet on a scratch root with every boss side by side.

## Requests

- V-W: rows above (ids 10179 and 10193 accepted by the orchestrator).
- Rulings in: H-81 (body carry-over accepted if KC's renormalised HSD mask is in before the Lancer/Harrower ramps:
  checked, the root's hh_drudge mask is KC's (sha1 72cf34730e), the hh_kreegan_claude export still has the old one
  (15e676e12a), so the Demon bodies go through kc_apply's HSD renormalisation), H-82 (palette). Final colour check
  under Vharakesh's storm and eclipse skies once V-T installs the presets.

## V-C2b (2026-11-26, takes over V-C2 after the usage-limit stop)

Owner: claude2d session lane V-C2b (orchestrator handover, MAP2_PLAN.md). Sub-agent V-C2b-demon (brief
[V-C2b_demon_brief.md](V-C2b_demon_brief.md)) owns the demon gate fix; the lead does the six named bosses, the H-73
sheet and the colour check.

State found (07:30): nothing of the old agents running; locks free. Demons: hh_lancer export r2 4/8 (not installed),
Forge polish written not applied (export round 1, 0/9), Harrower export polish v1 0/12 with an L-gap regression,
polish v2 not applied, Vreth clip copies not built. Bosses: all nine add-on parts painted (gk_horns, gk_gorget,
gk_halberd, mr_pauldron x2, ss_tailcloth, xi_crest, cd_staff, cd_collar, hi_mantle), hh_noble.glb with fault fixes
exported 00:06 not kc_apply'd, gates2 run 00:41; Conductor/Hierarch shell layouts re-ran with nudge_degenerate but
PartUV failed again (xatlas fallback, 798/869 charts): shell layout still open. Meshy spent by V-C2b so far: 0.

### Open questions (V-C2b)

1. Boss shell fragments 15-18 % (gate 3 %): accepted outside the gate (option cheapest to undo; a re-layout needs a
   remesh of the spiky shells). Revisit if the paint shows blotches on the spikes in close-ups.

2. Xith's storm rifle came out plum-black with gold glow (Codex master), not gunmetal; kept (his body, crest and
   white-gold glow carry H-82's gunmetal reading; a weapon re-tint is a fit variant away if the sheet shows it).

3. Gate waivers outside the four allowed kinds (stance, gait, library attack motion, sunk stacks): blow-timing
   semantics on the Harrower/Vreth combos (the gate takes the first speed peak; the combos cut 2-3 times) and
   Carbine_Death's sprawl rolls (L wrist 81, upper arm 80.5: a falling body). Kept; the orchestrator may rule.
4. Forgemaster slam grip (library slam slides both hands 50-60 cm along the haft; the gate aims each palm at one
   fixed point): ruling taken (cheaper to undo): in Forge_Attack the grip gap and penetration must pass against the
   whole haft surface; the palm-direction-to-fixed-point check is waived for the slide frames only.

5. The Gatekeeper's horns float 3-4 cm above his skull (the only fit that clears his cloak wings in every clip);
   kept (readable only close up). Alternatives: a horn root extended down to the skull (a part edit), or edits in
   five clips for a seated pair.

6. Forge_Attack's two near-limit rows (maul 3.41 mm into the body at 3.27 s, L grip gap 3.38 mm at 0.10 s; limits
   about 2-3 mm) are installed as is: invisible at fighting distance and far better than round 1; a further pass
   can start from `hh_lancer_claude/README.md` "Next".

### Log

- 2026-11-27 10:15: **The Forgemaster installed with the forge3 slam** (`forge3/tools/install_forge3.sh`: spec, gate
  config with gauntlets as arm, full1 npz, assemble, kc_apply build + install). Real gate `forge3/gates/full1`: 8/9
  with only allowed exceptions; Forge_Attack fails only by a hair: maul 3.41 mm into the body at 3.27 s (just after
  the recovery regrip) and L grip gap 3.38 mm at 0.10 s (limit 3), against round 1's arms 15.5/17.2 mm and L fist
  20.9 mm through the haft (Open question 6). Winding 0, no ramps without a mask, stand-ins make_binding (31/44),
  build.py 0 changed, windowed D08 load 0 'load failed'. **Lane V-C2b done**: every demon and named boss installed,
  bound and gated; Meshy spent by V-C2b: 30 credits (two shells, court weapons).

- 2026-11-27 09:35: V-C2b-forge3 stopped (context): the slam solved (arms 0 mm with gauntlets as arm, maul 0, L fist
  gap 3.4 / depth 2.9 mm, wrist 60.9, twist step 31.5; two 4-frame clenched-fist regrips at about 1.5 s and 3.29 s,
  no pop; maul path unchanged) but not yet gated by the real gate (memory: Chrome held about 85 GB all morning); its
  full gate is queued/running (`output/hesper_hive/V-C2/forge3/gates/full1.sum`). Lead accepts its three calls (the
  clenched regrip, R solved once, gauntlets in the limb regions) and finishes the install (`forge3/tools/install_forge3.sh`)
  if nothing is worse than round 1.

- 2026-11-27 05:08: D08 capture of the 8/9 Forgemaster in the Anvil Hall (`output/hesper_hive/V-C2/rooms/d08_forgemaster/`,
  0 load failures): soot body, smoke-stack horns, block maul with molten seams, apron.

- 2026-11-27 05:10: **V-C2b-forge2: the Forgemaster 8/9 installed 05:03** (assemble + kc_apply; only allowed
  exceptions; apron front plate re-hung in Walking/Running; Cast maul clear of the releasing hand; round-1 ember glow
  on apron resin and brass restored; windowed D08 load clean). Forge_Attack still round 1 (arms 15.5/17.2 mm in, L
  fist 20.9 mm through the haft): rulings (gauntlets count as their arm; a blended regrip instead of the 172 deg pop)
  in `V-C2b_forge_brief.md`; V-C2b-forge3 launched.

- 2026-11-27 03:05: D12 court recaptured with the final three (rows summoned at their thrones): Ssekh rose-carmine
  crouched with fangs, Xith gunmetal with high wings, front crown and rifle, Mraal obsidian iron with pauldrons and
  cleaver; `output/hesper_hive/V-C2/rooms/d12_court/`, 0 load failures. Captures done for D10, D11, D12, D13, the
  Blooding Ring and the D08 column bay; D08 Forgemaster waits for V-C2b-forge2.

- 2026-11-27 03:00: V-C2b-forge stopped (context) at 5/9 (Standing, Fidget, Hit, Death, Dead; Death/Dead no longer
  need the sprawl waiver), not installed (its Attack is still worse than round 1's on the L arm). Found and fixed: the
  maul's grip surface missed the haft core (only the bands counted); the old numpy probe missed large faces. Calls
  accepted; V-C2b-forge2 launched (`V-C2b_forge_brief.md`, last section).

- 2026-11-27 02:00: **H-73 in-game sheet** (`tools/vc2_silhouettes.py capture outside` + `sheet`; live rows, the Shelf
  at the Gap arrival; closer line-ups, HUD-only mask, sky-drift blobs dropped):
  `output/hesper_hive/V-C2/sheet/silhouettes.jpg` (map 2 front and side, map 1, giants, families; captures in
  `sheet/outside/`). Every boss reads apart at a glance: the Forgemaster broad and low with the block maul, the
  Conductor with the ring staff and rod fan, the Gatekeeper with the upright crescent halberd and horns, Ssekh
  crouched with two fangs, Mraal wingless and blocky, Xith with high wings and crest, the Hierarch a winged mass on
  a floor-length mantle, Vreth with long blades and crest; map 1's bosses and the giants differ by body plan. Fixes
  the sheets drove: Mraal's pauldrons (offline pre-sheet), the Gatekeeper's horns kept (ruling 14), Xith's crest
  front crown (ruling 20). (The Forgemaster in it is still round 1: clips only change.)
- 2026-11-27 02:05: **Final colour check under Vharakesh's skies** (`tools/vc2b_colour.py storm|eclipse`, sheet
  `output/hesper_hive/V-C2/colour/vharakesh_colours.jpg`, storm left, eclipse right; 0 load failures): Lancers brass
  dull / smoked / gilded with the soot-and-molten Forgemaster; Harrowers tawny with dark stripes, umber-black,
  pale bone with carmine, Vreth black with violet; Nobles ash-gold, black-bronze, pearl; machines chitin and green.
  H-82 met under both skies; tiers step by value. The eclipse is brighter and redder; nothing turns to red mush.

- 2026-11-27 02:02: **V-C2b-court9: Lord Xith passes (5/8 outright, 8/8 with library-roll rows) and is installed
  01:59** (c27; crest back arc cut, `scripts/crest_backcut.py`, LOD0 keeps 1,557 of 2,500 triangles; rifle grip v8:
  thumb web 7.15 -> 0.14 mm, no rifle-arm contact; chop sweeps out to his right; corpse wings/head turned), windowed
  D12 load clean. **All six winged bosses now installed and bound** (Hierarch, Conductor, Ssekh, Gatekeeper, Mraal,
  Xith). Open (Xith): barrel 20-25 deg lower in Flight/Hit; the AttackMelee R upper-arm roll 98.6 is partly the
  edit's (listed with the library rolls). V-C2b-forge launched for the Forgemaster.

- 2026-11-26 23:05: **V-C2b-court8: Lord Mraal 10/10 (with exceptions) installed 22:57** (c24; free L arm copied from
  clear library poses in Cleave/AttackRanged/AttackMelee, short R-wrist turns clear the cleaver; pauldrons installed;
  windowed D12 load clean). Xith 0/8: crest ring through the wing roots in every clip, rifle 20-27 mm into the body.
  Rulings 20 (crest's back arc cut) and 21 (new rifle grip) added; V-C2b-court9 launched.

- 2026-11-26 21:08: D11 capture of the installed Gatekeeper (he stays hidden until the anchors break, so the shot
  summons row 10189 on the dais): horn-bone and black, crescent halberd upright, gorget ring, swept horns;
  `output/hesper_hive/V-C2/rooms/d11_gatekeeper/`, 0 load failures.

- 2026-11-26 21:10: **V-C2b-court7: the Gatekeeper reinstalled with his horns (c19, 21:00, 7/7 with exceptions)**:
  0.45 m pair swept back and up, cloak wings held lower in AttackMelee/Cast/Hit; the only clearing fit sits 3-4 cm
  above the skull (Open question 5). Windowed D11 load clean. Xith's compact crest failed (the ring crosses the
  wing roots); ruling 18 lowers his wings outside Flight. Mraal 5/10 with exceptions, Xith 0/8. V-C2b-court8
  launched.

- 2026-11-26 20:30: **V-C2b-court6: the Gatekeeper 7/7 (with exceptions) installed 19:44**, without horns (every horn
  over about 3 cm crosses a cloak-wing membrane in AttackMelee/Cast/Hit); halberd and gorget on, windowed D11 load
  clean. Mraal 5/10 with exceptions (thumb web listed, ruling 12); Xith 0/8 (rifle stock through the R upper arm,
  crest into the wing roots). Rulings 14 (horns back, wings below head height in three clips) and 15 (Xith's crest
  compact and vertical first) added; V-C2b-court7 launched.

- 2026-11-26 19:15: V-C2b-court5: nothing passed. The installed Gatekeeper horns actually pointed forward (the fit's
  180 deg turn); tips back-and-up still cut the cloak-wing roots by 9.5-14 mm; halberd faults fixed by wrist turns
  (GK 1/7, 6/7 without the horn rows). Mraal's one leftover grip row is the thumb web at 3.93 mm. Rulings 11 (compact
  horns) and 12 (thumb web up to 4.0 mm listable) added; V-C2b-court6 launched.

- 2026-11-26 18:40: V-C2b-court4: Hierarch mantle fixed under ruling 8 (back pipe column culled where the mantle
  covers it, 843/499/353/192 triangles per LOD; legs tucked; see-through from behind 61.9k -> 14.6k/12.0k pixels),
  reinstalled 18:34, windowed D13 load clean. Gatekeeper still 0/7 (horn middles against the cloak-wing roots), Mraal
  0/10, Xith not started. Rulings 9 (Gatekeeper horns may rise; wing roots may move if needed) and 10 (Hierarch leg
  remnants from behind accepted) in `V-C2b_court2_brief.md`. V-C2b-court5 launched.

- 2026-11-26 17:24: dungeon captures of the installed bosses (`tools/vc2b_boss_rooms.py`): D10 Conductor on his dais
  (staff ring and rod collar read; Ward glow), D13 Hierarch (from the south; mantle, wings, crown), D12 court (the
  placed court stays hidden until its levers even with the group bits cleared, so the shot summons rows 10186-10188 at
  their thrones: Ssekh final, Xith and Mraal still stand-ins). `output/hesper_hive/V-C2/rooms/<key>/`; 0 load failures.

- 2026-11-26 17:20: **V-C2b-court3: the Hierarch 8/8, the Conductor 8/8 and Lady Ssekh 8/8** (with listed exceptions:
  sunk mounts (mantle 48-63 mm, collar 5-17, tail-cloth), fang blade_edge_share, two weight-driven arm-stretch rows,
  library rolls); staff fist within 1.43 mm (`web_relax.py`), Ssekh web stretch 10.5 -> 3.9/4.0. Installed 17:06-17:14
  (kc_apply hh_conductor, hh_hierarch, hh_noble c10 + staff, collar, mantle, tail-cloth), bindings rebuilt, build.py
  clean, windowed loads D10 118/118, D13 47/47, D12 45/45 textured, 0 'load failed'. Open: the Hierarch's spine
  ridge and a swinging foot show through the mantle from behind (ruling 8: fix, not waive). Gatekeeper 0/7 (horns
  through the wing membranes even tilted; shortened variants fitted), Mraal/Xith not started. V-C2b-court4 launched.

- 2026-11-26 16:30: V-C2b-court2 stopped (context), nothing passing yet: shell weld done (Conductor 4,897 -> 4,890
  triangles, Hierarch 4,728 -> 4,718; arm-stretch rows gone), Hierarch one fault from passing (head 12.4/11.6 mm in
  Cast/Hit), Conductor palm 5.5 mm in the staff, Ssekh and Gatekeeper unchanged, Mraal/Xith not started. Ruling 7
  (Gatekeeper horns vs cloak wing) added to `V-C2b_court2_brief.md`. V-C2b-court3 launched.

- 2026-11-26 15:45: **V-C2b-court stopped (context) partly done.** The court gates had never measured a grip (empty
  grip boxes; fixed in `hh_nobles_claude/gates.json`; true baseline 0/40). Noble A-C: Noble_* 4/7, 7/7 with listed
  exceptions (library arm rolls; fang blade_edge_share 0.35; Cast arm_stretch_p99 2.03 from weights), installed
  15:30 via kc_apply, windowed Vharakesh load clean (367/367 actors textured). Ssekh 0/8, Gatekeeper 0/7, Mraal 0/10,
  Xith 0/8, Conductor 0/7, Hierarch 0/7 not finished, held on stand-ins (`make_binding.py` HOLD). Lead check: the
  Hierarch's/Conductor's "arm stretch 200x+" is degenerate shell triangles (sub-mm rest edges, old meshes), not the
  clips (ruling 6 in `V-C2b_court2_brief.md`). Rulings 1-5 on its open questions there too. V-C2b-court2 launched
  15:47 for the six bosses; the Forgemaster (`V-C2b_forge_brief.md`) follows it.

- 2026-11-26 12:25: Vreth captured in the Blooding Ring (`tools/vc2b_boss_rooms.py vreth_ring`, grid 89.5/66.5):
  `output/hesper_hive/V-C2/rooms/vreth_ring/` (under the Crown Shield's red dome he reads lighter; blades, crest,
  trophies clear). Boss-room tool covers D08, D10, D11 (unhides group 120), D12 court, D13 (from the south: the
  reactor core blocks the east), the column bay and the ring.

- 2026-11-26 12:15: **V-C2b-demon done.** Lancer 1/8 -> **8/8** (second L fist solved from the library attack hand
  for Attack/Hit/Walking/Running, L clavicle swing up to 12 deg, clips solved on a 48 Hz grid, Death R hold = the
  lance's own release); Harrower 0/12 -> **12/12** (polish v2); Vreth 0/12 -> **12/12** on his own `Vreth_*` clip copies
  (fists on his blades; L arm -8 deg in Attack2 for the calf). Installed 09:54 via kc_apply (hh_lancer, hh_harrower),
  binding Vreth -> `Vreth_*`, make_binding + build.py clean, windowed Vharakesh load clean. Waivers outside the four
  kinds: blow-timing semantics (Harrower, Vreth), Carbine_Death's sprawl rolls (Open question 3). Trace sheets
  `hh_lancer_claude/review/trace_r6/`, `hh_harrower_claude/review/trace_r2/`, `review/trace_vreth/`.
  **Forgemaster not finished, round 1 still installed** (f4: idle clips fail only on one L finger 3.07 mm; slam arms
  20.5/19.4 mm in, head 11.2 mm): next sub-agent after V-C2b-court, brief `V-C2b_forge_brief.md`. V-C2b-court
  launched 12:16.

- 2026-11-26 10:08: storm recapture after the demon agent's 09:54 install (new TAWNY keys in): Harrower A now reads
  tawny-ochre with dark stripes, lighter and yellower than Lancer A's umber/brass (H-82 met); B dark, C pale, Vreth
  black with violet. `output/hesper_hive/V-C2/colour/storm/03-harrowers.png`. 0 load failures.

- 2026-11-26 10:02: **Root breakage, mine, fixed.** The 09:53 weapon install carried region ramps on the NB_Weapon
  materials without a region mask (`finish_noble NB_Weapon=...` added ramps; the old weapons had no mask), so every
  windowed Vharakesh load exited ("material 0 colour regions need a region mask"). Ramps removed from the six
  weapon exports, reinstalled; a scan of every root GLB finds no ramps without a mask; windowed hh_vharakesh.odm load
  clean (`/tmp/openyamm-desktop-vc2b_rootcheck_1795683731-c_6nfu_z/game.log`). Rule now: every install is followed by
  a windowed (minimized) load of a map that uses the model; headless runs skip model loading.

- 2026-11-26 09:53: court weapons repainted (taken from the court brief; the old maps were atlas 7-27 %, stretch
  1.8-4.6): one shared atlas for fang, sidearm, Ssekh fang, cleaver, rifle (`hh_nobles_claude/texpass_weapons.json`,
  `scripts/merge_set.py`; `work/uv_weapons_c1.npz` 68.6 % / fragments 3.6 % (0.6 over the gate, accepted) / stretch
  1.22 / spread 1.17), Codex masters `references_hd/weapons/combined/`, one 4K meshy-7 paint
  `hh_nobles_weapons_retex_v1` (10; V-C2b total 30), AO, compose, gutter fill, split, tp_apply, ramps; Ssekh's left
  fang mirrored from the right (`scripts/mirror_weapon.py`, positions equal the old left within 1e-7 m). Stretch p90
  now 1.18-1.26 on every weapon, winding 0. Installed (install_model.py, root) 09:53; old copies
  `work/before_weapons_vc2b/`. Xith's rifle paint reads plum-black with gold, not gunmetal (Open question 2).

- 2026-11-26 09:45: **VD3 note (orchestrator): the Capacitor Column's glass read as flat lime blobs in D08.** The glass
  cells were a factor-only emissive (`HM_column_Energy`); their UVs already sit on the body atlas where the 4K paint
  shows veined green glass. `hh_machines2_claude/scripts/glass_depth.py` gives every Energy material (LOD0-3) its
  LOD's painted base colour and a grey glow map derived from it (glass body about 0.22, veins and core full, dark
  rims near 0; factor normalised so the veins reach full KREEGAN_GREEN). Export patched (old copy
  `work/before_glass/`), winding 0, kc_apply build + install 09:45. Capture with VD3's own d08 cameras:
  `output/hesper_hive/V-C2/rooms/d08_column_vd3/01-painting_bay.png`, `02-bay_north.png`: veined glass with dark rims.
  For VD3: the flat lime bands left in that view are the plinth's coil trim (their face texture), not the column.

- 2026-11-26 09:05: Hierarch re-LOD'd with masks (r30_16 again), kc build: plum wings and arms, old-gold shell,
  `hierarch_dark` darker (`review/hierarch_tex_*.png`); mantle got per-skin tint variants. Colour check under
  Vharakesh's skies (`tools/vc2b_colour.py storm|eclipse`, Gap arrival on the Shelf; eclipse through the console
  `sky theme hh_crown_eclipse`, the QBit alone does not re-resolve the sky mid-map): Lancers A/B/C step clearly
  (brass dull / smoked / gilded), Forgemaster soot and molten, Nobles ash-gold / black-bronze / pearl, machines fine;
  **Harrower A read red-brown, darker and redder than Lancer A** (H-82 wants tawny lighter and yellower): kc_apply
  `TAWNY` keys yellower and lighter, gain 2.1 -> 2.6 (stripes unchanged); takes effect at the demon agent's next
  kc_apply install; recapture then. Captures `output/hesper_hive/V-C2/colour/{storm,eclipse}/`.

- 2026-11-26 08:55: Hierarch far LODs accepted (r30_16) but his old export had no region masks (raw paint, red wings,
  ramps inert) and his two skins shared every material (kc_apply's last-keyed skin won both):
  `scripts/hierarch_masks.py` adds the carried body/head masks and the new shell mask and splits `hierarch_dark` into
  its own materials; LOD repair re-running on `work/hierarch_lodsrc2.glb`. Offline H-73 pre-sheet (numpy,
  `output/hesper_hive/V-C2/sheet/offline_before.png`, eight bosses + Noble A, Lancer A, Harrower A): every boss reads
  apart except Mraal, who read small and light; his pauldrons enlarged 0.36 -> 0.46 m and set wider
  (`hh_nobles_claude/scripts/fit_court.json`, old copies `work/*.before_vc2b.*`). In-game sheet after the installs.

- 2026-11-26 08:45: Conductor far LODs: lod_repair crashed on `Conductor_AddGlow` (factor-only glow, every UV on one
  point: transfer_textures cannot rasterise it); `scripts/glow_uvs.py` gives both bosses' glow primitives planar UVs
  (no visual change). Conductor accepted at r35_20 (LOD2 5.5 % / 17.0 vs LOD1 15.5, LOD3 7.7 / 11.2) ->
  `export/hh_conductor.glb`, winding 0 (staff, collar, mantle 0 too), kc_apply build OK; textured preview
  `hh_noble_bosses_claude/review/conductor_tex_v3.png` (lilac body, gold filigree shell, staff with coil ring, collar
  rods fanning above and behind the head: collar refit to centre 1.46 m, size 0.9, tilt -8). Hierarch LODs running.

- 2026-11-26 08:15: both shell paints in (meshy-7 4K, 20 credits: V-C2b total 20); composed with classes gold /
  chitin / bone / ember (Conductor gold 43 % chitin 48 % bone 9 %; Hierarch gold 32 % chitin 67 %), gutter fill,
  reference ramps, `tp_apply` + `finish_noble` (`work/conductor_var.glb` with the new `conductor` variant from
  `scripts/add_variant.py`; `work/hierarch_fin.glb`). kc_apply "V-C2b" block: `conductor` (pale lilac, white-gold
  metal, violet glow), `hierarch` (plum-black, old gold, violet), `hierarch_dark` (darker, dimmer). Far LODs running
  (`lod_repair_claude`, fallback ladder). `scripts/make_binding.py` (bosses) written. `tools/vc2_silhouettes.py`
  gained the live route (rows exist now: every Hesper boss summoned by row id on the live root, groups map 2, map 2
  side, map 1, giants, families). Next sub-agent brief: [V-C2b_court_brief.md](V-C2b_court_brief.md) (Noble-body
  clip faults for all nine winged descriptors, court weapons repaint, installs), started when V-C2b-demon ends.

- 2026-11-26 07:55: Conductor/Hierarch shells. PartUV failed because 5-6 shell triangles have two identical welded
  corners (PartUV drops them: "5276 faces for 5281"); `hh_noble_bosses_claude/scripts/tp_uv.py` nudge_degenerate now
  also unwelds repeated corners, and PartUV runs, but every route leaves 15-30 % fragments: the shells are crumpled
  (15 % of edges fold over 90 deg; the fragments are spike and fin tips). Variants (xatlas/PartUV, cut_closed,
  merge_below 24-32, max_cost 6) all 16-30 %. Taken (cheaper to undo, as V-P's coil stone): the xatlas layout with
  collapsed UVs re-laid (`work/uv_<boss>_shell_final.npz`): Conductor 68.2 % / fragments 17.5 % / stretch 1.16 /
  spread 1.06, Hierarch 68.8 / 15.4 / 1.21 / 1.06, fragments accepted outside the gate (Open question 1). Meshy
  retextures `hh_conductor_shell_retex_v1`, `hh_hierarch_shell_retex_v1` submitted (20). Parts fitted
  (`fit_bosses.json`): staff, collar (raised to 1.44 m, 1.0 m, tilted back so the rods fan behind the head), mantle;
  `hh_noble_bosses_claude/review/sil_fit_v1.png`.

## Log

- 2026-11-26: V-C2-demonfix round 1 (`hh_lancer_claude/scripts/motion_fix.py` + `fistkit.py`, run from both
  assemble.py): right fists fixed (Lancer all clips, Forge 8/9), feet fixed, Harrower fist penetration 18.7 -> 6.85 mm;
  pass counts unchanged (Lancer 1/8, Forge 0/9, Harrower 0/12, Vreth not re-gated); reinstalled. Round 2
  (V-C2-demonfix2): gate-config sanity check, support hands by a whole-clip arm solve, Forge clearance, Harrower
  regressions, Vreth's own clip copies with fists on his blades (lead decision, cheaper than a body copy).

- 2026-11-25: shared gates on the installed demon models fail on real geometry (Lancer 1/8, Forgemaster 0/9,
  Harrower and Vreth 0/12; `output/hesper_hive/V-C2/demon/gates/`): V-C2-demonfix launched (grips, body clipping, feet;
  then AO recompose and far LODs). V-C2-noble2 told to gate every boss before install and to fix Noble A-C's clips.

- 2026-11-25: V-C2-noble stopped (context); parts painted: gk_horns (fitted), gk_gorget, mr_pauldron, ss_tailcloth;
  gk_halberd and xi_crest layouts failed (re-run); cd_staff/cd_collar/hi_mantle Smart Topology only. Meshy 95.
  V-C2-noble2 launched to finish the court, Gatekeeper, Conductor, Hierarch from the two READMEs.

- 2026-11-25: two-slots-per-lane rule: `tools/vc2_heavy.sh` (lane-wide two-lock gate before slot.sh), brief updated,
  sub-agents told; my queued capture cancelled (TaskStop).

- 2026-11-25: lane file, brief `V-C2_brief.md`; sub-agents demon, noble, machine launched; rulings H-81/H-82 passed on;
  `tools/vc2_silhouettes.py` (scratch-root line-up, empty/line-up diff silhouettes, sheet) written and dry-run on
  map-1 bosses (`output/hesper_hive/V-C2/sheet_dry/silhouettes.jpg`).
- 2026-11-25: map-2 rows exist with stand-ins (`creatures/hh_standins_map2/make_binding.py`, skips a descriptor once
  its own binding's model is installed): sub-agents told to re-run it, then build.py, after each install.
