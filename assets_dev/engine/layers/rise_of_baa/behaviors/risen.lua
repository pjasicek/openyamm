-- Only a newly risen corpse gets this entrance. The same models also appear in ordinary encounters.
return Behavior.define{
    onStart = function(self)
        -- Both zombie models have the same 4.793 second Rise clip.
        self:perform{clip = "rise", seconds = 4.79, fallback = "standing", sound = "7reanimate"}
    end,
}
