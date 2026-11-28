# Implant evolution: merged draft for convergence (2026-11-25)

Built by the orchestrator from three independent decider rulings (majority on each point). Deciders: accept, or name
the smallest change you need and why.

**(a) Kills.** A kill counts when the party is credited with it (the existing party-kill/XP path), whoever struck it,
on any map in any world. Each counts 1; Hesper bosses and uniques count 10. A kill credits every implant fitted in an
open socket of a member who is not dead, stoned or eradicated.

**(b) Thresholds** (world `implants` table; MAW multiplies by `implants.evolve_factor` in Hesper's MAW balance file,
default 1.6, a dial after the first MAW run):
- Default: II at 120, III at 400.
- Implants first found on map 2 and every Neural-socket implant: II at 80, III at 250, so late implants still reach III.

**(c) A stage.** Effect level = Implants skill level (or MAW's H-50 capped effect level) × stage factor (I 1×, II 1.5×,
III 2×), rounded down last. Per-level lines, including per-level mastery lines, scale; flag lines don't and keep their
mastery gate. Stage III also adds one fixed line (table). Hard caps apply after the factor.

**(d) State and display.** The kill count lives on the item (a new saved InventoryItem field; sockets hold the item, not
only its id; one save-version bump; co-op item codec). The stage is computed from the count, so retuned thresholds
re-stage existing implants. Counting pauses while the implant is out of an open socket; nothing resets. The name has
the suffix (I, II, III); the inspect line reads "Kills: 87 / 120 to II", then "Fully evolved"; evolving shows a status
line and plays a sound. The socket's ring is tinted by stage inside the overlay's own draw (no extra per-frame cost);
no glow elsewhere.

**(e) The 12** (Ichor Filter dropped; amounts are a balance dial, H-41):

| Implant | Socket | Per level | Mastery line | Stage III adds | Engine |
| --- | --- | --- | --- | --- | --- |
| Neural Loom | Cranial | +2 Int and Per | M: +1 SP per 10 s | +1 SP per 10 s more | exists |
| Soul Wick | Cranial | +1 SP per 10 s | M: SP regen doubled when no enemy is near | +25 % total SP regen | small (pct column, calm flag covers SP) |
| Kreegan Heart | Cardiac | +1 HP per 10 s | M: doubled when no enemy is near (H-48) | +25 % total HP regen | small (pct column) |
| Rage Gland | Cardiac | +2 Might | E: +1 melee damage per level | +5 melee damage | exists |
| Blood Siphon | Cardiac | 0.5 % of weapon damage leeched as HP (cap 15 %) | M: spell damage leeches too | a kill heals 5 % of max HP | new leech_pct (~1 day) |
| Ember Lattice | Dermal | +3 fire resistance | M: lava and meteor burns halved | +10 to the four elemental resistances | exists |
| Chitin Graft | Dermal | +2 AC | GM: no knockback | +10 Endurance | exists |
| Mirror Carapace | Dermal | 1 % chance to send a physical missile back at its shooter (cap 30 %) | M: reflected missiles deal double damage | also reflects spell bolts | new reflect (~1.5-2 days) |
| Reflex Mesh | Spinal | 1 % faster recovery | GM: immune to Paralysed | +10 Speed | exists |
| Kinetic Coil | Spinal | +5 % speed of the wearer's missiles and spells (cap 100 %) | M: +1 ranged damage per level | +10 % ranged and spell damage | new projectile_speed_pct (~0.5 day) |
| Hunter's Eye | Optic | +2 Accuracy, +1 ranged damage | M: monsters on the minimap within 2,000 | radar 4,000 | exists |
| Hive Whisper | Neural | +1 to all seven stats | GM: Kreegan of your level or lower fear you | +5 to all seven stats | exists |

Evolution itself (item field, socket storage, save bump, kill hook, suffix, inspect line, ring tint, co-op, tests):
about 2 agent-days; with the new effects about 6.
