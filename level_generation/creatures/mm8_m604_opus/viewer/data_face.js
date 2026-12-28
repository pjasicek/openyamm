// Written by build_leadh.py; do not edit.
export const ROLES = [["standing", "Standing"], ["walking", "Walk"], ["run", "Run"], ["sprint", "Sprint"], ["attack_melee", "Attack, close"], ["attack_ranged", "Attack, ranged"], ["cast", "Cast"], ["hit", "Hit"], ["fidget", "Fidget"], ["dying", "Death"], ["dead", "Dead"]];
export const DATA = [
 {
  "id": "mm8_m604",
  "name": "Ether Knight",
  "world": "MM8",
  "look": "Not installed. New attack of 28 December: faster (1.33 s), with a step and the whole body in the cut. The mantle and the cloth strips in motion, the dropped sword beside the body. Known: the edge of the front strip dips a little into the thigh in the walk; the ranks are hard to tell apart in a dark tomb at 20 m.",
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
   "url": "../../../../level_generation/creatures/mm8_m604_opus/work/face_trial/mm8_m604.glb",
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
    "attack_melee": 0.98,
    "attack_ranged": 0.98
   },
   "attachments": [
    {
     "url": "../../../../level_generation/creatures/mm8_m604_opus/ready/mm8_m604_sword_opus.glb",
     "node": "Sword"
    }
   ],
   "triangles": [
    11625
   ]
  },
  "pictures": []
 }
];
