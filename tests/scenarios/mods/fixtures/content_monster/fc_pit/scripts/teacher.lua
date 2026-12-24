-- tests/scenarios/mods/content_script_calls.yml: a name of an earlier script at the top level, an actor's place in a
-- predicate, a spell taught and the reputation of the place.
RegisterCanShowTopic(Pit.topic, function()
    local x, y, z = evt.GetMapActorPosition(0)
    return x ~= nil and y ~= nil and z ~= nil, tr("Learn beside the wisp")
end)

RegisterGlobalEvent(Pit.topic, "Learn", function()
    mod.set("learned", evt.LearnSpell(0, Pit.spell) and 1 or 0)
    mod.set("again", evt.LearnSpell(0, Pit.spell) and 1 or 0)
    SubtractValue(ReputationInCurrentLocation, 25)
    mod.set("liked", IsAtLeast(ReputationInCurrentLocation, -24) and 0 or 1)
end)
