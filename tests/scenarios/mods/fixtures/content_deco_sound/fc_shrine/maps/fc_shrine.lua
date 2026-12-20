-- The shrine's statue (the mod's decoration fc_shrine_statue, entity 26) chimes the mod's own sound when touched.
RegisterEvent(1, "Touch the statue", function()
    evt.PlaySound(64101)
end, "Touch the statue")
