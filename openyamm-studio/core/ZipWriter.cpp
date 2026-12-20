#include "core/ZipWriter.h"

#include <algorithm>
#include <array>
#include <limits>

namespace OpenYAMM::Studio
{
namespace
{
// Deflate (RFC 1951, section 3.2.5): the base of each length symbol 257..285 and of each distance symbol 0..29, with
// their extra bits.
constexpr std::array<uint16_t, 29> LengthBases = {3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 17, 19, 23, 27, 31, 35, 43, 51,
    59, 67, 83, 99, 115, 131, 163, 195, 227, 258};
constexpr std::array<uint8_t, 29> LengthExtraBits = {0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4,
    4, 4, 5, 5, 5, 5, 0};
constexpr std::array<uint16_t, 30> DistanceBases = {1, 2, 3, 4, 5, 7, 9, 13, 17, 25, 33, 49, 65, 97, 129, 193, 257, 385,
    513, 769, 1025, 1537, 2049, 3073, 4097, 6145, 8193, 12289, 16385, 24577};
constexpr std::array<uint8_t, 30> DistanceExtraBits = {0, 0, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 9,
    10, 10, 11, 11, 12, 12, 13, 13};

constexpr size_t WindowSize = 32768;
constexpr size_t MinMatch = 3;
constexpr size_t MaxMatch = 258;
// A match this long ends the search; at most this many earlier positions are tried for each position.
constexpr size_t NiceMatch = 128;
constexpr int MaxChain = 128;
constexpr uint32_t HashBits = 15;

class BitWriter
{
public:
    explicit BitWriter(std::string &out)
        : m_out(out)
    {
    }

    // `count` bits of `value`, least significant first (data elements and extra bits).
    void bits(uint32_t value, uint32_t count)
    {
        m_buffer |= static_cast<uint64_t>(value) << m_count;
        m_count += count;

        while (m_count >= 8)
        {
            m_out.push_back(static_cast<char>(m_buffer & 0xFFu));
            m_buffer >>= 8;
            m_count -= 8;
        }
    }

    // A Huffman code, most significant bit first.
    void code(uint32_t code, uint32_t length)
    {
        uint32_t reversed = 0;

        for (uint32_t bit = 0; bit < length; ++bit)
        {
            reversed |= ((code >> bit) & 1u) << (length - 1 - bit);
        }

        bits(reversed, length);
    }

    void flush()
    {
        if (m_count > 0)
        {
            m_out.push_back(static_cast<char>(m_buffer & 0xFFu));
        }

        m_buffer = 0;
        m_count = 0;
    }

private:
    std::string &m_out;
    uint64_t m_buffer = 0;
    uint32_t m_count = 0;
};

// The fixed literal/length code of `symbol` (0..287).
void writeLiteralLength(BitWriter &writer, uint32_t symbol)
{
    if (symbol <= 143)
    {
        writer.code(0x30 + symbol, 8);
    }
    else if (symbol <= 255)
    {
        writer.code(0x190 + symbol - 144, 9);
    }
    else if (symbol <= 279)
    {
        writer.code(symbol - 256, 7);
    }
    else
    {
        writer.code(0xC0 + symbol - 280, 8);
    }
}

void writeMatch(BitWriter &writer, size_t length, size_t distance)
{
    size_t lengthIndex = LengthBases.size() - 1;

    while (LengthBases[lengthIndex] > length)
    {
        --lengthIndex;
    }

    writeLiteralLength(writer, 257 + static_cast<uint32_t>(lengthIndex));
    writer.bits(static_cast<uint32_t>(length - LengthBases[lengthIndex]), LengthExtraBits[lengthIndex]);
    size_t distanceIndex = DistanceBases.size() - 1;

    while (DistanceBases[distanceIndex] > distance)
    {
        --distanceIndex;
    }

    writer.code(static_cast<uint32_t>(distanceIndex), 5);
    writer.bits(static_cast<uint32_t>(distance - DistanceBases[distanceIndex]), DistanceExtraBits[distanceIndex]);
}

uint32_t hashAt(const std::string &data, size_t position)
{
    const uint32_t key = static_cast<uint32_t>(static_cast<uint8_t>(data[position])) << 16
        | static_cast<uint32_t>(static_cast<uint8_t>(data[position + 1])) << 8
        | static_cast<uint32_t>(static_cast<uint8_t>(data[position + 2]));
    return (key * 2654435761u) >> (32 - HashBits);
}

void putUint16(std::string &out, uint32_t value)
{
    out.push_back(static_cast<char>(value & 0xFFu));
    out.push_back(static_cast<char>((value >> 8) & 0xFFu));
}

void putUint32(std::string &out, uint32_t value)
{
    putUint16(out, value & 0xFFFFu);
    putUint16(out, value >> 16);
}

const std::array<uint32_t, 256> &crcTable()
{
    static const std::array<uint32_t, 256> Table = []
    {
        std::array<uint32_t, 256> table = {};

        for (uint32_t index = 0; index < 256; ++index)
        {
            uint32_t value = index;

            for (int bit = 0; bit < 8; ++bit)
            {
                value = (value & 1u) ? 0xEDB88320u ^ (value >> 1) : value >> 1;
            }

            table[index] = value;
        }

        return table;
    }();
    return Table;
}
}

uint32_t zipCrc32(const std::string &data)
{
    const std::array<uint32_t, 256> &table = crcTable();
    uint32_t crc = 0xFFFFFFFFu;

    for (const char character : data)
    {
        crc = table[(crc ^ static_cast<uint8_t>(character)) & 0xFFu] ^ (crc >> 8);
    }

    return crc ^ 0xFFFFFFFFu;
}

std::string deflateFixedHuffman(const std::string &data)
{
    std::string out;
    out.reserve(data.size() / 2 + 16);
    BitWriter writer(out);
    // BFINAL 1, BTYPE 01 (fixed Huffman codes).
    writer.bits(1, 1);
    writer.bits(1, 2);

    std::vector<int64_t> head(size_t(1) << HashBits, -1);
    std::vector<int64_t> previous(WindowSize, -1);
    const size_t size = data.size();
    const auto insert = [&](size_t position)
    {
        if (position + MinMatch <= size)
        {
            const uint32_t hash = hashAt(data, position);
            previous[position % WindowSize] = head[hash];
            head[hash] = static_cast<int64_t>(position);
        }
    };
    size_t position = 0;

    while (position < size)
    {
        size_t bestLength = 0;
        size_t bestDistance = 0;

        if (position + MinMatch <= size)
        {
            const size_t maxLength = std::min(MaxMatch, size - position);
            int64_t candidate = head[hashAt(data, position)];

            for (int chain = 0; chain < MaxChain && candidate >= 0
                 && position - static_cast<size_t>(candidate) <= WindowSize
                 && static_cast<size_t>(candidate) < position;
                 ++chain)
            {
                const size_t from = static_cast<size_t>(candidate);

                if (data[from + bestLength] == data[position + bestLength])
                {
                    size_t length = 0;

                    while (length < maxLength && data[from + length] == data[position + length])
                    {
                        ++length;
                    }

                    if (length > bestLength)
                    {
                        bestLength = length;
                        bestDistance = position - from;

                        if (length >= NiceMatch || length == maxLength)
                        {
                            break;
                        }
                    }
                }

                candidate = previous[from % WindowSize];
            }
        }

        if (bestLength >= MinMatch)
        {
            writeMatch(writer, bestLength, bestDistance);

            for (size_t index = 0; index < bestLength; ++index)
            {
                insert(position + index);
            }

            position += bestLength;
        }
        else
        {
            writeLiteralLength(writer, static_cast<uint8_t>(data[position]));
            insert(position);
            ++position;
        }
    }

    writeLiteralLength(writer, 256);
    writer.flush();
    return out;
}

bool buildZipArchive(const std::vector<ZipEntry> &entries, std::string &archive, std::string &errorMessage)
{
    constexpr uint32_t Limit = std::numeric_limits<uint32_t>::max();
    // 1980-01-01 00:00 in MS-DOS form; version 2.0, made on Unix; a regular file with mode 0644.
    constexpr uint32_t DosDate = (0u << 9) | (1u << 5) | 1u;
    constexpr uint32_t DosTime = 0;
    constexpr uint32_t VersionNeeded = 20;
    constexpr uint32_t VersionMadeBy = (3u << 8) | 20u;
    constexpr uint32_t ExternalAttributes = 0100644u << 16;
    constexpr uint32_t Utf8Flag = 0x0800;

    if (entries.size() > 0xFFFFu)
    {
        errorMessage = "a ZIP without ZIP64 holds at most 65535 files; this has " + std::to_string(entries.size());
        return false;
    }

    archive.clear();
    std::string directory;

    for (const ZipEntry &entry : entries)
    {
        if (entry.name.empty() || entry.name.size() > 0xFFFFu)
        {
            errorMessage = "a ZIP entry name must be 1 to 65535 bytes: '" + entry.name + "'";
            return false;
        }

        if (entry.data.size() >= Limit || archive.size() >= Limit)
        {
            errorMessage = entry.name + ": a ZIP without ZIP64 holds files and archives under 4 GiB";
            return false;
        }

        const uint32_t crc = zipCrc32(entry.data);
        std::string deflated = deflateFixedHuffman(entry.data);
        const bool store = deflated.size() >= entry.data.size();
        const std::string &payload = store ? entry.data : deflated;
        const uint32_t method = store ? 0 : 8;
        const bool ascii = std::all_of(entry.name.begin(), entry.name.end(),
            [](char character) { return static_cast<uint8_t>(character) < 0x80; });
        const uint32_t flags = ascii ? 0 : Utf8Flag;
        const uint32_t offset = static_cast<uint32_t>(archive.size());

        putUint32(archive, 0x04034B50u);
        putUint16(archive, VersionNeeded);
        putUint16(archive, flags);
        putUint16(archive, method);
        putUint16(archive, DosTime);
        putUint16(archive, DosDate);
        putUint32(archive, crc);
        putUint32(archive, static_cast<uint32_t>(payload.size()));
        putUint32(archive, static_cast<uint32_t>(entry.data.size()));
        putUint16(archive, static_cast<uint32_t>(entry.name.size()));
        putUint16(archive, 0);
        archive += entry.name;
        archive += payload;

        putUint32(directory, 0x02014B50u);
        putUint16(directory, VersionMadeBy);
        putUint16(directory, VersionNeeded);
        putUint16(directory, flags);
        putUint16(directory, method);
        putUint16(directory, DosTime);
        putUint16(directory, DosDate);
        putUint32(directory, crc);
        putUint32(directory, static_cast<uint32_t>(payload.size()));
        putUint32(directory, static_cast<uint32_t>(entry.data.size()));
        putUint16(directory, static_cast<uint32_t>(entry.name.size()));
        putUint16(directory, 0);
        putUint16(directory, 0);
        putUint16(directory, 0);
        putUint16(directory, 0);
        putUint32(directory, ExternalAttributes);
        putUint32(directory, offset);
        directory += entry.name;
    }

    if (archive.size() + directory.size() >= Limit)
    {
        errorMessage = "the archive would be over 4 GiB, which needs ZIP64";
        return false;
    }

    const uint32_t directoryOffset = static_cast<uint32_t>(archive.size());
    archive += directory;
    putUint32(archive, 0x06054B50u);
    putUint16(archive, 0);
    putUint16(archive, 0);
    putUint16(archive, static_cast<uint32_t>(entries.size()));
    putUint16(archive, static_cast<uint32_t>(entries.size()));
    putUint32(archive, static_cast<uint32_t>(directory.size()));
    putUint32(archive, directoryOffset);
    putUint16(archive, 0);
    return true;
}
}
