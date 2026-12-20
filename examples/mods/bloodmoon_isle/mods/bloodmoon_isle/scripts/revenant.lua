-- The Revenant in the ossuary of the House of the Blood Moon (studio/house/objects.yml, monster:revenant, group 62,
-- named Abbot Corvin by tables/placed_monster_names.yml). When the party destroys it, the journal records it (QBit
-- revenant_destroyed, mod.yml aliases; its line in tables/quests.yml), the ghouls' howl sounds and a status line says
-- so in the player's language (tr: languages/<language>/text/mod.po).
-- Bound to bloodmoon.blv in mod.yml `scripts:`, so it runs only there.
mod.on("monster_killed", {group = 62, byParty = true}, function(payload)
    local destroyed = mod.qbit("revenant_destroyed")

    if evt.HasQuestBit(destroyed) then
        return
    end

    evt.SetQuestBit(destroyed)
    evt.PlaySound(38001)
    evt.StatusText(tr("Abbot Corvin falls, and the red light in the ossuary fades."), 4)
end)
