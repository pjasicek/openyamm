-- Silver Cove's Arch Druids (monster 12000, worlds/mm6/data_tables/monster_data.txt) guard the town in place of its
-- Magicians. Their faction, 4000 ((12000 - 1) / 3 + 1, past hostile.txt), takes the cells outd1_mmmerge.lua gives the
-- Magicians' faction 211: peaceful toward the party, at war with the wild druids (173) and gargoyles (181) round the
-- town, which fight back.
SetLocalFactionRelations({
    {4000, 0, 0},
    {4000, 173, 2},
    {4000, 181, 2},
    {173, 4000, 1},
    {181, 4000, 1},
})
