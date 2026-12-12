#include "game/maps/SaveGame.h"
#include "game/party/Party.h"
#include "game/ui/PetHudLayout.h"

#include <doctest/doctest.h>

#include <chrono>
#include <filesystem>
#include <optional>
#include <string>

using namespace OpenYAMM::Game;

namespace
{
bool inside(const PetHud::Rect &inner, const PetHud::Rect &outer)
{
    constexpr float Slack = 0.01f;
    return inner.x >= outer.x - Slack && inner.y >= outer.y - Slack
        && inner.x + inner.width <= outer.x + outer.width + Slack
        && inner.y + inner.height <= outer.y + outer.height + Slack;
}

bool overlap(const PetHud::Rect &left, const PetHud::Rect &right)
{
    return left.x < right.x + right.width && right.x < left.x + left.width && left.y < right.y + right.height
        && right.y < left.y + left.height;
}
}

TEST_CASE("pet hud: the compartment grows the basebar by the study's widths")
{
    // The study (level_generation/ui/summoner_hud_20261210/README.md): the compass 100 units, the grid 69.
    CHECK(PetHud::compartmentSpan(PetHud::BarStyle::Compass) == doctest::Approx(117.0f));
    CHECK(PetHud::barGrowth(PetHud::BarStyle::Compass) == doctest::Approx(100.0f));
    CHECK(PetHud::barGrowth(PetHud::BarStyle::Grid) == doctest::Approx(69.0f));
    // With five members the compass bar is 546 units, today's 446.
    CHECK(PetHud::basebarWidth(5, false, PetHud::BarStyle::Compass) == doctest::Approx(446.0f));
    CHECK(PetHud::basebarWidth(5, true, PetHud::BarStyle::Compass) == doctest::Approx(546.0f));
    CHECK(PetHud::basebarWidth(1, true, PetHud::BarStyle::Grid) == doctest::Approx(195.0f));
}

TEST_CASE("pet hud: Hidden orders leave the basebar at its width without pets")
{
    // Interface, Pet orders: Hidden (user, 2026-12-10): no compartment, the bar today's width, the potion socket where
    // it always was; the solo frames lose their order row (GameplayPetHud).
    CHECK_FALSE(PetHud::barShown(PetHud::BarStyle::Hidden));
    CHECK(PetHud::barShown(PetHud::BarStyle::Compass));
    CHECK(PetHud::barShown(PetHud::BarStyle::Grid));
    CHECK(PetHud::barGrowth(PetHud::BarStyle::Hidden) == doctest::Approx(0.0f));

    for (size_t portraits = 1; portraits <= 5; ++portraits)
    {
        CHECK(PetHud::basebarWidth(portraits, true, PetHud::BarStyle::Hidden)
            == doctest::Approx(PetHud::basebarWidth(portraits, false, PetHud::BarStyle::Compass)));
    }

    // The setting's words, read and written.
    for (const PetHud::BarStyle style : {PetHud::BarStyle::Compass, PetHud::BarStyle::Grid, PetHud::BarStyle::Hidden})
    {
        CHECK(PetHud::parseBarStyle(PetHud::barStyleName(style)) == style);
    }

    CHECK(PetHud::barStyleName(PetHud::BarStyle::Hidden) == "hidden");
    CHECK_FALSE(PetHud::parseBarStyle("none").has_value());
}

TEST_CASE("pet hud: the compartment fits its bar at either end")
{
    for (PetHud::BarStyle style : {PetHud::BarStyle::Compass, PetHud::BarStyle::Grid})
    {
        for (size_t portraits = 1; portraits <= 5; ++portraits)
        {
            const float width = PetHud::basebarWidth(portraits, true, style);
            const PetHud::Rect inner = {PetHud::BorderWidth, 0, width - 2 * PetHud::BorderWidth, PetHud::BarHeight};

            for (bool leftEnd : {false, true})
            {
                CAPTURE(portraits);
                CAPTURE(leftEnd);
                const PetHud::Compartment compartment = PetHud::compartment(style, portraits, leftEnd);
                CHECK(inside(compartment.pillar, inner));
                CHECK(inside(compartment.panel, inner));
                CHECK(inside(compartment.plate, compartment.panel));
                CHECK(compartment.round == (style == PetHud::BarStyle::Compass));
                // The panel ends three units from the frame's border.
                const float border = leftEnd ? compartment.panel.x - PetHud::BorderWidth
                                             : width - PetHud::BorderWidth - (compartment.panel.x
                                                 + compartment.panel.width);
                CHECK(border == doctest::Approx(PetHud::GapBorder));

                // The portraits' slots keep clear of the pillar by the badges' gap.
                const float slotsStart = leftEnd ? PetHud::barGrowth(style) + PetHud::SlotStart : PetHud::SlotStart;
                const float slotsEnd = slotsStart + PetHud::SlotPitch * float(portraits - 1) + PetHud::SlotWidth;
                if (leftEnd)
                {
                    CHECK(slotsStart - (compartment.pillar.x + compartment.pillar.width)
                        == doctest::Approx(PetHud::GapBadges));
                }
                else
                {
                    CHECK(compartment.pillar.x - slotsEnd == doctest::Approx(PetHud::GapBadges));
                }

                for (size_t order = 0; order < PetHud::OrderCount; ++order)
                {
                    CHECK(inside(compartment.buttons[order], compartment.plate));

                    for (size_t other = order + 1; other < PetHud::OrderCount; ++other)
                    {
                        CHECK_FALSE(overlap(compartment.buttons[order], compartment.buttons[other]));
                    }
                }
            }
        }
    }
}

TEST_CASE("pet hud: the compass's buttons sit in its wells")
{
    const PetHud::Compartment compass = PetHud::compartment(PetHud::BarStyle::Compass, 3, false);
    // Attack is the large middle button (0.34 of the 86-unit medallion), the others 0.225 round it.
    CHECK(compass.buttons[PetHud::AttackOrder].width == doctest::Approx(29.24f));
    CHECK(compass.buttons[1].width == doctest::Approx(19.35f));
    CHECK(compass.buttons[PetHud::AttackOrder].centerX() == doctest::Approx(compass.panel.centerX()).epsilon(0.01));
    CHECK(compass.buttons[1].centerY() < compass.buttons[PetHud::AttackOrder].centerY());
    CHECK(compass.buttons[3].centerY() > compass.buttons[PetHud::AttackOrder].centerY());
    CHECK(compass.buttons[2].centerX() > compass.buttons[PetHud::AttackOrder].centerX());
    CHECK(compass.buttons[PetHud::RecallOrder].centerX() < compass.buttons[PetHud::AttackOrder].centerX());

    // A click finds the order whose circle holds it, and nothing between the wells.
    const PetHud::Rect &stay = compass.buttons[2];
    CHECK(PetHud::orderAt(compass, stay.centerX(), stay.centerY()) == std::optional<size_t>(2));
    CHECK_FALSE(PetHud::orderAt(compass, stay.x + 0.5f, stay.y + 0.5f).has_value());
    CHECK_FALSE(PetHud::orderAt(compass, compass.pillar.centerX(), compass.pillar.centerY()).has_value());
}

TEST_CASE("pet hud: the grid's square buttons and gem")
{
    const PetHud::Compartment grid = PetHud::compartment(PetHud::BarStyle::Grid, 2, false);
    CHECK_FALSE(grid.round);
    CHECK(grid.buttons[0].width == doctest::Approx(19.78f).epsilon(0.001));
    CHECK(grid.buttons[0].width == doctest::Approx(grid.buttons[0].height));
    // Attack and Recall on the top row, Defend and Stay in the middle, Follow and the gem below.
    CHECK(grid.buttons[PetHud::AttackOrder].centerY()
        == doctest::Approx(grid.buttons[PetHud::RecallOrder].centerY()).epsilon(0.01));
    CHECK(grid.buttons[1].centerY() == doctest::Approx(grid.buttons[2].centerY()));
    CHECK(grid.gem.centerY() == doctest::Approx(grid.buttons[3].centerY()).epsilon(0.02));
    CHECK_FALSE(overlap(grid.gem, grid.buttons[3]));
    // A square button takes its corners.
    const PetHud::Rect &follow = grid.buttons[3];
    CHECK(PetHud::orderAt(grid, follow.x + 0.5f, follow.y + 0.5f) == std::optional<size_t>(3));
}

TEST_CASE("pet hud: badges, solo frames and the orders' row")
{
    // Two badges in the gap right of the portrait's slot, one above the other.
    const PetHud::Rect first = PetHud::badge(0);
    const PetHud::Rect second = PetHud::badge(1);
    CHECK(first.centerX() == doctest::Approx(79.0f));
    CHECK(second.centerY() - first.centerY() == doctest::Approx(23.0f));
    CHECK(first.width == doctest::Approx(PetHud::BadgeDiameter));
    // The badges stay left of the compartment's pillar.
    const PetHud::Compartment compass = PetHud::compartment(PetHud::BarStyle::Compass, 1, false);
    const float badgeRight = PetHud::SlotStart + first.centerX() + first.width / 2 + PetHud::BadgeRingGap
        + PetHud::BadgeRingWidth;
    CHECK(badgeRight < compass.pillar.x);

    // Frames one under the other, the row under the last; its five buttons apart, with gaps round the modes.
    const PetHud::SoloPetFrame frame = PetHud::soloPetFrame(0, PetHud::SoloFrameY);
    const PetHud::SoloPetFrame next = PetHud::soloPetFrame(1, PetHud::SoloFrameY);
    CHECK(next.whole.y - frame.whole.y == doctest::Approx(PetHud::SoloFramePitch));
    CHECK_FALSE(overlap(frame.whole, next.whole));
    CHECK(inside(frame.health, frame.box));
    CHECK(inside(frame.timer, frame.box));
    const std::array<PetHud::Rect, PetHud::OrderCount> row = PetHud::soloOrderRow(2, PetHud::SoloFrameY);
    CHECK(row[0].y >= next.whole.y + next.whole.height);
    CHECK(row[1].x - (row[0].x + row[0].width) == doctest::Approx(PetHud::SoloRowGap + PetHud::SoloRowSeparator));
    CHECK(row[2].x - (row[1].x + row[1].width) == doctest::Approx(PetHud::SoloRowGap));
    CHECK(row[4].x - (row[3].x + row[3].width) == doctest::Approx(PetHud::SoloRowGap + PetHud::SoloRowSeparator));

    // The ring's four orders on its diagonals.
    CHECK(PetHud::RingOrders[0] == 1);
    CHECK(PetHud::RingAngles[0] == doctest::Approx(-135.0f));
    CHECK(PetHud::RingAngles[3] == doctest::Approx(135.0f));
}

TEST_CASE("pet hud: a cooldown's sweep")
{
    CHECK(PetHud::cooldownShare(0, 15) == doctest::Approx(0.0f));
    CHECK(PetHud::cooldownShare(7.5f, 15) == doctest::Approx(0.5f));
    CHECK(PetHud::cooldownShare(20, 15) == doctest::Approx(1.0f));
    CHECK(PetHud::cooldownShare(5, 0) == doctest::Approx(0.0f));
}

TEST_CASE("pet hud: a solo bar key keeps its pet order through a save")
{
    GameSaveData save;
    save.mapFileName = "oute3.odm";
    Party party;
    party.seed(Party::createDefaultSeed());
    REQUIRE_FALSE(party.members().empty());
    Character &member = *party.member(0);
    member.actionBar[6] = {ActionBarSlotKind::PetCommand, 4, {}};
    member.actionBar[7] = {ActionBarSlotKind::PetCommand, 0, {}};
    save.party = party.snapshot();

    const uint64_t ticks = uint64_t(std::chrono::steady_clock::now().time_since_epoch().count());
    const std::filesystem::path path =
        std::filesystem::temp_directory_path() / ("openyamm_pet_bar_save_" + std::to_string(ticks) + ".oysav");
    std::string error;
    REQUIRE_MESSAGE(saveGameDataToPath(path, save, error), error);
    const std::optional<GameSaveData> loaded = loadGameDataFromPath(path, error);
    std::filesystem::remove(path);
    REQUIRE_MESSAGE(loaded.has_value(), error);
    CHECK(loaded->party.members.front().actionBar[6] == member.actionBar[6]);
    CHECK(loaded->party.members.front().actionBar[7] == member.actionBar[7]);
}
