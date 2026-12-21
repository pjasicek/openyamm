#include "game/content/ContentManifest.h"

#include "game/StringUtils.h"
#include "game/maps/MapIdentity.h"
#include "game/tables/MergedBaseTables.h"

#include <yaml-cpp/yaml.h>

#include <algorithm>
#include <iostream>
#include <cctype>
#include <cmath>
#include <exception>
#include <cstdint>
#include <filesystem>
#include <optional>
#include <string>
#include <unordered_set>

namespace OpenYAMM::Game
{
namespace
{
std::string scalarStringOrDefault(const YAML::Node &node, const char *pKey, const std::string &defaultValue)
{
    const YAML::Node child = node[pKey];

    if (!child || !child.IsScalar())
    {
        return defaultValue;
    }

    return child.as<std::string>();
}

uint32_t scalarUint32OrDefault(const YAML::Node &node, const char *pKey, uint32_t defaultValue)
{
    const YAML::Node child = node[pKey];
    return child && child.IsScalar() ? child.as<uint32_t>() : defaultValue;
}

std::string normalizedToken(std::string value)
{
    for (char &character : value)
    {
        character = static_cast<char>(std::tolower(static_cast<unsigned char>(character)));
    }

    return value;
}

bool isSafePackageRelativePath(const std::string &path)
{
    if (path.empty())
    {
        return false;
    }

    const std::filesystem::path parsedPath(path);

    if (parsedPath.is_absolute())
    {
        return false;
    }

    for (const std::filesystem::path &component : parsedPath)
    {
        if (component == "..")
        {
            return false;
        }
    }

    return true;
}

std::optional<TableContributionMode> parseContributionMode(const std::string &value)
{
    const std::string normalized = normalizedToken(value);

    if (normalized == "append")
    {
        return TableContributionMode::Append;
    }

    if (normalized == "override")
    {
        return TableContributionMode::Override;
    }

    if (normalized == "distribution")
    {
        return TableContributionMode::Distribution;
    }

    return std::nullopt;
}

WorldManifest buildDefaultWorldManifest(const std::string &worldId)
{
    WorldManifest manifest = {};
    manifest.id = normalizeWorldId(worldId);
    manifest.name = manifest.id == "mm8" ? "MM8" : manifest.id;
    manifest.sourceGame = manifest.id;
    manifest.start.mapFileName = "out01.odm";
    return manifest;
}

bool parseManifestRoot(const YAML::Node &root, WorldManifest &manifest, std::string &errorMessage)
{
    if (!root || !root.IsMap())
    {
        errorMessage = "world.yml root must be a map";
        return false;
    }

    manifest.id = normalizeWorldId(scalarStringOrDefault(root, "id", manifest.id));
    manifest.name = scalarStringOrDefault(root, "name", manifest.name);
    manifest.sourceGame = scalarStringOrDefault(root, "sourceGame", manifest.sourceGame);
    if (root["actorProfiles"])
    {
        if (!root["actorProfiles"].IsScalar()
            || !isSafePackageRelativePath(root["actorProfiles"].as<std::string>()))
        {
            errorMessage = "world.yml actorProfiles must be a relative path inside the world package";
            return false;
        }
        manifest.actorProfilesPath = root["actorProfiles"].as<std::string>();
    }
    manifest.contentSchemaVersion = scalarUint32OrDefault(root, "contentSchemaVersion", 1);

    if (manifest.contentSchemaVersion == 0)
    {
        errorMessage = "world.yml contentSchemaVersion must be non-zero";
        return false;
    }

    const YAML::Node startNode = root["start"];

    if (startNode && startNode.IsMap())
    {
        manifest.start.mapFileName = scalarStringOrDefault(startNode, "map", manifest.start.mapFileName);
        manifest.start.introMovie = scalarStringOrDefault(startNode, "introMovie", manifest.start.introMovie);
    }

    if (const YAML::Node deathNode = root["partyDeath"])
    {
        const YAML::Node positionNode = deathNode["position"];

        if (!deathNode.IsMap() || !deathNode["map"] || !positionNode || !positionNode.IsSequence()
            || positionNode.size() != 3)
        {
            errorMessage = "world.yml partyDeath must declare map and position [x, y, z]";
            return false;
        }

        manifest.partyDeath.mapFileName = scalarStringOrDefault(deathNode, "map", {});

        for (size_t axis = 0; axis < 3; ++axis)
        {
            manifest.partyDeath.position[axis] = positionNode[axis].as<int>();
        }

        manifest.partyDeath.directionYawUnits = deathNode["yaw"] ? deathNode["yaw"].as<int>() : 0;
        manifest.partyDeath.movie = scalarStringOrDefault(deathNode, "movie", {});
        manifest.partyDeath.keepGold = deathNode["keepGold"] && deathNode["keepGold"].as<bool>();

        if (const YAML::Node whenNode = deathNode["when"])
        {
            const YAML::Node otherwiseNode = deathNode["otherwise"];

            if (!whenNode.IsSequence() || whenNode.size() == 0 || !otherwiseNode || !otherwiseNode.IsMap()
                || !otherwiseNode["reloadAutosave"] || !otherwiseNode["reloadAutosave"].as<bool>())
            {
                errorMessage = "world.yml partyDeath when needs a non-empty list and otherwise: {reloadAutosave: true}";
                return false;
            }

            for (const YAML::Node &conditionNode : whenNode)
            {
                WorldPartyDeathCondition condition;

                if (const YAML::Node setNode = conditionNode["qbits"])
                {
                    condition.qbits = setNode.as<std::vector<uint32_t>>();
                }

                if (const YAML::Node clearNode = conditionNode["notQbits"])
                {
                    condition.notQbits = clearNode.as<std::vector<uint32_t>>();
                }

                manifest.partyDeath.when.push_back(std::move(condition));
            }

            manifest.partyDeath.otherwiseMovie = scalarStringOrDefault(otherwiseNode, "movie", {});
        }
    }

    if (const YAML::Node pointsNode = root["deathPoints"])
    {
        if (!pointsNode.IsSequence())
        {
            errorMessage = "world.yml deathPoints must be a list of {area, map, position: [x, y, z], yaw}";
            return false;
        }

        for (const YAML::Node &pointNode : pointsNode)
        {
            const YAML::Node positionNode = pointNode["position"];

            if (!pointNode.IsMap() || !pointNode["area"] || !pointNode["map"] || !positionNode
                || !positionNode.IsSequence() || positionNode.size() != 3)
            {
                errorMessage = "world.yml deathPoints entries declare area, map and position [x, y, z]";
                return false;
            }

            WorldManifest::DeathPoint point;
            point.area = pointNode["area"].as<int>();
            point.mapFileName = scalarStringOrDefault(pointNode, "map", {});
            point.directionYawUnits = pointNode["yaw"] ? pointNode["yaw"].as<int>() : 0;

            for (size_t axis = 0; axis < 3; ++axis)
            {
                point.position[axis] = positionNode[axis].as<int>();
            }

            const bool repeated = std::any_of(manifest.deathPoints.begin(), manifest.deathPoints.end(),
                [&point](const WorldManifest::DeathPoint &other) { return other.area == point.area; });

            if (point.area <= 0 || point.mapFileName.empty() || repeated)
            {
                errorMessage = "world.yml deathPoints: each area (a map_stats area id above 0) once, with a map";
                return false;
            }

            manifest.deathPoints.push_back(std::move(point));
        }
    }

    const std::string autosave = scalarStringOrDefault(root, "autosave", "departure");

    if (autosave != "departure" && autosave != "arrival")
    {
        errorMessage = "world.yml autosave must be departure or arrival";
        return false;
    }

    manifest.autosaveOnArrival = autosave == "arrival";

    const YAML::Node qbitsNode = root["qbits"];
    if (qbitsNode && qbitsNode.IsMap())
    {
        manifest.qbits.begin = scalarUint32OrDefault(qbitsNode, "begin", 0);
        manifest.qbits.end = scalarUint32OrDefault(qbitsNode, "end", 0);
        manifest.qbits.mapping = scalarStringOrDefault(qbitsNode, "mapping", {});
        manifest.qbits.declared = manifest.qbits.begin != 0 || manifest.qbits.end != 0;

        if (!manifest.qbits.declared || manifest.qbits.begin > manifest.qbits.end)
        {
            errorMessage = "world.yml qbits range must declare an ordered, non-zero begin and end";
            return false;
        }
    }

    const YAML::Node partyMovementNode = root["partyMovement"];
    if (partyMovementNode)
    {
        if (!partyMovementNode.IsMap())
        {
            errorMessage = "world.yml partyMovement must declare eyeHeight, collisionRadius, and collisionHeight";
            return false;
        }

        const YAML::Node eyeHeightNode = partyMovementNode["eyeHeight"];
        const YAML::Node collisionRadiusNode = partyMovementNode["collisionRadius"];
        const YAML::Node collisionHeightNode = partyMovementNode["collisionHeight"];
        const YAML::Node maxStepHeightNode = partyMovementNode["maxStepHeight"];

        if (!eyeHeightNode || !eyeHeightNode.IsScalar()
            || !collisionRadiusNode || !collisionRadiusNode.IsScalar()
            || !collisionHeightNode || !collisionHeightNode.IsScalar())
        {
            errorMessage = "world.yml partyMovement must declare eyeHeight, collisionRadius, and collisionHeight";
            return false;
        }

        manifest.partyMovement.eyeHeight = eyeHeightNode.as<float>();
        manifest.partyMovement.collisionRadius = collisionRadiusNode.as<float>();
        manifest.partyMovement.collisionHeight = collisionHeightNode.as<float>();
        if (maxStepHeightNode)
        {
            if (!maxStepHeightNode.IsScalar())
            {
                errorMessage = "world.yml partyMovement maxStepHeight must be scalar";
                return false;
            }

            manifest.partyMovement.maxStepHeight = maxStepHeightNode.as<float>();
        }
        manifest.partyMovement.declared = true;

        if (!std::isfinite(manifest.partyMovement.eyeHeight)
            || !std::isfinite(manifest.partyMovement.collisionRadius)
            || !std::isfinite(manifest.partyMovement.collisionHeight)
            || !std::isfinite(manifest.partyMovement.maxStepHeight)
            || manifest.partyMovement.eyeHeight <= 0.0f
            || manifest.partyMovement.collisionRadius <= 0.0f
            || manifest.partyMovement.collisionHeight <= 0.0f
            || manifest.partyMovement.maxStepHeight <= 0.0f
            || manifest.partyMovement.eyeHeight > manifest.partyMovement.collisionHeight)
        {
            errorMessage =
                "world.yml partyMovement dimensions must be finite and positive, "
                "with eyeHeight at most collisionHeight";
            return false;
        }
    }

    const YAML::Node actorAwarenessNode = root["actorAwareness"];
    if (actorAwarenessNode)
    {
        if (!actorAwarenessNode.IsMap())
        {
            errorMessage = "world.yml actorAwareness must declare partyEngagementRange";
            return false;
        }

        const YAML::Node partyEngagementRangeNode = actorAwarenessNode["partyEngagementRange"];
        if (!partyEngagementRangeNode || !partyEngagementRangeNode.IsScalar())
        {
            errorMessage = "world.yml actorAwareness must declare partyEngagementRange";
            return false;
        }

        manifest.actorAwareness.partyEngagementRange = partyEngagementRangeNode.as<float>();
        manifest.actorAwareness.declared = true;

        if (!std::isfinite(manifest.actorAwareness.partyEngagementRange)
            || manifest.actorAwareness.partyEngagementRange <= 0.0f)
        {
            errorMessage = "world.yml actorAwareness partyEngagementRange must be finite and positive";
            return false;
        }

        const auto readNonNegative = [&](const YAML::Node &parent, const char *pKey, float &value, const char *pName)
        {
            const YAML::Node node = parent[pKey];

            if (!node)
            {
                return true;
            }

            if (!node.IsScalar() || !std::isfinite(node.as<float>()) || node.as<float>() < 0.0f)
            {
                errorMessage = std::string("world.yml actorAwareness ") + pName + " must be a finite number, 0 or more";
                return false;
            }

            value = node.as<float>();
            return true;
        };

        if (const YAML::Node sightNode = actorAwarenessNode["mm9Sight"])
        {
            const YAML::Node allRoundNode = sightNode.IsMap() ? sightNode["allRound"] : YAML::Node();

            if (!sightNode.IsMap() || (allRoundNode && !allRoundNode.IsScalar()))
            {
                errorMessage = "world.yml actorAwareness mm9Sight must be a map of allRound, scale and max";
                return false;
            }

            manifest.actorAwareness.mm9SightAllRound = allRoundNode && allRoundNode.as<bool>();

            if (!readNonNegative(sightNode, "scale", manifest.actorAwareness.mm9SightScale, "mm9Sight scale")
                || !readNonNegative(sightNode, "max", manifest.actorAwareness.mm9SightMax, "mm9Sight max"))
            {
                return false;
            }
        }

        if (const YAML::Node provokeNode = actorAwarenessNode["mm9Provoke"])
        {
            if (!provokeNode.IsMap())
            {
                errorMessage = "world.yml actorAwareness mm9Provoke must be a map of range and radius";
                return false;
            }

            if (!readNonNegative(provokeNode, "range", manifest.actorAwareness.mm9ProvokeRange, "mm9Provoke range")
                || !readNonNegative(provokeNode, "radius", manifest.actorAwareness.mm9ProvokeRadius,
                    "mm9Provoke radius"))
            {
                return false;
            }
        }
    }

    if (const YAML::Node actorCombatNode = root["actorCombat"])
    {
        const YAML::Node reachNode = actorCombatNode.IsMap() ? actorCombatNode["meleeVerticalReach"] : YAML::Node();
        if (!reachNode || !reachNode.IsScalar())
        {
            errorMessage = "world.yml actorCombat must declare meleeVerticalReach";
            return false;
        }

        manifest.actorCombat.meleeVerticalReach = reachNode.as<float>();

        if (!std::isfinite(manifest.actorCombat.meleeVerticalReach)
            || manifest.actorCombat.meleeVerticalReach < 0.0f || manifest.actorCombat.meleeVerticalReach > 4.0f)
        {
            errorMessage = "world.yml actorCombat meleeVerticalReach must be a number in 0-4";
            return false;
        }
    }

    if (const YAML::Node actorMovementNode = root["actorMovement"])
    {
        const YAML::Node limitNode = actorMovementNode.IsMap() ? actorMovementNode["levelRadiusLimit"] : YAML::Node();
        if (!limitNode || !limitNode.IsScalar())
        {
            errorMessage = "world.yml actorMovement must declare levelRadiusLimit";
            return false;
        }

        manifest.actorMovement.levelRadiusLimit = limitNode.as<float>();

        if (!std::isfinite(manifest.actorMovement.levelRadiusLimit) || manifest.actorMovement.levelRadiusLimit < 0.0f)
        {
            errorMessage = "world.yml actorMovement levelRadiusLimit must be a finite number, 0 or more";
            return false;
        }
    }

    if (const YAML::Node humNode = root["hum"])
    {
        const YAML::Node qbitsNode = humNode.IsMap() ? humNode["qbits"] : YAML::Node();
        const YAML::Node percentsNode = humNode.IsMap() ? humNode["percents"] : YAML::Node();

        if (!qbitsNode || !qbitsNode.IsSequence() || !percentsNode || !percentsNode.IsSequence()
            || percentsNode.size() != qbitsNode.size() + 1)
        {
            errorMessage = "world.yml hum needs qbits and one more percents than qbits";
            return false;
        }

        manifest.hum.declared = true;

        for (const YAML::Node &qbit : qbitsNode)
        {
            manifest.hum.qbits.push_back(qbit.as<uint32_t>());
        }

        for (const YAML::Node &percent : percentsNode)
        {
            manifest.hum.percents.push_back(percent.as<int>());
        }

        if (const YAML::Node mapsNode = humNode["maps"])
        {
            for (const auto &entry : mapsNode)
            {
                manifest.hum.mapPercents[toLowerCopy(entry.first.as<std::string>())] = entry.second.as<int>();
            }
        }

        for (const int percent : manifest.hum.percents)
        {
            if (percent < 0 || percent > 100)
            {
                errorMessage = "world.yml hum percents must be 0-100";
                return false;
            }
        }
    }

    if (const YAML::Node objectivesNode = root["objectives"])
    {
        if (!objectivesNode.IsSequence())
        {
            errorMessage = "world.yml objectives must be a list of QBits";
            return false;
        }

        for (const YAML::Node &qbit : objectivesNode)
        {
            manifest.objectiveQBits.push_back(qbit.as<uint32_t>());
        }
    }

    if (const YAML::Node burnNode = root["floorBurn"])
    {
        if (!burnNode.IsMap())
        {
            errorMessage = "world.yml floorBurn must be a map of type, resisted and maps";
            return false;
        }

        manifest.floorBurn.type = burnNode["type"].as<std::string>(manifest.floorBurn.type);
        manifest.floorBurn.resisted = burnNode["resisted"].as<bool>(false);

        if (const YAML::Node mapsNode = burnNode["maps"])
        {
            for (const auto &entry : mapsNode)
            {
                manifest.floorBurn.mapTypes[toLowerCopy(entry.first.as<std::string>())] = entry.second.as<std::string>();
            }
        }
    }

    if (const YAML::Node loadingNode = root["loadingScreens"])
    {
        if (!loadingNode.IsSequence() || loadingNode.size() == 0)
        {
            errorMessage = "world.yml loadingScreens must be a nonempty list of page names";
            return false;
        }

        for (const YAML::Node &page : loadingNode)
        {
            manifest.loadingScreens.push_back(page.as<std::string>());
        }
    }

    if (const YAML::Node maps = root["mapLoadingScreens"])
    {
        if (!maps.IsMap())
        {
            errorMessage = "world.yml mapLoadingScreens must map destination filenames to page names";
            return false;
        }
        for (const auto &entry : maps)
        {
            if (!entry.first.IsScalar() || entry.first.Scalar().empty()
                || !entry.second.IsScalar() || entry.second.Scalar().empty())
            {
                errorMessage = "world.yml mapLoadingScreens requires a filename and a page name for each entry";
                return false;
            }
            const std::string fileName = toLowerCopy(entry.first.Scalar());
            if (!manifest.mapLoadingScreens.emplace(fileName, entry.second.Scalar()).second)
            {
                errorMessage = "world.yml mapLoadingScreens repeats destination " + fileName;
                return false;
            }
        }
    }

    if (const YAML::Node animations = root["loadingAnimations"])
    {
        if (!animations.IsMap())
        {
            errorMessage = "world.yml loadingAnimations must map page names to lists of layers";
            return false;
        }
        for (const auto &entry : animations)
        {
            const std::string page = entry.first.as<std::string>();
            if (!entry.second.IsSequence() || entry.second.size() == 0)
            {
                errorMessage = "world.yml loadingAnimations " + page + " must be a nonempty list of layers";
                return false;
            }
            std::vector<WorldLoadingLayer> &layers = manifest.loadingAnimations[page];
            for (const YAML::Node &layerNode : entry.second)
            {
                const YAML::Node texture = layerNode["texture"];
                const YAML::Node at = layerNode["at"];
                const YAML::Node to = layerNode["to"];
                const YAML::Node steps = layerNode["steps"];
                WorldLoadingLayer layer;
                const bool shaped = texture && texture.IsScalar() && !texture.Scalar().empty()
                    && at && at.IsSequence() && at.size() == 2 && steps && steps.IsSequence() && steps.size() == 2
                    && (!to || (to.IsSequence() && to.size() == 2));
                if (shaped)
                {
                    layer.texture = texture.Scalar();
                    layer.x = at[0].as<float>();
                    layer.y = at[1].as<float>();
                    layer.travels = bool(to);
                    layer.toX = to ? to[0].as<float>() : layer.x;
                    layer.toY = to ? to[1].as<float>() : layer.y;
                    layer.firstStep = steps[0].as<int>();
                    layer.lastStep = steps[1].as<int>();
                }
                if (!shaped || layer.firstStep < 0 || layer.lastStep > 20 || layer.firstStep > layer.lastStep
                    || (layer.travels && layer.firstStep == layer.lastStep))
                {
                    errorMessage = "world.yml loadingAnimations " + page
                        + " layers need texture, at: [x, y], steps: [first, last] within 0-20 and an optional "
                          "to: [x, y] over at least two steps";
                    return false;
                }
                layers.push_back(layer);
            }
        }
    }

    if (const YAML::Node completionNode = root["completion"])
    {
        WorldCompletionDefinition &completion = manifest.completion;

        if (!completionNode.IsMap() || completionNode["qbit"].as<uint32_t>(0) == 0
            || completionNode["art"].as<std::string>("").empty() || completionNode["headline"].as<std::string>("").empty())
        {
            errorMessage = "world.yml completion must declare a qbit, art and a headline";
            return false;
        }

        completion.declared = true;
        completion.qbit = completionNode["qbit"].as<uint32_t>();
        completion.continent = completionNode["continent"].as<std::string>("");
        completion.art = completionNode["art"].as<std::string>();
        completion.headline = completionNode["headline"].as<std::string>();
        completion.text = completionNode["text"].as<std::string>("");

        if (const YAML::Node layoutNode = completionNode["layout"])
        {
            const YAML::Node textNode = layoutNode["text"];
            const YAML::Node markNode = layoutNode["mark"];

            if (!textNode.IsSequence() || textNode.size() != 4 || !markNode.IsSequence() || markNode.size() != 3)
            {
                errorMessage = "world.yml completion layout must give text [left, top, right, bottom] and mark [x, y, "
                               "height]";
                return false;
            }

            completion.layout.declared = true;

            for (size_t index = 0; index < 4; ++index)
            {
                completion.layout.text[index] = textNode[index].as<float>();
            }

            for (size_t index = 0; index < 3; ++index)
            {
                completion.layout.mark[index] = markNode[index].as<float>();
            }

            completion.layout.drawHeadline = layoutNode["draw_headline"].as<bool>(true);
        }

        if (const YAML::Node variantsNode = completionNode["variants"])
        {
            for (const YAML::Node &variantNode : variantsNode)
            {
                WorldCompletionDefinition::Variant variant;
                variant.qbit = variantNode["qbit"].as<uint32_t>(0);
                variant.headline = variantNode["headline"].as<std::string>(completion.headline);
                variant.text = variantNode["text"].as<std::string>(completion.text);

                if (variant.qbit == 0)
                {
                    errorMessage = "world.yml completion variants must each declare a qbit";
                    return false;
                }

                completion.variants.push_back(std::move(variant));
            }
        }
    }

    if (const YAML::Node ambienceNode = root["ambience"])
    {
        if (!ambienceNode.IsMap())
        {
            errorMessage = "world.yml ambience must map map files to sound names";
            return false;
        }

        for (const auto &entry : ambienceNode)
        {
            std::vector<WorldManifest::AmbienceChoice> &choices =
                manifest.ambience[toLowerCopy(entry.first.as<std::string>())];

            if (entry.second.IsScalar())
            {
                choices.push_back({entry.second.as<std::string>()});
                continue;
            }

            if (!entry.second.IsSequence())
            {
                errorMessage = "world.yml ambience values are a sound name or a list of {sound, qbit, until_qbit}";
                return false;
            }

            for (const YAML::Node &choiceNode : entry.second)
            {
                if (!choiceNode.IsMap() || choiceNode["sound"].as<std::string>("").empty())
                {
                    errorMessage = "world.yml ambience choices need a sound";
                    return false;
                }

                choices.push_back({choiceNode["sound"].as<std::string>(), choiceNode["qbit"].as<uint32_t>(0),
                    choiceNode["until_qbit"].as<uint32_t>(0)});
            }
        }

        manifest.ambienceVolume = root["ambienceVolume"].as<float>(0.6f);
    }

    if (const YAML::Node areasNode = root["musicAreas"])
    {
        for (const auto &mapEntry : areasNode)
        {
            std::vector<WorldManifest::MusicArea> &areas =
                manifest.musicAreas[toLowerCopy(mapEntry.first.as<std::string>())];

            for (const YAML::Node &areaNode : mapEntry.second)
            {
                const std::vector<float> rect = areaNode["rect"].as<std::vector<float>>();

                if (rect.size() != 4 || rect[0] >= rect[2] || rect[1] >= rect[3] || areaNode["track"].as<int>(0) <= 0)
                {
                    errorMessage = "world.yml musicAreas entries need a track and rect [minX, minY, maxX, maxY]";
                    return false;
                }

                areas.push_back({areaNode["track"].as<int>(), {rect[0], rect[1], rect[2], rect[3]},
                    areaNode["qbit"].as<uint32_t>(0), areaNode["until_qbit"].as<uint32_t>(0)});
            }
        }
    }

    if (const YAML::Node musicNode = root["music"])
    {
        if (!musicNode.IsMap())
        {
            errorMessage =
                "world.yml music must be a map of repeat, repeatGapSeconds, battleTrack and battleFadeSeconds";
            return false;
        }

        manifest.music.repeat = musicNode["repeat"].as<bool>(true);
        manifest.music.repeatGapSeconds = musicNode["repeatGapSeconds"].as<float>(0.0f);
        manifest.music.battleTrack = musicNode["battleTrack"].as<int>(0);
        manifest.music.battleFadeSeconds = musicNode["battleFadeSeconds"].as<float>(2.5f);

        if (manifest.music.repeatGapSeconds < 0.0f || manifest.music.battleTrack < 0
            || manifest.music.battleFadeSeconds <= 0.0f)
        {
            errorMessage = "world.yml music needs repeatGapSeconds >= 0, battleTrack >= 0 and battleFadeSeconds > 0";
            return false;
        }
    }

    if (const YAML::Node soundsNode = root["ambientSounds"])
    {
        const YAML::Node dayNode = soundsNode["dayHours"];

        if (!soundsNode.IsMap() || (dayNode && (!dayNode.IsSequence() || dayNode.size() != 2)))
        {
            errorMessage = "world.yml ambientSounds must be a map of dayHours [start, end] and pan";
            return false;
        }

        if (dayNode)
        {
            manifest.ambientSounds.dayStartHour = dayNode[0].as<float>();
            manifest.ambientSounds.dayEndHour = dayNode[1].as<float>();
        }

        manifest.ambientSounds.pan = soundsNode["pan"].as<bool>(true);
        const WorldAmbientSoundDefinition &sounds = manifest.ambientSounds;

        if (sounds.dayStartHour < 0.0f || sounds.dayStartHour >= sounds.dayEndHour || sounds.dayEndHour > 24.0f)
        {
            errorMessage = "world.yml ambientSounds dayHours must be [start, end] within 0-24, start first";
            return false;
        }
    }

    if (const YAML::Node hirelingsNode = root["tavernHirelings"])
    {
        if (!hirelingsNode.IsScalar())
        {
            errorMessage = "world.yml tavernHirelings must be true or false";
            return false;
        }

        manifest.tavernHirelings = hirelingsNode.as<bool>();
    }

    if (const YAML::Node streetNpcsNode = root["streetNpcs"])
    {
        if (!streetNpcsNode.IsScalar())
        {
            errorMessage = "world.yml streetNpcs must be true or false";
            return false;
        }

        manifest.streetNpcs = streetNpcsNode.as<bool>();
    }

    if (const YAML::Node groupNewsNode = root["streetNpcGroupNews"])
    {
        if (!groupNewsNode.IsScalar())
        {
            errorMessage = "world.yml streetNpcGroupNews must be true or false";
            return false;
        }

        manifest.streetNpcGroupNews = groupNewsNode.as<bool>();
    }

    if (const YAML::Node blockNode = root["friendlyActorsBlockParty"])
    {
        if (!blockNode.IsScalar())
        {
            errorMessage = "world.yml friendlyActorsBlockParty must be true or false";
            return false;
        }

        manifest.friendlyActorsBlockParty = blockNode.as<bool>();
    }

    if (const YAML::Node nearInspectNode = root["nearActorInspect"])
    {
        if (!nearInspectNode.IsScalar())
        {
            errorMessage = "world.yml nearActorInspect must be true or false";
            return false;
        }

        manifest.nearActorInspect = nearInspectNode.as<bool>();
    }

    if (const YAML::Node followersNode = root["npcFollowers"])
    {
        if (!followersNode.IsScalar())
        {
            errorMessage = "world.yml npcFollowers must be true or false";
            return false;
        }

        manifest.npcFollowers = followersNode.as<bool>();
    }

    if (const YAML::Node formationsNode = root["formations"])
    {
        if (!formationsNode.IsScalar())
        {
            errorMessage = "world.yml formations must be true or false";
            return false;
        }

        manifest.formations = formationsNode.as<bool>();
    }

    if (const YAML::Node fleetFootNode = root["fleetFoot"])
    {
        if (!fleetFootNode.IsScalar())
        {
            errorMessage = "world.yml fleetFoot must be true or false";
            return false;
        }

        manifest.fleetFoot = fleetFootNode.as<bool>();
    }

    if (const YAML::Node combatLogNode = root["combatLog"])
    {
        if (!combatLogNode.IsScalar())
        {
            errorMessage = "world.yml combatLog must be true or false";
            return false;
        }

        manifest.combatLog = combatLogNode.as<bool>();
    }

    if (const YAML::Node glowNode = root["surfaceGlowContent"])
    {
        if (!glowNode.IsScalar())
        {
            errorMessage = "world.yml surfaceGlowContent must be true or false";
            return false;
        }

        manifest.surfaceGlowContent = glowNode.as<bool>();
    }

    if (const YAML::Node cullingNode = root["backFaceCulling"])
    {
        const std::optional<BackFaceCulling> culling =
            cullingNode.IsScalar() ? parseBackFaceCulling(cullingNode.as<std::string>()) : std::nullopt;
        if (!culling)
        {
            errorMessage = "world.yml backFaceCulling must be original, twins or off";
            return false;
        }

        manifest.backFaceCulling = *culling;
    }

    if (const YAML::Node chestArtifactsNode = root["chestArtifactsOnly"])
    {
        if (!chestArtifactsNode.IsScalar())
        {
            errorMessage = "world.yml chestArtifactsOnly must be true or false";
            return false;
        }

        manifest.chestArtifactsOnly = chestArtifactsNode.as<bool>();
    }

    if (const YAML::Node groundGoldNode = root["groundGoldByItemTier"])
    {
        if (!groundGoldNode.IsScalar())
        {
            errorMessage = "world.yml groundGoldByItemTier must be true or false";
            return false;
        }

        manifest.groundGoldByItemTier = groundGoldNode.as<bool>();
    }

    if (const YAML::Node baseItemsNode = root["baseItemIds"])
    {
        const bool pair = baseItemsNode.IsSequence() && baseItemsNode.size() == 2;
        const uint32_t first = pair ? baseItemsNode[0].as<uint32_t>() : 0;
        const uint32_t last = pair ? baseItemsNode[1].as<uint32_t>() : 0;

        if (first == 0 || first > last)
        {
            errorMessage = "world.yml baseItemIds must be [first, last] item ids, first at least 1";
            return false;
        }

        manifest.baseItemIds = std::make_pair(first, last);
    }

    if (const YAML::Node globalCommonNode = root["globalCommon"])
    {
        if (!globalCommonNode.IsScalar())
        {
            errorMessage = "world.yml globalCommon must be true or false";
            return false;
        }

        manifest.globalCommon = globalCommonNode.as<bool>();
    }

    if (const YAML::Node openAirNode = root["openAirMaps"])
    {
        if (!openAirNode.IsSequence())
        {
            errorMessage = "world.yml openAirMaps must be a list of map file names";
            return false;
        }

        for (const YAML::Node &mapNode : openAirNode)
        {
            if (!mapNode.IsScalar() || mapNode.as<std::string>().empty())
            {
                errorMessage = "world.yml openAirMaps must be a list of map file names";
                return false;
            }

            manifest.openAirMaps.push_back(toLowerCopy(mapNode.as<std::string>()));
        }
    }

    if (const YAML::Node noTeleportNode = root["noTeleportMaps"])
    {
        if (!noTeleportNode.IsSequence())
        {
            errorMessage = "world.yml noTeleportMaps must be a list of map file names";
            return false;
        }

        for (const YAML::Node &mapNode : noTeleportNode)
        {
            if (!mapNode.IsScalar() || mapNode.as<std::string>().empty())
            {
                errorMessage = "world.yml noTeleportMaps must be a list of map file names";
                return false;
            }

            manifest.noTeleportMaps.push_back(toLowerCopy(mapNode.as<std::string>()));
        }
    }

    if (const YAML::Node sharedNode = root["sharedScripts"])
    {
        const std::string sharedError =
            "world.yml sharedScripts must be a list of .lua paths under engine/scripts/shared/";

        if (!sharedNode.IsSequence())
        {
            errorMessage = sharedError;
            return false;
        }

        for (const YAML::Node &scriptNode : sharedNode)
        {
            const std::string path = scriptNode.IsScalar() ? scriptNode.as<std::string>() : std::string();

            if (path.empty() || !toLowerCopy(path).ends_with(".lua") || path.find("..") != std::string::npos
                || path.front() == '/' || path.find('\\') != std::string::npos)
            {
                errorMessage = sharedError;
                return false;
            }

            manifest.sharedScripts.push_back(path);
        }
    }

    if (const YAML::Node lootPoolNode = root["lootPool"])
    {
        if (!lootPoolNode.IsScalar() || lootPoolNode.as<std::string>().empty())
        {
            errorMessage = "world.yml lootPool must be a package id";
            return false;
        }

        manifest.lootPool = toLowerCopy(lootPoolNode.as<std::string>());
    }

    const YAML::Node dependenciesNode = root["dependencies"];
    if (dependenciesNode)
    {
        if (!dependenciesNode.IsSequence())
        {
            errorMessage = "world.yml dependencies must be a sequence";
            return false;
        }

        std::unordered_set<std::string> dependencyIds;

        for (const YAML::Node &dependencyNode : dependenciesNode)
        {
            if (!dependencyNode.IsScalar())
            {
                errorMessage = "world.yml dependencies entries must be scalar package ids";
                return false;
            }

            const std::string dependencyId = normalizeWorldId(dependencyNode.as<std::string>());

            if (dependencyId.empty() || dependencyId == manifest.id || !dependencyIds.insert(dependencyId).second)
            {
                errorMessage = "world.yml dependencies contain an empty, self, or duplicate package id";
                return false;
            }

            manifest.dependencies.push_back(dependencyId);
        }
    }

    if (!parseContentIdRanges(root["idRanges"], "world.yml", manifest.idRanges, errorMessage))
    {
        return false;
    }

    const YAML::Node contributionsNode = root["tableContributions"];
    if (contributionsNode)
    {
        if (!contributionsNode.IsSequence())
        {
            errorMessage = "world.yml tableContributions must be a sequence";
            return false;
        }

        std::unordered_set<std::string> contributionKeys;

        for (const YAML::Node &contributionNode : contributionsNode)
        {
            if (!contributionNode.IsMap())
            {
                errorMessage = "world.yml tableContributions entries must be maps";
                return false;
            }

            TableContributionDefinition contribution = {};
            contribution.table = normalizedToken(scalarStringOrDefault(contributionNode, "table", {}));
            contribution.idDomain = normalizedToken(
                scalarStringOrDefault(contributionNode, "idDomain", contribution.table));
            contribution.path = scalarStringOrDefault(contributionNode, "path", {});
            contribution.sourceIdColumn = scalarUint32OrDefault(contributionNode, "sourceIdColumn", 0);
            contribution.canonicalIdColumn = scalarUint32OrDefault(contributionNode, "canonicalIdColumn", 0);
            const std::optional<TableContributionMode> mode =
                parseContributionMode(scalarStringOrDefault(contributionNode, "mode", {}));

            if (contribution.table.empty() || contribution.idDomain.empty() || !mode
                || !isSafePackageRelativePath(contribution.path))
            {
                errorMessage = "world.yml tableContributions contain an invalid table, mode, or relative path";
                return false;
            }

            contribution.mode = *mode;

            if (contribution.mode == TableContributionMode::Append
                && contribution.table == "items"
                && contribution.sourceIdColumn == contribution.canonicalIdColumn)
            {
                errorMessage = "world.yml item contribution requires distinct source and canonical id columns";
                return false;
            }

            const std::string contributionKey = contribution.table + "\n" + contribution.path;

            if (!contributionKeys.insert(contributionKey).second)
            {
                errorMessage = "world.yml tableContributions contain a duplicate table/path entry";
                return false;
            }

            if (contribution.mode == TableContributionMode::Append
                && manifest.findIdRange(contribution.idDomain) == nullptr)
            {
                errorMessage = "world.yml append contribution requires a declared id range for its table";
                return false;
            }

            manifest.tableContributions.push_back(std::move(contribution));
        }
    }

    manifest.loadedFromFile = true;
    return true;
}

}

const ContentIdRangeDefinition *WorldManifest::findIdRange(const std::string &domain) const
{
    const std::string normalizedDomain = normalizedToken(domain);

    for (const ContentIdRangeDefinition &range : idRanges)
    {
        if (range.domain == normalizedDomain)
        {
            return &range;
        }
    }

    return nullptr;
}

std::optional<WorldManifest> loadWorldManifest(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::string &virtualPath,
    const std::string &fallbackWorldId,
    std::string &errorMessage)
{
    errorMessage.clear();
    const std::optional<std::string> manifestText = assetFileSystem.readTextFile(virtualPath);

    if (!manifestText)
    {
        errorMessage = "could not read " + virtualPath;
        return std::nullopt;
    }

    WorldManifest manifest = buildDefaultWorldManifest(fallbackWorldId);

    try
    {
        const YAML::Node root = YAML::Load(*manifestText);

        if (!parseManifestRoot(root, manifest, errorMessage))
        {
            return std::nullopt;
        }
    }
    catch (const std::exception &exception)
    {
        errorMessage = "could not parse " + virtualPath + ": " + exception.what();
        return std::nullopt;
    }

    return manifest;
}

std::vector<std::string> worldSharedScriptPaths(
    const Engine::AssetFileSystem &assetFileSystem, const std::string &worldId)
{
    const std::string normalizedWorldId = normalizeWorldId(worldId);
    std::vector<std::string> paths;
    std::string manifestError;
    const std::optional<WorldManifest> manifest = normalizedWorldId.empty()
        ? std::nullopt
        : loadWorldManifest(assetFileSystem, "worlds/" + normalizedWorldId + "/world.yml", normalizedWorldId,
            manifestError);

    for (size_t index = 0; manifest && index < manifest->sharedScripts.size(); ++index)
    {
        paths.push_back("scripts/shared/" + manifest->sharedScripts[index]);

        if (!assetFileSystem.exists(paths.back()))
        {
            std::cerr << "worlds/" << normalizedWorldId << "/world.yml sharedScripts: no " << paths.back() << '\n';
        }
    }

    return paths;
}

bool isWorldPackageMounted(const Engine::AssetFileSystem &assetFileSystem, const std::string &worldId)
{
    const std::string normalizedWorldId = normalizeWorldId(worldId);
    return !normalizedWorldId.empty() && assetFileSystem.exists("worlds/" + normalizedWorldId + "/world.yml");
}

std::vector<std::string> surfaceGlowListWorlds(
    const std::vector<WorldManifest> &mountedWorlds,
    const std::string &mapWorldId,
    bool surfaceMaterials)
{
    const std::string worldId = normalizeWorldId(mapWorldId);
    const bool declared = !surfaceMaterials && std::any_of(mountedWorlds.begin(), mountedWorlds.end(),
        [&worldId](const WorldManifest &world)
        {
            return world.id == worldId && world.surfaceGlowContent;
        });
    std::vector<std::string> worlds;
    if (declared)
    {
        for (const WorldManifest &world : mountedWorlds)
        {
            worlds.push_back(world.id);
        }
    }
    return worlds;
}

const WorldManifest::DeathPoint *findWorldDeathPoint(
    const std::vector<WorldManifest> &manifests,
    const std::string &worldId,
    int area)
{
    const std::string id = normalizeWorldId(worldId);

    for (const WorldManifest &manifest : manifests)
    {
        if (manifest.id != id)
        {
            continue;
        }

        for (const WorldManifest::DeathPoint &point : manifest.deathPoints)
        {
            if (area != 0 && point.area == area)
            {
                return &point;
            }
        }
    }

    return nullptr;
}

bool loadMountedWorldManifests(
    const Engine::AssetFileSystem &assetFileSystem,
    std::vector<WorldManifest> &manifests,
    std::string &errorMessage)
{
    manifests.clear();
    errorMessage.clear();

    for (const std::string &worldPackageId : assetFileSystem.enumerate("worlds"))
    {
        const std::string normalizedPackageId = normalizeWorldId(worldPackageId);

        if (normalizedPackageId.empty())
        {
            continue;
        }

        const std::string manifestPath = "worlds/" + normalizedPackageId + "/world.yml";
        std::string manifestError;
        const std::optional<WorldManifest> manifest =
            loadWorldManifest(assetFileSystem, manifestPath, normalizedPackageId, manifestError);

        if (!manifest)
        {
            if (assetFileSystem.exists(manifestPath))
            {
                errorMessage = "failed to load " + manifestPath + ": " + manifestError;
                return false;
            }

            continue;
        }

        if (manifest->id != normalizedPackageId)
        {
            errorMessage = "manifest id '" + manifest->id + "' does not match package path '"
                + normalizedPackageId + "'";
            return false;
        }

        manifests.push_back(*manifest);
    }

    std::sort(
        manifests.begin(),
        manifests.end(),
        [](const WorldManifest &left, const WorldManifest &right)
        {
            return left.id < right.id;
        });

    std::unordered_set<std::string> mountedPackageIds = {"engine"};

    for (const WorldManifest &manifest : manifests)
    {
        if (!mountedPackageIds.insert(manifest.id).second)
        {
            errorMessage = "duplicate mounted content package id: " + manifest.id;
            return false;
        }
    }

    for (const WorldManifest &manifest : manifests)
    {
        for (const std::string &dependency : manifest.dependencies)
        {
            if (!mountedPackageIds.contains(dependency))
            {
                errorMessage = "mounted content package '" + manifest.id + "' requires missing package '"
                    + dependency + "'";
                return false;
            }
        }
    }

    return true;
}

WorldManifest loadActiveWorldManifestOrDefault(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::string &worldId,
    std::string &errorMessage)
{
    WorldManifest manifest = buildDefaultWorldManifest(worldId);
    const std::optional<std::string> manifestText = assetFileSystem.readTextFile("world.yml");

    if (!manifestText)
    {
        return manifest;
    }

    try
    {
        const YAML::Node root = YAML::Load(*manifestText);
        parseManifestRoot(root, manifest, errorMessage);
    }
    catch (const std::exception &exception)
    {
        errorMessage = std::string("could not parse world.yml: ") + exception.what();
    }

    return manifest;
}


bool parseContentIdRanges(
    const YAML::Node &node,
    const std::string &owner,
    std::vector<ContentIdRangeDefinition> &ranges,
    std::string &errorMessage)
{
    if (!node)
    {
        return true;
    }

    if (!node.IsMap())
    {
        errorMessage = owner + " idRanges must be a map";
        return false;
    }

    std::unordered_set<std::string> domains;

    for (YAML::const_iterator iterator = node.begin(); iterator != node.end(); ++iterator)
    {
        if (!iterator->first.IsScalar() || !iterator->second.IsMap())
        {
            errorMessage = owner + " idRanges entries must map a domain to a range";
            return false;
        }

        ContentIdRangeDefinition range = {};
        range.domain = normalizedToken(iterator->first.as<std::string>());
        range.begin = scalarUint32OrDefault(iterator->second, "begin", 0);
        range.end = scalarUint32OrDefault(iterator->second, "end", 0);

        if (range.domain.empty() || range.begin == 0 || range.begin > range.end || !domains.insert(range.domain).second)
        {
            errorMessage = owner + " idRanges contain an invalid or duplicate domain range";
            return false;
        }

        ranges.push_back(std::move(range));
    }

    return true;
}

std::optional<std::string> overlappingContentIdRange(
    const std::vector<ContentIdRangeDefinition> &left,
    const std::vector<ContentIdRangeDefinition> &right)
{
    for (const ContentIdRangeDefinition &first : left)
    {
        for (const ContentIdRangeDefinition &second : right)
        {
            if (first.domain == second.domain && first.begin <= second.end && second.begin <= first.end)
            {
                return first.domain;
            }
        }
    }

    return std::nullopt;
}

std::vector<std::string> worldLoadingPages(
    const WorldManifest &world,
    const MergedContinentSettingTable &continents,
    std::optional<uint32_t> mapContinentId,
    const std::string &mapFileName,
    bool includeFallbackPages)
{
    const auto mapPage = world.mapLoadingScreens.find(toLowerCopy(mapFileName));
    if (mapPage != world.mapLoadingScreens.end())
    {
        return {mapPage->second};
    }
    if (!includeFallbackPages)
    {
        return {};
    }

    std::vector<std::string> pages;
    const ContentIdRangeDefinition *pRange = world.findIdRange("continents");

    if (pRange != nullptr)
    {
        for (const MergedContinentSettingEntry &continent : continents.entries())
        {
            const bool worldContinent = continent.id >= pRange->begin && continent.id <= pRange->end;

            if (!worldContinent || (mapContinentId && *mapContinentId != continent.id))
            {
                continue;
            }

            for (const std::string &picture : continent.loadingPictures)
            {
                pages.push_back(std::filesystem::path(picture).stem().string());
            }
        }
    }

    return pages.empty() ? world.loadingScreens : pages;
}

int musicAreaTrack(const std::vector<WorldManifest::MusicArea> &areas, int mapTrack, float x, float y,
    const std::function<bool(uint32_t)> &hasQuestBit)
{
    for (const WorldManifest::MusicArea &area : areas)
    {
        if (x < area.rect[0] || x > area.rect[2] || y < area.rect[1] || y > area.rect[3])
        {
            continue;
        }

        // Story conditions are looked up only for a rectangle that holds the party (Hesper's cleansed and raze areas).
        if ((area.qbit != 0 && !hasQuestBit(area.qbit)) || (area.untilQBit != 0 && hasQuestBit(area.untilQBit)))
        {
            continue;
        }

        return area.track;
    }

    return mapTrack;
}
}
