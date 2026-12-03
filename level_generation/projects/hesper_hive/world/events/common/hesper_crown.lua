-- Hesper map 2 (Vharakesh, D08-D14) and the finale: the world's hand-written helpers for the second map (lane V-W,
-- level_generation/projects/hesper_hive/lanes/V-W.md). Loaded after hesper_common.lua and before the generated
-- hesper_data.lua, whose Hesper.registerHooks() call registers the events below (Hesper.registerMap2Hooks).
--
-- For the map lanes (V-O outdoors, V-D1/V-D2 dungeons): every call is safe to repeat.
--   Hesper.gapGate()                 Kreegfall's jaw gate: shut until Break the Gap Fort, then to Vharakesh
--   Hesper.toKreegfall()             Vharakesh's Gap mouth back to Kreegfall, inside the fort
--   Hesper.blackIchorPool([cog[, broodSlot[, broodGroup]]])   a dungeon's Black Ichor Pool (its own day)
--   Hesper.drinkFont(key, cog)       map 2's wells: shelf_font (F1), coolant (F2), sulphur (F3), storm_well (F4),
--                                    wyrm_blood (F5), nectar (F6, Hornholt's square once the city is razed);
--                                    ship_fount (D13's Feeding Font)
--   Hesper.wardBroken(3)             Ward Heart III (D10): Ground the Storm; with Wards I and II also down the Crown
--                                    breaks (Break the Crown), whatever the order
--   Hesper.shipKilled()              D13's reactor dies: Kill the Ship (the Descent opens)
--   Hesper.queenDead(box)            D14 after the Queen's death cinematic: End the Brood, then kills the living
--                                    hive monsters inside box {x1, y1, x2, y2} (the throne room); returns how many
--   Hesper.broodEnded()              the queen_dies cinematic's done event: End the Brood (cleansed, 120060)
--   Hesper.hornholtCheck()           the city's counter and Annihilate Hornholt (also run by every kill)
--   Hesper.gateSurge(config)         one surge from a gate (D11's own, or Vharakesh's yard): see GATE_SURGE
--   Hesper.matriarchScream()         D09: the nests' scream (the map's hook matriarch_scream)
--   Hesper.applyMap2State()          re-apply the sky, the Crown, Hornholt's muster and raze (also on every load)
--   Hesper.archiveVault()            Vharakesh's Archive spire vault: true once Purge the Ruins opened it; the first
--                                    opening gives the Mirror Carapace (once, QBit archive_vault)
--
-- Map hooks (lanes/V-W.md "Map hooks"): what only a map's own Lua can do (Studio's ShowThing/HideThing by structure
-- id, its own summons) is an ordinary map event titled "hook:<name>" (wiring `title: "hook:<name>"`). The world's
-- Lua asks for it with Hesper.callMapHook(name[, arg]) -> evt.CallMapHook: the engine runs that map event right after
-- the calling event, in the map's own program, whichever program asked; a map without the hook runs nothing. The
-- argument is the named map variable hh_hook_<name>. Hooks:
--   crown              Vharakesh: the shield is down (hide the dome and the passes' solid walls); every load after
--   spire              Vharakesh: brood spire hh_hook_spire (1-6) snapped (its broken twin); every load after
--   raze               Vharakesh: Hornholt razed (halls, barracks, banners, eggs, gutters, the iris); every load after
--   matriarch_breath   D09: after each breath (the crumble check)
--   matriarch_scream   D09: at 2/3 and 1/3 (2 whelps per standing nest)
--   hierarch_falter    D13: at a third of his health
--   queen_phase        D14: hh_hook_queen_phase = 2 (the egg-sac ward) or 3 (enrage)
--   harvester_graft    D05 (map 1): hh_hook_harvester_graft = 1 or 2 (the cradles release their adds)

Hesper = Hesper or {}

local function data()
    return HesperData
end

local function isSet(bit)
    return bit ~= nil and bit ~= 0 and IsQBitSet(QBit(bit))
end

local function qbit(name)
    return data().qbits[name]
end

-- Design cells (concept/map2/design.py, 512 units, x east, y south) to map units (y north, the middle at 0), as
-- Kreegfall's gen.py. Every Vharakesh position below comes from the design until lane V-O publishes the built ones.
local function cell(cx, cy, z)
    return {math.floor((cx - 80) * 512), math.floor((80 - cy) * 512), z or 0}
end

local function mapKey()
    local name = evt.GetCurrentMapName()
    for key, mapName in pairs(data().map_names) do
        if mapName == name then
            return key
        end
    end
    return nil
end

-- A sound at a point: evt.PlaySoundName takes whole numbers, and actor positions and floor heights are not.
function Hesper.soundAt(name, x, y, z)
    evt.PlaySoundName(name, math.floor(x + 0.5), math.floor(y + 0.5), math.floor(z + 0.5))
end

local function onVharakesh()
    return mapKey() == "vharakesh"
end

local function partyNear(point, radius)
    local px, py = evt.GetPartyPosition()
    return (px - point[1]) ^ 2 + (py - point[2]) ^ 2 < radius * radius
end

local function maw(damage)
    if evt.RulesetInfo().id == "maw" then
        return math.floor(damage * data().maw.meteor_damage_factor + 0.5)
    end
    return damage
end

local function forEachActor(visit)
    local index = 0
    while true do
        local id = evt.GetMapActorMonsterId(index)
        if id == nil then
            return
        end
        visit(index, id)
        index = index + 1
    end
end

local function livingActorOf(monster)
    local found = nil
    forEachActor(function(index, id)
        if found == nil and id == monster and not evt.IsMapActorDead(index) then
            found = index
        end
    end)
    return found
end

-- Living hit points of a group are not readable; its dead are: the largest n with "at least n dead".
local function deadInGroup(group)
    if not evt.CheckMonstersKilled(ActorKillCheck.Group, group, 1, false) then
        return 0
    end
    local low, high = 1, 2
    while evt.CheckMonstersKilled(ActorKillCheck.Group, group, high, false) do
        low, high = high, high * 2
        if high > 4096 then
            return low
        end
    end
    while high - low > 1 do
        local middle = (low + high) // 2
        if evt.CheckMonstersKilled(ActorKillCheck.Group, group, middle, false) then
            low = middle
        else
            high = middle
        end
    end
    return low
end

local function groupCleared(group)
    return evt.CheckMonstersKilled(ActorKillCheck.Group, group, 0, false)
end

-- Skies and the storm (DECISIONS H-70, H-79) ---------------------------------------------------------------------
--
-- The sky and weather follow the story by data, not Lua (lane V-T's sky map rule and weather.yml's until_qbit, H-84):
-- Vharakesh (and D10-D14's open skies) storm until Ward III (120071), then the eclipse (hh_crown_eclipse), thin ash and
-- no lightning; the cleansing (120060) gives both outdoor maps their cleansed skies with no ash. This Lua keeps its own
-- storms in step: Hesper.stormActive() gates the lightning strikes, and meteors stop once cleansed.
Hesper.SKIES = {
    vharakesh = {storm = "hh_vhar_storm", eclipse = "hh_crown_eclipse", cleansed = "hh_vhar_cleansed"},
    kreegfall = {storm = "hh_cinder", cleansed = "hh_cinder_cleansed"},
}

function Hesper.stormActive()
    return not isSet(qbit("ward3")) and not isSet(qbit("cleansed"))
end

-- The stage a map's sky stands at (1 storm, 2 eclipse, 3 cleansed; nil for a map without stages), also kept in map
-- variable hh_sky_stage, and its preset name. key: the outdoor map's maps.yml key (default the current map's).
function Hesper.applySky(key)
    key = key or mapKey()
    local skies = Hesper.SKIES[key or ""]
    if skies == nil then
        return nil
    end
    local stage, preset = 1, skies.storm
    if isSet(qbit("cleansed")) then
        stage, preset = 3, skies.cleansed
    elseif key == "vharakesh" and isSet(qbit("ward3")) then
        stage, preset = 2, skies.eclipse
    end
    evt.SetMapVar("hh_sky_stage", stage)
    return stage, preset
end

-- The Crown Shield and Break the Crown (H-71) ----------------------------------------------------------------------

function Hesper.crownBroken()
    return isSet(qbit("crown_beacon"))
end

function Hesper.checkCrown()
    if Hesper.wardDown(1) and Hesper.wardDown(2) and Hesper.wardDown(3) then
        return Hesper.complete("crown")
    end
    return false
end

local function hook(name, arg)
    Hesper.callMapHook(name, arg)
end

-- Hornholt (DECISIONS H-80) ----------------------------------------------------------------------------------------
--
-- Lane V-O places the garrison (112 in 22 groups, 150-171) hidden; the shield's fall shows them (the muster) on the
-- next Vharakesh load. The six brood hearts (rows 10350-10355, groups 141-146) stand visible at the spires' feet and
-- hatch Crown Brood into group 140 while the party is near (brood_heart.lua); hatched brood never count. Counter:
-- "Hornholt: N defenders, M spires left"; at ten or fewer the Lantern marks them (Hive Sight). The last defender and
-- the last heart complete Annihilate Hornholt: the raze hook, smoke and fire, the treasury, the Hive Nectar (F6).
Hesper.HORNHOLT = {
    garrison = {first = 150, last = 171},
    total = 112,                       -- V-O: the number it places in groups 150-171
    hearts = 6,
    radar_at = 10,
    beacon = cell(103.5, 82.5),        -- beacon 4 as V-O built it (down the south pass, clear of the gate; H-90)
    -- About twelve smoke and fire emitters over the razed city (V-O may move them).
    -- V-O: V-L's built city (rows_hornholt.py): the six spires, the long halls, the domes, the twin hall, the shrines.
    fires = {cell(88, 62), cell(94.5, 68.5), cell(108.5, 68), cell(115.5, 62.5), cell(112, 58), cell(92, 58),
             cell(84, 67), cell(120, 70), cell(89, 71.5), cell(103, 60.2), cell(109.2, 69), cell(87, 58.5)},
}

local function garrisonDead()
    local dead = 0
    for group = Hesper.HORNHOLT.garrison.first, Hesper.HORNHOLT.garrison.last do
        dead = dead + deadInGroup(group)
    end
    return dead
end

local function garrisonCleared()
    for group = Hesper.HORNHOLT.garrison.first, Hesper.HORNHOLT.garrison.last do
        if not groupCleared(group) then
            return false
        end
    end
    return true
end

function Hesper.heartsLeft()
    local left = 0
    for _, bit in ipairs(data().hearts.qbits) do
        left = left + (isSet(bit) and 0 or 1)
    end
    return left
end

function Hesper.hornholtMustered()
    return evt.GetMapVar("hh_hornholt_mustered", 0) ~= 0
end

-- anyMap: run off Vharakesh too (tests on another outdoor map).
function Hesper.hornholtMuster(anyMap)
    -- Lane V-Q (H-79): once Hornholt is razed a refill leaves its garrison as placed, hidden (the muster flag is a map
    -- variable, which a refill resets).
    if not (anyMap or onVharakesh()) or not Hesper.crownBroken() or Hesper.hornholtMustered()
        or Hesper.isDone("hornholt") then
        return false
    end
    for group = Hesper.HORNHOLT.garrison.first, Hesper.HORNHOLT.garrison.last do
        evt.SetMonGroupBit(group, MonsterBits.Invisible, 0)
    end
    evt.SetMapVar("hh_hornholt_mustered", 1)
    -- Lane VO: spoken once a game (a refill musters a razed city's garrison again, hidden, with no line).
    if evt.GetGlobalVar("hh_vo_muster", 0) == 0 then
        evt.SetGlobalVar("hh_vo_muster", 1)
        Hesper.lantern("muster")
    end
    return true
end

-- Returns defenders left, spires left (defenders by the placed total less the dead).
function Hesper.hornholtCount()
    return math.max(0, Hesper.HORNHOLT.total - garrisonDead()), Hesper.heartsLeft()
end

local function razeEffects()
    for _, point in ipairs(Hesper.HORNHOLT.fires) do
        local z = evt.FloorHeight(point[1], point[2]) or 0
        evt.SpawnWorldEffect("mm9:smokestack", point[1], point[2], z, 2.0)
        evt.SpawnWorldEffect("mm9:column_of_fire", point[1], point[2], z, 1.0)
    end
end

function Hesper.hornholtCheck(anyMap)
    if not (anyMap or onVharakesh()) or not Hesper.hornholtMustered() or Hesper.isDone("hornholt") then
        return false
    end
    local defenders, spires = Hesper.hornholtCount()
    if garrisonCleared() and spires == 0 then
        return Hesper.complete("hornholt")
    end
    local line = tr("Hornholt: {defenders} defenders, {spires} spires left.",
                    {defenders = tostring(defenders), spires = tostring(spires)})
    if evt.GetMapVar("hh_hornholt_last", -1) ~= defenders * 10 + spires then
        evt.SetMapVar("hh_hornholt_last", defenders * 10 + spires)
        Hesper.say(line)
    end
    -- The last ten: the Lantern lights every living thing on the map (Wizard Eye and Detect Life, two hours).
    if defenders + spires <= Hesper.HORNHOLT.radar_at and evt.GetMapVar("hh_hornholt_radar", 0) == 0 then
        evt.SetMapVar("hh_hornholt_radar", 1)
        evt.CastSpell(12, 2, 4, 0, 0, 0, 0, 0, 0)
        evt.CastSpell(45, 2, 4, 0, 0, 0, 0, 0, 0)
        Hesper.lantern("radar")
    end
    return false
end

-- A brood heart died (the kill hook, hesper_common.lua): its spire snaps.
function Hesper.spireDown(number)
    if onVharakesh() then
        hook("spire", number)
    end
    local left = Hesper.heartsLeft()
    if left > 0 then
        Hesper.say(tr("A brood heart bursts and its spire cracks and falls. {count} left.", {count = tostring(left)}))
    end
    Hesper.hornholtCheck()
end

-- Vharakesh's own state on every load ------------------------------------------------------------------------------

function Hesper.applyMap2State()
    local key = mapKey()
    Hesper.applySky()
    if key ~= "vharakesh" then
        return
    end
    if not isSet(qbit("vharakesh_arrived")) then
        SetQBit(QBit(qbit("vharakesh_arrived")))
        Hesper.lantern("vharakesh_arrival")
    end
    if Hesper.crownBroken() then
        hook("crown")
        Hesper.hornholtMuster()
    end
    for number, bit in ipairs(data().hearts.qbits) do
        if isSet(bit) then
            hook("spire", number)
        end
    end
    if Hesper.isDone("hornholt") then
        hook("raze")
    end
end

function Hesper.map2OnLoad()
    -- Map 2's clocks start fresh on every load (as the meteors').
    evt.SetMapVar("hh_lt_hit", 0)
    evt.SetMapVar("hh_lt_next", 0)
    Hesper.applyMap2State()
end

-- The Gap link (Kreegfall's Brimstone Gap to Vharakesh's Gap mouth) ------------------------------------------------
--
-- Kreegfall's jaw gate (maps/kreegfall/gen.py `thing:lm_gap_fort_gate`) calls Hesper.gapGate(). Break the Gap Fort
-- completes when no Hesper monster lives in the fort's box (directives.yml). Vharakesh's arrival and its exit back are
-- lane V-O's (the exit calls Hesper.toKreegfall()); the positions here follow the design until V-O publishes them.
Hesper.GAP = {
    vharakesh = {map = "hh_vharakesh.odm", at = {-23552, -21504, 1408}, yaw = 0},  -- the Gap mouth (V-O built), facing east
    kreegfall = {map = "hh_kreegfall.odm", at = {23552, 24064, 1216}, yaw = 1024},   -- inside the fort, facing west
}

-- to.map nil: a move within the current map.
local function travel(to)
    if to.map == nil then
        evt.MoveToMap(to.at[1], to.at[2], to.at[3], to.yaw, 0, 0, 0, 0)
    else
        evt.MoveToMap(to.at[1], to.at[2], to.at[3], to.yaw, 0, 0, 0, 0, to.map)
    end
end

function Hesper.gapGate()
    if not isSet(qbit("gap_open")) then
        Hesper.say(tr("The jaw gate of the Brimstone Gap is shut and fused with brimstone. The fort's garrison holds "
            .. "it."))
        return false
    end
    travel(Hesper.GAP.vharakesh)
    return true
end

function Hesper.toKreegfall()
    travel(Hesper.GAP.kreegfall)
    return true
end

-- Wells and pools (concept/map2/design.py FONTS; DECISIONS H-36) ---------------------------------------------------
--
-- Each new well reuses Hesper.drinkFont's limits. `known` rows come from lane V-P's props (none yet: the picture
-- stays). Per-character limits use player bits 12006-12010 (hesper_common.lua PLAYER_BITS).

local function setAll(variable, value)
    evt.ForPlayer(Players.All)
    AddValue(variable, value)
end

Hesper.FONTS.shelf_font = {limit = "party_daily", drink = function()
    setAll(CurrentHealth, 1000000)
    AddValue(CurrentSpellPoints, 1000000)
    return tr("Cold relay water. The party is healed and its spell points restored.")
end}

Hesper.FONTS.coolant = {limit = "member_once", drink = function(member)
    evt.ForPlayer(member)
    SubtractValue(Age, 5)
    SetValue(Paralyzed, 0)
    return tr("The coolant takes five years from you, and the cold takes the rest. Paralysed.")
end}

Hesper.FONTS.sulphur = {limit = "member_once", drink = function(member)
    evt.ForPlayer(member)
    AddValue(BaseMight, 5)
    AddValue(BaseEndurance, 5)
    SetValue(PoisonedGreen, 0)
    return tr("Sulphur burns its way in. +5 Might and +5 Endurance (permanent); poisoned.")
end}

Hesper.FONTS.storm_well = {limit = "member_once", drink = function(member)
    local health = 0
    evt.ForPlayer(member)
    local low, high = 0, 1
    while IsAtLeast(CurrentHealth, high) do
        low, high = high, high * 2
    end
    while high - low > 1 do
        local middle = (low + high) // 2
        if IsAtLeast(CurrentHealth, middle) then
            low = middle
        else
            high = middle
        end
    end
    health = low
    AddValue(AirResistance, 20)
    if health // 2 > 0 then
        SubtractValue(CurrentHealth, health // 2)
    end
    local x, y, z = evt.GetPartyPosition()
    evt.SpawnWorldEffect("mm9:explosion_sparks", x, y, z + 64, 2.0)
    Hesper.soundAt("18LightningBolt03", x, y, z)
    return tr("Lightning answers the well. +20 air resistance (permanent); half your life burns away.")
end}

Hesper.FONTS.wyrm_blood = {limit = "member_once", drink = function(member)
    evt.ForPlayer(member)
    AddValue(FireResistance, 15)
    AddValue(BaseMight, 3)
    SetValue(Afraid, 0)
    return tr("Wyrm blood, still hot. +15 fire resistance and +3 Might (permanent); you are afraid.")
end}

Hesper.FONTS.nectar = {limit = "member_daily",
    available = function()
        if not Hesper.isDone("hornholt") then
            return tr("The nectar basin is sealed while Hornholt stands.")
        end
        return nil
    end,
    drink = function(member)
        evt.ForPlayer(member)
        for _, stat in ipairs({"Might", "Intellect", "Personality", "Endurance", "Accuracy", "Speed", "Luck"}) do
            evt.AddStatUntilRest(stat, 30)
        end
        AddValue(Age, 2)
        return tr("The Hive Nectar fills you. +30 to every stat until you rest; you are two years older.")
    end}

-- D13's Feeding Font: an Ember Font with its own day (as the Hall's Brood Court fount).
Hesper.FONTS.ship_fount = {known = "hh_font_ember", limit = "party_daily", drink = Hesper.FONTS.ember_font.drink}

-- Each map's Black Ichor Pool keeps its own day (map 1's pool keeps the plain "black_pool" day).
function Hesper.blackIchorPool(cog, broodSlot, broodGroup)
    local key = mapKey()
    local limit = key ~= nil and key ~= "kreegfall" and ("black_pool_" .. key) or "black_pool"
    return Hesper.drinkFont("black_pool", cog, broodSlot or 1, broodGroup or 0, limit)
end

-- Lightning (a variant of the meteors; design.py hazards, H-70) ---------------------------------------------------
--
-- While the storm lasts on Vharakesh: a strike every 20-45 s (a third as long over the causeway and the lightning
-- circles), never in the first 30 s after a load, never in a forbidden circle (the arrival, dungeon doors, wells).
-- A strike: a warning ring and crackle at the point for two seconds, then a bolt from the clouds (a beam from 4,000 up
-- and an air missile, HHLightning, that hits the monsters within 320: the Kreegan are not air-immune; lightning
-- turrets, columns and the Conductor are), a red sky flash with its thunder (evt.LightningFlash), a light shake; the
-- party within 320 takes 150-300 Air damage (half beyond 160; air resistance applies; MAW's factor as the meteors').
-- Two strikes in five fall within 1,200 of the party, two in five on the scorched circles, the rest out to 4,500.
--   Hesper.lightningStrike(x, y, z)   a strike at that ground point now (tests, map events); returns its damage

Hesper.LIGHTNING_MAPS = {
    ["Vharakesh"] = {
        interval = {20, 45}, quiet = 30, near = 1200, far = 4500,
        circles = {
            {cell(52, 46)[1], cell(52, 46)[2], 1536}, {cell(47, 50)[1], cell(47, 50)[2], 1024},
            {cell(57, 42)[1], cell(57, 42)[2], 1024}, {cell(112, 103)[1], cell(112, 103)[2], 1024},
            {cell(120, 103)[1], cell(120, 103)[2], 1024}, {cell(126, 103)[1], cell(126, 103)[2], 768},
        },
        zones = {{box = {cell(46, 52)[1], cell(46, 52)[2], cell(60, 38)[1], cell(60, 38)[2]}, rate = 3},
                 {box = {cell(108, 106)[1], cell(108, 106)[2], cell(128, 100)[1], cell(128, 100)[2]}, rate = 3}},
        forbidden = {
            {cell(34, 122)[1], cell(34, 122)[2], 3000},                                         -- the Gap mouth
            {cell(38, 68)[1], cell(38, 68)[2], 900}, {cell(44, 32)[1], cell(44, 32)[2], 900},   -- D08, D09
            {cell(128.5, 103)[1], cell(128.5, 103)[2], 900}, {cell(86, 42)[1], cell(86, 42)[2], 900},   -- D10, D11
            {cell(114, 32)[1], cell(114, 32)[2], 900}, {cell(104, 54)[1], cell(104, 54)[2], 900},   -- D12, D13 (V-O)
            {cell(116, 44)[1], cell(116, 44)[2], 900},                                          -- D14
            {cell(39.5, 112)[1], cell(39.5, 112)[2], 600}, {cell(76, 120)[1], cell(76, 120)[2], 600},
            {cell(58, 96)[1], cell(58, 96)[2], 600}, {cell(108.5, 107.2)[1], cell(108.5, 107.2)[2], 600},
            {cell(50, 36)[1], cell(50, 36)[2], 600}, {cell(102, 67)[1], cell(102, 67)[2], 600},   -- wells F1-F6
        },
    },
}

local BOLT = {damage = {150, 300}, radius = 320, core = 160, warning = 2, height = 4000, missile_from = 900,
              shake = {0.35, 0.5, 900, 4000}}

local function lightningConfig()
    local config = Hesper.LIGHTNING_MAPS[evt.GetCurrentMapName()]
    if config == nil or not Hesper.stormActive() then
        return nil
    end
    return config
end

local function inBox(box, x, y)
    return x >= math.min(box[1], box[3]) and x <= math.max(box[1], box[3])
        and y >= math.min(box[2], box[4]) and y <= math.max(box[2], box[4])
end

local function lightningInterval(config)
    local px, py = evt.GetPartyPosition()
    local rate = 1
    for _, zone in ipairs(config.zones or {}) do
        if inBox(zone.box, px, py) then
            rate = math.max(rate, zone.rate)
        end
    end
    return math.max(1, math.floor(evt.RandomBetween(config.interval[1], config.interval[2]) / rate + 0.5))
end

local function forbidden(config, x, y)
    for _, circle in ipairs(config.forbidden or {}) do
        if (x - circle[1]) ^ 2 + (y - circle[2]) ^ 2 < circle[3] ^ 2 then
            return true
        end
    end
    return false
end

local function lightningPoint(config)
    local px, py = evt.GetPartyPosition()
    local roll = evt.RandomBetween(1, 5)
    for _ = 1, 16 do
        local x, y
        if roll >= 3 and roll <= 4 and #(config.circles or {}) > 0 then
            local circle = config.circles[evt.RandomBetween(1, #config.circles)]
            local distance = evt.RandomBetween(0, circle[3])
            local angle = evt.RandomBetween(0, 359) * math.pi / 180
            x, y = circle[1] + math.floor(distance * math.cos(angle)), circle[2] + math.floor(distance * math.sin(angle))
        else
            local distance = roll <= 2 and evt.RandomBetween(0, config.near) or evt.RandomBetween(config.near, config.far)
            local angle = evt.RandomBetween(0, 359) * math.pi / 180
            x, y = px + math.floor(distance * math.cos(angle)), py + math.floor(distance * math.sin(angle))
        end
        local z = evt.FloorHeight(x, y)
        if z ~= nil and not forbidden(config, x, y) then
            return x, y, z
        end
    end
    return nil
end

function Hesper.lightningStrike(x, y, z)
    -- Whole map units: the point is kept in map variables, and floor heights carry fractions.
    x, y, z = math.floor(x + 0.5), math.floor(y + 0.5), math.floor(z + 0.5)
    local damage = maw(evt.RandomBetween(BOLT.damage[1], BOLT.damage[2]))
    evt.SpawnWorldEffect("openyamm:fx/arcane_pulse", x, y, z + 16, 3.0)
    Hesper.soundAt("15Sparks01", x, y, z)
    evt.SetMapVar("hh_lt_damage", damage)
    evt.SetMapVar("hh_lt_x", x)
    evt.SetMapVar("hh_lt_y", y)
    evt.SetMapVar("hh_lt_z", z)
    evt.SetMapVar("hh_lt_hit", evt.GetMapVar("hh_mt_clock", 0) + BOLT.warning)
    return damage
end

local function lightningImpact()
    local x, y, z = evt.GetMapVar("hh_lt_x", 0), evt.GetMapVar("hh_lt_y", 0), evt.GetMapVar("hh_lt_z", 0)
    local damage = evt.GetMapVar("hh_lt_damage", 0)
    evt.Beam("hh_lightning_bolt", "openyamm:fx/arc_beam", x, y, z + BOLT.height, x, y, z, 0.4)
    -- The bolt's burst on the ground (the look; it hurts no one), then one narrow bolt into each monster within the
    -- radius that is not air-immune, its damage weighed by the monster's air resistance (an event missile's burst
    -- ignores resistances): the Kreegan burn, lightning turrets, columns and the Conductor do not.
    local fired = evt.FireMissile("HHLightning", x, y, z + BOLT.missile_from, x, y, z + 48, 0, "Air", 0, 0.15, false)
    local resists = data().air_resist
    forEachActor(function(index, id)
        local resist = resists[id] or 0
        if resist >= 0 and not evt.IsMapActorDead(index) then
            local ax, ay, az = evt.GetMapActorPosition(index)
            local distance = ax ~= nil and math.sqrt((ax - x) ^ 2 + (ay - y) ^ 2) or BOLT.radius + 1
            if distance <= BOLT.radius and math.abs(az - z) <= BOLT.radius then
                local share = distance > BOLT.core and damage // 2 or damage
                share = math.max(1, share * 30 // (30 + resist))
                evt.FireMissile("HHLightning", ax, ay, az + BOLT.missile_from, ax, ay, az + 64, share, "Air", 24,
                    0.15, false)
            end
        end
    end)
    evt.SpawnWorldEffect("mm9:explosion_sparks", x, y, z + 32, 2.5)
    Hesper.soundAt("18LightningBolt03", x, y, z)
    -- The sky flashes in the storm's red (weather.yml lightning_color) and the thunder follows by the distance.
    evt.LightningFlash(x, y, z)
    local shake = BOLT.shake
    evt.CameraShake(shake[1], shake[2], x, y, z, shake[3], shake[4])
    local px, py, pz = evt.GetPartyPosition()
    local distance = math.sqrt((px - x) ^ 2 + (py - y) ^ 2)
    if distance <= BOLT.radius and math.abs(pz - z) <= BOLT.radius then
        evt.DamagePlayer(Players.All, 1, distance > BOLT.core and damage // 2 or damage)
    end
    evt.SetMapVar("hh_lt_struck", evt.GetMapVar("hh_lt_struck", 0) + 1)
    evt.SetMapVar("hh_lt_fired", fired and 1 or 0)
end

local function lightningTick(clock)
    local hit = evt.GetMapVar("hh_lt_hit", 0)
    if hit > 0 and clock >= hit then
        evt.SetMapVar("hh_lt_hit", 0)
        lightningImpact()
    end
    local config = lightningConfig()
    if config == nil then
        return
    end
    local next = evt.GetMapVar("hh_lt_next", 0)
    if next == 0 then
        evt.SetMapVar("hh_lt_next", clock + config.quiet + lightningInterval(config))
        return
    end
    if clock < next or evt.GetMapVar("hh_lt_hit", 0) > 0 then
        return
    end
    evt.SetMapVar("hh_lt_next", clock + lightningInterval(config))
    local x, y, z = lightningPoint(config)
    if x ~= nil then
        Hesper.lightningStrike(x, y, z)
    end
end

-- Meteors on Vharakesh: rare while the storm's lightning lasts, rarer than Kreegfall's after it; none once cleansed.
Hesper.METEOR_MAPS["Vharakesh"] = {
    interval = {120, 240}, quiet = 90, near = 1500, far = 5000,
    stretch = function()
        return Hesper.stormActive() and 4 or 2
    end,
    zones = {},
    forbidden = Hesper.LIGHTNING_MAPS["Vharakesh"].forbidden,
}

-- Fire geysers (the geyser field) ----------------------------------------------------------------------------------
--
-- While the party is in the field: every 10 s each geyser of the active half puffs (smoke, two seconds' warning),
-- then bursts for three seconds (a column of fire; 60-120 Fire damage to the party within 288 of it at the burst).
-- The halves alternate, so the path between bursts is the way north.
Hesper.GEYSERS = {
    ["Vharakesh"] = {
        field = {cell(62, 72)[1], cell(62, 72)[2], 6000},
        every = 10, warn = 2, radius = 288, damage = {60, 120},
        points = {cell(56, 66), cell(60, 64), cell(64, 66), cell(68, 68), cell(59.5, 69.5), cell(63, 75), cell(66, 77),
                  cell(60.5, 80)},                                                    -- V-O's vents (gen.GEYSERS)
    },
}

function Hesper.geyserBurst(point, radius, damageRange)
    local z = evt.FloorHeight(point[1], point[2]) or 0
    evt.SpawnWorldEffect("mm9:column_of_fire", point[1], point[2], z, 1.5)
    Hesper.soundAt("hh_geyser_burst", point[1], point[2], z)
    local px, py, pz = evt.GetPartyPosition()
    if (px - point[1]) ^ 2 + (py - point[2]) ^ 2 <= radius * radius and math.abs(pz - z) < 512 then
        local damage = maw(evt.RandomBetween(damageRange[1], damageRange[2]))
        evt.DamagePlayer(Players.All, 0, damage)
        Hesper.say(tr("The geyser bursts under you!"))
        return damage
    end
    return 0
end

local function geyserTick(clock)
    local config = Hesper.GEYSERS[evt.GetCurrentMapName()]
    if config == nil or not partyNear(config.field, config.field[3]) then
        return
    end
    local phase = clock % config.every
    local half = (clock // config.every) % 2
    for index, point in ipairs(config.points) do
        if index % 2 == half then
            if phase == 0 then
                local z = evt.FloorHeight(point[1], point[2]) or 0
                evt.SpawnWorldEffect("mm9:smoke", point[1], point[2], z, 1.5)
            elseif phase == config.warn then
                Hesper.geyserBurst(point, config.radius, config.damage)
            end
        end
    end
end

-- Gate surges (the Demon Gate, until D11 is done) -----------------------------------------------------------------
--
-- Every `every` seconds while the party is within `reach` of the gate, the shield is down and Shut the Gate is not
-- done: `count` monsters (pairs from the list in turn) step out of the gate into `group`, while fewer than `max_alive`
-- of earlier surges live. D11's own surges call Hesper.gateSurge(itsConfig) from its map timer.
Hesper.GATE_SURGE = {
    ["Vharakesh"] = {
        at = cell(86, 45.5), reach = 7000, every = 180, count = 8, group = 190, max_alive = 12,  -- V-O: the yard
        monsters = {10170, 10250, 10161, 10171, 10180, 10251},
        stop_qbit = "d11_cleared",
    },
}

function Hesper.gateSurge(config)
    local prefix = "hh_surge_" .. tostring(config.group)
    local summoned = evt.GetMapVar(prefix .. "_total", 0)
    local alive = summoned - deadInGroup(config.group)
    if alive >= config.max_alive then
        return 0
    end
    local z = evt.FloorHeight(config.at[1], config.at[2]) or config.at[3] or 0
    local placed = 0
    local turn = evt.GetMapVar(prefix .. "_turn", 0)
    for pair = 1, math.max(1, config.count // 2) do
        local monster = config.monsters[(turn + pair - 1) % #config.monsters + 1]
        local count = evt.SummonMonstersById{monster = monster, x = config.at[1], y = config.at[2], z = z + 32,
            count = math.min(2, config.count - placed), group = config.group, radius = 384, hostile = true,
            effect = "mm9:town_portal"}
        placed = placed + (count or 0)
    end
    evt.SetMapVar(prefix .. "_turn", turn + 1)
    evt.SetMapVar(prefix .. "_total", summoned + placed)
    Hesper.soundAt("Town Portal", config.at[1], config.at[2], z)
    Hesper.say(tr("The Demon Gate flares, and the hive pours through it."))
    return placed
end

local function surgeTick(clock)
    local config = Hesper.GATE_SURGE[evt.GetCurrentMapName()]
    if config == nil or isSet(qbit(config.stop_qbit)) or not Hesper.crownBroken()
        or not partyNear(config.at, config.reach) then
        return
    end
    local next = evt.GetMapVar("hh_surge_next", 0)
    if next == 0 or clock >= next then
        if next ~= 0 then
            Hesper.gateSurge(config)
        end
        evt.SetMapVar("hh_surge_next", clock + config.every)
    end
end

local function razedTick(clock)
    if clock % 20 == 0 and Hesper.isDone("hornholt") and partyNear(Hesper.HORNHOLT.beacon, 12000) then
        razeEffects()
    end
end

function Hesper.map2Active()
    local name = evt.GetCurrentMapName()
    return Hesper.LIGHTNING_MAPS[name] ~= nil or Hesper.GEYSERS[name] ~= nil or Hesper.GATE_SURGE[name] ~= nil
        or evt.GetMapVar("hh_lt_hit", 0) > 0
end

function Hesper.map2Tick(clock)
    lightningTick(clock)
    if onVharakesh() then
        geyserTick(clock)
        surgeTick(clock)
        razedTick(clock)
    end
end

-- Directives' effects beyond their bits (hesper_common.lua Hesper.complete runs Hesper.AFTER[key]) ----------------

local function killAll(monster)
    local killed = 0
    forEachActor(function(index, id)
        if id == monster and not evt.IsMapActorDead(index) then
            if evt.KillMapActor(index) then
                killed = killed + 1
            end
        end
    end)
    return killed
end

Hesper.AFTER = {
    -- Ward III: the storm ends (the sky on the next Vharakesh load) and D10's lightning turrets die with it.
    ward3 = function()
        killAll(data().rows.lightning_turret)
        Hesper.applySky()
    end,
    crown = function()
        evt.PlaySoundName("hh_crown_break")
        if onVharakesh() then
            hook("crown")
            Hesper.hornholtMuster()
        end
    end,
    -- The Ruin Warden's core opens the Archive spire's vault (Hesper.archiveVault).
    ruins = function()
        evt.SetGlobalVar("hh_archive_vault", 1)
    end,
    hornholt = function()
        evt.PlaySoundName("hh_hornholt_raze")
        hook("raze")
        razeEffects()
    end,
    brood = function()
        Hesper.applySky()
    end,
}

-- The Archive spire's vault (Vharakesh event 140; lane KI3, H-99): sealed until Purge the Ruins sets hh_archive_vault.
-- The first opening gives the Mirror Carapace, identified, once (QBit archive_vault). Returns whether the vault opens.
function Hesper.archiveVault()
    if evt.GetGlobalVar("hh_archive_vault", 0) == 0 then
        return false
    end
    if not isSet(qbit("archive_vault")) then
        SetQBit(QBit(qbit("archive_vault")))
        local item = data().items.mirror_carapace
        evt.GiveItem(item, {identified = true})
        Hesper.say(tr("An Ancient graft rests in the vault's cradle. (Implant: {item}.)",
            {item = tr(data().implants[item])}))
    end
    return true
end

function Hesper.shipKilled()
    return Hesper.complete("ship")
end

function Hesper.broodEnded()
    return Hesper.complete("brood")
end

-- After the queen_dies cinematic (D14's evt:queen_done): End the Brood (500k, the Queen's Eye, 120060 and 120044) and
-- the hive monsters alive in the throne room die (H-79: only there; box {x1, y1, x2, y2}, nil: the whole map).
-- Returns how many it killed.
function Hesper.queenDead(box)
    Hesper.broodEnded()
    local killed = 0
    forEachActor(function(index, id)
        if id >= 10000 and id <= 10999 and not evt.IsMapActorDead(index) then
            local x, y = evt.GetMapActorPosition(index)
            if x ~= nil and (box == nil or inBox(box, x, y)) and evt.KillMapActor(index) then
                killed = killed + 1
            end
        end
    end)
    return killed
end

-- Every kill (the kill hook): Hornholt's counter.
function Hesper.onMap2Kill(monsterId)
    if onVharakesh() and Hesper.hornholtMustered() then
        Hesper.hornholtCheck()
    end
end

function Hesper.shelfPodsDestroyed()
    local count = 0
    for _, bit in ipairs(data().shelf_pods.qbits) do
        count = count + (isSet(bit) and 1 or 0)
    end
    return count
end

-- Bosses (DECISIONS H-74) ------------------------------------------------------------------------------------------
--
-- The Forgemaster (D08): his behaviour (forgemaster.lua) asks every 4 s while he fights; each living Capacitor Column
-- heals him 1 % of his hit points along a green arc. Returns the heal.
Hesper.FORGE_HEAL_PERCENT = 1

function Hesper.forgeHeal()
    local forgemaster = livingActorOf(data().bosses.forgemaster)
    if forgemaster == nil then
        return 0
    end
    local hp, maxHp = evt.GetMapActorHp(forgemaster)
    if hp == nil then
        return 0
    end
    local fx, fy, fz = evt.GetMapActorPosition(forgemaster)
    local columns = 0
    forEachActor(function(index, id)
        if id == data().rows.capacitor_column and not evt.IsMapActorDead(index) then
            columns = columns + 1
            local cx, cy, cz = evt.GetMapActorPosition(index)
            if cx ~= nil and fx ~= nil then
                -- From the column's arc socket (its top centre, 4.2 m up; V-C2) to the Forgemaster's chest.
                evt.Beam("hh_forge_arc_" .. tostring(index), "openyamm:fx/arc_beam", cx, cy, cz + 420, fx, fy,
                    fz + 230, 1.0)
            end
        end
    end)
    if columns == 0 then
        return 0
    end
    local heal = math.max(1, maxHp * Hesper.FORGE_HEAL_PERCENT * columns // 100)
    evt.SetMapActorHp(forgemaster, math.min(maxHp, hp + heal))
    if fx ~= nil then
        Hesper.soundAt("hh_arc_heal", fx, fy, fz)
    end
    if evt.GetMapVar("hh_forge_told", 0) == 0 then
        evt.SetMapVar("hh_forge_told", 1)
        Hesper.say(tr("Green arcs leap from the capacitor columns and knit the Forgemaster's wounds. Break the "
            .. "columns!"))
    end
    return heal
end

-- The Cinder Matriarch (D09): every 14 s her behaviour asks to hop; she flies to another standing perch (a perch
-- whose piece has fallen is struck off: its destructible destroyed, or the map variable hh_perch_<key>_fell set by
-- the map), lands, and her breath follows (the behaviour's telegraph). After each breath the map's hook
-- matriarch_breath runs (D09's crumble check). At 2/3 and 1/3 she screams: Hesper.matriarchScream().
Hesper.MATRIARCH = {
    perches = {
        {key = "crown", at = {-7360, 600, -512}},
        {key = "n", at = {-5888, 1152, -512}, destructible = 5},
        {key = "s", at = {-5888, -1152, -512}, destructible = 6},
        {key = "c", at = {-5888, 0, -512}},
        {key = "shore", at = {-4928, 1900, -512}},
    },
}

local function perchStands(perch)
    if evt.GetMapVar("hh_perch_" .. perch.key .. "_fell", 0) ~= 0 then
        return false
    end
    return perch.destructible == nil or not evt.IsDestructibleDestroyed(perch.destructible)
end

function Hesper.matriarchHop()
    local matriarch = livingActorOf(data().bosses.cinder_matriarch)
    if matriarch == nil then
        return nil
    end
    local current = evt.GetMapVar("hh_matriarch_perch", 1)
    local choices = {}
    for index, perch in ipairs(Hesper.MATRIARCH.perches) do
        if index ~= current and perchStands(perch) then
            table.insert(choices, index)
        end
    end
    if #choices == 0 then
        return nil
    end
    local pick = choices[evt.RandomBetween(1, #choices)]
    local at = Hesper.MATRIARCH.perches[pick].at
    evt.MoveActorTo(matriarch, at[1], at[2], at[3], 0, true)
    evt.SetMapVar("hh_matriarch_perch", pick)
    return pick
end

function Hesper.matriarchBreathed()
    Hesper.callMapHook("matriarch_breath")
end

function Hesper.matriarchScream()
    -- A counter the map's own program can watch (D09) whichever program runs this.
    evt.SetMapVar("hh_matriarch_screams", evt.GetMapVar("hh_matriarch_screams", 0) + 1)
    evt.PlaySoundName("hh_matriarch_scream")
    Hesper.say(tr("The Cinder Matriarch screams, and her nests answer."))
    Hesper.callMapHook("matriarch_scream")
end

-- The Hierarch (D13) falters at a third: the map's hook hierarch_falter; the Queen's phases (D14): its hook
-- queen_phase (2 | 3; vent waves). The shields are the rows' (the conduits' and egg sacs' links).
function Hesper.hierarchFalter()
    Hesper.say(tr("The Hierarch staggers. His cables tear out of the throne."))
    Hesper.callMapHook("hierarch_falter")
end

function Hesper.queenPhase(phase)
    if phase == 2 then
        Hesper.say(tr("The Hive Queen shrieks. Her egg sacs swell and a ward closes round her: burst the sacs!"))
    else
        Hesper.say(tr("The Hive Queen tears at her roots in fury."))
    end
    Hesper.callMapHook("queen_phase", phase)
end

-- The Lantern's fifth topic: the Crown ---------------------------------------------------------------------------

function Hesper.lanternCrown()
    local lines = {}
    local wards = 0
    for number = 1, 3 do
        wards = wards + (Hesper.wardDown(number) and 1 or 0)
    end
    if Hesper.crownBroken() then
        table.insert(lines, tr("The Crown's shield is down."))
    else
        table.insert(lines, tr("The Crown's shield holds: {count} of 3 wards broken.", {count = tostring(wards)}))
    end
    if Hesper.isDone("hornholt") then
        table.insert(lines, tr("Hornholt is ash."))
    elseif Hesper.crownBroken() then
        local defenders, spires = Hesper.hornholtCount()
        table.insert(lines, tr("Hornholt: {defenders} defenders, {spires} spires left.",
                               {defenders = tostring(defenders), spires = tostring(spires)}))
    end
    if isSet(qbit("d11_cleared")) then
        table.insert(lines, tr("The Demon Gate is shut."))
    elseif Hesper.crownBroken() then
        table.insert(lines, tr("The Demon Gate is open and surging."))
    end
    if isSet(qbit("cleansed")) then
        table.insert(lines, tr("The Brood is ended."))
    elseif isSet(qbit("d13_cleared")) then
        table.insert(lines, tr("The reactor is dead; the Descent into the Brood Throne is open."))
    end
    if evt.GetGlobalVar("hh_archive_vault", 0) ~= 0 then
        table.insert(lines, tr("The Archive spire's vault is open."))
    end
    return table.concat(lines, "\n")
end

-- Map events the bosses' behaviours run (directives.yml events) -----------------------------------------------------

function Hesper.registerMap2Hooks(events)
    if events.forge_heal ~= nil then
        RegisterEvent(events.forge_heal, "The capacitor columns heal the Forgemaster", function()
            Hesper.forgeHeal()
        end)
    end
    if events.hierarch_falter ~= nil then
        RegisterEvent(events.hierarch_falter, "The Hierarch falters", function()
            Hesper.hierarchFalter()
        end)
    end
    for index, id in ipairs(events.queen_phase or {}) do
        RegisterEvent(id, "The Hive Queen's phase", function()
            Hesper.queenPhase(index + 1)
        end)
    end
    if events.matriarch_scream ~= nil then
        RegisterEvent(events.matriarch_scream, "The Cinder Matriarch screams", function()
            Hesper.matriarchScream()
        end)
    end
    if events.matriarch_hop ~= nil then
        RegisterEvent(events.matriarch_hop, "The Cinder Matriarch hops", function()
            Hesper.matriarchHop()
        end)
    end
    if events.matriarch_breath ~= nil then
        RegisterEvent(events.matriarch_breath, "The Cinder Matriarch breathed", function()
            Hesper.matriarchBreathed()
        end)
    end
end
