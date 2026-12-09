-- The Web of Worlds' Lantern library (Kore lane W, task 0.3; DECISIONS K-22, K-30, K-32): what both planets' Lua
-- shares, one source. Until lane E's S-5 lets a world name shared scripts, each planet's build copies this file to
-- worlds/<id>/events/common/world_common.lua, which the engine loads before <id>_common.lua into the global program
-- and every map program of that world (game/data/MapScriptSources.cpp); both builds refuse a copy that differs.
--
-- A planet makes one guide in its <id>_common.lua and keeps its own names as one-line aliases:
--     Kore.guide = WebGuide.new{world = "kore", prefix = "kr_", planet = "Kore", data = function() return KoreData end}
--     function Kore.say(...) return Kore.guide:say(...) end
--
-- What a guide reads from the planet's data table (generated from its directives.yml):
--     qbits, directives {key, done, experience, items, carried, sets, when, next_after, teaches, built, and on a
--     planet without `lines` lantern, sound, next}, lantern {home {title, text, refused, answers {button, qbit, map,
--     x, y, z, direction}}, rules {free_seconds, gap_seconds, sprung_delay}, ship_format, and on a planet without
--     `lines` voice {key: {lantern, sound}}}, voice_seconds, implants.
--     lines (Kore: lane L's script, one entry a clip): {key: {speaker, class, limit, chance, moment, until_bit,
--     needs_said, standin, choices {{needs, unless, variant, twin, parts {{text, sound}}}}}}. Keys as the planet's
--     directives.yml header lists them (directive.<key>, directive.<key>.next, voice.<name>, event.<name>, ...); a
--     bare name is voice.<name>. A planet without `lines` (Hesper) speaks lantern.voice and the Directives' own texts.
-- Every name inside lives in the `do` block: the world's common files share one chunk with this one.

WebGuide = WebGuide or {}

do
    local Guide = {}
    Guide.__index = Guide

    local function isSet(bit)
        return bit ~= nil and bit ~= 0 and IsQBitSet(QBit(bit))
    end
    WebGuide.isSet = isSet

    -- config: world (id), prefix ("kr_"), planet (its name), data (a function returning the data table), planets
    -- (every planet's map prefix: a move between them is no trip home), after (a function(key) returning the
    -- function(directive) a Directive opens beyond its bits, or nil; asked when it completes, so a later file may
    -- add them), unknown (the text for an unknown Directive key, {key} in it).
    function WebGuide.new(config)
        local guide = setmetatable({config = config, last = nil, now = nil}, Guide)
        config.planets = config.planets or {"hh_", "kr_"}
        return guide
    end

    function Guide:data()
        return self.config.data()
    end

    -- Saved global variables carry the planet's prefix (kr_said_<key>, hh_vo_away): a refill resets map variables.
    function Guide:global(name, default)
        return evt.GetGlobalVar(self.config.prefix .. name, default or 0)
    end

    function Guide:setGlobal(name, value)
        evt.SetGlobalVar(self.config.prefix .. name, value)
    end

    -- Lines --------------------------------------------------------------------------------------------------------

    -- A status line held by its length (over 30 characters 2 seconds and one more for each 15, at most 6). With a
    -- sound it is the Lantern speaking: the engine's voice queue (evt.PlayVoiceLine) plays the clip with the line as
    -- its subtitle, after any line still playing and never over a cinematic; delaySeconds holds it back.
    function Guide:say(text, sound, delaySeconds)
        if text == nil or text == "" then
            return
        end
        if sound ~= nil and sound ~= "" then
            local seconds = (self:data().voice_seconds or {})[sound] or 0
            evt.PlayVoiceLine(text, sound, seconds, delaySeconds or 0)
            self:estimateBusy((delaySeconds or 0) + seconds)
            return
        end
        if #text <= 30 then
            evt.StatusText(text)
        else
            evt.StatusText(text, math.max(2, math.min(6, 2 + #text // 15)))
        end
    end

    -- A line of text in the Lantern's turn, shown right after the line queued just before it has been spoken.
    -- alone: no line of its own to follow; it waits delaySeconds and its turn.
    function Guide:sayAfter(text, delaySeconds, alone)
        if text ~= nil and text ~= "" then
            evt.PlayVoiceLine(text, "", 0, delaySeconds or 0, not alone)
        end
    end

    -- Lines by key (a planet with `lines`) -------------------------------------------------------------------------

    function Guide:hasLines()
        return self:data().lines ~= nil
    end

    -- A bare name is a line of lantern.voice: "no_flight" is "voice.no_flight".
    function Guide:lineKey(key)
        if self:hasLines() and string.find(key, ".", 1, true) == nil then
            return "voice." .. key
        end
        return key
    end

    -- The line `key`, or the line it stands in for while it has no words (a ship line on `standing`).
    function Guide:findLine(key)
        local lines = self:data().lines
        local line = lines and lines[key]
        if line ~= nil and #(line.choices or {}) == 0 and (line.standin or "") ~= "" then
            line = lines[line.standin]
        end
        return line
    end

    local function allowed(choice)
        return (choice.needs == nil or choice.needs == 0 or isSet(choice.needs))
            and (choice.unless == nil or choice.unless == 0 or not isSet(choice.unless))
    end

    -- Whether the line `key` would say something now (its QBits, its said-before flag, a choice left).
    function Guide:canSpeak(key)
        local line = self:findLine(key)
        if line == nil or ((line.until_bit or 0) ~= 0 and isSet(line.until_bit)) then
            return false
        end
        if (line.needs_said or "") ~= "" and self:global("said_" .. line.needs_said) == 0 then
            return false
        end
        for _, choice in ipairs(line.choices or {}) do
            if allowed(choice) and (line.limit ~= "pool"
                                    or self:global("heard_" .. key .. "_" .. tostring(choice.variant)) == 0) then
                return true
            end
        end
        return false
    end

    -- The choice to play: the first twin the QBits allow; in a pool an unheard variant at random, marked heard (a
    -- saved global: a pool is drawn without putting back, across loads).
    function Guide:choose(key, line)
        local open = {}
        for _, choice in ipairs(line.choices or {}) do
            if allowed(choice) and (line.limit ~= "pool"
                                    or self:global("heard_" .. key .. "_" .. tostring(choice.variant)) == 0) then
                table.insert(open, choice)
            end
        end
        if #open == 0 then
            return nil
        end
        if line.limit ~= "pool" then
            return open[1]
        end
        local choice = open[math.random(#open)]
        self:setGlobal("heard_" .. key .. "_" .. tostring(choice.variant), 1)
        return choice
    end

    -- A choice's parts through the voice queue: the first after delaySeconds (or right after the line queued before
    -- it, with follows), each further part right after the one before, in the same turn. fromPart: the first part to
    -- say. A part with no clip is its text, held for its reading time. The ship's lines carry the ship's format.
    -- remark: a passing remark (a reaction); the voice queue drops its first part while another line plays or waits
    -- (lane E's sixth argument of evt.PlayVoiceLine, plan 10.6; a game without it plays the line in its turn).
    function Guide:speakParts(line, parts, delaySeconds, follows, fromPart, remark)
        local data = self:data()
        local shipFormat = line.speaker == "ship" and ((data.lantern or {}).ship_format or "{line}") or nil
        local total = 0
        local spoken = false
        for index = fromPart or 1, #parts do
            local part = parts[index]
            local text = tr(part.text)
            if shipFormat ~= nil then
                text = tr(shipFormat, {line = text})
            end
            local sound = part.sound or ""
            local seconds = sound ~= "" and ((data.voice_seconds or {})[sound] or 0) or 0
            evt.PlayVoiceLine(text, sound, seconds, spoken and 0 or (delaySeconds or 0), spoken or follows == true,
                              remark == true and not spoken)
            total = total + (seconds > 0 and seconds or math.max(2, math.min(6, 2 + #text // 15)))
            spoken = true
        end
        if spoken then
            self:estimateBusy((delaySeconds or 0) + total)
        end
        return spoken
    end

    -- The line `key` spoken now: until_bit and needs_said hold it back; a twin, a pool's variant; every part. A
    -- `sprung` line waits the talk rules' delay unless delaySeconds says otherwise. Returns whether it was said.
    function Guide:speak(key, delaySeconds, follows, fromPart, remark)
        if not self:canSpeak(key) then
            return false
        end
        local line = self:findLine(key)
        local choice = self:choose(key, line)
        if choice == nil then
            return false
        end
        if delaySeconds == nil and line.moment == "sprung" then
            delaySeconds = ((self:data().lantern or {}).rules or {}).sprung_delay or 1.5
        end
        return self:speakParts(line, choice.parts, delaySeconds, follows, fromPart, remark)
    end

    -- Lines that take turns (return_a, b, c; leave and leave_b; ripe_a and ripe_b): the next of `keys` that can be
    -- said, counted in the saved global <prefix>turn_<name>. Returns the key said, or nil.
    function Guide:inTurn(name, keys, delaySeconds, speakFunction)
        local open = {}
        for _, key in ipairs(keys) do
            if self:canSpeak(self:lineKey(key)) then
                table.insert(open, self:lineKey(key))
            end
        end
        if #open == 0 then
            return nil
        end
        local turn = self:global("turn_" .. name)
        local key = open[turn % #open + 1]
        local said = speakFunction ~= nil and speakFunction(key) or self:speak(key, delaySeconds)
        if said then
            self:setGlobal("turn_" .. name, turn + 1)
            return key
        end
        return nil
    end

    -- The Lantern's line `key` (lines, or lantern.voice {lantern, sound} on a planet without them), spoken. Returns
    -- false for an unknown key.
    function Guide:lantern(key, delaySeconds)
        if self:hasLines() then
            return self:speak(self:lineKey(key), delaySeconds)
        end
        local line = (self:data().lantern.voice or {})[key]
        if line == nil then
            return false
        end
        self:say(tr(line.lantern), line.sound, delaySeconds)
        return true
    end

    -- The same line once in a game (the saved global <prefix>said_<key>, the whole key on a planet with lines).
    -- Returns whether it was said now; a line not said (no words, a QBit) stays unspent for its next occasion.
    function Guide:lanternOnce(key, delaySeconds)
        key = self:lineKey(key)
        if self:global("said_" .. key) == 1 then
            return false
        end
        if self:lantern(key, delaySeconds) then
            self:setGlobal("said_" .. key, 1)
            return true
        end
        return false
    end

    -- Directives ---------------------------------------------------------------------------------------------------

    function Guide:findDirective(key)
        for _, directive in ipairs(self:data().directives) do
            if directive.key == key then
                return directive
            end
        end
        return nil
    end

    function Guide:isDone(key)
        local directive = self:findDirective(key)
        return directive ~= nil and isSet(directive.done)
    end

    -- Experience to every member, the bits, and the items: with actorIndex (the boss whose death paid them) they join
    -- that corpse's loot; otherwise they are given. Implants come identified. Returns the names of the implants paid.
    function Guide:pay(experience, items, sets, actorIndex)
        for _, bit in ipairs(sets or {}) do
            SetQBit(QBit(bit))
        end
        if experience ~= nil and experience > 0 then
            evt.ForPlayer(Players.All)
            AddValue(Experience, experience)
            evt.ForPlayer(Players.Current)
        end
        local implants = {}
        for _, item in ipairs(items or {}) do
            local name = (self:data().implants or {})[item]
            local options = name ~= nil and {identified = true} or {}   -- never nil: GiveItem reads (level, type)
            if actorIndex == nil or not evt.AddMonsterLoot(actorIndex, item, options) then
                evt.GiveItem(item, options)
            end
            if name ~= nil then
                table.insert(implants, name)
            end
        end
        return implants
    end

    -- K-4: every member without the skill learns it at level 1.
    function Guide:teach(skill)
        if skill == nil or skill == "" then
            return
        end
        for member = 0, evt.GetPartyMemberCount() - 1 do
            local level = evt.GetPlayerSkill(member, skill)
            if (level or 0) == 0 then
                evt.SetPlayerSkill(member, skill, 1, 1)
            end
        end
    end

    -- The implants a boss's scene item holds (Hesper's H-106 `carried`), for the Lantern's line at its death.
    function Guide:carriedImplants(carried, implants)
        for _, item in ipairs(carried or {}) do
            local name = (self:data().implants or {})[item]
            if name ~= nil then
                table.insert(implants, name)
            end
        end
        return implants
    end

    -- A Lantern line and the implants a reward paid or a dead boss holds: the line spoken, then each "Implant: ..."
    -- as a line of its own.
    function Guide:sayWithImplants(line, sound, implants, delaySeconds)
        local spoken = line ~= nil and line ~= ""
        if spoken then
            self:say(tr(line), sound, delaySeconds)
        end
        for _, name in ipairs(implants) do
            self:sayAfter(tr("Implant: {item}.", {item = tr(name)}), spoken and 0 or 0.5, not spoken)
        end
    end

    -- Complete a Directive by its key: the bit, the pay, the line, then `next` (held back while `next_after` names an
    -- ambush still to be fought: Guide:sayNext(key) speaks it then), and what the planet hangs on it (config.after).
    -- Returns true when this call completed it. A Directive built last (K-5) completes like any other once its
    -- dungeon exists.
    function Guide:complete(key, actorIndex, quiet)
        local directive = self:findDirective(key)
        if directive == nil then
            local unknown = self.config.unknown or "Unknown directive: {key}"
            evt.StatusText(tr(unknown, {key = tostring(key)}))
            return false
        end
        if isSet(directive.done) then
            return false
        end
        SetQBit(QBit(directive.done))
        local implants = self:carriedImplants(directive.carried,
                                              self:pay(directive.experience, directive.items, directive.sets,
                                                       actorIndex))
        self:teach(directive.teaches)
        if not quiet and self:hasLines() then
            local spoken = self:speak("directive." .. key)
            for _, name in ipairs(implants) do
                self:sayAfter(tr("Implant: {item}.", {item = tr(name)}), spoken and 0 or 0.5, not spoken)
            end
            if (directive.next_after or "") == "" then
                self:sayNext(key, false, true)
            end
        elseif not quiet then
            self:sayWithImplants(directive.lantern, directive.sound, implants)
            if directive.next ~= nil and directive.next ~= "" and (directive.next_after or "") == "" then
                self:sayAfter(tr(directive.next), 0)
            end
        end
        local after = self.config.after and self.config.after(key)
        if after ~= nil then
            after(directive)
        end
        return true
    end

    -- A Directive's `next` (or `next_missing`, as their QBits choose), with its own clips; also the line held back by
    -- `next_after` (Kore's manifest: after ambush D02-3's last body). interrupted: that ambush cut the reading, so
    -- `next_interrupted` is said first and `next` follows from its second clip (all of it while it is one clip).
    -- follows: right after the line before it (the Directive's own). Said once a game (<prefix>said_<key>.next).
    function Guide:sayNext(key, interrupted, follows)
        local directive = self:findDirective(key)
        if directive == nil or not isSet(directive.done) then
            return false
        end
        if not self:hasLines() then
            if (directive.next or "") ~= "" then
                self:sayAfter(tr(directive.next), 0)
            end
            return true
        end
        local base = "directive." .. key
        if self:global("said_" .. base .. ".next") == 1 then
            return false
        end
        self:setGlobal("said_" .. base .. ".next", 1)
        if interrupted and self:speak(base .. ".next_interrupted", 0, follows) then
            local line = self:findLine(base .. ".next")
            local choice = line ~= nil and self:canSpeak(base .. ".next") and self:choose(base .. ".next", line) or nil
            if choice ~= nil then
                self:speakParts(line, choice.parts, 0, true, #choice.parts > 1 and 2 or 1)
            end
            return true
        end
        local said = self:speak(base .. ".next", 0, follows)
        return self:speak(base .. ".next_missing", 0, follows) or said
    end

    -- Directives whose condition is a set of QBits.
    function Guide:checkBits()
        for _, directive in ipairs(self:data().directives) do
            local bits = (directive.when or {}).bits
            if bits ~= nil and not isSet(directive.done) then
                local all = true
                for _, bit in ipairs(bits) do
                    all = all and isSet(bit)
                end
                if all then
                    self:complete(directive.key)
                end
            end
        end
    end

    -- A map's own hook: the active map's event titled "hook:<name>" runs right after this event, in the map's
    -- program; arg (a whole number) waits in the named map variable <prefix>hook_<name>.
    function Guide:callMapHook(name, arg)
        evt.SetMapVar(self.config.prefix .. "hook_" .. name, arg or 0)
        evt.CallMapHook(name)
    end

    -- Is a party near (K-30) --------------------------------------------------------------------------------------
    --
    -- Every trigger on the decks and indoors that asks where a party is asks here, so the co-op fix (the per-party
    -- test, CO-111) is made in this one function. Today: the host's party (evt.GetPartyPosition). The planet's
    -- one-second clock calls Guide:tick(); a party runs 768 units a tick, so the test is against its way since the
    -- last tick, not its point: a ring smaller than a tick's run is not crossed unseen.
    function Guide:tick()
        local x, y, z = evt.GetPartyPosition()
        self.last = self.now
        self.now = {x, y, z}
    end

    -- point: {x, y} or {x, y, z} in map units (z is not tested). Returns true and the party's x, y, z.
    function Guide:partyNear(point, radius)
        local x, y, z = evt.GetPartyPosition()
        if x == nil then
            return false
        end
        local px, py = point[1], point[2]
        local fromX, fromY = x, y
        if self.last ~= nil and self.now ~= nil and self.now[1] == x and self.now[2] == y then
            fromX, fromY = self.last[1], self.last[2]
        end
        -- The closest point of the segment (from -> now) to the point.
        local dx, dy = x - fromX, y - fromY
        local length = dx * dx + dy * dy
        local t = 0
        if length > 0 then
            t = math.max(0, math.min(1, ((px - fromX) * dx + (py - fromY) * dy) / length))
        end
        local cx, cy = fromX + t * dx, fromY + t * dy
        if (cx - px) * (cx - px) + (cy - py) * (cy - py) <= radius * radius then
            return true, x, y, z
        end
        return false
    end

    -- Whether she is speaking (10.6). In a game with lane E's evt.VoiceQueueBusy() (batch 5) the voice queue says
    -- whether a line plays or waits, or was asked for earlier in this event, and the planet's clock second it last
    -- did is kept in `busy_until`, for the free_seconds after it. A game without the call (Hesper's copy of this
    -- library on an older binary, the stub tests) keeps the library's own estimate: each line said adds its seconds
    -- (Guide:estimateBusy) and this returns false.
    function Guide:queueBusy()
        if evt.VoiceQueueBusy == nil or not evt.VoiceQueueBusy() then
            return false
        end
        self:setGlobal("busy_until", math.max(self:global("busy_until"), self:global("clock")))
        return true
    end

    -- The clock second her last line ends on, by the library's own estimate: only where the game cannot say.
    function Guide:estimateBusy(seconds)
        if evt.VoiceQueueBusy ~= nil then
            return
        end
        local busy = math.max(self:global("busy_until"), self:global("clock")) + seconds
        self:setGlobal("busy_until", math.ceil(busy))
    end

    -- Reactions (K-32; L_lantern_triggers.md section 2) -------------------------------------------------------------
    --
    -- Guide:react(key): an occasional line (class R: an event, a place, a pool, the ship's remarks). It goes to the
    -- voice queue as a passing remark, which the queue drops while another line plays or waits (lane E, 10.6); the
    -- library spends the clip only when she is free (the queue holds no line and none ended within the last
    -- free_seconds, so a clip the queue would drop is not lost to its once or pool rule: Guide:queueBusy),
    -- gap_seconds of the planet's clock since the last reaction (both on the planet's one-second clock, so they hold
    -- through a load), the stay's cap not reached (config.reaction_cap(mapName)) and the line's chance (1 in
    -- `chance`). A once line says itself once a game, a once_a_stay line once a stay, a pool each variant once; a lost
    -- line stays unspent. The numbers are lane L's (lantern.rules).
    function Guide:react(key, delaySeconds)
        key = self:lineKey(key)
        local line = self:findLine(key)
        if line == nil or not self:canSpeak(key) then
            return false
        end
        if line.limit == "once" and self:global("said_" .. key) == 1 then
            return false
        end
        if line.limit == "once_a_stay" and self:global("stay_said_" .. key) == self:global("stay") then
            return false
        end
        local rules = (self:data().lantern or {}).rules or {}
        local clock = self:global("clock")
        if clock - self:global("react_at", -100000) < (rules.gap_seconds or 180) then
            return false
        end
        local cap = self.config.reaction_cap and self.config.reaction_cap(evt.GetCurrentMapName()) or 4
        if self:global("react_stay") >= cap then
            return false
        end
        if self:queueBusy() or clock < self:global("busy_until") + (rules.free_seconds or 8) then
            return false
        end
        if (line.chance or 0) > 1 and math.random(line.chance) ~= 1 then
            return false
        end
        if not self:speak(key, delaySeconds, nil, nil, true) then
            return false
        end
        self:setGlobal("react_at", clock)
        self:setGlobal("react_stay", self:global("react_stay") + 1)
        if line.limit == "once" then
            self:setGlobal("said_" .. key, 1)
        elseif line.limit == "once_a_stay" then
            self:setGlobal("stay_said_" .. key, self:global("stay"))
        end
        return true
    end

    -- The planet's one-second clock (its deck clock): partyNear's way and the reactions' clock.
    function Guide:clockTick()
        self:tick()
        self:setGlobal("clock", self:global("clock") + 1)
        self:queueBusy()
    end

    -- A new stay (a map entered): the reactions' cap starts again; once_a_stay lines may speak again.
    function Guide:newStay()
        self:setGlobal("react_stay", 0)
        self:setGlobal("stay", self:global("stay") + 1)
    end

    -- The way home (K-22; progression.md section 4.4) ---------------------------------------------------------------
    --
    -- The gate ring and each lit beacon lamp: function(continueStep) return <Planet>.home(<this event>, continueStep)
    -- end. The box (lantern.home) has one button per finished campaign (the Web's unlock QBits); each goes to that
    -- town's own Town Portal arrival. Where a Town Portal would be refused here and now (the map, or the ruleset with
    -- enemies near) the gate refuses too, with the rules' own words (lane E's S-13, evt.TownPortalRefusal). Hesper's
    -- copy of this file also runs in games built before S-13: there the written fallback holds (refused whenever the
    -- enemy detector is not green, with home.refused). firstLine (a line key, optional) is said
    -- once in a game, as the box first opens (Hesper's gate_home and beacon_home). Returns whether the party left.
    function Guide:home(eventId, continueStep, firstLine)
        local home = (self:data().lantern or {}).home
        if home == nil then
            return false
        end
        local answers = {}
        for _, answer in ipairs(home.answers or {}) do
            if isSet(answer.qbit) then
                table.insert(answers, answer)
            end
        end
        if continueStep ~= nil then
            local answer = answers[continueStep]
            if answer == nil then
                return false
            end
            evt.MoveToMap(answer.x, answer.y, answer.z, answer.direction or 0, 0, 0, 0, 0, answer.map,
                          {direct = true})
            return true
        end
        local refusal = nil
        if evt.TownPortalRefusal ~= nil then
            refusal = evt.TownPortalRefusal()
        else
            local yellow, red = evt.GetEnemyDetectorState()
            refusal = (yellow or red) and tr(home.refused) or nil
        end
        if refusal ~= nil then
            evt.StatusText(refusal)
            return false
        end
        if #answers == 0 then
            return false
        end
        local choices = {}
        for index, answer in ipairs(answers) do
            table.insert(choices, {Answer = tr(answer.button), Step = index})
        end
        if firstLine ~= nil then
            self:lanternOnce(firstLine)
        end
        -- S-4: the box's title and picture where the planet's data names them (Kore's; Hesper's box has none).
        local heading = nil
        if home.title ~= nil then
            heading = {Title = tr(home.title), Picture = home.picture}
        end
        AskChoiceWithAnswerSteps(eventId, #answers + 1, tr(home.text), choices, heading)
        return false
    end

    -- Arriving and leaving ------------------------------------------------------------------------------------------

    -- Whether a map file belongs to one of the planets (a move between planets is no trip home: K-3).
    function Guide:onPlanet(mapFile)
        mapFile = string.lower(mapFile or "")
        for _, prefix in ipairs(self.config.planets) do
            if string.sub(mapFile, 1, #prefix) == prefix then
                return true
            end
        end
        return false
    end

    -- The on-leave hook's question: does the party leave the Web's planets for home? A move inside this planet or to
    -- the other planet is not; the destination's empty name (a move inside the map) is not.
    function Guide:leavingForHome(destination)
        destination = string.lower(destination or "")
        return destination ~= "" and not self:onPlanet(destination)
    end

    -- Daily and per-character marks -----------------------------------------------------------------------------------

    function Guide:today()
        return evt.CurrentGameMinutes() // 1440
    end

    -- Whether the mark `key` (a saved global <prefix>day_<key>) was set today.
    function Guide:usedToday(key)
        return self:global("day_" .. key, -1) == self:today()
    end

    function Guide:markUsedToday(key)
        self:setGlobal("day_" .. key, self:today())
    end
end
