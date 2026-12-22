#pragma once

#include "game/indoor/IndoorMapData.h"
#include "game/maps/MapDeltaData.h"

#include <bx/math.h>

#include <array>
#include <cstdint>
#include <optional>
#include <span>
#include <vector>

namespace OpenYAMM::Game
{
// Rotating movers, MM9 door behaviours and ladders: the pure part (docs/INDOOR_ROTATING_MOVERS_AND_LADDERS.md).

// p' = R (p - pivot) + pivot + translation.
struct IndoorRigidMotion
{
    std::array<float, 9> rotation = {1.0f, 0.0f, 0.0f, 0.0f, 1.0f, 0.0f, 0.0f, 0.0f, 1.0f};
    std::array<float, 3> pivot = {0.0f, 0.0f, 0.0f};
    std::array<float, 3> translation = {0.0f, 0.0f, 0.0f};

    bx::Vec3 apply(const bx::Vec3 &point) const;
    // The rotation alone, for directions.
    bx::Vec3 rotate(const bx::Vec3 &direction) const;
    IndoorRigidMotion inverse() const;
};

// `second` after `first`.
IndoorRigidMotion composeIndoorRigidMotions(const IndoorRigidMotion &second, const IndoorRigidMotion &first);

float indoorMoverEase(IndoorMoverEasing easing, float fraction);
// How open the door is at `distance` (0 closed, 1 open; distance runs from move_length closed to 0 open), eased.
float indoorMoverOpenFraction(const MapDeltaDoor &door, const IndoorMoverDefinition *pMover, float distance);
// A turn of `degrees` about the axis through `pivot`.
IndoorRigidMotion indoorAxisRotationMotion(const std::array<float, 3> &pivot, const std::array<float, 3> &axis,
    float degrees);
// The motion of a rotating or spinning mover from its stored offsets to its pose at `distance` (and `spinDegrees`
// into its spin, which turns first; the door's swing or linear travel carries the spun pose); nullopt for a door
// without a rotation or a spin, whose pose is the linear formula.
std::optional<IndoorRigidMotion> indoorRotatingMoverMotion(
    const MapDeltaDoor &door,
    const IndoorMoverDefinition *pMover,
    float distance,
    int8_t rotationDirection,
    float spinDegrees = 0.0f);
// A spinner's speed (a signed share of full speed) after `seconds` heading for `targetRate` (-1, 0 or 1): up at the
// spin-up pace, down at the spin-down pace; a reversal stops first.
float indoorMoverSpinRateStep(const IndoorMoverSpin &spin, float rate, float targetRate, float seconds);
// A rotating mover's vertices at `distance`: each stored vertex (the door's offsets) moved by the motion, rounded.
void applyIndoorRotatingMoverToVertices(
    const MapDeltaDoor &door,
    const IndoorRigidMotion &motion,
    std::vector<IndoorVertex> &vertices);
// The sign that swings the door's centre away from `activator`.
int8_t indoorMoverOpenAwayDirection(
    const MapDeltaDoor &door,
    const IndoorMoverDefinition &mover,
    const bx::Vec3 &activator);
// The farthest any vertex travels between the closed and the open pose (a chord for a rotation).
float indoorRotatingMoverMaxTravel(const MapDeltaDoor &door, const IndoorMoverRotation &rotation);

// A body for the mover rules: a vertical capsule standing at (x, y, footZ).
struct IndoorMoverBody
{
    float x = 0.0f;
    float y = 0.0f;
    float footZ = 0.0f;
    float radius = 37.0f;
    float height = 160.0f;
};

// Shortest distance between the body's capsule axis and a planar convex polygon.
float indoorBodyAxisPolygonDistance(
    const IndoorMoverBody &body,
    std::span<const bx::Vec3> polygon,
    bx::Vec3 *pClosestOnAxis = nullptr,
    bx::Vec3 *pClosestOnPolygon = nullptr);
bool indoorBodyTouchesPolygon(const IndoorMoverBody &body, std::span<const bx::Vec3> polygon);
// Whether a mover face moving from `previous` to `current` comes toward the body and within its radius.
bool indoorMoverFaceApproachesBody(
    const IndoorMoverBody &body,
    std::span<const bx::Vec3> previous,
    std::span<const bx::Vec3> current);
// Whether that face stops a mover that holds or reverses on bodies. A face that lay wholly beneath the body's feet is
// the floor it stands on (a lift, a pressure plate rising again): the mechanism support movement carries the body. A
// face whose back the body is behind moves the solid away from it (faces wind as BLV faces, normals outward), unless
// the face slides edge-on (`slideDirection`, a sliding mover's unit direction; zero for a rotating one): then its
// leading edge comes at the body on either side, as when a thin gate leaf rises or falls through a body standing on
// its line between its two faces.
bool indoorMoverFaceBlocksBody(
    const IndoorMoverBody &body,
    std::span<const bx::Vec3> previous,
    std::span<const bx::Vec3> current,
    const bx::Vec3 &slideDirection = {0.0f, 0.0f, 0.0f});
// Whether a leaf that stops on bodies passes the monsters all the same: a swinging door monsters open (scene
// `ai_open`), while it opens. A leaf that swings toward the monster that opened it would wait for it, and it for the
// leaf, for good (MM9's opening doors test no bodies). The party still holds it, and shutting it meets everyone.
bool indoorOpeningLeafPassesActors(const IndoorMapData &indoorMapData, const IndoorMoverDefinition &mover,
    uint16_t mechanismState);
// The move that takes the body clear of the polygon (zero when it does not touch it). `sideHint` points to the side
// of the polygon the body came from; it decides the direction when the polygon cuts through the body's axis.
bx::Vec3 indoorBodyPolygonClearance(
    const IndoorMoverBody &body,
    std::span<const bx::Vec3> polygon,
    const bx::Vec3 &sideHint);

// Ladders. The climber faces `facing` (toward the strip); `side` runs along the strip's width.
struct IndoorLadderFrame
{
    bx::Vec3 facing = {1.0f, 0.0f, 0.0f};
    bx::Vec3 side = {0.0f, 1.0f, 0.0f};
};

IndoorLadderFrame indoorLadderFrame(const IndoorLadder &ladder);
// Whether a body in this state may take hold of the ladder at all: standing, or in the air on a `grabInAir` ladder;
// never in the frame it jumps.
bool indoorLadderGrabAllowed(const IndoorLadder &ladder, bool grounded, bool jumpRequested);
// A leaning ladder: its top is not straight above its bottom. It is climbed along the line from bottom to top; an
// upright ladder's line is the vertical through its bottom, so every test below is the same for it as before.
bool indoorLadderLeans(const IndoorLadder &ladder);
// The strip's centre line at a foot height, clamped to the strip's bottom and top.
bx::Vec3 indoorLadderLinePoint(const IndoorLadder &ladder, float footZ);
// The body may grab the ladder: in front of the strip within reach, within its width and height, moving toward it.
bool indoorLadderCanGrab(
    const IndoorLadder &ladder,
    const IndoorMoverBody &body,
    float desiredVelocityX,
    float desiredVelocityY);

inline constexpr float IndoorLadderClimbSpeed = 192.0f;
inline constexpr float IndoorLadderRunClimbSpeed = 288.0f;
// How far in front of the strip a climber's body is held, and how far under the top one taken at the top starts.
inline constexpr float IndoorLadderHoldGap = 4.0f;
inline constexpr float IndoorLadderTopEntryDrop = 16.0f;

// A `grabAtTop` ladder: a standing body at `top_exit`'s height, within reach of the strip's top edge, walking toward
// the spot where the climb starts (`indoorLadderTopEntryPosition`).
bool indoorLadderCanGrabAtTop(
    const IndoorLadder &ladder,
    const IndoorMoverBody &body,
    float desiredVelocityX,
    float desiredVelocityY);
// Where a body taken at the top is held (x, y and foot height): in front of the strip, just under its top, across from
// where the body stands along the strip (a body's radius inside its ends).
bx::Vec3 indoorLadderTopEntryPosition(const IndoorLadder &ladder, const IndoorMoverBody &body);

struct IndoorLadderClimbStep
{
    // Velocity for the step: horizontal along the strip plus the pull that holds the body in front of it.
    float velocityX = 0.0f;
    float velocityY = 0.0f;
    float verticalVelocity = 0.0f;
    bool exitTop = false;
    bool detach = false;
};

// One climbing step from the player's movement (world velocity) and the Fly Up/Down input (+1, -1, 0). On a leaning
// ladder the step also moves the body along the line as it rises or descends. On a `grabAtTop` ladder, walking toward
// `top_exit` climbs and walking away from it descends when the movement is not toward or away from the strip.
IndoorLadderClimbStep indoorLadderClimbStep(
    const IndoorLadder &ladder,
    const IndoorMoverBody &body,
    float desiredVelocityX,
    float desiredVelocityY,
    int verticalInput,
    bool running,
    float deltaSeconds);
}
