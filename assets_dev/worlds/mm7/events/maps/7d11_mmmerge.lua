-- MMMerge map supplement: The Walls of Mist pillar keys and Lich Jar chest.

-- MapVar(20) counts the pillar keys in place, MapVar(17) to MapVar(19) say which. The generated event set the count
-- to 0 on every load, so a save between two keys kept doors 1 and 2 shut for good; such saves are repaired here.
ReplaceMapEvent(1, nil, function()
    local keysInPlace = 0

    for pillarVar = 17, 19 do
        if IsAtLeast(MapVar(pillarVar), 1) then
            keysInPlace = keysInPlace + 1
        end
    end

    SetValue(MapVar(20), keysInPlace)

    if keysInPlace == 3 then
        evt.SetDoorState(1, DoorAction.Open)
        evt.SetDoorState(2, DoorAction.Open)
    end

    evt.SetMonGroupBit(56, MonsterBits.Hostile, 1)
end)
AppendMapOnLoadEvent(1) -- ReplaceMapEvent drops the event from the on-load list.

-- The generated event also sets decoration variable 23, a leftover the original has no use for.
ReplaceMapEvent(176, "Chest", function()
    evt.OpenChest(0)
    SetQBit(QBit(660)) -- Got Lich Jar from Walls of Mist
end, "Chest")
