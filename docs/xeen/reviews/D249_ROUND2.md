# D-249 round 2: the majority composite (2026-12-10)

Three deciders answered `D249_BRIEF.md`. This is the composite of their majorities. Each decider answers per point
ACCEPT or OBJECT (one line why), and votes on the two open points (Q4, Q5).

A fact that came up: **v3.14 (tagged 2026-12-10) ships the Xeen world with 12500 Xeen Slayer Sword (Iron Feather skin,
1x6 inventory footprint) and 12530 "Wyrmfang"** (the Megadragon's hoard blade). Saved games may hold either.

1. **Q1 weapons:** decider 1's table.
   - It is the row majority: decider 2's table is the same except Katana II-IV and the Steel Naginata's like, and there
     decider 3 agrees with decider 1.
   - Equip: Weapon2 for axes, swords and staves; Weapon1or2 for glaives and naginatas; Weapon for katanas.
   - Like: the nearest average damage (glaives and naginatas on the halberds). Value: linear in average damage.
     Tier: the like's. Weights: k = 1 family means.
   - Rows: Bardiche 150/1, Steel 450/3, Elite 900/4, Royal 1290/4; Flamberge 600/3, 800/4, 1000/4; Glaive 100/1,
     290/2, 490/3, 830/4; Katana 140/2, Tempered 200/3, Warrior's 400/4, Master 500/4, Imperial 990/6; Naginata
     170/2, 430/3, 620/4, 1050/5; staves 40/2, 200/3, 300/4, 500/5.
2. **Q2:** a Staff (3/3), named **"Three-Section Staff"** (2/3).
3. **Q3:** the contributor's numbers (3/3).
   - Likes: Sundering and Wyrmfang 1632; Axiom and Inferno 810; Tidebreaker and Silverbough 1640; Destiny 20;
     Scorpion and Tranquility 49; Cataclysm 865.
   - Engine:
     - a new item-effect column **`elemental_damage`** ("Element:min-max", rolled per hit through
       `forEachAttackElementalDamage`);
     - an `earth` field in `ElementalDamageBonuses`;
     - Energy is Light, Poison is Body;
     - a new flag `InsanityImmunity`.
4. **Q4 (open; vote A or B):**
   - A: rename the shipped 12530 to **Emberbrand** (deciders 1 and 2; decider 1 proposed Emberwave). The new relic keeps
     Wyrmfang.
   - B: rename the new relic to **Wyrmcleaver** (decider 3; 12530 is shipped).
   - **Inferno** keeps its name (2/3).
5. **Q5 (open; vote A or B):** 12500 takes the contributor's picture, its stats unchanged (3/3).
   - A: box 120x464 (2x7; deciders 1 and 2).
   - B: box **90x378**, keeping Iron Feather's 1x6 footprint, so a saved inventory never gets overlapping items
     (decider 3).
6. **Q6:**
   - Quest gives:
     - Silverbough: Tito at Q-C18.
     - Tidebreaker: Medin at Q-C13, replacing its `{treasure: 3}`.
     - Scorpion: the `xenoc` death hook, Q-D14 (2/3).
     - Sundering: Bosco at Q-D17's Chalice hand-in.
     - Axiom: Corak at M32.
     - Destiny: Roland at M39.
   - Held chests at the next rebuild (2/3 each):
     - ART-5 Cataclysm, XD-12, Darzog's study;
     - ART-6 Tranquility, XD-17;
     - ART-7 Inferno, the P1 Fire test;
     - ART-8 Wyrmfang, FD-04's top chest.
7. **Q7:** ids (2/3).
   - Artifacts 12814-12823 in Q3's order; Plunder reserved at 12824.
   - Weapons in blocks of ten: 12830 bardiches, 12840 flamberges, 12850 glaives, 12860 katanas, 12870 naginatas,
     12880 staves.
   - Slings reserved at 12890.
8. **Q8:** inventory boxes, x2 px.
   - Box sizes:
     - bardiche 150x532 (2/3);
     - flamberge 120x464 (3/3);
     - glaive and naginata **134x576**, the composite (150, 134 and 114 proposed; every one is 2x9);
     - katana 90x368 (2/3 on 90; 368 is the engine longsword);
     - staff 154x576 (2/3).
   - Grips set by hand from engine captures on doll types 0-4.
   - Ground models:
     - Meshy, 15 models (2/3): the 10 ladder helms and boots, Tidebreaker, Silverbough, Amberbark, Astral Conduit and
       Cataclysm. That is 75 credits, which makes 400 of the 450 lease.
     - The Three-Section Staff on the `nunchakas` builder extended to three rods in a line (2/3).
     - The other weapons on `auto_weapon`.
     - The five plates as relief.
