-- The Husbandman (Kore, lane W, wave 4; baseline/combat/bosses.md "The Husbandman"): D14's boss, rooted in the bridge's
-- tree. Prune (100 % to 70 %): a flight of six Pruners every 30 s, twelve alive at most (event husband_pruners); its
-- six-arm sweep is the row's `detonate`. Sow (70 % to 40 %): three Seed Pods round the party every 20 s (husband_sow;
-- the map hatches them at 6 s). Bloom (40 % to 0): its ward stands while a bloom node does and it heals 1 % every 4 s
-- a node (husband_bloom: kore_midsummer.lua Kore.husbandBloom answers "ward" or "nodes_gone"); with the last node cut
-- the ward is down for good. Until 40 % the ward is held down.
local PRUNERS, SOW, BLOOM = 64243, 64244, 64245     -- directives.yml events husband_pruners, husband_sow, husband_bloom
local PRUNE_EVERY, SOW_EVERY, BLOOM_EVERY = 30, 20, 4

local function holdWard(self, s)
    if not s.bloom or s.bare then
        self:suspendShield()
    end
end

return Behavior.define{
    version = 1,
    think_interval = 1.0,
    onStart = holdWard,
    onLoad = holdWard,
    onThink = function(self, s)
        if not self:isHostile() or self:distanceToParty() > 6000 then
            return
        end
        local now = self:age()
        if s.bloom then
            if now >= (s.nextBloom or 0) then
                s.nextBloom = now + BLOOM_EVERY
                self:runEvent(BLOOM)
            end
        elseif s.sow then
            if now >= (s.nextSow or 0) then
                s.nextSow = now + SOW_EVERY
                self:runEvent(SOW)
            end
        elseif now >= (s.nextPrune or 0) then
            s.nextPrune = now + PRUNE_EVERY
            self:runEvent(PRUNERS)
        end
    end,
    onHealthBelow = {
        [0.7] = function(self, s)
            s.sow = true
        end,
        [0.4] = function(self, s)
            s.bloom = true
            self:runEvent(BLOOM)
        end,
    },
    onTrigger = function(self, s, message)
        if message == "ward" and not s.bare then
            self:restoreShield()
        elseif message == "nodes_gone" then
            s.bare = true
            self:suspendShield()
        end
    end,
}
