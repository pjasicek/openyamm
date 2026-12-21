-- The Revenant in the ossuary of the House of the Blood Moon (studio/house/objects.yml, monster:revenant, group 62,
-- named Abbot Corvin by tables/placed_monster_names.yml). When the party destroys it, the journal records it (QBit
-- revenant_destroyed, mod.yml aliases; its line in tables/quests.yml), the ghouls' howl sounds and a status line says
-- so in the player's language (tr: languages/<language>/text/mod.po).
-- Bound to bloodmoon.blv in mod.yml `scripts:`, so it runs only there.
-- The bell calls one last guard into the well on the first visit. A reload must not call another.
local Bell = 5101
RegisterMapTimerEvent(Bell, 60, function()
    evt.StopTimer(Bell)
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
    if mod.get("bell_guard", 0) == 0 and not evt.HasQuestBit(mod.qbit("revenant_destroyed")) then
        evt.StartTimer(Bell, 1)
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
