#pragma once

#include "NetAddress.h"

#include <cstddef>
#include <cstdint>
#include <span>
#include <string>
#include <vector>

namespace OpenYAMM::NetSpike
{
// Writes fields one by one, little-endian, into a byte buffer.
class ByteWriter
{
public:
    void u8(uint8_t value);
    void u16(uint16_t value);
    void u32(uint32_t value);
    void u64(uint64_t value);
    void address(const NetAddress &value);
    // A length byte and the text, cut to `maxLength` (at most 255).
    void text(const std::string &value, size_t maxLength);
    void raw(std::span<const uint8_t> bytes);

    const std::vector<uint8_t> &bytes() const
    {
        return m_bytes;
    }

private:
    std::vector<uint8_t> m_bytes;
};

// Reads what ByteWriter wrote. A read past the end fails the reader and returns zero or empty; check ok() once at the
// end.
class ByteReader
{
public:
    explicit ByteReader(std::span<const uint8_t> bytes);

    uint8_t u8();
    uint16_t u16();
    uint32_t u32();
    uint64_t u64();
    NetAddress address();
    std::string text(size_t maxLength);
    std::span<const uint8_t> rest();

    bool ok() const
    {
        return !m_failed;
    }

private:
    bool take(size_t count, const uint8_t *&pBytes);

    std::span<const uint8_t> m_bytes;
    size_t m_offset = 0;
    bool m_failed = false;
};
}
