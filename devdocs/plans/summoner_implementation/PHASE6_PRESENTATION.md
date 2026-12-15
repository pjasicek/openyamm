# Summoner phase 6: presentation (brief, 2026-12-11)

Repo /home/pjasicek/github/OpenYAMM. Read `AGENTS.md`, [SUMMONER_IMPLEMENTATION.md](../SUMMONER_IMPLEMENTATION.md)
(every Progress entry; phase 3 lists the borrowed effects and sounds to replace, phase 4 the borrowed Feeding Frenzy
animation), [ARCANE_IMPLEMENTATION.md](../ARCANE_IMPLEMENTATION.md) and `level_generation/ui/arcane_school_20261207/README.md`
(how Arcane's effects and sounds were made: Codex masters -> effect sprites `install_fx.py`, effect library bindings,
`level_generation/sounds/arcane_school_20261207/` with `tools/run_elevenlabs.sh`), [All projectiles](../../PROJECTILE_VFX_ALL_PROPOSAL.md)
and [Localization](../../LOCALIZATION.md). Done already (do not redo): spellbook page and spell pictures
(`level_generation/ui/summoning_school_20261211/`), the Summoning tab, Command talent icons, the pet HUD art. Never run
git commands; never revert changes you did not make (a flying-pets task and phase 7 calibration run at the same time:
stay out of `SummonerPetRules`/`SummonerPetRuntime` logic and `pets.yml` numbers).

## Work (new folder `level_generation/ui/summoner_presentation_20261211/`, sounds in
`level_generation/sounds/summoner_20261211/`)

1. **The summon effect**: a summoning circle drawn on the ground where a pet appears (Summon Beast amber/teal, Summon
   Fiend red/ember, Conjure Swarm small and quick, Greater Summoning large), with a short rise of light; also used
   when a pet catches up or is recalled, and a matching dismiss/death fade. Through the existing effect library and
   particle recipes; MM9 scale rules where relevant.
2. **Replace the borrowed effects** from phase 3 (projectiles.yml `summoning_swap`, `summoning_conjure`,
   `summoning_bulwark`, `summoning_sacrifice`; spell_auras.yml 145 Ward, 146 Mend, 148 Empower, 150 Spirit Link) with
   their own, and show the Ward on the pet's body (phase 3 open point: "the ward is not shown on the body"); give
   Feeding Frenzy its own look instead of Spell Surge's.
3. **Sounds**: cast sounds for the eleven spells (replacing phase 3's borrowed ids), the summon and dismiss, a pet's
   death, Recall, the bond meter filling and Feeding Frenzy, and a short acknowledgement for the five pet orders (a
   soft UI tick plus, for Attack, a growl/snarl matched to the pet kind if cheap). Reuse fitting sounds in
   `sounds.txt` first; ElevenLabs only where nothing fits, through `tools/run_elevenlabs.sh` as Arcane did (cap 5,000
   credits for this phase; report what you spent). WAV in the engine's format, registered in `sounds.txt`, in the
   layer where the content belongs.
4. **The class picture** `hud_x2/menus/classes/summoner.png` (party creation) in the style of the other class pictures
   in that folder (Codex image generation through `level_generation/creatures/claude_shared/codex_slot.sh` from those
   pictures; a summoner with a wolf and an imp at their side); also any other Summoner stand-in art still in use (check
   the layer folder and the phase 1 entry: e.g. `sbsm`/`stsm` leftovers, class names are placeholders: leave names).
5. **Localization**: every new Summoner text (class, skill, spells, pets, orders, settings, talents, HUD tooltips,
   refusals) through `tools/l10n.py`: re-extract the templates, draft the new texts in every language as the 3.14 pass
   did (commit `7b98747053` describes it), check `qps`.

## Checks

- Native captures (tours via `tools/run_game.sh --isolated`, `tools/heavy.sh 6`): each summon effect, Ward on a pet,
  Swap, Bulwark, Sacrifice, Swarm, Champion, Feeding Frenzy, party creation with the Summoner picture; read them
  yourself. A review viewer page (captures, sounds playable) published as an Artifact (claude-artifacts
  `publish_files`; read the guide's pages topic first) and checked with headless Chrome.
- Unit suite, `tests/scenarios/summoner/`, the localization checks in LOCALIZATION.md. Scenario suites from a private
  copy of the binary (other sessions relink).
- Builds only via `tools/heavy.sh 24 flock -x level_generation/projects/mm9r_common/locks/cmake_build.lock cmake
  --build build --target openyamm openyamm_unit_tests -j16`.

## Report (under 300 words)

What was made, credits spent, the Artifact link, capture paths, open points. Progress entry (phase 6) in
`SUMMONER_IMPLEMENTATION.md`.
