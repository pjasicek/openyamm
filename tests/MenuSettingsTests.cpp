#include "game/ui/MenuSettingsModel.h"
#include "tests/TestTempPath.h"
#include <doctest/doctest.h>
#include <algorithm>
#include <array>
#include <fstream>
#include <iterator>
#include <string>
#include <utility>

using namespace OpenYAMM::Game;

TEST_CASE("Original monster sprites are off by default, and the choice persists")
{
    GameSettings settings = GameSettings::createDefault();
    CHECK(menuSettingValue(settings, "original_monster_sprites") == "off");
    CHECK_FALSE(setMenuSettingValue(settings, "original_monster_sprites", "maybe"));
    CHECK(settings.originalMonsterSprites == OriginalSpriteSet::Off);
    REQUIRE(setMenuSettingValue(settings, "original_monster_sprites", "x2"));
    const std::filesystem::path path = OpenYAMM::Tests::processTempPath("openyamm-original-sprites.ini");
    std::string error;
    REQUIRE(saveGameSettings(path, settings, error));
    const std::optional<GameSettings> loaded = loadGameSettings(path, error);
    REQUIRE_MESSAGE(loaded, error);
    CHECK(loaded->originalMonsterSprites == OriginalSpriteSet::X2);
    CHECK(menuSettingValue(*loaded, "original_monster_sprites") == "x2");
    std::filesystem::remove(path);
}

TEST_CASE("creature shadow quality and LOD settings validate and persist")
{
    GameSettings settings = GameSettings::createDefault();
    const std::filesystem::path path = OpenYAMM::Tests::processTempPath("openyamm-model-settings.ini");
    std::string error;
    for (const std::string quality : {"0", "1", "2", "3"})
    {
        REQUIRE(setMenuSettingValue(settings, "model_shadow_quality", quality));
        CHECK(menuSettingValue(settings, "model_shadow_quality") == quality);
        CHECK(settings.shadows == (quality != "0"));
        REQUIRE(setMenuSettingValue(settings, "model_lods", "false"));
        REQUIRE(saveGameSettings(path, settings, error));
        const std::optional<GameSettings> loaded = loadGameSettings(path, error);
        REQUIRE_MESSAGE(loaded, error);
        CHECK(menuSettingValue(*loaded, "model_shadow_quality") == quality);
        CHECK_FALSE(loaded->modelLods);
    }
    CHECK_FALSE(setMenuSettingValue(settings, "model_shadow_quality", "4"));
    CHECK_FALSE(setMenuSettingValue(settings, "model_lods", "unknown"));
    CHECK(menuSettingValue(settings, "model_shadow_quality") == "3");
    std::filesystem::remove(path);
}

TEST_CASE("item rarity glow defaults to MAW games and keeps explicit choices")
{
    GameSettings settings = GameSettings::createDefault();
    CHECK_EQ(menuSettingValue(settings, "rarity_glow"), "auto");
    CHECK_FALSE(setMenuSettingValue(settings, "rarity_glow", "invalid"));
    CHECK_FALSE(setMenuSettingValue(settings, "craft_preview", "auto"));

    const std::filesystem::path path = OpenYAMM::Tests::processTempPath("openyamm-rarity-glow.ini");
    std::string error;
    for (const std::string mode : {"off", "hold", "always", "auto"})
    {
        REQUIRE(setMenuSettingValue(settings, "rarity_glow", mode));
        REQUIRE(saveGameSettings(path, settings, error));
        const std::optional<GameSettings> loaded = loadGameSettings(path, error);
        REQUIRE_MESSAGE(loaded, error);
        CHECK_EQ(loaded->rarityGlow, mode);
    }
    std::filesystem::remove(path);
}

TEST_CASE("MAW number keys select a member by default and the bag choice persists")
{
    GameSettings settings = GameSettings::createDefault();
    const std::filesystem::path path = OpenYAMM::Tests::processTempPath("openyamm-bag-number-keys.ini");
    std::string error;
    CHECK(menuSettingValue(settings, "bag_number_keys") == "member");
    CHECK_FALSE(setMenuSettingValue(settings, "bag_number_keys", "shift"));
    REQUIRE(setMenuSettingValue(settings, "bag_number_keys", "bag"));
    REQUIRE(saveGameSettings(path, settings, error));
    const std::optional<GameSettings> loaded = loadGameSettings(path, error);
    REQUIRE_MESSAGE(loaded, error);
    CHECK_EQ(loaded->bagNumberKeys, "bag");
    std::filesystem::remove(path);
}

TEST_CASE("menu settings validate input and preserve unrelated game configuration")
{
    GameSettings settings = GameSettings::createDefault();
    settings.assetRoot = "/custom/content";
    settings.immortal = true;
    settings.mouseSensitivity = 42;
    CHECK(setMenuSettingValue(settings, "music_volume", "0"));
    CHECK(settings.musicVolume == 0);
    CHECK_FALSE(setMenuSettingValue(settings, "music_volume", "10"));
    CHECK_FALSE(setMenuSettingValue(settings, "music_volume", "2noise"));
    CHECK(settings.musicVolume == 0);
    CHECK_FALSE(setMenuSettingValue(settings, "mouse_sensitivity", "-1"));
    CHECK(settings.mouseSensitivity == 42);
    CHECK(setMenuSettingValue(settings, "resolution", "1920x1080"));
    CHECK(menuSettingValue(settings, "resolution") == "1920x1080");
    CHECK_FALSE(setMenuSettingValue(settings, "resolution", "1920x1080junk"));
    CHECK_FALSE(setMenuSettingValue(settings, "resolution", "32x0"));
    CHECK(menuSettingValue(settings, "resolution") == "1920x1080");
    CHECK(setMenuSettingValue(settings, "window_mode", "windowed_fullscreen"));
    CHECK(settings.windowMode == WindowMode::WindowedFullscreen);
    CHECK_FALSE(setMenuSettingValue(settings, "window_mode", "fake"));
    CHECK(setMenuSettingValue(settings, "terrain_anisotropy", "16x"));
    CHECK(settings.terrainFiltering == "anisotropic");
    CHECK(settings.terrainAnisotropy == "16x");
    CHECK(setMenuSettingValue(settings, "bolster_monsters", "true"));
    CHECK(settings.bolsterMonsters);
    CHECK_FALSE(setMenuSettingValue(settings, "bolster_monsters", "yes"));
    CHECK_FALSE(setMenuSettingValue(settings, "immortal", "false"));
    CHECK(settings.immortal);
    CHECK(settings.assetRoot == "/custom/content");
}

TEST_CASE("menu binding reservation and equality follow native single input bindings")
{
    constexpr KeyboardAction Jump = KeyboardAction::Jump;
    CHECK(reservedMenuBinding(keyboardInputBinding(SDL_SCANCODE_ESCAPE), Jump));
    // Quick save and load are bindings of their own (F9 and F10 by default), so those keys are free to assign.
    CHECK_FALSE(reservedMenuBinding(keyboardInputBinding(SDL_SCANCODE_F9), Jump));
    CHECK_FALSE(reservedMenuBinding(keyboardInputBinding(SDL_SCANCODE_F10), Jump));
    CHECK(reservedMenuBinding(keyboardInputBinding(SDL_SCANCODE_5), Jump));
    CHECK_FALSE(reservedMenuBinding(keyboardInputBinding(SDL_SCANCODE_F2), Jump));
    CHECK_FALSE(reservedMenuBinding(mouseButtonInputBinding(SDL_BUTTON_LEFT), Jump));
    // The bag keys may take the party's numbers: they use them only on the inventory pages.
    CHECK_FALSE(reservedMenuBinding(keyboardInputBinding(SDL_SCANCODE_3), KeyboardAction::Bag3));
    CHECK(reservedMenuBinding(keyboardInputBinding(SDL_SCANCODE_ESCAPE), KeyboardAction::Bag3));
    CHECK(sameMenuBinding(mouseButtonInputBinding(SDL_BUTTON_LEFT), mouseButtonInputBinding(SDL_BUTTON_LEFT)));
    CHECK_FALSE(sameMenuBinding(mouseButtonInputBinding(SDL_BUTTON_LEFT), keyboardInputBinding(SDL_SCANCODE_A)));
    CHECK_FALSE(sameMenuBinding(mouseButtonInputBinding(SDL_BUTTON_LEFT), mouseButtonInputBinding(SDL_BUTTON_RIGHT)));
}

TEST_CASE("mouse wheel bindings distinguish directions and survive settings save and load")
{
    const InputBinding up = mouseWheelInputBinding(1.0f);
    const InputBinding down = mouseWheelInputBinding(-1.0f);
    CHECK(mouseWheelInputBinding(0.0f).kind == InputBindingKind::None);
    CHECK_FALSE(reservedMenuBinding(up, KeyboardAction::Jump));
    CHECK_FALSE(reservedMenuBinding(down, KeyboardAction::Jump));
    CHECK(sameMenuBinding(up, parseInputBindingName("MouseWheelUp")));
    CHECK(sameMenuBinding(down, parseInputBindingName("Wheel Down")));
    CHECK(sameMenuBinding(up, parseInputBindingName(inputBindingName(up))));
    CHECK(sameMenuBinding(down, parseInputBindingName(inputBindingName(down))));
    CHECK_FALSE(sameMenuBinding(up, down));
    CHECK_FALSE(sameMenuBinding(up, mouseButtonInputBinding(SDL_BUTTON_LEFT)));
    CHECK(inputBindingDisplayName(up) == "Wheel Up");
    CHECK(inputBindingDisplayName(down) == "Wheel Down");

    GameSettings settings = GameSettings::createDefault();
    settings.keyboard.setBinding(KeyboardAction::FlyUp, up);
    settings.keyboard.setBinding(KeyboardAction::FlyDown, down);
    const std::filesystem::path path = OpenYAMM::Tests::processTempPath("openyamm-wheel-settings.ini");
    std::string error;
    REQUIRE(saveGameSettings(path, settings, error));
    const std::optional<GameSettings> loaded = loadGameSettings(path, error);
    REQUIRE_MESSAGE(loaded, error);
    CHECK(sameMenuBinding(up, loaded->keyboard.binding(KeyboardAction::FlyUp)));
    CHECK(sameMenuBinding(down, loaded->keyboard.binding(KeyboardAction::FlyDown)));
    std::filesystem::remove(path);
}

TEST_CASE("extra mouse button bindings are polled and survive settings save and load")
{
    const InputBinding mouse4 = mouseButtonInputBinding(SDL_BUTTON_X1);
    const InputBinding mouse5 = mouseButtonInputBinding(SDL_BUTTON_X2);
    CHECK(inputBindingDisplayName(mouse5) == "Mouse 5");
    CHECK(sameMenuBinding(mouse5, parseInputBindingName(inputBindingName(mouse5))));
    CHECK(sameMenuBinding(mouse5, parseInputBindingName("Mouse 5")));
    CHECK(sameMenuBinding(
        mouseButtonInputBinding(SDL_BUTTON_MIDDLE),
        parseInputBindingName(inputBindingName(mouseButtonInputBinding(SDL_BUTTON_MIDDLE)))));
    CHECK_FALSE(sameMenuBinding(mouse4, mouse5));
    // The right and middle buttons are named as the left one (issue #85: "Mouse 3" read as a different button).
    const InputBinding right = mouseButtonInputBinding(SDL_BUTTON_RIGHT);
    CHECK(inputBindingDisplayName(right) == "RMB");
    CHECK(inputBindingDisplayName(mouseButtonInputBinding(SDL_BUTTON_MIDDLE)) == "MMB");
    CHECK(sameMenuBinding(right, parseInputBindingName("RMB")));
    CHECK(sameMenuBinding(right, parseInputBindingName(inputBindingName(right))));
    CHECK(sameMenuBinding(mouseButtonInputBinding(SDL_BUTTON_MIDDLE), parseInputBindingName("MMB")));
    CHECK(parseInputBindingName("MouseButton_0").kind == InputBindingKind::None);
    CHECK(parseInputBindingName("MouseButton_33").kind == InputBindingKind::None);

    CHECK(mouseButtonHeldInFlags(SDL_BUTTON_X2MASK, SDL_BUTTON_X2));
    CHECK(mouseButtonHeldInFlags(SDL_BUTTON_X1MASK | SDL_BUTTON_LMASK, SDL_BUTTON_X1));
    CHECK_FALSE(mouseButtonHeldInFlags(SDL_BUTTON_X1MASK, SDL_BUTTON_X2));
    CHECK_FALSE(mouseButtonHeldInFlags(0, SDL_BUTTON_X2));
    CHECK_FALSE(mouseButtonHeldInFlags(SDL_BUTTON_X2MASK, 0));

    GameSettings settings = GameSettings::createDefault();
    settings.keyboard.setBinding(KeyboardAction::DoubleSpeed, mouse5);
    settings.keyboard.setBinding(KeyboardAction::Jump, mouse4);
    const std::filesystem::path path = OpenYAMM::Tests::processTempPath("openyamm-mouse-button-settings.ini");
    std::string error;
    REQUIRE(saveGameSettings(path, settings, error));
    const std::optional<GameSettings> loaded = loadGameSettings(path, error);
    REQUIRE_MESSAGE(loaded, error);
    CHECK(sameMenuBinding(mouse5, loaded->keyboard.binding(KeyboardAction::DoubleSpeed)));
    CHECK(sameMenuBinding(mouse4, loaded->keyboard.binding(KeyboardAction::Jump)));
    std::filesystem::remove(path);
}

TEST_CASE("invert mouse Y defaults off and persists menu changes")
{
    const std::filesystem::path path = OpenYAMM::Tests::processTempPath("openyamm-invert-mouse-settings.ini");
    std::string error;
    GameSettings settings = GameSettings::createDefault();
    CHECK_FALSE(settings.invertMouseY);
    CHECK(menuSettingValue(settings, "invert_mouse_y") == "false");

    for (const std::string value : {"true", "false"})
    {
        REQUIRE(setMenuSettingValue(settings, "invert_mouse_y", value));
        CHECK(menuSettingValue(settings, "invert_mouse_y") == value);
        CHECK_FALSE(setMenuSettingValue(settings, "invert_mouse_y", "invalid"));
        CHECK(menuSettingValue(settings, "invert_mouse_y") == value);
        REQUIRE(saveGameSettings(path, settings, error));
        const std::optional<GameSettings> loaded = loadGameSettings(path, error);
        REQUIRE_MESSAGE(loaded.has_value(), error.c_str());
        CHECK(menuSettingValue(*loaded, "invert_mouse_y") == value);
    }

    {
        std::ofstream file(path);
        file << "[controls]\nmouse_sensitivity=42\n";
    }
    const std::optional<GameSettings> loaded = loadGameSettings(path, error);
    REQUIRE_MESSAGE(loaded.has_value(), error.c_str());
    CHECK_FALSE(loaded->invertMouseY);
    CHECK(loaded->mouseSensitivity == 42);
    std::filesystem::remove(path);
}

TEST_CASE("repeated voice line interval defaults off, validates its steps and persists")
{
    const std::filesystem::path path = OpenYAMM::Tests::processTempPath("openyamm-repeated-voice-settings.ini");
    std::string error;
    GameSettings settings = GameSettings::createDefault();
    CHECK(settings.repeatedVoiceLineIntervalMs == 0);
    CHECK(menuSettingValue(settings, "repeated_voice_lines") == "0");

    for (const std::string value : {"500", "1000", "2000", "3000", "5000", "10000", "0"})
    {
        REQUIRE(setMenuSettingValue(settings, "repeated_voice_lines", value));
        CHECK(menuSettingValue(settings, "repeated_voice_lines") == value);
        REQUIRE(saveGameSettings(path, settings, error));
        const std::optional<GameSettings> loaded = loadGameSettings(path, error);
        REQUIRE_MESSAGE(loaded.has_value(), error.c_str());
        CHECK(menuSettingValue(*loaded, "repeated_voice_lines") == value);
    }

    CHECK_FALSE(setMenuSettingValue(settings, "repeated_voice_lines", "750"));
    CHECK_FALSE(setMenuSettingValue(settings, "repeated_voice_lines", "off"));
    CHECK(settings.repeatedVoiceLineIntervalMs == 0);

    {
        std::ofstream file(path);
        file << "[audio]\nrepeated_voice_line_interval_ms=1800\n";
    }
    const std::optional<GameSettings> loaded = loadGameSettings(path, error);
    REQUIRE_MESSAGE(loaded.has_value(), error.c_str());
    CHECK(loaded->repeatedVoiceLineIntervalMs == 1800);
    CHECK(menuSettingValue(*loaded, "repeated_voice_lines") == "2000");
    std::filesystem::remove(path);
}

TEST_CASE("map music defaults to the world's rule, validates its modes and persists")
{
    const std::filesystem::path path = OpenYAMM::Tests::processTempPath("openyamm-map-music-settings.ini");
    std::string error;
    GameSettings settings = GameSettings::createDefault();
    CHECK(settings.mapMusic == MapMusicMode::World);
    CHECK(menuSettingValue(settings, "map_music") == "world");

    for (const std::string value : {"once", "repeat", "world"})
    {
        REQUIRE(setMenuSettingValue(settings, "map_music", value));
        CHECK(menuSettingValue(settings, "map_music") == value);
        REQUIRE(saveGameSettings(path, settings, error));
        const std::optional<GameSettings> loaded = loadGameSettings(path, error);
        REQUIRE_MESSAGE(loaded.has_value(), error.c_str());
        CHECK(menuSettingValue(*loaded, "map_music") == value);
    }

    CHECK_FALSE(setMenuSettingValue(settings, "map_music", "loop"));
    CHECK(settings.mapMusic == MapMusicMode::World);
    std::filesystem::remove(path);
}

TEST_CASE("pet damage numbers default on and persist separately from floating combat text")
{
    GameSettings settings = GameSettings::createDefault();
    CHECK(menuSettingValue(settings, "pet_combat_text") == "true");
    CHECK_FALSE(setMenuSettingValue(settings, "pet_combat_text", "invalid"));
    REQUIRE(setMenuSettingValue(settings, "pet_combat_text", "false"));
    const std::filesystem::path path = OpenYAMM::Tests::processTempPath("openyamm-pet-text.ini");
    std::string error;
    REQUIRE(saveGameSettings(path, settings, error));
    const std::optional<GameSettings> loaded = loadGameSettings(path, error);
    std::filesystem::remove(path);
    REQUIRE(loaded);
    CHECK(loaded->combatText);
    CHECK(menuSettingValue(*loaded, "pet_combat_text") == "false");
}

TEST_CASE("helmets default to the paperdoll and the jewelry view preference persists")
{
    GameSettings settings = GameSettings::createDefault();
    CHECK(menuSettingValue(settings, "hide_helmets") == "false");
    CHECK_FALSE(setMenuSettingValue(settings, "hide_helmets", "invalid"));
    REQUIRE(setMenuSettingValue(settings, "hide_helmets", "true"));
    const std::filesystem::path path = OpenYAMM::Tests::processTempPath("openyamm-hide-helmets.ini");
    std::string error;
    REQUIRE(saveGameSettings(path, settings, error));
    const std::optional<GameSettings> loaded = loadGameSettings(path, error);
    std::filesystem::remove(path);
    REQUIRE(loaded);
    CHECK(menuSettingValue(*loaded, "hide_helmets") == "true");
    CHECK_FALSE(loaded->shopListView);
}

TEST_CASE("enemy health menu settings validate modes and preserve other options")
{
    GameSettings settings = GameSettings::createDefault();
    CHECK(menuSettingValue(settings, "enemy_health_bars") == "combat");
    CHECK(setMenuSettingValue(settings, "enemy_health_bars", "target"));
    CHECK_FALSE(setMenuSettingValue(settings, "enemy_health_bars", "true"));
    CHECK(menuSettingValue(settings, "enemy_health_bars") == "target");
    CHECK(setMenuSettingValue(settings, "enemy_health_bar_values", "all"));
    CHECK_FALSE(setMenuSettingValue(settings, "enemy_health_bar_values", "unknown"));
    CHECK(menuSettingValue(settings, "enemy_health_bar_values") == "all");
    CHECK(setMenuSettingValue(settings, "enemy_health_bar_damage_trail", "false"));
    CHECK_FALSE(settings.enemyHealthBarDamageTrail);
    CHECK(settings.combatText);
    CHECK_FALSE(setMenuSettingValue(settings, "combat_target_panel", "true"));
}

TEST_CASE("enemy health settings migrate legacy toggles and roundtrip the replacement options")
{
    const std::filesystem::path path = OpenYAMM::Tests::processTempPath("openyamm-enemy-bars-settings.ini");
    std::string error;
    for (const char *panel : {"true", "false"})
    {
        {
            std::ofstream file(path);
            file << "[gameplay]\ncombat_actor_hp_bars=false\ncombat_target_panel=" << panel << '\n';
        }
        const std::optional<GameSettings> loaded = loadGameSettings(path, error);
        REQUIRE(loaded);
        CHECK(loaded->enemyHealthBarMode == (std::string_view(panel) == "true" ? "target" : "off"));
    }
    GameSettings settings = GameSettings::createDefault();
    settings.enemyHealthBarMode = "nearby";
    settings.enemyHealthBarValues = "all";
    settings.enemyHealthBarDamageTrail = false;
    REQUIRE(saveGameSettings(path, settings, error));
    const std::optional<GameSettings> loaded = loadGameSettings(path, error);
    REQUIRE(loaded);
    CHECK(loaded->enemyHealthBarMode == "nearby");
    CHECK(loaded->enemyHealthBarValues == "all");
    CHECK_FALSE(loaded->enemyHealthBarDamageTrail);
    std::filesystem::remove(path);
}

TEST_CASE("ambient occlusion is optional and its intensity validates and persists")
{
    GameSettings settings = GameSettings::createDefault();
    CHECK(settings.ambientOcclusion); // Desktop default.
    CHECK(settings.ambientOcclusionStrength == 50);
    REQUIRE(setMenuSettingValue(settings, "ambient_occlusion", "false"));
    REQUIRE(setMenuSettingValue(settings, "ambient_occlusion", "true"));
    REQUIRE(setMenuSettingValue(settings, "ambient_occlusion_strength", "42"));
    CHECK(settings.softParticles); // Desktop default, like ambient occlusion.
    REQUIRE(setMenuSettingValue(settings, "soft_particles", "false"));
    CHECK(menuSettingValue(settings, "soft_particles") == "false");
    CHECK_FALSE(setMenuSettingValue(settings, "soft_particles", "yes"));
    CHECK_FALSE(setMenuSettingValue(settings, "ambient_occlusion", "yes"));
    for (const std::string value : {"-1", "101", "35junk", ""})
    {
        CHECK_FALSE(setMenuSettingValue(settings, "ambient_occlusion_strength", value));
    }
    CHECK(menuSettingValue(settings, "ambient_occlusion") == "true");
    CHECK(menuSettingValue(settings, "ambient_occlusion_strength") == "42");
    const std::filesystem::path path = OpenYAMM::Tests::processTempPath("openyamm-ao-settings.ini");
    std::string error;
    REQUIRE(saveGameSettings(path, settings, error));
    const std::optional<GameSettings> loaded = loadGameSettings(path, error);
    REQUIRE_MESSAGE(loaded, error);
    CHECK(loaded->ambientOcclusion);
    CHECK(loaded->ambientOcclusionStrength == 42);
    CHECK_FALSE(loaded->softParticles);
    {
        std::ofstream file(path);
        file << "[profile]\nname=desktop\nversion=5\n"
             << "[video]\nambient_occlusion=false\nambient_occlusion_strength=900\n";
    }
    const std::optional<GameSettings> bounded = loadGameSettings(path, error);
    REQUIRE_MESSAGE(bounded, error);
    CHECK_FALSE(bounded->ambientOcclusion);
    CHECK(bounded->ambientOcclusionStrength == 100);
    // Files from before soft particles: on only where ambient occlusion is, unless the file says otherwise.
    for (const auto &[lines, expected] : {std::pair<const char *, bool>{"ambient_occlusion=false\n", false},
             {"ambient_occlusion=true\n", true}, {"ambient_occlusion=false\nsoft_particles=true\n", true}})
    {
        CAPTURE(lines);
        std::ofstream(path) << "[profile]\nname=desktop\nversion=5\n[video]\n" << lines;
        std::optional<GameSettings> old = loadGameSettings(path, error);
        REQUIRE_MESSAGE(old, error);
        migrateGameSettings(*old);
        CHECK(old->softParticles == expected);
        // The answer survives a save and a load, which writes only what differs from the defaults.
        REQUIRE(saveGameSettings(path, *old, error));
        const std::optional<GameSettings> again = loadGameSettings(path, error);
        REQUIRE_MESSAGE(again, error);
        CHECK(again->softParticles == expected);
    }
    std::filesystem::remove(path);
}

TEST_CASE("the quicksaves kept setting defaults to three, validates one to twenty and persists")
{
    GameSettings settings = GameSettings::createDefault();
    CHECK(settings.quickSaveSlots == 3);
    REQUIRE(setMenuSettingValue(settings, "quicksave_slots", "20"));
    REQUIRE(setMenuSettingValue(settings, "quicksave_slots", "1"));
    REQUIRE(setMenuSettingValue(settings, "quicksave_slots", "7"));
    for (const std::string value : {"0", "21", "-1", "7junk", ""})
    {
        CHECK_FALSE(setMenuSettingValue(settings, "quicksave_slots", value));
    }
    CHECK(menuSettingValue(settings, "quicksave_slots") == "7");
    const std::filesystem::path path = OpenYAMM::Tests::processTempPath("openyamm-quicksave-slots-settings.ini");
    std::string error;
    REQUIRE(saveGameSettings(path, settings, error));
    const std::optional<GameSettings> loaded = loadGameSettings(path, error);
    REQUIRE(loaded);
    CHECK(loaded->quickSaveSlots == 7);
    std::filesystem::remove(path);
}

TEST_CASE("the field of view defaults to the originals' 60 degrees, validates 50 to 90 and persists (issue 130)")
{
    GameSettings settings = GameSettings::createDefault();
    CHECK(settings.fieldOfViewDegrees == 60);
    REQUIRE(setMenuSettingValue(settings, "field_of_view", "50"));
    REQUIRE(setMenuSettingValue(settings, "field_of_view", "90"));
    REQUIRE(setMenuSettingValue(settings, "field_of_view", "75"));
    for (const std::string value : {"49", "91", "-60", "75deg", ""})
    {
        CHECK_FALSE(setMenuSettingValue(settings, "field_of_view", value));
    }
    CHECK(menuSettingValue(settings, "field_of_view") == "75");
    const std::filesystem::path path = OpenYAMM::Tests::processTempPath("openyamm-field-of-view-settings.ini");
    std::string error;
    REQUIRE(saveGameSettings(path, settings, error));
    std::optional<GameSettings> loaded = loadGameSettings(path, error);
    REQUIRE(loaded);
    CHECK(loaded->fieldOfViewDegrees == 75);

    // A hand-edited file out of range loads clamped.
    {
        std::ofstream file(path, std::ios::trunc);
        file << "[video]\nfield_of_view=140\n";
    }
    loaded = loadGameSettings(path, error);
    REQUIRE(loaded);
    CHECK(loaded->fieldOfViewDegrees == 90);
    std::filesystem::remove(path);
}

TEST_CASE("fast mode speed defaults to 2x, validates its steps and persists")
{
    const std::filesystem::path path = OpenYAMM::Tests::processTempPath("openyamm-fast-mode-settings.ini");
    std::string error;
    GameSettings settings = GameSettings::createDefault();
    CHECK(settings.fastModeSpeed == 2.0f);
    CHECK(menuSettingValue(settings, "fast_mode_speed") == "2");

    for (const std::string value : {"1.5", "3", "4", "2"})
    {
        REQUIRE(setMenuSettingValue(settings, "fast_mode_speed", value));
        CHECK(menuSettingValue(settings, "fast_mode_speed") == value);
        REQUIRE(saveGameSettings(path, settings, error));
        const std::optional<GameSettings> loaded = loadGameSettings(path, error);
        REQUIRE_MESSAGE(loaded.has_value(), error.c_str());
        CHECK(menuSettingValue(*loaded, "fast_mode_speed") == value);
    }

    // 1x would make the Fast Mode key do nothing.
    for (const std::string value : {"1", "5", "2.5", "fast", ""})
    {
        CHECK_FALSE(setMenuSettingValue(settings, "fast_mode_speed", value));
    }

    CHECK(settings.fastModeSpeed == 2.0f);
    std::filesystem::remove(path);
}

TEST_CASE("a sped-up game slows toward 1x as a whole on frames longer than 1/30 s")
{
    // Up to 1/30 s a frame runs at the full speed, turn-based 16x too.
    CHECK(frameLimitedGameSpeed(4.0f, 1.0f / 60.0f) == 4.0f);
    CHECK(frameLimitedGameSpeed(16.0f, 1.0f / 30.0f) == 16.0f);
    // A 1/10 s frame at x4 advances 4/30 s of game time, not 0.4 s.
    CHECK(frameLimitedGameSpeed(4.0f, 0.1f) * 0.1f == doctest::Approx(4.0f / 30.0f));
    // Never slower than real time, and 1x is never touched.
    CHECK(frameLimitedGameSpeed(4.0f, 0.5f) == 1.0f);
    CHECK(frameLimitedGameSpeed(1.0f, 0.5f) == 1.0f);
}

TEST_CASE("the cycle speed key steps up through 1x and the fast mode speeds and wraps to 1x")
{
    CHECK(nextFastModeSpeed(1.0f) == 1.5f);
    CHECK(nextFastModeSpeed(1.5f) == 2.0f);
    CHECK(nextFastModeSpeed(2.0f) == 3.0f);
    CHECK(nextFastModeSpeed(3.0f) == 4.0f);
    CHECK(nextFastModeSpeed(4.0f) == 1.0f);

    const KeyboardBindingDefinition &definition = keyboardBindingDefinition(KeyboardAction::CycleSpeed);
    CHECK(definition.iniKey == "cycle_speed");
    CHECK(definition.defaultBinding.kind == InputBindingKind::None);
}

TEST_CASE("sharpening defaults to the desktop profile and its strength validates and persists")
{
    GameSettings settings = GameSettings::createDefault();
    CHECK(settings.sharpening == 50);
    REQUIRE(setMenuSettingValue(settings, "sharpening", "40"));
    for (const std::string value : {"-1", "101", "40junk", ""})
    {
        CHECK_FALSE(setMenuSettingValue(settings, "sharpening", value));
    }
    CHECK(menuSettingValue(settings, "sharpening") == "40");
    const std::filesystem::path path = OpenYAMM::Tests::processTempPath("openyamm-sharpening-settings.ini");
    std::string error;
    REQUIRE(saveGameSettings(path, settings, error));
    const std::optional<GameSettings> loaded = loadGameSettings(path, error);
    REQUIRE_MESSAGE(loaded, error);
    CHECK(loaded->sharpening == 40);
    {
        std::ofstream file(path);
        file << "[video]\nsharpening=250\n";
    }
    const std::optional<GameSettings> bounded = loadGameSettings(path, error);
    REQUIRE_MESSAGE(bounded, error);
    CHECK(bounded->sharpening == 100);
    std::filesystem::remove(path);
}

TEST_CASE("anti-aliasing defaults to 4x on desktop and its sample count validates and persists")
{
    GameSettings settings = GameSettings::createDefault();
    CHECK(settings.antialiasing == 4);
    CHECK(menuSettingValue(settings, "antialiasing") == "4x");
    REQUIRE(setMenuSettingValue(settings, "antialiasing", "off"));
    REQUIRE(setMenuSettingValue(settings, "antialiasing", "4x"));
    for (const std::string value : {"8x", "1x", "4X", "on", ""})
    {
        CHECK_FALSE(setMenuSettingValue(settings, "antialiasing", value));
    }
    CHECK(menuSettingValue(settings, "antialiasing") == "4x");
    const std::filesystem::path path = OpenYAMM::Tests::processTempPath("openyamm-antialiasing-settings.ini");
    std::string error;
    REQUIRE(saveGameSettings(path, settings, error));
    const std::optional<GameSettings> loaded = loadGameSettings(path, error);
    REQUIRE_MESSAGE(loaded, error);
    CHECK(loaded->antialiasing == 4);
    {
        std::ofstream file(path);
        file << "[video]\nantialiasing=16x\n";
    }
    const std::optional<GameSettings> invalid = loadGameSettings(path, error);
    REQUIRE_MESSAGE(invalid, error);
    CHECK(invalid->antialiasing == GameSettings::createDefault().antialiasing);
    {
        std::ofstream file(path);
        file << "[video]\nantialiasing=2X\n";
    }
    const std::optional<GameSettings> twoSamples = loadGameSettings(path, error);
    REQUIRE_MESSAGE(twoSamples, error);
    CHECK(twoSamples->antialiasing == 2);
    std::filesystem::remove(path);
}

TEST_CASE("graphics quality presets match the default profile and report custom mixes")
{
    // Desktop defaults are the high preset (Android defaults are the low preset).
    std::optional<GameSettings> desktop = GameSettings::createDefault();
    CHECK(menuSettingValue(*desktop, "graphics_quality") == "high");
    desktop->ambientOcclusion = false;
    CHECK(menuSettingValue(*desktop, "graphics_quality") == "custom");

    GameSettings settings = *desktop;
    settings.sharpening = 40;
    settings.cinematicGrading = true;
    REQUIRE(setMenuSettingValue(settings, "graphics_quality", "high"));
    CHECK(menuSettingValue(settings, "graphics_quality") == "high");
    CHECK(settings.antialiasing == 4);
    CHECK(settings.ambientOcclusion);
    CHECK(settings.softParticles);
    CHECK(settings.terrainAnisotropy == "8x");
    CHECK(settings.waterReflectionSize == 512);
    CHECK(settings.viewDistance == "default");
    CHECK(settings.sharpening == 40); // Taste options are not part of a preset.
    CHECK(settings.cinematicGrading);
    CHECK(settings.terrainAntiTiling);

    REQUIRE(setMenuSettingValue(settings, "graphics_quality", "medium"));
    CHECK(settings.terrainSubdivision == 4);
    CHECK_FALSE(settings.terrainAntiTiling);
    CHECK_FALSE(settings.softParticles);
    CHECK(menuSettingValue(settings, "graphics_quality") == "medium");
    settings.terrainAntiTiling = true; // INI-only options count too.
    CHECK(menuSettingValue(settings, "graphics_quality") == "custom");

    REQUIRE(setMenuSettingValue(settings, "graphics_quality", "low"));
    CHECK(settings.terrainSubdivision == 2);
    CHECK_FALSE(settings.terrainAntiTiling);
    CHECK(settings.skyResolutionScale == 0.5f);
    CHECK(menuSettingValue(settings, "graphics_quality") == "low");

    REQUIRE(setMenuSettingValue(settings, "bloom", "true"));
    CHECK(menuSettingValue(settings, "graphics_quality") == "custom");
    REQUIRE(setMenuSettingValue(settings, "graphics_quality", "custom"));
    CHECK(settings.bloom); // Choosing Custom keeps the current mix.
    settings.terrainSubdivision = 4; // INI-only options count too.
    REQUIRE(setMenuSettingValue(settings, "bloom", "false"));
    CHECK(menuSettingValue(settings, "graphics_quality") == "custom");
    CHECK_FALSE(setMenuSettingValue(settings, "graphics_quality", "ultra"));
}

TEST_CASE("party portrait frame defaults on and persists menu changes")
{
    const std::filesystem::path path = OpenYAMM::Tests::processTempPath("openyamm-party-frame-settings.ini");
    std::string error;
    GameSettings settings = GameSettings::createDefault();
    CHECK(settings.partyFrame);
    CHECK(menuSettingValue(settings, "party_frame") == "true");

    for (const std::string value : {"false", "true"})
    {
        REQUIRE(setMenuSettingValue(settings, "party_frame", value));
        CHECK(menuSettingValue(settings, "party_frame") == value);
        CHECK_FALSE(setMenuSettingValue(settings, "party_frame", "invalid"));
        CHECK(menuSettingValue(settings, "party_frame") == value);
        REQUIRE(saveGameSettings(path, settings, error));
        const std::optional<GameSettings> loaded = loadGameSettings(path, error);
        REQUIRE_MESSAGE(loaded.has_value(), error.c_str());
        CHECK(loaded->partyFrame == (value == "true"));
    }

    settings.partyFrame = false;
    const std::vector<SettingsEntry> entries = settingsEntriesToSave(settings);
    CHECK(std::find(entries.begin(), entries.end(), SettingsEntry{"gameplay", "party_frame", "false"})
        != entries.end());

    {
        std::ofstream file(path);
        file << "[profile]\nname=desktop\nversion=5\n[gameplay]\nquest_markers=false\nmap_style=painted\n";
    }
    const std::optional<GameSettings> loaded = loadGameSettings(path, error);
    REQUIRE_MESSAGE(loaded.has_value(), error.c_str());
    CHECK(loaded->partyFrame);
    CHECK_FALSE(loaded->questMarkers);
    CHECK(loaded->paintedMaps);
    CHECK(menuSettingValue(*loaded, "map_style") == "painted");
    CHECK(menuSettingValue(GameSettings::createDefault(), "map_style") == "lines");
    REQUIRE(setMenuSettingValue(settings, "map_style", "painted"));
    const std::vector<SettingsEntry> paintedEntries = settingsEntriesToSave(settings);
    CHECK(std::find(paintedEntries.begin(), paintedEntries.end(), SettingsEntry{"gameplay", "map_style", "painted"})
        != paintedEntries.end());
    std::filesystem::remove(path);
}

TEST_CASE("Entrance markers default on and persist independently of quest markers")
{
    const std::filesystem::path path = OpenYAMM::Tests::processTempPath("openyamm-entrance-markers.ini");
    std::string error;
    GameSettings settings = GameSettings::createDefault();
    CHECK(menuSettingValue(settings, "entrance_markers") == "true");
    REQUIRE(setMenuSettingValue(settings, "entrance_markers", "false"));
    CHECK_FALSE(setMenuSettingValue(settings, "entrance_markers", "invalid"));
    REQUIRE(saveGameSettings(path, settings, error));
    const std::optional<GameSettings> loaded = loadGameSettings(path, error);
    std::filesystem::remove(path);
    REQUIRE_MESSAGE(loaded.has_value(), error.c_str());
    CHECK_FALSE(loaded->entranceMarkers);
    CHECK(loaded->questMarkers);
    REQUIRE(setMenuSettingValue(settings, "entrance_markers", "true"));
    CHECK(settings.entranceMarkers);
}

TEST_CASE("The indoor minimap arrow colour defaults to white, saves and rejects unknown colours")
{
    const std::filesystem::path path = OpenYAMM::Tests::processTempPath("openyamm_indoor_arrow_settings.ini");
    std::string error;
    GameSettings settings = GameSettings::createDefault();
    CHECK(menuSettingValue(settings, "indoor_minimap_arrow") == "white");

    for (const std::string value : {"green", "cyan", "white"})
    {
        REQUIRE(setMenuSettingValue(settings, "indoor_minimap_arrow", value));
        CHECK_FALSE(setMenuSettingValue(settings, "indoor_minimap_arrow", "purple"));
        CHECK(menuSettingValue(settings, "indoor_minimap_arrow") == value);
        REQUIRE(saveGameSettings(path, settings, error));
        const std::optional<GameSettings> loaded = loadGameSettings(path, error);
        REQUIRE_MESSAGE(loaded.has_value(), error.c_str());
        CHECK(loaded->indoorMinimapArrow == value);
    }

    std::filesystem::remove(path);
}

TEST_CASE("MMMerge's follower keys default to 0 and 6-9, clash with no other key (but a solo run's action bar) and are "
          "in the bindings menu")
{
    const std::array<std::pair<KeyboardAction, SDL_Scancode>, 5> followerKeys = {{
        {KeyboardAction::FollowerPanel, SDL_SCANCODE_0}, {KeyboardAction::Follower1, SDL_SCANCODE_6},
        {KeyboardAction::Follower2, SDL_SCANCODE_7}, {KeyboardAction::Follower3, SDL_SCANCODE_8},
        {KeyboardAction::Follower4, SDL_SCANCODE_9}}};
    std::ifstream input(std::string(OPENYAMM_SOURCE_DIR) + "/assets_dev/engine/ui/menu/settings_catalog.yml");
    const std::string catalog{std::istreambuf_iterator<char>(input), std::istreambuf_iterator<char>()};

    for (const auto &[action, scancode] : followerKeys)
    {
        const KeyboardBindingDefinition &definition = keyboardBindingDefinition(action);
        CAPTURE(definition.iniKey);
        CHECK(definition.implemented);
        CHECK_EQ(definition.defaultBinding.kind, InputBindingKind::Keyboard);
        CHECK_EQ(definition.defaultBinding.scancode, scancode);
        CHECK_NE(catalog.find("- id: " + std::string(definition.iniKey) + "\n"), std::string::npos);

        for (const KeyboardBindingDefinition &other : keyboardBindingDefinitions())
        {
            // A solo run's action bar has the number keys too, in its own context (it wins in a solo run).
            const bool soloBar =
                other.action >= KeyboardAction::ActionBar1 && other.action <= KeyboardAction::ActionBar10;
            if (other.action != action && !soloBar)
            {
                CAPTURE(other.iniKey);
                CHECK_FALSE((other.defaultBinding.kind == InputBindingKind::Keyboard
                    && other.defaultBinding.scancode == scancode));
            }
        }
    }
}

TEST_CASE("A solo run's action bar is ten rebindable keys, 1-0 by default, in the bindings menu")
{
    std::ifstream input(std::string(OPENYAMM_SOURCE_DIR) + "/assets_dev/engine/ui/menu/settings_catalog.yml");
    const std::string catalog{std::istreambuf_iterator<char>(input), std::istreambuf_iterator<char>()};
    const std::array<SDL_Scancode, 10> keys = {SDL_SCANCODE_1, SDL_SCANCODE_2, SDL_SCANCODE_3, SDL_SCANCODE_4,
        SDL_SCANCODE_5, SDL_SCANCODE_6, SDL_SCANCODE_7, SDL_SCANCODE_8, SDL_SCANCODE_9, SDL_SCANCODE_0};

    for (size_t slot = 0; slot < keys.size(); ++slot)
    {
        const KeyboardAction action = KeyboardAction(size_t(KeyboardAction::ActionBar1) + slot);
        const KeyboardBindingDefinition &definition = keyboardBindingDefinition(action);
        CAPTURE(definition.iniKey);
        CHECK(definition.implemented);
        CHECK_EQ(definition.defaultBinding.kind, InputBindingKind::Keyboard);
        CHECK_EQ(definition.defaultBinding.scancode, keys[slot]);
        CHECK_NE(catalog.find("- id: " + std::string(definition.iniKey) + "\n"), std::string::npos);
        // The party's number keys 1-5 are reserved, but not for the bar.
        CHECK_FALSE(reservedMenuBinding(keyboardInputBinding(keys[slot]), action));
    }
    CHECK(reservedMenuBinding(keyboardInputBinding(SDL_SCANCODE_1), KeyboardAction::Attack));
}

TEST_CASE("auto-walk, the free cursor and a solo run's weapon cycling have their own default keys in both schemes")
{
    std::ifstream input(std::string(OPENYAMM_SOURCE_DIR) + "/assets_dev/engine/ui/menu/settings_catalog.yml");
    const std::string catalog{std::istreambuf_iterator<char>(input), std::istreambuf_iterator<char>()};
    const InputBinding numLock = keyboardInputBinding(SDL_SCANCODE_NUMLOCKCLEAR);
    const InputBinding middleButton = mouseButtonInputBinding(SDL_BUTTON_MIDDLE);
    const std::array<std::pair<KeyboardAction, InputBinding>, 4> keys = {{
        {KeyboardAction::AutoWalk, numLock}, {KeyboardAction::CursorMode, middleButton},
        {KeyboardAction::NextWeapon, mouseWheelInputBinding(-1.0f)},
        {KeyboardAction::PreviousWeapon, mouseWheelInputBinding(1.0f)}}};

    CHECK_EQ(inputBindingName(numLock), "Num_Lock");
    CHECK(sameMenuBinding(parseInputBindingName("Num_Lock"), numLock));

    for (const ControlScheme scheme : {ControlScheme::Modern, ControlScheme::Classic})
    {
        GameSettings::KeyboardSettings keyboard;
        keyboard.restoreDefaults(scheme);

        for (const auto &[action, binding] : keys)
        {
            const KeyboardBindingDefinition &definition = keyboardBindingDefinition(action);
            CAPTURE(definition.iniKey);
            CHECK(definition.implemented);
            CHECK(sameMenuBinding(keyboard.binding(action), binding));
            CHECK_FALSE(reservedMenuBinding(binding, action));
            CHECK_NE(catalog.find("- id: " + std::string(definition.iniKey) + "\n"), std::string::npos);

            for (const KeyboardBindingDefinition &other : keyboardBindingDefinitions())
            {
                if (other.action != action)
                {
                    CAPTURE(other.iniKey);
                    CHECK_FALSE(sameMenuBinding(keyboard.binding(other.action), binding));
                }
            }
        }
    }
}

TEST_CASE("HUD size: the groups follow the global size until given their own, which ignores it, and persist")
{
    GameSettings settings = GameSettings::createDefault();
    CHECK(menuSettingValue(settings, "hud_size") == "100");
    CHECK(menuSettingValue(settings, "solo_weapon_scale") == "100");
    REQUIRE(setMenuSettingValue(settings, "solo_weapon_scale", "25"));
    for (const std::string value : {"24", "101", "75junk", "global"})
    {
        CHECK_FALSE(setMenuSettingValue(settings, "solo_weapon_scale", value));
    }
    CHECK_FALSE(menuSettingFollowsGlobal(settings, "hud_size"));
    for (const char *pGroup : {"party_bar_size", "top_bar_size", "minimap_size"})
    {
        CHECK(menuSettingFollowsGlobal(settings, pGroup));
        CHECK(menuSettingValue(settings, pGroup) == "100");
    }

    REQUIRE(setMenuSettingValue(settings, "hud_size", "80"));
    CHECK(menuSettingValue(settings, "minimap_size") == "80");
    REQUIRE(setMenuSettingValue(settings, "minimap_size", "130"));
    CHECK_FALSE(menuSettingFollowsGlobal(settings, "minimap_size"));
    REQUIRE(setMenuSettingValue(settings, "hud_size", "60"));
    CHECK(menuSettingValue(settings, "minimap_size") == "130");
    CHECK(menuSettingValue(settings, "top_bar_size") == "60");
    for (const std::string value : {"49", "151", "120junk", "", "global"})
    {
        CHECK_FALSE(setMenuSettingValue(settings, "hud_size", value));
    }
    for (const std::string value : {"49", "151", "x", ""})
    {
        CHECK_FALSE(setMenuSettingValue(settings, "party_bar_size", value));
    }

    const std::filesystem::path path = OpenYAMM::Tests::processTempPath("openyamm_hud_size_settings.ini");
    std::string error;
    REQUIRE(saveGameSettings(path, settings, error));
    const std::optional<GameSettings> loaded = loadGameSettings(path, error);
    REQUIRE_MESSAGE(loaded, error);
    CHECK(loaded->hudSize == 60);
    CHECK(loaded->soloWeaponScale == 25);
    CHECK(loaded->minimapSize == 130);
    CHECK_FALSE(loaded->partyBarSize.has_value());
    CHECK_FALSE(loaded->topBarSize.has_value());

    // Reset: the group follows the HUD size again.
    REQUIRE(setMenuSettingValue(settings, "minimap_size", "global"));
    CHECK(menuSettingFollowsGlobal(settings, "minimap_size"));
    CHECK(menuSettingValue(settings, "minimap_size") == "60");

    {
        std::ofstream file(path);
        file << "[profile]\nname=desktop\nversion=5\n"
             << "[gameplay]\nhud_size=500\nparty_bar_size=10\ntop_bar_size=global\nminimap_size=75\n"
             << "solo_weapon_scale=1\n";
    }
    const std::optional<GameSettings> bounded = loadGameSettings(path, error);
    REQUIRE_MESSAGE(bounded, error);
    CHECK(bounded->hudSize == MaxHudSize);
    CHECK(bounded->soloWeaponScale == MinSoloWeaponScale);
    CHECK(bounded->partyBarSize == MinHudSize);
    CHECK_FALSE(bounded->topBarSize.has_value());
    CHECK(bounded->minimapSize == 75);
    std::filesystem::remove(path);
}
