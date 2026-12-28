// The ready-made parties the owner chose (27 December 2026); points and skills: README.md. add: attribute changes in
// the order Might, Intellect, Personality, Endurance, Accuracy, Speed, Luck. jadame: what Standard's caster swap makes of
// the hero there. The names only stand for the game's own random ones. check_parties.py checks every hero.
window.PARTIES = [
 {"id": "std1", "ruleset": "standard", "tag": "MM8 promotions", "heroes": [
  {"name": "Hank", "pc": "7pc17", "race": 8, "sex": 0, "cls": "Knight", "add": [16, -2, -2, 5, 0, 8, 0], "picks": ["Bow", "RepairItem"]},
  {"name": "Bert", "pc": "pc23", "race": 4, "sex": 0, "cls": "Troll", "add": [16, -2, -2, 16, 1, 0, 0], "picks": ["LeatherArmor", "Bodybuilding"]},
  {"name": "Floyd", "pc": "pc21", "race": 3, "sex": 0, "cls": "Minotaur", "add": [16, -2, 0, 6, 2, 0, 0], "picks": ["ChainArmor", "DisarmTraps"]},
  {"name": "Hana", "pc": "7pc16", "race": 9, "sex": 1, "cls": "Cleric", "add": [-2, -2, 14, 12, 0, 0, 1], "picks": ["SpiritMagic", "Merchant"], "jadame": {"cls": "Priest", "picks": ["SpiritMagic", "Merchant"]}},
  {"name": "Edmond", "pc": "7pc14", "race": 9, "sex": 0, "cls": "Sorcerer", "add": [-2, 14, -2, 12, 0, 0, 1], "picks": ["AirMagic", "IdentifyItem"], "jadame": {"cls": "Necromancer", "picks": ["FireMagic", "AirMagic"]}}]},
 {"id": "std2", "ruleset": "standard", "tag": "MM8 promotions", "heroes": [
  {"name": "Aaron", "pc": "pc25", "race": 5, "sex": 0, "cls": "Dragon", "add": [1, 0, -2, 10, 6, 0, 0], "picks": ["Regeneration", "Learning"]},
  {"name": "Enoch", "pc": "pc26", "race": 5, "sex": 0, "cls": "Dragon", "add": [1, 0, -2, 10, 6, 0, 0], "picks": ["Regeneration", "Learning"]},
  {"name": "Homer", "pc": "pc39", "race": 5, "sex": 0, "cls": "Dragon", "add": [1, 0, -2, 10, 6, 0, 0], "picks": ["Perception", "Learning"]},
  {"name": "Darina", "pc": "7pc16", "race": 9, "sex": 1, "cls": "Cleric", "add": [-2, -2, 14, 12, 0, 0, 1], "picks": ["SpiritMagic", "Merchant"], "jadame": {"cls": "Priest", "picks": ["SpiritMagic", "Merchant"]}},
  {"name": "Calvin", "pc": "7pc14", "race": 9, "sex": 0, "cls": "Sorcerer", "add": [-2, 14, -2, 12, 0, 0, 1], "picks": ["AirMagic", "IdentifyItem"], "jadame": {"cls": "Necromancer", "picks": ["FireMagic", "AirMagic"]}}]},
 {"id": "std3", "ruleset": "standard", "tag": "MM7 promotions", "heroes": [
  {"name": "Glenn", "pc": "7pc18", "race": 8, "sex": 0, "cls": "Knight", "add": [16, -2, -2, 5, 0, 8, 0], "picks": ["Bow", "RepairItem"]},
  {"name": "Clarence", "pc": "7pc13", "race": 9, "sex": 0, "cls": "Paladin", "add": [16, -2, 1, 16, 0, 0, 0], "picks": ["Shield", "LeatherArmor"]},
  {"name": "Zoele", "pc": "7pc19", "race": 8, "sex": 1, "cls": "Thief", "add": [16, -2, -2, 5, 0, 8, 0], "picks": ["DisarmTraps", "IdentifyItem"]},
  {"name": "Marinie", "pc": "7pc16", "race": 9, "sex": 1, "cls": "Cleric", "add": [-2, -2, 14, 12, 0, 0, 1], "picks": ["SpiritMagic", "Merchant"], "jadame": {"cls": "Priest", "picks": ["SpiritMagic", "Merchant"]}},
  {"name": "Ambrose", "pc": "7pc14", "race": 9, "sex": 0, "cls": "Sorcerer", "add": [-2, 14, -2, 12, 0, 0, 1], "picks": ["AirMagic", "WaterMagic"], "jadame": {"cls": "Necromancer", "picks": ["FireMagic", "AirMagic"]}}]},
 {"id": "std4", "ruleset": "standard", "tag": "MM6, MM7 promotions", "heroes": [
  {"name": "Dan", "pc": "7pc17", "race": 8, "sex": 0, "cls": "Knight", "add": [16, -2, -2, 5, 0, 8, 0], "picks": ["Bow", "RepairItem"]},
  {"name": "Brida", "pc": "7pc20", "race": 8, "sex": 1, "cls": "Knight", "add": [16, -2, -2, 5, 0, 8, 0], "picks": ["Bow", "ChainArmor"]},
  {"name": "Clarence", "pc": "7pc13", "race": 9, "sex": 0, "cls": "Paladin", "add": [16, -2, 1, 16, 0, 0, 0], "picks": ["Shield", "LeatherArmor"]},
  {"name": "Norene", "pc": "7pc16", "race": 9, "sex": 1, "cls": "Cleric", "add": [-2, -2, 14, 12, 0, 0, 1], "picks": ["SpiritMagic", "Merchant"], "jadame": {"cls": "Priest", "picks": ["SpiritMagic", "Merchant"]}},
  {"name": "Geoffrey", "pc": "7pc14", "race": 9, "sex": 0, "cls": "Sorcerer", "add": [-2, 14, -2, 12, 0, 0, 1], "picks": ["AirMagic", "IdentifyItem"], "jadame": {"cls": "Necromancer", "picks": ["FireMagic", "AirMagic"]}}]},
 {"id": "maw1", "ruleset": "maw", "tag": "", "heroes": [
  {"name": "Aaron", "pc": "pc26", "race": 5, "sex": 0, "cls": "Dragon", "add": [18, -2, -2, 18, 18, 3, 0], "picks": ["Regeneration", "Perception"]},
  {"name": "Enoch", "pc": "pc40", "race": 5, "sex": 0, "cls": "Dragon", "add": [18, -2, -2, 18, 18, 3, 0], "picks": ["Regeneration", "IdentifyMonster"]},
  {"name": "Alec", "pc": "pc17", "race": 2, "sex": 0, "cls": "DarkElf", "add": [-2, -2, 6, 2, 16, 3, 0], "picks": ["DisarmTraps", "IdentifyItem"]},
  {"name": "Javane", "pc": "pc20", "race": 2, "sex": 1, "cls": "Cleric", "add": [-2, -2, 14, 4, -2, 3, 0], "picks": ["SpiritMagic", "Meditation"]},
  {"name": "Connor", "pc": "pc34", "race": 7, "sex": 0, "cls": "Sorcerer", "add": [-2, 4, 14, 2, -2, 0, 0], "picks": ["AirMagic", "WaterMagic"]}]},
 {"id": "maw2", "ruleset": "maw", "tag": "", "heroes": [
  {"name": "Harry", "pc": "7pc17", "race": 8, "sex": 0, "cls": "Barbarian", "add": [16, -2, -2, 5, 0, 8, 0], "picks": ["Armsmaster", "Bodybuilding"]},
  {"name": "Burton", "pc": "pc22", "race": 3, "sex": 0, "cls": "DeathKnight", "add": [16, -2, -2, 8, 0, 2, 0], "picks": ["WaterMagic", "BodyMagic"]},
  {"name": "Bo", "pc": "pc24", "race": 4, "sex": 0, "cls": "Jarl", "add": [16, -2, -2, 16, 1, 0, 0], "picks": ["PlateArmor", "RepairItem"]},
  {"name": "Kearia", "pc": "pc20", "race": 2, "sex": 1, "cls": "Cleric", "add": [-2, -2, 14, 4, -2, 3, 0], "picks": ["SpiritMagic", "Meditation"]},
  {"name": "Henry", "pc": "pc34", "race": 7, "sex": 0, "cls": "Sorcerer", "add": [-2, 4, 14, 2, -2, 0, 0], "picks": ["AirMagic", "IdentifyItem"]}]},
 {"id": "maw3", "ruleset": "maw", "tag": "", "heroes": [
  {"name": "David", "pc": "pc17", "race": 2, "sex": 0, "cls": "Marksman", "add": [-2, -2, 0, 4, 16, 5, 0], "picks": ["ChainArmor", "DisarmTraps"]},
  {"name": "Redrea", "pc": "pc18", "race": 2, "sex": 1, "cls": "Marksman", "add": [-2, -2, 0, 4, 16, 5, 0], "picks": ["ChainArmor", "Perception"]},
  {"name": "Cory", "pc": "pc19", "race": 2, "sex": 0, "cls": "Marksman", "add": [-2, -2, 0, 4, 16, 5, 0], "picks": ["ChainArmor", "Meditation"]},
  {"name": "Xafra", "pc": "pc20", "race": 2, "sex": 1, "cls": "Cleric", "add": [-2, -2, 14, 4, -2, 3, 0], "picks": ["SpiritMagic", "Meditation"]},
  {"name": "James", "pc": "pc34", "race": 7, "sex": 0, "cls": "Sorcerer", "add": [-2, 4, 14, 2, -2, 0, 0], "picks": ["AirMagic", "IdentifyItem"]}]}
];
