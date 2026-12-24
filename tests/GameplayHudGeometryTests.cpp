#include "doctest/doctest.h"
#include "game/ui/GameplayHudArcMesh.h"
#include "game/ui/GameplayHudGeometry.h"
#include "game/ui/GameplayHudCommon.h"
#include "game/ui/GameplayBuffHud.h"
#include "game/ui/GameplayUiSkin.h"
#include "game/ui/GameplayClock.h"
#include "game/ui/GameplayPortraitGems.h"
#include "game/ui/MinimapClusterLayout.h"
#include "game/ui/RestHourglassAnimation.h"
#include "game/ui/SoloHudLayout.h"
#include "game/ui/UiLayoutManager.h"

#include <array>
#include <cmath>
#include <filesystem>
#include <fstream>
#include <limits>
#include <optional>
#include <sstream>
#include <string>
#include <unordered_map>
#include <vector>

using namespace OpenYAMM::Game;

namespace
{
std::string loadGameplayLayout(const char *pName)
{
    std::ifstream input(std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/engine/ui/gameplay" / pName);
    std::ostringstream text;
    text << input.rdbuf();
    return text.str();
}

GameplayResolvedHudLayoutElement resolveLayout(const UiLayoutManager &layouts, const std::string &id, int width,
    int height)
{
    const std::unordered_map<std::string, float> none;
    const std::optional<GameplayResolvedHudLayoutElement> rect =
        GameplayHudCommon::resolveHudLayoutElement(layouts, none, none, {}, id, width, height, 0, 0);
    REQUIRE(rect);
    return *rect;
}

// The solo action bar's grid from its layout elements, as GameplaySoloHud reads them.
SoloActionBarGrid soloBarGrid(const UiLayoutManager &layouts)
{
    const UiLayoutManager::LayoutElement *pBar = layouts.findElement("SoloActionBar");
    const UiLayoutManager::LayoutElement *pSlot = layouts.findElement("SoloActionSlot");
    const UiLayoutManager::LayoutElement *pRight = layouts.findElement("SoloActionSlotRight");
    const UiLayoutManager::LayoutElement *pBelow = layouts.findElement("SoloActionSlotBelow");
    REQUIRE(pBar != nullptr);
    REQUIRE(pSlot != nullptr);
    REQUIRE(pRight != nullptr);
    REQUIRE(pBelow != nullptr);
    return soloActionBarGrid(pBar->width, pBar->height, pSlot->width, pRight->gapX - pSlot->gapX - pSlot->width,
        pBelow->gapY - pSlot->gapY - pSlot->height, pSlot->gapX, pSlot->gapY);
}

bool intersects(const GameplayResolvedHudLayoutElement &a, const GameplayResolvedHudLayoutElement &b)
{
    return a.x < b.x + b.width && b.x < a.x + a.width && a.y < b.y + b.height && b.y < a.y + a.height;
}
}

TEST_CASE("creature inspect crops native sprite coordinates without fitting the canvas")
{
    const HudSpritePreviewQuad bitmap = actorInspectSpriteQuad(100, 50, 128, 1, 200, 300, 0, 0, 300, -60);
    CHECK(bitmap.x == 100);
    CHECK(bitmap.y == 50);
    CHECK(bitmap.width == 128);
    CHECK(bitmap.height == 128);
    CHECK(bitmap.u0 == doctest::Approx(36.0 / 200));
    CHECK(bitmap.v0 == doctest::Approx(60.0 / 300));
    CHECK(bitmap.u1 == doctest::Approx(164.0 / 200));
    CHECK(bitmap.v1 == doctest::Approx(188.0 / 300));

    // A cropped atlas retains native canvas placement: occupied origin (20,80), size (160,180).
    const HudSpritePreviewQuad atlas = actorInspectSpriteQuad(100, 50, 128, 1, 160, 180, 0, 40, 300, -60);
    CHECK(atlas.x == bitmap.x);
    CHECK(atlas.y == 70);
    CHECK(atlas.width == bitmap.width);
    CHECK(atlas.height == 108);
    CHECK(atlas.u0 == doctest::Approx((36.0 - 20) / 160));
    CHECK(atlas.v0 == 0);
    CHECK(atlas.v1 == doctest::Approx((188.0 - 80) / 180));

    const HudSpritePreviewQuad doubledUi = actorInspectSpriteQuad(200, 100, 256, 2, 160, 180, 0, 40, 300, -60);
    CHECK(doubledUi.x == atlas.x * 2);
    CHECK(doubledUi.y == atlas.y * 2);
    CHECK(doubledUi.width == atlas.width * 2);
    CHECK(doubledUi.height == atlas.height * 2);
    CHECK(doubledUi.u0 == atlas.u0);
    CHECK(doubledUi.v1 == atlas.v1);
    CHECK(actorInspectSpriteQuad(0, 0, 128, 1, 20, 20, 0, 0, 20, -60).height == 0);
}

TEST_CASE("creature inspect clock excludes closed intervals and caps stalls")
{
    GameplayActorInspectClock clock;
    CHECK(clock.update(true, 1000) == 1);
    CHECK(clock.update(true, 1016) == 17);
    CHECK(clock.update(false, 1032) == 17);
    CHECK(clock.update(true, 5000) == 17);
    CHECK(clock.update(true, 5016) == 33);
    CHECK(clock.update(true, 6000) == 65);
    clock.lastUpdateTicks = std::numeric_limits<uint32_t>::max() - 7;
    CHECK(clock.update(true, 8) == 81);
}

TEST_CASE("HUD arc mesh cache reuses unchanged meters and responds to geometry changes")
{
    HudArcMeshCache cache;
    const HudArcMeshInput full{10, 20, 100, 150, 6, 100, 160, 0, 1};
    const HudArcMesh &fullMesh = cache.get(full);
    REQUIRE_FALSE(fullMesh.vertices.empty());
    const HudArcMeshVertex *pVertices = fullMesh.vertices.data();
    CHECK(cache.get(full).vertices.data() == pVertices);

    HudArcMeshInput changed = full;
    changed.end = 0.25f;
    const HudArcMesh &partial = cache.get(changed);
    CHECK(partial.vertices.size() < fullMesh.vertices.size());
    CHECK(partial.vertices.back().u == 1);
    CHECK(partial.vertices.back().x != fullMesh.vertices.back().x);
    CHECK(cache.get(full).vertices.data() == pVertices);

    // Every field can change independently: fill, moving/resized portraits, stroke and arc direction.
    const std::array<float HudArcMeshInput::*, 9> fields = {&HudArcMeshInput::x, &HudArcMeshInput::y,
        &HudArcMeshInput::width, &HudArcMeshInput::height, &HudArcMeshInput::strokeWidth,
        &HudArcMeshInput::startDegrees, &HudArcMeshInput::sweepDegrees, &HudArcMeshInput::begin,
        &HudArcMeshInput::end};
    for (float HudArcMeshInput::*field : fields)
    {
        changed = full;
        changed.*field += field == &HudArcMeshInput::end ? -0.1f : 0.1f;
        const HudArcMesh &mesh = cache.get(changed);
        CHECK(&mesh != &fullMesh);
        CHECK(cache.get(changed).vertices.data() == mesh.vertices.data());
    }
}

TEST_CASE("HUD arc mesh cache handles animated values eviction clearing and closed rims")
{
    HudArcMeshCache cache;
    HudArcMeshInput input{10, 20, 100, 150, 6, 100, 360, 0, 1};
    const HudArcMeshVertex first = cache.get(input).vertices.front();
    CHECK(cache.get(input).vertices.front().u == 0.5f);
    CHECK(cache.get(input).vertices.back().u == 0.5f);
    for (int i = 0; i < 200; ++i)
    {
        input.x = 10 + float(i);
        const HudArcMesh &mesh = cache.get(input);
        REQUIRE_FALSE(mesh.vertices.empty());
        CHECK(mesh.vertices.front().x == doctest::Approx(first.x + i));
    }
    input.x = 10;
    CHECK(cache.get(input).vertices.front().x == first.x);
    input.end = 0;
    CHECK(cache.get(input).vertices.empty());
    CHECK(cache.get(input).indices.empty());
    cache.clear();
    input.end = 1;
    CHECK(cache.get(input).vertices.front().x == first.x);
    input.sweepDegrees = -160;
    CHECK(cache.get(input).vertices.front().u == 0);
    CHECK(cache.get(input).vertices.back().u == 1);
}

TEST_CASE("Obsidian thumb controls retain bottom placement until the party frame occupies their lane")
{
    const GameplayResolvedHudLayoutElement group{740, 360, 220, 104, 1};
    const GameplayResolvedHudLayoutElement narrowParty{340, 376, 200, 104, 1};
    CHECK(GameplayHudCommon::touchPanelVerticalOffset(group, narrowParty) == 0);
    const GameplayResolvedHudLayoutElement fullParty{340, 376, 446, 104, 1};
    const float offset = GameplayHudCommon::touchPanelVerticalOffset(group, fullParty);
    CHECK(offset < 0);
    CHECK(group.y + offset + group.height == doctest::Approx(fullParty.y - 12));
    const GameplayResolvedHudLayoutElement ornamentOverlap{790, 360, 104, 104, 1};
    CHECK(GameplayHudCommon::touchPanelVerticalOffset(ornamentOverlap, fullParty) < 0);
    GameplayResolvedHudLayoutElement alreadyClear = group;
    alreadyClear.y += offset;
    CHECK(GameplayHudCommon::touchPanelVerticalOffset(alreadyClear, fullParty) == 0);
}

TEST_CASE("the party bar of up to six members fits every screen and clears the thumb buttons")
{
    UiLayoutManager desktop;
    REQUIRE(desktop.loadLayoutText("gameplay.yml", loadGameplayLayout("gameplay.yml")));
    UiLayoutManager touch;
    REQUIRE(touch.loadLayoutText("gameplay.yml", loadGameplayLayout("gameplay.yml")));
    REQUIRE(touch.loadLayoutText("touch_controls.yml", loadGameplayLayout("touch_controls.yml")));
    REQUIRE(desktop.findElement("ObsidianPc6Face") != nullptr);
    REQUIRE(desktop.findElement("ObsidianOverlayPc6Face") != nullptr);

    // As GameplayScreenRuntime::fullSizePartyBar and partyBarFit place it; the fitted scale.
    const auto fitBar = [](const UiLayoutManager &layouts, const std::array<int, 2> &screen, size_t members,
                            float growth, bool thumbs)
    {
        const float width = float(screen[0]);
        const float height = float(screen[1]);
        const bool six = members > 5;
        const float reach = GameplayUiSkin::PartyBasebarOrnamentReach;
        GameplayResolvedHudLayoutElement bar =
            resolveLayout(layouts, "OutdoorGameplayBasebar", screen[0], screen[1]);
        const float unused = (5.0f - float(members)) * 80.0f * bar.scale;
        bar.x += unused * 0.5f - growth * bar.scale * (thumbs ? 1.0f : 0.5f);
        bar.width += growth * bar.scale - unused;
        std::vector<GameplayResolvedHudLayoutElement> panels;

        if (thumbs)
        {
            panels.push_back(resolveLayout(layouts, "OutdoorMobileSystemPanel", screen[0], screen[1]));
            panels.push_back(resolveLayout(
                layouts, six ? "OutdoorMobileStackedPanel" : "OutdoorMobileActionPanel", screen[0], screen[1]));
        }

        const GameplayHudCommon::PartyBarFit fit = GameplayHudCommon::fitPartyBar(bar, (reach + 2) * bar.scale, width,
            six ? 0.78f : 0.92f, thumbs ? &panels[0] : nullptr, thumbs ? &panels[1] : nullptr);
        bar.x = width * 0.5f + (bar.x - width * 0.5f) * fit.scale + fit.shift;
        bar.y = height + (bar.y - height) * fit.scale;
        bar.width *= fit.scale;
        bar.height *= fit.scale;
        bar.scale *= fit.scale;
        GameplayResolvedHudLayoutElement drawn = bar;
        drawn.x -= reach * bar.scale;
        drawn.width += 2 * reach * bar.scale;
        CHECK(drawn.x >= -0.01f);
        CHECK(drawn.x + drawn.width <= width + 0.01f);
        CHECK(bar.y + bar.height == doctest::Approx(height));

        for (GameplayResolvedHudLayoutElement panel : panels)
        {
            panel.y += GameplayHudCommon::touchPanelVerticalOffset(panel, bar, reach + 2);
            CHECK_FALSE(intersects(panel, drawn));
            CHECK(panel.y >= 0);
        }
        return fit.scale;
    };

    const std::array<std::array<int, 2>, 7> screens = {{{2160, 1080}, {2400, 1080}, {2520, 1080}, {1920, 1080},
        {2560, 1600}, {2048, 1536}, {1280, 720}}};

    for (const std::array<int, 2> &screen : screens)
    {
        for (size_t members = 1; members <= 6; ++members)
        {
            for (float growth : {0.0f, 100.0f})
            {
                CAPTURE(screen[0]);
                CAPTURE(screen[1]);
                CAPTURE(members);
                CAPTURE(growth);
                CHECK(fitBar(desktop, screen, members, growth, false) >= 0.78f);
                CHECK(fitBar(touch, screen, members, growth, true) >= 0.78f);
            }
        }
    }

    // The approved sizes: five with pets at 4:3, and six without, at full size on a desktop; six at full size on
    // phones, beside Cast above Attack.
    CHECK(fitBar(desktop, {1440, 1080}, 5, 100, false) == 1.0f);
    CHECK(fitBar(desktop, {1440, 1080}, 6, 0, false) == 1.0f);
    CHECK(fitBar(touch, {2160, 1080}, 6, 0, true) == 1.0f);
    CHECK(fitBar(touch, {2400, 1080}, 6, 100, true) == 1.0f);
}

TEST_CASE("solo action bar on touch screens lies clear of every thumb control")
{
    // Desktop: the column of keys 1-0 down the left edge, unchanged.
    UiLayoutManager desktop;
    REQUIRE(desktop.loadLayoutText("gameplay.yml", loadGameplayLayout("gameplay.yml")));
    const SoloActionBarGrid column = soloBarGrid(desktop);
    CHECK(column.columns == 1);
    CHECK(column.rows == 10);

    // Touch: gameplay.yml with the touch supplement over it, as GameplayUiController loads them on Android.
    UiLayoutManager touch;
    REQUIRE(touch.loadLayoutText("gameplay.yml", loadGameplayLayout("gameplay.yml")));
    REQUIRE(touch.loadLayoutText("touch_controls.yml", loadGameplayLayout("touch_controls.yml")));
    const SoloActionBarGrid grid = soloBarGrid(touch);
    CHECK(grid.columns == 5);
    CHECK(grid.rows == 2);

    // Phones at 2:1, 20:9, 21:9 and 16:9, tablets at 16:10 and 4:3, a small 16:9 screen.
    const std::array<std::array<int, 2>, 7> screens = {{{2160, 1080}, {2400, 1080}, {2520, 1080}, {1920, 1080},
        {2560, 1600}, {2048, 1536}, {1280, 720}}};
    // Each thumb control with the group it lifts with.
    const std::array<std::array<const char *, 2>, 8> controls = {{
        {"OutdoorMobileSystemPanel", "OutdoorMobileSystemPanel"},
        {"OutdoorMobileButtonPause", "OutdoorMobileSystemPanel"},
        {"OutdoorMobileButtonInventory", "OutdoorMobileSystemPanel"},
        {"OutdoorMobileInspectButton", "OutdoorMobileSystemPanel"},
        {"OutdoorMobileActionPanel", "OutdoorMobileActionPanel"},
        {"OutdoorMobileButtonAttack", "OutdoorMobileActionPanel"},
        {"OutdoorMobileButtonCast", "OutdoorMobileActionPanel"},
        {"OutdoorMobileButtonQuickCast", "OutdoorMobileActionPanel"}}};
    for (const std::array<int, 2> &screen : screens)
    {
        CAPTURE(screen[0]);
        CAPTURE(screen[1]);
        const GameplayResolvedHudLayoutElement bar = resolveLayout(touch, "SoloActionBar", screen[0], screen[1]);
        // Inside the screen, two units above its edge: the runtime's shrink-to-fit leaves it at full size.
        CHECK(bar.x >= 0);
        CHECK(bar.x + bar.width <= float(screen[0]));
        CHECK(bar.y + bar.height <= float(screen[1]) - 2 * bar.scale + 0.01f);
        // Keys at least 40 units of the 480-high reference.
        CHECK(grid.slot * bar.scale >= 40.0f * float(screen[1]) / 480.0f - 0.01f);

        for (const std::array<const char *, 2> &control : controls)
        {
            CAPTURE(control[0]);
            GameplayResolvedHudLayoutElement rect = resolveLayout(touch, control[0], screen[0], screen[1]);
            // The runtime's lift of the groups over the bar (GameplayScreenRuntime::resolveHudLayoutElement).
            const GameplayResolvedHudLayoutElement panel = resolveLayout(touch, control[1], screen[0], screen[1]);
            rect.y += GameplayHudCommon::touchPanelVerticalOffset(panel, bar);
            CHECK_FALSE(intersects(rect, bar));
            CHECK(rect.y >= 0);
        }
    }

    // The status line moves above the bar at the bottom centre and stays put beside the desktop column.
    const SoloHudRect line{795, 980, 744, 58};
    CHECK(soloStatusLineTop(line, {819, 973, 522, 225}, 13.5f) == doctest::Approx(973 - 13.5f - 58));
    CHECK(soloStatusLineTop(line, {17, 213, 115, 860}, 13.5f) == line.y);
}

TEST_CASE("Obsidian rest hourglass drains then turns without resetting its painted orientation")
{
    namespace Atlas = RestHourglassAtlas;
    CHECK(restHourglassFrame(0).sandFrame == 0);
    CHECK(restHourglassFrame(4).sandFrame == (Atlas::framesPerOrientation - 1) / 2);
    CHECK(restHourglassFrame(8).sandFrame == Atlas::framesPerOrientation - 1);
    CHECK(restHourglassFrame(8.5f).sandFrame == Atlas::framesPerOrientation - 1);
    CHECK(restHourglassFrame(8.5f).frameRotationRadians == doctest::Approx(std::numbers::pi_v<float> / 2));
    CHECK(restHourglassFrame(9).sandFrame == Atlas::framesPerOrientation);
    CHECK(restHourglassFrame(9).frameRotationRadians == doctest::Approx(std::numbers::pi_v<float>));
    CHECK(restHourglassFrame(9).sandRotationRadians == 0);
    CHECK(restHourglassFrame(17).sandFrame == 2 * Atlas::framesPerOrientation - 1);
    CHECK(restHourglassFrame(18).sandFrame == 0);
    CHECK(restHourglassFrame(18).frameRotationRadians == 0);
    for (int i = 0; i <= 360; ++i)
    {
        const float seconds = float(i) / 20.0f;
        const RestHourglassFrame pose = restHourglassFrame(seconds);
        REQUIRE(pose.sandFrame >= 0);
        REQUIRE(pose.sandFrame < 2 * Atlas::framesPerOrientation);
        CHECK(pose.sandFrame == restHourglassFrame(seconds + 180).sandFrame);
    }
    CHECK(restHourglassFrame(-1).sandFrame == 0);
    CHECK(restHourglassFrame(std::numeric_limits<float>::quiet_NaN()).sandFrame == 0);
    // The crop has the same pivot as the frame; padded cells stay inside the atlas.
    CHECK(2 * Atlas::cropX + Atlas::cropWidth == Atlas::canvasWidth);
    CHECK(2 * Atlas::cropY + Atlas::cropHeight == Atlas::canvasHeight);
    CHECK(2 * Atlas::framesPerOrientation <= Atlas::columns * Atlas::rows);
}

TEST_CASE("Obsidian portrait arcs fill upward on opposite sides and preserve stroke thickness")
{
    for (const float amount : {0.0f, 0.001f, 0.25f, 0.5f, 0.75f, 1.0f})
    {
        const auto left = hudArcCrossSection(30.2f, 38.4f, 100 + 160 * amount, 4.6f);
        const auto right = hudArcCrossSection(30.2f, 38.4f, 80 - 160 * amount, 4.6f);
        CHECK(left.innerX == doctest::Approx(-right.innerX));
        CHECK(left.outerX == doctest::Approx(-right.outerX));
        CHECK(left.innerY == doctest::Approx(right.innerY));
        CHECK(left.outerY == doctest::Approx(right.outerY));
        CHECK(std::hypot(left.outerX - left.innerX, left.outerY - left.innerY) == doctest::Approx(4.6f));
        CHECK(left.innerX < 0);
        CHECK(right.innerX > 0);
    }
    const auto emptyEnd = hudArcCrossSection(30.2f, 38.4f, 100, 4.6f);
    const auto fullEnd = hudArcCrossSection(30.2f, 38.4f, 260, 4.6f);
    CHECK(emptyEnd.innerY > 0);
    CHECK(fullEnd.innerY < 0);
}

TEST_CASE("Obsidian arc ranges handle empty tiny full and damage-only intervals")
{
    CHECK(hudArcRange(160, 0, 0).segments == 0);
    CHECK(hudArcRange(160, 0, -1).segments == 0);
    CHECK(hudArcRange(160, 0.8f, 0.2f).segments == 0);
    CHECK(hudArcRange(160, 0, 0.001f).segments == 1);
    CHECK(hudArcRange(-160, 0, 1).segments == 48);
    CHECK(hudArcRange(360, 0, 1).segments == 108);
    const auto full = hudArcRange(160, -1, 2);
    CHECK(full.begin == 0);
    CHECK(full.end == 1);
    CHECK(full.segments == 48);
    const auto damage = hudArcRange(160, 0.25f, 0.5f);
    CHECK(damage.begin == 0.25f);
    CHECK(damage.end == 0.5f);
    CHECK(damage.segments == 12);
    CHECK(hudArcRange(std::numeric_limits<float>::quiet_NaN(), 0, 1).segments == 0);
}

TEST_CASE("Obsidian arc antialiasing retains stroke coverage with a screen pixel fringe")
{
    for (const float stroke : {0.0f, 0.25f, 0.425f, 0.85f, 1.0f, 1.5f, 2.8f, 4.6f, 9.2f, 36.8f})
    {
        const HudArcEdgeProfile edge = hudArcEdgeProfile(stroke);
        CAPTURE(stroke);
        CHECK(edge.outerWidth - edge.coreWidth == doctest::Approx(2.0f));
        // Core coverage plus the two triangular edge ramps equals the requested stroke width.
        CHECK((edge.coreWidth + 1) * edge.coreOpacity == doctest::Approx(stroke));
        CHECK(edge.coreWidth >= 0);
        for (const float angle : {0.0f, 45.0f, 90.0f, 145.0f, 180.0f, 260.0f, 360.0f})
        {
            const HudArcCrossSection outer = hudArcCrossSection(30.2f, 38.4f, angle, edge.outerWidth);
            const HudArcCrossSection core = hudArcCrossSection(30.2f, 38.4f, angle, edge.coreWidth);
            CHECK(std::hypot(outer.outerX - core.outerX, outer.outerY - core.outerY) == doctest::Approx(1.0f));
            CHECK(std::hypot(outer.innerX - core.innerX, outer.innerY - core.innerY) == doctest::Approx(1.0f));
        }
    }
}

TEST_CASE("Obsidian minimap and rest clocks share midnight noon and rounding rules")
{
    CHECK(formatGameplayClock(0) == "12:00 am");
    CHECK(formatGameplayClock(-1) == "12:00 am");
    CHECK(formatGameplayClock(570) == "9:30 am");
    CHECK(formatGameplayClock(719) == "11:59 am");
    CHECK(formatGameplayClock(720) == "12:00 pm");
    CHECK(formatGameplayClock(1439) == "11:59 pm");
    CHECK(formatGameplayClock(1439.6f) == "12:00 am");
    CHECK(formatGameplayClock(1440 + 570) == "9:30 am");
}

TEST_CASE("circular minimap clips crossing lines with both endpoints outside")
{
    float x0 = -20, y0 = 3, x1 = 20, y1 = 3;
    REQUIRE(clipHudLineToCircle(0, 0, 5, x0, y0, x1, y1));
    CHECK(x0 == doctest::Approx(-4));
    CHECK(x1 == doctest::Approx(4));
    CHECK(y0 == 3);
    CHECK(y1 == 3);
    CHECK_FALSE(clipHudLineToCircle(0, 20, 5, x0, y0, x1, y1));
}

TEST_CASE("circular minimap retains interior and degenerate lines and rejects tangents")
{
    float x0 = 1, y0 = 2, x1 = 3, y1 = 2;
    REQUIRE(clipHudLineToCircle(0, 0, 5, x0, y0, x1, y1));
    CHECK(x0 == 1);
    CHECK(x1 == 3);
    x1 = x0;
    CHECK(clipHudLineToCircle(0, 0, 5, x0, y0, x1, y1));
    x0 = -6; x1 = 6; y0 = y1 = 5;
    CHECK_FALSE(clipHudLineToCircle(0, 0, 5, x0, y0, x1, y1));
}

TEST_CASE("Obsidian buffs sort all active effects by expiry with stable ties")
{
    Party party;
    Party::Snapshot snapshot = party.snapshot();
    for (size_t i = 0; i < PartyBuffCount; ++i)
    {
        snapshot.partyBuffs[i].remainingSeconds = 100 + float(PartyBuffCount - i);
    }
    party.restoreSnapshot(snapshot);
    const auto buffs = sortedGameplayBuffs(party);
    REQUIRE(buffs.size() == PartyBuffCount);
    CHECK(buffs.front() == PartyBuffId::GuardianAngel);
    CHECK(buffs.back() == PartyBuffId::TorchLight);
    snapshot.partyBuffs[0].remainingSeconds = 1;
    snapshot.partyBuffs[1].remainingSeconds = 1;
    snapshot.partyBuffs[2].remainingSeconds = 0;
    party.restoreSnapshot(snapshot);
    const auto updated = sortedGameplayBuffs(party);
    REQUIRE(updated.size() == PartyBuffCount - 1);
    CHECK(updated[0] == PartyBuffId::TorchLight);
    CHECK(updated[1] == PartyBuffId::WizardEye);
    CHECK(std::find(updated.begin(), updated.end(), PartyBuffId::FeatherFall) == updated.end());
}

TEST_CASE("Obsidian ordinary party buffs keep their panels or movement indicators even near expiry")
{
    Party party;
    Party::Snapshot snapshot = party.snapshot();
    for (size_t i = 0; i < PartyBuffCount; ++i)
    {
        snapshot.partyBuffs[i].remainingSeconds = 1;
        const GameplayBuffHudDefinition &definition = GameplayBuffHudDefinitions[i];
        if (i == size_t(PartyBuffId::Fly) || i == size_t(PartyBuffId::WaterWalk) || i == size_t(PartyBuffId::Levitate)
            || i == size_t(PartyBuffId::FleetFoot) || i == size_t(PartyBuffId::LavaWalk)
            || i == size_t(PartyBuffId::GuardianAngel))
        {
            CHECK(definition.presentation == GameplayBuffPresentation::Movement);
            CHECK(gameplayBuffPanelLayoutId(definition.presentation) == nullptr);
        }
        else
        {
            CHECK(gameplayBuffPanelLayoutId(definition.presentation) != nullptr);
        }
        CHECK(definition.pIcon != nullptr);
    }
    party.restoreSnapshot(snapshot);
    CHECK(sortedGameplayBuffs(party).size() == PartyBuffCount);
    CHECK(sortedGameplaySpecialBuffs(party).empty());
    CHECK(gameplayBuffPanelLayoutId(GameplayBuffPresentation::Special) == nullptr);
}

TEST_CASE("Obsidian shows Guardian Angel beside the active movement indicators")
{
    const auto buffs = [](const Party &party)
    {
        std::vector<PartyBuffId> result;
        for (const GameplayMovementIndicator &indicator : gameplayMovementIndicators(party))
        {
            result.push_back(indicator.buff);
        }
        return result;
    };
    Party party;
    CHECK(buffs(party).empty());
    Party::Snapshot snapshot = party.snapshot();
    snapshot.partyBuffs[size_t(PartyBuffId::Levitate)].remainingSeconds = 60;
    snapshot.partyBuffs[size_t(PartyBuffId::WaterWalk)].remainingSeconds = 60;
    snapshot.partyBuffs[size_t(PartyBuffId::WaterWalk)].spellId = spellIdValue(SpellId::Levitate);
    party.restoreSnapshot(snapshot);
    // Levitate's own Water Walk shows only as Levitate.
    CHECK(buffs(party) == std::vector<PartyBuffId>{PartyBuffId::Levitate});
    snapshot.partyBuffs[size_t(PartyBuffId::Fly)].remainingSeconds = 60;
    snapshot.partyBuffs[size_t(PartyBuffId::WaterWalk)].spellId = spellIdValue(SpellId::WaterWalk);
    snapshot.partyBuffs[size_t(PartyBuffId::FleetFoot)].remainingSeconds = 60;
    snapshot.partyBuffs[size_t(PartyBuffId::GuardianAngel)].remainingSeconds = 60;
    party.restoreSnapshot(snapshot);
    CHECK(buffs(party) == std::vector<PartyBuffId>{
        PartyBuffId::Fly, PartyBuffId::Levitate, PartyBuffId::WaterWalk, PartyBuffId::FleetFoot,
        PartyBuffId::GuardianAngel});
    const GameplayMovementIndicator *pAngel = findGameplayMovementIndicator("OutdoorGuardianAngelBuffIcon");
    REQUIRE(pAngel != nullptr);
    CHECK(pAngel->buff == PartyBuffId::GuardianAngel);
    CHECK(pAngel->pAnimation == nullptr);
    snapshot.partyBuffs[size_t(PartyBuffId::GuardianAngel)].remainingSeconds = 0;
    party.restoreSnapshot(snapshot);
    CHECK_FALSE(pAngel->visible(party));
}

TEST_CASE("Obsidian vertical meters and damage trails remain anchored at the bottom")
{
    const GameplayResolvedHudLayoutElement track = {10, 20, 5, 60, 1};
    const auto half = GameplayUiSkin::meterSegment(track, 0, 0.5f, true);
    CHECK(half.x == 10);
    CHECK(half.y == 50);
    CHECK(half.width == 5);
    CHECK(half.height == 30);
    const auto trail = GameplayUiSkin::meterSegment(track, 0.25f, 0.5f, true);
    CHECK(trail.y == half.y);
    CHECK(trail.height == 15);
    CHECK(GameplayUiSkin::meterSegment(track, 0, 0, true).height == 0);
    CHECK(GameplayUiSkin::meterSegment(track, 0, 2, true).y == track.y);
    CHECK(GameplayUiSkin::meterSegment(track, 0.8f, 0.1f, true).height == 0);
    const auto horizontal = GameplayUiSkin::meterSegment({10, 20, 60, 5, 1}, 0, 0.5f, false);
    CHECK(horizontal.x == 10);
    CHECK(horizontal.width == 30);
    CHECK(horizontal.height == 5);
}

TEST_CASE("Obsidian skull effects retain the legacy desktop spell meanings")
{
    const auto definition = [](PartyBuffId id) -> const GameplayBuffHudDefinition &
    {
        return GameplayBuffHudDefinitions[size_t(id)];
    };
    CHECK(definition(PartyBuffId::TorchLight).pLayer == &GameplayBuffHudTorch);
    CHECK(definition(PartyBuffId::WizardEye).pLayer == &GameplayBuffHudNearEye);
    CHECK(definition(PartyBuffId::FeatherFall).pLayer == &GameplayBuffHudClouds);
    CHECK(definition(PartyBuffId::Stoneskin).pLayer == &GameplayBuffHudStone);
    CHECK(definition(PartyBuffId::GuardianAngel).pLayer == nullptr);
    CHECK(definition(PartyBuffId::DayOfGods).pLayer == &GameplayBuffHudHalo);
    CHECK(definition(PartyBuffId::ProtectionFromMagic).pLayer == &GameplayBuffHudGarland);
    CHECK(definition(PartyBuffId::Stoneskin).presentation == GameplayBuffPresentation::Skull);
    CHECK(GameplayBuffHudTorch.pass == GameplayBuffHudLayerPass::Underlay);
    CHECK(GameplayBuffHudClouds.pass == GameplayBuffHudLayerPass::Underlay);
    CHECK(GameplayBuffHudStone.pass == GameplayBuffHudLayerPass::Base);
    CHECK(definition(PartyBuffId::Fly).pLayer == nullptr);
    CHECK(definition(PartyBuffId::WaterWalk).pLayer == nullptr);
    CHECK(definition(PartyBuffId::Invisibility).pLayer == nullptr);
    CHECK_FALSE(definition(PartyBuffId::Invisibility).cornerBadge);
    CHECK(definition(PartyBuffId::DetectLife).pLayer == &GameplayBuffHudFarEye);
}

TEST_CASE("Obsidian atlas regions and corner badges stay inside their panels")
{
    for (const GameplayBuffHudDefinition &definition : GameplayBuffHudDefinitions)
    {
        CAPTURE(definition.pName);
        if (definition.pLayer != nullptr)
        {
            const GameplayBuffHudLayer &layer = *definition.pLayer;
            CHECK(layer.uv.x >= 0);
            CHECK(layer.uv.y >= 0);
            CHECK(layer.uv.width > 0);
            CHECK(layer.uv.height > 0);
            CHECK(layer.uv.x + layer.uv.width <= 1);
            CHECK(layer.uv.y + layer.uv.height <= 1);
            CHECK(layer.placement.x >= 0);
            CHECK(layer.placement.y >= 0);
            CHECK(layer.placement.width > 0);
            CHECK(layer.placement.height > 0);
            CHECK(layer.placement.x + layer.placement.width <= 128);
            CHECK(layer.placement.y + layer.placement.height <= 128);
        }
        else
        {
            CHECK(definition.badgeX >= 0);
            CHECK(definition.badgeY >= 0);
            CHECK(definition.badgeX + 12 <= 60);
            CHECK(definition.badgeY + 12 <= 60);
        }
    }
}

TEST_CASE("Obsidian health bands follow the 66 and 33 percent thresholds")
{
    using GameplayUiSkin::HealthBand;
    CHECK(GameplayUiSkin::healthBand(1.0f) == HealthBand::High);
    CHECK(GameplayUiSkin::healthBand(0.66f) == HealthBand::High);
    CHECK(GameplayUiSkin::healthBand(0.659f) == HealthBand::Middle);
    CHECK(GameplayUiSkin::healthBand(0.5f) == HealthBand::Middle);
    CHECK(GameplayUiSkin::healthBand(0.331f) == HealthBand::Middle);
    CHECK(GameplayUiSkin::healthBand(0.33f) == HealthBand::Low);
    CHECK(GameplayUiSkin::healthBand(0.2f) == HealthBand::Low);
    CHECK(GameplayUiSkin::healthBand(0.0f) == HealthBand::Low);
}

TEST_CASE("Portrait counter gems light per point, half for half a point, and lap past their count")
{
    using OpenYAMM::Game::PortraitCounter;
    using OpenYAMM::Game::PortraitCounterKind;
    using OpenYAMM::Game::PortraitGemFill;
    using OpenYAMM::Game::portraitGemFills;

    PortraitCounter combo;
    combo.kind = PortraitCounterKind::ComboPoints;
    combo.pips = 5;
    combo.amount = 3.5;
    const std::vector<PortraitGemFill> half = portraitGemFills(combo);
    REQUIRE_EQ(half.size(), 5);
    CHECK_EQ(half[2], PortraitGemFill{1, false});
    CHECK_EQ(half[3], PortraitGemFill{0.5f, false});
    CHECK_EQ(half[4], PortraitGemFill{0, false});
    combo.amount = 5;
    CHECK_EQ(portraitGemFills(combo)[4], PortraitGemFill{1, false});

    PortraitCounter stacks;
    stacks.kind = PortraitCounterKind::Stacks;
    stacks.pips = 10;
    stacks.amount = 7;
    CHECK_EQ(portraitGemFills(stacks)[6], PortraitGemFill{1, false});
    CHECK_EQ(portraitGemFills(stacks)[7], PortraitGemFill{0, false});
    stacks.amount = 10;
    CHECK_EQ(portraitGemFills(stacks)[9], PortraitGemFill{1, false});
    // Past ten every gem stays lit and the first four turn pale gold.
    stacks.amount = 14;
    const std::vector<PortraitGemFill> lap = portraitGemFills(stacks);
    CHECK_EQ(lap[3], PortraitGemFill{1, true});
    CHECK_EQ(lap[4], PortraitGemFill{1, false});
    CHECK_EQ(lap[9], PortraitGemFill{1, false});
    stacks.amount = 25;
    CHECK_EQ(portraitGemFills(stacks)[9], PortraitGemFill{1, true});

    CHECK(portraitGemFills(PortraitCounter{}).empty());
}

TEST_CASE("Portrait counter gems hug the HP arc and stay on their own side of the gap between portraits")
{
    // ObsidianPcN: the HP arc's centre line is 60.4 x 76.8 around the slot's x 39, stroke 4.6; slots are 80 apart,
    // so this HP arc's outer edge is at x -32.5 from this centre and the left neighbour's mana arc ends at
    // -80 + 30.2 + 2.3 = -47.5: the gems stay right of the middle, -40.
    for (int pips : {5, 10})
    {
        const std::vector<OpenYAMM::Game::PortraitGemPlace> places =
            OpenYAMM::Game::portraitGemPlaces(pips, 0, 0, 30.2f, 38.4f, 4.6f);
        REQUIRE_EQ(places.size(), size_t(pips));
        for (const OpenYAMM::Game::PortraitGemPlace &place : places)
        {
            CHECK_GT(place.x - place.radius, -40.0f);
            CHECK_LT(place.x + place.radius, 0.0f);
            // Clear of the HP arc's outer edge: outside the ellipse grown by half the stroke.
            const float inner = std::hypot(place.x / (30.2f + 2.3f), place.y / (38.4f + 2.3f));
            const float reach = 1 + place.radius / 40.7f;
            CHECK_GT(inner, reach * 0.99f);
        }
        CHECK_GT(places.front().y, places.back().y);
    }
}

TEST_CASE("HUD size groups scale their elements and children from the same corner and leave the screens alone")
{
    UiLayoutManager layouts;
    REQUIRE(layouts.loadLayoutText("gameplay.yml", loadGameplayLayout("gameplay.yml")));
    const std::unordered_map<std::string, float> none;
    HudScaleFactors factors;
    factors.factors[size_t(HudScaleGroup::Hud)] = 0.5f;
    factors.factors[size_t(HudScaleGroup::Minimap)] = 1.5f;
    factors.factors[size_t(HudScaleGroup::PartyBar)] = 0.75f;
    const auto resolve = [&](const HudScaleFactors &with, const std::string &id)
    {
        const std::optional<GameplayResolvedHudLayoutElement> rect =
            GameplayHudCommon::resolveHudLayoutElement(layouts, none, none, with, id, 1600, 900, 0, 0);
        REQUIRE(rect);
        return *rect;
    };

    // The minimap and the minimap inside it grow by half, still right-anchored at the same distance in their units.
    const GameplayResolvedHudLayoutElement frame = resolve({}, "OutdoorMinimapFrame");
    const GameplayResolvedHudLayoutElement bigFrame = resolve(factors, "OutdoorMinimapFrame");
    CHECK(bigFrame.scale == doctest::Approx(frame.scale * 1.5f));
    CHECK(bigFrame.width == doctest::Approx(frame.width * 1.5f));
    CHECK(1600 - (bigFrame.x + bigFrame.width) == doctest::Approx((1600 - (frame.x + frame.width)) * 1.5f));
    CHECK(resolve(factors, "OutdoorMinimap").width == doctest::Approx(resolve({}, "OutdoorMinimap").width * 1.5f));

    // The party bar keeps its bottom edge; the top bar follows nothing but its own group (1 here).
    const GameplayResolvedHudLayoutElement basebar = resolve(factors, "OutdoorGameplayBasebar");
    CHECK(basebar.scale == doctest::Approx(resolve({}, "OutdoorGameplayBasebar").scale * 0.75f));
    CHECK(basebar.y + basebar.height == doctest::Approx(900.0f));
    CHECK(resolve(factors, "OutdoorTopBar").width == doctest::Approx(resolve({}, "OutdoorTopBar").width));
    CHECK(resolve(factors, "CombatLogPanel").scale == doctest::Approx(resolve({}, "CombatLogPanel").scale * 0.5f));

    // A child with its own scale limits (the status line over the party bar) keeps its group's size.
    CHECK(resolve(factors, "OutdoorGameplayStatusBar").scale
          == doctest::Approx(resolve({}, "OutdoorGameplayStatusBar").scale * 0.75f));

    // The fullscreen screens' basebar is in no group.
    CHECK(resolve(factors, "OutdoorBasebar").width == doctest::Approx(resolve({}, "OutdoorBasebar").width));
}

TEST_CASE("The minimap cluster's plate, studs, medallions and tags keep clear of each other and the zoom buttons")
{
    using MinimapCluster::Rect;
    const auto overlaps = [](const Rect &a, const Rect &b)
    {
        return a.x < b.x + b.width && b.x < a.x + a.width && a.y < b.y + b.height && b.y < a.y + a.height;
    };
    const auto circlesApart = [](const Rect &a, const Rect &b)
    {
        return std::hypot(a.centerX() - b.centerX(), a.centerY() - b.centerY()) >= (a.width + b.width) * 0.5f;
    };
    const Rect plate = MinimapCluster::ledger();
    const float plateBottom = plate.y + plate.height;
    // The zoom buttons (OutdoorMinimapZoomOut, OutdoorMinimapZoomIn in gameplay.yml) and their plates.
    const Rect zoomOut = {9.336364f - 1.07f, 86 - 1.07f, 14.93f, 14.93f};
    const Rect zoomIn = {103.836364f - 1.07f, 86 - 1.07f, 14.93f, 14.93f};

    // The time sits centred over the map, the diamonds clear of it, gold and food clear of the diamonds.
    const Rect time = MinimapCluster::timeSegment();
    CHECK(time.centerX() == doctest::Approx(MinimapCluster::CenterX));
    const float divider = MinimapCluster::LedgerDividerOffset - MinimapCluster::LedgerDividerSize * 0.5f;
    CHECK(MinimapCluster::goldSegment().x + MinimapCluster::goldSegment().width
        <= MinimapCluster::CenterX - divider - MinimapCluster::LedgerDividerSize);
    CHECK(MinimapCluster::foodSegment().x >= MinimapCluster::CenterX + divider + MinimapCluster::LedgerDividerSize);
    CHECK(MinimapCluster::goldSegment().x >= plate.x);
    CHECK(MinimapCluster::foodSegment().x + MinimapCluster::foodSegment().width <= plate.x + plate.width);

    for (size_t i = 0; i < MinimapCluster::CommandCount; ++i)
    {
        const Rect stud = MinimapCluster::commandStud(i);
        CAPTURE(i);
        CHECK(stud.y >= plateBottom);
        CHECK(circlesApart(stud, zoomIn));
        // Outside the map circle, clear of the next stud.
        CHECK(std::hypot(stud.centerX() - MinimapCluster::CenterX, stud.centerY() - MinimapCluster::CenterY)
            - stud.width * 0.5f >= MinimapCluster::MapRadius);
        if (i + 1 < MinimapCluster::CommandCount)
        {
            CHECK(circlesApart(stud, MinimapCluster::commandStud(i + 1)));
        }
        const Rect icon = MinimapCluster::commandIcon(i);
        CHECK(icon.centerX() == doctest::Approx(stud.centerX()));
        CHECK(icon.centerY() == doctest::Approx(stud.centerY()));
    }

    // The full hit boxes on the lower arc stay separate even when some buttons are hidden.
    for (size_t count = 1; count <= 3; ++count)
    {
        for (size_t slot = 0; slot < count; ++slot)
        {
            const Rect button = MinimapCluster::lowerButton(slot, count, 26.0f);
            const Rect mirror = MinimapCluster::lowerButton(count - 1 - slot, count, 26.0f);
            CHECK(button.centerX() + mirror.centerX() == doctest::Approx(2 * MinimapCluster::CenterX));
            CHECK(button.centerY() == doctest::Approx(mirror.centerY()));
            CHECK(std::hypot(button.centerX() - MinimapCluster::CenterX, button.centerY() - MinimapCluster::CenterY)
                == doctest::Approx(MinimapCluster::MapRadius + 14.0f));
            CHECK_FALSE(overlaps(button, zoomOut));
            CHECK_FALSE(overlaps(button, zoomIn));
            if (slot > 0)
            {
                CHECK(button.x + button.width <= MinimapCluster::lowerButton(slot - 1, count, 26.0f).x);
            }
        }
    }

    const Rect skull = MinimapCluster::skullMedallion();
    const Rect hero = MinimapCluster::heroMedallion();
    // The skull's top 2.5 units under the plate (the user asked for the medallions high up), the doll under it.
    CHECK(skull.y - plateBottom == doctest::Approx(2.5f).epsilon(0.05));
    CHECK(circlesApart(skull, hero));
    CHECK(circlesApart(hero, zoomOut));
    CHECK_FALSE(overlaps(MinimapCluster::medallionTag(skull), hero));
    CHECK_FALSE(overlaps(MinimapCluster::medallionTag(hero), zoomOut));
    CHECK(MinimapCluster::medallionTag(skull).y + MinimapCluster::medallionTag(skull).height <= hero.y);

    // The movement indicators line up leftward from the plate, centred on it, without touching it.
    const Rect first = MinimapCluster::movementIndicator(0);
    const Rect second = MinimapCluster::movementIndicator(1);
    CHECK(first.x + first.width <= plate.x);
    CHECK(first.centerY() == doctest::Approx(plate.centerY()));
    CHECK(second.x + second.width <= first.x);
    CHECK_FALSE(overlaps(first, skull));
}

TEST_CASE("a texture's opaque bounds are measured once, in logical pixels, and kept on the texture")
{
    // 4 x 4 physical pixels with alpha in columns 1-2 of rows 1-3.
    GameplayHudTextureData texture = {};
    texture.physicalWidth = 4;
    texture.physicalHeight = 4;
    texture.bgraPixels.assign(4 * 4 * 4, 0);
    for (int y = 1; y <= 3; ++y)
    {
        for (int x = 1; x <= 2; ++x)
        {
            texture.bgraPixels[size_t(y * 4 + x) * 4 + 3] = 255;
        }
    }

    int width = 0;
    int height = 0;
    int minX = 0;
    int minY = 0;
    int maxX = 0;
    int maxY = 0;

    SUBCASE("x1")
    {
        texture.width = 4;
        texture.height = 4;
        REQUIRE(GameplayHudCommon::tryGetOpaqueHudTextureBounds(
            texture, OpenYAMM::Engine::AssetScaleTier::X1, width, height, minX, minY, maxX, maxY));
        CHECK(width == 4);
        CHECK(height == 4);
        CHECK(minX == 1);
        CHECK(minY == 1);
        CHECK(maxX == 2);
        CHECK(maxY == 3);
        REQUIRE(texture.opaqueBounds.has_value());

        // The second call reads the kept bounds: a pixel changed behind them does not move them.
        texture.bgraPixels[3] = 255;
        REQUIRE(GameplayHudCommon::tryGetOpaqueHudTextureBounds(
            texture, OpenYAMM::Engine::AssetScaleTier::X1, width, height, minX, minY, maxX, maxY));
        CHECK(minX == 1);
        CHECK(minY == 1);
    }

    SUBCASE("x2 halves the physical bounds")
    {
        texture.width = 2;
        texture.height = 2;
        REQUIRE(GameplayHudCommon::tryGetOpaqueHudTextureBounds(
            texture, OpenYAMM::Engine::AssetScaleTier::X2, width, height, minX, minY, maxX, maxY));
        CHECK(width == 2);
        CHECK(minX == 0);
        CHECK(minY == 0);
        CHECK(maxX == 1);
        CHECK(maxY == 1);
    }
}

TEST_CASE("a popup too tall for the screen widens only as far as its text needs")
{
    std::vector<float> asked;
    // 12000 square units of text: the wider the popup, the shorter.
    const auto heightAt = [&asked](float extraWidth)
    {
        asked.push_back(extraWidth);
        return 12000.0f / (100.0f + extraWidth);
    };

    GameplayHudCommon::PopupFit fit = GameplayHudCommon::widenPopupToFit(120.0f, 90.0f, heightAt);
    CHECK_EQ(fit.extraWidth, 0.0f);
    CHECK_EQ(fit.height, 120.0f);
    CHECK_EQ(asked.size(), 1);

    fit = GameplayHudCommon::widenPopupToFit(90.0f, 90.0f, heightAt);
    CHECK_EQ(fit.extraWidth, 40.0f);
    CHECK(fit.height <= 90.0f);
    CHECK_EQ(asked.back(), fit.extraWidth);

    // Too tall at any width: the whole width, and no search past it.
    fit = GameplayHudCommon::widenPopupToFit(10.0f, 90.0f, heightAt);
    CHECK_EQ(fit.extraWidth, 90.0f);
    CHECK_EQ(asked.back(), 90.0f);

    // A popup already wider than the screen stays as it is.
    fit = GameplayHudCommon::widenPopupToFit(10.0f, -5.0f, heightAt);
    CHECK_EQ(fit.extraWidth, 0.0f);
}

// The journal's German buttons lost their last letters ("Schließe"): a longer translation shrinks to its place.
TEST_CASE("a label too long for its place shrinks and one that fits keeps its scale")
{
    // Fits: the label's own scale, exactly.
    CHECK_EQ(GameplayHudCommon::fittedTextScale(100.0f, 0.4f, 60.0f, 1.875f, 0.5f), 0.4f);
    // Too long: no wider than its place, and never below the smallest share.
    const float fitted = GameplayHudCommon::fittedTextScale(200.0f, 0.4f, 60.0f, 1.875f, 0.5f);
    CHECK_LT(fitted, 0.4f);
    CHECK_LE(200.0f * fitted, 60.01f);
    CHECK_EQ(GameplayHudCommon::fittedTextScale(1000.0f, 0.4f, 60.0f, 1.875f, 0.5f), doctest::Approx(0.2f));
    // Just below a whole font scale a bitmap font snaps up to it and would be cut again: clear of the snap.
    CHECK_LT(GameplayHudCommon::fittedTextScale(105.0f, 1.0f, 100.0f, 2.0f, 0.5f) * 2.0f, 1.9f);
}

// OY-205: the skill popup and the creation card drew "after a promotion" and "never" in the HUD's soft amber and rose,
// too close to each other and to white; the originals write them in plain yellow and red.
TEST_CASE("a mastery out of reach is clearly yellow or red")
{
    namespace Skin = OpenYAMM::Game::GameplayUiSkin;
    const uint32_t now = 0xffffffffu;
    const auto channel = [](uint32_t abgr, int shift) { return int(abgr >> shift & 0xffu); };
    const uint32_t later = Skin::masteryAvailabilityColor(1, now);
    const uint32_t never = Skin::masteryAvailabilityColor(2, now);

    CHECK_EQ(Skin::masteryAvailabilityColor(0, now), now);
    // Yellow: red and green high, blue low. Red: only red high.
    CHECK(channel(later, 0) >= 240);
    CHECK(channel(later, 8) >= 220);
    CHECK(channel(later, 16) <= 80);
    CHECK(channel(never, 0) >= 240);
    CHECK(channel(never, 8) <= 100);
    CHECK(channel(never, 16) <= 100);
}
