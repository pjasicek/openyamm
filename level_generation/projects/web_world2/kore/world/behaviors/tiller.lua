-- Tillers (Kore, lane W, wave 3; baseline/combat/abilities.md "Tiller"): the prow turns aside 70 % of what hits it from
-- the front 70 degrees (it takes 30 %). Not saved: set on start and on every load. The charge, the slow turn and the
-- columns are the row's data and lane O's patrols; a lane's broken sensor post parks its two Tillers
-- (kore_lastleaf.lua Kore.parkLanes, no script of theirs).
local FRONT_DEGREES, FRONT_SHARE = 70, 0.3

local function prow(self)
    self:setArmoredFront(FRONT_DEGREES, FRONT_SHARE)
end

return Behavior.define{
    version = 1,
    onStart = prow,
    onLoad = prow,
}
