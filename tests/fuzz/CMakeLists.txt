# File reader fuzz targets (README.md beside this file). Built only with OPENYAMM_FUZZ in a build tree of its own; the
# top-level CMakeLists.txt then compiles everything with AddressSanitizer. With clang each target is a libFuzzer
# binary; with another compiler it links FuzzReplayMain.cpp and replays the files and folders it is given.

if (CMAKE_CXX_COMPILER_ID MATCHES "Clang")
    set(OPENYAMM_FUZZ_LIBFUZZER ON)
else()
    set(OPENYAMM_FUZZ_LIBFUZZER OFF)
    message(STATUS "OPENYAMM_FUZZ: ${CMAKE_CXX_COMPILER_ID} has no libFuzzer; the targets replay corpus folders")
endif()

# The shader compiler and its preprocessor and optimizer (build tools that compile the runtime shaders, never fed a
# mod's files) read out of bounds under ASan: built without it.
foreach(tool openyamm_shaderc openyamm_fcpp openyamm_glsl_optimizer)
    if (TARGET ${tool})
        target_compile_options(${tool} PRIVATE -fno-sanitize=address -fno-sanitize=fuzzer-no-link)
    endif()
endforeach()

function(openyamm_add_fuzz_target name)
    add_executable(${name} ${ARGN})

    if (NOT OPENYAMM_FUZZ_LIBFUZZER)
        target_sources(${name} PRIVATE FuzzReplayMain.cpp)
    endif()

    target_include_directories(${name} PRIVATE
        ${CMAKE_SOURCE_DIR}
        ${OPENYAMM_BX_SOURCE_DIR}/include
        ${OPENYAMM_BGFX_SOURCE_DIR}/include
        ${OPENYAMM_BIMG_SOURCE_DIR}/include
    )
    target_compile_features(${name} PRIVATE cxx_std_20)
    target_compile_definitions(${name} PRIVATE
        OPENYAMM_FUZZ_ASSETS_DIR="${OPENYAMM_DEV_ASSETS_DIR}"
    )
    target_link_libraries(${name} PRIVATE
        openyamm_game openyamm_bgfx SDL3::SDL3 ${OPENYAMM_LUA_TARGET} yaml-cpp::yaml-cpp)

    if (OPENYAMM_FUZZ_LIBFUZZER)
        target_link_options(${name} PRIVATE -fsanitize=fuzzer)
    endif()
endfunction()

openyamm_add_fuzz_target(openyamm_fuzz_blv FuzzBlv.cpp)
openyamm_add_fuzz_target(openyamm_fuzz_odm FuzzOdm.cpp)
openyamm_add_fuzz_target(openyamm_fuzz_indoor_lighting FuzzIndoorLighting.cpp)
openyamm_add_fuzz_target(openyamm_fuzz_outdoor_lighting FuzzOutdoorLighting.cpp)
openyamm_add_fuzz_target(openyamm_fuzz_lamps FuzzLamps.cpp)
openyamm_add_fuzz_target(openyamm_fuzz_landshade FuzzLandShade.cpp)
openyamm_add_fuzz_target(openyamm_fuzz_nav FuzzNav.cpp)
openyamm_add_fuzz_target(openyamm_fuzz_render FuzzRender.cpp)
openyamm_add_fuzz_target(openyamm_fuzz_scene_indoor FuzzSceneIndoor.cpp)
openyamm_add_fuzz_target(openyamm_fuzz_scene_outdoor FuzzSceneOutdoor.cpp)
openyamm_add_fuzz_target(openyamm_fuzz_glb FuzzGlb.cpp)
openyamm_add_fuzz_target(openyamm_fuzz_oytex FuzzOytex.cpp)
openyamm_add_fuzz_target(openyamm_fuzz_image FuzzImage.cpp)
openyamm_add_fuzz_target(openyamm_fuzz_wav FuzzWav.cpp)
openyamm_add_fuzz_target(openyamm_fuzz_ogv FuzzOgv.cpp)
openyamm_add_fuzz_target(openyamm_fuzz_music FuzzMusic.cpp)
openyamm_add_fuzz_target(openyamm_fuzz_po FuzzPo.cpp)
openyamm_add_fuzz_target(openyamm_fuzz_save FuzzSave.cpp)

add_custom_target(openyamm_fuzz)
add_dependencies(openyamm_fuzz
    openyamm_fuzz_blv openyamm_fuzz_odm openyamm_fuzz_indoor_lighting openyamm_fuzz_outdoor_lighting
    openyamm_fuzz_lamps openyamm_fuzz_landshade openyamm_fuzz_nav openyamm_fuzz_render openyamm_fuzz_scene_indoor
    openyamm_fuzz_scene_outdoor openyamm_fuzz_glb openyamm_fuzz_oytex openyamm_fuzz_image openyamm_fuzz_wav
    openyamm_fuzz_ogv openyamm_fuzz_music openyamm_fuzz_po openyamm_fuzz_save)
