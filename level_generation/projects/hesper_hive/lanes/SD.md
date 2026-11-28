# Lane SD: the Corrupted Drone's energy attack sound

Owner: a Claude agent for the Hesper orchestrator. The user (2026-11-27): "corrupted drone - should 100% have like
better attack sound, it attacks energy so please let it sound that way".

Method as lanes AU and V-AU: ElevenLabs SFX through `tools/run_elevenlabs.sh`, delivery
`level_generation/sounds/hh_sd/` (jobs.yml, picks.yml, install.yml, out/), three takes, the pick by the tool's
metrics plus the discharge timing; spending in SPENDING.md (lane `SD`). Budget: the job file's cap, 500 credits.

## Findings

- The drone is the `HH Machine` A tier (machines, 10050) and `HH Machine II` A (machines2, 10340), model
  `hh_drone_corrupt.glb`. Both families had `sounds: hh_machine`: its attack is `hh_machine_attack` (60036, lane AU
  slice 1: "a grafted mechanical guard discharges a tight electrical pulse; a heavy servo snaps shut", 1.0 s, quiet:
  RMS -19.6 dB, half the clip a servo clunk).
- `missile: Ener` is the engine's Laser object 555 (impact object 556). A monster's ranged attack plays the
  descriptor's attack sound as it starts (`ActorAiAudioRequestKind::Attack`); the bolt has no launch or impact sound
  of its own (no `impact_sound_id` for Ener). So the attack sound is the launch sound.
- The drone's Attack clip is 0.75 s; the bolt leaves `Socket_Muzzle` at 0.292 s (actors.yml `HH Machine A`).

## Log

- 2026-11-27: lane file; jobs.yml (one job, three takes, ~132 credits at the docs rate).
- 2026-11-27: round 1 (`hh_drone_attack`, three takes, 36 credits): a steady static buzz, no charge or discharge, 8 dB
  limited. Round 2 (60 credits): `hh_drone_zap` (the whole shot) and `hh_drone_bolt` (the discharge alone), three
  takes each, a smaller lift (`loudness_db: -7`, `max_boost_db: 4`). Picked by timeline and spectrogram metrics:
  `hh_drone_zap` v1 (`choice` in picks.yml; the auto pick v2 sweeps late, 0.45-0.8 s, and sustains): a crackling
  charge, the discharge with a falling laser chirp at 0.24-0.37 s (the bolt leaves at 0.29 s), a glitchy crackle tail.
  `make.py` cuts it in its silent gap at 0.80 s (after the gap the take fires a second burst). -12.5 LUFS integrated,
  as the Lancer's lance (-12.6); the old `hh_machine_attack` is -18.3. 96 credits in all (SPENDING.md rows `SD`).
- Bound: `hh_drone_attack` 60274 (`hh_sd/install.yml`, publish.py); monsters.yml machines A and machines2 A
  `attack_sound: hh_drone_attack`, a new row field (build_world.py: it replaces the family's attack sound alone; an
  unknown name fails the build). Death, wince and fidget stay `hh_machine_*`. `build.py --check`: only
  monster_descriptors.txt, sounds.txt and the new WAV differ.
- Listening page: `output/hesper_hive/SD/review/index.html` (old, new, the nine takes). Waiting for the orchestrator
  before installing (HR holds its final checks).

## Other energy attackers (reported, not changed)

| Rows | Attack sound | Energy? |
| --- | --- | --- |
| Corrupted Sentinel, Grafted Warden (both families), the Grafted Custodian, the Ruin Warden | `hh_machine_attack` 60036 | partly: a pulse, then servo clicks, quiet (-18.3 LUFS) |
| Kreegan Trooper (10011), Brimstone Trooper | `attack_voice: Devil B` (MM7 Devil Warrior) | no: a creature voice, with carbine fire |
| Lancers A-C | `hh_lancer_attack` | yes (energy lance zap) |
| Nobles A-C, the Hierarch, Lord Xith | `hh_noble_attack` | yes (energy pistol zap) |
- 2026-11-27: the orchestrator's check: the second row is family `machines2` (HH Machine II A, block 10340), named
  Corrupted Drone, same model `hh_drone_corrupt.glb` (skin hdr_a), type and missile Ener: the drone, so it keeps the
  sound. (Earlier notes here said "ashkites" by mistake; the Ashkite, `hh_ashkite.glb`, is untouched and not Ener.)
- Installed: `flock output/hesper_hive/world_install.lock python3 build.py` (monster_descriptors.txt: 10050 and 10340
  attack 60274; sounds.txt; audio/hesper/hh_drone_attack.wav; root synced).
- Game check (`output/hesper_hive/SD/run/README.txt`): headless arena, both rows fire at the party (impact 0.367 s);
  desktop run with the SDL disk driver recording the game mix: hh_drone_attack found 10 times at the drones' attack
  times (correlation up to 0.82), the old hh_machine_attack not at all.
