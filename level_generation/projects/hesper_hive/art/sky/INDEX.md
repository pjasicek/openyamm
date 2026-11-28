# Hesper skies

Cinder Reach has a low ash ceiling, a dull sulphur band over the distant hills and a dim red sun in the west. The fixed sun direction is 171° azimuth and 12° elevation in game coordinates. The Cinder bake uses the same direction.

| Preset | View from Cinder Reach |
| --- | --- |
| `hh_cinder` | Oxblood cloud undersides and charcoal ash, a 5.1° red sun and a distant ring of smoke columns. On the infested planet the night is starless. |
| `hh_creep` | Violet-maroon spore haze with a sickly sun. |
| `hh_brim` | Dark red-brown storm banks with sulphur-yellow openings. |
| `hh_crown` | A 5.6° black eclipse surrounded by an ember corona. |
| `hh_cinder_cleansed` | Amber-to-violet light, broken cloud streaks and the first stars. |

The [native sky sheet](../../../../../output/hesper_hive/review/calibration/r1-skies.jpg) compares the five skies at 10:00 and Cinder Reach at 22:00. The camera stays fixed throughout.

## Source and installation

Run `art/tools/hh_sky.py prepare` for the horizon rings and the painted cloud layer, `cook` for their BC7 textures, and `write` for the presets in `sky.yml`. The raw masters are in `art/sky/raw/`. The ring textures use a single level. The ash ceiling wraps in two directions and has a full mip chain. The project build installs them together under `worlds/hesper/rendering/sky/`.

The world sky file maps `hh_cinder.odm` to the infested Cinder theme. The cleansing QBit 120060 selects the cleansed theme. Ash fall and airborne embers use the Hesper weather package. The exposed hot rock along the lava banks has its own local emitters.

## Map 2, Vharakesh (lane V-T)

Three stages (H-70), all with one fixed sun: 46° azimuth (north-east, over the Crown seen from the Gap mouth) and 22°
elevation, `sun_direction` [0.644076, 0.66696, 0.374607]. Lane V-O bakes Vharakesh with that direction.

| Preset / theme | Stage | Look (paintings s1-s3) |
| --- | --- | --- |
| `hh_vhar_storm` | default | purple-black storm clouds lit red from below, a narrow red lava glow on the horizon, the black eclipsed sun (4.6°, `eclipse: true`) with a thin ember corona; the disc stays at night |
| `hh_crown_eclipse` | Ward III broken | the storm gone: crimson sky (almost no green, which had turned it orange-brown) darkening to a deep red zenith, thin dark streaks, a 6.8° black sun in a tight bright ember ring (also D11's open sky in its plan); judged against s2 in `output/hesper_hive/V-T/ecl-final.jpg` (the painting's corona rays are beyond the sky shader) |
| `hh_vhar_cleansed` | End the Brood (120060) | violet dusk, amber band over the Crown, orange-lit cloud streaks, the first stars (the same look as map 1's) |

Map 1's `hh_cinder_cleansed` and `hh_vhar_cleansed` share one look (`CLEANSED_LOOK` in `hh_sky.py`), pushed towards
the finale painting o06 (violet zenith, amber horizon band, stars); each keeps its own map's sun.

The map rule: `hh_vharakesh.odm` and the open-sky dungeons `hh_d10.blv` to `hh_d14.blv` use theme `hh_vhar_storm`,
`when_qbit` 120071 (Ward III, lane V-W's bit to set) -> `hh_crown_eclipse`, 120060 -> `hh_vhar_cleansed` (the last
matching rule wins). No `evt.SetOutdoorSky` is needed; the sky re-reads the rule when a quest bit changes. If V-W
prefers another Ward III bit, change `WARD3_QBIT` in `hh_sky.py` and run `write`.

The horizon rings are slice 1's: storm `hh_ring_brim`, eclipse `hh_ring_crown`, cleansed `hh_ring_cleansed`.
Captures (painting | game, same sky preset on Kreegfall): `output/hesper_hive/V-T/sky-final.jpg`.
