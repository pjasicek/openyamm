-- Free Haven's town guards (maps/outc2_guards.scene.yml): swordsmen of the Nobleman faction (196), which hostile.txt
-- sets against the party, as Blackshire's (outb2_mmmerge.lua) are made peaceful. They make war on the map's archers
-- (BArcher, 159: the Shrine of Accuracy's and Rockham's), which fight back.
SetLocalFactionRelations({
    {196, 0, 0},
    {196, 159, 2},
    {159, 196, 1},
})

-- Like the guards of Enroth's other towns, group 55 starts each visit at peace; a party of ill repute turns it
-- hostile again (ReputationRuntime.cpp).
RegisterEvent(65520, "Free Haven guard hostility fixup", function()
    evt.SetMonGroupBit(55, MonsterBits.Hostile, 0)
end)

AppendMapOnLoadEvent(65520)
