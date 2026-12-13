#include "doctest/doctest.h"
#include "game/gameplay/MonsterTargetChoice.h"
#include "game/gameplay/WaitingPlayerViews.h"
#include "game/rules/MonsterRules.h"

#include <optional>
#include <vector>

using namespace OpenYAMM::Game;

TEST_CASE("co-op: monsters have the same health whatever the number of players")
{
    CHECK(MonsterRules::playerHealthFactor(0) == doctest::Approx(1.0f));
    CHECK(MonsterRules::playerHealthFactor(1) == doctest::Approx(1.0f));
    // No more health for more players (2026-11-21, as in MAW's own multiplayer).
    CHECK(MonsterRules::playerHealthFactor(2) == doctest::Approx(1.0f));
    CHECK(MonsterRules::playerHealthFactor(4) == doctest::Approx(1.0f));
    CHECK(MonsterRules::healthForPlayers(1, 21) == 21);
    CHECK(MonsterRules::healthForPlayers(2, 20) == 20);
    CHECK(MonsterRules::healthForPlayers(2, 21) == 21);
    CHECK(MonsterRules::healthForPlayers(4, 21) == 21);
}

TEST_CASE("co-op: a monster's health without the players' share is the ruleset's own number")
{
    // What experience and the other rules that weigh a monster's health read, for every count a session allows.
    for (size_t playerCount = 1; playerCount <= 4; ++playerCount)
    {
        for (int maxHp : {1, 2, 3, 7, 20, 21, 199, 1000, 1001, 32767, 250001})
        {
            CAPTURE(playerCount);
            CAPTURE(maxHp);
            CHECK(MonsterRules::healthWithoutPlayers(
                      playerCount, MonsterRules::healthForPlayers(playerCount, maxHp)) == maxHp);
        }
    }
}

TEST_CASE("co-op: each player has their own open chest, and a chest that waits is in use")
{
    WaitingPlayerViews waiting;
    std::optional<GameplayChestViewState> chest = GameplayChestViewState{.chestId = 3};
    std::optional<GameplayCorpseViewState> corpse;

    // Player 1 acts: the local player's chest 3 waits, and player 1 has nothing open.
    waiting.exchange(LocalPlayer, 1, chest, corpse);
    CHECK_FALSE(chest.has_value());
    CHECK(waiting.holdsChest(3));
    CHECK_FALSE(waiting.holdsChest(4));

    // Player 1 opens chest 4 and a corpse, then the local player acts again.
    chest = GameplayChestViewState{.chestId = 4};
    corpse = GameplayCorpseViewState{.fromSummonedMonster = false, .sourceIndex = 9};
    waiting.exchange(1, LocalPlayer, chest, corpse);
    REQUIRE(chest.has_value());
    CHECK(chest->chestId == 3);
    CHECK_FALSE(corpse.has_value());
    CHECK(waiting.holdsChest(4));
    CHECK_FALSE(waiting.holdsChest(3));
    CHECK(waiting.holdsCorpse(GameplayCorpseViewState{.fromSummonedMonster = false, .sourceIndex = 9}));
    CHECK_FALSE(waiting.holdsCorpse(GameplayCorpseViewState{.fromSummonedMonster = true, .sourceIndex = 9}));

    // The same player acting again changes nothing.
    waiting.exchange(LocalPlayer, LocalPlayer, chest, corpse);
    REQUIRE(chest.has_value());
    CHECK(chest->chestId == 3);

    // Player 1 leaves the game: what they had open is free again.
    waiting.keepPlayers(std::vector<GameplayGuestBody>{});
    CHECK_FALSE(waiting.holdsChest(4));

    // A player who stays keeps theirs.
    waiting.exchange(LocalPlayer, 2, chest, corpse);
    chest = GameplayChestViewState{.chestId = 5};
    waiting.exchange(2, LocalPlayer, chest, corpse);
    waiting.keepPlayers(std::vector<GameplayGuestBody>{GameplayGuestBody{.player = 2}});
    CHECK(waiting.holdsChest(5));
    waiting.clear();
    CHECK_FALSE(waiting.holdsChest(5));
}

TEST_CASE("co-op: a melee swing keeps its victim until impact and misses if they leave")
{
    const PlayerId guest = 1;
    const std::vector<MonsterTargetCandidate> both = {
        MonsterTargetCandidate{LocalPlayer, 50.0f, 0.0f, 0.0f, true, false},
        MonsterTargetCandidate{guest, 1500.0f, 0.0f, 0.0f, true, false},
    };
    bool impactTriggered = false;
    CHECK(keepMeleeTarget(guest, both, impactTriggered));
    CHECK_FALSE(impactTriggered);

    CHECK_FALSE(keepMeleeTarget(guest, std::span(both).first(1), impactTriggered));
    CHECK(impactTriggered);
    CHECK_FALSE(keepMeleeTarget(guest, both, impactTriggered));
}

TEST_CASE("co-op: whom a monster fights among several players' parties")
{
    const PlayerId guest = 1;
    const std::vector<MonsterTargetCandidate> both = {
        MonsterTargetCandidate{LocalPlayer, 1000.0f, 0.0f, 0.0f, true, false},
        MonsterTargetCandidate{guest, 300.0f, 0.0f, 0.0f, true, false},
    };

    // The nearest, whoever it fought before.
    CHECK(chooseMonsterTarget(0.0f, 0.0f, 0.0f, LocalPlayer, std::nullopt, both) == guest);

    // Whoever last hurt it, however far.
    CHECK(chooseMonsterTarget(0.0f, 0.0f, 0.0f, guest, std::optional<PlayerId>(LocalPlayer), both) == LocalPlayer);

    // Two at a like distance do not pass it to and fro: its present target stays until another is a quarter nearer.
    const std::vector<MonsterTargetCandidate> alike = {
        MonsterTargetCandidate{LocalPlayer, 1000.0f, 0.0f, 0.0f, true, false},
        MonsterTargetCandidate{guest, 900.0f, 0.0f, 0.0f, true, false},
    };
    CHECK(chooseMonsterTarget(0.0f, 0.0f, 0.0f, LocalPlayer, std::nullopt, alike) == LocalPlayer);
    CHECK(chooseMonsterTarget(0.0f, 0.0f, 0.0f, guest, std::nullopt, alike) == guest);
    CHECK(chooseMonsterTarget(800.0f, 0.0f, 0.0f, LocalPlayer, std::nullopt, alike) == guest);

    // An invisible party is left alone while a visible one stands, and is found when it is the only one.
    const std::vector<MonsterTargetCandidate> hidden = {
        MonsterTargetCandidate{LocalPlayer, 1000.0f, 0.0f, 0.0f, true, false},
        MonsterTargetCandidate{guest, 100.0f, 0.0f, 0.0f, true, true},
    };
    CHECK(chooseMonsterTarget(0.0f, 0.0f, 0.0f, guest, std::nullopt, hidden) == LocalPlayer);
    CHECK(chooseMonsterTarget(0.0f, 0.0f, 0.0f, guest, std::optional<PlayerId>(guest), hidden) == LocalPlayer);
    const std::vector<MonsterTargetCandidate> allHidden = {
        MonsterTargetCandidate{LocalPlayer, 1000.0f, 0.0f, 0.0f, true, true},
        MonsterTargetCandidate{guest, 100.0f, 0.0f, 0.0f, true, true},
    };
    CHECK(chooseMonsterTarget(0.0f, 0.0f, 0.0f, LocalPlayer, std::nullopt, allHidden) == guest);

    // A party that is down is left alone while another stands; with nobody standing, as in a game of one.
    const std::vector<MonsterTargetCandidate> down = {
        MonsterTargetCandidate{LocalPlayer, 1000.0f, 0.0f, 0.0f, true, false},
        MonsterTargetCandidate{guest, 100.0f, 0.0f, 0.0f, false, false},
    };
    CHECK(chooseMonsterTarget(0.0f, 0.0f, 0.0f, guest, std::optional<PlayerId>(guest), down) == LocalPlayer);
    const std::vector<MonsterTargetCandidate> allDown = {
        MonsterTargetCandidate{LocalPlayer, 1000.0f, 0.0f, 0.0f, false, false},
        MonsterTargetCandidate{guest, 100.0f, 0.0f, 0.0f, false, false},
    };
    CHECK(chooseMonsterTarget(0.0f, 0.0f, 0.0f, guest, std::nullopt, allDown) == LocalPlayer);

    // A player on the floor above is not the nearest for standing over the monster.
    const std::vector<MonsterTargetCandidate> floors = {
        MonsterTargetCandidate{LocalPlayer, 600.0f, 0.0f, 0.0f, true, false},
        MonsterTargetCandidate{guest, 0.0f, 0.0f, 2000.0f, true, false},
    };
    CHECK(chooseMonsterTarget(0.0f, 0.0f, 0.0f, guest, std::nullopt, floors) == LocalPlayer);
}

namespace
{
// A monster's hold and target as the world runtimes keep them (noteActorThreat, assignActorPartyPlayers), with the
// clock in game minutes.
struct HeldMonster
{
    float x = 0.0f;
    float y = 0.0f;
    float z = 0.0f;
    PlayerId target = LocalPlayer;
    PlayerId threatPlayer = LocalPlayer;
    double threatUntil = 0.0;

    std::optional<PlayerId> holder(double now) const
    {
        return now < threatUntil ? std::optional<PlayerId>(threatPlayer) : std::nullopt;
    }

    void struckBy(PlayerId player, double now, const std::vector<MonsterTargetCandidate> &parties)
    {
        if (monsterBlowTakesHold(x, y, z, player, holder(now), parties))
        {
            threatPlayer = player;
            threatUntil = now + MonsterThreatGameMinutes;
        }
    }

    PlayerId think(double now, const std::vector<MonsterTargetCandidate> &parties)
    {
        target = chooseMonsterTarget(x, y, z, target, holder(now), parties);
        return target;
    }
};
}

TEST_CASE("co-op: a monster two players both hurt stays with the player that holds it")
{
    const PlayerId host = LocalPlayer;
    const PlayerId guest = 1;
    // The players 1800 apart, the monster beside the host.
    const std::vector<MonsterTargetCandidate> apart = {
        MonsterTargetCandidate{host, -900.0f, 0.0f, 0.0f, true, false},
        MonsterTargetCandidate{guest, 900.0f, 0.0f, 0.0f, true, false},
    };

    SUBCASE("striking in turn they do not pass it to and fro")
    {
        HeldMonster monster;
        monster.x = -800.0f;
        double now = 100.0;
        monster.struckBy(host, now, apart);
        CHECK(monster.think(now, apart) == host);

        for (int round = 0; round < 40; ++round)
        {
            now += 0.25;
            monster.struckBy(round % 2 == 0 ? guest : host, now, apart);
            CHECK(monster.think(now, apart) == host);
            // It walks about between them meanwhile: wherever it is, the two are too near for the distance rule.
            monster.x = round % 4 < 2 ? 0.0f : -800.0f;
        }
    }

    SUBCASE("the holder's own blows keep the hold going, and once it stops for six seconds the next blow takes it")
    {
        // 200 from the host and 1600 from the guest: neither is 1600 nearer than the other.
        HeldMonster monster;
        monster.x = -700.0f;
        monster.struckBy(host, 100.0, apart);
        monster.struckBy(host, 102.5, apart);
        // Five game minutes after the first blow, two and a half after the second: the hold still runs.
        monster.struckBy(guest, 105.0, apart);
        CHECK(monster.think(105.0, apart) == host);
        // Just short of three minutes after the host's last blow, and just past them.
        monster.struckBy(guest, 105.4, apart);
        CHECK(monster.think(105.4, apart) == host);
        monster.struckBy(guest, 105.6, apart);
        CHECK(monster.think(105.6, apart) == guest);
        // Now the guest holds it, and the host's blows change nothing.
        monster.struckBy(host, 106.0, apart);
        CHECK(monster.think(106.0, apart) == guest);
    }

    SUBCASE("a player 1600 nearer than the holder takes it, one 1500 nearer does not")
    {
        // The holder shot it from the gallery 2000 above; the other stands on the monster's floor.
        for (const float distance : {400.0f, 500.0f})
        {
            const std::vector<MonsterTargetCandidate> parties = {
                MonsterTargetCandidate{host, 0.0f, 0.0f, 2000.0f, true, false},
                MonsterTargetCandidate{guest, distance, 0.0f, 0.0f, true, false},
            };
            HeldMonster monster;
            monster.struckBy(host, 100.0, parties);
            CHECK(monster.think(100.0, parties) == host);
            monster.struckBy(guest, 100.5, parties);
            CHECK(monster.think(100.5, parties) == (distance == 400.0f ? guest : host));
        }
    }

    SUBCASE("a holder that is down, unseen or gone holds nothing")
    {
        const std::vector<MonsterTargetCandidate> hostDown = {
            MonsterTargetCandidate{host, -900.0f, 0.0f, 0.0f, false, false},
            MonsterTargetCandidate{guest, 900.0f, 0.0f, 0.0f, true, false},
        };
        const std::vector<MonsterTargetCandidate> hostUnseen = {
            MonsterTargetCandidate{host, -900.0f, 0.0f, 0.0f, true, true},
            MonsterTargetCandidate{guest, 900.0f, 0.0f, 0.0f, true, false},
        };
        const std::vector<MonsterTargetCandidate> hostGone = {
            MonsterTargetCandidate{guest, 900.0f, 0.0f, 0.0f, true, false},
        };

        for (const std::vector<MonsterTargetCandidate> &parties : {hostDown, hostUnseen, hostGone})
        {
            // With no blow it turns to the nearest party it may fight at once.
            HeldMonster idle;
            idle.x = -700.0f;
            idle.struckBy(host, 100.0, apart);
            CHECK(idle.think(100.0, apart) == host);
            CHECK(idle.think(100.5, parties) == guest);

            // And the next blow from anyone takes the hold, which then outlasts the holder's return.
            HeldMonster struck;
            struck.x = -700.0f;
            struck.struckBy(host, 100.0, apart);
            struck.struckBy(guest, 100.5, parties);
            CHECK(struck.think(100.5, parties) == guest);
            CHECK(struck.think(101.0, apart) == guest);
            struck.struckBy(host, 101.0, apart);
            CHECK(struck.think(101.0, apart) == guest);
        }

        // An invisible holder keeps its hold while nobody else can be seen.
        const std::vector<MonsterTargetCandidate> bothUnseen = {
            MonsterTargetCandidate{host, -900.0f, 0.0f, 0.0f, true, true},
            MonsterTargetCandidate{guest, 900.0f, 0.0f, 0.0f, true, true},
        };
        HeldMonster monster;
        monster.x = -800.0f;
        monster.struckBy(host, 100.0, bothUnseen);
        monster.struckBy(guest, 100.5, bothUnseen);
        CHECK(monster.think(100.5, bothUnseen) == host);
    }

    SUBCASE("a shooter still pulls a monster nobody holds")
    {
        HeldMonster monster;
        monster.x = -800.0f;
        CHECK(monster.think(100.0, apart) == host);
        monster.struckBy(guest, 100.0, apart);
        CHECK(monster.think(100.0, apart) == guest);
        // After decades of game time the hold is still six seconds long (the clock is kept whole).
        const double late = 40.0 * 12.0 * 28.0 * 24.0 * 60.0;
        HeldMonster old;
        old.x = -800.0f;
        old.struckBy(guest, late, apart);
        CHECK(old.think(late + 2.9, apart) == guest);
        CHECK(old.think(late + 3.1, apart) == host);
    }
}
