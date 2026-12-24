SetMapMetadata({openedChestIds = {[20] = {0}},
    contextActions = {[20] = {kind = "enter_house", source = "opcode", houseId = 2191}}})

RegisterEvent(1, nil, function()
    -- Same room, wrong group. Then the right group one floor too high.
    assert(evt.DamageMonstersInBox(1, 3000, 5600, -256, 4600, 7400, 512, 10) == 0)
    assert(evt.DamageMonstersInBox(0, 3000, 5600, 640, 4600, 7400, 960, 10) == 0)
    assert(evt.DamageMonstersInBox(0, 3000, 5600, -256, 4600, 7400, 512, 10) == 1)
end)

RegisterEvent(2, nil, function()
    assert(evt.DamageMonstersInBox(0, 3000, 5600, -256, 4600, 7400, 512, 40) == 1)
    assert(evt.DamageMonstersInBox(0, 3000, 5600, -256, 4600, 7400, 512, 40) == 0)
    mod.set("pit_done", 1)
end)

-- tests/scenarios/mods/content_behaviors.yml: the wisp's behaviour (models/behaviors.yml) and what drives it.
RegisterEvent(3, nil, function()
    assert(evt.TriggerActor(0, "wake"))
end)

RegisterEvent(4, nil, function()
    mod.set("woken", 1)
end)

RegisterEvent(5, nil, function()
    mod.set("woken", 2)
end)

RegisterEvent(6, nil, function()
    assert(not pcall(evt.SetActorBehavior, 0, "rival/warden"))
    assert(not evt.SetActorBehavior(0, "fc_pit/nobody"))
    assert(evt.SetActorBehavior(0, "fc_pit/sleeper"))
end)

RegisterEvent(7, nil, function()
    mod.set("sleeping", 1)
end)

RegisterEvent(8, nil, function()
    local x, y, z = evt.GetMapActorPosition(0)
    assert(evt.IsMapActorHostile(0))
    assert(evt.SetMapActorPosition(0, x + 64, y, z))
    local movedX, movedY = evt.GetMapActorPosition(0)
    assert(math.abs(movedX - x - 64) < 1 and math.abs(movedY - y) < 1)
    assert(evt.GetMapActorPosition(60000) == nil)
    assert(not evt.SetMapActorPosition(60000, x, y, z))
    assert(not pcall(evt.GetMapActorPosition, -1))
    assert(not pcall(evt.SetMapActorPosition, 0, 0 / 0, y, z))
    assert(type(evt.PartyMemberKnowsSpell(0, 2)) == "boolean")
    local rules = evt.RulesetInfo()
    assert(type(rules.id) == "string" and type(rules.soloRun) == "boolean")
    evt.FaceAnimation(FaceAnimation.ShakeHeadYes)
    evt.QuestCompleteFeedback()
    mod.set("functions", 1)
end)

-- tests/scenarios/mods/content_boss.yml: a map actor's hit points and its return from the dead.
RegisterEvent(10, nil, function()
    local hp, maximum = evt.GetMapActorHp(0)
    assert(hp == maximum and maximum > 1)
    assert(evt.SetMapActorHp(0, 5) and evt.GetMapActorHp(0) == 5)
    assert(evt.SetMapActorHp(0, 0) and evt.GetMapActorHp(0) == 1)
    assert(evt.SetMapActorHp(0, 1000000) and evt.GetMapActorHp(0) == maximum)
    assert(evt.GetMapActorHp(60000) == nil and not evt.SetMapActorHp(60000, 5))
    assert(not pcall(evt.GetMapActorHp, -1) and not pcall(evt.SetMapActorHp, 70000, 5))
    assert(not evt.ReviveMapActor(0) and not evt.ReviveMapActor(60000))
    mod.set("health", 1)
end)

RegisterEvent(11, nil, function()
    assert(evt.GetMapActorHp(0) == 0 and not evt.SetMapActorHp(0, 5))
    assert(evt.ReviveMapActor(0))
    local hp, maximum = evt.GetMapActorHp(0)
    assert(hp == maximum and maximum > 1)
    mod.set("revived", mod.get("revived", 0) + 1)
end)

RegisterEvent(9, nil, function()
    -- The whole pit: only the two summoned wisps lose a point, the invulnerable one nothing.
    assert(evt.DamageMonstersInBox(0, -20000, -20000, -20000, 20000, 20000, 20000, 1) == 2)
    mod.set("hits", mod.get("hits", 0) + 1)
end)
