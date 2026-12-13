-- Castle Ironfist
RiseOfBaa{
    guards = {55},
    map = 148, reward = 250,
    militia = 14044,
    undead = 14116,
    range = 1800,
    warning = "A wagon leaks black fluid onto the road. Its escort reaches for a horn.",
    alarm = "The plague shipment’s escort has sprung an ambush!",
    garrison = {
        {14045, 17144, 15356, 2080},  -- Footman of Baa
        {14050, 18884, 15400, 2080},  -- Crossbowman of Baa
        {14030, 17380, 14328, 2080},  -- Devotee of Baa
        {14044, 17132, 19232, 2080, patrol = {{16651, 19713, 2080}, {17132, 19232, 2080}}},
        {14029, 19576, 18948, 2080},  -- Servant of Baa
    },
    reserves = {
        {14044, 15516, 17712, 2080},  -- Recruit of Baa
        {14045, 19460, 16768, 2080},  -- Footman of Baa
    },
    infected = {
        {14213, 20310, 15574, 2080},
        {14220, 16977, 14495, 2080},
        {14227, 19409, 18545, 2080},
        {14210, 17535, 19065, 2080},
        {14205, 18481, 15567, 2080},
    },
}
