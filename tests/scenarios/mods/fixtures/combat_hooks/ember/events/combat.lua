local filter = {sourceKind = "member", targetMonster = 385, spellId = 6}
mod.modify("damage", filter, function(hit)
    if mod.setting("boost") == 1 and mod.equippedSetCount(hit.sourceMember, "ember") == 2 then
        return 17
    end
end)

mod.on("equipment_changed", {member = 0}, function(e)
    mod.set("pieces", mod.equippedSetCount(e.member, "ember"))
end)

mod.on("spell_cast", {member = 0, spellId = 6}, function(e)
    mod.set("casts", mod.get("casts") + 1)
end)

mod.on("damage_applied", filter, function(hit)
    if hit.amount == 12 and hit.hpLost > 0 then
        mod.set("hits", mod.get("hits") + 1)
    end
end)
