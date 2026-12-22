#pragma once

#include <array>
#include <cstdint>
#include <cstring>
#include <span>

namespace OpenYAMM::Engine
{
inline constexpr size_t ModVideoSizeLimit = 64 * 1024 * 1024;

// A single Ogg presentation. Check the lacing and stream limits before giving the file to the Ogg demuxer.
inline bool validModVideo(std::span<const uint8_t> bytes)
{
    if (bytes.size() > ModVideoSizeLimit)
    {
        return false;
    }

    struct Stream
    {
        uint32_t serial = 0;
        uint32_t sequence = 0;
        size_t packetBytes = 0;
        size_t packets = 0;
        bool ended = false;
    };
    std::array<Stream, 2> streams = {};
    bool dataStarted = false;
    while (!bytes.empty())
    {
        if (bytes.size() < 27 || std::memcmp(bytes.data(), "OggS", 4) != 0 || bytes[4] != 0 || bytes[5] > 7)
        {
            return false;
        }
        const uint8_t flags = bytes[5];
        const size_t count = bytes[26];
        if (!count || bytes.size() < 27 + count)
        {
            return false;
        }
        const auto little = [](const uint8_t *p)
        {
            return uint32_t(p[0]) | uint32_t(p[1]) << 8 | uint32_t(p[2]) << 16 | uint32_t(p[3]) << 24;
        };
        const uint32_t serial = little(bytes.data() + 14);
        const uint32_t sequence = little(bytes.data() + 18);
        const auto segments = bytes.subspan(27, count);
        bytes = bytes.subspan(27 + count);
        Stream *pStream = nullptr;
        if (flags & 2)
        {
            if (dataStarted || count != 1 || bytes.size() < segments[0])
            {
                return false;
            }
            const uint8_t *p = bytes.data();
            if (segments[0] == 42 && p[0] == 0x80 && std::memcmp(p + 1, "theora", 6) == 0)
            {
                const int width = (p[10] * 256 + p[11]) * 16;
                const int height = (p[12] * 256 + p[13]) * 16;
                if (!width || !height || width > 1920 || height > 1088)
                {
                    return false;
                }
                pStream = &streams[0];
            }
            else if (segments[0] == 30 && p[0] == 1 && std::memcmp(p + 1, "vorbis", 6) == 0)
            {
                if (p[11] < 1 || p[11] > 2 || little(p + 12) < 8000 || little(p + 12) > 48000)
                {
                    return false;
                }
                pStream = &streams[1];
            }
            else
            {
                return false;
            }
            for (const Stream &stream : streams)
            {
                if (stream.sequence && (stream.serial == serial || &stream == pStream))
                {
                    return false;
                }
            }
            pStream->serial = serial;
        }
        else
        {
            dataStarted = true;
            for (Stream &stream : streams)
            {
                if (stream.sequence && stream.serial == serial)
                {
                    pStream = &stream;
                }
            }
        }
        if (!pStream || pStream->ended || sequence != pStream->sequence++
            || bool(flags & 1) != (pStream->packetBytes != 0))
        {
            return false;
        }
        for (const uint8_t length : segments)
        {
            pStream->packetBytes += length;
            if (bytes.size() < length || pStream->packetBytes > 2 * 1024 * 1024)
            {
                return false;
            }
            bytes = bytes.subspan(length);
            if (length < 255)
            {
                pStream->packetBytes = 0;
                ++pStream->packets;
            }
        }
        pStream->ended = (flags & 4) != 0;
    }
    for (const Stream &stream : streams)
    {
        if (stream.sequence && (!stream.ended || stream.packetBytes || stream.packets < 4))
        {
            return false;
        }
    }
    return streams[0].ended;
}
}
