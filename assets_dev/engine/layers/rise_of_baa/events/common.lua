-- This file and one map's orders are appended to that map's event program. Only the host runs the hooks.
-- Each post is {monster, x, y, z}. The first garrison post commands the detachment. Slots stay fixed across
-- save/load, even if a map's other population changes with density, the ruleset or the order of its scripts.
local function RiseOfBaa(site)
    local garrisonBit = 123000 + site.map * 2
    local plagueBit = garrisonBit + 1
    local infected = site.infected or {}
    local garrison = site.garrison
    local riseTimer = 61220
    local reinforcementTimer = 61203
    local ritualTimer = 61204

    local function present(bit)
        return IsQBitSet(QBit(bit))
    end

    local function postKey(group, slot)
        return "BaaPost" .. group .. "_" .. slot
    end

    local function actor(group, slot)
        return evt.GetMapVar(postKey(group, slot), -1)
    end

    local function alive(group, slot)
        local index = actor(group, slot)
        return index >= 0 and not evt.IsMapActorDead(index)
    end

    -- Each objective pays once. Keep the original purse on a fresh continent and let it follow MAW's
    -- banked levels, resets and Beyond Madness progression, up to three times the local rate.
    local function bounty()
        local rules = evt.RulesetInfo()
        if rules.id ~= "maw" then
            return site.reward
        end
        local bonus = math.min(200, math.max(0, rules.bolsterLevel))
        return 25 * math.floor(site.reward * (100 + bonus) / 2500 + 0.5)
    end

    local function place(group, posts, offset)
        -- MAW sizes even a sick civilian as a combatant. Give a fresh party a cheaper first target.
        local hpScale = 1
        if group == plagueBit and site.mawInfectedHealth and evt.RulesetInfo().id == "maw" then
            hpScale = site.mawInfectedHealth
        end
        for i, post in ipairs(posts) do
            local _, indices = evt.SummonMonstersById{
                monster = post[1], x = post[2], y = post[3], z = post[4], radius = 0,
                -- Posted guards use normal awareness. Only the responding wave already knows where the party is.
                hpScale = hpScale, group = group, transient = true, hostile = offset > 0,
                patrol = post.patrol, loot = group ~= plagueBit,
            }
            local index = assert(indices[1], "Could not place Baa post for monster " .. post[1])
            evt.SetMapVar(postKey(group, offset + i), index)
            if post.behavior then
                assert(evt.SetActorBehavior(index, post.behavior), "Unknown Baa behavior " .. post.behavior)
            end
        end
    end

    -- The journal pin points to the commander, then to the first surviving member of the detail. Only
    -- these actors count, never unrelated encounters, later summons, civilians or a monster of the same kind.
    local function mark(group, count)
        for i = 1, count do
            if alive(group, i) then
                local x, y = evt.GetMapActorPosition(actor(group, i))
                local text = group == plagueBit and tr("Infected townsfolk") or tr("Baa occupation force")
                evt.SetMapNote(group, x, y, text)
                return true
            end
        end
        evt.RemoveMapNote(group)
        return false
    end

    -- One additional soldier per four townspeople at normal density. Spread them across the settlement,
    -- leaving space at the party's arrival and skipping blocked spots. Empty districts guard their posts.
    local function deployMilitia()
        local anchors = evt.GetMapPeasants()
        if #anchors == 0 then
            for i = 2, #garrison do
                anchors[#anchors + 1] = actor(garrisonBit, i)
            end
        end
        local wanted = math.floor(#anchors * evt.RulesetInfo().encounterDensity / 4 + 0.5)
        local placed = 0
        for i, index in ipairs(anchors) do
            if placed < math.ceil(i * wanted / #anchors) and not evt.IsMapActorWithinPartyDistance(index, 3000) then
                local _, indices = evt.SummonMonstersById{
                    monster = site.militia, nearActor = index, group = garrisonBit, transient = true, hostile = false,
                }
                if indices[1] then
                    placed = placed + 1
                    evt.SetMapVar(postKey(garrisonBit, #garrison + placed), indices[1])
                end
            end
        end
        evt.SetMapVar("BaaMilitia", placed)
    end

    local function postedCount()
        return #garrison + evt.GetMapVar("BaaMilitia", 0)
    end

    local function orderGuards(occupied)
        if site.guards and not alive(garrisonBit, 1) then
            for _, group in ipairs(site.guards) do
                evt.SetGuardEnemyGroup(group, occupied and garrisonBit or 0)
            end
        end
    end

    local function reinforcements()
        if evt.GetMapVar("BaaReserves", 0) == 0 and site.reserves then
            evt.SetMapVar("BaaReserves", #site.reserves)
            place(garrisonBit, site.reserves, postedCount())
            orderGuards(true)
            evt.StatusText(site.alarm, 5)
            evt.StopTimer(reinforcementTimer)
        end
    end

    local function checkGarrison(refreshGuards)
        if present(garrisonBit) then
            return
        end
        local count = postedCount() + evt.GetMapVar("BaaReserves", 0)
        local occupied = mark(garrisonBit, count)
        if refreshGuards or not occupied then
            orderGuards(occupied)
        end
        if occupied then
            return
        end
        if site.assault and evt.GetMapVar("BaaReserves", 0) == 0 then
            -- The kill hook still holds the dying actor. Let the next wave enter on a later frame.
            evt.StartTimer(reinforcementTimer, 30)
            return
        end
        SetQBit(QBit(garrisonBit))
        AddValue(Gold, bounty())
        evt.StatusText(site.victory or "The occupation force has fallen. You collect the garrison’s gold.", 5)
    end

    local function checkPlague()
        if #infected == 0 or present(plagueBit) or mark(plagueBit, #infected) then
            return
        end
        SetQBit(QBit(plagueBit))
        AddValue(Gold, bounty())
        evt.PlayVoiceLine(tr("The plague doctor hands you a purse. “The fever has broken here. Watch the dead!”"),
                          "", 5)
    end

    -- One saved timer per patient. A second death in the same attack must not restart the first one's timer.
    -- The game clock runs at thirty game seconds per second of play. A dead actor cannot run its own timer.
    local function raise(slot)
        local key = "BaaRisen" .. slot
        local index = actor(plagueBit, slot)
        if index < 0 or not evt.IsMapActorDead(index) or evt.GetMapVar(key, 0) ~= 0 then
            return false
        end
        local x, y, z = evt.GetMapActorPosition(index)
        local _, raised = evt.SummonMonstersById{
            monster = site.undead, x = x, y = y, z = z, radius = 0, loot = false, transient = true,
        }
        if raised[1] then
            evt.SetMapVar(key, 1)
            evt.SetActorBehavior(raised[1], "baa/risen")
            return true
        end
        return false
    end

    for slot = 1, #infected do
        local timer = riseTimer + slot
        RegisterMapTimerEvent(timer, 60, function()
            evt.StopTimer(timer)
            raise(slot)
        end, "The dead rise")
    end

    if site.shepherd then
        RegisterEvent(61205, "The Shepherd calls the fallen", function()
            local raised = 0
            for slot = 1, #infected do
                if raise(slot) then
                    raised = raised + 1
                    if raised == 2 then
                        break
                    end
                end
            end
        end)
    end

    -- Two attendants sustain a projectile ward. The Inquisitor's priests also heal him every six seconds.
    local function checkWard(heal)
        if not site.ward or not alive(garrisonBit, 1) then
            return
        end
        local chief = actor(garrisonBit, 1)
        if not alive(garrisonBit, 2) and not alive(garrisonBit, 3) then
            evt.TriggerActor(chief, "break")
            evt.StopTimer(ritualTimer)
        elseif heal then
            local hp, maximum = evt.GetMapActorHp(chief)
            if hp < maximum then
                evt.SetMapActorHp(chief, math.min(maximum, hp + math.ceil(maximum / 12)))
            end
        end
    end

    if site.ward == "priests" then
        RegisterMapTimerEvent(ritualTimer, 180, function()
            if not alive(garrisonBit, 1) then
                evt.StopTimer(ritualTimer)
            else
                checkWard(true)
            end
        end, "The priests tend the Inquisitor")
    elseif site.ritual then
        RegisterMapTimerEvent(ritualTimer, 180, function()
            if not alive(garrisonBit, 1) then
                evt.StopTimer(ritualTimer)
                return
            end
            -- Each soul can return once. Killing the celebrant interrupts the rite immediately.
            for slot = 2, #garrison do
                local key = "BaaRecalled" .. slot
                if not alive(garrisonBit, slot) and evt.GetMapVar(key, 0) == 0 then
                    if evt.ReviveMapActor(actor(garrisonBit, slot)) then
                        evt.SetMapVar(key, 1)
                        evt.StatusText("The ritualist calls a fallen worshipper back to life!", 4)
                        break
                    end
                end
            end
        end, "The temple rite")
    end

    if site.assault then
        RegisterMapTimerEvent(reinforcementTimer, 30, function()
            evt.StopTimer(reinforcementTimer)
            if evt.GetMapVar("BaaDeployed", 0) ~= 0 and not present(garrisonBit)
                and evt.GetMapVar("BaaReserves", 0) == 0 and not mark(garrisonBit, #garrison) then
                reinforcements()
                mark(garrisonBit, #garrison + #site.reserves)
            end
        end, "The second assault")
    elseif site.reserves then
        RegisterMapTimerEvent(reinforcementTimer, 30, function()
            if not alive(garrisonBit, 1) or evt.GetMapVar("BaaReserves", 0) > 0 then
                evt.StopTimer(reinforcementTimer)
            elseif evt.GetMapVar("BaaAlarm", 0) ~= 0 then
                reinforcements()
            elseif evt.IsMapActorWithinPartyDistance(actor(garrisonBit, 1), site.range) then
                evt.SetMapVar("BaaAlarm", 1)
                evt.StatusText(site.warning, 4)
                evt.StartTimer(reinforcementTimer, 120)
            end
        end, "The cult signals for help")
    end

    RegisterMonsterKilledHook(61202, "The occupation and the plague", function(context)
        if evt.GetMapVar("BaaDeployed", 0) == 0 then
            return
        end
        for slot = 1, #infected do
            if actor(plagueBit, slot) == context.actorIndex then
                if evt.RandomBetween(1, 100) <= 30 then
                    evt.StartTimer(riseTimer + slot, 60)
                end
                checkPlague()
                return
            end
        end
        for slot = 1, postedCount() + evt.GetMapVar("BaaReserves", 0) do
            if actor(garrisonBit, slot) == context.actorIndex then
                checkWard(false)
                checkGarrison(slot == 1)
                return
            end
        end
    end)

    RegisterMapOnLoadEvent(61201, "Rise of Baa", function()
        -- Deployment needs a live scene. MAW dimension runs have their own population and objectives.
        if evt.GetCurrentMapName() == "" or evt.RulesetInfo().dimensionRun then
            return
        end
        if not present(123000) then
            SetQBit(QBit(123000))
            evt.PlayVoiceLine(tr("A plague doctor steps out of the crowd. “Baa sells the cure to those who kneel.”"),
                              "", 6, 1)
            evt.PlayVoiceLine(tr("“Kill the local commander. Loyal guards nearby will help finish off the garrison.”"),
                              "", 6, 0, true)
            evt.PlayVoiceLine(tr("“Spare the healthy and hunt the infected. Some rise again.”"),
                              "", 6, 0, true)
            evt.PlayVoiceLine(tr("“I marked the first sightings on your map. There’s gold for every district you free.”"),
                              "", 6, 0, true)
        end
        local journalBit = 123500 + site.map
        if not present(journalBit) then
            SetQBit(QBit(journalBit))
        end
        if evt.GetMapVar("BaaDeployed", 0) == 0 then
            if site.assault then
                evt.StopTimer(reinforcementTimer)
            end
            if not present(garrisonBit) then
                place(garrisonBit, garrison, 0)
            end
            if not present(plagueBit) then
                place(plagueBit, infected, 0)
            end
            if site.militia and not present(garrisonBit) then
                deployMilitia()
            end
            for slot = 1, #infected do
                evt.StopTimer(riseTimer + slot)
            end
            evt.SetMapVar("BaaDeployed", 1)
        end
        checkGarrison(true)
        checkPlague()
        checkWard(false)
    end)
end
