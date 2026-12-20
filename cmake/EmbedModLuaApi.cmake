# Writes OUT: a C++ file holding the text of the mod Lua API contract (SOURCE: game/events/ModLuaApi.yml), which
# game/events/ModLuaApi.cpp reads into the list the game enforces and Map Studio prints and checks against. Run as a
# script (cmake -P), as Map Studio's cmake/EmbedEventFunctions.cmake is.
file(READ "${SOURCE}" contract)
string(FIND "${contract}" ")oymodlua\"" clash)

if (NOT clash EQUAL -1)
    message(FATAL_ERROR "EmbedModLuaApi: ${SOURCE} holds the raw string's end marker )oymodlua\"")
endif()

string(LENGTH "${contract}" length)

if (length LESS 1000)
    message(FATAL_ERROR "EmbedModLuaApi: ${SOURCE} is only ${length} bytes; the contract is missing")
endif()

# Pieces of 4000 bytes: one string literal may not be longer than 16 KB for MSVC. The file is ASCII, so no character
# is cut in two.
set(pieces "")
set(offset 0)

while (offset LESS length)
    string(SUBSTRING "${contract}" ${offset} 4000 piece)
    string(APPEND pieces "R\"oymodlua(${piece})oymodlua\"\n")
    math(EXPR offset "${offset} + 4000")
endwhile()

file(WRITE "${OUT}" "// Generated from game/events/ModLuaApi.yml by cmake/EmbedModLuaApi.cmake.\n"
    "namespace OpenYAMM::Game\n{\nextern const char *const ModLuaApiContractText;\n"
    "const char *const ModLuaApiContractText =\n${pieces};\n}\n")
