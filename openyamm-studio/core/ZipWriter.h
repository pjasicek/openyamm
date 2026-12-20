#pragma once

#include <cstdint>
#include <filesystem>
#include <string>
#include <vector>

namespace OpenYAMM::Studio
{
// A ZIP archive whose bytes depend only on its entries (`oymap mod zip`, the release ZIP the mod registry pins by its
// SHA-256): entries in the order given, every timestamp 1980-01-01 00:00, every file mode 0644, no extra fields, no
// data descriptors, no ZIP64. Each file is deflated by this file's own encoder (fixed Huffman codes over a greedy
// LZ77 match search), so the result does not change with the zlib a machine has; a file that does not get smaller is
// stored.
struct ZipEntry
{
    // The path inside the archive, with '/' separators.
    std::string name;
    std::string data;
};

// The archive's bytes. False with the reason when an entry breaks a limit of the format without ZIP64 (more than
// 65535 entries, a file or the archive over 4 GiB, a name over 65535 bytes).
bool buildZipArchive(const std::vector<ZipEntry> &entries, std::string &archive, std::string &errorMessage);

// A raw deflate stream (RFC 1951) of `data`: one final block with the fixed Huffman codes.
std::string deflateFixedHuffman(const std::string &data);

// The CRC-32 of ZIP and gzip (polynomial 0xEDB88320).
uint32_t zipCrc32(const std::string &data);
}
