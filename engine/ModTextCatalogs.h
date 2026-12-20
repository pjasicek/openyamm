#pragma once

#include "engine/TextCatalog.h"

#include <optional>
#include <string>
#include <string_view>
#include <unordered_map>
#include <vector>

// The translations of content mods' texts (devdocs/NAMED_MODS.md "Content mods", devdocs/plans/CONTENT_MODS.md
// "Translations"): each mod's own catalogue, apart from the game's and from every other mod's. A text is looked up by
// the mod that owns it, its context and its English; nothing falls through to the game's catalogue, so identical
// English in the game, in another mod or in this one under another context stays independent.
namespace OpenYAMM::Engine
{
class AssetFileSystem;

// A content mod whose catalogues are read, in the enabled order.
struct ModTextPackage
{
    std::string id;
    // A translation add-on: the gameplay mod whose texts it translates. Empty for a gameplay mod, whose own
    // catalogue is its bundled one.
    std::string translationFor;
};

// The path of a mod's catalogue for a language inside its folder: languages/<language>/text/mod.po.
std::string modTextCatalogPath(std::string_view languageId);

class ModTextCatalogs
{
public:
    // Reads every package's catalogue for the language from its private folder (AssetFileSystem::privateModPath): a
    // gameplay mod's own, then each add-on's into its target's. An add-on whose target is not among the packages is
    // left out. A package without a catalogue for the language has none; a file that does not parse is reported and
    // left out, and the others still load.
    void load(const AssetFileSystem &assetFileSystem, std::string_view languageId,
              const std::vector<ModTextPackage> &packages, std::vector<std::string> &warnings);

    // Adds one catalogue file of `owner`: its bundled one when `addOn` is empty, else the add-on's. Fuzzy and empty
    // entries translate nothing. An entry that changes its English's placeholders or codes, a plural entry (mod texts
    // have none), and a key the same package gave before are reported with file and line and left out. When two
    // add-ons give one key different translations, both files are reported and every add-on value of that key is
    // skipped, so the bundled entry stands.
    void add(std::string_view owner, std::string_view addOn, const PoFile &file, std::string_view fileName,
             std::vector<std::string> &warnings);

    // The owner's translation of English in a context: its entry with that context, then its entry without one; at
    // each step a valid add-on entry before the bundled one. Nullptr when the owner has none.
    const std::string *find(std::string_view owner, std::string_view context, std::string_view english) const;

    bool empty() const;
    void clear();

private:
    struct Entry
    {
        std::optional<std::string> bundled;
        std::string bundledSource;
        std::optional<std::string> addOn;
        std::string addOnId;
        std::string addOnSource;
        // Two add-ons disagree: no add-on value of this key is used.
        bool addOnConflict = false;
    };

    static std::string key(std::string_view owner, std::string_view context, std::string_view english);
    const std::string *findExact(std::string_view owner, std::string_view context, std::string_view english) const;

    std::unordered_map<std::string, Entry> m_entries;
};
}
