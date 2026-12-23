-- Leaves by itself two seconds after it came, with no event of the map near it.
return Behavior.define{
    onStart = function(self, s)
        self:startTimer("go", 2)
    end,
    onTimer = {
        go = function(self, s)
            self:leave()
        end,
    },
}
