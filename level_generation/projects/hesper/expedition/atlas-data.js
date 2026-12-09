// Schematic coordinates run from 0–100 on each axis, with north at the top.
const surface = {
  out1: {
    name: "Starport Reach", biome: "Glassed ash basin", objective: "Silence the landing guns in the Starport Terminal.",
    keep: "The crater rim, broken apron, cargo gantries and Spinefall Pass make a readable landing basin.",
    change: "Land the intact expedition ship on the crater shelf. Turn the old Landfall site into a breached lift surrounded by drone nests. The runway points straight at the Terminal.",
    cut: "Warden, shops, housing, teachers, log errands and lander repairs.",
    sites: [["d00",30,66],["d01",65,43],["d02",79,72],["d10",27,17],["uv",13,78]],
    links: [["out2",95,56],["out3",49,7]],
    trails: ["30,66 40,57 51,48 65,43 73,49 84,54 95,56","51,48 47,39 51,29 49,7","13,78 24,75 30,66","27,17 33,27 47,39","79,72 79,63 84,54"],
    marks: [[30,60,"Landing shelf"],[55,56,"Burnt runway"],[77,23,"Glass fields"]]
  },
  out2: {
    name: "The Scour", biome: "Open-pit slag terraces", objective: "Reach the Foundry along the ore conveyor and destroy its forge.",
    keep: "Three mine benches, the Harvester pit, slag crossings, the Foundry stacks and the northern Kreegan Road.",
    change: "Use the pit as an optional boss bowl. The high conveyor gives ranged enemies a sight line; a longer trench passes underneath. Rework the pens into brood stockades.",
    cut: "Labor rescue, collar counters, worker camps, deserter trader and supplies tied to reputation.",
    sites: [["d03",21,53],["d04",60,73],["d08",81,17]],
    links: [["out1",5,56],["out4",58,7]],
    trails: ["5,56 21,53 34,48 47,45 56,34 66,28 81,17","34,48 37,64 59,61 71,43 66,28","59,61 60,73","56,34 53,22 58,7"],
    marks: [[44,38,"Harvester pit"],[72,53,"Ore conveyor"],[26,24,"Wreck field"]]
  },
  out3: {
    name: "Brood Spires", biome: "Acid marsh & hive forest", objective: "Board the Seedship in its cradle and sterilize its brood.",
    keep: "The Seedship skyline, sinkholes, spires, drowned domes and the bone causeway across the marsh.",
    change: "Use high dry ribs as the walking route. Egg fields hatch if disturbed. A side path through the Brood Pits reaches an optional cache behind the main marsh.",
    cut: "The farmer, home-world relay, garden deliveries, colony tablets and Aster shards.",
    sites: [["d05",19,76],["d09",32,39],["d11",73,18]],
    links: [["out1",49,93],["out4",95,34]],
    trails: ["49,93 42,78 50,66 47,52 57,42 67,33 73,18","19,76 32,71 42,78","32,39 36,49 47,52","67,33 80,40 95,34"],
    marks: [[60,59,"Acid basin"],[32,59,"Bone causeway"],[78,74,"Spine forest"]]
  },
  out4: {
    name: "The Crown", biome: "Fortress caldera", objective: "After the Forge and Seedship fall, breach Crownspire and descend to Deepwell.",
    keep: "The caldera rim, three node entrances, cannon ring and central fortress dome.",
    change: "Provide a covered approach from either edge. Each optional node removes fire from its own sector. Crownspire is the only required entrance; Deepwell is below it.",
    cut: "Kept market, liberation flags, court challenges and the departure ceremony.",
    sites: [["d06",27,50],["d07",74,53],["d16",51,23],["d12",49,49],["d15",27,75]],
    links: [["out3",5,34],["out2",58,93]],
    trails: ["5,34 15,40 22,55 31,62 45,65 49,49","58,93 56,80 45,65","22,55 27,50","45,65 61,65 74,53","15,40 26,28 38,25 51,23","31,62 27,75"],
    marks: [[74,34,"Cannon ring"],[68,80,"South trench"],[25,15,"Basalt rim"]]
  }
};
// Every row names its function in the rebuild. Room widths and depths are relative to the plan.
const interiors = {};
function dungeon(id, region, name, role, keep, change, cut, rooms, edges, target, feature) {
  interiors[id] = {id, region, name, role, keep, change, cut, rooms: rooms.map(row=>{
    const [x,y,w,h,shape,...words] = row.split(" ");
    return {x:+x,y:+y,w:+w,h:+h,shape,name:words.join(" ")};
  }), edges: edges.split(" ").map(pair=>pair.split("-").map(Number)), target, feature};
}
dungeon("d00","out1","Hangar Nine","Salvage cache","Buried hangar, ramp and vehicle bay.","Circle a dead lander under a gantry; open its belly hatch after the drone nest falls.","Pilot transfer and repair sockets.",
["13 66 15 12 hall Ramp","37 63 22 19 oct Customs","56 39 37 32 bay Hangar floor","75 18 17 12 hall Catwalk","84 67 16 20 bay Belly hatch"],"0-1 1-2 2-3 3-4 2-4",4,"The catwalk gives a clear shot at the nest. The lower aisle gives melee a covered approach.");
dungeon("d01","out1","Starport Terminal","Landing guns","Apron doors, control booth and drone bays.","Push through either wing to the gun-control chamber. Destroy its feed; the ship AI marks both industrial targets.","Warden hand-in and the Undervault permission check.",
["12 51 14 17 hall Apron","33 51 22 27 bay Concourse","51 24 19 15 hall Baggage belt","52 76 19 13 oct Drone bay","72 48 18 21 bay Gun gallery","88 48 13 17 oct Gun feed"],"0-1 1-2 1-3 2-4 3-4 4-5",5,"The baggage belt provides cover. The drone bay offers a shorter, exposed crossing.");
dungeon("d02","out1","Pumping Station","Supply cache","Flooded sumps, galleries and working pump geometry.","Move between three pump islands via dry spillways. A wheel opens the lower maintenance cache.","Water-delivery quest, plumbing NPC and inn-price reward.",
["15 72 17 15 hall Intake","35 60 16 24 oval West sump","54 30 23 21 oval North sump","72 61 21 27 oval East sump","87 78 14 12 hall Dry locker"],"0-1 1-2 2-3 3-4 1-3",4,"The upper gallery joins both pump islands. The wheel drains a short route home.");
dungeon("d10","out1","Colony Archive","Sealed armory","White ceramic stacks, quiet aisles and the compact vault.","Use the blind aisles for a stalker hunt. Breaking the custodian opens the armory.","History tablets, named archivist and the memory shard.",
["11 44 14 14 hall Seal","32 46 19 26 bay Index room","53 23 32 9 hall North stacks","54 49 30 11 hall Middle stacks","52 75 32 10 hall South stacks","79 49 23 28 oct Armory"],"0-1 1-2 1-3 1-4 2-5 3-5 4-5",5,"Long shelving blocks crossfire. Changing aisles puts the party on a different side of the custodian.");
dungeon("uv","out1","Undervault","Hostile breach","Four pillars, galleries and the buried lift shaft.","Collapse the housing wings. Carve feeding burrows into the old service ring and hide salvage beneath the fountain.","Council, chapel services, shops, clinic, training arena, homes and hirelings.",
["18 77 16 13 hall Lift pit","33 59 21 14 cave West burrow","52 44 31 32 oct Pillar nave","74 27 23 12 hall Upper gallery","78 68 20 17 cave East breach","47 19 15 11 oval Cistern cache"],"0-1 1-2 2-3 2-4 3-5 3-4",5,"High balconies overlook an exposed central crossing. The burrow mouth offers a close-range flank.");
dungeon("d03","out2","Quarry Outpost","Enemy emplacement","Mesa fort, alarm pylon and stepped quarry yard.","Climb the stepped battery or breach its rear chute. A dead gunner drops the magazine key.","Borrowed Shields, the Coil and council payment.",
["12 73 14 14 hall Gate","34 66 24 23 bay Quarry yard","52 44 20 15 hall Loader deck","76 26 25 23 oct Gun roost","82 63 14 14 bay Magazine","37 27 15 11 cave Rear chute"],"0-1 1-2 2-3 3-4 1-5 5-3",4,"An alarmed yard directs fire downhill. The chute lets the party reach the gun at its flank.");
dungeon("d04","out2","Brood Stockades","Egg stockpile","The sunken pens, narrow gates and overhead keeper walks.","Replace cells with egg troughs in parallel pens. Smash the shipment and loot its storage cage.","Prisoners, collars, engineer recruitment and surgeon rescue.",
["13 52 14 17 hall Intake","33 49 18 30 bay Sorting floor","55 24 30 10 hall Upper pens","55 74 30 10 hall Lower pens","76 50 16 27 bay Egg hoist","88 25 13 14 oct Store cage"],"0-1 1-2 1-3 2-4 3-4 4-5",4,"Breaking pods early draws creatures from the opposite pen. The store cage opens after the egg hoist falls.");
dungeon("d08","out2","The Foundry","Destroy the Forge","Slag channel, hot casting line, stacks and forging machinery.","Cross the furnace at two elevations. Break the armored crucible at the Forge; the slag sluice becomes a shortcut out.","Ashrunner contract, re-entry emitter and technology lesson.",
["12 68 15 15 hall Railhead","32 63 24 18 bay Casting hall","45 32 20 12 hall High bridge","62 70 28 12 hall Slag sluice","68 39 15 19 bay Feed press","87 29 17 22 oct Forge"],"0-1 1-2 1-3 2-4 4-5 3-5",5,"Metal shutters interrupt fire from above. The crucible chamber has a close loop behind its feeds.");
dungeon("d05","out3","Relay Spire","Air-defense roost","Vertical tower, spiral stairs and long views through the mast.","Rise from the outer stair to a crescent balcony to break the air-defense roost.","Home transit, Vhorrax dialogue, Navigation Matrix and ship repairs.",
["17 77 18 14 hall Breach","37 68 20 15 oct Lift base","24 38 19 22 oval Rib stair","50 24 27 13 bay Signal deck","71 43 25 15 oct Crown roost","80 71 15 13 hall Return lift"],"0-1 1-2 2-3 3-4 4-5 5-1",4,"One rising stair wraps an open drop. A lift at the summit returns to the base.");
dungeon("d09","out3","Brood Pits","Nest cache","Vertical sinkhole, egg chambers and a brood mother.","Descend ledge by ledge. Fight the mother around three basalt ribs and surface through a newly open chimney.","Memory shard and blanket magic suppression.",
["15 24 15 13 cave Rim","32 39 23 16 cave Upper ledge","47 66 27 19 cave Shell beds","67 72 25 23 oval Brood bowl","76 46 15 20 cave Chimney","84 20 14 11 cave Cache lip"],"0-1 1-2 2-3 3-4 4-5",3,"Ribs break the mother's sight line. A chimney beyond the bowl leads back to the cache lip.");
dungeon("d11","out3","The Seedship","Sterilize the Seedship","Bone cradle, organic spine and deck-to-deck circulation.","Board through a cut rib. The gut and dorsal galleries converge at a spawning heart; its death sterilizes the ship.","Honored duel, navigation sabotage dialogue and Aster's shard.",
["10 58 13 16 cave Rib hatch","27 51 18 22 cave Keel","45 29 29 12 cave Dorsal gallery","48 72 27 16 oval Gut sacs","68 50 18 20 cave Spine neck","86 50 19 28 oval Spawning heart"],"0-1 1-2 1-3 2-4 3-4 4-5",5,"Bends in the dorsal passage screen ranged fire. The gut path gives melee parties space to circle.");
dungeon("d06","out4","West Lattice Node","Silence west guns","Coil gallery, looped service path and coil keeper.","Fight around a striped annulus, destroy the western coil and take the relief hatch to the exterior.","Hacking checks and charge crafting.",
["11 59 13 14 hall Hatch","29 57 19 17 oct Service hub","45 28 23 13 hall Upper conduit","67 35 21 24 oval West coil","64 72 27 14 hall Lower conduit","86 71 11 12 hall Relief hatch"],"0-1 1-2 2-3 3-4 4-1 4-5",3,"Both sides of the coil are reachable from the hub. Its loss cuts fire across the western approach.");
dungeon("d07","out4","East Lattice Node","Silence east guns","Bulwark, mine aisles and the moving industrial floor.","Use baffles beside the press line to flank the Bulwark, then wreck the east coupler.","Hacking/breach split and alarms tied to tech skills.",
["12 35 14 17 hall Sluice","33 37 23 13 hall Belts","45 65 21 18 bay Baffles","65 64 19 14 oct Press","67 32 24 17 bay Bulwark bay","85 48 13 20 oval East coupler"],"0-1 1-2 2-3 3-4 1-4 4-5",5,"The center aisle is faster and exposed. Baffles allow a sheltered approach to the coupler.");
dungeon("d16","out4","North Lattice Node","Silence north guns","The Conductor, tall capacitor columns and northern service hatch.","Run a switchback around charged columns; bring down the Conductor to burn out the north feed.","Root codes, training rewards and skill-based node solutions.",
["15 74 16 13 hall Inlet","34 70 23 15 bay South bank","43 48 15 16 oct Turntable","26 25 20 13 hall Capacitors","60 29 29 16 bay Arc bridge","81 53 20 23 oval North feed"],"0-1 1-2 2-3 3-4 4-5 2-4",5,"The upper crossing gives a view of the next charge. Cover under the bridge survives every pulse.");
dungeon("d15","out4","The Undercroft","Crown flank","Ancient freight line, tram platforms and undercity shafts.","Move its entrance to the southwest caldera rim. Reopen a line to an outer firing ledge and a sealed loot wagon.","Hidden colony route and the bypass into Crownspire.",
["13 74 14 14 hall Broken stair","26 56 16 20 oct West platform","44 45 26 10 hall Tram cutting","64 32 24 12 hall East platform","80 22 16 13 hall Rim ledge","72 70 20 14 bay Loot siding"],"0-1 1-2 2-3 3-4 3-5",5,"The ledge looks across the cannon ring. The ledge and the entrance are both outside the fortress.");
dungeon("d12","out4","Crownspire","Breach the Spire","Fortress dome, conduit hall and defense lifts.","The Forge and Seedship each power one gate seal. Push through either ward, kill the gatekeeper and take the shaft down.","Throne court, Hierarch dialogue and the Voice choice.",
["13 52 14 20 bay Twin seals","32 52 18 27 oct Breakwater","49 26 19 14 hall West ward","50 75 20 14 hall East ward","66 51 23 31 oct Gatekeeper","87 51 14 18 oval Deep shaft"],"0-1 1-2 1-3 2-4 3-4 4-5",4,"The wards offer opposing entries to the gatekeeper's arena. The deep shaft opens when it dies.");
dungeon("d13","out4","Deepwell","Destroy the brood core","Deep machinery, the central tap chamber and descending galleries.","Wrap the final chamber around a suspended brood core. Exposed ribs telegraph its attacks. Its destruction ends the infestation.","Planet-buster, survivor evacuation, countdown and flight home.",
["12 35 14 13 hall Deep shaft","32 39 21 15 cave Rib descent","49 23 22 12 hall Upper rim","49 70 25 16 cave Lower ledge","71 48 26 31 oval Brood core","88 73 15 13 oct Relic vault"],"0-1 1-2 1-3 2-4 3-4 4-5",4,"The rim and ledge meet at the core. Its death opens the relic vault; the return lift remains available.");
