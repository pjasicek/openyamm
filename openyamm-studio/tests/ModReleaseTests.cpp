#include "core/Mods.h"
#include "core/ZipWriter.h"
#include "engine/update/Sha256.h"
#include "game/content/ContentModCharacters.h"
#include "game/content/ContentModInstaller.h"
#include "game/content/ContentModManifest.h"
#include "game/content/ContentModMedia.h"
#include "game/content/ContentModSelection.h"

#include "doctest/doctest.h"

#include <algorithm>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <random>
#include <set>
#include <sstream>
#include <string>
#include <vector>

// The modder's tools (devdocs/modding/README.md): `oymap mod new` lays out a mod repository with numbers clear of the
// game's, and `oymap mod zip` makes a release ZIP whose bytes depend only on the mod's files and which the game's own
// installer reads back.
namespace
{
using namespace OpenYAMM::Studio;

const std::filesystem::path Repository = std::filesystem::path(OPENYAMM_DEV_ASSETS_DIR).parent_path();
const std::filesystem::path ExampleMod =
    Repository / "examples" / "mods" / "bloodmoon_isle" / "mods" / "bloodmoon_isle";

std::filesystem::path releaseScratch(const std::string &name)
{
    const std::filesystem::path root = std::filesystem::temp_directory_path()
        / ("oymap_release_" + name + "_" + std::to_string(std::random_device{}()));
    std::filesystem::create_directories(root);
    return root;
}

void writeFile(const std::filesystem::path &path, const std::string &bytes)
{
    std::filesystem::create_directories(path.parent_path());
    std::ofstream file(path, std::ios::binary);
    file << bytes;
}

std::string readFile(const std::filesystem::path &path)
{
    std::ifstream file(path, std::ios::binary);
    std::ostringstream bytes;
    bytes << file.rdbuf();
    return bytes.str();
}

// Every file under `folder`, by path, with its bytes.
std::vector<std::pair<std::string, std::string>> filesUnder(const std::filesystem::path &folder)
{
    std::vector<std::pair<std::string, std::string>> files;

    for (const std::filesystem::directory_entry &entry : std::filesystem::recursive_directory_iterator(folder))
    {
        if (entry.is_regular_file())
        {
            files.emplace_back(entry.path().lexically_relative(folder).generic_string(), readFile(entry.path()));
        }
    }

    std::sort(files.begin(), files.end());
    return files;
}

// A small content mod with a file that deflates well and one that does not.
std::filesystem::path smallMod(const std::filesystem::path &root)
{
    const std::filesystem::path folder = root / "tiny_mod";
    writeFile(folder / "mod.yml",
        "format: 2\nid: tiny_mod\nname: Tiny Mod\nversion: \"1.2.3\"\napi: \"1.0\"\nsave_schema: 1\nworlds: [mm7]\n");
    std::string text;

    for (int line = 0; line < 4000; ++line)
    {
        text += "line " + std::to_string(line % 37) + " of a text that repeats itself, " + std::to_string(line) + "\n";
    }

    writeFile(folder / "assets" / "notes.txt", text);
    std::mt19937 random(7);
    std::string noise(70000, '\0');

    for (char &byte : noise)
    {
        byte = static_cast<char>(random() & 0xFFu);
    }

    writeFile(folder / "assets" / "noise.bin.txt", noise);
    writeFile(folder / "assets" / "empty.txt", "");
    writeFile(folder / "README.md", "# Tiny Mod\n");
    return folder;
}

// Installs a ZIP with the game's installer and compares what it published with the source folder, less the portrait
// frames a face atlas covers (`oymap mod zip` ships each atlas with its first frame only) and the loading pictures'
// PNGs a cooked page replaces.
void checkInstallsAsSource(const std::filesystem::path &zip, const std::filesystem::path &source, const std::string &id)
{
    const std::filesystem::path mods = zip.parent_path() / "mods";
    OpenYAMM::Game::ContentModInstallResult installed;
    std::string error;
    REQUIRE_MESSAGE(OpenYAMM::Game::installContentMod(zip, mods, installed, error), error);
    CHECK(installed.id == id);
    std::vector<std::pair<std::string, std::string>> expected = filesUnder(source);
    std::vector<std::string> paths;

    for (const std::pair<std::string, std::string> &file : expected)
    {
        paths.push_back(file.first);
    }

    const auto readSource = [&source](const std::string &file) { return readFile(source / file); };
    const std::set<std::string> leftOut = OpenYAMM::Game::contentModFaceAtlasFramesLeftOut(paths, readSource);
    const std::set<std::string> pageSources =
        OpenYAMM::Game::contentModCookedLoadingPicturesLeftOut(readSource("mod.yml"), paths, readSource);
    std::erase_if(expected, [&leftOut, &pageSources](const std::pair<std::string, std::string> &file)
        {
            const std::string key = OpenYAMM::Game::contentModPathKey(file.first);
            return leftOut.contains(key) || pageSources.contains(key);
        });
    CHECK(filesUnder(mods / id) == expected);
}
}

TEST_CASE("mod release: the ZIP's bytes depend only on the files, and the game's installer reads them back")
{
    const std::filesystem::path root = releaseScratch("small");
    const std::filesystem::path folder = smallMod(root);
    ModZipResult first;
    ModZipResult second;
    std::string error;
    REQUIRE_MESSAGE(zipMod(folder, root / "a", first, error), error);
    REQUIRE_MESSAGE(zipMod(folder, root / "b" / "named.zip", second, error), error);
    CHECK(first.file == root / "a" / "tiny_mod-1.2.3.zip");
    CHECK(second.file == root / "b" / "named.zip");
    CHECK(first.fileCount == 5);
    CHECK(first.sha256 == second.sha256);
    CHECK(readFile(first.file) == readFile(second.file));
    CHECK(first.sha256 == OpenYAMM::Engine::sha256File(first.file).value_or(""));
    // A listing is the registry's: its absence is a warning.
    CHECK(std::any_of(first.warnings.begin(), first.warnings.end(),
        [](const std::string &warning) { return warning.find("no listing.yml") != std::string::npos; }));
    // The repeating text is deflated, the noise stored: the archive is smaller than the files.
    CHECK(first.bytes < 70000 + 40000);

    // Touching a file's time changes nothing; changing a byte changes the hash.
    std::filesystem::last_write_time(folder / "README.md", std::filesystem::file_time_type::clock::now());
    ModZipResult touched;
    REQUIRE_MESSAGE(zipMod(folder, root / "c", touched, error), error);
    CHECK(touched.sha256 == first.sha256);
    writeFile(folder / "README.md", "# Tiny Mod!\n");
    ModZipResult changed;
    REQUIRE_MESSAGE(zipMod(folder, root / "d", changed, error), error);
    CHECK(changed.sha256 != first.sha256);

    checkInstallsAsSource(changed.file, folder, "tiny_mod");
    std::filesystem::remove_all(root);
}

TEST_CASE("mod release: deflate output reads back through the installer for edge sizes")
{
    const std::filesystem::path root = releaseScratch("edges");
    const std::filesystem::path folder = smallMod(root);
    // Runs at the window's and the match length's limits.
    writeFile(folder / "assets" / "zeros.txt", std::string(32768 * 3 + 259, 'a'));
    std::string pattern;

    for (int index = 0; index < 100000; ++index)
    {
        pattern.push_back(static_cast<char>('a' + (index * 7 + index / 300) % 26));
    }

    writeFile(folder / "assets" / "pattern.txt", pattern);
    writeFile(folder / "assets" / "one.txt", "x");
    ModZipResult result;
    std::string error;
    REQUIRE_MESSAGE(zipMod(folder, root, result, error), error);
    checkInstallsAsSource(result.file, folder, "tiny_mod");
    CHECK(OpenYAMM::Studio::zipCrc32("123456789") == 0xCBF43926u);
    std::filesystem::remove_all(root);
}

TEST_CASE("mod release: the example mod zips the same twice and installs; a broken listing is refused")
{
    const std::filesystem::path root = releaseScratch("example");
    // A copy taken once: the example's own files change while its pack.sh or an author works on it, and the two ZIPs
    // and the install must see the same bytes.
    const std::filesystem::path copy = root / "copy" / "bloodmoon_isle";
    std::filesystem::create_directories(copy.parent_path());
    std::filesystem::copy(ExampleMod, copy, std::filesystem::copy_options::recursive);
    ModZipResult first;
    ModZipResult second;
    std::string error;
    REQUIRE_MESSAGE(zipMod(copy, root / "one", first, error), error);
    REQUIRE_MESSAGE(zipMod(copy, root / "two", second, error), error);
    CHECK(first.id == "bloodmoon_isle");
    CHECK(first.sha256 == second.sha256);
    CHECK(readFile(first.file) == readFile(second.file));
    CHECK(first.warnings.empty());
    checkInstallsAsSource(first.file, copy, "bloodmoon_isle");
    std::string listing = readFile(copy / "listing.yml");
    const size_t summary = listing.find("\nsummary:");
    REQUIRE(summary != std::string::npos);
    writeFile(copy / "listing.yml", listing.substr(0, summary) + "\nsummary: \"Short\"\n"
        + listing.substr(listing.find('\n', summary + 1) + 1));
    ModZipResult refused;
    CHECK_FALSE(zipMod(copy, root / "three", refused, error));
    CHECK(error.find("listing.yml does not match listing.schema.json") != std::string::npos);

    writeFile(copy / "listing.yml", listing);
    std::filesystem::remove(copy / "listing" / "preview.png");
    CHECK_FALSE(zipMod(copy, root / "three", refused, error));
    CHECK(error.find("preview listing/preview.png is missing") != std::string::npos);

    // A folder not named after its id is refused by the game's reader.
    std::filesystem::rename(copy, copy.parent_path() / "renamed");
    CHECK_FALSE(zipMod(copy.parent_path() / "renamed", root / "three", refused, error));
    std::filesystem::remove_all(root);
}

TEST_CASE("mod release: mod new lays out a repository whose mod checks clean, with numbers clear of the game's")
{
    const std::filesystem::path root = releaseScratch("new");
    ModScaffoldRequest request;
    request.id = "harbour_tales";
    request.world = "mm7";
    request.folder = root / "harbour-tales";
    request.assetRoot = OPENYAMM_DEV_ASSETS_DIR;
    request.author = "A Modder";

    for (const ModIdBand &band : ModIdBands)
    {
        request.domains.push_back(band.pDomain);
    }

    ModScaffoldResult result;
    std::string error;
    REQUIRE_MESSAGE(scaffoldMod(request, result, error), error);

    for (const char *pFile : {"AGENTS.md", "CLAUDE.md", "README.md", ".gitignore", ".gitattributes", "pack.sh",
             "bake.sh", "mods/enabled.yml", "mods/harbour_tales/mod.yml", "mods/harbour_tales/listing.yml",
             "tests/harbour_tales.yml"})
    {
        CAPTURE(pFile);
        CHECK(std::filesystem::is_regular_file(request.folder / pFile));
    }

    // The scratch folder shares only the root with the checkout: the files name the checkout by its absolute path.
    CHECK(result.corePath == std::filesystem::weakly_canonical(Repository).generic_string());
    CHECK(readFile(request.folder / "AGENTS.md").find(result.corePath + "/devdocs/modding/README.md")
        != std::string::npos);
    CHECK(readFile(request.folder / "tests" / "harbour_tales.yml").find("start_map: 7out01.odm") != std::string::npos);
    CHECK(readFile(request.folder / "mods" / "enabled.yml") == "format: 1\nenabled: [harbour_tales]\n");
    // Its pack script finds the checkout by that path and, with no project listed yet, has nothing to do.
    CHECK(std::system(("bash '" + (request.folder / "pack.sh").string() + "' > /dev/null").c_str()) == 0);
    // Its bake script finds the checkout the same way and names a project that is not there before it does anything.
    const std::filesystem::path bakeLog = root / "bake.log";
    CHECK(std::system(("bash '" + (request.folder / "bake.sh").string() + "' harbour > /dev/null 2> '"
        + bakeLog.string() + "'").c_str()) != 0);
    CHECK(readFile(bakeLog).find("studio/harbour/project.yml is missing") != std::string::npos);

    // Every block lies in its band, and none touches a block a world, ruleset or layer keeps.
    REQUIRE(result.blocks.size() == ModIdBands.size());

    for (size_t index = 0; index < ModIdBands.size(); ++index)
    {
        const ModIdBand &band = ModIdBands[index];
        const ModIdBlock &block = result.blocks[index];
        CAPTURE(block.domain);
        CHECK(block.domain == band.pDomain);
        CHECK(block.begin >= band.first);
        CHECK(block.end <= band.last);
        CHECK(block.end - block.begin + 1 == band.block);
        CHECK(block.begin % band.alignment == band.alignmentOffset % band.alignment);
    }

    ModCheckRequest check;
    check.modFolder = request.folder / "mods" / "harbour_tales";
    check.assetRoot = OPENYAMM_DEV_ASSETS_DIR;
    check.modsRoot = request.folder / "mods";
    ModCheckReport report;
    REQUIRE_MESSAGE(checkContentMod(check, report, error), error);
    std::string problems;

    for (const std::string &problem : report.problems)
    {
        problems += problem + "\n";
    }

    CHECK_MESSAGE(report.clean(), problems);
    CHECK(report.worlds == std::vector<std::string>{"mm7"});

    // Its listing is a skeleton: the release ZIP waits for the preview the author takes.
    ModZipResult zip;
    CHECK_FALSE(zipMod(check.modFolder, root / "dist", zip, error));
    CHECK(error.find("preview listing/preview.png is missing") != std::string::npos);

    // A second scaffold refuses the folder that is no longer empty, and a folder inside the core.
    CHECK_FALSE(scaffoldMod(request, result, error));
    CHECK(error.find("is not empty") != std::string::npos);
    ModScaffoldRequest inside = request;
    inside.folder = Repository / "output" / "harbour_tales_scaffold_test";
    CHECK_FALSE(scaffoldMod(inside, result, error));
    CHECK(error.find("outside the OpenYAMM checkout") != std::string::npos);
    std::filesystem::remove_all(root);
}

TEST_CASE("mod release: mod new moves past the blocks another installed mod declares")
{
    const std::filesystem::path root = releaseScratch("ranges");
    ModIdRequest proposal;
    proposal.id = "harbour_tales";
    proposal.assetRoot = OPENYAMM_DEV_ASSETS_DIR;

    for (const ModIdBand &band : ModIdBands)
    {
        proposal.domains.push_back(band.pDomain);
    }

    std::vector<ModIdBlock> alone;
    std::vector<std::string> notes;
    std::string error;
    REQUIRE_MESSAGE(proposeModIdRanges(proposal, alone, notes, error), error);
    REQUIRE(alone.size() == ModIdBands.size());

    // Another mod in the mods folder holds exactly the items block harbour_tales would take.
    const ModIdBlock items = *std::find_if(alone.begin(), alone.end(),
        [](const ModIdBlock &block) { return block.domain == "items"; });
    writeFile(root / "mods" / "other_mod" / "mod.yml",
        "format: 2\nid: other_mod\nname: Other\nversion: \"1.0.0\"\napi: \"1.0\"\nsave_schema: 1\nworlds: [mm7]\n"
        "idRanges:\n  items: {begin: " + std::to_string(items.begin) + ", end: " + std::to_string(items.end) + "}\n");
    std::vector<ModIdBlock> beside;
    proposal.modsRoot = root / "mods";
    REQUIRE_MESSAGE(proposeModIdRanges(proposal, beside, notes, error), error);

    for (size_t index = 0; index < alone.size(); ++index)
    {
        CAPTURE(alone[index].domain);

        if (alone[index].domain == "items")
        {
            CHECK(beside[index].begin == alone[index].begin + 100);
        }
        else
        {
            CHECK(beside[index].begin == alone[index].begin);
        }
    }

    std::filesystem::remove_all(root);
}
