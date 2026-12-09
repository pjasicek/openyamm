# Time Stop: an instant creation and a better-fitting sound (brief, 2026-12-09)

The user, after playing Time Stop: the stop takes effect at once (good), but the purple creation "animation" takes
about 1.5 s, so it is not apparent that time stopped; it should be much faster. And "some better fitting sound for
the time stop effect".

## The new timing (C++, done by the main session)

`game/fx/TimeStopScreenEffect.h`: `TimeStopCastImpactSeconds` goes from 1.10 to **0.12** (the flash, sigil and colour
drain land 0.12 s after the cast), `TimeStopWaveSeconds` from 0.6 to **0.35** (the drained world reaches the screen's
corners by 0.47 s). The dial settles from about 0.3 s. The shatter at the end is unchanged (`time_stop_end`, its
break at 0.55 s, stays).

## The sounds

1. `time_stop_cast` (47015), played at the cast: the moment time freezes, the impact at **0.12 s** from the file's
   start, exactly (the screen's flash is timed to it). What fits an instant freeze: a very short sucked-in lead
   (under 0.12 s; a reversed swell that cuts off), then at 0.12 s a huge, deep, punchy impact (a sub boom with a
   heavy clock-strike or deep bell-like clang inside it, a whoosh of air stopping dead), and right after it the
   world's sound stretching and dying: a tape-stop slowdown of everything (pitch sliding down, the room's noise
   dragged to a halt), a muffled low-pass closing, a frozen ringing shimmer left hanging. Length about 1.8 to 2.2 s.
   It should read as "everything STOPPED", heavy and final, not a magic sparkle. The v2 cast (rising 1.1 s swell
   first) is what the user found too slow.
2. `time_stop_loop` (47016), under the held stop: check that it fits the new cast (stillness: a deep held drone, a
   faint suspended shimmer, perhaps a very slow muffled pulse); redo it only if it clashes with the new cast.
3. Ticks (47017, 47018) and the end shatter (47019) stay unless the new cast makes them clash; say if so.

Keep the school's family tint (D) where it is natural; energy and weight come first. Same pipeline and rules as
BRIEF.md (prompts describe sounds only, no names of games or films; temp file and rename on install; review page
section with the v2 file beside the new one). Budget: what is left of the approved 10,000 credits, aim at 2,500 at
most for this. Measure the impact's position in the installed file and report it (`moments.py`-style).
