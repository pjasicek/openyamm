mod.modify("damage", {sourceKind = "member", targetMonster = 385}, function(hit)
    return math.max(0, hit.amount - 5)
end)
