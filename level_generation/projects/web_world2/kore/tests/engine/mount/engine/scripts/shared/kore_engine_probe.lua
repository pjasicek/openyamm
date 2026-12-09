-- Lane E's test of S-5 (a world names shared common scripts in its world.yml `sharedScripts`): run_engine_scenarios.sh
-- gives the MM6 world `sharedScripts: [kore_engine_probe.lua]` in its run mount, and shared_scripts.yml calls this from
-- a lua_event with world_common. Never installed.
function KoreEngineSharedProbe()
    SetQBit(QBit(121062))
end

-- S-3's click tour (tours/s3_choice_click.tour.yml): a box opened for event 64990 (eight rows) or 64991 (five rows)
-- continues here with the clicked row's step, which puts the row's number in the status line.
RegisterEvent(64990, nil, function(step)
    if step ~= nil and step > 0 then
        evt.StatusText("Row " .. step)
    end
end)
RegisterEvent(64991, nil, function(step)
    if step ~= nil and step > 0 then
        evt.StatusText("Way " .. step)
    end
end)

-- lua_event_keeps_choice.yml (lane W's note): event 64992 asks a choice of two; Yes sets QBit 121063.
RegisterEvent(64992, nil, function(step)
    if step == 1 then
        SetQBit(QBit(121063))
        return
    end
    if step == 2 then
        return
    end
    evt.AskChoiceWithAnswerSteps(64992, 9, "Plant it?", {{Answer = "Yes", Step = 1}, {Answer = "No", Step = 2}})
end)

-- w9_outdoor_destructible.yml (W-9): the tavern sign's destroyed (64994) and damaged (64995) events and the road's
-- trigger volume (64996) count their runs in global variables.
local function countRun(name)
    evt.SetGlobalVar(name, evt.GetGlobalVar(name, 0) + 1)
end
RegisterEvent(64994, nil, function() countRun("kr_w9_destroyed") end)
RegisterEvent(64995, nil, function() countRun("kr_w9_damaged") end)
RegisterEvent(64996, nil, function() countRun("kr_w9_volume") end)
