-- Harmondale
RiseOfBaa{
    guards = {55},
    map = 63, reward = 400,
    militia = 14045,
    undead = 14116,
    range = 2000,
    warning = "A Baa scout signals to the goblins. Stop the soldier before they rally!",
    alarm = "Goblins pour out of the expedition camp!",
    garrison = {
        {14047, -7188, 12256, 0},  -- Soldier of Baa
        {14046, -6791, 13159, 0},  -- Militia of Baa
        {14051, -6240, 9964, 0},  -- Veteran Crossbowman
        {14032, -7172, 11152, 0, patrol = {{-6691, 11633, 0}, {-7172, 11152, 0}}},
        {14045, -5287, 14249, 0},  -- Footman of Baa
    },
    reserves = {
        {14140, -10137, 12551, 0},  -- Brute Goblin
        {14141, -11456, 10964, 0},  -- Raider Goblin
    },
    infected = {
        {14200, -11844, 13504, 119},
        {14216, -9260, 17744, 392},
        {14211, -11460, 14192, 192},
        {14230, -9540, 14608, 288},
        {14219, -6740, 9504, 0},
    },
}
