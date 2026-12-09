-- Arcane teacher overlay (devdocs/plans/ARCANE_IMPLEMENTATION.md): the door of Ezra Hallowmere's house in Silver Cove,
-- a rich house whose door had no event (bmodel 64 "1 rich houseS_1", face 5, wired by outd1_arcane.scene.yml).
-- The map's own Lua is generated and stays untouched.

RegisterEvent(700, "House", function()
    evt.EnterHouse(1613)
end, "House")
