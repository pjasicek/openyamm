# Lane V-Q staged: Kreegfall's refill (DECISIONS H-79)

Not applied. `build.py` copies `world/` into the shared root, so an early edit would reach every lane's next build.
Apply it with the V-Q checklist (lanes/V-Q.md, step 3).

| File | Change |
| --- | --- |
| `maps.yml.patch` (`world/source/maps.yml`) | Kreegfall loses `refill_days: 0` and takes the default 672 days, MM's normal timer, as every other Hesper map but D14 (and the frozen Cinder Reach). |
| `hesper_common.lua.patch` | `Hesper.keepDead()`, called from the arrival hook on every Hesper load, replaces the old pods-only block. Living actors the QBits say are finished move to monster group 999, which is hidden. These are bosses whose Directive or kill is done (any map); pods, Shelf pods and brood hearts whose bit is set; the group of a done `group_killed` Directive (Beachhead 1, Silence the Guns 60); Hesper monsters in a done `area_cleared` box (the Gap fort); and `Hesper.KEEP_DEAD` (Ashgate's group 43 after Raze Ashgate, the Creep beacon's group 44, D10's lightning turrets after Ward III). Corpses stay, and nothing dies again, so there is no loot, kill hook or experience. |
| `hesper_crown.lua.patch` | `Hesper.hornholtMuster` does nothing once Annihilate Hornholt is done, so a Vharakesh refill leaves the respawned garrison as placed, hidden. The muster flag is a map variable, which a refill resets. |
| `tests/vq_kreegfall_refill.yml` | Written by `tools/gen_campaign.py`. Finish Beachhead, Raze Ashgate, the Creep beacon, Ashjaw, the pods and the Gap fort, and kill three far control actors. Wait 673 days in D01 and return: the controls stand again, and everything finished is hidden with its bits set. A night return without a refill keeps Ashjaw hidden through Kreegfall's night event, and so does a save and load. Without the patches it fails at the controls (no refill) or at the first `hidden` assert. |

`new/` holds the three files as they would be after the patches. The patches are made against `world/` as of
2026-11-26 10:09, with KI2's patches already applied. Check them with `patch -p1 --dry-run < lanes/V-Q/staged/<file>`
from the project directory, all clean on 2026-11-26.

## Why hiding and not killing

`evt.KillMapActor` exists only indoors (the outdoor world has no `killMapActor`). It would also drop fresh loot and
corpses after every refill. Hiding a group is what the pods already did. A plain group hide is not enough on its own:
Kreegfall's night event (`evt:195`, `SetMonGroupBit(41, Invisible, 0)`) shows Ashjaw's group again on every night
load. The world applies per-actor and group reassignments (`actorIdGroupOverrides`, `actorGroupOverrides`) before
group bits, both outdoors and indoors. So an actor moved to group 999 no longer answers to its old group's events.
Both reassignments are saved (SaveGame.cpp) and dropped with the rest of the map state at the next refill, when the
hook moves the fresh actors again. No Hesper scene uses group 999 (the highest is 171, on Vharakesh). No other world
calls `evt.SetMonsterGroup` or `evt.ChangeGroupToGroup`, so the refill scenario is their first test.

## What a refill still resets (MM's normal behaviour, left as it is)

A refill discards the map's saved event state. That means map variables, decoration sprites and doors. On Kreegfall
the burnt brood tents stand again (cosmetic: Raze Ashgate stays done), the imp vents spit again, and the pylon's
`pylon_restored` resets. The ichor casks (`hh_cask_<cog>` map variables) also fill again, as MM6 barrels do under
Standard rules. Open questions for the orchestrator are in lanes/V-Q.md.
