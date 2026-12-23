// Written by build_data.py; do not edit.
export const ROLES = [["standing", "Standing"], ["walking", "Walk"], ["run", "Run"], ["sprint", "Sprint"], ["attack_melee", "Attack, close"], ["attack_ranged", "Attack, ranged"], ["cast", "Cast"], ["hit", "Hit"], ["fidget", "Fidget"], ["dying", "Death"], ["dead", "Dead"]];
export const DATA = [
 {
  "id": "mm7_m246",
  "name": "Goblin soldier",
  "world": "MM7",
  "look": "All new. Broader and heavier than the old one. You kept the original goblin once before (3 December), so compare the two. Repaired today after your notes: narrower stance, less sway, thigh out of the belly.",
  "tiers": [
   {
    "skin": "m246_a",
    "label": "Goblin A"
   },
   {
    "skin": "m246_b",
    "label": "Goblin B"
   },
   {
    "skin": "m246_c",
    "label": "Goblin C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/mm7_m246_opus/work/before_install/assets_source/worlds/mm7/models/mm7_m246.glb",
   "scale": 110.0,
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
    "Attack": 2.4,
    "Dead": 1.0,
    "Death": 2.2,
    "Fidget": 2.3667,
    "Hit": 0.5,
    "Running": 0.7333,
    "Standing": 3,
    "Walking": 1,
    "Jog": 0.76,
    "Sprint": 0.54
   },
   "stride": {
    "walking": 1.748,
    "run": 2.3131,
    "sprint": 3.7404
   },
   "impact": {
    "attack_melee": 1.1,
    "attack_ranged": 1.1
   },
   "attachments": [
    {
     "url": "../../../../level_generation/creatures/mm7_m246_opus/work/before_install/assets_source/worlds/mm7/models/mm7_m246_sword.glb",
     "node": "Sword"
    }
   ],
   "triangles": [
    8603,
    4301,
    2137,
    1068
   ]
  },
  "new": {
   "url": "../../../../assets_source/worlds/mm7/models/mm7_m246.glb",
   "scale": 110.0,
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
    "Aware",
    "Hit2",
    "Look"
   ],
   "seconds": {
    "Standing": 2.6,
    "Walking": 1.0,
    "Jog": 0.8,
    "Sprint": 0.6667,
    "Attack": 1.9,
    "Hit": 0.9,
    "Hit2": 1.1,
    "Look": 2.4,
    "Fidget": 1.6,
    "Aware": 1.6,
    "Death": 1.4,
    "Dead": 1.0
   },
   "stride": {
    "walking": 1.3035,
    "run": 2.8785,
    "sprint": 4.4423
   },
   "impact": {
    "attack_melee": 0.8,
    "attack_ranged": 0.8
   },
   "attachments": [
    {
     "url": "../../../../assets_source/worlds/mm7/models/mm7_m246_sword.glb",
     "node": "Sword"
    }
   ],
   "triangles": [
    11960,
    4773,
    2988,
    1509
   ]
  },
  "pictures": [
   [
    "../../../../level_generation/creatures/mm7_m246_opus/review/installed_old_new.png",
    "In the game: old left, new right"
   ]
  ]
 },
 {
  "id": "mm7_m442",
  "name": "Goblin woman",
  "world": "MM7",
  "look": "Broader and sturdier than the old one. New sickle attack; the old one only walked.",
  "tiers": [
   {
    "skin": "m442_aa",
    "label": "Peasant Goblin female A A"
   },
   {
    "skin": "m442_ab",
    "label": "Peasant Goblin female A B"
   },
   {
    "skin": "m442_ac",
    "label": "Peasant Goblin female A C"
   },
   {
    "skin": "m442_ba",
    "label": "Peasant Goblin female B A"
   },
   {
    "skin": "m442_bb",
    "label": "Peasant Goblin female B B"
   },
   {
    "skin": "m442_bc",
    "label": "Peasant Goblin female B C"
   },
   {
    "skin": "m442_ca",
    "label": "Peasant Goblin female C A"
   },
   {
    "skin": "m442_cb",
    "label": "Peasant Goblin female C B"
   },
   {
    "skin": "m442_cc",
    "label": "Peasant Goblin female C C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/mm7_m442_opus/work/before_install/assets_source/worlds/mm7/models/mm7_m442.glb",
   "scale": 118.8,
   "clips": {
    "standing": "Standing",
    "walking": "Walking",
    "run": "Jog",
    "attack_melee": "Walking",
    "attack_ranged": "Walking",
    "cast": "Standing",
    "hit": "Hit",
    "fidget": "Fidget",
    "dying": "Death",
    "dead": "Dead"
   },
   "extra": [],
   "seconds": {
    "Dead": 1.0,
    "Death": 2.2,
    "Fidget": 4.4667,
    "Hit": 1,
    "Standing": 3,
    "Walking": 1.1667,
    "Jog": 0.7
   },
   "stride": {
    "walking": 1.571,
    "run": 1.5766
   },
   "impact": {},
   "attachments": [
    {
     "url": "../../../../level_generation/creatures/mm7_m442_opus/work/before_install/assets_source/worlds/mm7/models/mm7_m442_sickle.glb",
     "node": "Sword"
    }
   ],
   "triangles": [
    7978,
    3987,
    1994,
    997
   ]
  },
  "new": {
   "url": "../../../../assets_source/worlds/mm7/models/mm7_m442.glb",
   "scale": 118.8,
   "clips": {
    "standing": "Standing",
    "walking": "Walking",
    "run": "Jog",
    "attack_melee": "Attack",
    "attack_ranged": "Walking",
    "cast": "Standing",
    "hit": "Hit",
    "fidget": "Fidget",
    "dying": "Death",
    "dead": "Dead"
   },
   "extra": [
    "Kick"
   ],
   "seconds": {
    "Attack": 1.7333,
    "Dead": 1.0,
    "Death": 1.5,
    "Fidget": 3.0,
    "Hit": 0.8,
    "Jog": 0.6333,
    "Kick": 1.3,
    "Standing": 4.0,
    "Walking": 1.1
   },
   "stride": {
    "walking": 1.29,
    "run": 1.47
   },
   "impact": {
    "attack_melee": 0.9
   },
   "attachments": [
    {
     "url": "../../../../assets_source/worlds/mm7/models/mm7_m442_sickle.glb",
     "node": "Sword"
    }
   ],
   "triangles": [
    11585,
    4784,
    2473,
    1640
   ]
  },
  "pictures": [
   [
    "../../../../level_generation/creatures/mm7_m442_opus/review/installed_old_new.png",
    "In the game: old left, new right"
   ],
   [
    "../../../../level_generation/creatures/mm7_m442_opus/review/face_before_after.png",
    "Face before and after the last paint"
   ]
  ]
 },
 {
  "id": "mm7_m190",
  "name": "Dwarven soldier",
  "world": "MM7",
  "look": "Beard, mail and hands are new; the axe is the old one. Calmer walk and run today.",
  "tiers": [
   {
    "skin": "m190_a",
    "label": "Dwarf A"
   },
   {
    "skin": "m190_b",
    "label": "Dwarf B"
   },
   {
    "skin": "m190_c",
    "label": "Dwarf C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/mm7_m190_opus/work/before_install/assets_source/worlds/mm7/models/mm7_m190.glb",
   "scale": 104.69,
   "clips": {
    "standing": "Standing",
    "walking": "Walk2",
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
    "Walking"
   ],
   "seconds": {
    "Attack": 1.8,
    "Dead": 1.0,
    "Death": 1.8,
    "Fidget": 2.5,
    "Hit": 0.5,
    "Running": 0.53,
    "Standing": 1.3,
    "Walking": 1.05,
    "Walk2": 0.7,
    "Sprint": 0.36
   },
   "stride": {
    "walking": 1.0751,
    "run": 1.7294,
    "sprint": 1.9465
   },
   "impact": {
    "attack_melee": 1.0,
    "attack_ranged": 1.0
   },
   "attachments": [
    {
     "url": "../../../../level_generation/creatures/mm7_m190_opus/work/before_install/assets_source/worlds/mm7/models/mm7_m190_axe.glb",
     "node": "Sword"
    }
   ],
   "triangles": [
    8535,
    4449,
    2274,
    1112
   ]
  },
  "new": {
   "url": "../../../../assets_source/worlds/mm7/models/mm7_m190.glb",
   "scale": 104.69,
   "clips": {
    "standing": "Standing",
    "walking": "Walk2",
    "run": "Running",
    "sprint": "Sprint",
    "attack_melee": "Attack",
    "attack_ranged": "Attack",
    "hit": "Hit",
    "fidget": "Fidget",
    "dying": "Death",
    "dead": "Dead"
   },
   "extra": [],
   "seconds": {
    "Attack": 1.4667,
    "Dead": 1.0,
    "Death": 1.6,
    "Fidget": 3.0,
    "Hit": 0.9,
    "Running": 0.5333,
    "Sprint": 0.4,
    "Standing": 2.6,
    "Walk2": 0.7667
   },
   "stride": {
    "walking": 0.9596,
    "run": 1.5226,
    "sprint": 1.973
   },
   "impact": {
    "attack_melee": 0.64,
    "attack_ranged": 0.64
   },
   "attachments": [
    {
     "url": "../../../../assets_source/worlds/mm7/models/mm7_m190_axe.glb",
     "node": "Sword"
    }
   ],
   "triangles": [
    11986,
    5299,
    1919,
    1300
   ]
  },
  "pictures": [
   [
    "../../../../level_generation/creatures/mm7_m190_opus/review/installed_old_new.png",
    "In the game: old left, new right"
   ]
  ]
 },
 {
  "id": "mm7_m312",
  "name": "Dwarf woman",
  "world": "MM7",
  "look": "New scissors attack. Nine looks: try them all. Eyes at a distance and the walk repaired today.",
  "tiers": [
   {
    "skin": "m312_a1",
    "label": "Peasant Dwarf FemaleA A"
   },
   {
    "skin": "m312_a2",
    "label": "Peasant Dwarf FemaleA B"
   },
   {
    "skin": "m312_a3",
    "label": "Peasant Dwarf FemaleA C"
   },
   {
    "skin": "m312_b1",
    "label": "Peasant Dwarf FemaleB A"
   },
   {
    "skin": "m312_b2",
    "label": "Peasant Dwarf FemaleB B"
   },
   {
    "skin": "m312_b3",
    "label": "Peasant Dwarf FemaleB C"
   },
   {
    "skin": "m312_c1",
    "label": "Peasant Dwarf FemaleC A"
   },
   {
    "skin": "m312_c2",
    "label": "Peasant Dwarf FemaleC B"
   },
   {
    "skin": "m312_c3",
    "label": "Peasant Dwarf FemaleC C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/mm7_m312_opus/work/before_install/assets_source/worlds/mm7/models/mm7_m312.glb",
   "scale": 73.21,
   "clips": {
    "standing": "Standing",
    "walking": "Walking",
    "run": "Jog",
    "attack_melee": "Standing",
    "attack_ranged": "Standing",
    "cast": "Standing",
    "hit": "Hit",
    "fidget": "Fidget",
    "dying": "Death",
    "dead": "Dead"
   },
   "extra": [],
   "seconds": {
    "Dead": 1.0,
    "Death": 1.3,
    "Fidget": 0.6667,
    "Hit": 0.5,
    "Standing": 2,
    "Walking": 0.8,
    "Jog": 0.62
   },
   "stride": {
    "walking": 1.6,
    "run": 2.395
   },
   "impact": {},
   "attachments": [],
   "triangles": [
    8517,
    4257,
    2128,
    1065
   ]
  },
  "new": {
   "url": "../../../../assets_source/worlds/mm7/models/mm7_m312.glb",
   "scale": 73.21,
   "clips": {
    "standing": "Standing",
    "walking": "Walking",
    "run": "Jog",
    "attack_melee": "Attack",
    "attack_ranged": "Attack",
    "cast": "Standing",
    "hit": "Hit",
    "fidget": "Fidget",
    "dying": "Death",
    "dead": "Dead"
   },
   "extra": [
    "Fidget2",
    "Fidget3",
    "Talk"
   ],
   "seconds": {
    "Standing": 2.2333,
    "Walking": 0.6667,
    "Jog": 0.4667,
    "Attack": 1.6,
    "Hit": 1.0333,
    "Fidget": 2.0333,
    "Fidget2": 2.0333,
    "Fidget3": 4.0333,
    "Talk": 2.0333,
    "Death": 1.3667,
    "Dead": 0.0333
   },
   "stride": {
    "walking": 1.0,
    "run": 1.4
   },
   "impact": {
    "attack_melee": 0.8,
    "attack_ranged": 0.8
   },
   "attachments": [],
   "triangles": [
    11843,
    4999,
    2533,
    1505
   ]
  },
  "pictures": [
   [
    "../../../../level_generation/creatures/mm7_m312_opus/review/installed_old_new.png",
    "In the game: old left, new right"
   ],
   [
    "../../../../level_generation/creatures/mm7_m312_opus/review/installed_nine_faces.png",
    "All nine faces in the game"
   ]
  ]
 },
 {
  "id": "mm7_m274",
  "name": "Sorcerer",
  "world": "MM7",
  "look": "New staff, two attacks and a cast.",
  "tiers": [
   {
    "skin": "m274_a",
    "label": "Mage A"
   },
   {
    "skin": "m274_b",
    "label": "Mage B"
   },
   {
    "skin": "m274_c",
    "label": "Mage C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/mm7_m274_opus/work/before_install/assets_source/worlds/mm7/models/mm7_m274.glb",
   "scale": 108.7,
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
    "Attack": 1.3,
    "Cast": 1.3,
    "Dead": 1.0,
    "Death": 2,
    "Fidget": 2,
    "Hit": 0.5,
    "Standing": 2,
    "Walking": 0.8,
    "Jog": 0.72
   },
   "stride": {
    "walking": 1.49,
    "run": 2.7427
   },
   "impact": {
    "attack_melee": 0.583,
    "attack_ranged": 0.583,
    "cast": 1.038
   },
   "attachments": [
    {
     "url": "../../../../level_generation/creatures/mm7_m274_opus/work/before_install/assets_source/worlds/mm7/models/mm7_m274_staff.glb",
     "node": "Staff"
    }
   ],
   "triangles": [
    8124,
    4093,
    2053,
    1027
   ]
  },
  "new": {
   "url": "../../../../assets_source/worlds/mm7/models/mm7_m274.glb",
   "scale": 108.7,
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
    "Standing": 3.0,
    "Walking": 0.8,
    "Jog": 0.6,
    "Attack": 1.4,
    "Strike": 1.4,
    "Cast": 1.6,
    "Hit": 0.7,
    "Fidget": 2.6,
    "Death": 2.3,
    "Dead": 1.0
   },
   "stride": {
    "walking": 1.294,
    "run": 1.846
   },
   "impact": {
    "attack_melee": 0.6,
    "attack_ranged": 0.533,
    "cast": 0.733
   },
   "attachments": [
    {
     "url": "../../../../assets_source/worlds/mm7/models/mm7_m274_staff_opus.glb",
     "node": "Staff"
    }
   ],
   "triangles": [
    11929,
    5489,
    2444,
    1197
   ]
  },
  "pictures": [
   [
    "../../../../level_generation/creatures/mm7_m274_opus/review/installed_old_new.png",
    "In the game: old left, new right"
   ]
  ]
 },
 {
  "id": "mm7_m170",
  "name": "Cleric of the Moon",
  "world": "MM7",
  "look": "Also the body of clerics in co-op.",
  "tiers": [
   {
    "skin": "m170_a",
    "label": "Cleric Moon A"
   },
   {
    "skin": "m170_b",
    "label": "Cleric Moon B"
   },
   {
    "skin": "m170_c",
    "label": "Cleric Moon C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/mm7_m170_opus/work/before_install/assets_source/worlds/mm7/models/mm7_m170.glb",
   "scale": 125.8,
   "clips": {
    "standing": "Standing",
    "walking": "Walk2",
    "run": "Jog",
    "attack_melee": "Attack",
    "attack_ranged": "Attack",
    "cast": "Cast",
    "hit": "Hit",
    "fidget": "Fidget",
    "dying": "Death",
    "dead": "Dead"
   },
   "extra": [
    "Walking"
   ],
   "seconds": {
    "Attack": 1.2667,
    "Cast": 1.3,
    "Dead": 1.0,
    "Death": 2,
    "Fidget": 2,
    "Hit": 0.5,
    "Standing": 2,
    "Walking": 0.8,
    "Walk2": 1.0,
    "Jog": 0.7
   },
   "stride": {
    "walking": 1.343,
    "run": 1.8
   },
   "impact": {
    "attack_melee": 0.538,
    "attack_ranged": 0.538,
    "cast": 0.801
   },
   "attachments": [],
   "triangles": [
    7179,
    3577,
    1793,
    892
   ]
  },
  "new": {
   "url": "../../../../assets_source/worlds/mm7/models/mm7_m170.glb",
   "scale": 97.0,
   "clips": {
    "standing": "Standing",
    "walking": "Walk",
    "run": "Run",
    "attack_melee": "Attack",
    "attack_ranged": "Shoot",
    "cast": "Cast",
    "hit": "Hit",
    "fidget": "Fidget",
    "dying": "Death",
    "dead": "Dead"
   },
   "extra": [],
   "seconds": {
    "Standing": 3.0,
    "Walk": 1.0,
    "Run": 0.5667,
    "Attack": 1.2,
    "Shoot": 1.2667,
    "Cast": 1.7,
    "Hit": 0.7,
    "Fidget": 3.7,
    "Death": 1.6,
    "Dead": 1.0
   },
   "stride": {
    "walking": 1.43,
    "run": 1.87
   },
   "impact": {
    "attack_melee": 0.6,
    "attack_ranged": 0.633,
    "cast": 0.833
   },
   "attachments": [],
   "triangles": [
    11937,
    5234,
    1761,
    859
   ]
  },
  "pictures": [
   [
    "../../../../level_generation/creatures/mm7_m170_opus/review/installed_old_new.png",
    "In the game: old left, new right"
   ]
  ]
 },
 {
  "id": "mm6_lch",
  "name": "Lich",
  "world": "MM6",
  "look": "In the game he nearly always casts, so you may never see the melee attack there.",
  "tiers": [
   {
    "skin": "lch_a",
    "label": "BLich A"
   },
   {
    "skin": "lch_b",
    "label": "BLich B"
   },
   {
    "skin": "lch_c",
    "label": "BLich C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/mm6_lch_opus/work/before_install/assets_source/worlds/mm6/models/mm6_lch.glb",
   "scale": 111.6,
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
    "Attack": 1.2667,
    "Cast": 1.2667,
    "Dead": 1,
    "Death": 1.3,
    "Fidget": 1.4,
    "Hit": 0.7333,
    "Standing": 2,
    "Walking": 0.8,
    "Jog": 0.7
   },
   "stride": {
    "walking": 1.588,
    "run": 2.5016
   },
   "impact": {
    "attack_melee": 0.765,
    "attack_ranged": 0.765,
    "cast": 0.723
   },
   "attachments": [],
   "triangles": [
    6290,
    3466,
    2445,
    1526
   ]
  },
  "new": {
   "url": "../../../../assets_source/worlds/mm6/models/mm6_lch.glb",
   "scale": 105.42,
   "clips": {
    "standing": "Standing",
    "walking": "Walking",
    "run": "Running",
    "attack_melee": "Attack",
    "attack_ranged": "Cast",
    "cast": "Cast",
    "hit": "Hit",
    "fidget": "Fidget",
    "dying": "Death",
    "dead": "Dead"
   },
   "extra": [],
   "seconds": {
    "Standing": 2.7,
    "Walking": 1.0667,
    "Running": 0.7333,
    "Attack": 1.5667,
    "Cast": 1.5667,
    "Hit": 1.0,
    "Fidget": 2.0,
    "Death": 1.6,
    "Dead": 1.0
   },
   "stride": {
    "walking": 1.7039,
    "run": 2.6303
   },
   "impact": {
    "attack_melee": 0.633,
    "attack_ranged": 0.633,
    "cast": 0.633
   },
   "attachments": [],
   "triangles": [
    11851,
    6299,
    2259,
    1211
   ]
  },
  "pictures": [
   [
    "../../../../level_generation/creatures/mm6_lch_opus/review/installed_old_new.png",
    "In the game: old left, new right"
   ]
  ]
 },
 {
  "id": "mm6_arc1",
  "name": "Archer woman",
  "world": "MM6",
  "look": "New head after your feedback: a younger, softer face and the old deep red bob. She tilts her head much less when running. Close up, there are tiny dark spots at the corners of the mouth.",
  "tiers": [
   {
    "skin": "arc1_a",
    "label": "BArcher A"
   },
   {
    "skin": "arc1_b",
    "label": "BArcher B"
   },
   {
    "skin": "arc1_c",
    "label": "BArcher C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/mm6_arc1_opus/work/before_install/assets_source/worlds/mm6/models/mm6_arc1.glb",
   "scale": 106.382287,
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
    "Attack": 1.1556,
    "Cast": 1.1556,
    "Dead": 1.0,
    "Death": 1.0333,
    "Fidget": 2.0,
    "Hit": 0.5,
    "Standing": 2.0,
    "Walking": 0.8,
    "Jog": 0.74
   },
   "stride": {
    "walking": 0.866,
    "run": 2.1358
   },
   "impact": {
    "attack_melee": 0.8,
    "attack_ranged": 0.8,
    "cast": 0.8
   },
   "attachments": [
    {
     "url": "../../../../level_generation/creatures/mm6_arc1_opus/work/before_install/assets_source/worlds/mm6/models/mm6_arc1_bow.glb",
     "node": "Bow"
    },
    {
     "url": "../../../../level_generation/creatures/mm6_arc1_opus/work/before_install/assets_source/worlds/mm6/models/mm6_arc1_arrow.glb",
     "node": "Arrow"
    }
   ],
   "triangles": [
    6289,
    3143,
    1571,
    785
   ]
  },
  "new": {
   "url": "../../../../assets_source/worlds/mm6/models/mm6_arc1.glb",
   "scale": 106.382287,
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
    "Attack": 1.6667,
    "Cast": 1.6667,
    "Dead": 1.0,
    "Death": 1.3,
    "Fidget": 3.0,
    "Hit": 0.6,
    "Running": 0.7333,
    "Standing": 2.0,
    "Walking": 1.1
   },
   "stride": {
    "walking": 1.35,
    "run": 2.25
   },
   "impact": {
    "attack_melee": 1.0,
    "attack_ranged": 1.0,
    "cast": 1.0
   },
   "attachments": [
    {
     "url": "../../../../assets_source/worlds/mm6/models/mm6_arc1_bow.glb",
     "node": "Bow"
    },
    {
     "url": "../../../../assets_source/worlds/mm6/models/mm6_arc1_arrow.glb",
     "node": "Arrow"
    }
   ],
   "triangles": [
    11923,
    5588,
    2500,
    1570
   ]
  },
  "pictures": [
   [
    "../../../../level_generation/creatures/mm6_arc1_opus/review/installed_old_new.png",
    "In the game: old left, new right"
   ],
   [
    "../../../../level_generation/creatures/mm6_arc1_opus/review/installed_side_lods.png",
    "Distance versions from the side"
   ]
  ]
 },
 {
  "id": "mm8_lizardman_peasant",
  "name": "Lizardman villager",
  "world": "MM8",
  "look": "New claw attack; the old one had none. Steadier head today.",
  "tiers": [
   {
    "skin": "m400_a",
    "label": "Lizardmen Male (Peasant) A"
   },
   {
    "skin": "m400_b",
    "label": "Lizardmen Male (Peasant) B"
   },
   {
    "skin": "m400_c",
    "label": "Lizardmen Male (Peasant) C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/mm8_lizardman_peasant_opus/work/before_install/assets_source/worlds/mm8/models/mm8_lizardman_peasant.glb",
   "scale": 115.3635802632,
   "clips": {
    "standing": "Standing",
    "walking": "Walk",
    "run": "Run",
    "sprint": "Sprint",
    "attack_melee": "Walk",
    "attack_ranged": "Walk",
    "hit": "Hit",
    "fidget": "Fidget",
    "dying": "Death",
    "dead": "Corpse"
   },
   "extra": [],
   "seconds": {
    "Standing": 4,
    "Walk": 1.0333,
    "Hit": 0.5,
    "Fidget": 0.5,
    "Death": 0.75,
    "Corpse": 0.125,
    "Run": 0.74,
    "Sprint": 0.6
   },
   "stride": {
    "walking": 1.427,
    "run": 2.7555,
    "sprint": 4.2454
   },
   "impact": {},
   "attachments": [],
   "triangles": [
    8245,
    4120,
    2471,
    1316
   ]
  },
  "new": {
   "url": "../../../../assets_source/worlds/mm8/models/mm8_lizardman_peasant.glb",
   "scale": 115.3635802632,
   "clips": {
    "standing": "Standing",
    "walking": "Walk",
    "run": "Run",
    "sprint": "Sprint",
    "attack_melee": "Attack",
    "attack_ranged": "Attack",
    "hit": "Hit",
    "fidget": "Fidget",
    "dying": "Death",
    "dead": "Dead"
   },
   "extra": [],
   "seconds": {
    "Attack": 1.4333,
    "Dead": 0.0333,
    "Death": 1.2,
    "Fidget": 1.6,
    "Hit": 0.7,
    "Run": 0.7333,
    "Sprint": 0.6,
    "Standing": 4.0,
    "Walk": 1.0333
   },
   "stride": {
    "walking": 1.516,
    "run": 2.888,
    "sprint": 4.4
   },
   "impact": {
    "attack_melee": 0.8,
    "attack_ranged": 0.8
   },
   "attachments": [],
   "triangles": [
    11711,
    6131,
    3255,
    1870
   ]
  },
  "pictures": [
   [
    "../../../../level_generation/creatures/mm8_lizardman_peasant_opus/review/installed_old_new.png",
    "In the game: old left, new right"
   ]
  ]
 },
 {
  "id": "mm8_m424",
  "name": "Dark elf man",
  "world": "MM8",
  "look": "Older, sterner face. New dagger attack; the old one only walked. Stands with both arms down since today.",
  "tiers": [
   {
    "skin": "m424_a",
    "label": "Dark Elf Pesant Male A"
   },
   {
    "skin": "m424_b",
    "label": "Dark Elf Pesant Male B"
   },
   {
    "skin": "m424_c",
    "label": "Dark Elf Pesant Male C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/mm8_m424_opus/work/before_install/assets_source/worlds/mm8/models/mm8_m424.glb",
   "scale": 115.22549242,
   "clips": {
    "standing": "Standing",
    "walking": "Walk2",
    "run": "Running",
    "attack_melee": "Walking",
    "attack_ranged": "Walking",
    "hit": "Hit",
    "fidget": "Fidget",
    "dying": "Death",
    "dead": "Dead"
   },
   "extra": [],
   "seconds": {
    "Dead": 1,
    "Death": 1.3,
    "Fidget": 2.2,
    "Hit": 0.5,
    "Running": 0.7333,
    "Standing": 2,
    "Walking": 0.8,
    "Walk2": 1.05
   },
   "stride": {
    "walking": 1.2616,
    "run": 2.013467
   },
   "impact": {},
   "attachments": [
    {
     "url": "../../../../level_generation/creatures/mm8_m424_opus/work/before_install/assets_source/worlds/mm8/models/mm8_m424_dagger.glb",
     "node": "Dagger"
    }
   ],
   "triangles": [
    7873,
    3936,
    1968,
    984
   ]
  },
  "new": {
   "url": "../../../../assets_source/worlds/mm8/models/mm8_m424.glb",
   "scale": 110.9,
   "clips": {
    "standing": "Standing",
    "walking": "Walking",
    "run": "Running",
    "attack_melee": "Attack",
    "attack_ranged": "Attack",
    "hit": "Hit",
    "fidget": "Fidget",
    "dying": "Death",
    "dead": "Dead"
   },
   "extra": [],
   "seconds": {
    "Attack": 1.4,
    "Dead": 1.0,
    "Death": 1.3,
    "Fidget": 2.1,
    "Hit": 1.0667,
    "Running": 0.8667,
    "Standing": 3.0,
    "Walking": 1.2
   },
   "stride": {
    "walking": 1.516,
    "run": 2.6896
   },
   "impact": {
    "attack_melee": 0.667,
    "attack_ranged": 0.667
   },
   "attachments": [
    {
     "url": "../../../../assets_source/worlds/mm8/models/mm8_m424_dagger_opus.glb",
     "node": "Dagger"
    }
   ],
   "triangles": [
    11961,
    5521,
    2021,
    1053
   ]
  },
  "pictures": [
   [
    "../../../../level_generation/creatures/mm8_m424_opus/review/installed_old_new.png",
    "In the game: old left, new right"
   ],
   [
    "../../../../level_generation/creatures/mm8_m424_opus/review/B_ingame_faces.png",
    "Faces in the game"
   ]
  ]
 },
 {
  "id": "mm8_m428",
  "name": "Dark elf woman",
  "world": "MM8",
  "look": "New dagger attack; the old one only walked.",
  "tiers": [
   {
    "skin": "m428_a",
    "label": "Dark Elf Pesant Female A"
   },
   {
    "skin": "m428_b",
    "label": "Dark Elf Pesant Female B"
   },
   {
    "skin": "m428_c",
    "label": "Dark Elf Pesant Female C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/mm8_m428_opus/work/before_install/assets_source/worlds/mm8/models/mm8_m428.glb",
   "scale": 118.685078,
   "clips": {
    "standing": "Standing",
    "walking": "Walk2",
    "run": "Walking",
    "attack_melee": "Walking",
    "attack_ranged": "Walking",
    "hit": "Hit",
    "fidget": "Fidget",
    "dying": "Death",
    "dead": "Dead"
   },
   "extra": [
    "Running"
   ],
   "seconds": {
    "Dead": 1.0,
    "Death": 1.3,
    "Fidget": 2.2,
    "Hit": 0.5,
    "Running": 0.7333,
    "Standing": 2,
    "Walking": 0.8,
    "Walk2": 1.05
   },
   "stride": {
    "walking": 1.2143,
    "run": 1.558
   },
   "impact": {},
   "attachments": [
    {
     "url": "../../../../assets_source/worlds/mm8/models/mm8_m424_dagger.glb",
     "node": "Dagger"
    }
   ],
   "triangles": [
    8154,
    4077,
    2038,
    1019
   ]
  },
  "new": {
   "url": "../../../../assets_source/worlds/mm8/models/mm8_m428.glb",
   "scale": 110.754375,
   "clips": {
    "standing": "Standing",
    "walking": "Walk2",
    "run": "Running",
    "attack_melee": "Attack",
    "attack_ranged": "Attack",
    "hit": "Hit",
    "fidget": "Fidget",
    "dying": "Death",
    "dead": "Dead"
   },
   "extra": [],
   "seconds": {
    "Attack": 1.4,
    "Dead": 1.0,
    "Death": 1.3,
    "Fidget": 2.4,
    "Hit": 0.9,
    "Running": 0.7333,
    "Standing": 3.0,
    "Walk2": 1.0
   },
   "stride": {
    "walking": 0.9753,
    "run": 1.5465
   },
   "impact": {
    "attack_melee": 0.567,
    "attack_ranged": 0.567
   },
   "attachments": [
    {
     "url": "../../../../assets_source/worlds/mm8/models/mm8_m428_dagger_opus.glb",
     "node": "Dagger"
    }
   ],
   "triangles": [
    11965,
    5299,
    2342,
    1370
   ]
  },
  "pictures": [
   [
    "../../../../level_generation/creatures/mm8_m428_opus/review/installed_old_new.png",
    "In the game: old left, new right"
   ],
   [
    "../../../../level_generation/creatures/mm8_m428_opus/review/lod_ears_before_after.png",
    "Distance versions: ears before and after"
   ]
  ]
 },
 {
  "id": "mm8_m620",
  "name": "Ragged human",
  "world": "MM8",
  "look": "New attack with bare fists; the old one had none.",
  "tiers": [
   {
    "skin": "bedraggled_a",
    "label": "Bedraggled Human (peasant) A"
   },
   {
    "skin": "bedraggled_b",
    "label": "Bedraggled Human (peasant) B"
   },
   {
    "skin": "bedraggled_c",
    "label": "Bedraggled Human (peasant) C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/mm8_m620_opus/work/before_install/source/mm8_m620.glb",
   "scale": 127.594279592,
   "clips": {
    "standing": "Standing",
    "walking": "Walk2",
    "run": "Walking",
    "attack_melee": "Walking",
    "attack_ranged": "Walking",
    "cast": "Standing",
    "hit": "Hit",
    "fidget": "Fidget",
    "dying": "Death",
    "dead": "Dead"
   },
   "extra": [],
   "seconds": {
    "Dead": 0.0333,
    "Death": 1.3,
    "Fidget": 3.2,
    "Hit": 0.5,
    "Standing": 3,
    "Walking": 1.1667,
    "Walk2": 1.15
   },
   "stride": {
    "walking": 1.2096,
    "run": 1.915
   },
   "impact": {},
   "attachments": [],
   "triangles": [
    9000,
    4467,
    2680,
    1430
   ]
  },
  "new": {
   "url": "../../../../assets_source/worlds/mm8/models/mm8_m620.glb",
   "scale": 121.6,
   "clips": {
    "standing": "Standing",
    "walking": "Walking",
    "run": "Running",
    "attack_melee": "Attack",
    "attack_ranged": "Attack",
    "cast": "Standing",
    "hit": "Hit",
    "fidget": "Fidget",
    "dying": "Death",
    "dead": "Dead"
   },
   "extra": [],
   "seconds": {
    "Attack": 1.5333,
    "Dead": 0.0333,
    "Death": 1.4667,
    "Fidget": 3.3667,
    "Hit": 0.8,
    "Running": 1.0333,
    "Standing": 3.0,
    "Walking": 1.2
   },
   "stride": {
    "walking": 1.41,
    "run": 2.5
   },
   "impact": {
    "attack_melee": 0.9,
    "attack_ranged": 0.9
   },
   "attachments": [],
   "triangles": [
    11844,
    6029,
    2600,
    1800
   ]
  },
  "pictures": [
   [
    "../../../../level_generation/creatures/mm8_m620_opus/review/installed_old_new.png",
    "In the game: old left, new right"
   ]
  ]
 },
 {
  "id": "mm8_m464",
  "name": "Vampire townswoman",
  "world": "MM8",
  "look": "New claw attack; the old one only walked.",
  "tiers": [
   {
    "skin": "m464_a",
    "label": "Vampire Female Peasant A"
   },
   {
    "skin": "m464_b",
    "label": "Vampire Female Peasant B"
   },
   {
    "skin": "m464_c",
    "label": "Vampire Female Peasant C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/mm8_m464_opus/work/before_install/source/mm8_m464.glb",
   "scale": 127.16803763770572,
   "clips": {
    "standing": "Standing",
    "walking": "Walking",
    "run": "Running",
    "attack_melee": "Walking",
    "attack_ranged": "Walking",
    "hit": "Hit",
    "fidget": "Fidget",
    "dying": "Death",
    "dead": "Dead"
   },
   "extra": [],
   "seconds": {
    "Dead": 1.0,
    "Death": 2.1444,
    "Fidget": 2.0,
    "Hit": 0.75,
    "Running": 0.8,
    "Standing": 2.0,
    "Walking": 1.2
   },
   "stride": {
    "walking": 0.9
   },
   "impact": {},
   "attachments": [],
   "triangles": [
    8433,
    4216,
    2107,
    1054
   ]
  },
  "new": {
   "url": "../../../../assets_source/worlds/mm8/models/mm8_m464.glb",
   "scale": 127.16803763770572,
   "clips": {
    "standing": "Standing",
    "walking": "Walking",
    "run": "Running",
    "attack_melee": "Attack",
    "attack_ranged": "Attack",
    "hit": "Hit",
    "fidget": "Fidget",
    "dying": "Death",
    "dead": "Dead"
   },
   "extra": [],
   "seconds": {
    "Attack": 1.1,
    "Dead": 1.0,
    "Death": 1.6,
    "Fidget": 3.0,
    "Hit": 0.9,
    "Running": 0.8,
    "Standing": 3.0,
    "Walking": 1.2
   },
   "stride": {
    "walking": 1.1411,
    "run": 2.1425
   },
   "impact": {
    "attack_melee": 0.48,
    "attack_ranged": 0.48
   },
   "attachments": [],
   "triangles": [
    11990,
    5955,
    2116,
    1170
   ]
  },
  "pictures": [
   [
    "../../../../level_generation/creatures/mm8_m464_opus/review/installed_old_new.png",
    "In the game: old left, new right"
   ],
   [
    "../../../../level_generation/creatures/mm8_m464_opus/review/face_before_after.png",
    "Face before and after the last paint"
   ]
  ]
 },
 {
  "id": "mm8_m412",
  "name": "Pirate",
  "world": "MM8",
  "look": "Feet and cutlass repaired this morning, steadier head today. When he lies dead on a slope, the hook sinks into the ground.",
  "tiers": [
   {
    "skin": "pirate_a",
    "label": "Pirate Warrior Male A"
   },
   {
    "skin": "pirate_b",
    "label": "Pirate Warrior Male B"
   },
   {
    "skin": "pirate_c",
    "label": "Pirate Warrior Male C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/mm8_m412_opus/work/before_install/mm8_m412.glb",
   "scale": 139.88269812886614,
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
    "Attack": 1.7667,
    "Dead": 1,
    "Death": 3.6333,
    "Fidget": 2.8333,
    "Hit": 0.5,
    "Running": 0.7333,
    "Standing": 3,
    "Walking": 1,
    "Jog": 0.8333,
    "Walk2": 1.05,
    "Sprint": 0.62
   },
   "stride": {
    "walking": 1.4998,
    "run": 2.3583,
    "sprint": 3.5194
   },
   "impact": {
    "attack_melee": 1.105,
    "attack_ranged": 1.105
   },
   "attachments": [
    {
     "url": "../../../../level_generation/creatures/mm8_m412_opus/work/before_install/mm8_m412_cutlass.glb",
     "node": "Sword"
    }
   ],
   "triangles": [
    9313,
    4768,
    2328,
    1164
   ]
  },
  "new": {
   "url": "../../../../assets_source/worlds/mm8/models/mm8_m412.glb",
   "scale": 133.6,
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
    "Look"
   ],
   "seconds": {
    "Attack": 1.8667,
    "Dead": 1.0,
    "Death": 2.0333,
    "Fidget": 1.6,
    "Hit": 0.9,
    "Look": 3.6,
    "Running": 1.1,
    "Sprint": 0.6333,
    "Standing": 3.0,
    "Walking": 1.1333
   },
   "stride": {
    "walking": 1.66,
    "run": 3.2,
    "sprint": 3.2
   },
   "impact": {
    "attack_melee": 0.76,
    "attack_ranged": 0.76
   },
   "attachments": [
    {
     "url": "../../../../assets_source/worlds/mm8/models/mm8_m412_cutlass.glb",
     "node": "Sword"
    }
   ],
   "triangles": [
    11933,
    4898,
    1358,
    727
   ]
  },
  "pictures": [
   [
    "../../../../level_generation/creatures/mm8_m412_opus/review/fix2/installed.png",
    "In the game: before the repair left, now right"
   ]
  ]
 }
];
