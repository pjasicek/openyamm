-- Earlier Derelict encounters rolled packs at a single marker. Their saved actors keep their HP,
-- loot, death state and positions when the monster table gives the two gun models fixed mounts.
-- Re-seat only live guns whose mount intersects another gun in that saved encounter.
local turretRadius = {[10051] = 99, [10052] = 119}
local migration = "DerelictTurretMounts1"

-- Deck bearings for the larger (119-radius) Warden. Keep bunks, chests, the drive core, door
-- throats and the centre of the Spine clear. The narrow Med Bay uses its adjoining Junction.
local breach = {{-205,-546}, {205,-546}, {-225,-680}, {196,-700}}
local hold = {{-345,378}, {-345,774}, {-666,385}, {-666,767}}
local cryo = {{-776,1084}}
local engine = {{370,526}, {1210,526}, {1210,1260}, {370,1260}, {780,526}, {780,1256}}
local spine = {{56,160}, {-56,1126}, {56,1776}}
local junction = {{211,2456}, {-211,2456}}
local command = {{440,3040}, {-440,3040}, {512,3335}, {-512,3335}, {400,3700}}

local function nearbyDecks(x, y)
    if y >= 2624 then return {command, junction} end
    if y >= 2048 then return {junction, command} end
    if y < -128 then return {breach, spine} end
    if x < -192 then return {hold, cryo, spine} end
    if x > 192 then return {engine, spine} end
    return {spine, hold, engine}
end

local function overlaps(actor, x, y, z, radius, gap)
    -- Indoor collision cylinders are at least twice their radius plus two units high.
    return z < actor.z + 2 * actor.radius + 2 and actor.z < z + 2 * radius + 2
        and (actor.x - x)^2 + (actor.y - y)^2 < (actor.radius + radius + gap)^2
end

local function mountFor(gun, occupied)
    for _, deck in ipairs(nearbyDecks(gun.x, gun.y)) do
        local best, nearest
        for _, site in ipairs(deck) do
            local x, y = site[1], site[2]
            local distance = (gun.x - x)^2 + (gun.y - y)^2
            if not nearest or distance < nearest then
                local clear = true
                for _, other in ipairs(occupied) do
                    -- A party is 74 units wide. Leave steering room between neighbouring mounts.
                    if other ~= gun and overlaps(other, x, y, 0, gun.radius, 96) then
                        clear = false
                        break
                    end
                end
                if clear then best, nearest = site, distance end
            end
        end
        if best then return best end
    end
end

function Hesper.separateSavedDerelictTurrets()
    if evt.GetMapVar(migration, 0) ~= 0 then return end

    local px, py, pz = evt.GetPartyPosition()
    local occupied = {{x = px, y = py, z = pz, radius = 48}}
    local fixed, living = {}, {}
    local index = 0
    while true do
        local id = evt.GetMapActorMonsterId(index)
        if not id then break end
        local x, y, z = evt.GetMapActorPosition(index)
        if x then
            local radius = turretRadius[id]
            local actor = {index = index, x = x, y = y, z = z, radius = radius or 120}
            occupied[#occupied + 1] = actor
            if radius then
                local guns = evt.IsMapActorDead(index) and fixed or living
                guns[#guns + 1] = actor
            end
        end
        index = index + 1
    end

    local complete = index > 0
    for _, gun in ipairs(living) do
        for _, other in ipairs(fixed) do
            if overlaps(other, gun.x, gun.y, gun.z, gun.radius, 0) then
                local site = mountFor(gun, occupied)
                if site and evt.SetMapActorPosition(gun.index, site[1], site[2], 0) then
                    gun.x, gun.y, gun.z = site[1], site[2], 0
                else
                    complete = false
                end
                break
            end
        end
        fixed[#fixed + 1] = gun
    end
    if complete then evt.SetMapVar(migration, 1) end
end
