// The driver of a fuzz target built without libFuzzer (a compiler other than clang): feeds every file it is given,
// and every file inside each folder it is given, to the target once. Under AddressSanitizer a reader bug still stops
// the run with a report.

#include <algorithm>
#include <cstddef>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <iterator>
#include <string>
#include <vector>

extern "C" int LLVMFuzzerTestOneInput(const uint8_t *pData, size_t size);

int main(int argc, char **argv)
{
    std::vector<std::filesystem::path> inputs;

    for (int index = 1; index < argc; ++index)
    {
        const std::string argument = argv[index];

        // libFuzzer's options (-max_total_time=...) mean nothing here.
        if (argument.starts_with("-"))
        {
            continue;
        }

        std::error_code error;

        if (std::filesystem::is_directory(argument, error))
        {
            for (const std::filesystem::directory_entry &entry :
                std::filesystem::recursive_directory_iterator(argument, error))
            {
                if (entry.is_regular_file(error))
                {
                    inputs.push_back(entry.path());
                }
            }
        }
        else
        {
            inputs.push_back(argument);
        }
    }

    std::sort(inputs.begin(), inputs.end());

    for (const std::filesystem::path &path : inputs)
    {
        std::ifstream file(path, std::ios::binary);
        const std::vector<uint8_t> bytes((std::istreambuf_iterator<char>(file)), std::istreambuf_iterator<char>());
        LLVMFuzzerTestOneInput(bytes.data(), bytes.size());
    }

    std::cout << "replayed " << inputs.size() << " inputs\n";
    return 0;
}
