-- The Seven-Crowned (Kore, lane W, wave 3; baseline/combat/bosses.md "The Seven-Crowned"): D09's hydra. Five living heads,
-- one a fifth of its health. When one falls the map counts the fire that lands on it for 10 s (event hydra_head, the
-- map's damage hook; braziers, spells, burning weapons): 150 fire seals the stump ("sealed"), else the head grows back
-- and it regains 20 % of its health, then 10 % (event hydra_stump, kore_lastleaf.lua Kore.hydraStump: "regrow"); a
-- head regrows twice at most. It attacks faster the more heads it has (0.6 + 0.08 a head). Heads that fall while a
-- stump's clock runs wait their turn. Bound to its well by the row's `S` (it swims).
local HEADS, CLOCK = 5, 10
local HEAD_EVENT, STUMP_EVENT = 64238, 64239    -- directives.yml events hydra_head, hydra_stump

local function pace(self, s)
    self:setSpeed(0.6 + 0.08 * (s.heads or HEADS))
end

-- Heads by health: 5 above 80 %, 4 above 60 %, and so on; only falls count here (a regrowth is the map's word).
local function check(self, s)
    s.heads = s.heads or HEADS
    local alive = math.ceil(self:hpFraction() * HEADS - 0.0001)
    while alive < s.heads do
        s.heads = s.heads - 1
        s.queue = (s.queue or 0) + 1
    end
    if (s.queue or 0) > 0 and not self:hasTimer("stump") then
        s.queue = s.queue - 1
        self:runEvent(HEAD_EVENT)
        self:startTimer("stump", CLOCK)
    end
    pace(self, s)
end

return Behavior.define{
    version = 1,
    think_interval = 1.0,
    onStart = pace,
    onLoad = pace,
    onDamaged = function(self, s, amount)
        check(self, s)
    end,
    onThink = check,
    onTimer = {
        stump = function(self, s)
            self:runEvent(STUMP_EVENT)
        end,
    },
    onTrigger = function(self, s, message)
        if message == "regrow" then
            s.heads = math.min(HEADS, (s.heads or HEADS) + 1)
            pace(self, s)
        elseif message == "sealed" then
            self:effect("openyamm:fx/ember_impact", 1.5, 0.8)
        end
    end,
}
