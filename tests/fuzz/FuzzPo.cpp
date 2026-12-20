// A translation catalogue (.po, a mod's languages/<language>/text/mod.po): the reader, the Plural-Forms formula, the
// checks a catalogue's entries pass and the formatting a translation goes through when it is shown.

#include "engine/ModTextCatalogs.h"
#include "engine/TextCatalog.h"

#include <array>
#include <cstddef>
#include <cstdint>
#include <optional>
#include <string>
#include <string_view>
#include <vector>

extern "C" int LLVMFuzzerTestOneInput(const uint8_t *pData, size_t size)
{
    const std::string_view text(reinterpret_cast<const char *>(pData), size);
    std::string error;
    const std::optional<OpenYAMM::Engine::PoFile> file = OpenYAMM::Engine::parsePoFile(text, error);

    if (!file)
    {
        return 0;
    }

    if (const std::optional<OpenYAMM::Engine::PluralRule> rule =
            OpenYAMM::Engine::PluralRule::parse(file->pluralForms, error))
    {
        for (const uint64_t number : {0ull, 1ull, 2ull, 5ull, 11ull, 21ull, 101ull, 18446744073709551615ull})
        {
            rule->form(number);
        }
    }

    std::vector<std::string> warnings;
    OpenYAMM::Engine::TextCatalog catalog;
    catalog.add(*file, "fuzz.po", "", warnings);
    OpenYAMM::Engine::ModTextCatalogs modCatalogs;
    modCatalogs.add("fuzz_mod", "", *file, "mod.po", warnings);
    const std::array<OpenYAMM::Engine::TextArgument, 2> arguments = {
        OpenYAMM::Engine::TextArgument("name", "Vela"), OpenYAMM::Engine::TextArgument("count", 3)};

    for (const OpenYAMM::Engine::PoEntry &entry : file->entries)
    {
        for (const std::string &translation : entry.translations)
        {
            OpenYAMM::Engine::translationMismatch(entry.english, translation);
            OpenYAMM::Engine::formatText(translation, arguments);
        }
    }

    return 0;
}
