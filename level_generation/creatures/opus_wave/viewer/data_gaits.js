// Written by build_gaits.py; do not edit.
export const ROLES = [["standing", "Standing"], ["walking", "Walk"], ["run", "Run"], ["sprint", "Sprint"], ["attack_melee", "Attack, close"], ["attack_ranged", "Attack, ranged"], ["cast", "Cast"], ["hit", "Hit"], ["fidget", "Fidget"], ["dying", "Death"], ["dead", "Dead"]];
export const DATA = [
 {
  "id": "mm6_gua",
  "name": "Guard",
  "world": "MM6",
  "tiers": [
   {
    "skin": "gua_a",
    "label": "Guard A"
   },
   {
    "skin": "gua_b",
    "label": "Guard B"
   },
   {
    "skin": "gua_c",
    "label": "Guard C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/opus_wave/work/before_gait_install/mm6_gua.glb",
   "scale": 107.27,
   "clips": {
    "standing": "Standing",
    "walking": "Walk2",
    "run": "Jog",
    "sprint": "Running"
   },
   "extra": [
    "Walking"
   ],
   "seconds": {
    "Attack": 0.8333,
    "Attack2": 0.9667,
    "Dead": 1.0,
    "Death": 1.9,
    "Fidget": 2.0,
    "Hit": 0.9,
    "Jog": 0.6,
    "Running": 0.5,
    "Standing": 1.7,
    "Walk2": 1.0667,
    "Walking": 1.0
   },
   "stride": {
    "walking": 1.84,
    "run": 2.37,
    "sprint": 3.6
   },
   "impact": {},
   "attachments": [
    {
     "url": "../../../../assets_source/worlds/mm6/models/mm6_gua_halberd.glb",
     "node": "Xbase"
    }
   ],
   "triangles": [
    11948,
    5040,
    2200,
    1200
   ]
  },
  "new": {
   "url": "../../../../level_generation/creatures/mm6_gua_astra/work/gait/mm6_gua.glb",
   "scale": 107.27,
   "clips": {
    "standing": "Standing",
    "walking": "Walk2",
    "run": "Jog",
    "sprint": "Running"
   },
   "extra": [
    "Walking"
   ],
   "seconds": {
    "Attack": 0.8333,
    "Attack2": 0.9667,
    "Dead": 1.0,
    "Death": 1.9,
    "Fidget": 2.0,
    "Hit": 0.9,
    "Jog": 0.6,
    "Running": 0.5,
    "Standing": 1.7,
    "Walk2": 1.0667,
    "Walking": 1.0
   },
   "stride": {
    "walking": 1.84,
    "run": 2.37,
    "sprint": 3.6
   },
   "impact": {},
   "attachments": [
    {
     "url": "../../../../assets_source/worlds/mm6/models/mm6_gua_halberd.glb",
     "node": "Xbase"
    }
   ],
   "triangles": [
    11948,
    5040,
    2200,
    1200
   ]
  },
  "look": "Repaired: Walk2, Jog, Running, Walking. Nothing else changed.",
  "pictures": [
   [
    "../../../../level_generation/creatures/mm6_gua_astra/work/gait/strip_mm6_gua.png",
    "Old and new in stills, front and side"
   ]
  ]
 },
 {
  "id": "mm6_nobl",
  "name": "Swordsman (nobleman)",
  "world": "MM6",
  "tiers": [
   {
    "skin": "nobl_a",
    "label": "Nobleman A"
   },
   {
    "skin": "nobl_b",
    "label": "Nobleman B"
   },
   {
    "skin": "nobl_c",
    "label": "Nobleman C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/opus_wave/work/before_gait_install/mm6_nobl.glb",
   "scale": 109.874099,
   "clips": {
    "standing": "Standing",
    "walking": "Walk2",
    "run": "Jog",
    "sprint": "Sprint"
   },
   "extra": [
    "Walking"
   ],
   "seconds": {
    "Standing": 2.0,
    "Walking": 1.0,
    "Walk2": 0.82,
    "Jog": 0.66,
    "Running": 0.5,
    "Sprint": 0.56,
    "Attack": 1.02,
    "Hit": 0.7,
    "Death": 1.65,
    "Dead": 1.0,
    "Fidget": 2.5
   },
   "stride": {
    "walking": 1.75,
    "run": 2.8,
    "sprint": 4.1
   },
   "impact": {},
   "attachments": [
    {
     "url": "../../../../assets_source/worlds/mm6/models/mm6_nobl_sword.glb",
     "node": "Sword"
    }
   ],
   "triangles": [
    11950,
    3848,
    1520,
    1100
   ]
  },
  "new": {
   "url": "../../../../level_generation/creatures/mm6_nobl_astra/work/gait/mm6_nobl.glb",
   "scale": 109.874099,
   "clips": {
    "standing": "Standing",
    "walking": "Walk2",
    "run": "Jog",
    "sprint": "Sprint"
   },
   "extra": [
    "Walking"
   ],
   "seconds": {
    "Standing": 2.0,
    "Walking": 1.0,
    "Walk2": 0.82,
    "Jog": 0.66,
    "Running": 0.5,
    "Sprint": 0.56,
    "Attack": 1.02,
    "Hit": 0.7,
    "Death": 1.65,
    "Dead": 1.0,
    "Fidget": 2.5
   },
   "stride": {
    "walking": 1.75,
    "run": 2.8,
    "sprint": 4.1
   },
   "impact": {},
   "attachments": [
    {
     "url": "../../../../assets_source/worlds/mm6/models/mm6_nobl_sword.glb",
     "node": "Sword"
    }
   ],
   "triangles": [
    11950,
    3848,
    1520,
    1100
   ]
  },
  "look": "Repaired: Walk2, Jog, Walking. Nothing else changed.",
  "pictures": [
   [
    "../../../../level_generation/creatures/mm6_nobl_astra/work/gait/strip_mm6_nobl.png",
    "Old and new in stills, front and side"
   ]
  ]
 },
 {
  "id": "mm7_m332",
  "name": "Elf villager",
  "world": "MM7",
  "tiers": [
   {
    "skin": "m332_a1",
    "label": "Peasant Elf MaleA A"
   },
   {
    "skin": "m332_a2",
    "label": "Peasant Elf MaleA B"
   },
   {
    "skin": "m332_a3",
    "label": "Peasant Elf MaleA C"
   },
   {
    "skin": "m332_b1",
    "label": "Peasant Elf MaleB A"
   },
   {
    "skin": "m332_b2",
    "label": "Peasant Elf MaleB B"
   },
   {
    "skin": "m332_b3",
    "label": "Peasant Elf MaleB C"
   },
   {
    "skin": "m332_c1",
    "label": "Peasant Elf MaleC A"
   },
   {
    "skin": "m332_c2",
    "label": "Peasant Elf MaleC B"
   },
   {
    "skin": "m332_c3",
    "label": "Peasant Elf MaleC C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/opus_wave/work/before_gait_install/mm7_m332.glb",
   "scale": 102.62,
   "clips": {
    "standing": "Standing",
    "walking": "Walking",
    "run": "Jog"
   },
   "extra": [],
   "seconds": {
    "Standing": 3.0,
    "Walking": 0.9,
    "Jog": 0.8,
    "Hit": 0.5,
    "Death": 1.1,
    "Dead": 1.0,
    "Fidget": 3.3667
   },
   "stride": {
    "walking": 1.224,
    "run": 2.184
   },
   "impact": {},
   "attachments": [],
   "triangles": [
    11936,
    4502,
    1902,
    1034
   ]
  },
  "new": {
   "url": "../../../../level_generation/creatures/mm7_m332_astra/work/gait/mm7_m332.glb",
   "scale": 102.62,
   "clips": {
    "standing": "Standing",
    "walking": "Walking",
    "run": "Jog"
   },
   "extra": [],
   "seconds": {
    "Standing": 3.0,
    "Walking": 0.9,
    "Jog": 0.8,
    "Hit": 0.5,
    "Death": 1.1,
    "Dead": 1.0,
    "Fidget": 3.3667
   },
   "stride": {
    "walking": 1.224,
    "run": 2.184
   },
   "impact": {},
   "attachments": [],
   "triangles": [
    11936,
    4502,
    1902,
    1034
   ]
  },
  "look": "Repaired: Walking, Jog. Nothing else changed.",
  "pictures": [
   [
    "../../../../level_generation/creatures/mm7_m332_astra/work/gait/strip_mm7_m332.png",
    "Old and new in stills, front and side"
   ]
  ]
 },
 {
  "id": "mm7_m352",
  "name": "Villager in a tunic",
  "world": "MM7",
  "tiers": [
   {
    "skin": "m352_aa",
    "label": "Peasant Human1 MaleA A"
   },
   {
    "skin": "m352_ab",
    "label": "Peasant Human1 MaleA B"
   },
   {
    "skin": "m352_ac",
    "label": "Peasant Human1 MaleA C"
   },
   {
    "skin": "m352_ba",
    "label": "Peasant Human1 MaleB A"
   },
   {
    "skin": "m352_bb",
    "label": "Peasant Human1 MaleB B"
   },
   {
    "skin": "m352_bc",
    "label": "Peasant Human1 MaleB C"
   },
   {
    "skin": "m352_ca",
    "label": "Peasant Human1 MaleC A"
   },
   {
    "skin": "m352_cb",
    "label": "Peasant Human1 MaleC B"
   },
   {
    "skin": "m352_cc",
    "label": "Peasant Human1 MaleC C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/opus_wave/work/before_gait_install/mm7_m352.glb",
   "scale": 105.74,
   "clips": {
    "standing": "Standing",
    "walking": "Walking",
    "run": "Jog"
   },
   "extra": [],
   "seconds": {
    "Standing": 3.0,
    "Walking": 1.0,
    "Jog": 0.7333,
    "Hit": 0.7333,
    "Death": 1.2,
    "Dead": 1.0,
    "Fidget": 2.4
   },
   "stride": {
    "walking": 1.25,
    "run": 1.833333
   },
   "impact": {},
   "attachments": [],
   "triangles": [
    12000,
    3536,
    1900,
    1000
   ]
  },
  "new": {
   "url": "../../../../level_generation/creatures/mm7_m352_astra/work/gait/mm7_m352.glb",
   "scale": 105.74,
   "clips": {
    "standing": "Standing",
    "walking": "Walking",
    "run": "Jog"
   },
   "extra": [],
   "seconds": {
    "Standing": 3.0,
    "Walking": 1.0,
    "Jog": 0.7333,
    "Hit": 0.7333,
    "Death": 1.2,
    "Dead": 1.0,
    "Fidget": 2.4
   },
   "stride": {
    "walking": 1.25,
    "run": 1.833333
   },
   "impact": {},
   "attachments": [],
   "triangles": [
    12000,
    3536,
    1900,
    1000
   ]
  },
  "look": "Repaired: Walking, Jog. Nothing else changed.",
  "pictures": [
   [
    "../../../../level_generation/creatures/mm7_m352_astra/work/gait/strip_mm7_m352.png",
    "Old and new in stills, front and side"
   ]
  ]
 },
 {
  "id": "mm7_m362",
  "name": "Villager with puffed sleeves",
  "world": "MM7",
  "tiers": [
   {
    "skin": "m362_aa",
    "label": "Peasant Human2 MaleA A"
   },
   {
    "skin": "m362_ab",
    "label": "Peasant Human2 MaleA B"
   },
   {
    "skin": "m362_ac",
    "label": "Peasant Human2 MaleA C"
   },
   {
    "skin": "m362_ba",
    "label": "Peasant Human2 MaleB A"
   },
   {
    "skin": "m362_bb",
    "label": "Peasant Human2 MaleB B"
   },
   {
    "skin": "m362_bc",
    "label": "Peasant Human2 MaleB C"
   },
   {
    "skin": "m362_ca",
    "label": "Peasant Human2 MaleC A"
   },
   {
    "skin": "m362_cb",
    "label": "Peasant Human2 MaleC B"
   },
   {
    "skin": "m362_cc",
    "label": "Peasant Human2 MaleC C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/opus_wave/work/before_gait_install/mm7_m362.glb",
   "scale": 105.62,
   "clips": {
    "standing": "Standing",
    "walking": "Walking",
    "run": "Jog"
   },
   "extra": [],
   "seconds": {
    "Standing": 3.0,
    "Walking": 1.0,
    "Jog": 0.7333,
    "Hit": 0.7333,
    "Death": 1.2,
    "Dead": 1.0,
    "Fidget": 2.4
   },
   "stride": {
    "walking": 1.33,
    "run": 1.9433333
   },
   "impact": {},
   "attachments": [],
   "triangles": [
    8912,
    4500,
    1900,
    1000
   ]
  },
  "new": {
   "url": "../../../../level_generation/creatures/mm7_m362_astra/work/gait/mm7_m362.glb",
   "scale": 105.62,
   "clips": {
    "standing": "Standing",
    "walking": "Walking",
    "run": "Jog"
   },
   "extra": [],
   "seconds": {
    "Standing": 3.0,
    "Walking": 1.0,
    "Jog": 0.7333,
    "Hit": 0.7333,
    "Death": 1.2,
    "Dead": 1.0,
    "Fidget": 2.4
   },
   "stride": {
    "walking": 1.33,
    "run": 1.9433333
   },
   "impact": {},
   "attachments": [],
   "triangles": [
    8912,
    4500,
    1900,
    1000
   ]
  },
  "look": "Repaired: Walking, Jog. Nothing else changed.",
  "pictures": [
   [
    "../../../../level_generation/creatures/mm7_m362_astra/work/gait/strip_mm7_m362.png",
    "Old and new in stills, front and side"
   ]
  ]
 },
 {
  "id": "mm7_m342",
  "name": "Village woman",
  "world": "MM7",
  "tiers": [
   {
    "skin": "m342_aa",
    "label": "Peasant Human1 FemaleA A"
   },
   {
    "skin": "m342_ab",
    "label": "Peasant Human1 FemaleA B"
   },
   {
    "skin": "m342_ac",
    "label": "Peasant Human1 FemaleA C"
   },
   {
    "skin": "m342_ba",
    "label": "Peasant Human1 FemaleB A"
   },
   {
    "skin": "m342_bb",
    "label": "Peasant Human1 FemaleB B"
   },
   {
    "skin": "m342_bc",
    "label": "Peasant Human1 FemaleB C"
   },
   {
    "skin": "m342_ca",
    "label": "Peasant Human1 FemaleC A"
   },
   {
    "skin": "m342_cb",
    "label": "Peasant Human1 FemaleC B"
   },
   {
    "skin": "m342_cc",
    "label": "Peasant Human1 FemaleC C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/opus_wave/work/before_gait_install/mm7_m342.glb",
   "scale": 102.77,
   "clips": {
    "standing": "Standing",
    "walking": "Walk2",
    "run": "Jog"
   },
   "extra": [
    "Walking"
   ],
   "seconds": {
    "Standing": 2.5,
    "Walk2": 1.0,
    "Walking": 1.0,
    "Jog": 0.7,
    "Hit": 0.7333,
    "Death": 1.8,
    "Dead": 1.0,
    "Fidget": 2.8
   },
   "stride": {
    "walking": 1.28,
    "run": 1.799
   },
   "impact": {},
   "attachments": [],
   "triangles": [
    10152,
    5200,
    2400,
    1218
   ]
  },
  "new": {
   "url": "../../../../level_generation/creatures/mm7_m342_astra/work/gait/mm7_m342.glb",
   "scale": 102.77,
   "clips": {
    "standing": "Standing",
    "walking": "Walk2",
    "run": "Jog"
   },
   "extra": [
    "Walking"
   ],
   "seconds": {
    "Standing": 2.5,
    "Walk2": 1.0,
    "Walking": 1.0,
    "Jog": 0.7,
    "Hit": 0.7333,
    "Death": 1.8,
    "Dead": 1.0,
    "Fidget": 2.8
   },
   "stride": {
    "walking": 1.28,
    "run": 1.799
   },
   "impact": {},
   "attachments": [],
   "triangles": [
    10152,
    5200,
    2400,
    1218
   ]
  },
  "look": "Repaired: Walk2, Jog, Walking. Nothing else changed.",
  "pictures": [
   [
    "../../../../level_generation/creatures/mm7_m342_astra/work/gait/strip_mm7_m342.png",
    "Old and new in stills, front and side"
   ]
  ]
 },
 {
  "id": "mm6_sor1",
  "name": "Sorcerer",
  "world": "MM6",
  "tiers": [
   {
    "skin": "sor1_a",
    "label": "Sorcerer A"
   },
   {
    "skin": "sor1_b",
    "label": "Sorcerer B"
   },
   {
    "skin": "sor1_c",
    "label": "Sorcerer C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/opus_wave/work/before_gait_install/mm6_sor1.glb",
   "scale": 106.121,
   "clips": {
    "standing": "Standing",
    "walking": "Walking",
    "run": "Jog"
   },
   "extra": [],
   "seconds": {
    "Standing": 3.0,
    "Walking": 0.8333,
    "Jog": 0.6,
    "Attack": 1.5,
    "Strike": 1.1333,
    "Cast": 1.8,
    "Hit": 0.7667,
    "Death": 1.6,
    "Dead": 0.1,
    "Fidget": 3.0
   },
   "stride": {
    "walking": 1.56,
    "run": 2.28
   },
   "impact": {},
   "attachments": [
    {
     "url": "../../../../assets_source/worlds/mm6/models/mm6_sor1_staff_astra.glb",
     "node": "B_Staff"
    }
   ],
   "triangles": [
    11809,
    5098,
    2357,
    1244
   ]
  },
  "new": {
   "url": "../../../../level_generation/creatures/mm6_sor1_astra/work/gait/mm6_sor1.glb",
   "scale": 106.121,
   "clips": {
    "standing": "Standing",
    "walking": "Walking",
    "run": "Jog"
   },
   "extra": [],
   "seconds": {
    "Standing": 3.0,
    "Walking": 0.8333,
    "Jog": 0.6,
    "Attack": 1.5,
    "Strike": 1.1333,
    "Cast": 1.8,
    "Hit": 0.7667,
    "Death": 1.6,
    "Dead": 0.1,
    "Fidget": 3.0
   },
   "stride": {
    "walking": 1.56,
    "run": 2.28
   },
   "impact": {},
   "attachments": [
    {
     "url": "../../../../assets_source/worlds/mm6/models/mm6_sor1_staff_astra.glb",
     "node": "B_Staff"
    }
   ],
   "triangles": [
    11809,
    5098,
    2357,
    1244
   ]
  },
  "look": "Repaired: Walking, Jog. Nothing else changed.",
  "pictures": [
   [
    "../../../../level_generation/creatures/mm6_sor1_astra/work/gait/strip_mm6_sor1.png",
    "Old and new in stills, front and side"
   ]
  ]
 },
 {
  "id": "mm6_dru1",
  "name": "Druidess",
  "world": "MM6",
  "tiers": [
   {
    "skin": "dru1_a",
    "label": "Druidess A"
   },
   {
    "skin": "dru1_b",
    "label": "Druidess B"
   },
   {
    "skin": "dru1_c",
    "label": "Druidess C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/opus_wave/work/before_gait_install/mm6_dru1.glb",
   "scale": 110.4,
   "clips": {
    "standing": "Standing",
    "walking": "Walking",
    "run": "Jog"
   },
   "extra": [],
   "seconds": {
    "Standing": 2.6667,
    "Walking": 0.8,
    "Jog": 0.7,
    "Attack": 1.4,
    "Cast": 1.4333,
    "Hit": 0.7,
    "Fidget": 1.8667,
    "Death": 1.1667,
    "Dead": 1.0
   },
   "stride": {
    "walking": 1.22,
    "run": 2.17
   },
   "impact": {},
   "attachments": [],
   "triangles": [
    12788,
    5764,
    2418,
    1308
   ]
  },
  "new": {
   "url": "../../../../level_generation/creatures/mm6_dru1_astra/work/gait/mm6_dru1.glb",
   "scale": 110.4,
   "clips": {
    "standing": "Standing",
    "walking": "Walking",
    "run": "Jog"
   },
   "extra": [],
   "seconds": {
    "Standing": 2.6667,
    "Walking": 0.8,
    "Jog": 0.7,
    "Attack": 1.4,
    "Cast": 1.4333,
    "Hit": 0.7,
    "Fidget": 1.8667,
    "Death": 1.1667,
    "Dead": 1.0
   },
   "stride": {
    "walking": 1.22,
    "run": 2.17
   },
   "impact": {},
   "attachments": [],
   "triangles": [
    12788,
    5764,
    2418,
    1308
   ]
  },
  "look": "Repaired: Jog. Nothing else changed.",
  "pictures": [
   [
    "../../../../level_generation/creatures/mm6_dru1_astra/work/gait/strip_mm6_dru1.png",
    "Old and new in stills, front and side"
   ]
  ]
 },
 {
  "id": "mm6_cle",
  "name": "Cleric",
  "world": "MM6",
  "tiers": [
   {
    "skin": "cle_a",
    "label": "Cleric A"
   },
   {
    "skin": "cle_b",
    "label": "Cleric B"
   },
   {
    "skin": "cle_c",
    "label": "Cleric C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/opus_wave/work/before_gait_install/mm6_cle.glb",
   "scale": 110.0,
   "clips": {
    "standing": "Standing",
    "walking": "Walking",
    "run": "Jog"
   },
   "extra": [],
   "seconds": {
    "Attack": 1.1333,
    "Cast": 1.1333,
    "Dead": 0.0333,
    "Death": 1.75,
    "Fidget": 1.6667,
    "Hit": 0.75,
    "Jog": 0.7,
    "Standing": 4,
    "Walking": 0.8
   },
   "stride": {
    "walking": 1.224,
    "run": 2.128
   },
   "impact": {},
   "attachments": [
    {
     "url": "../../../../assets_source/worlds/mm6/models/mm6_cle_staff_astra.glb",
     "node": "Staff"
    }
   ],
   "triangles": [
    12000,
    6478,
    1976,
    986
   ]
  },
  "new": {
   "url": "../../../../level_generation/creatures/mm6_cle_astra/work/gait/mm6_cle.glb",
   "scale": 110.0,
   "clips": {
    "standing": "Standing",
    "walking": "Walking",
    "run": "Jog"
   },
   "extra": [],
   "seconds": {
    "Attack": 1.1333,
    "Cast": 1.1333,
    "Dead": 0.0333,
    "Death": 1.75,
    "Fidget": 1.6667,
    "Hit": 0.75,
    "Jog": 0.7,
    "Standing": 4,
    "Walking": 0.8
   },
   "stride": {
    "walking": 1.224,
    "run": 2.128
   },
   "impact": {},
   "attachments": [
    {
     "url": "../../../../assets_source/worlds/mm6/models/mm6_cle_staff_astra.glb",
     "node": "Staff"
    }
   ],
   "triangles": [
    12000,
    6478,
    1976,
    986
   ]
  },
  "look": "Repaired: Jog. Nothing else changed.",
  "pictures": [
   [
    "../../../../level_generation/creatures/mm6_cle_astra/work/gait/strip_mm6_cle.png",
    "Old and new in stills, front and side"
   ]
  ]
 },
 {
  "id": "mm6_pmn2",
  "name": "Mage (Xeen: Madman)",
  "world": "MM6",
  "tiers": [
   {
    "skin": "pmn2_a",
    "label": "PeasantM2 A"
   },
   {
    "skin": "pmn2_b",
    "label": "PeasantM2 B"
   },
   {
    "skin": "pmn2_c",
    "label": "PeasantM2 C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/opus_wave/work/before_gait_install/mm6_pmn2.glb",
   "scale": 99.944016,
   "clips": {
    "standing": "Standing",
    "walking": "Walking",
    "run": "Jog"
   },
   "extra": [
    "Running"
   ],
   "seconds": {
    "Standing": 2.0,
    "Walking": 1.05,
    "Jog": 0.7333,
    "Running": 0.6667,
    "Attack": 1.2167,
    "Cast": 1.2167,
    "Hit": 0.75,
    "Death": 1.4167,
    "Dead": 0.0333,
    "Fidget": 3.0
   },
   "stride": {
    "walking": 1.375,
    "run": 1.954
   },
   "impact": {},
   "attachments": [
    {
     "url": "../../../../assets_source/worlds/mm6/models/mm6_pmn2_staff.glb",
     "node": "Staff"
    }
   ],
   "triangles": [
    9000,
    4500,
    1900,
    1000
   ]
  },
  "new": {
   "url": "../../../../level_generation/creatures/mm6_pmn2_astra/work/gait/mm6_pmn2.glb",
   "scale": 99.944016,
   "clips": {
    "standing": "Standing",
    "walking": "Walking",
    "run": "Jog"
   },
   "extra": [
    "Running"
   ],
   "seconds": {
    "Standing": 2.0,
    "Walking": 1.05,
    "Jog": 0.7333,
    "Running": 0.6667,
    "Attack": 1.2167,
    "Cast": 1.2167,
    "Hit": 0.75,
    "Death": 1.4167,
    "Dead": 0.0333,
    "Fidget": 3.0
   },
   "stride": {
    "walking": 1.375,
    "run": 1.954
   },
   "impact": {},
   "attachments": [
    {
     "url": "../../../../assets_source/worlds/mm6/models/mm6_pmn2_staff.glb",
     "node": "Staff"
    }
   ],
   "triangles": [
    9000,
    4500,
    1900,
    1000
   ]
  },
  "look": "Repaired: Jog, Running. Nothing else changed.",
  "pictures": [
   [
    "../../../../level_generation/creatures/mm6_pmn2_astra/work/gait/strip_mm6_pmn2.png",
    "Old and new in stills, front and side"
   ]
  ]
 },
 {
  "id": "mm6_figc",
  "name": "Fighter in chain mail",
  "world": "MM6",
  "tiers": [
   {
    "skin": "figc_a",
    "label": "FighterChain A"
   },
   {
    "skin": "figc_b",
    "label": "FighterChain B"
   },
   {
    "skin": "figc_c",
    "label": "FighterChain C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/opus_wave/work/before_gait_install/mm6_figc.glb",
   "scale": 126.027899,
   "clips": {
    "standing": "Standing",
    "walking": "Walking",
    "run": "Jog",
    "sprint": "Sprint"
   },
   "extra": [],
   "seconds": {
    "Attack": 1.5,
    "Dead": 1.0,
    "Death": 3.6333,
    "Fidget": 2.8333,
    "Hit": 0.5,
    "Running": 0.7333,
    "Standing": 3.0,
    "Walking": 0.8,
    "Jog": 0.78,
    "Sprint": 0.6
   },
   "stride": {
    "walking": 1.783,
    "run": 3.0072,
    "sprint": 3.798
   },
   "impact": {},
   "attachments": [
    {
     "url": "../../../../assets_source/worlds/mm6/models/mm6_figc_axe.glb",
     "node": "Axe"
    },
    {
     "url": "../../../../assets_source/worlds/mm6/models/mm6_figc_shield.glb",
     "node": "Shield"
    }
   ],
   "triangles": [
    11998,
    5998,
    2999,
    2399
   ]
  },
  "new": {
   "url": "../../../../level_generation/creatures/mm6_figc_astra/work/gait/mm6_figc.glb",
   "scale": 126.027899,
   "clips": {
    "standing": "Standing",
    "walking": "Walking",
    "run": "Jog",
    "sprint": "Sprint"
   },
   "extra": [],
   "seconds": {
    "Attack": 1.5,
    "Dead": 1.0,
    "Death": 3.6333,
    "Fidget": 2.8333,
    "Hit": 0.5,
    "Running": 0.7333,
    "Standing": 3.0,
    "Walking": 0.8,
    "Jog": 0.78,
    "Sprint": 0.6
   },
   "stride": {
    "walking": 1.783,
    "run": 3.0072,
    "sprint": 3.798
   },
   "impact": {},
   "attachments": [
    {
     "url": "../../../../assets_source/worlds/mm6/models/mm6_figc_axe.glb",
     "node": "Axe"
    },
    {
     "url": "../../../../assets_source/worlds/mm6/models/mm6_figc_shield.glb",
     "node": "Shield"
    }
   ],
   "triangles": [
    11998,
    5998,
    2999,
    2399
   ]
  },
  "look": "Repaired: Sprint. Nothing else changed.",
  "pictures": [
   [
    "../../../../level_generation/creatures/mm6_figc_astra/work/gait/strip_mm6_figc.png",
    "Old and new in stills, front and side"
   ]
  ]
 },
 {
  "id": "mm7_m372",
  "name": "Village woman 2",
  "world": "MM7",
  "tiers": [
   {
    "skin": "m372_aa",
    "label": "Peasant Human2 FemaleA A"
   },
   {
    "skin": "m372_ab",
    "label": "Peasant Human2 FemaleA B"
   },
   {
    "skin": "m372_ac",
    "label": "Peasant Human2 FemaleA C"
   },
   {
    "skin": "m372_ba",
    "label": "Peasant Human2 FemaleB A"
   },
   {
    "skin": "m372_bb",
    "label": "Peasant Human2 FemaleB B"
   },
   {
    "skin": "m372_bc",
    "label": "Peasant Human2 FemaleB C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/opus_wave/work/before_gait_install/mm7_m372.glb",
   "scale": 102.9,
   "clips": {
    "standing": "Standing",
    "walking": "Walk2",
    "run": "Jog"
   },
   "extra": [
    "Walking"
   ],
   "seconds": {
    "Standing": 2.5,
    "Walk2": 1.0,
    "Walking": 1.0,
    "Jog": 0.7,
    "Hit": 0.875,
    "Fidget": 3.0333,
    "Death": 1.8667,
    "Dead": 1.0
   },
   "stride": {
    "walking": 1.35,
    "run": 1.597
   },
   "impact": {},
   "attachments": [],
   "triangles": [
    11976,
    4580,
    1934,
    1132
   ]
  },
  "new": {
   "url": "../../../../level_generation/creatures/mm7_m372_astra/work/gait/mm7_m372.glb",
   "scale": 102.9,
   "clips": {
    "standing": "Standing",
    "walking": "Walk2",
    "run": "Jog"
   },
   "extra": [
    "Walking"
   ],
   "seconds": {
    "Standing": 2.5,
    "Walk2": 1.0,
    "Walking": 1.0,
    "Jog": 0.7,
    "Hit": 0.875,
    "Fidget": 3.0333,
    "Death": 1.8667,
    "Dead": 1.0
   },
   "stride": {
    "walking": 1.35,
    "run": 1.597
   },
   "impact": {},
   "attachments": [],
   "triangles": [
    11976,
    4580,
    1934,
    1132
   ]
  },
  "look": "Repaired: Walk2, Jog, Walking. Nothing else changed.",
  "pictures": [
   [
    "../../../../level_generation/creatures/mm7_m372_astra/work/gait/strip_mm7_m372.png",
    "Old and new in stills, front and side"
   ]
  ]
 },
 {
  "id": "mm7_m406",
  "name": "Swordsman (MM7)",
  "world": "MM7",
  "tiers": [
   {
    "skin": "m406_a",
    "label": "Swordsman A"
   },
   {
    "skin": "m406_b",
    "label": "Swordsman B"
   },
   {
    "skin": "m406_c",
    "label": "Swordsman C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/opus_wave/work/before_gait_install/mm7_m406.glb",
   "scale": 119.0,
   "clips": {
    "standing": "Standing",
    "walking": "Walking",
    "run": "Jog",
    "sprint": "Sprint"
   },
   "extra": [
    "Running"
   ],
   "seconds": {
    "Attack": 1.4667,
    "Dead": 1,
    "Death": 1.1,
    "Fidget": 2.2667,
    "Hit": 0.8667,
    "Jog": 0.6333,
    "Running": 0.5333,
    "Sprint": 0.4667,
    "Standing": 2,
    "Walking": 1
   },
   "stride": {
    "walking": 1.7,
    "run": 2.08,
    "sprint": 2.71
   },
   "impact": {},
   "attachments": [
    {
     "url": "../../../../assets_source/worlds/mm7/models/mm7_m406_sword.glb",
     "node": "Sword"
    }
   ],
   "triangles": [
    10560,
    4998,
    2020,
    1202
   ]
  },
  "new": {
   "url": "../../../../level_generation/creatures/mm7_m406_astra/work/gait/mm7_m406.glb",
   "scale": 119.0,
   "clips": {
    "standing": "Standing",
    "walking": "Walking",
    "run": "Jog",
    "sprint": "Sprint"
   },
   "extra": [
    "Running"
   ],
   "seconds": {
    "Attack": 1.4667,
    "Dead": 1,
    "Death": 1.1,
    "Fidget": 2.2667,
    "Hit": 0.8667,
    "Jog": 0.6333,
    "Running": 0.5333,
    "Sprint": 0.4667,
    "Standing": 2,
    "Walking": 1
   },
   "stride": {
    "walking": 1.7,
    "run": 2.08,
    "sprint": 2.71
   },
   "impact": {},
   "attachments": [
    {
     "url": "../../../../assets_source/worlds/mm7/models/mm7_m406_sword.glb",
     "node": "Sword"
    }
   ],
   "triangles": [
    10560,
    4998,
    2020,
    1202
   ]
  },
  "look": "Repaired: Walking, Jog, Sprint, Running. Nothing else changed.",
  "pictures": [
   [
    "../../../../level_generation/creatures/mm7_m406_astra/work/gait/strip_mm7_m406.png",
    "Old and new in stills, front and side"
   ]
  ]
 },
 {
  "id": "mm7_m426",
  "name": "Warlock",
  "world": "MM7",
  "tiers": [
   {
    "skin": "m426_a",
    "label": "Warlock A"
   },
   {
    "skin": "m426_b",
    "label": "Warlock B"
   },
   {
    "skin": "m426_c",
    "label": "Warlock C"
   }
  ],
  "old": {
   "url": "../../../../level_generation/creatures/opus_wave/work/before_gait_install/mm7_m426.glb",
   "scale": 109.0,
   "clips": {
    "standing": "Standing",
    "walking": "Walking",
    "run": "Jog"
   },
   "extra": [],
   "seconds": {
    "Standing": 3.0,
    "Walking": 0.6667,
    "Jog": 0.5333,
    "Attack": 1.3333,
    "Cast": 1.6,
    "Hit": 0.7667,
    "Death": 1.6,
    "Dead": 0.1,
    "Fidget": 3.3333
   },
   "stride": {
    "walking": 1.2312,
    "run": 1.96992
   },
   "impact": {},
   "attachments": [
    {
     "url": "../../../../assets_source/worlds/mm7/models/mm7_m426_wand_astra.glb",
     "node": "Staff"
    }
   ],
   "triangles": [
    11962,
    5792,
    2500,
    1014
   ]
  },
  "new": {
   "url": "../../../../level_generation/creatures/mm7_m426_astra/work/gait/mm7_m426.glb",
   "scale": 109.0,
   "clips": {
    "standing": "Standing",
    "walking": "Walking",
    "run": "Jog"
   },
   "extra": [],
   "seconds": {
    "Standing": 3.0,
    "Walking": 0.6667,
    "Jog": 0.5333,
    "Attack": 1.3333,
    "Cast": 1.6,
    "Hit": 0.7667,
    "Death": 1.6,
    "Dead": 0.1,
    "Fidget": 3.3333
   },
   "stride": {
    "walking": 1.2312,
    "run": 1.96992
   },
   "impact": {},
   "attachments": [
    {
     "url": "../../../../assets_source/worlds/mm7/models/mm7_m426_wand_astra.glb",
     "node": "Staff"
    }
   ],
   "triangles": [
    11962,
    5792,
    2500,
    1014
   ]
  },
  "look": "Repaired: Jog. Nothing else changed.",
  "pictures": [
   [
    "../../../../level_generation/creatures/mm7_m426_astra/work/gait/strip_mm7_m426.png",
    "Old and new in stills, front and side"
   ]
  ]
 }
];
