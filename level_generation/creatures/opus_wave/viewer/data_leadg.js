// Written by build_leadg.py; do not edit.
export const ROLES = [["standing", "Standing"], ["walking", "Walk"], ["run", "Run"], ["sprint", "Sprint"], ["attack_melee", "Attack, close"], ["attack_ranged", "Attack, ranged"], ["cast", "Cast"], ["hit", "Hit"], ["fidget", "Fidget"], ["dying", "Death"], ["dead", "Dead"]];
export const DATA = [
 {
  "id": "mm7_m398",
  "name": "Skeleton warrior",
  "world": "MM7",
  "look": "Installed; left is the model before. Look at the high draw and the cut across in Attack, the heap in Death. Still seen: the jaw brushes the inside of the collar in the attack; at a distance the ribs are painted, not modelled.",
  "tiers": [
   {
    "skin": "m398_a",
    "label": "Skeleton Warrior A"
   },
   {
    "skin": "m398_b",
    "label": "Skeleton Warrior B"
   },
   {
    "skin": "m398_c",
    "label": "Skeleton Warrior C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/mm7_m398_opus/work/before_install/source_mm7_m398.glb",
   "scale": 125.67,
   "clips": {
    "standing": "Standing",
    "walking": "Walking",
    "run": "Jog",
    "sprint": "Sprint",
    "attack_melee": "Attack",
    "attack_ranged": "Attack",
    "cast": "Attack",
    "hit": "Hit",
    "fidget": "FidgetLong",
    "dying": "Death",
    "dead": "Dead"
   },
   "extra": [
    "Fidget",
    "Running"
   ],
   "seconds": {
    "Standing": 2.0,
    "Walking": 1.0,
    "Running": 0.67,
    "Jog": 0.74,
    "Sprint": 0.6,
    "Attack": 1.311,
    "Hit": 0.75,
    "Fidget": 1.0,
    "FidgetLong": 2.25,
    "Death": 0.75,
    "Dead": 1.0
   },
   "stride": {
    "walking": 1.4508,
    "run": 1.2224,
    "sprint": 1.6588
   },
   "impact": {
    "attack_melee": 0.75,
    "attack_ranged": 0.75
   },
   "attachments": [
    {
     "url": "../../../../assets_source/worlds/mm7/models/mm7_m398_sword.glb",
     "node": "Sword"
    },
    {
     "url": "../../../../assets_source/worlds/mm7/models/mm7_m398_arrows.glb",
     "node": "Arrows"
    },
    {
     "url": "../../../../assets_source/worlds/mm7/models/mm7_m398_arrows_flank.glb",
     "node": "ArrowsFlank"
    }
   ],
   "triangles": [
    8187,
    4268,
    2037,
    812
   ]
  },
  "new": {
   "url": "../../../../level_generation/creatures/mm7_m398_opus/ready/mm7_m398.glb",
   "scale": 125.67,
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
   "extra": [
    "FidgetLong",
    "Jog"
   ],
   "seconds": {
    "Attack": 1.5,
    "Dead": 1.0,
    "Death": 1.5,
    "Fidget": 2.7,
    "Hit": 0.7667,
    "Running": 0.6667,
    "Sprint": 0.5333,
    "Standing": 2.4,
    "Walking": 0.9,
    "Jog": 0.6667,
    "FidgetLong": 2.7
   },
   "stride": {
    "walking": 1.5,
    "run": 2.3,
    "sprint": 3.0
   },
   "impact": {
    "attack_melee": 0.767,
    "attack_ranged": 0.767
   },
   "attachments": [
    {
     "url": "../../../../level_generation/creatures/mm7_m398_opus/ready/mm7_m398_sword_opus.glb",
     "node": "Sword"
    },
    {
     "url": "../../../../level_generation/creatures/mm7_m398_opus/ready/mm7_m398_arrows_opus.glb",
     "node": "Arrows"
    },
    {
     "url": "../../../../level_generation/creatures/mm7_m398_opus/ready/mm7_m398_arrows_flank_opus.glb",
     "node": "ArrowsFlank"
    }
   ],
   "triangles": [
    11995,
    3579,
    1350,
    889
   ]
  },
  "pictures": [
   [
    "../../../../level_generation/creatures/mm7_m398_opus/review/dark/viewer.png",
    "Sockets, mouth and boots: installed, before, and two lighter paints (b was taken)"
   ],
   [
    "../../../../level_generation/creatures/mm7_m398_opus/review/dark/levels.png",
    "The distance levels with the new paint"
   ],
   [
    "../../../../level_generation/creatures/mm7_m398_opus/review/dark/final_tiers_3_18m.png",
    "All three colours in the game, by day and in a dark tomb"
   ],
   [
    "../../../../level_generation/creatures/mm7_m398_opus/review/claude/lods_attack.png",
    "Attack at every level (before the new paint)"
   ],
   [
    "../../../../level_generation/creatures/mm7_m398_opus/review/claude/hip_fixed.png",
    "Last repair: thigh bone inside the cloth"
   ]
  ]
 },
 {
  "id": "mm6_ske",
  "name": "Skeleton",
  "world": "MM6",
  "look": "Installed; left is the model before. Look at the new skull, the cutlass stroke from over the head and the fall. Still seen: four left fingertips turn fast when he is hit; the thin outer shin bone breaks into dots at a distance.",
  "tiers": [
   {
    "skin": "ske_a",
    "label": "Skeleton A"
   },
   {
    "skin": "ske_b",
    "label": "Skeleton B"
   },
   {
    "skin": "ske_c",
    "label": "Skeleton C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/mm6_ske_opus/work/before_install/source_mm6_ske.glb",
   "scale": 123.6,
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
    "Attack": 1.5,
    "Dead": 1.0,
    "Death": 2.8333,
    "Fidget": 1.2083,
    "Hit": 0.75,
    "Running": 0.7083,
    "Standing": 2.5,
    "Walking": 1.0833,
    "Walk2": 0.92,
    "Jog": 0.76,
    "Sprint": 0.62
   },
   "stride": {
    "walking": 1.5398,
    "run": 2.5469,
    "sprint": 3.6026
   },
   "impact": {
    "attack_melee": 0.912
   },
   "attachments": [
    {
     "url": "../../../../assets_source/worlds/mm6/models/mm6_ske_sword.glb",
     "node": "Sword"
    }
   ],
   "triangles": [
    6292,
    3116,
    2811,
    1855
   ]
  },
  "new": {
   "url": "../../../../level_generation/creatures/mm6_ske_opus/ready/mm6_ske.glb",
   "scale": 123.6,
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
   "extra": [
    "Jog",
    "Walk2"
   ],
   "seconds": {
    "Attack": 1.4333,
    "Death": 1.6,
    "Dead": 0.0333,
    "Hit": 0.7667,
    "Fidget": 2.4,
    "Standing": 3.0,
    "Walking": 1.0667,
    "Running": 0.7,
    "Sprint": 0.5667,
    "Walk2": 1.0667,
    "Jog": 0.7
   },
   "stride": {
    "walking": 1.52,
    "run": 2.75,
    "sprint": 3.45
   },
   "impact": {
    "attack_melee": 0.6
   },
   "attachments": [
    {
     "url": "../../../../level_generation/creatures/mm6_ske_opus/ready/mm6_ske_sword_opus.glb",
     "node": "Sword"
    }
   ],
   "triangles": [
    12000,
    3712,
    1406,
    767
   ]
  },
  "pictures": [
   [
    "../../../../level_generation/creatures/mm6_ske_opus/review/dark/before_after.png",
    "The new skull: installed, before and after the lighter dark places"
   ],
   [
    "../../../../level_generation/creatures/mm6_ske_opus/review/head/1_one_metre.png",
    "The skull in the game at 1 m: installed, our first one, the new one (before the lighter paint)"
   ],
   [
    "../../../../level_generation/creatures/mm6_ske_opus/review/dark/game_heads.png",
    "Heads in the game"
   ],
   [
    "../../../../level_generation/creatures/mm6_ske_opus/review/reduce/levels_real_size.png",
    "All distance levels at real size"
   ]
  ]
 },
 {
  "id": "mm8_m628",
  "name": "Skeleton archer",
  "world": "MM8",
  "look": "Installed; left is the model before. Look at the draw and the shot in Attack and at the rolling fall. Still seen: a pixel or two of sky or red in the armhole at the farthest level; inside of coat and chest change brightness a little at the far switches.",
  "tiers": [
   {
    "skin": "m628_a",
    "label": "Skeletons Archer A"
   },
   {
    "skin": "m628_b",
    "label": "Skeletons Archer B"
   },
   {
    "skin": "m628_c",
    "label": "Skeletons Archer C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/mm8_m628_opus/work/before_install/source_mm8_m628.glb",
   "scale": 140.87076500163997,
   "clips": {
    "standing": "Standing",
    "walking": "Walk2",
    "run": "WalkFast",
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
    "Attack": 1.2333,
    "Dead": 1,
    "Death": 1.0333,
    "Fidget": 0.5,
    "Hit": 0.5,
    "Standing": 2,
    "Walking": 0.8,
    "Walk2": 1.15,
    "WalkFast": 0.84
   },
   "stride": {
    "walking": 1.2501,
    "run": 1.8966
   },
   "impact": {
    "attack_melee": 0.903,
    "attack_ranged": 0.903
   },
   "attachments": [],
   "triangles": [
    10243,
    5066,
    3556,
    2041
   ]
  },
  "new": {
   "url": "../../../../level_generation/creatures/mm8_m628_opus/ready/mm8_m628.glb",
   "scale": 140.87076500163997,
   "clips": {
    "standing": "Standing",
    "walking": "Walk",
    "run": "Run",
    "attack_melee": "Attack",
    "attack_ranged": "Attack",
    "hit": "Hit",
    "fidget": "Fidget",
    "dying": "Death",
    "dead": "Dead"
   },
   "extra": [
    "Walk2",
    "WalkFast",
    "Walking"
   ],
   "seconds": {
    "Attack": 1.3333,
    "Dead": 1.0,
    "Death": 1.4,
    "Fidget": 2.4,
    "Hit": 0.8667,
    "Run": 0.9,
    "Standing": 2.0,
    "Walk": 1.2,
    "Walk2": 1.2,
    "Walking": 1.2,
    "WalkFast": 0.9
   },
   "stride": {
    "walking": 1.36,
    "run": 2.34
   },
   "impact": {
    "attack_melee": 0.9,
    "attack_ranged": 0.9
   },
   "attachments": [],
   "triangles": [
    11964,
    3885,
    1563,
    774
   ]
  },
  "pictures": [
   [
    "../../../../level_generation/creatures/mm8_m628_opus/review/dark/before_after.png",
    "Installed, before and after the lighter dark places"
   ],
   [
    "../../../../level_generation/creatures/mm8_m628_opus/review/dark/game.png",
    "In the game"
   ],
   [
    "../../../../level_generation/creatures/mm8_m628_opus/review/far/6_teeth_lod0_lod1.png",
    "Teeth at the first distance switch (old dark paint)"
   ],
   [
    "../../../../level_generation/creatures/mm8_m628_opus/review/far/7_all_levels_real_size.png",
    "All distance levels at real size"
   ]
  ]
 },
 {
  "id": "mm7_m270",
  "name": "Lich",
  "world": "MM7",
  "look": "Installed; left is the model before. Look at the spell from the staff in Attack, the skirt in the walk and the fall. Still seen: the inside of the golden skirt gets lighter at the first distance switch, also under the raised skirt in the fall; two fingers turn fast in the attack.",
  "tiers": [
   {
    "skin": "m270_a",
    "label": "Lich A"
   },
   {
    "skin": "m270_b",
    "label": "Lich B"
   },
   {
    "skin": "m270_c",
    "label": "Lich C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/mm7_m270_opus/work/before_install/source_mm7_m270.glb",
   "scale": 116.9,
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
    "Attack": 1.4667,
    "Dead": 1.0,
    "Death": 3.6333,
    "Fidget": 2.5667,
    "Hit": 0.5,
    "Running": 0.7333,
    "Standing": 3,
    "Walking": 1,
    "Walk2": 1.1,
    "Jog": 0.7
   },
   "stride": {
    "walking": 1.7572,
    "run": 2.2601
   },
   "impact": {
    "attack_melee": 0.906,
    "attack_ranged": 0.906,
    "cast": 0.906
   },
   "attachments": [
    {
     "url": "../../../../assets_source/worlds/mm7/models/mm7_m270_staff.glb",
     "node": "Staff"
    }
   ],
   "triangles": [
    7054,
    3507,
    1754,
    881
   ]
  },
  "new": {
   "url": "../../../../level_generation/creatures/mm7_m270_opus/ready/mm7_m270.glb",
   "scale": 116.9,
   "clips": {
    "standing": "Standing",
    "walking": "Walking",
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
    "Walk2"
   ],
   "seconds": {
    "Standing": 3.0,
    "Walking": 0.9667,
    "Jog": 0.6,
    "Attack": 1.4,
    "Hit": 0.8,
    "Fidget": 2.6,
    "Death": 1.8,
    "Dead": 0.5,
    "Walk2": 0.9667,
    "Running": 0.6
   },
   "stride": {
    "walking": 1.23,
    "run": 1.55
   },
   "impact": {
    "attack_melee": 0.633,
    "attack_ranged": 0.633,
    "cast": 0.633
   },
   "attachments": [
    {
     "url": "../../../../level_generation/creatures/mm7_m270_opus/ready/mm7_m270_staff_opus.glb",
     "node": "Staff"
    }
   ],
   "triangles": [
    11932,
    3397,
    1348,
    699
   ]
  },
  "pictures": [
   [
    "../../../../level_generation/creatures/mm7_m270_opus/review/dark/before_after.png",
    "Hood, mouth and nose: installed, before, now"
   ],
   [
    "../../../../level_generation/creatures/mm7_m270_opus/review/dark/before_after_game.png",
    "The same in the game by day"
   ],
   [
    "../../../../level_generation/creatures/mm7_m270_opus/review/mail_colour/viewer.png",
    "Mail colour: with the patches, and without (the king became more golden afterwards)"
   ],
   [
    "../../../../level_generation/creatures/mm7_m270_opus/review/dark/attack_all_levels.png",
    "Attack at every distance level"
   ],
   [
    "../../../../level_generation/creatures/mm7_m270_opus/review/dark/fall_all_levels.png",
    "The fall at every distance level"
   ]
  ]
 },
 {
  "id": "mm8_m468",
  "name": "Vampire",
  "world": "MM8",
  "look": "Installed; left is the model before. Look at the face up close, the claw stroke in Attack and the spell. Still seen: a few pixels of skin through the cloth in some frames; the far mouth is only a dark spot; the web spines get thinner at a distance.",
  "tiers": [
   {
    "skin": "m468_a",
    "label": "Vampire (monster) A"
   },
   {
    "skin": "m468_b",
    "label": "Vampire (monster) B"
   },
   {
    "skin": "m468_c",
    "label": "Vampire (monster) C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/mm8_m468_opus/work/before_install/source_mm8_m468.glb",
   "scale": 114.47878993180241,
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
    "Attack": 2,
    "Cast": 1.6667,
    "Dead": 1,
    "Death": 1.2,
    "Fidget": 1.3333,
    "Hit": 0.5,
    "Running": 0.7333,
    "Standing": 4.0333,
    "Walking": 1.4333,
    "Walk2": 0.9,
    "Jog": 0.76,
    "Sprint": 0.6
   },
   "stride": {
    "walking": 1.7799,
    "run": 3.0055,
    "sprint": 4.1083
   },
   "impact": {
    "attack_melee": 1.482,
    "attack_ranged": 1.482,
    "cast": 1.1666666666666667
   },
   "attachments": [],
   "triangles": [
    6776,
    3388,
    1693,
    846
   ]
  },
  "new": {
   "url": "../../../../level_generation/creatures/mm8_m468_opus/ready/mm8_m468.glb",
   "scale": 114.47878993180241,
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
    "Attack": 1.1667,
    "Cast": 1.2333,
    "Dead": 1.0,
    "Death": 1.9,
    "Fidget": 2.6,
    "Hit": 0.5333,
    "Jog": 0.8,
    "Running": 0.8,
    "Sprint": 0.5333,
    "Standing": 3.0,
    "Walk2": 1.0667,
    "Walking": 1.0667
   },
   "stride": {
    "walking": 1.738,
    "run": 3.228,
    "sprint": 3.064
   },
   "impact": {
    "attack_melee": 0.5,
    "attack_ranged": 0.5,
    "cast": 0.6
   },
   "attachments": [],
   "triangles": [
    11986,
    3512,
    1357,
    698
   ]
  },
  "pictures": [
   [
    "../../../../level_generation/creatures/mm8_m468_opus/review/reduce/face_old_before_new.png",
    "The face: installed, our earlier one, now"
   ],
   [
    "../../../../level_generation/creatures/mm8_m468_opus/review/dark/tiers.png",
    "All colours: installed, before and after the lighter dark places"
   ],
   [
    "../../../../level_generation/creatures/mm8_m468_opus/review/dark/day.png",
    "In the game by day, 1 to 10 m"
   ],
   [
    "../../../../level_generation/creatures/mm8_m468_opus/review/reduce/fangs_lod0_lod1.png",
    "Fangs at the distance switches, enlarged"
   ],
   [
    "../../../../level_generation/creatures/mm8_m468_opus/review/dark/all_levels_real_size.png",
    "All distance levels at real size"
   ]
  ]
 }
];
