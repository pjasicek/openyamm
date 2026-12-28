// Written by build_leadf.py; do not edit.
export const ROLES = [["standing", "Standing"], ["walking", "Walk"], ["run", "Run"], ["sprint", "Sprint"], ["attack_melee", "Attack, close"], ["attack_ranged", "Attack, ranged"], ["cast", "Cast"], ["hit", "Hit"], ["fidget", "Fidget"], ["dying", "Death"], ["dead", "Dead"]];
export const DATA = [
 {
  "id": "mm6_mer1",
  "name": "Merchant",
  "world": "MM6",
  "look": "Installed; left is the model before. Finished 27 December: new paint, hands, death gesture and club grip as on the sprite, light distance versions. Known: the violet and the red robe are much darker than the sprite in the tomb (the shader darkens dark colours there); pointed hair edge over the ears; small corner in the right flank during the blow; the shaft cuts the belt loop when drawn; eyes stay open on the corpse.",
  "tiers": [
   {
    "skin": "mer1_a",
    "label": "Merchant A"
   },
   {
    "skin": "mer1_b",
    "label": "Merchant B"
   },
   {
    "skin": "mer1_c",
    "label": "Merchant C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/mm6_mer1_astra/work/before_install/source_mm6_mer1.glb",
   "scale": 101.55,
   "clips": {
    "standing": "Standing",
    "walking": "Walk2",
    "run": "Jog",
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
    "Standing": 1.0333,
    "Walking": 1.3667,
    "Running": 1.0,
    "Fidget": 3.8667,
    "Attack": 0.6667,
    "Hit": 1.0333,
    "Death": 1.0333,
    "Walk2": 1.1333,
    "Jog": 1.0,
    "Dead": 1.0
   },
   "stride": {
    "walking": 1.7251,
    "run": 2.0628
   },
   "impact": {
    "attack_melee": 0.321,
    "attack_ranged": 0.321,
    "cast": 0.321
   },
   "attachments": [
    {
     "url": "../../../../level_generation/creatures/mm6_mer1_astra/work/before_install/source_mm6_mer1_club.glb",
     "node": "Club"
    }
   ],
   "triangles": [
    10584,
    5290,
    2645,
    1315
   ]
  },
  "new": {
   "url": "../../../../level_generation/creatures/mm6_mer1_astra/ready/mm6_mer1.glb",
   "scale": 101.55,
   "clips": {
    "standing": "Standing",
    "walking": "Walk2",
    "run": "Jog",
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
    "Standing": 4.0,
    "Walk2": 1.0667,
    "Walking": 1.0667,
    "Jog": 0.6667,
    "Running": 0.6667,
    "Fidget": 2.9333,
    "Attack": 1.4667,
    "Hit": 0.8667,
    "Death": 2.0,
    "Dead": 1.0
   },
   "stride": {
    "walking": 1.35,
    "run": 1.65
   },
   "impact": {
    "attack_melee": 0.567,
    "attack_ranged": 0.567,
    "cast": 0.567
   },
   "attachments": [
    {
     "url": "../../../../level_generation/creatures/mm6_mer1_astra/ready/mm6_mer1_club_astra.glb",
     "node": "Club"
    }
   ],
   "triangles": [
    11944,
    4004,
    1678,
    997
   ]
  },
  "pictures": [
   [
    "../../../../level_generation/creatures/mm6_mer1_astra/review/claude/stopE/game_board.png",
    "In the game: standing, corpse, blow, hit, death, run"
   ],
   [
    "../../../../level_generation/creatures/mm6_mer1_astra/review/claude/stopE/point5_colours.png",
    "Colours by day and in the tomb beside the sprite"
   ],
   [
    "../../../../level_generation/creatures/mm6_mer1_astra/review/claude/stopE/point1_death.png",
    "Death: before, now, sprite"
   ],
   [
    "../../../../level_generation/creatures/mm6_mer1_astra/review/claude/stopE/switch.png",
    "The three distance switches"
   ]
  ]
 },
 {
  "id": "mm7_m470",
  "name": "Ghoul",
  "world": "MM7",
  "look": "Installed; left is the model before. Finished 27 December: new paint, claws, hair, corpse on the floor, light distance versions. Known: skin by day brighter than the sprite; one bend in the mane while idling; eyes angular from below; right arm thin in the bracer mouth when bent hard; toes merge on the raised foot at the second distance.",
  "tiers": [
   {
    "skin": "m470_a",
    "label": "Ghoul A"
   },
   {
    "skin": "m470_b",
    "label": "Ghoul B"
   },
   {
    "skin": "m470_c",
    "label": "Ghoul C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/mm7_m470_astra/work/before_install/source_mm7_m470.glb",
   "scale": 114.5,
   "clips": {
    "standing": "Standing",
    "walking": "Walking",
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
    "Attack": 1.3667,
    "Dead": 1.0,
    "Death": 3.6333,
    "Fidget": 2.5667,
    "Hit": 0.5,
    "Running": 0.7333,
    "Standing": 3,
    "Walking": 1,
    "Sprint": 0.6
   },
   "stride": {
    "walking": 1.741,
    "run": 1.8,
    "sprint": 3.9194
   },
   "impact": {
    "attack_melee": 0.954,
    "attack_ranged": 0.954
   },
   "attachments": [],
   "triangles": [
    6290,
    3145,
    1571,
    785
   ]
  },
  "new": {
   "url": "../../../../level_generation/creatures/mm7_m470_astra/ready/mm7_m470.glb",
   "scale": 114.5,
   "clips": {
    "standing": "Standing",
    "walking": "Walking",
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
    "Standing": 3.0,
    "Dead": 1.0,
    "Walking": 1.0,
    "Running": 0.7333,
    "Sprint": 0.6,
    "Attack": 1.4333,
    "Hit": 0.5,
    "Fidget": 2.5667,
    "Death": 1.4
   },
   "stride": {
    "walking": 1.55,
    "run": 2.21,
    "sprint": 3.919
   },
   "impact": {
    "attack_melee": 0.63333,
    "attack_ranged": 0.63333
   },
   "attachments": [],
   "triangles": [
    11948,
    3531,
    1416,
    724
   ]
  },
  "pictures": [
   [
    "../../../../level_generation/creatures/mm7_m470_astra/review/claude/stopD/game_day_dungeon.png",
    "In the game: the version before the last fixes, now, original sprite"
   ],
   [
    "../../../../level_generation/creatures/mm7_m470_astra/review/claude/stopD/d_corpse.png",
    "The corpse: sprite, before, now"
   ],
   [
    "../../../../level_generation/creatures/mm7_m470_astra/review/claude/stopD/d_hand.png",
    "Claws: sprite, before, now"
   ],
   [
    "../../../../level_generation/creatures/mm7_m470_astra/review/claude/stopE/switch_LOD1_LOD2.png",
    "Second distance switch, nearer level left"
   ]
  ]
 },
 {
  "id": "mm7_m430",
  "name": "Wight",
  "world": "MM7",
  "look": "Installed; left is the model before. Finished 27 December: new paint, black claws, robe that streams out in the blow and swings up in the hit as on the sprite, torn hem without a plate, light distance versions. Known: skull brighter than the sprite by day, red robe darker in the dungeon; sleeve openings wider than on the sprite; a small light fold in the dagger sleeve during the blow; one sleeve end passes through the robe for a frame or two in the fall; shoulders a fifth thinner from the side; coarse fists at the last two distances.",
  "tiers": [
   {
    "skin": "m430_a",
    "label": "Wight A"
   },
   {
    "skin": "m430_b",
    "label": "Wight B"
   },
   {
    "skin": "m430_c",
    "label": "Wight C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/mm7_m430_astra/work/before_install/source_mm7_m430.glb",
   "scale": 111.3,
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
    "Death": 3.6333,
    "Fidget": 2.5667,
    "Hit": 0.5,
    "Running": 0.7333,
    "Standing": 3,
    "Walking": 1,
    "Jog": 0.7,
    "Sprint": 0.56
   },
   "stride": {
    "walking": 1.82,
    "run": 2.399,
    "sprint": 3.795
   },
   "impact": {
    "attack_melee": 0.862,
    "attack_ranged": 0.862
   },
   "attachments": [
    {
     "url": "../../../../level_generation/creatures/mm7_m430_astra/work/before_install/source_mm7_m430_dagger.glb",
     "node": "Dagger"
    }
   ],
   "triangles": [
    6969,
    3483,
    1742,
    871
   ]
  },
  "new": {
   "url": "../../../../level_generation/creatures/mm7_m430_astra/ready/mm7_m430.glb",
   "scale": 111.3,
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
    "Standing": 3.0,
    "Walking": 1.0,
    "Jog": 0.7,
    "Sprint": 0.56,
    "Running": 0.7333,
    "Attack": 1.5,
    "Hit": 0.5,
    "Fidget": 3.0,
    "Death": 1.4667,
    "Dead": 1.0
   },
   "stride": {
    "walking": 1.82,
    "run": 2.399,
    "sprint": 3.795
   },
   "impact": {
    "attack_melee": 0.6,
    "attack_ranged": 0.6
   },
   "attachments": [
    {
     "url": "../../../../level_generation/creatures/mm7_m430_astra/ready/mm7_m430_dagger_astra.glb",
     "node": "Dagger"
    }
   ],
   "triangles": [
    11993,
    3924,
    1571,
    888
   ]
  },
  "pictures": [
   [
    "../../../../level_generation/creatures/mm7_m430_astra/review/claude/stopE/lining_board.jpg",
    "In the game by day and in the dungeon: new left, original sprite right"
   ],
   [
    "../../../../level_generation/creatures/mm7_m430_astra/review/claude/stopE/point_2_attack.jpg",
    "The blow: sprite above, new below"
   ],
   [
    "../../../../level_generation/creatures/mm7_m430_astra/review/claude/stopE/point_3_hit.jpg",
    "The hit reaction: sprite above, new below"
   ],
   [
    "../../../../level_generation/creatures/mm7_m430_astra/review/claude/stopE/level_switches.jpg",
    "The three distance switches"
   ]
  ]
 },
 {
  "id": "mm7_m438",
  "name": "Zombie",
  "world": "MM7",
  "look": "Installed; left is the model before. Finished 27 December: new paint, torn trousers and shin, corpse on the floor, light distance versions. Known: skin darker than the sprite in the dungeon; the club arm rises a little early in the walk; torn arm thinner from the side; round cheek hole and small jags on the headband close up; the sprite spits blood while idling, which needs a game effect.",
  "tiers": [
   {
    "skin": "m438_a",
    "label": "Zombie A"
   },
   {
    "skin": "m438_b",
    "label": "Zombie B"
   },
   {
    "skin": "m438_c",
    "label": "Zombie C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/mm7_m438_astra/work/before_install/source_mm7_m438.glb",
   "scale": 125.1,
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
    "Death": 3.6333,
    "Fidget": 2.8,
    "Hit": 0.5,
    "Running": 0.7333,
    "Standing": 4.2333,
    "Walking": 1.7333,
    "Walk2": 1.2,
    "Jog": 0.8,
    "Sprint": 0.6
   },
   "stride": {
    "walking": 1.6091,
    "run": 2.2022,
    "sprint": 3.5625
   },
   "impact": {
    "attack_melee": 1.182,
    "attack_ranged": 1.182
   },
   "attachments": [
    {
     "url": "../../../../level_generation/creatures/mm7_m438_astra/work/before_install/source_mm7_m438_forearm.glb",
     "node": "Sword"
    }
   ],
   "triangles": [
    7407,
    3702,
    1852,
    925
   ]
  },
  "new": {
   "url": "../../../../level_generation/creatures/mm7_m438_astra/ready/mm7_m438.glb",
   "scale": 125.1,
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
    "Standing": 2.4,
    "Walk2": 1.2,
    "Jog": 0.8,
    "Sprint": 0.6,
    "Attack": 1.7,
    "Hit": 0.8,
    "Fidget": 2.2,
    "Death": 1.4667,
    "Dead": 1.0,
    "Walking": 1.2,
    "Running": 0.8
   },
   "stride": {
    "walking": 1.6091,
    "run": 2.2022,
    "sprint": 3.5625
   },
   "impact": {
    "attack_melee": 0.6,
    "attack_ranged": 0.6
   },
   "attachments": [
    {
     "url": "../../../../level_generation/creatures/mm7_m438_astra/ready/mm7_m438_forearm_astra.glb",
     "node": "Sword"
    }
   ],
   "triangles": [
    11746,
    3599,
    1497,
    897
   ]
  },
  "pictures": [
   [
    "../../../../level_generation/creatures/mm7_m438_astra/review/claude/stopE/game_day.jpg",
    "In the game by day: original sprite, installed, new"
   ],
   [
    "../../../../level_generation/creatures/mm7_m438_astra/review/claude/stopE/game_dungeon.jpg",
    "In the game: dungeon"
   ],
   [
    "../../../../level_generation/creatures/mm7_m438_astra/review/claude/stopE/08_corpse.jpg",
    "The corpse with heights over the floor"
   ],
   [
    "../../../../level_generation/creatures/mm7_m438_astra/review/claude/stopE/switch.jpg",
    "The distance versions"
   ]
  ]
 },
 {
  "id": "mm8_m440",
  "name": "Ogre",
  "world": "MM8",
  "look": "Installed; left is the model before. Finished 27 December: neck behind the helmet and chest corrected, new face, paint, mail skirt and club grip, full swing over the shoulder, corpse on the floor, light distance versions. Known: a sharp corner of the skirt at the raised left hip in the blow, a small one at the belt in the walk; thigh shows for a moment beside the loincloth; the club almost rests behind the shoulder; ragged eye openings close up; arm pelts bulkier than on the sprite; a little lighter than the sprite by day; flat helmet at the last distance; the attack is a quarter second longer than a test expects.",
  "tiers": [
   {
    "skin": "m440_a",
    "label": "Ogre Warrior A"
   },
   {
    "skin": "m440_b",
    "label": "Ogre Warrior B"
   },
   {
    "skin": "m440_c",
    "label": "Ogre Warrior C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/mm8_m440_astra/work/before_install/source_mm8_m440.glb",
   "scale": 154.31227443749754,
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
    "Attack": 1.3667,
    "Dead": 1,
    "Death": 1.3333,
    "Fidget": 2,
    "Hit": 0.5,
    "Running": 0.7333,
    "Standing": 2,
    "Walking": 1.2,
    "Jog": 0.74,
    "Sprint": 0.63
   },
   "stride": {
    "walking": 1.654336,
    "run": 2.7509,
    "sprint": 3.5983
   },
   "impact": {
    "attack_melee": 0.955,
    "attack_ranged": 0.955
   },
   "attachments": [
    {
     "url": "../../../../level_generation/creatures/mm8_m440_astra/work/before_install/source_mm8_m440_club.glb",
     "node": "Club"
    }
   ],
   "triangles": [
    12678,
    7219,
    5032,
    3609
   ]
  },
  "new": {
   "url": "../../../../level_generation/creatures/mm8_m440_astra/ready/mm8_m440.glb",
   "scale": 154.31227443749754,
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
    "Standing": 2.0,
    "Walking": 0.96,
    "Running": 0.7333,
    "Jog": 0.74,
    "Sprint": 0.63,
    "Attack": 1.6,
    "Hit": 0.5,
    "Fidget": 2.4,
    "Death": 1.45,
    "Dead": 1.0
   },
   "stride": {
    "walking": 1.654336,
    "run": 2.7509,
    "sprint": 3.5983
   },
   "impact": {
    "attack_melee": 0.955,
    "attack_ranged": 0.955
   },
   "attachments": [
    {
     "url": "../../../../level_generation/creatures/mm8_m440_astra/ready/mm8_m440_club_astra.glb",
     "node": "Club"
    }
   ],
   "triangles": [
    11986,
    3399,
    1421,
    808
   ]
  },
  "pictures": [
   [
    "../../../../level_generation/creatures/mm8_m440_astra/review/claude/e/8_game.png",
    "In the game: day and dungeon beside the sprite, blow, death, corpse"
   ],
   [
    "../../../../level_generation/creatures/mm8_m440_astra/review/claude/e/6_paint.png",
    "Face, shoulders, guards"
   ],
   [
    "../../../../level_generation/creatures/mm8_m440_astra/review/claude/e/2_wind_up.png",
    "The swing"
   ],
   [
    "../../../../level_generation/creatures/mm8_m440_astra/review/claude/e/1_corpse.png",
    "The corpse"
   ],
   [
    "../../../../level_generation/creatures/mm8_m440_astra/review/claude/e/7_switch.png",
    "The distance versions"
   ]
  ]
 }
];
