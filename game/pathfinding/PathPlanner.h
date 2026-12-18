#pragma once

#include "game/pathfinding/PathMap.h"
#include "game/pathfinding/PathfindingTypes.h"

namespace OpenYAMM::Game
{
// The body a route's straight stretches are tested with: wider for a walk that keeps off the walls
// (PathPlanRequest::preferredWallClearance).
PathObject pathObjectForStraightLine(const PathObject &object, float preferredWallClearance);
// Whether a route may go straight from one point to the other: that body passes, and away from the ends it keeps its
// radius from the walls (the trace alone lets a body that starts against a wall slide along it).
bool canGoStraight(const PathMap &map, const PathPoint &from, const PathPoint &to, const PathObject &object,
    float preferredWallClearance);

class PathPlanner
{
public:
    PathPlanResult plan(const PathMap &map, const PathPlanRequest &request);
};
}
