-- MMMerge map supplement: Castle Alamos password plate.
-- MapVar(8) is the answered password (MMMerge's "MapVar6": GrayFace's map vars are OpenYAMM's minus 2); MapVar(6) is
-- the fourth tree's, and reading it once switched the plate off.

ReplaceMapEvent(69, nil, function(continueStep)
    if continueStep == 4 then
        evt.MoveToMap(-3136, 2240, 224, 1024, 0, 0, 0, 0)
        evt.StatusText("Wrong!")
        return
    end

    if continueStep == 23 then
        SetValue(MapVar(8), 1)
        evt.StatusText("Ok!")
        return
    end

    if continueStep ~= nil then
        return
    end

    if IsAtLeast(MapVar(8), 1) then
        return
    end

    evt.SimpleMessage("Restricted area - Keep out.")
    evt.AskQuestion(69, 4, 14, 23, 15, 16, "What's the password?", {"JBARD", "jbard"})
    return nil
end)
