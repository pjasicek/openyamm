-- The Revenant in the ossuary of the House of the Blood Moon (studio/house/objects.yml, monster:revenant, group 62,
-- named Abbot Corvin by tables/placed_monster_names.yml). When the party destroys it, the journal records it (QBit
-- revenant_destroyed, mod.yml aliases; its line in tables/quests.yml), the ghouls' howl sounds and a status line says
-- so in the player's language (tr: languages/<language>/text/mod.po).
-- Bound to bloodmoon.blv in mod.yml `scripts:`, so it runs only there.
-- The bell calls one last guard into the well on the first visit. A reload must not call another.
local Bell = 5101
-- His place among the map's actors (oymap export, or the scene file), and his script (models/behaviors.yml).
local Corvin = 10
RegisterMapTimerEvent(Bell, 60, function()
    evt.StopTimer(Bell)
    evt.TriggerActor(Corvin, "toll")
    if mod.get("bell_guard", 0) ~= 0 or evt.HasQuestBit(mod.qbit("revenant_destroyed")) then
        return
    end

    local count, guards = evt.SummonMonstersById{
        monster = 20402, x = -256, y = 208, z = -512, radius = 96, hostile = false, loot = false
    }
    if count > 0 then
        evt.SetMonsterBit(guards[1], MonsterBits.Hostile, true)
        mod.set("bell_guard", 1)
    end
end)

RegisterMapOnLoadEvent(5102, nil, function()
    -- Safe on every load: after a save his script goes on where it was.
    evt.SetActorBehavior(Corvin, "bloodmoon_isle/corvin")
    if mod.get("bell_guard", 0) == 0 and not evt.HasQuestBit(mod.qbit("revenant_destroyed")) then
        evt.StartTimer(Bell, 1)
    end
end)

-- Two things Corvin's script asks for (assets/behaviors/corvin.lua, self:runEvent). The player chooses how many ghouls
-- answer him (mod.yml settings). MAW already fills the house with packs, so there one is enough.
RegisterEvent(5103, nil, function()
    local x, y, z = evt.GetMapActorPosition(Corvin)
    local count = mod.setting("guards")
    if evt.RulesetInfo().id == "maw" then
        count = math.min(count, 1)
    end
    if x ~= nil and count > 0 then
        evt.SummonMonstersById{
            monster = mod.ref("monsters", "ghast"), x = x, y = y, z = z, count = count, radius = 160, loot = false
        }
    end
end)

RegisterEvent(5104, nil, function()
    if evt.IsMapActorHostile(Corvin) then
        evt.SetMapActorPosition(Corvin, 320, 192, -512)
    end
end)

mod.on("monster_killed", {group = 62, byParty = true}, function(payload)
    local destroyed = mod.qbit("revenant_destroyed")

    if evt.HasQuestBit(destroyed) then
        return
    end

    evt.SetQuestBit(destroyed)
    -- chest:burial (event 12) is chest 1. Slot 3 follows Vela's three original topics.
    evt.SetChestBit(1, ChestFlag.Trapped, false)
    evt.SetNPCGreeting(7001, 42022)
    evt.SetNPCTopic(7001, 3, 61008)
    evt.ForPlayer(Players.All)
    SetAward(mod.ref("awards", "corvin"))
    evt.PlaySound(38001)
    evt.StatusText(tr("Abbot Corvin falls, and the red light in the ossuary fades."), 4)
end)
