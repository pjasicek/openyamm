-- Frozen Highlands town guards (maps/outc1_guards.scene.yml): the archers of White Cap and of the map's towers (MM6's
-- archers as monsters 12001/12002, faction 4001, past hostile.txt and so peaceful toward the party) and the swordsmen
-- of the village by Castle Stone (Nobleman, 196, which hostile.txt sets against the party, as Blackshire's are made
-- peaceful in outb2_mmmerge.lua). As the Magicians' faction of Silver Cove (outd1_mmmerge.lua), both make war on the
-- map's wild archers (BArcher, 159), Magyars (Barbarian, 160) and harpies (BHarpy, 186), which fight back.
SetLocalFactionRelations({
    {196, 0, 0},
    {4001, 159, 2},
    {4001, 160, 2},
    {4001, 186, 2},
    {196, 159, 2},
    {196, 160, 2},
    {196, 186, 2},
    {159, 4001, 1},
    {160, 4001, 1},
    {186, 4001, 1},
    {159, 196, 1},
    {160, 196, 1},
    {186, 196, 1},
})

-- Like the guards of Enroth's other towns, group 55 starts each visit at peace; a party of ill repute turns it
-- hostile again (ReputationRuntime.cpp).
RegisterEvent(65520, "Frozen Highlands guard hostility fixup", function()
    evt.SetMonGroupBit(55, MonsterBits.Hostile, 0)
end)

AppendMapOnLoadEvent(65520)
