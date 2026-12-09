#include "game/fx/TimeStopScreenEffect.h"

#include <algorithm>
#include <cmath>

namespace OpenYAMM::Game
{
namespace
{
constexpr float Pi = 3.14159265358979323846f;
// A stop first seen with more than this already gone was under way (a loaded save): it shows held, no creation.
constexpr float LateStopSeconds = 0.5f;
// The creation's sigil: how long it burns and how it grows (screen heights).
constexpr float SigilSeconds = 0.8f;
constexpr float SigilStartRadius = 0.6f;
constexpr float SigilGrowth = 0.4f;
// The held look's dark edges.
constexpr float HeldVignette = 0.55f;
// The fracture: radial cracks and the rings between them (fractions of the distance to the farthest corner).
constexpr int RadialCracks = 14;
constexpr std::array<float, 10> RingFractions = {0.03f, 0.075f, 0.13f, 0.2f, 0.29f, 0.4f, 0.54f, 0.71f, 0.92f, 1.3f};
// Shards fall at this many screen heights per second squared.
constexpr float ShardGravity = 1.7f;

float smoothStep(float edge0, float edge1, float value)
{
    const float t = std::clamp((value - edge0) / (edge1 - edge0), 0.0f, 1.0f);
    return t * t * (3.0f - 2.0f * t);
}

float easeOut(float t, float power)
{
    return 1.0f - std::pow(1.0f - std::clamp(t, 0.0f, 1.0f), power);
}

// The distance from a point to the screen's farthest corner.
float farthestCorner(const std::array<float, 2> &point, float aspect)
{
    const float dx = std::max(point[0], aspect - point[0]);
    const float dy = std::max(point[1], 1.0f - point[1]);
    return std::sqrt(dx * dx + dy * dy);
}

// A small deterministic generator (PCG-style), so a seed always breaks the same way.
class FractureRandom
{
public:
    explicit FractureRandom(uint32_t seed)
        : m_state(seed * 747796405u + 2891336453u)
    {
    }

    float next()
    {
        m_state = m_state * 747796405u + 2891336453u;
        uint32_t word = ((m_state >> ((m_state >> 28u) + 4u)) ^ m_state) * 277803737u;
        word = (word >> 22u) ^ word;
        return float(word >> 8) / float(1u << 24);
    }

    float range(float low, float high)
    {
        return low + (high - low) * next();
    }

private:
    uint32_t m_state = 0;
};

std::array<float, 2> lerpPoint(const std::array<float, 2> &a, const std::array<float, 2> &b, float t)
{
    return {a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t};
}

float distance(const std::array<float, 2> &a, const std::array<float, 2> &b)
{
    return std::hypot(b[0] - a[0], b[1] - a[1]);
}

// A point between two others, pushed sideways: a crack's kink.
std::array<float, 2> kink(const std::array<float, 2> &a, const std::array<float, 2> &b, FractureRandom &random)
{
    const std::array<float, 2> middle = lerpPoint(a, b, random.range(0.35f, 0.65f));
    const float length = distance(a, b);
    const float side = random.range(-0.13f, 0.13f) * length;
    if (length <= 0.0f)
    {
        return middle;
    }
    return {middle[0] - (b[1] - a[1]) / length * side, middle[1] + (b[0] - a[0]) / length * side};
}

bool overlapsScreen(const std::vector<std::array<float, 2>> &points, float aspect)
{
    float minX = points.front()[0];
    float maxX = minX;
    float minY = points.front()[1];
    float maxY = minY;
    for (const std::array<float, 2> &point : points)
    {
        minX = std::min(minX, point[0]);
        maxX = std::max(maxX, point[0]);
        minY = std::min(minY, point[1]);
        maxY = std::max(maxY, point[1]);
    }
    return maxX > 0.0f && minX < aspect && maxY > 0.0f && minY < 1.0f;
}

// The area centroid of a closed outline (its vertex mean for a degenerate one).
std::array<float, 2> outlineCentroid(const std::vector<std::array<float, 2>> &outline)
{
    float area = 0.0f;
    float x = 0.0f;
    float y = 0.0f;
    for (size_t index = 0; index < outline.size(); ++index)
    {
        const std::array<float, 2> &a = outline[index];
        const std::array<float, 2> &b = outline[(index + 1) % outline.size()];
        const float cross = a[0] * b[1] - b[0] * a[1];
        area += cross;
        x += (a[0] + b[0]) * cross;
        y += (a[1] + b[1]) * cross;
    }
    if (std::abs(area) > 1.0e-7f)
    {
        return {x / (3.0f * area), y / (3.0f * area)};
    }
    std::array<float, 2> mean = {};
    for (const std::array<float, 2> &point : outline)
    {
        mean[0] += point[0] / float(outline.size());
        mean[1] += point[1] / float(outline.size());
    }
    return mean;
}

uint32_t packAbgr(float r, float g, float b, float a)
{
    const auto channel = [](float value)
    {
        return uint32_t(std::lround(std::clamp(value, 0.0f, 1.0f) * 255.0f));
    };
    return channel(r) | (channel(g) << 8) | (channel(b) << 16) | (channel(a) << 24);
}
}

TimeStopScreenTimeline::Events TimeStopScreenTimeline::update(
    float remainingSeconds,
    float totalSeconds,
    float deltaSeconds)
{
    Events events = {};
    const bool active = remainingSeconds > 0.0f && totalSeconds > 0.0f;
    const float step = std::max(deltaSeconds, 0.0f);
    // A new stop: while idle, or while the last one still shatters and a fresh one holds past its shatter point.
    const bool fresh = active && remainingSeconds > TimeStopEndShatterSeconds
        && (m_phase == Phase::Idle || m_phase == Phase::Shattering);

    if (fresh)
    {
        m_phase = Phase::Stopped;
        ++m_stopCount;
        const bool late = totalSeconds - remainingSeconds > LateStopSeconds;
        m_sinceStart = late ? TimeStopCastImpactSeconds + SigilSeconds : 0.0f;
        m_sinceShatter = 0.0f;
        events.started = true;
        return events;
    }

    if (m_phase == Phase::Stopped)
    {
        m_sinceStart += step;
        if (!active || remainingSeconds <= TimeStopEndShatterSeconds)
        {
            m_phase = Phase::Shattering;
            m_sinceShatter = 0.0f;
            events.shatterStarted = true;
        }
        return events;
    }

    if (m_phase == Phase::Shattering)
    {
        m_sinceShatter += step;
        if (m_sinceShatter >= TimeStopEndShatterSeconds + TimeStopShardSeconds)
        {
            m_phase = Phase::Idle;
        }
    }
    return events;
}

void TimeStopScreenTimeline::clear()
{
    m_phase = Phase::Idle;
    m_sinceStart = 0.0f;
    m_sinceShatter = 0.0f;
}

TimeStopScreenState TimeStopScreenTimeline::state(float aspect) const
{
    TimeStopScreenState state = {};
    if (m_phase == Phase::Idle || aspect <= 0.0f)
    {
        return state;
    }

    state.active = true;
    state.aspect = aspect;
    state.waveCentre = {aspect * 0.5f, 0.5f};
    state.fractureSeed = m_stopCount * 2654435761u + 977u;
    state.impact = timeStopImpactPoint(state.fractureSeed, aspect);
    // Past the corners by the front's width.
    const float waveReach = farthestCorner(state.waveCentre, aspect) + 0.2f;
    const float t = m_sinceStart;

    if (t < TimeStopCastImpactSeconds)
    {
        // Gathering: the picture draws in towards the caster, the edges darken, the colours begin to split and a
        // glow builds at the centre, faster and faster up to the impact.
        const float gather = std::clamp(t / TimeStopCastImpactSeconds, 0.0f, 1.0f);
        state.pull = 0.04f * gather * gather * gather;
        state.chroma = 0.006f * gather * gather;
        state.vignette = HeldVignette * gather * gather;
        state.glow = 0.45f * std::pow(gather, 4.0f);
    }
    else
    {
        // The impact: a white-violet flash, the picture kicked outward, a chromatic burst; the shockwave races to the
        // corners draining the colour behind it, and the great clock sigil burns across the screen, snapping round
        // and slowly turning as it fades.
        const float after = t - TimeStopCastImpactSeconds;
        const float progress = std::clamp(after / TimeStopWaveSeconds, 0.0f, 1.0f);
        state.waveRadius = waveReach * easeOut(progress, 2.2f);
        state.waveStrength = progress < 1.0f ? std::pow(1.0f - progress, 0.6f) : 0.0f;
        state.drain = 1.0f;
        state.pull = -0.035f * std::exp(-after / 0.07f);
        state.chroma = 0.022f * std::exp(-after / 0.16f) + 0.0012f;
        state.flash = 0.9f * std::exp(-after / 0.11f);
        state.vignette = HeldVignette + 0.2f * std::exp(-after / 0.25f);
        state.glow = 0.45f * std::exp(-after / 0.06f);
        const float sigilFade = 1.0f - smoothStep(0.08f, SigilSeconds, after);
        state.sigilAlpha = 0.8f * smoothStep(0.0f, 0.04f, after) * sigilFade * sigilFade;
        state.sigilRadius = SigilStartRadius + SigilGrowth * (1.0f - std::exp(-after / 0.45f));
        state.sigilAngle = 0.55f * std::exp(-after / 0.09f) - 0.12f * after;
    }

    if (m_phase == Phase::Shattering)
    {
        // Cracks race out from the impact while the picture is sucked inward; at the break a white flash, the
        // picture kicks out, the shards fly and the colour floods back from the impact point.
        const float tension = std::clamp(m_sinceShatter / TimeStopEndShatterSeconds, 0.0f, 1.0f);
        const float crack = std::clamp((m_sinceShatter - TimeStopEndCracksFromSeconds)
                / (TimeStopEndCracksToSeconds - TimeStopEndCracksFromSeconds), 0.0f, 1.0f);
        const float broken = m_sinceShatter - TimeStopEndShatterSeconds;
        state.shattering = true;
        state.crackProgress = easeOut(crack, 1.6f);
        state.waveRadius = std::max(state.waveRadius, waveReach);
        state.waveStrength = 0.0f;
        state.sigilAlpha = 0.0f;
        state.drain = 1.0f;
        // The sound's reversed suck-in: the picture drawn inward over the whole lead, the cracks on its glass ticks.
        state.pull = 0.018f * tension * tension;
        state.chroma = 0.0012f + 0.004f * tension * tension;
        state.flash = 0.0f;
        state.glow = 0.0f;
        state.vignette = HeldVignette + 0.15f * tension;

        if (broken >= 0.0f)
        {
            const float returning = std::clamp(broken / TimeStopColourReturnSeconds, 0.0f, 1.0f);
            state.breakSeconds = broken;
            state.flash = 0.85f * std::exp(-broken / 0.1f);
            state.chroma = 0.018f * std::exp(-broken / 0.2f);
            state.pull = -0.03f * std::exp(-broken / 0.06f);
            state.returnRadius = (farthestCorner(state.impact, aspect) + 0.2f) * easeOut(returning, 2.0f);
            state.returnStrength = 1.0f - returning;
            state.vignette = (HeldVignette + 0.15f) * (1.0f - easeOut(returning, 2.0f));
        }
    }
    return state;
}

float TimeStopScreenTimeline::dialAlpha() const
{
    if (m_phase == Phase::Stopped)
    {
        const float settle = TimeStopCastImpactSeconds + TimeStopWaveSeconds * 0.5f;
        return smoothStep(settle, settle + 0.35f, m_sinceStart);
    }
    if (m_phase == Phase::Shattering)
    {
        return 1.0f - std::clamp((m_sinceShatter - TimeStopEndShatterSeconds) / 0.12f, 0.0f, 1.0f);
    }
    return 0.0f;
}

std::array<float, 2> timeStopImpactPoint(uint32_t seed, float aspect)
{
    FractureRandom random(seed ^ 0x5bd1e995u);
    return {aspect * random.range(0.42f, 0.58f), random.range(0.4f, 0.55f)};
}

TimeStopFracture buildTimeStopFracture(uint32_t seed, float aspect)
{
    TimeStopFracture fracture;
    fracture.seed = seed;
    fracture.aspect = aspect;
    fracture.impact = timeStopImpactPoint(seed, aspect);

    if (aspect <= 0.0f)
    {
        return fracture;
    }

    FractureRandom random(seed);
    const std::array<float, 2> impact = fracture.impact;
    const float reach = farthestCorner(impact, aspect);
    constexpr int Rings = int(RingFractions.size());
    const float sector = 2.0f * Pi / float(RadialCracks);
    const float start = random.range(0.0f, 2.0f * Pi);

    // Corners of the web: [crack][ring], ring 0 the impact point itself.
    std::array<std::array<std::array<float, 2>, Rings + 1>, RadialCracks> corners = {};
    for (int crack = 0; crack < RadialCracks; ++crack)
    {
        const float angle = start + sector * (float(crack) + random.range(-0.3f, 0.3f));
        float previous = 0.0f;
        corners[crack][0] = impact;
        for (int ring = 1; ring <= Rings; ++ring)
        {
            const float gap = RingFractions[ring - 1] - (ring > 1 ? RingFractions[ring - 2] : 0.0f);
            const float radius = std::max(previous + gap * 0.4f,
                (RingFractions[ring - 1] + random.range(-0.3f, 0.3f) * gap) * reach);
            const float wobble = angle + random.range(-0.08f, 0.08f) * sector;
            corners[crack][ring] = {impact[0] + radius * std::cos(wobble), impact[1] + radius * std::sin(wobble)};
            previous = radius;
        }
    }

    // Each edge kinks once: the radial edge [crack][ring] runs from corner ring to ring + 1, the ring edge
    // [crack][ring] from crack to the next crack at that ring.
    std::array<std::array<std::array<float, 2>, Rings>, RadialCracks> radialKinks = {};
    std::array<std::array<std::array<float, 2>, Rings + 1>, RadialCracks> ringKinks = {};
    for (int crack = 0; crack < RadialCracks; ++crack)
    {
        const int next = (crack + 1) % RadialCracks;
        for (int ring = 0; ring < Rings; ++ring)
        {
            radialKinks[crack][ring] = kink(corners[crack][ring], corners[crack][ring + 1], random);
        }
        for (int ring = 1; ring <= Rings; ++ring)
        {
            ringKinks[crack][ring] = kink(corners[crack][ring], corners[next][ring], random);
        }
    }

    // When the spread reaches a point: radial cracks run fastest, rings follow from both of their ends.
    const auto arrival = [&](const std::array<float, 2> &point)
    {
        return distance(impact, point) / reach * 0.72f;
    };
    const auto widthAt = [&](const std::array<float, 2> &point)
    {
        return 0.003f * (1.0f - 0.55f * std::min(1.0f, distance(impact, point) / reach));
    };
    const auto addCrack = [&](const std::array<float, 2> &from, const std::array<float, 2> &to, float arriveFrom,
                              float speed)
    {
        const std::vector<std::array<float, 2>> ends = {from, to};
        if (!overlapsScreen(ends, aspect))
        {
            return;
        }
        TimeStopCrack crack;
        crack.from = from;
        crack.to = to;
        crack.arriveFrom = arriveFrom;
        crack.arriveTo = arriveFrom + distance(from, to) / reach * speed;
        crack.width = widthAt(from);
        fracture.cracks.push_back(crack);
    };

    for (int crack = 0; crack < RadialCracks; ++crack)
    {
        const int next = (crack + 1) % RadialCracks;
        for (int ring = 0; ring < Rings; ++ring)
        {
            const std::array<float, 2> &inner = corners[crack][ring];
            const std::array<float, 2> &bend = radialKinks[crack][ring];
            addCrack(inner, bend, arrival(inner), 0.72f);
            addCrack(bend, corners[crack][ring + 1], arrival(bend), 0.72f);
        }
        for (int ring = 1; ring <= Rings; ++ring)
        {
            // From both radial cracks to the kink between them, starting a little after each is reached.
            const std::array<float, 2> &left = corners[crack][ring];
            const std::array<float, 2> &right = corners[next][ring];
            const std::array<float, 2> &bend = ringKinks[crack][ring];
            // Real glass rings only in part: fewer of them further out, and some from one side only.
            const float shown = random.next();
            const float keep = ring <= 3 ? 0.8f : 0.5f;
            if (shown < keep)
            {
                addCrack(left, bend, arrival(left) + 0.04f, 1.1f);
            }
            if (shown < keep * 0.7f || (shown >= keep && shown < keep + 0.1f))
            {
                addCrack(right, bend, arrival(right) + 0.04f, 1.1f);
            }
        }
    }

    const auto addShard = [&](std::vector<std::array<float, 2>> outline)
    {
        if (outline.size() < 3 || !overlapsScreen(outline, aspect))
        {
            return;
        }
        TimeStopShard shard;
        shard.outline = std::move(outline);
        shard.centroid = outlineCentroid(shard.outline);
        const float away = distance(impact, shard.centroid);
        const float near = 1.0f - std::min(1.0f, away / reach);
        shard.arrival = arrival(shard.centroid);
        if (away > 1.0e-5f)
        {
            shard.direction = {(shard.centroid[0] - impact[0]) / away, (shard.centroid[1] - impact[1]) / away};
        }
        else
        {
            const float angle = random.range(0.0f, 2.0f * Pi);
            shard.direction = {std::cos(angle), std::sin(angle)};
        }
        // The pieces round the impact burst out fastest; the outer ones let go a moment later.
        shard.speed = random.range(0.25f, 0.55f) + 0.9f * near * near;
        shard.delay = (1.0f - near) * 0.1f + random.range(0.0f, 0.04f);
        shard.spin = random.range(-1.0f, 1.0f) * (1.5f + 3.0f * near);
        shard.tumble = random.range(2.5f, 7.0f);
        shard.tumbleAxis = random.range(0.0f, Pi);
        shard.approach = random.range(0.15f, 0.7f);
        const float slipAngle = random.range(0.0f, 2.0f * Pi);
        const float slip = random.range(0.0015f, 0.004f);
        shard.slip = {std::cos(slipAngle) * slip, std::sin(slipAngle) * slip};
        fracture.shards.push_back(std::move(shard));
    };

    for (int crack = 0; crack < RadialCracks; ++crack)
    {
        const int next = (crack + 1) % RadialCracks;
        // The splinters round the impact.
        addShard({impact, radialKinks[crack][0], corners[crack][1], ringKinks[crack][1], corners[next][1],
            radialKinks[next][0]});
        for (int ring = 1; ring < Rings; ++ring)
        {
            const std::array<float, 2> &a = corners[crack][ring];
            const std::array<float, 2> &b = corners[crack][ring + 1];
            const std::array<float, 2> &c = corners[next][ring + 1];
            const std::array<float, 2> &d = corners[next][ring];
            const std::array<float, 2> &ab = radialKinks[crack][ring];
            const std::array<float, 2> &bc = ringKinks[crack][ring + 1];
            const std::array<float, 2> &cd = radialKinks[next][ring];
            const std::array<float, 2> &da = ringKinks[crack][ring];
            const float split = random.next();
            if (ring >= 2 && split < 0.22f)
            {
                addShard({a, ab, b, bc, c});
                addShard({c, cd, d, da, a});
                addCrack(a, c, arrival(a) + 0.06f, 1.0f);
            }
            else if (ring >= 2 && split < 0.44f)
            {
                addShard({b, bc, c, cd, d});
                addShard({d, da, a, ab, b});
                addCrack(d, b, arrival(d) + 0.06f, 1.0f);
            }
            else
            {
                addShard({a, ab, b, bc, c, cd, d, da});
            }
        }
    }

    // The spread runs 0..1: the radial cracks reach the farthest corner at 0.85, the last rings near it are still
    // running at the break. Every piece has cracked loose by then.
    constexpr float Spread = 0.85f;
    for (TimeStopCrack &crack : fracture.cracks)
    {
        crack.arriveFrom /= Spread;
        crack.arriveTo /= Spread;
    }
    for (TimeStopShard &shard : fracture.shards)
    {
        shard.arrival = std::min(shard.arrival / Spread, 0.9f);
    }
    return fracture;
}

void appendTimeStopShatterVertices(
    const TimeStopFracture &fracture,
    float crackProgress,
    float breakSeconds,
    bool originBottomLeft,
    std::vector<TimeStopShatterVertex> &shards,
    std::vector<TimeStopShatterVertex> &cracks)
{
    const float aspect = fracture.aspect;
    if (aspect <= 0.0f)
    {
        return;
    }

    const auto vertex = [&](const std::array<float, 2> &screen, const std::array<float, 2> &picture, float edge,
                            float kind, uint32_t abgr)
    {
        TimeStopShatterVertex result;
        result.x = screen[0] / aspect * 2.0f - 1.0f;
        result.y = 1.0f - screen[1] * 2.0f;
        result.u = picture[0] / aspect;
        result.v = originBottomLeft ? 1.0f - picture[1] : picture[1];
        result.edge = edge;
        result.kind = kind;
        result.abgr = abgr;
        return result;
    };
    const bool broken = breakSeconds >= 0.0f;

    for (size_t shardIndex = 0; shardIndex < fracture.shards.size(); ++shardIndex)
    {
        const TimeStopShard &shard = fracture.shards[shardIndex];
        float shade = 1.0f;
        float glint = 0.0f;
        float rim = 0.0f;
        float alpha = 1.0f;
        std::array<float, 2> offset = {};
        float spin = 0.0f;
        float foreshorten = 1.0f;
        float scale = 1.0f;

        if (!broken)
        {
            // Cracking: the piece slips a little out of line once the cracks reach it.
            const float cracked = std::clamp((crackProgress - shard.arrival) / 0.25f, 0.0f, 1.0f);
            if (cracked <= 0.0f)
            {
                continue;
            }
            offset = {shard.slip[0] * cracked, shard.slip[1] * cracked};
            rim = 0.15f * cracked;
            // Neighbouring pieces catch the light a little differently.
            shade = 1.0f - 0.08f * cracked * float(shardIndex % 3);
        }
        else
        {
            const float flight = std::max(0.0f, breakSeconds - shard.delay);
            const float tumble = shard.tumble * flight;
            offset = {
                shard.slip[0] + shard.direction[0] * shard.speed * flight,
                shard.slip[1] + shard.direction[1] * shard.speed * flight + 0.5f * ShardGravity * flight * flight,
            };
            spin = shard.spin * flight;
            foreshorten = std::cos(tumble);
            scale = 1.0f + shard.approach * flight;
            shade = 0.7f + 0.3f * std::abs(foreshorten);
            // Flashes as its face turns towards the light (none at the break itself).
            glint = std::pow(std::abs(std::sin(tumble)), 14.0f) * 0.8f;
            rim = 0.45f;
            alpha = 1.0f - smoothStep(TimeStopShardSeconds * 0.55f, TimeStopShardSeconds, breakSeconds);
            if (alpha <= 0.0f)
            {
                continue;
            }
        }

        const float cosSpin = std::cos(spin);
        const float sinSpin = std::sin(spin);
        const std::array<float, 2> axis = {std::cos(shard.tumbleAxis), std::sin(shard.tumbleAxis)};
        const auto place = [&](const std::array<float, 2> &point)
        {
            const float x = point[0] - shard.centroid[0];
            const float y = point[1] - shard.centroid[1];
            const float turnedX = x * cosSpin - y * sinSpin;
            const float turnedY = x * sinSpin + y * cosSpin;
            const float along = (turnedX * axis[0] + turnedY * axis[1]) * foreshorten;
            const float across = -turnedX * axis[1] + turnedY * axis[0];
            return std::array<float, 2>{
                shard.centroid[0] + offset[0] + (along * axis[0] - across * axis[1]) * scale,
                shard.centroid[1] + offset[1] + (along * axis[1] + across * axis[0]) * scale,
            };
        };

        const uint32_t abgr = packAbgr(shade, glint, rim, alpha);
        const TimeStopShatterVertex centre = vertex(place(shard.centroid), shard.centroid, 1.0f, 0.0f, abgr);
        for (size_t index = 0; index < shard.outline.size(); ++index)
        {
            const std::array<float, 2> &a = shard.outline[index];
            const std::array<float, 2> &b = shard.outline[(index + 1) % shard.outline.size()];
            shards.push_back(centre);
            shards.push_back(vertex(place(a), a, 0.0f, 0.0f, abgr));
            shards.push_back(vertex(place(b), b, 0.0f, 0.0f, abgr));
        }
    }

    // The cracks burn while they spread and go out as the pieces part.
    const float crackAlpha = broken ? 1.0f - std::clamp(breakSeconds / 0.08f, 0.0f, 1.0f) : 1.0f;
    if (crackAlpha <= 0.0f)
    {
        return;
    }
    for (const TimeStopCrack &crack : fracture.cracks)
    {
        if (crackProgress <= crack.arriveFrom)
        {
            continue;
        }
        const float span = std::max(crack.arriveTo - crack.arriveFrom, 1.0e-4f);
        const float reached = std::clamp((crackProgress - crack.arriveFrom) / span, 0.0f, 1.0f);
        const std::array<float, 2> end = lerpPoint(crack.from, crack.to, reached);
        const float length = distance(crack.from, end);
        if (length <= 1.0e-5f)
        {
            continue;
        }
        // A quad four times the crack's width: a hot core and its glow.
        const float half = crack.width * 2.0f;
        const std::array<float, 2> side = {-(end[1] - crack.from[1]) / length * half,
            (end[0] - crack.from[0]) / length * half};
        // The tip is the brightest, where the glass is giving way.
        const uint32_t abgr = packAbgr(1.0f, 0.0f, 0.0f, crackAlpha);
        const TimeStopShatterVertex a = vertex({crack.from[0] + side[0], crack.from[1] + side[1]}, crack.from, 1.0f,
            1.0f, abgr);
        const TimeStopShatterVertex b = vertex({crack.from[0] - side[0], crack.from[1] - side[1]}, crack.from, -1.0f,
            1.0f, abgr);
        const TimeStopShatterVertex c = vertex({end[0] + side[0], end[1] + side[1]}, end, 1.0f, 1.0f, abgr);
        const TimeStopShatterVertex d = vertex({end[0] - side[0], end[1] - side[1]}, end, -1.0f, 1.0f, abgr);
        cracks.insert(cracks.end(), {a, b, c, c, b, d});
    }
}
}
