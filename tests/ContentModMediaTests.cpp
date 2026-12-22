#include "engine/ModFileRules.h"
#include "game/audio/MusicStream.h"
#include "game/content/ContentModArchive.h"
#include "game/content/ContentModManifest.h"
#include "game/content/ContentModMapAdditions.h"
#include "game/content/ContentModMedia.h"
#include "game/content/ContentModSelection.h"
#include "game/content/ContentModTableCatalog.h"
#include "tests/ContentModsTestSupport.h"

#include <doctest/doctest.h>

#include <filesystem>
#include <fstream>
#include <iterator>
#include <optional>
#include <random>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>

// A content mod's music, loading pictures and ambient sound additions (docs/modding/AUDIO.md,
// docs/plans/modding_finish/FINISH_PLAN.md package MA): the music and loading_pictures tables, each refusal of
// ContentModMedia.h, the ambient_sound addition, the MP3-only decoder a mod's track reaches and its file rule.
namespace
{
using namespace OpenYAMM::Game;
using namespace OpenYAMM::Tests;

const std::string MediaHead = "idRanges:\n  music: {begin: 100101, end: 100109}\n"
    "maps:\n  - {world: mm7, file: moonhall.blv, kind: new}\n"
    "tables:\n  - {table: music, append: tables/music.yml}\n"
    "  - {table: loading_pictures, append: tables/pictures.yml}\n";

ContentModManifest mediaMod(const std::string &extra, const std::vector<std::pair<std::string, std::string>> &texts)
{
    std::string error;
    std::optional<ContentModManifest> manifest = parseContentModManifest("format: 2\nid: tunes\nname: Tunes\n"
        "version: \"1.0.0\"\napi: \"1.0\"\nsave_schema: 1\nworlds: [mm7]\n" + extra, "tunes", error);
    REQUIRE_MESSAGE(manifest, error);

    for (const auto &[path, text] : texts)
    {
        for (ContentModTableEntry &table : manifest->tables)
        {
            table.text = table.path == path ? text : table.text;
        }

        for (ContentModMapEntry &map : manifest->maps)
        {
            map.operationsText = map.operationsPath == path ? text : map.operationsText;
        }
    }

    return *manifest;
}

// One table composed from the mod's file on no rows of the game, with its provenance.
bool composeOwn(const std::string &table, const ContentModManifest &mod, std::vector<ContentModRow> &rows,
    ContentModTableProvenance &provenance, std::string &problems)
{
    const ContentModTableDescriptor *pDescriptor = findContentModTable(table);
    REQUIRE(pDescriptor != nullptr);
    std::vector<ContentModDiagnostic> diagnostics;
    rows.clear();
    const bool composed =
        composeContentModTable(*pDescriptor, contentModTableContributions({mod}, table), rows, provenance, diagnostics);

    for (const ContentModDiagnostic &diagnostic : diagnostics)
    {
        problems += diagnostic.text() + "\n";
    }

    return composed;
}

std::string refusalOf(const ContentModManifest &mod)
{
    ContentModSelectionContext context;
    context.worlds = {"mm6", "mm7", "mm8"};
    const ContentModSelection selection = resolveContentModSelection({mod}, context);
    const ContentModRefusal *pRefusal = selection.findRefusal(mod.id);
    return pRefusal != nullptr ? pRefusal->reason : std::string();
}

std::string readFile(const std::filesystem::path &path)
{
    std::ifstream file(path, std::ios::binary);
    REQUIRE(file);
    return std::string(std::istreambuf_iterator<char>(file), std::istreambuf_iterator<char>());
}

const std::filesystem::path SourceRoot = OPENYAMM_SOURCE_DIR;
}

TEST_CASE("content mod media: an MP3 is a file of a mod only directly in assets/music/, under its own cap")
{
    using namespace OpenYAMM::Engine;
    CHECK(isAllowedModFile("assets/music/tunes_harbour.mp3"));
    CHECK(isAllowedModFile("assets/Music/Tunes_Harbour.MP3"));
    CHECK_FALSE(isAllowedModFile("assets/music/sub/tunes_harbour.mp3"));
    CHECK_FALSE(isAllowedModFile("assets/audio/tunes_harbour.mp3"));
    CHECK_FALSE(isAllowedModFile("tunes_harbour.mp3"));
    CHECK_FALSE(isAllowedModFile("assets/music/tunes_harbour.ogg"));
    CHECK(modFileSizeLimit("assets/music/tunes_harbour.mp3") == ModMusicFileSizeLimit);
    CHECK(modFileSizeLimit("maps/moonhall.blv") == ModFileSizeLimit);
    CHECK(ModMusicFileSizeLimit < ModFileSizeLimit);
}

TEST_CASE("content mod media: a music row is the mod's track inside its range, above the game's, with its MP3")
{
    const ContentModManifest mod = mediaMod(MediaHead, {{"tables/music.yml",
        "- {number: 100101, name: tunes_harbour, description: The harbour at dusk}\n"}, {"tables/pictures.yml", ""}});
    CHECK(refusalOf(mod).empty());

    std::vector<ContentModRow> rows;
    ContentModTableProvenance provenance;
    std::string problems;
    REQUIRE_MESSAGE(composeOwn("music", mod, rows, provenance, problems), problems);
    const std::vector<ContentModMusicTrack> tracks = contentModMusicTracks(rows, provenance);
    REQUIRE(tracks.size() == 1);
    CHECK(tracks[0].mod == "tunes");
    CHECK(tracks[0].track == 100101);
    CHECK(tracks[0].name == "tunes_harbour");
    CHECK(contentModMusicFile(tracks[0].name) == "assets/music/tunes_harbour.mp3");

    const ContentModIdRange *pRange = mod.findIdRange("music");
    REQUIRE(pRange != nullptr);
    CHECK(contentModMusicProblem(pRange, tracks[0], true, false).empty());
    CHECK(textContains(contentModMusicProblem(nullptr, tracks[0], true, false), "declares no idRanges music"));
    CHECK(textContains(contentModMusicProblem(pRange, tracks[0], false, false), "is not in the mod"));
    CHECK(textContains(contentModMusicProblem(pRange, tracks[0], true, true), "never replaces one"));

    ContentModMusicTrack outside = tracks[0];
    outside.track = 100200;
    CHECK(textContains(contentModMusicProblem(pRange, outside, true, false), "outside the mod's idRanges music"));
    ContentModMusicTrack unprefixed = tracks[0];
    unprefixed.name = "harbour";
    CHECK(textContains(contentModMusicProblem(pRange, unprefixed, true, false), "must start with tunes_"));
    ContentModIdRange low = {"music", 90001, 90009};
    ContentModMusicTrack game = tracks[0];
    game.track = 90005;
    CHECK(textContains(contentModMusicProblem(&low, game, true, false), "above every track the game ships"));

    // The lookup's limits keep a mod's tracks above the game's; a number outside the declared range is refused.
    REQUIRE(contentIdLimits("music").has_value());
    CHECK(contentIdLimits("music")->minimum == ContentModMusicFirstTrack);
    CHECK_FALSE(refusalOf(mediaMod("idRanges:\n  music: {begin: 90001, end: 90009}\n", {})).empty());
    CHECK_FALSE(refusalOf(mediaMod(MediaHead, {{"tables/music.yml", "- {number: 100300, name: tunes_x}\n"},
        {"tables/pictures.yml", ""}})).empty());

    // Two rows of one number do not compose.
    const ContentModManifest twice = mediaMod(MediaHead, {{"tables/music.yml",
        "- {number: 100101, name: tunes_a}\n- {number: 100101, name: tunes_b}\n"}, {"tables/pictures.yml", ""}});
    problems.clear();
    CHECK_FALSE(composeOwn("music", twice, rows, provenance, problems));
}

TEST_CASE("content mod media: a mod's track plays only on its own maps or on those of a mod that requires it")
{
    CHECK(contentModMapMusicProblem("7out01.odm", "", 32, "", false).empty());
    CHECK(contentModMapMusicProblem("moonhall.blv", "tunes", 100101, "tunes", true).empty());
    CHECK(textContains(contentModMapMusicProblem("moonhall.blv", "tunes", 100102, "", false),
        "which no mod's music table holds"));
    CHECK(textContains(contentModMapMusicProblem("7out01.odm", "", 100101, "tunes", false),
        "plays only on its own new maps"));
    CHECK(textContains(contentModMapMusicProblem("moonhall.blv", "other", 100101, "tunes", false),
        "other does not require tunes"));

    // The game plays a mod's track from its own file, every other number from Music/<number>.mp3.
    const std::unordered_map<int, std::string> tracks = {{100101, "@mods/tunes/assets/music/tunes_harbour.mp3"}};
    CHECK(musicTrackVirtualPath(100101, tracks) == "@mods/tunes/assets/music/tunes_harbour.mp3");
    CHECK(musicTrackVirtualPath(32, tracks) == "Music/32.mp3");
}

TEST_CASE("content mod media: loading pictures name the mod's own new map and an icon of its own")
{
    const ContentModManifest mod = mediaMod(MediaHead, {{"tables/music.yml", ""}, {"tables/pictures.yml",
        "- {map: moonhall.blv, picture: Tunes_Loading}\n- {map: moonhall.blv, picture: tunes_loading_night}\n"}});
    std::vector<ContentModRow> rows;
    ContentModTableProvenance provenance;
    std::string problems;
    REQUIRE_MESSAGE(composeOwn("loading_pictures", mod, rows, provenance, problems), problems);
    const std::vector<ContentModLoadingPicture> pictures = contentModLoadingPictures(rows, provenance);
    REQUIRE(pictures.size() == 2);
    CHECK(pictures[0].map == "moonhall.blv");
    CHECK(pictures[0].picture == "tunes_loading");
    CHECK(pictures[1].picture == "tunes_loading_night");

    CHECK(contentModPictureProblem("tunes", "tunes_loading", std::string("tunes")).empty());
    CHECK(textContains(contentModPictureProblem("tunes", "loading", std::string("tunes")), "must start with tunes_"));
    CHECK(textContains(contentModPictureProblem("tunes", "tunes_loading", std::nullopt), "the mod has no"));
    CHECK(textContains(contentModPictureProblem("tunes", "tunes_loading", std::string()), "the game has an icon"));
    CHECK(textContains(contentModPictureProblem("tunes", "tunes_loading", std::string("other")), "mod other has"));

    // The same picture twice for one map does not compose; a map's pictures are found by its file in any case.
    const ContentModManifest twice = mediaMod(MediaHead, {{"tables/music.yml", ""}, {"tables/pictures.yml",
        "- {map: moonhall.blv, picture: tunes_loading}\n- {map: moonhall.blv, picture: tunes_loading}\n"}});
    problems.clear();
    CHECK_FALSE(composeOwn("loading_pictures", twice, rows, provenance, problems));
    const std::unordered_map<std::string, std::vector<std::string>> byMap = {{"moonhall.blv", {"tunes_loading"}}};
    CHECK(contentModMapLoadingPictures(byMap, "MoonHall.BLV") == std::vector<std::string>{"tunes_loading"});
    CHECK(contentModMapLoadingPictures(byMap, "7out01.odm").empty());
}

TEST_CASE("content mod media: an ambient_sound addition places a sound of the mod or of the game")
{
    std::string error;
    const std::optional<std::vector<ContentModMapAddition>> additions = parseContentModMapAdditions(
        "- {id: surf, add: ambient_sound, sound: Tunes_Surf, at: [100, -200], radius: 3000, inner_radius: 800,\n"
        "   volume: 0.6, wait: [4, 9], night_only: true}\n"
        "- {id: hum, add: ambient_sound, sound: fire/crackle-2, at: [10, 20, 30], radius: 900, loop: false}\n",
        error);
    REQUIRE_MESSAGE(additions, error);
    REQUIRE(additions->size() == 2);
    const ContentModMapAddition &surf = (*additions)[0];
    CHECK(surf.kind == ContentModMapAdditionAmbientSound);
    CHECK(surf.sound == "tunes_surf");
    CHECK_FALSE(surf.hasZ);
    CHECK(surf.radius == 3000);
    CHECK(surf.innerRadius == 800);
    CHECK(surf.volume == doctest::Approx(0.6f));
    CHECK(surf.loop);
    CHECK(surf.waitMinSeconds == doctest::Approx(4.0f));
    CHECK(surf.waitMaxSeconds == doctest::Approx(9.0f));
    CHECK(surf.nightOnly);
    CHECK_FALSE(surf.dayOnly);
    CHECK((*additions)[1].hasZ);
    CHECK_FALSE((*additions)[1].loop);
    // A sound takes no map event and places no actor.
    CHECK_FALSE(contentModMapAdditionNeedsEvent(surf));
    CHECK(contentModAdditionPoints(surf).size() == 1);

    const auto refusal = [](const std::string &entry)
    {
        std::string problem;
        CHECK_FALSE(parseContentModMapAdditions("- {id: s, add: ambient_sound, " + entry + "}\n", problem));
        return problem;
    };
    CHECK(textContains(refusal("sound: tunes_surf, at: [0, 0]"), "radius is a whole number from 64 to 16384"));
    CHECK(textContains(refusal("sound: tunes_surf, at: [0, 0], radius: 20000"), "radius"));
    CHECK(textContains(refusal("sound: tunes_surf, at: [0, 0], radius: 500, inner_radius: 500"), "inner_radius"));
    CHECK(textContains(refusal("sound: tunes_surf, at: [0, 0], radius: 500, volume: 2"), "volume"));
    CHECK(textContains(refusal("sound: tunes_surf, at: [0, 0], radius: 500, wait: [9, 4]"), "wait is"));
    CHECK(textContains(refusal("sound: tunes_surf, at: [0, 0], radius: 500, day_only: true, night_only: true"),
        "not both"));
    CHECK(textContains(refusal("sound: ../tunes_surf, at: [0, 0], radius: 500"), "sound names a sound"));
    CHECK(textContains(refusal("sound: tunes_surf.wav, at: [0, 0], radius: 500"), "sound names a sound"));
    CHECK(textContains(refusal("at: [0, 0], radius: 500"), "sound names a sound"));
    CHECK(textContains(refusal("sound: tunes_surf, at: [0, 0], radius: 500, facing: 90"), "no decoration"));
    CHECK(textContains(refusal("sound: tunes_surf, at: [0, 0], radius: 500, decoration: SHP"), "no decoration"));

    std::string problem;
    CHECK_FALSE(parseContentModMapAdditions("- {id: c, add: chest, decoration: chest01, at: [0, 0], items: [1], "
        "volume: 1}\n", problem));
    CHECK(textContains(problem, "volume belongs to an ambient_sound"));
    CHECK_FALSE(parseContentModMapAdditions("- {id: d, add: decoration, decoration: SHP, at: [0, 0], radius: 9}\n",
        problem));
    CHECK(textContains(problem, "radius belongs to a spawn or an ambient_sound"));

    CHECK(contentModAmbientSoundProblem("tunes_surf", std::string("tunes"), true, false).empty());
    CHECK(contentModAmbientSoundProblem("fire/crackle", std::nullopt, false, true).empty());
    CHECK(textContains(contentModAmbientSoundProblem("tunes_surf", std::string("tunes"), false, false),
        "require that mod"));
    CHECK(textContains(contentModAmbientSoundProblem("nowhere", std::nullopt, false, false), "no sound is named"));
}

TEST_CASE("content mod media: a mod's track is MP3 only, read by the MP3 demuxer and decoder")
{
    const std::string track = readFile(SourceRoot / "assets_dev/worlds/mm7/music/32.mp3");
    const std::string wav = readFile(SourceRoot / "assets_dev/engine/audio/01Female_Wince.wav");
    CHECK(contentModMusicLooksLikeMp3(track));
    CHECK_FALSE(contentModMusicLooksLikeMp3(wav));
    CHECK_FALSE(contentModMusicLooksLikeMp3(""));
    CHECK_FALSE(contentModMusicLooksLikeMp3("ID3\x04\x00\x00\x00\x00\x00\x10"));
    // An ID3 tag before the first frame is skipped; the frame is MPEG-1 layer III (not layer II, not a free bitrate).
    const std::string tag = std::string("ID3\x04\x00\x00\x00\x00\x00\x04", 10) + "abcd";
    CHECK(contentModMusicLooksLikeMp3(tag + std::string("\xff\xfb\x90\x64", 4)));
    CHECK_FALSE(contentModMusicLooksLikeMp3(tag + std::string("\xff\xfd\x90\x64", 4)));
    CHECK_FALSE(contentModMusicLooksLikeMp3(tag + std::string("\xff\xfb\x00\x64", 4)));
    CHECK_FALSE(contentModMusicLooksLikeMp3(std::string("\xff\xfb\x90", 3)));

    const std::vector<uint8_t> trackBytes(track.begin(), track.end());
    const std::vector<uint8_t> wavBytes(wav.begin(), wav.end());
    const std::optional<uint64_t> decoded = decodeMusicTrack(trackBytes, MusicContainer::Mp3, 48000);
    REQUIRE(decoded.has_value());
    CHECK(*decoded >= 48000);
    // A WAV is the game's tests' clip, played when probed but never as a mod's track.
    CHECK(decodeMusicTrack(wavBytes, MusicContainer::Probe, 4800).has_value());
    CHECK_FALSE(decodeMusicTrack(wavBytes, MusicContainer::Mp3, 4800).has_value());
    // Cut short or garbled, it decodes what it can and never reads past its bytes.
    const std::vector<uint8_t> cut(trackBytes.begin(), trackBytes.begin() + 3000);
    decodeMusicTrack(cut, MusicContainer::Mp3, 48000);
    std::vector<uint8_t> garbled = trackBytes;
    garbled.resize(200000);

    for (size_t index = 0; index < garbled.size(); index += 97)
    {
        garbled[index] = uint8_t(garbled[index] ^ 0x5a);
    }

    decodeMusicTrack(garbled, MusicContainer::Mp3, 4 * 48000);
    CHECK_FALSE(decodeMusicTrack({}, MusicContainer::Mp3, 4800).has_value());
}

TEST_CASE("content mod media: a cooked loading page replaces its PNG in the save's fingerprint")
{
    // The release ZIP leaves the PNG out (oymap mod zip): a save made with the author's folder loads with the release.
    const std::filesystem::path root = std::filesystem::temp_directory_path()
        / ("openyamm_content_page_" + std::to_string(std::random_device{}()));
    const std::filesystem::path author = root / "author" / "page_mod";
    const std::filesystem::path release = root / "release" / "page_mod";

    for (const std::filesystem::path &folder : {author, release})
    {
        writeContentModTestFile(folder / "mod.yml",
            "format: 2\nid: page_mod\nname: Page\nversion: \"1.0.0\"\napi: \"1.0\"\nsave_schema: 1\nworlds: [mm7]\n"
            "tables:\n  - {table: loading_pictures, append: tables/pictures.yml}\n");
        writeContentModTestFile(folder / "tables" / "pictures.yml",
            "- {map: page_mod_isle.odm, picture: page_mod_dawn}\n");
        writeContentModTestFile(folder / "assets" / "icons_x2" / "page_mod_dawn.oytex", "the cooked page");
    }

    writeContentModTestFile(author / "assets" / "icons_x2" / "page_mod_dawn.png", "the painting");
    std::string error;
    const std::optional<std::string> authored = contentModFolderFingerprint(author, error);
    REQUIRE_MESSAGE(authored.has_value(), error);
    const std::optional<std::string> released = contentModFolderFingerprint(release, error);
    REQUIRE_MESSAGE(released.has_value(), error);
    CHECK(*authored == *released);

    // The page's bytes count; without a page the PNG is the picture and counts.
    writeContentModTestFile(author / "assets" / "icons_x2" / "page_mod_dawn.oytex", "cooked again");
    CHECK(contentModFolderFingerprint(author, error).value_or("") != *released);
    std::filesystem::remove(author / "assets" / "icons_x2" / "page_mod_dawn.oytex");
    std::filesystem::remove(release / "assets" / "icons_x2" / "page_mod_dawn.oytex");
    REQUIRE(contentModFolderFingerprint(release, error).has_value());
    CHECK(contentModFolderFingerprint(author, error).value_or("") != contentModFolderFingerprint(release, error));
    std::filesystem::remove_all(root);
}

TEST_CASE("content mod video reader accepts a bounded Theora stream and rejects truncated pages")
{
    using namespace OpenYAMM::Engine;
    CHECK(isAllowedModFile("assets/videos/dawn.ogv"));
    CHECK_FALSE(isAllowedModFile("assets/videos/other/dawn.ogv"));
    CHECK_FALSE(isAllowedModFile("dawn.ogv"));
    CHECK(modFileSizeLimit("assets/videos/dawn.OGV") == 64 * 1024 * 1024);
    std::ifstream input(std::filesystem::path(OPENYAMM_SOURCE_DIR) / "tests/fuzz/corpus/ogv/black.ogv",
        std::ios::binary);
    REQUIRE(input.good());
    std::vector<uint8_t> bytes(std::istreambuf_iterator<char>(input), {});
    REQUIRE(validModVideo(bytes));
    CHECK_FALSE(validModVideo(std::span(bytes).first(bytes.size() - 1)));
    bytes[0] = 0;
    CHECK_FALSE(validModVideo(bytes));
}
