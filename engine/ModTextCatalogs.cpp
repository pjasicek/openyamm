#include "engine/ModTextCatalogs.h"

#include "engine/AssetFileSystem.h"

#include <algorithm>

namespace OpenYAMM::Engine
{
std::string modTextCatalogPath(std::string_view languageId)
{
    return "languages/" + std::string(languageId) + "/text/mod.po";
}

void ModTextCatalogs::load(const AssetFileSystem &assetFileSystem, std::string_view languageId,
                           const std::vector<ModTextPackage> &packages, std::vector<std::string> &warnings)
{
    clear();
    const std::string relativePath = modTextCatalogPath(languageId);
    const auto isGameplayPackage = [&packages](const std::string &id)
    {
        return std::any_of(packages.begin(), packages.end(), [&id](const ModTextPackage &package)
                           {
                               return package.id == id && package.translationFor.empty();
                           });
    };

    // The bundled catalogues first, so that an add-on's duplicate of its own key is told apart from a bundled one.
    for (const bool addOns : {false, true})
    {
        for (const ModTextPackage &package : packages)
        {
            if (package.translationFor.empty() == addOns || (addOns && !isGameplayPackage(package.translationFor)))
            {
                continue;
            }

            const std::string path = AssetFileSystem::privateModPath(package.id, relativePath);

            if (!assetFileSystem.exists(path))
            {
                continue;
            }

            const std::string fileName = package.id + "/" + relativePath;
            const std::optional<std::string> text = assetFileSystem.readTextFile(path);
            std::string error;
            const std::optional<PoFile> file = text ? parsePoFile(*text, error) : std::nullopt;

            if (!file)
            {
                warnings.push_back(fileName + " left out: " + (text ? error : "cannot be read"));
                continue;
            }

            add(addOns ? package.translationFor : package.id, addOns ? package.id : std::string(), *file, fileName,
                warnings);
        }
    }
}

void ModTextCatalogs::add(std::string_view owner, std::string_view addOn, const PoFile &file,
                          std::string_view fileName, std::vector<std::string> &warnings)
{
    for (const PoEntry &entry : file.entries)
    {
        if (entry.fuzzy || entry.translations.empty() || entry.translations.front().empty())
        {
            continue;
        }

        const std::string source = std::string(fileName) + ":" + std::to_string(entry.line);

        if (!entry.englishPlural.empty())
        {
            warnings.push_back(source + ": refused, a mod's texts have no plural forms");
            continue;
        }

        const std::string &translation = entry.translations.front();
        const std::string mismatch = translationMismatch(entry.english, translation);

        if (!mismatch.empty())
        {
            warnings.push_back(source + ": refused, " + mismatch);
            continue;
        }

        Entry &stored = m_entries[key(owner, entry.context, entry.english)];

        if (addOn.empty())
        {
            if (stored.bundled)
            {
                warnings.push_back(source + ": refused, the same key as " + stored.bundledSource);
                continue;
            }

            stored.bundled = translation;
            stored.bundledSource = source;
        }
        else if (!stored.addOn)
        {
            stored.addOn = translation;
            stored.addOnId = std::string(addOn);
            stored.addOnSource = source;
        }
        else if (stored.addOnId == addOn)
        {
            warnings.push_back(source + ": refused, the same key as " + stored.addOnSource);
        }
        else if (*stored.addOn != translation && !stored.addOnConflict)
        {
            stored.addOnConflict = true;
            warnings.push_back(source + ": skipped, " + stored.addOnSource
                               + " translates the same text differently; neither add-on's translation is used");
        }
    }
}

const std::string *ModTextCatalogs::find(std::string_view owner, std::string_view context,
                                         std::string_view english) const
{
    if (m_entries.empty() || english.empty())
    {
        return nullptr;
    }

    if (const std::string *pTranslation = findExact(owner, context, english))
    {
        return pTranslation;
    }

    return context.empty() ? nullptr : findExact(owner, {}, english);
}

bool ModTextCatalogs::empty() const
{
    return m_entries.empty();
}

void ModTextCatalogs::clear()
{
    m_entries.clear();
}

std::string ModTextCatalogs::key(std::string_view owner, std::string_view context, std::string_view english)
{
    std::string text;
    text.reserve(owner.size() + context.size() + english.size() + 2);
    text += owner;
    text += '\x1f';
    text += context;
    text += '\x04';
    text += english;
    return text;
}

const std::string *ModTextCatalogs::findExact(std::string_view owner, std::string_view context,
                                              std::string_view english) const
{
    const auto entry = m_entries.find(key(owner, context, english));

    if (entry == m_entries.end())
    {
        return nullptr;
    }

    if (entry->second.addOn && !entry->second.addOnConflict)
    {
        return &*entry->second.addOn;
    }

    return entry->second.bundled ? &*entry->second.bundled : nullptr;
}
}
