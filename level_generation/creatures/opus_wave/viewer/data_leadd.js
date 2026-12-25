// Written by build_leadd.py; do not edit.
export const ROLES = [["standing", "Standing"], ["walking", "Walk"], ["run", "Run"], ["sprint", "Sprint"], ["attack_melee", "Attack, close"], ["attack_ranged", "Attack, ranged"], ["cast", "Cast"], ["hit", "Hit"], ["fidget", "Fidget"], ["dying", "Death"], ["dead", "Dead"]];
export const DATA = [
 {
  "id": "mm7_m174",
  "name": "Cleric of the Sun",
  "world": "MM7",
  "look": "Installed 25 December; left is the model before. The crown of flames at the attack is a game effect and is missing here; see the pictures. Known: in the fall a shin shows through the hem for a few frames.",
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
   "url": "../../../../level_generation/creatures/mm7_m174_opus/work/before_install/source_mm7_m174.glb",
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
   "url": "../../../../level_generation/creatures/mm7_m174_opus/ready/mm7_m174.glb",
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
   "extra": [
    "Jog",
    "Walk2"
   ],
   "seconds": {
    "Attack": 1.3,
    "Cast": 1.7,
    "Dead": 0.0333,
    "Death": 1.75,
    "Fidget": 3.6,
    "Hit": 0.62,
    "Running": 0.6,
    "Standing": 3.0,
    "Walking": 0.9,
    "Walk2": 0.9,
    "Jog": 0.6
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
    3484,
    1594,
    883
   ]
  },
  "pictures": [
   [
    "../../../../level_generation/creatures/mm7_m174_opus/review/stopb/game_close.png",
    "In the game: close"
   ],
   [
    "../../../../level_generation/creatures/mm7_m174_opus/review/stopb/game_attack.png",
    "In the game: attack with the crown of flames"
   ],
   [
    "../../../../level_generation/creatures/mm7_m174_opus/review/stopb/game_faces.png",
    "In the game: faces"
   ]
  ]
 },
 {
  "id": "mm6_mfp",
  "name": "Cutpurse in a sari",
  "world": "MM6",
  "look": "Installed 25 December; left is the model before. Knife attack: she draws, stabs and puts the knife away. Known: cloth and braid sink up to 3 cm into the body when she falls.",
  "tiers": [
   {
    "skin": "mfp_a",
    "label": "PeasantF3 A"
   },
   {
    "skin": "mfp_b",
    "label": "PeasantF3 B"
   },
   {
    "skin": "mfp_c",
    "label": "PeasantF3 C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/mm6_mfp_opus/work/before_install/source_mm6_mfp.glb",
   "scale": 107.495710585,
   "clips": {
    "standing": "Standing",
    "walking": "Walk2",
    "run": "Jog",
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
    "Running",
    "Walking"
   ],
   "seconds": {
    "Attack": 1.0,
    "Dead": 1,
    "Death": 2.1444,
    "Fidget": 2,
    "Hit": 0.8125,
    "Running": 0.8,
    "Standing": 2,
    "Walking": 1.2,
    "Walk2": 0.84,
    "Jog": 0.58,
    "Sprint": 0.46
   },
   "stride": {
    "walking": 1.6,
    "run": 2.05,
    "sprint": 2.6
   },
   "impact": {
    "attack_melee": 0.35,
    "attack_ranged": 0.35,
    "cast": 0.35
   },
   "attachments": [
    {
     "url": "../../../../assets_source/worlds/mm6/models/mm6_mfp_knife.glb",
     "node": "Knife"
    }
   ],
   "triangles": [
    7939,
    3941,
    1983,
    989
   ]
  },
  "new": {
   "url": "../../../../level_generation/creatures/mm6_mfp_opus/ready/mm6_mfp.glb",
   "scale": 107.495710585,
   "clips": {
    "standing": "Standing",
    "walking": "Walk2",
    "run": "Jog",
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
    "Running",
    "Walking"
   ],
   "seconds": {
    "Attack": 1.2667,
    "Dead": 0.0333,
    "Death": 1.5,
    "Fidget": 2.0,
    "Hit": 0.5333,
    "Jog": 0.5333,
    "Sprint": 0.4,
    "Standing": 2.0,
    "Walk2": 0.7333,
    "Walking": 0.7333,
    "Running": 0.5333
   },
   "stride": {
    "walking": 1.1465,
    "run": 1.9247,
    "sprint": 2.3292
   },
   "impact": {
    "attack_melee": 0.467,
    "attack_ranged": 0.467,
    "cast": 0.467
   },
   "attachments": [
    {
     "url": "../../../../level_generation/creatures/mm6_mfp_opus/ready/mm6_mfp_knife_opus.glb",
     "node": "Knife"
    }
   ],
   "triangles": [
    11967,
    3699,
    1599,
    800
   ]
  },
  "pictures": [
   [
    "../../../../level_generation/creatures/mm6_mfp_opus/review/stopC/game_close.png",
    "In the game: close"
   ],
   [
    "../../../../level_generation/creatures/mm6_mfp_opus/review/stopC/game_fight.png",
    "In the game: fight"
   ],
   [
    "../../../../level_generation/creatures/mm6_mfp_opus/review/stopC/game_faces.png",
    "In the game: faces"
   ]
  ]
 },
 {
  "id": "mm6_dwa1",
  "name": "Dwarf",
  "world": "MM6",
  "look": "Installed 25 December; left is the model before. New axe and shorter, heavier steps. Known: when he falls, the hem of the tunic still settles a little after the body lies still.",
  "tiers": [
   {
    "skin": "dwa1_a",
    "label": "BDwarf A"
   },
   {
    "skin": "dwa1_b",
    "label": "BDwarf B"
   },
   {
    "skin": "dwa1_c",
    "label": "BDwarf C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/mm6_dwa1_opus/work/before_install/source_mm6_dwa1.glb",
   "scale": 101.657985,
   "clips": {
    "standing": "Standing",
    "walking": "Walk2",
    "run": "Run2",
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
    "Running",
    "Walking"
   ],
   "seconds": {
    "Attack": 1.5,
    "Dead": 1,
    "Death": 1.0667,
    "Fidget": 2.8333,
    "Hit": 0.5,
    "Running": 0.8,
    "Standing": 3,
    "Walking": 0.8,
    "Walk2": 0.76,
    "Run2": 0.64,
    "Sprint": 0.53
   },
   "stride": {
    "walking": 1.0824,
    "run": 2.1061,
    "sprint": 3.0936
   },
   "impact": {
    "attack_melee": 0.836,
    "attack_ranged": 0.836
   },
   "attachments": [
    {
     "url": "../../../../assets_source/worlds/mm6/models/mm6_dwa1_axe.glb",
     "node": "Axe"
    }
   ],
   "triangles": [
    8785,
    4392,
    2196,
    1097
   ]
  },
  "new": {
   "url": "../../../../level_generation/creatures/mm6_dwa1_opus/ready/mm6_dwa1.glb",
   "scale": 102.8,
   "clips": {
    "standing": "Standing",
    "walking": "Walk2",
    "run": "Run2",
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
    "Running",
    "Walking"
   ],
   "seconds": {
    "Attack": 1.4667,
    "Dead": 1.0,
    "Death": 1.5,
    "Fidget": 2.8,
    "Hit": 1.0,
    "Run2": 0.5333,
    "Sprint": 0.4,
    "Standing": 2.6,
    "Walk2": 0.7667,
    "Walking": 0.7667,
    "Running": 0.5333
   },
   "stride": {
    "walking": 0.9592,
    "run": 1.522,
    "sprint": 2.0055
   },
   "impact": {
    "attack_melee": 0.633,
    "attack_ranged": 0.633
   },
   "attachments": [
    {
     "url": "../../../../level_generation/creatures/mm6_dwa1_opus/ready/mm6_dwa1_axe_opus.glb",
     "node": "Axe"
    }
   ],
   "triangles": [
    10834,
    3485,
    1500,
    904
   ]
  },
  "pictures": [
   [
    "../../../../level_generation/creatures/mm6_dwa1_opus/review/stopb/game_close.png",
    "In the game: close"
   ],
   [
    "../../../../level_generation/creatures/mm6_dwa1_opus/review/stopb/game_fight.png",
    "In the game: fight"
   ],
   [
    "../../../../level_generation/creatures/mm6_dwa1_opus/review/stopb/game_faces.png",
    "In the game: faces"
   ]
  ]
 },
 {
  "id": "mm6_bar1",
  "name": "Magyar swordswoman",
  "world": "MM6",
  "look": "Installed 25 December; left is the model before. Three blade colours, own casting gesture. Known: when she lies dead, the corners of the front scale piece sink about 5 cm into the hip.",
  "tiers": [
   {
    "skin": "bar1_a",
    "label": "Barbarian A"
   },
   {
    "skin": "bar1_b",
    "label": "Barbarian B"
   },
   {
    "skin": "bar1_c",
    "label": "Barbarian C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/mm6_bar1_opus/work/before_install/source_mm6_bar1.glb",
   "scale": 98.9,
   "clips": {
    "standing": "Standing",
    "walking": "Walking",
    "run": "Jog",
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
    "Attack": 1.5,
    "Dead": 1.0,
    "Death": 1.0667,
    "Fidget": 2.8333,
    "Hit": 0.5,
    "Running": 0.7333,
    "Standing": 3,
    "Walking": 0.8,
    "Jog": 0.68,
    "Sprint": 0.56
   },
   "stride": {
    "walking": 1.65,
    "run": 3.2856,
    "sprint": 4.2974
   },
   "impact": {
    "attack_melee": 0.87
   },
   "attachments": [
    {
     "url": "../../../../assets_source/worlds/mm6/models/mm6_bar1_sword.glb",
     "node": "Sword"
    }
   ],
   "triangles": [
    7262,
    3630,
    1815,
    908
   ]
  },
  "new": {
   "url": "../../../../level_generation/creatures/mm6_bar1_opus/ready/mm6_bar1.glb",
   "scale": 98.9,
   "clips": {
    "standing": "Standing",
    "walking": "Walking",
    "run": "Jog",
    "sprint": "Sprint",
    "attack_melee": "Attack",
    "attack_ranged": "Cast",
    "cast": "Cast",
    "hit": "Hit",
    "fidget": "Fidget",
    "dying": "Death",
    "dead": "Dead"
   },
   "extra": [
    "Running"
   ],
   "seconds": {
    "Attack": 1.2667,
    "Cast": 1.2,
    "Dead": 0.0333,
    "Death": 1.3333,
    "Fidget": 2.8333,
    "Hit": 0.5,
    "Jog": 0.6,
    "Sprint": 0.4667,
    "Standing": 3.0,
    "Walking": 0.7333,
    "Running": 0.6
   },
   "stride": {
    "walking": 1.5038,
    "run": 2.7286,
    "sprint": 3.5028
   },
   "impact": {
    "attack_melee": 0.5,
    "attack_ranged": 0.5,
    "cast": 0.5
   },
   "attachments": [
    {
     "url": "../../../../level_generation/creatures/mm6_bar1_opus/ready/mm6_bar1_sword_opus.glb",
     "node": "Sword"
    }
   ],
   "triangles": [
    11888,
    3846,
    1529,
    830
   ]
  },
  "pictures": [
   [
    "../../../../level_generation/creatures/mm6_bar1_opus/review/final/1_game_front.png",
    "In the game: front"
   ],
   [
    "../../../../level_generation/creatures/mm6_bar1_opus/review/final/2_game_sword.png",
    "In the game: sword"
   ],
   [
    "../../../../level_generation/creatures/mm6_bar1_opus/review/stopB/game_close.png",
    "In the game: new above, installed below (before the last touches)"
   ]
  ]
 },
 {
  "id": "mm6_natm",
  "name": "Cannibal",
  "world": "MM6",
  "look": "Installed 25 December; left is the model before. Spear thrust, cast with the shield hand. Known: the thighs are painted plainer than the rest; in the wind-up of the cast the upper arm presses into the armpit.",
  "tiers": [
   {
    "skin": "natm_a",
    "label": "PeasantM4 A"
   },
   {
    "skin": "natm_b",
    "label": "PeasantM4 B"
   },
   {
    "skin": "natm_c",
    "label": "PeasantM4 C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/mm6_natm_opus/work/before_install/source_mm6_natm.glb",
   "scale": 105.2,
   "clips": {
    "standing": "Standing",
    "walking": "Walk2",
    "run": "Jog",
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
    "Running",
    "Walking"
   ],
   "seconds": {
    "Attack": 1,
    "Cast": 1.3,
    "Dead": 1,
    "Death": 1.8,
    "Fidget": 2.3667,
    "Hit": 0.5,
    "Running": 0.7333,
    "Standing": 3,
    "Walking": 1,
    "Walk2": 0.82,
    "Jog": 0.66,
    "Sprint": 0.56
   },
   "stride": {
    "walking": 1.8,
    "run": 2.9,
    "sprint": 4.11
   },
   "impact": {
    "attack_melee": 0.437,
    "attack_ranged": 0.437,
    "cast": 0.731
   },
   "attachments": [
    {
     "url": "../../../../assets_source/worlds/mm6/models/mm6_natm_spear.glb",
     "node": "Spear"
    },
    {
     "url": "../../../../assets_source/worlds/mm6/models/mm6_natm_buckler.glb",
     "node": "Buckler"
    }
   ],
   "triangles": [
    6003,
    2765,
    1765,
    925
   ]
  },
  "new": {
   "url": "../../../../level_generation/creatures/mm6_natm_opus/ready/mm6_natm.glb",
   "scale": 105.2,
   "clips": {
    "standing": "Standing",
    "walking": "Walk2",
    "run": "Jog",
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
    "Running",
    "Walking"
   ],
   "seconds": {
    "Attack": 1.0,
    "Cast": 1.1333,
    "Dead": 1.0,
    "Death": 1.4667,
    "Fidget": 2.6667,
    "Hit": 0.5,
    "Jog": 0.6667,
    "Sprint": 0.5333,
    "Standing": 3.0,
    "Walk2": 0.8,
    "Walking": 0.8,
    "Running": 0.6667
   },
   "stride": {
    "walking": 1.842,
    "run": 3.3,
    "sprint": 4.466
   },
   "impact": {
    "attack_melee": 0.433,
    "attack_ranged": 0.433,
    "cast": 0.5
   },
   "attachments": [
    {
     "url": "../../../../level_generation/creatures/mm6_natm_opus/ready/mm6_natm_spear_opus.glb",
     "node": "Spear"
    },
    {
     "url": "../../../../level_generation/creatures/mm6_natm_opus/ready/mm6_natm_buckler_opus.glb",
     "node": "Buckler"
    }
   ],
   "triangles": [
    11990,
    3841,
    1609,
    898
   ]
  },
  "pictures": [
   [
    "../../../../level_generation/creatures/mm6_natm_opus/review/stopB/game_close.png",
    "In the game: new above, installed below"
   ],
   [
    "../../../../level_generation/creatures/mm6_natm_opus/review/stopB/game_attack.png",
    "In the game: attack"
   ],
   [
    "../../../../level_generation/creatures/mm6_natm_opus/review/stopB/game_faces.png",
    "In the game: faces"
   ]
  ]
 }
];
