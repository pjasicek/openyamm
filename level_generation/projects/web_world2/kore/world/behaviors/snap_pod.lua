-- Snap Pods (Kore, lane W; baseline/combat/abilities.md "Snap Pod": a rooted biter a Sower's pod leaves, gone after
-- 45 s). The timer starts again on a load: a pod is short-lived either way.
local LIFE = 45

local function wither(self)
    if not self:hasTimer("wither") then
        self:startTimer("wither", LIFE)
    end
end

return Behavior.define{
    version = 1,
    onStart = wither,
    onLoad = wither,
    onTimer = {
        wither = function(self, s)
            self:leave()
        end,
    },
}
