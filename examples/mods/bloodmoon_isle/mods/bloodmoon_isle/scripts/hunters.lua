-- The moon hunters' gear in a fight (docs/modding/COMBAT.md). A global script: it runs on every map. What the pieces
-- always give is data (tables/item_effects.yml, tables/item_sets.yml); Lua only decides what depends on the hit.
local Set = "moon_hunter"
local DestroyUndead = 79

for _, tier in ipairs({"ghast", "ghoul", "revenant"}) do
    local ghoul = mod.ref("monsters", tier)

    -- Two pieces worn: the Moonsilver Blade does a quarter more to the Blood Moon's ghouls. The narrow filter keeps
    -- this off every other hit. The player can turn it off (mod.yml settings).
    mod.modify("damage", {sourceKind = "member", weaponItemId = mod.item("blade"), targetMonster = ghoul},
        function(hit)
            if mod.setting("hunters_edge") == 1 and mod.equippedSetCount(hit.sourceMember, Set) >= 2 then
                return hit.amount + hit.amount // 4
            end
        end)

    -- What became of a hit. An observer changes only the mod's own counters and QBits, or says a line.
    mod.on("damage_applied", {sourceKind = "member", targetMonster = ghoul}, function(hit)
        if not hit.killed then
            return
        end
        local hunted = mod.get("hunted", 0) + 1
        mod.set("hunted", hunted)
        if hunted == 10 then
            evt.StatusText("Ten ghouls. The moon hunters have sung about less.", 4)
        end
    end)
end

-- Says so when a member puts on the second piece, not on every change after it.
mod.on("equipment_changed", {}, function(change)
    local key = "pieces_" .. change.member
    local pieces = mod.equippedSetCount(change.member, Set)
    if pieces >= 2 and mod.get(key, 0) < 2 then
        evt.StatusText("The moonsilver hums. These pieces were made to hunt together.", 4)
    end
    mod.set(key, pieces)
end)

mod.on("spell_cast", {map = "bloodmoon.blv", spellId = DestroyUndead}, function()
    evt.StatusText("For a heartbeat the red light in the house turns white.", 3)
end)
