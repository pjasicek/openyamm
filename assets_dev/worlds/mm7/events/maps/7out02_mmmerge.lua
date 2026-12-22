-- MMMerge supplement: Harmondale outdoor castle, judge, invasion, and scavenger repairs.

AppendMapEvent(37, function()
    MM7.RemoveJudgeFollowers()
end)

ReplaceMapEvent(301, "Enter Castle Harmondale", function()
    MM7.EnterCastleHarmondaleOutdoor()
end, "Enter Castle Harmondale")

RegisterMapOnLoadEvent(65002, "MMMerge Harmondale judge and invasion state", function()
    MM7.UpdateHarmondaleInvasion()
    MM7.UpdateJudgeGreyDeath()
end)

RegisterMapTimerEvent(65003, 180, function()
    MM7.GiveScavengerAdvertisementIfNear(-13115, 12497, true)
end, "MMMerge Harmondale scavenger advertisement")

-- The dimensional travel pedestal and its orb (../../maps/7out02_dimensional_travel.scene.yml): the four continents'
-- portals.
RegisterEvent(1777, "Dimensional Travel", function()
    evt.OpenDimensionDoor()
end, "Dimensional Travel")

-- A lit signal fire stays lit after the map refills, until the goblins come: its bit stays set, so a click cannot
-- light it again.
RegisterMapOnLoadEvent(65004, "Restore Harmondale signal fires", function()
    if IsQBitSet(QBit(774)) then -- Time for Gobs to appear in area 2(raiding camp)
        return
    end

    local spriteBySignalQBit = {
        [779] = 20, -- South Signal Fire Out02
        [780] = 21, -- North Signal Fire Out02
        [781] = 22, -- West Signal Fire Out02
    }

    for signalQBit, spriteId in pairs(spriteBySignalQBit) do
        if IsQBitSet(QBit(signalQBit)) then
            evt.SetSprite(spriteId, 1, "v77dec24")
        end
    end
end)
