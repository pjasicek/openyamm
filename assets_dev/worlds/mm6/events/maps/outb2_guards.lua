-- Blackshire's guards (maps/outb2_guards.scene.yml): the guard Fire Archers (faction 4001, past hostile.txt and so
-- peaceful toward the party) and the Master Swordsmen (Nobleman, 196, made peaceful in outb2_mmmerge.lua) make war on
-- the cave dragons (DragonCave, 169), air elementals (ElemAir, 175) and werewolves (Werewolf, 215) round the town,
-- which fight back. The guards' hostility fixup is outb2_1.lua's.
SetLocalFactionRelations({
    {4001, 169, 2},
    {4001, 175, 2},
    {4001, 215, 2},
    {196, 169, 2},
    {196, 175, 2},
    {196, 215, 2},
    {169, 4001, 1},
    {175, 4001, 1},
    {215, 4001, 1},
    {169, 196, 1},
    {175, 196, 1},
    {215, 196, 1},
})
