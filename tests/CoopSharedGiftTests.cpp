#include "doctest/doctest.h"
#include "game/events/EventRuntime.h"
#include "game/events/ScriptedEventProgram.h"
#include "game/party/Party.h"

#include <algorithm>
#include <filesystem>
#include <fstream>
#include <initializer_list>
#include <iterator>
#include <optional>
#include <string>

using namespace OpenYAMM::Game;

namespace
{
std::string scriptText(const std::string &path)
{
    std::ifstream stream(std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev" / path);
    REQUIRE_MESSAGE(stream.good(), path.c_str());
    return std::string(std::istreambuf_iterator<char>(stream), std::istreambuf_iterator<char>()) + "\n";
}

Party partyOf(size_t memberCount, const std::string &firstName)
{
    PartySeed seed = {};
    seed.members.resize(memberCount);

    for (size_t memberIndex = 0; memberIndex < memberCount; ++memberIndex)
    {
        Character &member = seed.members[memberIndex];
        member.name = memberIndex == 0 ? firstName : firstName + std::to_string(memberIndex);
        member.className = "Knight";
        member.luck = 15;
    }

    Party party = {};
    party.seed(seed);
    return party;
}

// A map's scripts, run for one player of a session of two.
struct CoopEvents
{
    Party taker;
    Party other;
    EventRuntime runtime;
    EventRuntimeState state;
    std::optional<ScriptedEventProgram> program;

    CoopEvents(size_t takerMembers, size_t otherMembers, std::initializer_list<const char *> scripts,
        const std::string &source = {})
        : taker(partyOf(takerMembers, "Tess"))
        , other(partyOf(otherMembers, "Otto"))
    {
        std::string text = scriptText("engine/scripts/common/event_support.lua");

        for (const char *pScript : scripts)
        {
            text += scriptText(pScript);
        }

        std::string error;
        program = ScriptedEventProgram::loadFromLuaText(
            text + source, "@shared_gift_test.lua", ScriptedEventScope::Map, error);
        REQUIRE_MESSAGE(program.has_value(), error.c_str());
        state.coopParties = {&taker, &other};
    }

    void run(uint16_t eventId)
    {
        state.statusMessages.clear();
        state.coopNotices.clear();
        REQUIRE(runtime.executeEventById(program, std::nullopt, eventId, state, &taker));
    }

    void setMapVar(size_t index, uint8_t value)
    {
        state.mapVars[index] = value;
    }
};

const Character &member(const Party &party, size_t memberIndex)
{
    REQUIRE(party.member(memberIndex) != nullptr);
    return *party.member(memberIndex);
}
}

TEST_CASE("co-op gift: MM6's monthly shrine gives every player's whole party its gift")
{
    CoopEvents events(1, 3, {"worlds/mm6/events/maps/outd2.lua"});
    const int might = member(events.other, 2).might;
    const int takerMight = member(events.taker, 0).might;
    events.run(261);

    const int gained = member(events.taker, 0).might - takerMight;
    REQUIRE(gained > 0);

    for (size_t memberIndex = 0; memberIndex < 3; ++memberIndex)
    {
        CHECK_EQ(member(events.other, memberIndex).might, might + gained);
    }

    REQUIRE_EQ(events.state.coopNotices.size(), 1u);
    CHECK(events.state.coopNotices.front().first == &events.other);
    CHECK_EQ(events.state.coopNotices.front().second,
        "Tess shares a blessing: Might +" + std::to_string(gained) + " (Permanent)");

    // Used up: nobody gets it again.
    events.run(261);
    CHECK_EQ(member(events.other, 0).might, might + gained);
    CHECK(events.state.coopNotices.empty());
}

TEST_CASE("co-op gift: a loop over the members gives each member of the others the gift once (6t5)")
{
    CoopEvents events(5, 1, {"worlds/mm6/events/maps/6t5.lua"});
    events.setMapVar(2, 1);
    const int might = member(events.other, 0).might;
    events.run(16);
    CHECK_EQ(member(events.taker, 4).might, might + 5);
    CHECK_EQ(member(events.other, 0).might, might + 5);

    // The other way round: a loop over a party of one is still the whole party's.
    CoopEvents alone(1, 5, {"worlds/mm6/events/maps/6t5.lua"});
    alone.setMapVar(2, 1);
    alone.run(16);
    CHECK_EQ(member(alone.other, 0).might, might + 5);
    CHECK_EQ(member(alone.other, 4).might, might + 5);
}

TEST_CASE("co-op gift: what one character got, only the others' active member gets (6d05 bones)")
{
    CoopEvents events(1, 3, {"worlds/mm6/events/maps/6d05.lua"});
    events.other.setActiveMemberIndex(1);
    const Character before = member(events.other, 1);
    const Character takerBefore = member(events.taker, 0);
    events.run(32);
    const auto gained = [](const Character &from, const Character &to)
    {
        return to.baseResistances.fire - from.baseResistances.fire + to.baseResistances.air - from.baseResistances.air
            + to.baseResistances.water - from.baseResistances.water + to.baseResistances.earth
            - from.baseResistances.earth + to.baseResistances.body - from.baseResistances.body
            + to.baseResistances.magic - from.baseResistances.magic;
    };
    REQUIRE(gained(takerBefore, member(events.taker, 0)) > 0);
    CHECK_EQ(gained(before, member(events.other, 1)), gained(takerBefore, member(events.taker, 0)));
    CHECK(member(events.other, 0).baseResistances == before.baseResistances);
    CHECK(member(events.other, 2).baseResistances == before.baseResistances);
}

TEST_CASE("co-op gift: MM8's buoy gives skill points to the others too")
{
    CoopEvents events(1, 1, {"worlds/mm8/events/maps/out01.lua"});
    const uint32_t skillPoints = member(events.other, 0).skillPoints;
    const uint32_t takerSkillPoints = member(events.taker, 0).skillPoints;
    events.run(497);
    CHECK_EQ(member(events.taker, 0).skillPoints, takerSkillPoints + 2);
    CHECK_EQ(member(events.other, 0).skillPoints, skillPoints + 2);
    REQUIRE_EQ(events.state.coopNotices.size(), 1u);
    CHECK_EQ(events.state.coopNotices.front().second, "Tess shares a blessing: +2 skill points");
}

TEST_CASE("co-op gift: a gift with a price or for one kind of character stays the taker's")
{
    SUBCASE("Xeen's Forbidden Fruit: the eater goes insane")
    {
        CoopEvents events(1, 1, {"worlds/xeen/events/common/xeen_common.lua", "worlds/xeen/events/maps/xeen_d2.lua"});
        const int personality = member(events.other, 0).personality;
        const int takerPersonality = member(events.taker, 0).personality;
        events.run(37);
        CHECK_EQ(member(events.taker, 0).personality, takerPersonality + 2);
        CHECK_EQ(member(events.other, 0).personality, personality);
    }

    SUBCASE("MM6's Evil Altar: Clerics and Druids")
    {
        CoopEvents events(2, 2, {"worlds/mm6/events/maps/6d13.lua", "worlds/mm6/events/maps/6d13_mmmerge.lua"});
        events.setMapVar(9, 1);
        const int personality = member(events.other, 0).personality;
        const int takerPersonality = member(events.taker, 0).personality;
        events.run(24);
        CHECK_EQ(member(events.taker, 0).personality, takerPersonality + 5);
        CHECK_EQ(member(events.other, 0).personality, personality);
    }

    SUBCASE("MM6's 6d18: a player bit says who had it")
    {
        CoopEvents events(1, 1, {"worlds/mm6/events/maps/6d18.lua"});
        const int fire = member(events.other, 0).baseResistances.fire;
        const int takerFire = member(events.taker, 0).baseResistances.fire;
        events.run(91);
        CHECK_EQ(member(events.taker, 0).baseResistances.fire, takerFire + 25);
        CHECK_EQ(member(events.other, 0).baseResistances.fire, fire);
    }

    SUBCASE("paid for")
    {
        CoopEvents events(1, 1, {}, "RegisterEvent(1, \"Sage\", function()\n"
            "    SubtractValue(Gold, 100)\n    SetQBit(QBit(9999))\n    AddValue(BaseLuck, 5)\nend)\n");
        const int luck = member(events.other, 0).luck;
        events.taker.addGold(500);
        events.run(1);
        CHECK_EQ(member(events.other, 0).luck, luck);
    }

}

TEST_CASE("co-op gift: doses that are counted up are each their drinker's")
{
    CoopEvents events(1, 1, {"worlds/mm6/events/maps/zddb07.lua"});
    const int fire = member(events.other, 0).baseResistances.fire;
    const int takerFire = member(events.taker, 0).baseResistances.fire;

    for (int dose = 0; dose < 5; ++dose)
    {
        events.run(2);
    }

    CHECK_EQ(member(events.taker, 0).baseResistances.fire, takerFire + 160);
    CHECK_EQ(member(events.other, 0).baseResistances.fire, fire);
    CHECK(events.state.coopNotices.empty());
}

TEST_CASE("co-op gift: what stands above 255 is not lowered by a gift, the taker's own neither")
{
    CoopEvents events(1, 1, {"worlds/mm6/events/maps/outd2.lua"});
    events.taker.member(0)->might = 300;
    events.other.member(0)->might = 300;
    events.run(261);
    CHECK_EQ(member(events.taker, 0).might, 300);
    CHECK_EQ(member(events.other, 0).might, 300);
    CHECK(events.state.coopNotices.empty());

    CoopEvents nearly(1, 1, {"worlds/mm6/events/maps/outd2.lua"});
    nearly.taker.member(0)->might = 250;
    nearly.other.member(0)->might = 250;
    nearly.run(261);
    CHECK_EQ(member(nearly.taker, 0).might, 255);
    CHECK_EQ(member(nearly.other, 0).might, 255);
}

TEST_CASE("co-op gift: a whole party's bonus for a while is every party's, whatever marks its stone")
{
    CoopEvents events(1, 2, {}, "RegisterEvent(1, \"Stat stone\", function()\n"
        "    evt.ApplyPartyPrimaryStatBuff(3, 20, 3700)\n    evt.SetMapVar(\"stone\", 1)\nend)\n");
    events.run(1);
    CHECK_EQ(member(events.taker, 0).timedPrimaryStatBonuses[3].power, 20);
    CHECK_EQ(member(events.other, 0).timedPrimaryStatBonuses[3].power, 20);
    CHECK_EQ(member(events.other, 1).timedPrimaryStatBonuses[3].power, 20);
    REQUIRE_EQ(events.state.coopNotices.size(), 1u);
    CHECK_EQ(events.state.coopNotices.front().second, "Tess shares a blessing: Endurance +20 (Temporary)");
}

TEST_CASE("co-op gift: a named map variable shares nothing until the script says so")
{
    const std::string source =
        "RegisterEvent(1, \"Cask\", function()\n"
        "    evt.SetMapVar(\"cask\", 1)\n    evt.ForPlayer(Players.All)\n    AddValue(BaseMight, 4)\nend)\n"
        "RegisterEvent(2, \"Relay\", function()\n"
        "    evt.SetMapVar(\"relay\", 1)\n    evt.ShareGift()\n    evt.ForPlayer(Players.All)\n"
        "    AddValue(BaseMight, 5)\nend)\n"
        "RegisterEvent(3, \"Day's blessing\", function()\n"
        "    evt.ShareGift()\n    evt.ForPlayer(Players.All)\n"
        "    SetValue(MightBonus, 20)\n    SetValue(ArmorClassBonus, 10)\nend)\n"
        "RegisterEvent(4, \"One character's bonus\", function()\n"
        "    evt.ShareGift()\n    SetValue(LuckBonus, 20)\nend)\n";
    CoopEvents events(1, 2, {}, source);
    const int might = member(events.other, 1).might;
    events.run(1);
    CHECK_EQ(member(events.other, 1).might, might);
    events.run(2);
    CHECK_EQ(member(events.other, 1).might, might + 5);

    events.other.member(0)->temporaryEventBonuses.might = 35;
    events.run(3);
    // SetValue raises to the value: a better bonus stays.
    CHECK_EQ(member(events.other, 0).temporaryEventBonuses.might, 35);
    CHECK_EQ(member(events.other, 1).temporaryEventBonuses.might, 20);
    CHECK_EQ(member(events.other, 1).armorClassModifier, 10);

    events.run(4);
    CHECK_EQ(member(events.taker, 0).temporaryEventBonuses.luck, 20);
    CHECK_EQ(member(events.other, 0).temporaryEventBonuses.luck, 0);
}

TEST_CASE("co-op gift: MM9's cauldron and its well for good are shared, its wells with doses are not")
{
    CoopEvents events(2, 2, {"worlds/mm9/events/common/mm9_common.lua"},
        "RegisterEvent(1, \"Cauldron\", function() MM9.useCauldron(107, 0, 15) end)\n"
        "RegisterEvent(2, \"Well\", function() MM9.useWell(300, 2, 0, 5, 0, 1) end)\n"
        "RegisterEvent(3, \"Lindisfarne's well\", function() MM9.useWell(318, 3, 1, 5, 0, 4) end)\n");
    const CharacterResistanceSet before = member(events.other, 1).baseResistances;
    events.run(1);
    CHECK_FALSE(member(events.other, 1).baseResistances == before);
    CHECK(member(events.other, 1).baseResistances == member(events.taker, 1).baseResistances);

    events.run(2);
    CHECK_FALSE(events.state.coopNotices.empty());

    const CharacterResistanceSet afterCauldron = member(events.other, 0).baseResistances;
    events.run(3);
    CHECK(member(events.other, 0).baseResistances == afterCauldron);
    CHECK(events.state.coopNotices.empty());
}

TEST_CASE("co-op gift: a game of one party records and says nothing")
{
    CoopEvents events(1, 1, {"worlds/mm6/events/maps/outd2.lua"});
    events.state.coopParties.clear();
    const int might = member(events.other, 0).might;
    events.run(261);
    CHECK_EQ(member(events.other, 0).might, might);
    CHECK(events.state.handlerGifts.gifts.empty());
    CHECK_FALSE(events.state.handlerGifts.usedUp);
    CHECK(events.state.coopNotices.empty());
}
