-- The Hesper world's hand-written helpers (lane W, level_generation/projects/hesper_hive/lanes/W.md "Interfaces").
-- Prepended to the global program and to every Hesper map's program, before the generated hesper_data.lua (the
-- Directives, QBits, rewards and Lantern lines from world/source/directives.yml), which calls Hesper.registerHooks()
-- at its end once HesperData exists.
--
-- Concept: a Directive completes the moment its condition is met, wherever the party is. The Lantern says one line,
-- the journal line closes (its row's forbidden QBit is the Directive's own), experience goes to every member and the
-- items to the party at once. DECISIONS H-106: what a placed boss leaves on its death is loot, never a gift: a single
-- item is that boss's scene item (its map's gen.py `carries`, the scene's carried_item_id, as MM8's Jerick
-- Whistlebone carries the Sword of Whistlebone), and the items of a Directive or kill that a boss's death completes go
-- into its corpse (evt.AddMonsterLoot); only a reward that is no kill is given (evt.GiveItem).
--
-- For the map lanes (O, D): call these from a map's wiring; every one is safe to call again.
--   Hesper.complete(key, actor) complete a Directive by its key (directives.yml): beachhead, crucible, kennels,
--                               derelict, ward1, pods, ashjaw. Returns true when this call completed it. With the
--                               map actor index of the boss whose death completed it, its items go into that corpse.
--   Hesper.armouryReached()     the Derelict's armoury (Strip the Derelict)
--   Hesper.wardBroken(n)        Ward Heart n broken (slice 1: n = 1, First Ward)
--   Hesper.wardDown(n)          whether Ward Heart n is broken (read this, not a dungeon's cleared bit: H-57)
--   Hesper.mesaCleared()        the Gate Mesa is clear (Beachhead); also checked by itself after every kill in Cinder
--                               Reach: the mesa's Kreegan are monster group HesperData.beachhead_group (1)
--   Hesper.podsDestroyed()      how many Cinder Reach pods are gone (0-10); Hesper.podsBurned() all ten
--   Hesper.podDestroyed(n)      whether Cinder pod n (1–10) has been burned
--   Hesper.isDone(key)          whether a Directive is complete
--   Hesper.say(text, sound)     a Lantern line: status text, and its voice when a sound name is given (lane VO:
--                               through the engine's voice queue, evt.PlayVoiceLine, so lines never overlap)
--   Hesper.lantern(key)         the Lantern's line `key` of directives.yml lantern.voice, spoken
--   Hesper.sayAfter(text)       a line of text that waits until the Lantern has finished speaking
-- Boss deaths complete their Directives by monster id (the kill hook below): no map wiring.

Hesper = Hesper or {}

local function data()
    return HesperData
end

local function isSet(bit)
    return bit ~= nil and bit ~= 0 and IsQBitSet(QBit(bit))
end

local function findDirective(key)
    for _, directive in ipairs(data().directives) do
        if directive.key == key then
            return directive
        end
    end
    return nil
end

-- A map's own hook (lane V-W; hesper_crown.lua "Map hooks"): the active map's event titled "hook:<name>" runs right
-- after this event, in the map's program; arg (a whole number) waits in the named map variable hh_hook_<name>.
function Hesper.callMapHook(name, arg)
    evt.SetMapVar("hh_hook_" .. name, arg or 0)
    evt.CallMapHook(name)
end

-- A status line held by its length (over 30 characters 2 seconds and one more for each 15, at most 6). With a sound
-- (lane VO) it is the Lantern speaking: the engine's voice queue (evt.PlayVoiceLine) plays the clip on the voice
-- volume with the line as its subtitle, after any line still playing and never over a cinematic; delaySeconds holds
-- it back (a dungeon's first line waits for the map's own arrival text). The clip's length comes from the build
-- (HesperData.voice_seconds).
function Hesper.say(text, sound, delaySeconds)
    if text == nil or text == "" then
        return
    end
    if sound ~= nil and sound ~= "" then
        evt.PlayVoiceLine(text, sound, (data().voice_seconds or {})[sound] or 0, delaySeconds or 0)
        return
    end
    if #text <= 30 then
        evt.StatusText(text)
    else
        evt.StatusText(text, math.max(2, math.min(6, 2 + #text // 15)))
    end
end

-- A line of text in the Lantern's turn, shown right after the line queued just before it has been spoken (an
-- implant's name after the boss line, the relay's stat after its line). alone: no line of its own to follow; it waits
-- delaySeconds and its turn.
function Hesper.sayAfter(text, delaySeconds, alone)
    if text ~= nil and text ~= "" then
        evt.PlayVoiceLine(text, "", 0, delaySeconds or 0, not alone)
    end
end

-- The Lantern's line `key` (directives.yml lantern.voice: {text, sound}; HesperData names the text `lantern`), spoken.
-- Returns false for an unknown key.
function Hesper.lantern(key, delaySeconds)
    local line = (data().lantern.voice or {})[key]
    if line == nil then
        return false
    end
    Hesper.say(tr(line.lantern), line.sound, delaySeconds)
    return true
end

-- Implants (H-99) come identified, as the Archive lectern gives its four. With actorIndex (the boss whose death paid
-- it, H-106) the items join that corpse's loot, looted like the rest and never on the cursor; a death with no actor
-- to hold them (an emptied corpse, a scenario's replay) and a reward that is no kill give them. Returns the names of
-- the implants paid.
local function pay(experience, items, sets, actorIndex)
    for _, bit in ipairs(sets or {}) do
        SetQBit(QBit(bit))
    end
    if experience ~= nil and experience > 0 then
        evt.ForPlayer(Players.All)
        AddValue(Experience, experience)
        evt.ForPlayer(Players.Current)
    end
    local implants = {}
    for _, item in ipairs(items or {}) do
        local name = (data().implants or {})[item]
        local options = name ~= nil and {identified = true} or {}   -- never nil: GiveItem reads (level, type)
        if actorIndex == nil or not evt.AddMonsterLoot(actorIndex, item, options) then
            evt.GiveItem(item, options)
        end
        if name ~= nil then
            table.insert(implants, name)
        end
    end
    return implants
end

-- The implants a boss's scene item holds (H-106 `carried`), for the Lantern's line at its death.
local function carriedImplants(carried, implants)
    for _, item in ipairs(carried or {}) do
        local name = (data().implants or {})[item]
        if name ~= nil then
            table.insert(implants, name)
        end
    end
    return implants
end

-- A Lantern line and the implants a reward paid or a dead boss holds (H-99, H-106): the line spoken, then each
-- "Implant: Chitin Graft." as a line of its own (lane VO: the subtitle is the spoken words, nothing appended).
-- delaySeconds holds the implant lines back when there is no spoken line, so a line another Directive of the same
-- kill speaks goes first (Lord Xith: Depose the Court speaks for him).
local function sayWithImplants(line, sound, implants, delaySeconds)
    local spoken = line ~= nil and line ~= ""
    if spoken then
        Hesper.say(tr(line), sound, delaySeconds)
    end
    for _, name in ipairs(implants) do
        Hesper.sayAfter(tr("Implant: {item}.", {item = tr(name)}), spoken and 0 or 0.5, not spoken)
    end
end

function Hesper.isDone(key)
    local directive = findDirective(key)
    return directive ~= nil and isSet(directive.done)
end

function Hesper.complete(key, actorIndex, quiet)
    local directive = findDirective(key)
    if directive == nil then
        evt.StatusText(tr("Unknown Hesper directive: {key}", {key = tostring(key)}))
        return false
    end
    if isSet(directive.done) then
        return false
    end
    SetQBit(QBit(directive.done))
    local implants = carriedImplants(directive.carried,
                                     pay(directive.experience, directive.items, directive.sets, actorIndex))
    if not quiet then
        sayWithImplants(directive.lantern, directive.sound, implants)
    end
    -- Lane V-W: what a Directive opens beyond its bits (hesper_crown.lua: the Crown, the storm, the Archive vault).
    local after = (Hesper.AFTER or {})[key]
    if after ~= nil then
        after(directive)
    end
    return true
end

function Hesper.armouryReached()
    return Hesper.complete("derelict")
end

-- Whether Ward Heart n is broken (DECISIONS H-57: the Ward bits, never a dungeon's cleared bit; slice 1: n = 1).
function Hesper.wardDown(number)
    return isSet(data().qbits["ward" .. tostring(number)])
end

function Hesper.wardBroken(number)
    if number == 1 or number == 2 or number == 3 then
        -- Lane VO: the last Ward of the three completes Break the Crown in the same event; only its line is spoken.
        local last = true
        for other = 1, 3 do
            last = last and (other == number or Hesper.wardDown(other))
        end
        local done = Hesper.complete("ward" .. tostring(number), nil, last and Hesper.checkCrown ~= nil)
        -- Lane V-W: the third Ward down (in any order) breaks the Crown (hesper_crown.lua).
        if Hesper.checkCrown ~= nil then
            Hesper.checkCrown()
        end
        return done
    end
    -- Ward Hearts without a Directive of their own yet (Ward II, D07: lane KD): the Ward bit alone.
    local bit = data().qbits["ward" .. tostring(number)]
    if bit == nil or isSet(bit) then
        return false
    end
    SetQBit(QBit(bit))
    return true
end

-- Beachhead: the group is cleared when it has a dead member and no living one (an empty group never counts).
function Hesper.mesaCleared()
    return Hesper.complete("beachhead")
end

-- Every Directive whose condition is a monster group on a map (Beachhead, Break the Gap Fort, Silence the Guns):
-- checked after each kill on that map. A group counts as cleared with a dead member and no living one.
-- Hesper's monsters (its rows) inside a box of map units: true when at least one lies dead there and none lives
-- (Break the Gap Fort: the fort's garrison, which Kreegfall's build gives no group of its own).
local function areaCleared(box)
    local index, dead, alive = 0, 0, 0
    while true do
        local id = evt.GetMapActorMonsterId(index)
        if id == nil then
            break
        end
        if id >= 10000 and id <= 10999 then
            local x, y = evt.GetMapActorPosition(index)
            if x ~= nil and x >= box[1] and x <= box[3] and y >= box[2] and y <= box[4] then
                if evt.IsMapActorDead(index) then
                    dead = dead + 1
                else
                    alive = alive + 1
                end
            end
        end
        index = index + 1
    end
    return dead > 0 and alive == 0
end
Hesper.areaCleared = areaCleared

local function checkGroups()
    local mapName = evt.GetCurrentMapName()
    for _, directive in ipairs(data().directives) do
        local box = (directive.when or {}).area_cleared
        if box ~= nil and directive.when.map_name == mapName and not isSet(directive.done) and areaCleared(box) then
            Hesper.complete(directive.key)
        end
        local group = (directive.when or {}).group_killed
        if group ~= nil and group ~= 0 and directive.when.map_name == mapName and not isSet(directive.done)
            and evt.CheckMonstersKilled(ActorKillCheck.Group, group, 1, false)
            and evt.CheckMonstersKilled(ActorKillCheck.Group, group, 0, false) then
            Hesper.complete(directive.key)
        end
    end
end

-- Directives whose condition is a set of QBits (Depose the Court: the three lords' bits).
local function checkBits()
    for _, directive in ipairs(data().directives) do
        local bits = (directive.when or {}).bits
        if bits ~= nil and not isSet(directive.done) then
            local all = true
            for _, bit in ipairs(bits) do
                all = all and isSet(bit)
            end
            if all then
                Hesper.complete(directive.key)
            end
        end
    end
end
Hesper.checkBits = checkBits

function Hesper.podsDestroyed()
    local count = 0
    for _, bit in ipairs(data().pods.qbits) do
        if isSet(bit) then
            count = count + 1
        end
    end
    return count
end

function Hesper.podDestroyed(number)
    return isSet(data().pods.qbits[number])
end

function Hesper.podsBurned()
    return Hesper.podsDestroyed() >= #data().pods.qbits
end

-- Lane V-W: Vharakesh's eight Shelf pods (Burn the Pods: the Shelf) and Hornholt's six brood hearts, each its own
-- row and QBit as map 1's pods.
local function shelfPodKilled(monsterId)
    local pods = data().shelf_pods
    for index, id in ipairs(pods.monsters) do
        if id == monsterId then
            if not isSet(pods.qbits[index]) then
                SetQBit(QBit(pods.qbits[index]))
                local count = 0
                for _, bit in ipairs(pods.qbits) do
                    count = count + (isSet(bit) and 1 or 0)
                end
                if count >= #pods.qbits then
                    Hesper.complete("shelf_pods")
                else
                    Hesper.say(tr(data().lantern.lines.shelf_pod or "", {count = tostring(count)}))
                end
            end
            return true
        end
    end
    return false
end

local function heartKilled(monsterId)
    for index, id in ipairs(data().hearts.monsters) do
        if id == monsterId then
            if not isSet(data().hearts.qbits[index]) then
                SetQBit(QBit(data().hearts.qbits[index]))
                if Hesper.spireDown ~= nil then
                    Hesper.spireDown(index)
                end
            end
            return true
        end
    end
    return false
end

local function podKilled(monsterId)
    if shelfPodKilled(monsterId) or heartKilled(monsterId) then
        return true
    end
    local pods = data().pods
    for index, id in ipairs(pods.monsters) do
        if id == monsterId then
            if isSet(pods.qbits[index]) then
                return true
            end
            SetQBit(QBit(pods.qbits[index]))
            local count = Hesper.podsDestroyed()
            if count >= #pods.qbits then
                Hesper.complete("pods")
            elseif count == 1 and Hesper.lantern("pod_first") then
                -- Lane VO: the one pod the Lantern speaks for; the rest are counters.
            else
                local line = data().lantern.lines.pod or ""
                Hesper.say(tr(line, {count = tostring(count)}))
            end
            return true
        end
    end
    return false
end

local function bossKilled(monsterId, actorIndex)
    local mapName = evt.GetCurrentMapName()
    for _, directive in ipairs(data().directives) do
        local when = directive.when or {}
        -- A when.map keeps the Directive to that map's boss (Crack the Clutch: D04's Brood Mother, not D05's).
        for _, id in ipairs((when.map_name == nil or when.map_name == mapName) and when.killed or {}) do
            if id == monsterId then
                Hesper.complete(directive.key, actorIndex)
            end
        end
    end
    for _, kill in ipairs(data().kills) do
        -- The first bit pays the entry once (build_world.py requires it): the hook runs in the global and map scope.
        if kill.monster == monsterId and not isSet((kill.sets or {})[1]) then
            local implants = carriedImplants(kill.carried, pay(0, kill.items, kill.sets, actorIndex))
            sayWithImplants(kill.lantern, kill.sound, implants, kill.after)
        end
    end
end

-- Evolving implants (H-83): the engine counts 1 for each party kill; a Hesper boss or unique counts 10. The hook runs
-- in the global and the map scope alike, so a named map variable keeps each boss's kill to one credit.
local function creditBossImplantKills(context, monsterId)
    if not context.byParty or context.actorIndex == nil then
        return
    end
    for _, id in pairs(data().bosses or {}) do
        if id == monsterId then
            local credited = "hh_implant_boss_" .. tostring(context.actorIndex)
            if evt.GetMapVar(credited, 0) == 0 then
                evt.SetMapVar(credited, 1)
                evt.CreditImplantKills(9)
            end
            return
        end
    end
end

-- Implants cut from the Kreegan castes (DECISIONS H-100 (7); monsters.yml implant_drops, HesperData.implant_drops).
-- A party kill of a marked row rolls once. The hook runs in the global and the map scope alike: a map variable
-- stamped with the game minute of the kill stops the second run of the same kill, and a refilled map's new actor at
-- that index rolls again on its own, later kill. The socket is picked evenly from the six, then the implant evenly
-- within it; it comes identified, into the monster's corpse beside its other loot (evt.AddMonsterLoot; lane IL), so
-- the party loots it as the rest (into the loot pouch when the party has one), never onto the cursor; a monster
-- without a corpse lets it fall where it died. After `cap` random drops in the campaign (global variable
-- hh_implant_drops) the chance is x after_cap. Scenarios force the chance with the global variable
-- hh_implant_drop_test (per cent). Co-op: kill hooks run on the host only (a guest's replica runs no map scripts);
-- the corpse is the host's, which every player loots through it, and saved with the map.
function Hesper.implantDropChance(monsterId)
    local drops = data().implant_drops
    local row = drops ~= nil and drops.monsters[monsterId] or nil
    if row == nil then
        return 0
    end
    local forced = evt.GetGlobalVar("hh_implant_drop_test", 0)
    local chance = forced > 0 and forced / 100 or row.chance
    if drops.cap > 0 and evt.GetGlobalVar("hh_implant_drops", 0) >= drops.cap then
        chance = chance * drops.after_cap
    end
    return chance
end

function Hesper.rollImplantDrop(context, monsterId)
    local drops = data().implant_drops
    local row = drops ~= nil and drops.monsters[monsterId] or nil
    if row == nil or not context.byParty or context.actorIndex == nil then
        return
    end
    local rolled = "hh_implant_roll_" .. tostring(context.actorIndex)
    local stamp = evt.CurrentGameMinutes() + 1
    if evt.GetMapVar(rolled, 0) == stamp then
        return
    end
    evt.SetMapVar(rolled, stamp)
    if evt.RandomBetween(1, 1000000) > math.floor(Hesper.implantDropChance(monsterId) * 1000000 + 0.5) then
        return
    end
    local socket = drops.sockets[evt.RandomBetween(1, #drops.sockets)]
    local item = socket[evt.RandomBetween(1, #socket)]
    evt.SetGlobalVar("hh_implant_drops", evt.GetGlobalVar("hh_implant_drops", 0) + 1)
    if not evt.AddMonsterLoot(context.actorIndex, item, {identified = true}) then
        -- No dead actor to hold it (its corpse emptied already, or a scenario's actor index): given instead.
        evt.GiveItem(item, {identified = true})
    end
    Hesper.say(tr("Cut from the {monster}: {implant}.",
                  {monster = tr(row.name), implant = tr((data().implants or {})[item] or "")}))
end

local function onMonsterKilled(context)
    context = context or evt.GetHookContext()
    local monsterId = context and context.monsterId or 0
    if monsterId == 0 then
        return
    end
    creditBossImplantKills(context, monsterId)
    Hesper.rollImplantDrop(context, monsterId)
    if podKilled(monsterId) then
        return
    end
    if monsterId == data().ganglion then
        Hesper.ganglionCut()
    end
    bossKilled(monsterId, context.actorIndex)
    checkBits()
    checkGroups()
    if Hesper.onMap2Kill ~= nil then
        Hesper.onMap2Kill(monsterId)
    end
end

-- The Lantern ------------------------------------------------------------------------------------------------------

local function openDirectivesText()
    local lines = {}
    for _, directive in ipairs(data().directives) do
        if not isSet(directive.done) then
            local line = tr(directive.name)
            if directive.hint ~= nil and directive.hint ~= "" then
                line = tr("{directive}: {hint}", {directive = line, hint = tr(directive.hint)})
            end
            table.insert(lines, line)
        end
    end
    if #lines == 0 then
        return tr("Every Directive on this world is complete. I have nothing left to ask of you.")
    end
    return tr("Open Directives.\n{list}", {list = table.concat(lines, "\n")})
end

local function planetStatusText()
    local lines = {}
    for _, region in ipairs(data().regions) do
        local name = tr(region.name)
        local line
        if isSet(region.purged) then
            line = tr("{region}: purged (100%).", {region = name})
        elseif region.key == "brim" and Hesper.shelfPodsDestroyed ~= nil then
            local burned = Hesper.shelfPodsDestroyed()
            line = tr("{region}: infested ({percent}% purged, {count} of {total} pods destroyed).",
                      {region = name, percent = tostring(100 * burned // region.pods),
                       count = tostring(burned), total = tostring(region.pods)})
        elseif region.key == "cinder" then
            local burned = Hesper.podsDestroyed()
            line = tr("{region}: infested ({percent}% purged, {count} of {total} pods destroyed).",
                      {region = name, percent = tostring(100 * burned // region.pods),
                       count = tostring(burned), total = tostring(region.pods)})
        else
            line = tr("{region}: infested (0% purged).", {region = name})
        end
        table.insert(lines, line)
    end
    local status = isSet(data().qbits.cleansed) and tr("Hesper: cleansed.") or tr("Hesper: infested.")
    return status .. "\n" .. table.concat(lines, "\n")
end

local function signalText()
    if isSet(data().qbits.cleansed) then
        return "The second signal is clear now: a frozen moon, further out on the web."
    end
    return "A second signal answers on the web. It is too faint to follow while this hive lives."
end

-- What the story finished stays gone (DECISIONS H-79, lane V-Q) ----------------------------------------------------
--
-- Hesper's maps refill on MM's timers (maps.yml refill_days): a refill, or a rebuilt layout, places every scene
-- actor anew. On every load the living actors the party's QBits say are finished leave the map's play: they move to
-- monster group GONE_GROUP, which is hidden. Dead actors keep their corpses; nothing dies again, so no loot, kill
-- hooks or experience. A finished actor is
--   - a boss whose Directive (when.killed) or kill (kills[].sets[1]) is done, on any map (a Directive with when.map:
--     on that map only, so D05's Brood Mother stays when D04's completed Crack the Clutch);
--   - a pod or brood heart whose own QBit is set (pods, shelf_pods, hearts);
--   - in a group a done Directive cleared on its map (when.group_killed: Beachhead, Silence the Guns);
--   - a Hesper monster in the box a done Directive cleared on its map (when.area_cleared: the Gap fort);
--   - in KEEP_DEAD below (what a map event finishes and the data cannot read).
-- The move is by group (evt.ChangeGroupToGroup) and by actor (evt.SetMonsterGroup), which the world applies before a
-- group's own bits, so a map event that shows a group again (Ashjaw's night, Kreegfall event "evt:195") leaves a
-- finished actor hidden.
local GONE_GROUP = 999

Hesper.KEEP_DEAD = {
    {map = "Kreegfall", group = 43, bit = 120007},       -- Raze Ashgate: the war camp's defenders
    {map = "Kreegfall", group = 44, bit = 120052},       -- the Creep beacon's creep
    {map = "Storm Spire", monster = 10191, bit = 120071}, -- D10's lightning turrets die with Ward III
}

local function insideBox(x, y, box)
    return x ~= nil and x >= box[1] and x <= box[3] and y >= box[2] and y <= box[4]
end

function Hesper.keepDead()
    local mapName = evt.GetCurrentMapName()
    local moved = false
    local gone = {}
    local boxes = {}

    local function retireGroup(group)
        -- Only a group with a living member: an all-dead group keeps its corpses where they fell.
        if group ~= nil and group ~= 0 and not evt.CheckMonstersKilled(ActorKillCheck.Group, group, 0, false) then
            evt.ChangeGroupToGroup(group, GONE_GROUP)
            moved = true
        end
    end

    for _, directive in ipairs(data().directives) do
        local when = directive.when or {}
        if isSet(directive.done) then
            for _, id in ipairs((when.map_name == nil or when.map_name == mapName) and when.killed or {}) do
                gone[id] = true
            end
            if when.map_name == mapName then
                retireGroup(when.group_killed)
                if when.area_cleared ~= nil then
                    table.insert(boxes, when.area_cleared)
                end
            end
        end
    end
    for _, kill in ipairs(data().kills or {}) do
        if isSet((kill.sets or {})[1]) then
            gone[kill.monster] = true
        end
    end
    for _, set in ipairs({data().pods, data().shelf_pods, data().hearts}) do
        for index, id in ipairs((set or {}).monsters or {}) do
            if isSet(set.qbits[index]) then
                gone[id] = true
            end
        end
    end
    for _, entry in ipairs(Hesper.KEEP_DEAD) do
        if entry.map == mapName and isSet(entry.bit) then
            if entry.group ~= nil then
                retireGroup(entry.group)
            end
            if entry.monster ~= nil then
                gone[entry.monster] = true
            end
        end
    end

    local index = 0
    while true do
        local id = evt.GetMapActorMonsterId(index)
        if id == nil then
            break
        end
        if not evt.IsMapActorDead(index) then
            local finished = gone[id] == true
            if not finished and id >= 10000 and id <= 10999 and #boxes > 0 then
                local x, y = evt.GetMapActorPosition(index)
                for _, box in ipairs(boxes) do
                    finished = finished or insideBox(x, y, box)
                end
            end
            if finished then
                evt.SetMonsterGroup(index, GONE_GROUP)
                moved = true
            end
        end
        index = index + 1
    end
    if moved then
        evt.SetMonGroupBit(GONE_GROUP, MonsterBits.Invisible, 1)
    end
end

-- The Lantern's arrival lines (lane VO) ------------------------------------------------------------------------------
--
-- On a Hesper map's load, at most one of: the first landing (lantern.voice arrival, in practice the Gate Mesa on
-- Kreegfall); the first outdoor landing after End the Brood (cleansed_sky); a return from off Hesper (the on-leave
-- hook set the global variable hh_vo_away when the party left for a map outside Hesper): return_first, then
-- return_a and return_b in turn (hh_vo_returns counts them), return_cleansed after End the Brood. Then a dungeon's
-- first entry (lantern.enter), once a game (hh_vo_enter_<key>), after the map's own arrival text (its `after`
-- seconds). Global variables, not map ones: a refill resets a map's variables and its arrival text plays again.
function Hesper.lanternArrival()
    local mapName = evt.GetCurrentMapName()
    local names = data().map_names or {}
    local outdoor = mapName == names.kreegfall or mapName == names.vharakesh
    local away = evt.GetGlobalVar("hh_vo_away", 0) == 1
    evt.SetGlobalVar("hh_vo_away", 0)
    if not isSet(data().qbits.arrived) then
        SetQBit(QBit(data().qbits.arrived))
        Hesper.lantern("arrival")
    elseif isSet(data().qbits.cleansed) and outdoor and evt.GetGlobalVar("hh_vo_sky", 0) == 0 then
        evt.SetGlobalVar("hh_vo_sky", 1)
        Hesper.lantern("cleansed_sky")
    elseif away and isSet(data().qbits.cleansed) then
        Hesper.lantern("return_cleansed")
    elseif away then
        local returns = evt.GetGlobalVar("hh_vo_returns", 0)
        evt.SetGlobalVar("hh_vo_returns", returns + 1)
        Hesper.lantern(returns == 0 and "return_first" or (returns % 2 == 1 and "return_a" or "return_b"))
    end
    for _, entry in ipairs(data().lantern.enter or {}) do
        local flag = "hh_vo_enter_" .. entry.key
        if entry.map_name == mapName and evt.GetGlobalVar(flag, 0) == 0 then
            evt.SetGlobalVar(flag, 1)
            Hesper.say(tr(entry.lantern), entry.sound, entry.after)
        end
    end
end

-- The on-leave hook: the party leaves Hesper for a map outside it (any map not named hh_*; the engine gives the
-- destination, evt.GetHookContext().destinationMapName). The Lantern's goodbye plays on the arriving map (the voice
-- queue carries it over the load). Returns whether the party left Hesper.
function Hesper.lanternLeaving(destination)
    destination = string.lower(destination or "")
    if destination == "" or string.sub(destination, 1, 3) == "hh_" then
        return false
    end
    evt.SetGlobalVar("hh_vo_away", 1)
    Hesper.lantern(isSet(data().qbits.cleansed) and "leave_cleansed" or "leave")
    return true
end

local function arrive()
    if evt.GetCurrentMapName() == "The Derelict" then Hesper.separateSavedDerelictTurrets() end
    local lantern = data().lantern
    if not HasFollowerNpc(lantern.npc) then
        AddFollowerNpc(lantern.npc)
    end
    Hesper.lanternArrival()
    Hesper.meteorsOnLoad()
    -- Lane V-W: map 2's state on every load (skies, the Crown, Hornholt; hesper_crown.lua).
    if Hesper.map2OnLoad ~= nil then
        Hesper.map2OnLoad()
    end
    Hesper.keepDead()
end

-- Called at the end of the generated hesper_data.lua, once HesperData exists.
function Hesper.registerHooks()
    local events = data().events
    local topics = data().lantern.topics
    RegisterGlobalEvent(topics[1].id, topics[1].title, function()
        evt.SetMessage(openDirectivesText())
    end)
    RegisterGlobalEvent(topics[2].id, topics[2].title, function()
        evt.SetMessage(planetStatusText())
    end)
    if topics[4] ~= nil then
        RegisterGlobalEvent(topics[4].id, topics[4].title, function()
            evt.SetMessage(Hesper.lanternImplants())
        end)
    end
    RegisterGlobalEvent(topics[3].id, topics[3].title, function()
        evt.SetMessage(signalText())
    end)
    if topics[5] ~= nil and Hesper.lanternCrown ~= nil then
        RegisterGlobalEvent(topics[5].id, topics[5].title, function()
            evt.SetMessage(Hesper.lanternCrown())
        end)
    end
    if Hesper.registerMap2Hooks ~= nil then
        Hesper.registerMap2Hooks(events)
    end
    RegisterMapOnLoadEvent(events.on_load, "Hesper arrival", arrive)
    RegisterMapOnLeaveEvent(events.on_leave, "The Lantern stays on Hesper", function()
        RemoveFollowerNpc(data().lantern.npc)
        Hesper.lanternLeaving(evt.GetHookContext().destinationMapName)
    end)
    RegisterMonsterKilledHook(events.monster_killed, "Hesper Directives", onMonsterKilled)
    for tier, id in ipairs(events.bloat_burst) do
        RegisterEvent(id, "A Bile Bloat bursts", function()
            Hesper.bloatBurst(tier)
        end)
    end
    for stage, id in ipairs(events.harvester_graft) do
        RegisterEvent(id, "The Sin-Harvester's graft", function()
            Hesper.harvesterGraft(stage)
        end)
    end
    -- Every second of play (30 game seconds: half a game minute, the game clock's rate and the shortest timer).
    RegisterMapTimerEvent(events.meteor_tick, 30, function()
        Hesper.meteorTick()
    end, "Hesper meteors")
end

-- Wells, founts, ichor casks, brood tents (lane K10, design.py FONTS and CASK_COLOURS; DECISIONS H-36) -------------
--
-- For the map lanes: a well's, fount's or cask's map event calls one of these with the decoration's cog. The event
-- has no hint of its own: the decoration's hint shows, and the first drink swaps the decoration to its "known" row
-- (level_generation/props/hh_kit2_claude/binding.yml), whose hint says what it does. Both are saved with the map.
--   Hesper.drinkFont(key, cog[, broodSlot[, broodGroup]])
--                                             key: ember_font, fury, brood, hive_mind, furnace, ember_skin, queen,
--                                             black_pool. The active character drinks. black_pool's brood wave
--                                             summons 6-8 of broodSlot (the map's spawn slot of its brood, 1-3;
--                                             default 1) into monster group broodGroup (default 0)
--   Hesper.drinkCask(stat, cog)               stat: might, intellect, personality, endurance, accuracy, speed, luck.
--                                             +4 permanent for the active character; the cask turns drained (row
--                                             hh_ichor_cask) for good. Place the stat's row hh_ichor_cask_<stat>
--   Hesper.caskDrunk(cog)                     whether that cask is drained
--   Hesper.razeTent(cog)                      a brood tent burns (row hh_brood_tent_burnt)
-- "Once a day" means once per game day (a new day starts at midnight).

-- Per-character limits live in player bits 12001-12099 (Hesper's block; Xeen uses 11xxx). A player bit outlives
-- worlds, as the characters do.
local PLAYER_BITS = {fury = 12001, brood = 12002, hive_mind = 12003, furnace = 12004, queen = 12005,
    -- Lane V-W: map 2's wells (hesper_crown.lua).
    coolant = 12006, sulphur = 12007, storm = 12008, wyrm_blood = 12009, nectar = 12010}

local function today()
    return evt.CurrentGameMinutes() // 1440
end

local function activeMember()
    return evt.GetCurrentPlayerIndex()
end

-- The active character's current hit points (event variables give no value, only comparisons).
local function currentHealth(member)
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
    return low
end

-- A party-wide daily limit (a named global variable holds the day it was last used).
local function usedToday(key)
    return evt.GetGlobalVar("hh_font_" .. key .. "_day", -1) == today()
end

local function markUsedToday(key)
    evt.SetGlobalVar("hh_font_" .. key .. "_day", today())
end

-- A per-character daily limit: the bit is set when the character drinks; the first drink of a new day clears
-- every member's bit.
local function drankToday(key, member)
    local name = "hh_font_" .. key .. "_day"
    if evt.GetGlobalVar(name, -1) ~= today() then
        evt.SetGlobalVar(name, today())
        evt.ForPlayer(Players.All)
        ClearPlayerBit(PlayerBit(PLAYER_BITS[key]))
    end
    evt.ForPlayer(member)
    return IsPlayerBitSet(PlayerBit(PLAYER_BITS[key]))
end

local function drankOnce(key, member)
    evt.ForPlayer(member)
    return IsPlayerBitSet(PlayerBit(PLAYER_BITS[key]))
end

local function markDrank(key, member)
    evt.ForPlayer(member)
    SetPlayerBit(PlayerBit(PLAYER_BITS[key]))
end

local RANDOM_STATS = {
    {BaseMight, "Might"}, {BaseIntellect, "Intellect"}, {BasePersonality, "Personality"},
    {BaseEndurance, "Endurance"}, {BaseAccuracy, "Accuracy"}, {BaseSpeed, "Speed"}, {BaseLuck, "Luck"},
}

-- Each font: its known decoration row, its limit (party_daily, member_daily or member_once) and what it does to the
-- drinker (member index) or the party. A drink returns the line to show.
Hesper.FONTS = {
    ember_font = {known = "hh_font_ember", limit = "party_daily", drink = function()
        evt.ForPlayer(Players.All)
        AddValue(CurrentHealth, 1000000)
        AddValue(CurrentSpellPoints, 1000000)
        SubtractValue(Weak, 0)
        return tr("The ember-warm ichor closes every wound. (The party is healed and rested of weakness.)")
    end},
    fury = {known = "hh_well_fury", limit = "member_daily", drink = function(member)
        evt.ForPlayer(member)
        for _, stat in ipairs({"Might", "Speed", "Accuracy"}) do
            evt.AddStatUntilRest(stat, 40)
        end
        for _, stat in ipairs({"Intellect", "Personality"}) do
            evt.AddStatUntilRest(stat, -40)
        end
        return tr("Rage floods in. +40 Might, Speed and Accuracy, -40 Intellect and Personality until you rest.")
    end},
    brood = {known = "hh_well_brood", limit = "member_once", drink = function(member)
        evt.ForPlayer(member)
        AddValue(BaseEndurance, 5)
        SetValue(DiseasedGreen, 0)
        return tr("The brood's vigour takes root, and so does its sickness. +5 Endurance (permanent); diseased.")
    end},
    hive_mind = {known = "hh_font_hive_mind", limit = "member_once", drink = function(member)
        evt.ForPlayer(member)
        AddValue(SkillPoints, 40)
        AddValue(Age, 5)
        return tr("A thousand dead minds whisper what they knew. +40 skill points; you are five years older.")
    end},
    furnace = {known = "hh_well_furnace", limit = "member_once", drink = function(member)
        local burn = currentHealth(member) // 2
        evt.ForPlayer(member)
        AddValue(FireResistance, 20)
        if burn > 0 then
            SubtractValue(CurrentHealth, burn)
        end
        return tr("It burns all the way down. +20 fire resistance (permanent); half your life burns away.")
    end},
    ember_skin = {known = "hh_font_ember_skin", limit = "party_daily", drink = function()
        -- The party buff LavaWalk (DECISIONS H-59, lane KI): lava does not burn the party for 30 minutes.
        evt.ApplyPartyBuff("LavaWalk", 30 * 60)
        return tr("Heat sinks into your skin and stays. The party can walk on lava for half an hour.")
    end},
    queen = {known = "hh_well_queen", limit = "member_once", drink = function(member)
        evt.ForPlayer(member)
        if evt.RandomBetween(1, 3) == 3 then
            SetValue(Insane, 0)
            return tr("The Queen's voice fills your skull and will not leave. Insane.")
        end
        local stat = RANDOM_STATS[evt.RandomBetween(1, #RANDOM_STATS)]
        AddValue(stat[1], 10)
        return tr("Royal ichor. +10 {stat} (permanent).", {stat = tr(stat[2])})
    end},
    black_pool = {known = "hh_pool_black", limit = "party_daily", drink = function(_, broodSlot, broodGroup)
        -- Hive Sight: Wizard Eye and Detect Life for two hours (an event cast lasts its skill in hours).
        evt.CastSpell(12, 2, 4, 0, 0, 0, 0, 0, 0)
        evt.CastSpell(45, 2, 4, 0, 0, 0, 0, 0, 0)
        local x, y, z = evt.GetPartyPosition()
        local count = evt.RandomBetween(6, 8)
        local angle = evt.RandomBetween(0, 359) * math.pi / 180
        evt.SummonMonsters(broodSlot or 1, evt.RandomBetween(1, 3), count,
            x + math.floor(700 * math.cos(angle)), y + math.floor(700 * math.sin(angle)), z + 32, broodGroup or 0, 0)
        return tr("You see every creature of the hive, and the hive sees you. The brood is coming.")
    end},
}

-- The Hall of Sins' Brood Court fount (D05, lane KD2): an Ember Font of its own, so drinking at one does not use up
-- the other's day.
Hesper.FONTS.hall_fount = {known = "hh_font_ember", limit = "party_daily", drink = Hesper.FONTS.ember_font.drink}

-- limitKey (lane V-W): the name of the party's daily limit when one font kind stands in several places (each
-- dungeon's Black Ichor Pool keeps its own day); the font's key by default.
function Hesper.drinkFont(key, cog, broodSlot, broodGroup, limitKey)
    local font = Hesper.FONTS[key]
    if font == nil then
        evt.StatusText(tr("Unknown Hesper font: {key}", {key = tostring(key)}))
        return false
    end
    if font.available ~= nil then
        local refusal = font.available()
        if refusal ~= nil then
            Hesper.say(refusal)
            return false
        end
    end
    limitKey = limitKey or key
    local member = activeMember()
    if font.limit == "party_daily" and usedToday(limitKey) then
        Hesper.say(tr("The ichor has gone still. Come back tomorrow."))
        return false
    elseif font.limit == "member_daily" and drankToday(key, member) then
        Hesper.say(tr("You have drunk here today already."))
        return false
    elseif font.limit == "member_once" and drankOnce(key, member) then
        Hesper.say(tr("The ichor will not take you a second time."))
        return false
    end
    local line = font.drink(member, broodSlot, broodGroup)
    if font.limit == "party_daily" then
        markUsedToday(limitKey)
    else
        markDrank(key, member)
    end
    -- A map-2 well without its own "known" decoration yet (lane V-P) keeps its picture.
    if cog ~= nil and cog ~= 0 and font.known ~= nil then
        evt.SetSprite(cog, 1, font.known)
    end
    evt.ForPlayer(Players.Current)
    Hesper.say(line)
    return true
end

local CASK_STATS = {
    might = BaseMight, intellect = BaseIntellect, personality = BasePersonality, endurance = BaseEndurance,
    accuracy = BaseAccuracy, speed = BaseSpeed, luck = BaseLuck,
}

local function caskVar(cog)
    return "hh_cask_" .. tostring(cog)
end

-- A refill resets map variables, so a cask fills again as MM6's barrels do under Standard. MAW keeps used barrels
-- empty through a refill (MonsterRules::keepsUsedBarrelsThroughRefill), so under MAW the drunk state is also kept in
-- a saved global variable named after the map (DECISIONS H-93).
local function caskGlobalVar(cog)
    return "hh_cask_" .. evt.GetCurrentMapName() .. "_" .. tostring(cog)
end

local function keepsCasksDry()
    return evt.RulesetInfo().id == "maw"
end

function Hesper.caskDrunk(cog)
    return evt.GetMapVar(caskVar(cog), 0) ~= 0 or (keepsCasksDry() and evt.GetGlobalVar(caskGlobalVar(cog), 0) ~= 0)
end

function Hesper.drinkCask(stat, cog)
    local variable = CASK_STATS[stat]
    if variable == nil then
        evt.StatusText(tr("Unknown cask stat: {stat}", {stat = tostring(stat)}))
        return false
    end
    if Hesper.caskDrunk(cog) then
        -- Under MAW a refilled map shows the cask full until it is tried: it shows its dry picture from then on.
        evt.SetMapVar(caskVar(cog), 1)
        evt.SetSprite(cog, 1, "hh_ichor_cask")
        Hesper.say(tr("The cask is dry."))
        return false
    end
    evt.ForPlayer(activeMember())
    AddValue(variable, 4)
    evt.ForPlayer(Players.Current)
    evt.SetMapVar(caskVar(cog), 1)
    if keepsCasksDry() then
        evt.SetGlobalVar(caskGlobalVar(cog), 1)
    end
    evt.SetSprite(cog, 1, "hh_ichor_cask")
    return true
end

function Hesper.razeTent(cog)
    evt.SetSprite(cog, 1, "hh_brood_tent_burnt")
end

-- Meteor strikes (lane K10; design.py meteors section, DECISIONS H-37, H-43) ---------------------------------------
--
-- Outdoors on the maps listed in Hesper.METEOR_MAPS (by display name): one strike every interval (real seconds,
-- divided by a zone's rate while the party is in it), none in the first `quiet` seconds after the map loads, never
-- in a `forbidden` circle (the arrival mesa, dungeon doors, wells). A strike: a glowing warning and a roar at the
-- point, the rock (missile HHMeteor, model hh_meteor_rock) falling from high above for `warning` seconds, then a
-- fire burst: full damage within `core`, half out to `radius` (monsters: two bursts, HHMeteor and the unseen
-- HHMeteorCore; the party: dealt by Lua at the impact, halved for a member with the Ember Lattice's Master line),
-- resistances apply and the Kreegan are fire-immune; the ground shakes by distance; the crater smokes for ten
-- seconds and one strike in four leaves a star-iron shard. Under MAW the damage takes MAW's Hesper factor
-- (world/source/maw_balance.yml). The clock counts one-second ticks of play in a map variable and stops while
-- turn-based combat runs. A map with a `flag` strikes only while that named map variable is 1 (Cinder Reach:
-- "hh_meteors", off unless a test sets it; DECISIONS H-45).
--   Hesper.meteorStrike(x, y, z)   a strike at that ground point now (map events and tests); returns its damage
--                                  and whether both missiles flew

Hesper.METEOR_MAPS = {
    -- Lane K9: Kreegfall (map 1), meteors on; three times as often over the Strike Field.
    ["Kreegfall"] = {
        interval = {120, 240}, quiet = 60, near = 1500, far = 5000,
        zones = {{name = "The Strike Field", box = {8192, -22528, 23552, -12288}, rate = 3}},
        forbidden = {
            {-23552, -20736, 4600},                       -- Gate Mesa
            {-5120, -5939, 900}, {1536, -9216, 900}, {22400, -6144, 900}, {18432, 16384, 900},
            {384, 7936, 900}, {-18432, 22374, 900}, {9216, 25088, 900},   -- the seven dungeon doors
            {-16896, -12032, 600}, {-1536, -5632, 600}, {21504, 12288, 600}, {6400, 23040, 600},
            {18432, -20480, 600}, {10240, -21504, 600}, {-25344, 10496, 600},   -- wells F1-F7
        },
    },
    -- The old slice-1 map, frozen (H-45): its meteors are off unless the map variable hh_meteors is 1.
    ["Cinder Reach"] = {
        flag = "hh_meteors",
        interval = {120, 240}, quiet = 60, near = 1500, far = 5000,
        zones = {{name = "The Strike Field", box = {6144, -22528, 22528, -7168}, rate = 3}},
        forbidden = {
            {11520, -1280, 4600},                       -- Gate Mesa
            {-10752, 5083, 900}, {-14144, 3376, 900},   -- the Imp Crucible and Kennels doors
            {-16463, 16787, 900}, {1984, 15408, 900},   -- the Derelict's breach and the Hall of Sins
        },
    },
}

local METEOR = {
    -- aim: the burst's point stands this far above the ground point (a missile that reaches the ground first ends
    -- without its burst).
    damage = {250, 500}, radius = 384, core = 192, warning = 3, height = 3000, slant = 600, aim = 48,
    shake = {0.8, 1.2, 1500, 6000}, burn = 10, shard = 4, tick = 1,
}

local function meteorConfig()
    local config = Hesper.METEOR_MAPS[evt.GetCurrentMapName()]
    if config == nil or (config.flag ~= nil and evt.GetMapVar(config.flag, 0) ~= 1) then
        return nil
    end
    -- Lane V-W (H-79): no meteors anywhere once Hesper is cleansed.
    if isSet(data().qbits.cleansed) then
        return nil
    end
    return config
end

local function ticks(seconds)
    return math.floor(seconds / METEOR.tick + 0.5)
end

local function meteorInterval(config)
    local px, py = evt.GetPartyPosition()
    local rate = 1
    for _, zone in ipairs(config.zones or {}) do
        local box = zone.box
        if px >= box[1] and px <= box[3] and py >= box[2] and py <= box[4] then
            rate = math.max(rate, zone.rate)
        end
    end
    -- Lane V-W: a map may stretch its interval (Vharakesh: rare under the storm's lightning, rarer after it).
    local stretch = config.stretch ~= nil and config.stretch() or 1
    return ticks(evt.RandomBetween(config.interval[1], config.interval[2]) * stretch / rate)
end

local function forbiddenPoint(config, x, y)
    for _, circle in ipairs(config.forbidden or {}) do
        if (x - circle[1]) ^ 2 + (y - circle[2]) ^ 2 < circle[3] ^ 2 then
            return true
        end
    end
    return false
end

-- Half the strikes land within `near` of the party, the rest out to `far`; nil when no allowed ground was found.
local function meteorPoint(config)
    local px, py = evt.GetPartyPosition()
    local nearStrike = evt.RandomBetween(0, 1) == 0
    for _ = 1, 16 do
        local distance = nearStrike and evt.RandomBetween(0, config.near) or evt.RandomBetween(config.near, config.far)
        local angle = evt.RandomBetween(0, 359) * math.pi / 180
        local x = px + math.floor(distance * math.cos(angle))
        local y = py + math.floor(distance * math.sin(angle))
        local z = evt.FloorHeight(x, y)
        if z ~= nil and not forbiddenPoint(config, x, y) then
            return x, y, z
        end
    end
    return nil
end

local function meteorDamage()
    local damage = evt.RandomBetween(METEOR.damage[1], METEOR.damage[2])
    if evt.RulesetInfo().id == "maw" then
        damage = math.floor(damage * data().maw.meteor_damage_factor + 0.5)
    end
    return damage
end

function Hesper.meteorStrike(x, y, z)
    -- Whole map units (lane V-W): the point is kept in map variables, and floor heights carry fractions.
    x, y, z = math.floor(x + 0.5), math.floor(y + 0.5), math.floor(z + 0.5)
    local damage = meteorDamage()
    local angle = evt.RandomBetween(0, 359) * math.pi / 180
    local fromX = x + math.floor(METEOR.slant * math.cos(angle))
    local fromY = y + math.floor(METEOR.slant * math.sin(angle))
    local fromZ = z + METEOR.height
    evt.SpawnWorldEffect("openyamm:fx/ember_impact", x, y, z, 2.5)
    evt.PlaySoundName("Meteor Shower 1", x, y, z)
    local toZ = z + METEOR.aim
    -- The rock is the look and hurts no one: an event missile's burst ignores resistances, so the impact below burns
    -- each monster by its own fire resistance (the Kreegan none, H-37) and the party in Lua (DamagePlayer: no
    -- resistance in Standard; MAW's trap damage reads the sheet's fire resistance, the Ember Lattice's share
    -- included). Lane V-W, 2026-11-25; lane KI2 dropped the Lattice's halving with its Master line (H-91).
    local fired = evt.FireMissile("HHMeteor", fromX, fromY, fromZ, x, y, toZ, 0, "Fire", 0, METEOR.warning, false)
    evt.SetMapVar("hh_mt_damage", damage)
    local clock = evt.GetMapVar("hh_mt_clock", 0)
    evt.SetMapVar("hh_mt_hit", clock + ticks(METEOR.warning))
    evt.SetMapVar("hh_mt_x", x)
    evt.SetMapVar("hh_mt_y", y)
    evt.SetMapVar("hh_mt_z", z)
    return damage, fired
end

-- The party's burn: full damage within the core, half out to the radius; fire resistance applies (DamagePlayer).
local function meteorBurnParty(x, y, z)
    local px, py, pz = evt.GetPartyPosition()
    local distance = math.sqrt((px - x) ^ 2 + (py - y) ^ 2)
    if distance > METEOR.radius or math.abs(pz - z) > METEOR.radius then
        return
    end
    local damage = evt.GetMapVar("hh_mt_damage", 0)
    if distance > METEOR.core then
        damage = damage // 2
    end
    for member = 0, evt.GetPartyMemberCount() - 1 do
        evt.DamagePlayer(member, 0, damage)
    end
end

-- Each living monster within the radius takes its share (full in the core, half beyond), weighed by its fire
-- resistance (HesperData.fire_resist, -1 immune: nothing), through a narrow unseen burst on its own body.
local function meteorBurnMonsters(x, y, z)
    local damage = evt.GetMapVar("hh_mt_damage", 0)
    local resists = data().fire_resist
    local index = 0
    while true do
        local id = evt.GetMapActorMonsterId(index)
        if id == nil then
            return
        end
        local resist = resists[id] or 0
        if resist >= 0 and not evt.IsMapActorDead(index) then
            local ax, ay, az = evt.GetMapActorPosition(index)
            local distance = ax ~= nil and math.sqrt((ax - x) ^ 2 + (ay - y) ^ 2) or METEOR.radius + 1
            if distance <= METEOR.radius and math.abs(az - z) <= METEOR.radius then
                local share = distance > METEOR.core and damage // 2 or damage
                share = math.max(1, share * 30 // (30 + resist))
                evt.FireMissile("HHMeteorCore", ax, ay, az + 200, ax, ay, az + 48, share, "Fire", 24, 0.1, false)
            end
        end
        index = index + 1
    end
end

local function meteorImpact()
    local x, y, z = evt.GetMapVar("hh_mt_x", 0), evt.GetMapVar("hh_mt_y", 0), evt.GetMapVar("hh_mt_z", 0)
    meteorBurnParty(x, y, z)
    meteorBurnMonsters(x, y, z)
    local shake = METEOR.shake
    evt.CameraShake(shake[1], shake[2], x, y, z, shake[3], shake[4])
    evt.SpawnWorldEffect("mm9:column_of_fire", x, y, z, 1.5)
    evt.SetMapVar("hh_mt_burn", evt.GetMapVar("hh_mt_clock", 0) + ticks(METEOR.burn))
    if evt.RandomBetween(1, METEOR.shard) == 1 then
        evt.SummonItem(data().items.star_iron_shard, x, y, z + 16, 0, 1, true)
    end
end

local function meteorsOnLoad()
    local config = Hesper.METEOR_MAPS[evt.GetCurrentMapName()]
    if config == nil then
        return
    end
    evt.SetMapVar("hh_mt_clock", 0)
    evt.SetMapVar("hh_mt_hit", 0)
    evt.SetMapVar("hh_mt_burn", 0)
    evt.SetMapVar("hh_mt_next", ticks(config.quiet) + meteorInterval(config))
end

local function meteorTick()
    -- Quiet maps (none listed, or the flag off and nothing falling or burning) cost one table lookup.
    local config = meteorConfig()
    if config == nil and evt.GetMapVar("hh_mt_hit", 0) == 0 and evt.GetMapVar("hh_mt_burn", 0) == 0
        and not (Hesper.map2Active ~= nil and Hesper.map2Active()) then
        return
    end
    if evt.IsTurnBased() then
        return
    end
    local clock = evt.GetMapVar("hh_mt_clock", 0) + 1
    evt.SetMapVar("hh_mt_clock", clock)
    local hit = evt.GetMapVar("hh_mt_hit", 0)
    if hit > 0 and clock >= hit then
        evt.SetMapVar("hh_mt_hit", 0)
        meteorImpact()
    end
    local burn = evt.GetMapVar("hh_mt_burn", 0)
    if clock >= burn then
        evt.SetMapVar("hh_mt_burn", 0)
    elseif clock % 2 == 0 then
        evt.SpawnWorldEffect("mm9:blacksmoke", evt.GetMapVar("hh_mt_x", 0), evt.GetMapVar("hh_mt_y", 0),
            evt.GetMapVar("hh_mt_z", 0), 1.5)
    end
    -- Lane V-W: map 2's own clocks (lightning, geysers, gate surges, the Forgemaster's columns) share this tick.
    if Hesper.map2Tick ~= nil then
        Hesper.map2Tick(clock)
    end
    if config == nil or clock < evt.GetMapVar("hh_mt_next", 0) then
        return
    end
    evt.SetMapVar("hh_mt_next", clock + meteorInterval(config))
    local x, y, z = meteorPoint(config)
    if x ~= nil then
        Hesper.meteorStrike(x, y, z)
    end
end

Hesper.meteorsOnLoad = meteorsOnLoad
Hesper.meteorTick = meteorTick

-- The Sin-Harvester's grafts (D05, DECISIONS H-56; lane K10) -------------------------------------------------------
--
-- His behaviour (world/behaviors/sin_harvester.lua) runs map event 64121 at two thirds of his health and 64122 at one
-- third; each calls Hesper.harvesterGraft(stage): the graft model goes onto his socket (saved with the map), a flash
-- and a line, the named map variable hh_harvester_graft = stage, then D05's map hook harvester_graft (the map's
-- cradles release their adds there; hh_hook_harvester_graft = stage; hesper_crown.lua "Map hooks").
--   Hesper.harvesterGraft(stage[, actorIndex])   also callable by D05 (tests, a cradle script)

Hesper.HARVESTER_GRAFTS = {
    {model = "worlds/hesper/models/hh_harvester_graft1.glb", node = "Socket_Graft1",
     line = "The cradles hum. A grafted limb tears free of the first and sews itself into the Sin-Harvester."},
    {model = "worlds/hesper/models/hh_harvester_graft2.glb", node = "Socket_Graft2",
     line = "The second graft takes. The Sin-Harvester moves faster now."},
}

local function harvesterIndex()
    local monster = data().bosses.sin_harvester
    if monster == nil then
        return nil
    end
    local index = 0
    while true do
        local id = evt.GetMapActorMonsterId(index)
        if id == nil then
            return nil
        end
        if id == monster and not evt.IsMapActorDead(index) then
            return index
        end
        index = index + 1
    end
end

function Hesper.harvesterGraft(stage, actorIndex)
    local graft = Hesper.HARVESTER_GRAFTS[stage]
    actorIndex = actorIndex or harvesterIndex()
    if graft == nil or actorIndex == nil or evt.GetMapVar("hh_harvester_graft", 0) >= stage then
        return false
    end
    evt.AttachActorItem(actorIndex, graft.model, graft.node)
    local x, y, z = evt.GetMapActorPosition(actorIndex)
    if x ~= nil then
        evt.SpawnWorldEffect("openyamm:fx/arcane_pulse", x, y, z + 150, 2)
    end
    evt.SetMapVar("hh_harvester_graft", stage)
    Hesper.say(tr(graft.line))
    Hesper.callMapHook("harvester_graft", stage)
    return true
end

-- Implants (lane KI, devdocs/hesper/IMPLANTS_SPEC.md 5; DECISIONS H-91: no masteries, no teacher) ------------------
--   Hesper.archiveTerminal()   the Archive of the Eaten's Implant Lectern: every member without Implants learns it
--                              (level 1, which opens all six sockets); the first use also hands out the four Archive
--                              implants. Returns how many learned it.
--   Hesper.lanternImplants()   the Lantern's Implants topic for the active character: how the grafts grow (with the
--                              skill, up to level 50, and with kills). Teaches nothing. Returns the line it showed.
Hesper.ARCHIVE_IMPLANTS = {"neural_loom", "berserkers_seed", "kreegan_heart", "mana_gland"}

function Hesper.archiveTerminal()
    local taught = 0
    for member = 0, evt.GetPartyMemberCount() - 1 do
        if evt.GetPlayerSkill(member, "Implants") == 0 then
            evt.SetPlayerSkill(member, "Implants", 1, 1)
            taught = taught + 1
        end
    end
    if evt.GetGlobalVar("hh_archive_open", 0) == 0 then
        evt.SetGlobalVar("hh_archive_open", 1)
        for _, key in ipairs(Hesper.ARCHIVE_IMPLANTS) do
            evt.GiveItem(data().items[key], {identified = true})
        end
        local narration = tr("The lectern wakes. Ancient grafts slide out of the cradles, and the knowledge of fitting "
            .. "them burns into your minds. (Implants learned.)")
        Hesper.say(narration)
        -- Lane VO: the Lantern after the narration has been read (the status bar's 12 characters a second).
        Hesper.lantern("lectern", math.min(#narration / 12, 12) + 0.3)
    elseif taught > 0 then
        Hesper.say(tr("The lectern teaches the newcomers what it taught you. (Implants learned.)"))
    else
        Hesper.say(tr("The lectern has nothing more to teach."))
    end
    return taught
end

function Hesper.lanternImplants()
    local member = activeMember()
    local level = evt.GetPlayerSkill(member, "Implants")
    local line
    if level == 0 then
        line = tr("You carry no grafts I can read. The Archive of the Eaten keeps that knowledge.")
    else
        line = tr("No one teaches grafts. They grow with your skill, up to level 50, and with the blood they see: "
            .. "after enough kills each one evolves. (Implants {level}.)", {level = level})
    end
    Hesper.say(line)
    return line
end

-- Bile Bloats and the Gullet Maw's ganglia (lane K10 from lane K7b; DECISIONS H-63 to H-66) -------------------------
--
-- A dying Bile Bloat (world/behaviors/bile_bloat.lua) shows the toxic cloud and, with the party within 384, runs map
-- event 64131-64134 (A, B, C, The Swollen): Hesper.bloatBurst(tier) deals Body damage to every member (resistances
-- apply; MAW takes the meteors' factor, H-43). Each ganglion's death (the kill hook above) makes the Gullet Maw
-- swallow (its `swallow` script clip), shakes the ground at the Maw and says a line; the Maw's Ward shield stays up
-- while any ganglion lives (the rows' all-or-nothing shield link, H-64). The named map variable hh_ganglia_cut counts
-- the dead ganglia.

-- Body damage of a burst: about one of the Bloat's hits (its damage curve at L55/65/75; The Swollen more).
Hesper.BLOAT_BURST = {{30, 45}, {36, 54}, {42, 62}, {60, 90}}

function Hesper.bloatBurst(tier)
    local range = Hesper.BLOAT_BURST[tier] or Hesper.BLOAT_BURST[1]
    local damage = evt.RandomBetween(range[1], range[2])
    if evt.RulesetInfo().id == "maw" then
        damage = math.floor(damage * data().maw.meteor_damage_factor + 0.5)
    end
    evt.DamagePlayer(Players.All, 8, damage)
    Hesper.say(tr("The Bile Bloat bursts. Choking bile splashes over you!"))
    return damage
end

local function livingActor(monster)
    local index = 0
    while true do
        local id = evt.GetMapActorMonsterId(index)
        if id == nil then
            return nil
        end
        if id == monster and not evt.IsMapActorDead(index) then
            return index
        end
        index = index + 1
    end
end

-- The kill hook runs in the map's and the global program, so the count is of dead ganglia, not of calls.
local function deadActors(monster)
    local count, index = 0, 0
    while true do
        local id = evt.GetMapActorMonsterId(index)
        if id == nil then
            return count
        end
        if id == monster and evt.IsMapActorDead(index) then
            count = count + 1
        end
        index = index + 1
    end
end

function Hesper.ganglionCut()
    local cut = deadActors(data().ganglion)
    if cut <= evt.GetMapVar("hh_ganglia_cut", 0) then
        return cut
    end
    evt.SetMapVar("hh_ganglia_cut", cut)
    local maw = livingActor(data().bosses.gullet_maw)
    if maw == nil then
        return cut
    end
    evt.PlayActorClip(maw, "swallow")
    local x, y, z = evt.GetMapActorPosition(maw)
    if x ~= nil then
        evt.CameraShake(0.6, 1.5, x, y, z, 1500, 5000)
    end
    if cut >= 4 then
        Hesper.say(tr("The last ganglion dies. The Gullet Maw's ward gutters out."))
    else
        Hesper.say(tr("A ganglion bursts. The Gullet convulses and swallows ({count} of 4 cut).", {count = tostring(cut)}))
    end
    return cut
end
