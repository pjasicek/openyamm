-- New Sorpigal
RiseOfBaa{
    guards = {55},
    map = 151, reward = 175,
    militia = 14044,
    undead = 14116,
    shepherd = true,
    victory = "The Shepherd’s staff lies broken. New Sorpigal pays your bounty.",
    garrison = {
        {14257, -11276, -5904, 160, behavior = "baa/shepherd"},  -- Plague Shepherd
        {14044, -12992, -5596, 160},  -- Recruit of Baa
        {14029, -11847, -7239, 160},  -- Servant of Baa
        {14044, -13524, -9480, 160, patrol = {{-13043, -8999, 160}, {-13524, -9480, 160}}},
        {14050, -9020, -6728, 160},  -- Crossbowman of Baa
    },
    mawInfectedHealth = 0.6,
    infected = {
        {14204, -8920, -5308, 160},
        {14223, -7068, -7928, 160},
        {14206, -12720, -7188, 160},
        {14216, -5660, -6960, 160},
        {14235, -4636, -9240, 160},
    },
}
