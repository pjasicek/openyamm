// Written by scripts/make_viewer.py; do not edit.
export const ROLES = [["standing", "Standing"], ["walking", "Walk"], ["run", "Run"], ["sprint", "Sprint"], ["attack_melee", "Attack, close"], ["attack_ranged", "Attack, ranged"], ["cast", "Cast"], ["hit", "Hit"], ["fidget", "Fidget"], ["dying", "Death"], ["dead", "Dead"]];
export const DATA = [
 {
  "id": "mm7_m174",
  "name": "Cleric of the Sun: installed | candidate",
  "world": "MM7",
  "look": "Left the cleric in the game today (source file of the same install, 6,305 triangles; the installer turns its two-sided faces into 6,708), right the candidate of 24 December (not installed).",
  "tiers": [
   {
    "skin": "m174_a",
    "label": "Cleric Sun A"
   },
   {
    "skin": "m174_b",
    "label": "Cleric Sun B"
   },
   {
    "skin": "m174_c",
    "label": "Cleric Sun C"
   }
  ],
  "old": {
   "url": "/level_generation/creatures/mm7_m174_opus/work/old_model/source/mm7_m174.glb",
   "scale": 148.0,
   "clips": {
    "standing": "Standing",
    "walking": "Walk2",
    "run": "Walking",
    "attack_melee": "Attack",
    "attack_ranged": "Attack",
    "cast": "Cast",
    "hit": "Hit",
    "fidget": "Fidget",
    "dying": "Death",
    "dead": "Dead"
   },
   "extra": [
    "Jog"
   ],
   "seconds": {
    "Attack": 1.1,
    "Cast": 1.3,
    "Dead": 1.0,
    "Death": 3.6333,
    "Fidget": 2,
    "Hit": 0.5,
    "Standing": 2,
    "Walking": 0.8,
    "Walk2": 1.1,
    "Jog": 0.8
   },
   "stride": {
    "walking": 1.319,
    "run": 1.395
   },
   "impact": {
    "attack_melee": 0.6,
    "attack_ranged": 0.6,
    "cast": 0.8
   },
   "attachments": [],
   "triangles": [
    6305,
    3152,
    1576,
    787
   ]
  },
  "new": {
   "url": "/level_generation/creatures/mm7_m174_opus/export/mm7_m174.glb",
   "scale": 118.7,
   "clips": {
    "standing": "Standing",
    "walking": "Walking",
    "run": "Running",
    "attack_melee": "Attack",
    "attack_ranged": "Attack",
    "cast": "Cast",
    "hit": "Hit",
    "fidget": "Fidget",
    "dying": "Death",
    "dead": "Dead"
   },
   "extra": [],
   "seconds": {
    "Attack": 1.3,
    "Cast": 1.7,
    "Dead": 0.0333,
    "Death": 1.75,
    "Fidget": 3.6,
    "Hit": 0.62,
    "Running": 0.6,
    "Standing": 3.0,
    "Walking": 0.9
   },
   "stride": {
    "walking": 1.215,
    "run": 1.62
   },
   "impact": {
    "attack_melee": 0.6,
    "attack_ranged": 0.6,
    "cast": 0.8
   },
   "attachments": [],
   "triangles": [
    11732,
    4795,
    2249,
    1299
   ]
  },
  "pictures": [
   [
    "/level_generation/creatures/mm7_m174_opus/review/stopb/game_close.png",
    "In the game: candidate above, today below"
   ],
   [
    "/level_generation/creatures/mm7_m174_opus/review/stopb/game_faces.png",
    "Masks of the three colours"
   ],
   [
    "/level_generation/creatures/mm7_m174_opus/review/stopb/turnaround.png",
    "All sides"
   ],
   [
    "/level_generation/creatures/mm7_m174_opus/review/stopb/attack.png",
    "Attack"
   ]
  ]
 }
];
