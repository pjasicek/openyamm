# Kore weather looks (lane T)

[`flakes.yml`](flakes.yml): Kore's flake looks, merged by lane W's build into `worlds/kore/rendering/weather/weather.yml`
beside the maps' entries it writes (`always: ash`, `ash_look: <name>`, `peak`, `hold_time`, `until_qbit`, `then`;
ENGINE_WORK.md W-1). A world cannot change `snow` or `ash` themselves, so each look has its own name. First version
2026-12-05 (T0-2); checked in the game with `weather ash medium` on a map whose entry names the look.

| Look | What | Peak (the map entry's) | Used by |
| --- | --- | --- | --- |
| `kr_petals` | pale pink discs, slow, swaying wide; no haze | 0.35 | Firstleaf until 121060 |
| `kr_leaves` | amber and red discs, a little faster, tumbling; no haze | 0.3 | Lastleaf until 121060 |
| `kr_air_snow` | white, fast, in a hard wind; no haze | 0.25 | an outdoor test of the Rind's snow only; never a deck's weather (`kr_p1.odm` takes `kr_petals` as Firstleaf does); `kr_rind.blv` (an open-sky BLV) takes the engine's snow |

Flakes are soft discs drawn by the snow shader; if discs do not read as petals and leaves, a textured flake is lane
E's small shader item (W-4). After the ending: Firstleaf takes rain and a first thunderstorm, Lastleaf the engine's
snow (lane W's `then` stages).
