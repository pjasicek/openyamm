#include "doctest/doctest.h"

#include "game/gameplay/SummonerPetLooks.h"
#include "game/party/SpellIds.h"

#include <vector>

using namespace OpenYAMM::Game;

TEST_CASE("Summoner pet looks: each kind's summon spell, deaths and the ward's look")
{
    CHECK_EQ(SummonerPetLooks::lookSpellId(SummonedPetKind::Beast), spellIdValue(SpellId::SummonBeast));
    CHECK_EQ(SummonerPetLooks::lookSpellId(SummonedPetKind::Fiend), spellIdValue(SpellId::SummonFiend));
    CHECK_EQ(SummonerPetLooks::lookSpellId(SummonedPetKind::Swarm), spellIdValue(SpellId::SummonConjureSwarm));
    CHECK_EQ(SummonerPetLooks::lookSpellId(SummonedPetKind::Champion), spellIdValue(SpellId::SummonGreaterSummoning));
    CHECK_EQ(SummonerPetLooks::lookSpellId(SummonedPetKind::None), 0u);

    SummonerPetLooks::Tracker tracker;
    using Body = SummonerPetLooks::Body;

    // The first frame: a living beast and a warded fiend. The fiend's ward starts.
    std::vector<Body> bodies = {{3, SummonedPetKind::Beast, true, false}, {5, SummonedPetKind::Fiend, true, true}};
    std::vector<SummonerPetLooks::Change> changes = tracker.update(bodies);
    REQUIRE_EQ(changes.size(), 1u);
    CHECK_EQ(changes[0].actorIndex, 5u);
    CHECK(changes[0].wardChanged);
    CHECK(changes[0].warded);
    CHECK_FALSE(changes[0].died);

    // Nothing changed: nothing to show.
    CHECK(tracker.update(bodies).empty());

    // The fiend dies (its ward goes with it); the beast is warded.
    bodies = {{3, SummonedPetKind::Beast, true, true}, {5, SummonedPetKind::Fiend, false, true}};
    changes = tracker.update(bodies);
    REQUIRE_EQ(changes.size(), 2u);
    CHECK_EQ(changes[0].actorIndex, 3u);
    CHECK(changes[0].warded);
    CHECK_EQ(changes[1].actorIndex, 5u);
    CHECK(changes[1].died);
    CHECK(changes[1].wardChanged);
    CHECK_FALSE(changes[1].warded);

    // A dead body does not die again; a removed warded body stops its ward.
    bodies = {{5, SummonedPetKind::Fiend, false, false}};
    changes = tracker.update(bodies);
    REQUIRE_EQ(changes.size(), 1u);
    CHECK_EQ(changes[0].actorIndex, 3u);
    CHECK(changes[0].wardChanged);
    CHECK_FALSE(changes[0].warded);

    // Bodies appearing together make one sound until the gap has passed.
    CHECK(tracker.takeAppearSound());
    CHECK_FALSE(tracker.takeAppearSound());
    tracker.advance(SummonerPetLooks::AppearSoundGapSeconds * 0.5f);
    CHECK_FALSE(tracker.takeAppearSound());
    tracker.advance(SummonerPetLooks::AppearSoundGapSeconds);
    CHECK(tracker.takeAppearSound());
}
