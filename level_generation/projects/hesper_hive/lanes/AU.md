# Hesper slice audio

Five looping beds cover Cinder and the four dungeons. Six creature families each have attack, death, wince and
fidget sounds. The Kreegan ground troops and commanders take their attack voices from the mounted MM6 and MM7
sound catalogue through `world/source/monsters.yml`. The other 39 effects and lines come from
`level_generation/sounds/hh_slice1/jobs.yml`. They include eleven Lantern lines. Tracks 93001–93003 score
Cinder Reach, the hive rooms and the Derelict.

Run `tools/run_elevenlabs.sh process level_generation/sounds/hh_slice1/jobs.yml` to process the selected takes,
then `python3 level_generation/sounds/hh_slice1/publish.py` to write the world install manifest and reconcile
the paid calls with the shared spending ledger. The world build installs the WAV and MP3 files. The three original
music tracks run 127, 93 and 89 seconds. Per-take duration and levels are in `picks.yml`.

The Cinder Reach score uses a sustained low vibration and spaced pairs of metallic calls. The outdoor ambience
supplies the ash wind on its own channel. The [listening comparison](../../../../output/hesper_hive/viewer.html#sound)
includes the old and new scores at matched loudness and two native stereo captures from the same spot in Glassfall.
Both game recordings use the shipped desktop mix. Matching the stereo waveform identifies each score in the actual
game output. The [mix check](../../../../output/hesper_hive/AU/cinder_reach/audio-checks.log) records the gain
used for each comparison. At the new loop boundary the last and first quarter-seconds differ by 0.26 dB.
[Loop and spectrum measurements](../../../../output/hesper_hive/AU/cinder_reach/score-checks.log)

### Kreegan attack voices

| Hesper actor | Original attack | Mounted sound |
| --- | --- | --- |
| Drudge 10010 | MM6 Devil Spawn, the ground Devil family | 2620 `engine/audio/29demona_attack.wav` |
| Trooper 10011 | MM7 Devil Warrior | 1720 `engine/audio/devil_attk.wav` |
| Overseer 10012 and Kennelmaster Vharg 10019 | MM6 Devil King, the flying Devil family | 3100 `engine/audio/25demonflyb_attack.wav` |

Each Hesper actor’s native descriptor selects its attack sound. Death, wince and fidget still use Hesper IDs 60029–60031. The original game recordings resolve through the player’s mounted engine data. The spent ElevenLabs credits and the former take remain in the production history. The Hesper install manifest omits its former runtime ID 60028.

The isolated game produced the Drudge, Overseer and Vharg voices in melee, the Trooper voice with primary carbine fire indoors and outdoors, and the commander voice with Fireball and Meteor Shower outdoors. The stereo comparisons pair the same native combat setup before and after the change at −20 LUFS. [Native recordings, original references and measurements](../../../../output/hesper_hive/D/attack_voice/README.md)
