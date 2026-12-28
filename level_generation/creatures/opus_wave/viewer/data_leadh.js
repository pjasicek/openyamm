// Written by build_leadh.py; do not edit.
export const ROLES = [["standing", "Standing"], ["walking", "Walk"], ["run", "Run"], ["sprint", "Sprint"], ["attack_melee", "Attack, close"], ["attack_ranged", "Attack, ranged"], ["cast", "Cast"], ["hit", "Hit"], ["fidget", "Fidget"], ["dying", "Death"], ["dead", "Dead"]];
export const DATA = [
 {
  "id": "mm8_ratman",
  "name": "Ratman",
  "world": "MM8",
  "look": "Not installed. New attack of 28 December: faster (1.23 s), with a lunge. The slash from the wind-up behind the head, the long low walk, the tail, the fall onto the back. Known: the whiskers are gone from the second far level on; at the far levels a few pixels show through between the fingers.",
  "tiers": [
   {
    "skin": "ratman_a",
    "label": "Wererat Ratman Form Male A"
   },
   {
    "skin": "ratman_b",
    "label": "Wererat Ratman Form Male B"
   },
   {
    "skin": "ratman_c",
    "label": "Wererat Ratman Form Male C"
   }
  ],
  "old": {
   "url": "../../../../assets_source/worlds/mm8/models/mm8_ratman.glb",
   "scale": 103.0679,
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
   "extra": [],
   "seconds": {
    "Attack": 1.6333,
    "Dead": 1,
    "Death": 1.0667,
    "Fidget": 2,
    "Hit": 0.5,
    "Running": 0.8,
    "Standing": 2,
    "Walking": 0.8,
    "Sprint": 0.58
   },
   "stride": {
    "walking": 1.867,
    "run": 3.438,
    "sprint": 4.3509
   },
   "impact": {
    "attack_melee": 1.231
   },
   "attachments": [
    {
     "url": "../../../../assets_source/worlds/mm8/models/mm8_ratman_sword.glb",
     "node": "Sword"
    }
   ],
   "triangles": [
    7831,
    3871,
    1884,
    940
   ]
  },
  "new": {
   "url": "../../../../level_generation/creatures/mm8_ratman_opus/ready/mm8_ratman.glb",
   "scale": 103.0679,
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
   "extra": [],
   "seconds": {
    "Attack": 1.2333,
    "Dead": 1.0,
    "Death": 1.5,
    "Fidget": 3.0,
    "Hit": 0.8,
    "Running": 0.6667,
    "Sprint": 0.5333,
    "Standing": 3.0,
    "Walking": 0.7333
   },
   "stride": {
    "walking": 1.66,
    "run": 3.05,
    "sprint": 3.95
   },
   "impact": {
    "attack_melee": 0.567
   },
   "attachments": [
    {
     "url": "../../../../level_generation/creatures/mm8_ratman_opus/ready/mm8_ratman_sword_opus.glb",
     "node": "Sword"
    }
   ],
   "triangles": [
    11730,
    3436,
    1349,
    899
   ]
  },
  "pictures": [
   [
    "../../../../level_generation/creatures/mm8_ratman_opus/review/attack/moments_side.jpg",
    "Attack from the side: installed, former, new"
   ],
   [
    "../../../../level_generation/creatures/mm8_ratman_opus/review/attack/victim_eyes.jpg",
    "Attack from the eyes of the victim: installed, former, new"
   ],
   [
    "../../../../level_generation/creatures/mm8_ratman_opus/review/lods/final_in_game.jpg",
    "In the game: all three ranks at 2, 5, 10 and 20 m"
   ],
   [
    "../../../../level_generation/creatures/mm8_ratman_opus/review/lods/LOD1.jpg",
    "First far level beside the full model"
   ],
   [
    "../../../../level_generation/creatures/mm8_ratman_opus/review/lods/LOD2.jpg",
    "Second far level beside the full model"
   ],
   [
    "../../../../level_generation/creatures/mm8_ratman_opus/review/lods/LOD3.jpg",
    "Third far level beside the full model"
   ],
   [
    "../../../../level_generation/creatures/mm8_ratman_opus/review/lods/level_switches.png",
    "The moments of the switch"
   ]
  ]
 },
 {
  "id": "mm8_m604",
  "name": "Ether Knight",
  "world": "MM8",
  "look": "Not installed. New head of 28 December: narrow eyes with lids, cheekbones, set mouth, warmer skin. New attack: faster (1.33 s), with a step and the whole body in the cut. The mantle and the cloth strips in motion, the dropped sword beside the body. Known: the edge of the front strip dips a little into the thigh in the walk; the chin goes up to 5 mm into the collar in the fall; the ranks are hard to tell apart in a dark tomb at 20 m.",
  "tiers": [
   {
    "skin": "m604_a",
    "label": "Ether Knight A"
   },
   {
    "skin": "m604_b",
    "label": "Ether Knight B"
   },
   {
    "skin": "m604_c",
    "label": "Ether Knight C"
   }
  ],
  "old": {
   "url": "../../../../assets_source/worlds/mm8/models/mm8_m604.glb",
   "scale": 149.57488522541084,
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
    "Attack": 1.7333,
    "Dead": 1,
    "Death": 1.2667,
    "Fidget": 2.6,
    "Hit": 0.8,
    "Running": 0.7333,
    "Standing": 3,
    "Walking": 0.8,
    "Walk2": 1.0,
    "Jog": 0.73,
    "Sprint": 0.62
   },
   "stride": {
    "walking": 1.6253,
    "run": 2.3136,
    "sprint": 3.5859
   },
   "impact": {
    "attack_melee": 1.06,
    "attack_ranged": 1.06
   },
   "attachments": [
    {
     "url": "../../../../assets_source/worlds/mm8/models/mm8_m604_sword.glb",
     "node": "Sword"
    }
   ],
   "triangles": [
    8332,
    4151,
    2075,
    1039
   ]
  },
  "new": {
   "url": "../../../../level_generation/creatures/mm8_m604_opus/ready/mm8_m604.glb",
   "scale": 149.57488522541084,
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
    "Attack": 1.3333,
    "Dead": 1.0,
    "Death": 1.4667,
    "Fidget": 2.6667,
    "Hit": 0.8,
    "Jog": 0.7333,
    "Running": 0.7333,
    "Sprint": 0.6,
    "Standing": 3.0,
    "Walk2": 0.9333,
    "Walking": 0.9333
   },
   "stride": {
    "walking": 1.8213,
    "run": 2.876,
    "sprint": 4.4051
   },
   "impact": {
    "attack_melee": 0.7,
    "attack_ranged": 0.7
   },
   "attachments": [
    {
     "url": "../../../../level_generation/creatures/mm8_m604_opus/ready/mm8_m604_sword_opus.glb",
     "node": "Sword"
    }
   ],
   "triangles": [
    11992,
    3439,
    1350,
    881
   ]
  },
  "pictures": [
   [
    "../../../../level_generation/creatures/mm8_m604_opus/review/gold_four.png",
    "The gold: sprite, first, second and present version"
   ],
   [
    "../../../../level_generation/creatures/mm8_m604_opus/review/lods/LOD1.jpg",
    "First far level beside the full model"
   ],
   [
    "../../../../level_generation/creatures/mm8_m604_opus/review/lods/LOD2.jpg",
    "Second far level beside the full model"
   ],
   [
    "../../../../level_generation/creatures/mm8_m604_opus/review/lods/LOD3.jpg",
    "Third far level beside the full model"
   ],
   [
    "../../../../level_generation/creatures/mm8_m604_opus/review/lods/level_switches.png",
    "The moments of the switch"
   ]
  ]
 },
 {
  "id": "mm7_m254",
  "name": "Golem",
  "world": "MM7",
  "look": "Not installed. Calmer gold of 28 December. Attack from the front, the headcloth on the collar when the head turns, the fall onto the back. Known: a faint patch edge on the right shoulder close up; a few skin-coloured pixels at the right hip far away.",
  "tiers": [
   {
    "skin": "m254_a",
    "label": "Golem A"
   },
   {
    "skin": "m254_b",
    "label": "Golem B"
   },
   {
    "skin": "m254_c",
    "label": "Golem C"
   }
  ],
  "old": {
   "url": "../../../../assets_source/worlds/mm7/models/mm7_m254.glb",
   "scale": 152.29,
   "clips": {
    "standing": "Standing",
    "walking": "Walk2",
    "run": "Walking",
    "sprint": "Sprint",
    "attack_melee": "Attack",
    "attack_ranged": "Attack",
    "cast": "Attack",
    "hit": "Hit",
    "fidget": "Fidget",
    "dying": "Death",
    "dead": "Dead"
   },
   "extra": [
    "Running"
   ],
   "seconds": {
    "Attack": 1.8,
    "Dead": 1.0,
    "Death": 3.6333,
    "Fidget": 4.6667,
    "Hit": 0.5,
    "Running": 0.7333,
    "Standing": 5.3333,
    "Walking": 1,
    "Walk2": 1.1,
    "Sprint": 0.68
   },
   "stride": {
    "walking": 1.1923,
    "run": 1.678,
    "sprint": 3.1567
   },
   "impact": {
    "attack_melee": 0.968,
    "attack_ranged": 0.968
   },
   "attachments": [],
   "triangles": [
    8043,
    4021,
    2011,
    1005
   ]
  },
  "new": {
   "url": "../../../../level_generation/creatures/mm7_m254_opus/ready/mm7_m254.glb",
   "scale": 152.29,
   "clips": {
    "standing": "Standing",
    "walking": "Walk2",
    "run": "Running",
    "sprint": "Sprint",
    "attack_melee": "Attack",
    "attack_ranged": "Attack",
    "cast": "Attack",
    "hit": "Hit",
    "fidget": "Fidget",
    "dying": "Death",
    "dead": "Dead"
   },
   "extra": [],
   "seconds": {
    "Attack": 1.8,
    "Dead": 1.0,
    "Death": 1.9,
    "Fidget": 2.7,
    "Hit": 0.8,
    "Running": 0.8,
    "Sprint": 0.6667,
    "Standing": 3.2,
    "Walk2": 1.1333
   },
   "stride": {
    "walking": 1.38,
    "run": 2.0,
    "sprint": 2.45
   },
   "impact": {
    "attack_melee": 0.8,
    "attack_ranged": 0.8
   },
   "attachments": [],
   "triangles": [
    11966,
    3399,
    1400,
    779
   ]
  },
  "pictures": [
   [
    "../../../../level_generation/creatures/mm7_m254_opus/review/lods/final_in_game.jpg",
    "In the game: day and dungeon at 2, 5, 10 and 20 m, corpses, attack"
   ],
   [
    "../../../../level_generation/creatures/mm7_m254_opus/review/lods/LOD1.jpg",
    "First far level beside the full model"
   ],
   [
    "../../../../level_generation/creatures/mm7_m254_opus/review/lods/LOD2.jpg",
    "Second far level beside the full model"
   ],
   [
    "../../../../level_generation/creatures/mm7_m254_opus/review/lods/LOD3.jpg",
    "Third far level beside the full model"
   ]
  ]
 },
 {
  "id": "mm8_m612",
  "name": "Gog",
  "world": "MM8",
  "look": "Not installed. New face and calm scaled skin without dark patches (28 December). Also the gog of MM7 (same model, own rows). Claw blow, fire from both palms, the tail in the walk and in the fall. Known: with the head turned to its limit the right tusk goes 1.7 cm into the shoulder in the blow; far away the thin tail breaks into single pixels, as before.",
  "tiers": [
   {
    "skin": "gog_a",
    "label": "Gog A"
   },
   {
    "skin": "gog_b",
    "label": "Gog B"
   },
   {
    "skin": "gog_c",
    "label": "Gog C"
   }
  ],
  "old": {
   "url": "../../../../assets_source/worlds/mm8/models/mm8_m612.glb",
   "scale": 85.979253641122,
   "clips": {
    "standing": "Standing",
    "walking": "Walking",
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
    "Running",
    "Walk2"
   ],
   "seconds": {
    "Attack": 1.7667,
    "Cast": 1.7667,
    "Dead": 1,
    "Death": 1.3,
    "Fidget": 1.5,
    "Hit": 0.75,
    "Running": 0.7333,
    "Standing": 2,
    "Walking": 0.8,
    "Walk2": 0.95
   },
   "stride": {
    "walking": 1.832,
    "run": 1.832
   },
   "impact": {
    "attack_melee": 1.036,
    "attack_ranged": 1.036,
    "cast": 1.0
   },
   "attachments": [],
   "triangles": [
    7147,
    3573,
    1771,
    1126
   ]
  },
  "new": {
   "url": "../../../../level_generation/creatures/mm8_m612_opus/ready/mm8_m612.glb",
   "scale": 85.979253641122,
   "clips": {
    "standing": "Standing",
    "walking": "Walking",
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
    "Running",
    "Walk2"
   ],
   "seconds": {
    "Attack": 1.7667,
    "Cast": 1.7667,
    "Dead": 1.0,
    "Death": 1.3,
    "Fidget": 1.5,
    "Hit": 0.75,
    "Running": 0.7333,
    "Standing": 2.0,
    "Walk2": 0.9333,
    "Walking": 0.8
   },
   "stride": {
    "walking": 1.832,
    "run": 1.832
   },
   "impact": {
    "attack_melee": 0.733,
    "attack_ranged": 0.733,
    "cast": 0.8
   },
   "attachments": [],
   "triangles": [
    11820,
    3200,
    1299,
    719
   ]
  },
  "pictures": [
   [
    "../../../../level_generation/creatures/mm8_m612_opus/review/claude/installed_and_new_2m.jpg",
    "In the game at 2 m: installed and new, all three ranks"
   ],
   [
    "../../../../level_generation/creatures/mm8_m612_opus/review/lods/LOD1.jpg",
    "First far level beside the full model"
   ],
   [
    "../../../../level_generation/creatures/mm8_m612_opus/review/lods/LOD2.jpg",
    "Second far level beside the full model"
   ],
   [
    "../../../../level_generation/creatures/mm8_m612_opus/review/lods/LOD3.jpg",
    "Third far level beside the full model"
   ],
   [
    "../../../../level_generation/creatures/mm8_m612_opus/review/lods/level_switches.png",
    "The moments of the switch"
   ]
  ]
 },
 {
  "id": "mm8_m520",
  "name": "Cyclops",
  "world": "MM8",
  "look": "Not installed. Also the first cyclops of Xeen (same model, own rows). The rock is pushed out of the ground, lifted over the head and thrown; the fall onto the back. Skin lighter and sand-coloured since 28 December. Known: the upper arms turn fast in the lift; the knee has a tight crease in the deep bend; far away the coloured wrist cords fade.",
  "tiers": [
   {
    "skin": "m520_a",
    "label": "Cyclops A"
   },
   {
    "skin": "m520_b",
    "label": "Cyclops B"
   },
   {
    "skin": "m520_c",
    "label": "Cyclops C"
   }
  ],
  "old": {
   "url": "../../../../assets_source/worlds/mm8/models/mm8_m520.glb",
   "scale": 127.47391374060409,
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
    "Attack": 1.6,
    "Dead": 0.0333,
    "Death": 2.6,
    "Fidget": 6.6667,
    "Hit": 0.6333,
    "Running": 0.8333,
    "Standing": 3,
    "Walking": 1.2,
    "Jog": 0.84,
    "Sprint": 0.7
   },
   "stride": {
    "walking": 2.644,
    "run": 3.7053,
    "sprint": 4.8166
   },
   "impact": {
    "attack_melee": 1.0,
    "attack_ranged": 1.0
   },
   "attachments": [
    {
     "url": "../../../../assets_source/worlds/mm8/models/mm8_m520_boulder.glb",
     "node": "Boulder"
    }
   ],
   "triangles": [
    11645,
    5821,
    2910,
    1456
   ]
  },
  "new": {
   "url": "../../../../level_generation/creatures/mm8_m520_opus/ready/mm8_m520.glb",
   "scale": 127.47391374060409,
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
    "Attack": 1.6,
    "Dead": 0.0333,
    "Death": 1.8,
    "Fidget": 2.8,
    "Hit": 0.6333,
    "Jog": 0.8667,
    "Running": 0.8,
    "Sprint": 0.6667,
    "Standing": 3.0,
    "Walking": 1.2
   },
   "stride": {
    "walking": 2.24,
    "run": 4.1,
    "sprint": 4.8166
   },
   "impact": {
    "attack_melee": 0.9667,
    "attack_ranged": 0.9667
   },
   "attachments": [
    {
     "url": "../../../../level_generation/creatures/mm8_m520_opus/ready/mm8_m520_boulder_opus.glb",
     "node": "Boulder"
    }
   ],
   "triangles": [
    11990,
    3599,
    1389,
    880
   ]
  },
  "pictures": [
   [
    "../../../../level_generation/creatures/mm8_m520_opus/review/lods/Z1_rock_rises.png",
    "The rock comes out of the ground"
   ],
   [
    "../../../../level_generation/creatures/mm8_m520_opus/review/lods/lod1.jpg",
    "First far level beside the full model"
   ],
   [
    "../../../../level_generation/creatures/mm8_m520_opus/review/lods/lod2.jpg",
    "Second far level beside the full model"
   ],
   [
    "../../../../level_generation/creatures/mm8_m520_opus/review/lods/lod3.jpg",
    "Third far level beside the full model"
   ],
   [
    "../../../../level_generation/creatures/mm8_m520_opus/review/lods/switches.png",
    "The moments of the switch"
   ]
  ]
 }
];
