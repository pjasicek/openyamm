-- MMMerge map supplement: Blackshire local outdoor state.

-- MMMerge Scripts/Maps/outb2.lua: this map's own hostile.txt cells (faction numbers, 0 is the party).
SetLocalFactionRelations({
    {196, 0, 0},
})

RegisterMapOnLoadEvent(65024, "MMMerge outb2 town portal and guards", function()
    SetQBit(QBit(310)) -- Blackshire town portal destination discovered.
    evt.SetMonGroupBit(39, MonsterBits.Hostile, false)
    MM6.ApplyDragonTowerState(1184, 61, 42)
end)

table.insert(evt.meta.map.textureNames, "t1swbu")

ReplaceMapEvent(10, "Blackshire Coach and Buggy", function()
    evt.EnterHouse(478)
end, "Blackshire Coach and Buggy")

ReplaceMapEvent(11, "Blackshire Coach and Buggy", function()
    evt.EnterHouse(478)
end, "Blackshire Coach and Buggy")

AppendMapEvent(68, function()
    if not HasEverOwnedItem(2119) then -- Lord Kilburn's Shield
        MM6.EnsureChestItem(1, 2119, 0, 0)
    end
end)

MM6.RegisterDragonTowerTimer(210, -17921, 9724, 2742, 1184)

ReplaceMapEvent(211, "Dragon Tower", function()
    MM6.TryDisableDragonTower(1184, 61, 42)
end)

-- Twillen's chest: the statuettes (7) while his quest runs, the reward (9) once after it, else the empty chest (8).
-- MapVar(4) keeps the reward chest open to the party until the map refills.
ReplaceMapEvent(73, "Chest", function()
    if IsQBitSet(QBit(1245)) then -- Give reward chest
        if not IsAtLeast(MapVar(4), 1) and not IsQBitSet(QBit(1244)) then
            evt.OpenChest(8)
            return
        end

        SetValue(MapVar(4), 1)
        ClearQBit(QBit(1244)) -- Give statuette chest
        evt.OpenChest(9)
        return
    end

    evt.OpenChest(IsQBitSet(QBit(1244)) and 7 or 8)
end, "Chest")

-- The party arrives with its back to the lair's door.
ReplaceMapEvent(91, nil, function()
    evt.MoveToMap(-9600, 22127, 1, 1536, 0, 0, 446, 5, "6d17.blv") -- Lair of the Wolf
end)
