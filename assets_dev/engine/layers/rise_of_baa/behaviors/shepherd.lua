-- New Sorpigal. His call can reach two of the infected dead, once per corpse, even after a failed rise roll.
return Behavior.define{
    onStart = function(self)
        self:setNoFlee(true)
        self:setLeash(1800)
    end,

    onHealthBelow = {
        [0.6] = function(self)
            self:say("The Plague Shepherd calls to the fallen!")
            self:runEvent(61205)
        end,
        [0.3] = function(self)
            self:say("Rats answer the Shepherd’s whistle!")
            self:summon(14071, 2, 170)
        end,
    },
}
