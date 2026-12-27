// Written by build_leadc.py; do not edit.
export const ROLES = [["standing", "Standing"], ["walking", "Walk"], ["run", "Run"], ["sprint", "Sprint"], ["attack_melee", "Attack, close"], ["attack_ranged", "Attack, ranged"], ["cast", "Cast"], ["hit", "Hit"], ["fidget", "Fidget"], ["dying", "Death"], ["dead", "Dead"]];
export const DATA = [
 {
  "id": "mm8_m432",
  "name": "Dark elf warrior",
  "world": "MM8",
  "look": "Not installed. New, stronger attack and closed shoulders since 25 December. Known: after the blow he looks past you for a moment; when he lies dead, his head rests on his arm, about 10 cm above the ground.",
  "tiers": [
   {
    "skin": "m432_a",
    "label": "Dark Elf Warrior A"
   },
   {
    "skin": "m432_b",
    "label": "Dark Elf Warrior B"
   },
   {
    "skin": "m432_c",
    "label": "Dark Elf Warrior C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/mm8_m432_opus/work/before_install/assets_source/mm8_m432.glb",
   "scale": 120.3479285988,
   "clips": {
    "standing": "Standing",
    "walking": "Walk2",
    "run": "Jog",
    "sprint": "Running",
    "attack_melee": "Attack",
    "attack_ranged": "Attack",
    "cast": "Attack",
    "hit": "Hit",
    "fidget": "Fidget",
    "dying": "Death",
    "dead": "Dead"
   },
   "extra": [
    "Cast",
    "Walking"
   ],
   "seconds": {
    "Attack": 1.8333,
    "Cast": 1.6667,
    "Dead": 1.0,
    "Death": 2.4,
    "Fidget": 2,
    "Hit": 0.6,
    "Running": 0.6,
    "Standing": 2,
    "Walking": 1.3667,
    "Walk2": 0.92,
    "Jog": 0.65
   },
   "stride": {
    "walking": 1.9152,
    "run": 2.6637,
    "sprint": 3.509
   },
   "impact": {
    "attack_melee": 0.973,
    "attack_ranged": 0.973,
    "cast": 0.973
   },
   "attachments": [
    {
     "url": "../../../../level_generation/creatures/mm8_m432_opus/work/before_install/assets_source/mm8_m432_sword.glb",
     "node": "Socket_Sword"
    }
   ],
   "triangles": [
    8253,
    4126,
    2063,
    1032
   ]
  },
  "new": {
   "url": "../../../../level_generation/creatures/mm8_m432_opus/export/mm8_m432.glb",
   "scale": 143.97,
   "clips": {
    "standing": "Standing",
    "walking": "Walking",
    "run": "Running",
    "sprint": "Sprint",
    "attack_melee": "Attack",
    "attack_ranged": "Attack",
    "cast": "Cast",
    "hit": "Hit",
    "fidget": "Fidget",
    "dying": "Death",
    "dead": "Dead"
   },
   "extra": [
    "Jog",
    "Walk2"
   ],
   "seconds": {
    "Attack": 1.6,
    "Cast": 1.6,
    "Dead": 1.0,
    "Death": 2.0,
    "Fidget": 2.6,
    "Hit": 0.6667,
    "Running": 0.6667,
    "Sprint": 0.5333,
    "Standing": 3.0,
    "Walking": 0.9667,
    "Walk2": 0.9667,
    "Jog": 0.6667
   },
   "stride": {
    "walking": 1.62,
    "run": 2.5,
    "sprint": 2.72
   },
   "impact": {
    "attack_melee": 0.57,
    "attack_ranged": 0.57,
    "cast": 0.57
   },
   "attachments": [
    {
     "url": "../../../../level_generation/creatures/mm8_m432_opus/export/mm8_m432_sword_opus.glb",
     "node": "Sword"
    }
   ],
   "triangles": [
    11810,
    3449,
    1399,
    799
   ]
  },
  "pictures": [
   [
    "../../../../level_generation/creatures/mm8_m432_opus/review/stopb/game_tiers_sprites.png",
    "All three beside the sprites"
   ],
   [
    "../../../../level_generation/creatures/mm8_m432_opus/review/stopb/game_close.png",
    "In the game: close"
   ],
   [
    "../../../../level_generation/creatures/mm8_m432_opus/review/stopb/game_fight.png",
    "In the game: fight"
   ]
  ]
 },
 {
  "id": "mm7_m410",
  "name": "Thief",
  "world": "MM7",
  "look": "Not installed. New dagger attack. Known: when he stands right in front of you, hand and dagger are below the picture at the hit.",
  "tiers": [
   {
    "skin": "m410_a",
    "label": "Thief A"
   },
   {
    "skin": "m410_b",
    "label": "Thief B"
   },
   {
    "skin": "m410_c",
    "label": "Thief C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/mm7_m410_opus/work/before_install/assets_source/mm7_m410.glb",
   "scale": 112.3,
   "clips": {
    "standing": "Standing",
    "walking": "Walking",
    "run": "Jog",
    "sprint": "Sprint",
    "attack_melee": "Attack",
    "attack_ranged": "Attack",
    "hit": "Hit",
    "fidget": "Fidget",
    "dying": "Death",
    "dead": "Dead"
   },
   "extra": [
    "Running"
   ],
   "seconds": {
    "Attack": 1.6333,
    "Dead": 1.0,
    "Death": 2.2,
    "Fidget": 2,
    "Hit": 0.5,
    "Running": 0.7333,
    "Standing": 3,
    "Walking": 1,
    "Jog": 0.74,
    "Sprint": 0.6
   },
   "stride": {
    "walking": 1.863,
    "run": 3.2109,
    "sprint": 4.3333
   },
   "impact": {
    "attack_melee": 0.92,
    "attack_ranged": 0.92
   },
   "attachments": [
    {
     "url": "../../../../level_generation/creatures/mm7_m410_opus/work/before_install/assets_source/mm7_m410_dagger.glb",
     "node": "Dagger"
    }
   ],
   "triangles": [
    9077,
    4537,
    2269,
    1135
   ]
  },
  "new": {
   "url": "../../../../level_generation/creatures/mm7_m410_opus/export/mm7_m410.glb",
   "scale": 112.3,
   "clips": {
    "standing": "Standing",
    "walking": "Walking",
    "run": "Jog",
    "sprint": "Sprint",
    "attack_melee": "Attack",
    "attack_ranged": "Attack",
    "hit": "Hit",
    "fidget": "Fidget",
    "dying": "Death",
    "dead": "Dead"
   },
   "extra": [
    "Running"
   ],
   "seconds": {
    "Attack": 1.8667,
    "Dead": 1.0,
    "Death": 2.0333,
    "Fidget": 2.7,
    "Hit": 0.5667,
    "Jog": 0.8,
    "Sprint": 0.5,
    "Standing": 3.0,
    "Walking": 1.0,
    "Running": 0.8
   },
   "stride": {
    "walking": 1.66,
    "run": 3.1,
    "sprint": 3.35
   },
   "impact": {
    "attack_melee": 0.767,
    "attack_ranged": 0.767
   },
   "attachments": [
    {
     "url": "../../../../level_generation/creatures/mm7_m410_opus/export/mm7_m410_dagger_opus.glb",
     "node": "Dagger"
    },
    {
     "url": "../../../../level_generation/creatures/mm7_m410_opus/export/mm7_m410_dagger_opus.glb",
     "node": "Dagger_Sheathed"
    }
   ],
   "triangles": [
    11267,
    3900,
    1500,
    840
   ]
  },
  "pictures": [
   [
    "../../../../level_generation/creatures/mm7_m410_opus/review/stopb/game_close.png",
    "In the game: close"
   ],
   [
    "../../../../level_generation/creatures/mm7_m410_opus/review/stopb/game_fight.png",
    "In the game: fight"
   ],
   [
    "../../../../level_generation/creatures/mm7_m410_opus/review/stopb/game_faces.png",
    "In the game: faces"
   ]
  ]
 },
 {
  "id": "mm7_m222",
  "name": "Soldier woman",
  "world": "MM7",
  "look": "Not installed. New attack since 25 December: both hands over the helmet, the whole body drives a deep cut. Known: for a moment in the death the shoulder plate cuts into the sleeve; the helmet looks dull in the dark.",
  "tiers": [
   {
    "skin": "m222_a",
    "label": "Fighter Chain A"
   },
   {
    "skin": "m222_b",
    "label": "Fighter Chain B"
   },
   {
    "skin": "m222_c",
    "label": "Fighter Chain C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/mm7_m222_opus/work/before_install/assets_source/mm7_m222.glb",
   "scale": 96.0,
   "clips": {
    "standing": "Standing",
    "walking": "Walk2",
    "run": "Jog",
    "sprint": "Sprint",
    "attack_melee": "Attack",
    "attack_ranged": "Attack",
    "hit": "Hit",
    "fidget": "Fidget",
    "dying": "Death",
    "dead": "Dead"
   },
   "extra": [
    "Running",
    "Walking"
   ],
   "seconds": {
    "Attack": 1.8,
    "Dead": 1.0,
    "Death": 2.2,
    "Fidget": 2.3667,
    "Hit": 0.5,
    "Running": 0.7333,
    "Standing": 3,
    "Walking": 1.1667,
    "Walk2": 0.88,
    "Jog": 0.72,
    "Sprint": 0.58
   },
   "stride": {
    "walking": 1.8373,
    "run": 3.3105,
    "sprint": 4.3626
   },
   "impact": {
    "attack_melee": 1.063,
    "attack_ranged": 1.063
   },
   "attachments": [
    {
     "url": "../../../../level_generation/creatures/mm7_m222_opus/work/before_install/assets_source/mm7_m222_sword.glb",
     "node": "Sword"
    }
   ],
   "triangles": [
    8020,
    4010,
    2005,
    1001
   ]
  },
  "new": {
   "url": "../../../../level_generation/creatures/mm7_m222_opus/export/mm7_m222.glb",
   "scale": 96.0,
   "clips": {
    "standing": "Standing",
    "walking": "Walking",
    "run": "Running",
    "sprint": "Sprint",
    "attack_melee": "Attack",
    "attack_ranged": "Attack",
    "hit": "Hit",
    "fidget": "Fidget",
    "dying": "Death",
    "dead": "Dead"
   },
   "extra": [
    "Jog",
    "Walk2"
   ],
   "seconds": {
    "Standing": 3.0,
    "Walking": 0.74,
    "Running": 0.62,
    "Sprint": 0.56,
    "Attack": 1.6,
    "Hit": 0.8,
    "Fidget": 3.2,
    "Death": 1.6,
    "Dead": 1.0,
    "Walk2": 0.74,
    "Jog": 0.62
   },
   "stride": {
    "walking": 1.619,
    "run": 2.999,
    "sprint": 3.7
   },
   "impact": {
    "attack_melee": 0.77,
    "attack_ranged": 0.77
   },
   "attachments": [
    {
     "url": "../../../../level_generation/creatures/mm7_m222_opus/export/mm7_m222_sword_opus.glb",
     "node": "Sword"
    }
   ],
   "triangles": [
    11887,
    3399,
    1349,
    789
   ]
  },
  "pictures": [
   [
    "../../../../level_generation/creatures/mm7_m222_opus/review/stop_b/beside_sprite.png",
    "Beside the sprite"
   ],
   [
    "../../../../level_generation/creatures/mm7_m222_opus/review/stop_b/game_old_new.png",
    "In the game: old and new"
   ],
   [
    "../../../../level_generation/creatures/mm7_m222_opus/review/stop_b/game_fight.png",
    "In the game: fight"
   ]
  ]
 },
 {
  "id": "mm8_m456",
  "name": "Dragon hunter",
  "world": "MM8",
  "look": "Not installed. New attack since 25 December: arm clear of the face, cut carries through to his right. Known: very close up the green patches look a little like camouflage.",
  "tiers": [
   {
    "skin": "dragon_hunter_a",
    "label": "Dragon Hunter A"
   },
   {
    "skin": "dragon_hunter_b",
    "label": "Dragon Hunter B"
   },
   {
    "skin": "dragon_hunter_c",
    "label": "Dragon Hunter C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/mm8_m456_opus/work/before_install/assets_source/mm8_m456.glb",
   "scale": 116.61049380213039,
   "clips": {
    "standing": "Standing",
    "walking": "Walking",
    "run": "Jog",
    "sprint": "Sprint",
    "attack_melee": "Attack",
    "attack_ranged": "Attack",
    "hit": "Hit",
    "fidget": "Fidget",
    "dying": "Death",
    "dead": "Dead"
   },
   "extra": [
    "Running"
   ],
   "seconds": {
    "Attack": 0.8,
    "Dead": 1,
    "Death": 3.6333,
    "Fidget": 2.8333,
    "Hit": 0.5,
    "Running": 0.7333,
    "Standing": 3,
    "Walking": 1,
    "Jog": 0.72,
    "Sprint": 0.6
   },
   "stride": {
    "walking": 1.7252301227500526,
    "run": 3.2029,
    "sprint": 4.2567
   },
   "impact": {
    "attack_melee": 0.436,
    "attack_ranged": 0.436
   },
   "attachments": [
    {
     "url": "../../../../level_generation/creatures/mm8_m456_opus/work/before_install/assets_source/mm8_m456_sword.glb",
     "node": "Sword"
    }
   ],
   "triangles": [
    10151,
    5525,
    2538,
    1269
   ]
  },
  "new": {
   "url": "../../../../level_generation/creatures/mm8_m456_opus/export/mm8_m456_opus.glb",
   "scale": 111.76,
   "clips": {
    "standing": "Standing",
    "walking": "Walking",
    "run": "Running",
    "sprint": "Sprint",
    "attack_melee": "Attack",
    "attack_ranged": "Attack",
    "hit": "Hit",
    "fidget": "Fidget",
    "dying": "Death",
    "dead": "Dead"
   },
   "extra": [
    "Jog"
   ],
   "seconds": {
    "Attack": 1.6,
    "Dead": 1.0,
    "Death": 2.1,
    "Fidget": 3.0,
    "Hit": 0.9,
    "Running": 0.6667,
    "Sprint": 0.5333,
    "Standing": 3.0,
    "Walking": 0.9667,
    "Jog": 0.6667
   },
   "stride": {
    "walking": 1.6,
    "run": 3.205,
    "sprint": 4.03
   },
   "impact": {
    "attack_melee": 0.6,
    "attack_ranged": 0.6
   },
   "attachments": [
    {
     "url": "../../../../level_generation/creatures/mm8_m456_opus/export/mm8_m456_sword_opus.glb",
     "node": "Sword"
    }
   ],
   "triangles": [
    10073,
    3699,
    1380,
    799
   ]
  },
  "pictures": [
   [
    "../../../../level_generation/creatures/mm8_m456_opus/review/stopb/sprite_old_new.png",
    "Sprite, before the repaint, now"
   ],
   [
    "../../../../level_generation/creatures/mm8_m456_opus/review/stopb/game_close.png",
    "In the game: new above, installed below"
   ],
   [
    "../../../../level_generation/creatures/mm8_m456_opus/review/stopb/game_fight.png",
    "In the game: fight (before the repaint)"
   ]
  ]
 },
 {
  "id": "mm8_m460",
  "name": "Cleric of the Sun",
  "world": "MM8",
  "look": "Not installed. New face, staff arm, strike and cast since 25 December. The robe no longer trembles. Known: in the run a front corner of the hem lifts for a moment.",
  "tiers": [
   {
    "skin": "m460_a",
    "label": "Cleric (human male) A"
   },
   {
    "skin": "m460_b",
    "label": "Cleric (human male) B"
   },
   {
    "skin": "m460_c",
    "label": "Cleric (human male) C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/mm8_m460_opus/work/before_install/assets_source/mm8_m460.glb",
   "scale": 110.6059210330404,
   "clips": {
    "standing": "Standing",
    "walking": "Walking",
    "run": "Jog",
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
    "Attack": 2.7,
    "Cast": 2.7,
    "Dead": 1,
    "Death": 2,
    "Fidget": 2.4,
    "Hit": 0.6,
    "Standing": 2,
    "Walking": 0.8,
    "Jog": 0.62
   },
   "stride": {
    "walking": 1.523,
    "run": 1.805
   },
   "impact": {
    "attack_melee": 1.278,
    "attack_ranged": 1.278,
    "cast": 1.35
   },
   "attachments": [
    {
     "url": "../../../../level_generation/creatures/mm8_m460_opus/work/before_install/assets_source/mm8_m460_staff.glb",
     "node": "Staff"
    }
   ],
   "triangles": [
    7645,
    3821,
    1911,
    956
   ]
  },
  "new": {
   "url": "../../../../level_generation/creatures/mm8_m460_opus/export/mm8_m460.glb",
   "scale": 104.9,
   "clips": {
    "standing": "Standing",
    "walking": "Walking",
    "run": "Jog",
    "attack_melee": "Strike",
    "attack_ranged": "Attack",
    "cast": "Cast",
    "hit": "Hit",
    "fidget": "Fidget",
    "dying": "Death",
    "dead": "Dead"
   },
   "extra": [],
   "seconds": {
    "Attack": 1.5,
    "Cast": 2.7,
    "Dead": 1.0,
    "Death": 2.4,
    "Fidget": 2.7,
    "Hit": 0.7,
    "Jog": 0.6,
    "Standing": 3.0,
    "Strike": 1.36,
    "Walking": 0.86
   },
   "stride": {
    "walking": 1.247,
    "run": 1.8
   },
   "impact": {
    "attack_melee": 0.57,
    "attack_ranged": 0.58,
    "cast": 1.43
   },
   "attachments": [
    {
     "url": "../../../../level_generation/creatures/mm8_m460_opus/export/mm8_m460_staff_opus.glb",
     "node": "Staff"
    }
   ],
   "triangles": [
    10800,
    3399,
    1443,
    873
   ]
  },
  "pictures": [
   [
    "../../../../level_generation/creatures/mm8_m460_opus/review/B_tiers_beside_sprites.png",
    "All three beside the sprites"
   ],
   [
    "../../../../level_generation/creatures/mm8_m460_opus/review/B_ingame_close.png",
    "In the game: new above, installed below"
   ],
   [
    "../../../../level_generation/creatures/mm8_m460_opus/review/B_ingame_strike.png",
    "In the game: staff strike (before the repaint)"
   ]
  ]
 }
];
