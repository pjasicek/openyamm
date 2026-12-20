#pragma once

#include <yaml-cpp/yaml.h>

#include <cstddef>
#include <stdexcept>
#include <string>
#include <vector>

// YAML a mod ships (devdocs/modding/SECURITY.md). yaml-cpp stops nesting at 500 levels itself, but an alias shares
// its node: a few kilobytes of anchors that alias anchors read as billions of nodes once a reader walks them (the
// "billion laughs"). loadBoundedYaml refuses a document that expands past a budget no hand-written file reaches.
namespace OpenYAMM::Engine
{
// Whether `root`, walked whole with each alias counted every time it is reached, holds at most `limit` nodes.
inline bool yamlExpandsWithin(const YAML::Node &root, size_t limit)
{
    std::vector<YAML::Node> pending = {root};
    size_t visited = 0;

    while (!pending.empty())
    {
        const YAML::Node node = pending.back();
        pending.pop_back();

        if (++visited > limit)
        {
            return false;
        }

        if (node.IsSequence())
        {
            for (const YAML::Node &child : node)
            {
                pending.push_back(child);
            }
        }
        else if (node.IsMap())
        {
            for (const std::pair<YAML::Node, YAML::Node> &entry : node)
            {
                pending.push_back(entry.first);
                pending.push_back(entry.second);
            }
        }
    }

    return true;
}

// YAML::Load, refusing (with a YAML::Exception, as a syntax error is) a document whose aliases expand it past four
// nodes per byte of text: without aliases a document holds fewer nodes than bytes.
inline YAML::Node loadBoundedYaml(const std::string &text)
{
    YAML::Node root = YAML::Load(text);

    if (!yamlExpandsWithin(root, text.size() * 4 + 4096))
    {
        throw YAML::Exception(YAML::Mark::null_mark(), "its aliases expand it past any hand-written file");
    }

    return root;
}
}
