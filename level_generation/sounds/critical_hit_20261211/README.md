# Critical hit sound (2026-12-11)

The impact sound of a critical hit by a weapon or a missile that is not a spell (Gameplay → Combat → Critical hit
sound, `[gameplay] critical_hit_sound`, on by default). `GameplayScreenRuntime::playCriticalHitSound` plays it once
per hit: a blow or volley whose criticals land within 0.15 s of one another (Cleave's monsters, a multishot's arrows)
sounds once.

- Source: the user's `supplied/l2-crit-hit.mp3`.
- Installed: `assets_dev/engine/audio/combat/critical_hit.wav` by `install.sh` (the file's first hit, its lead silence
  cut, mono 44.1 kHz). The file's second hit (1.27–2.2 s) is unused.
