include_guard(GLOBAL)

option(OPENYAMM_GL_UNIFORM_CACHE "Skip unchanged desktop OpenGL uniform uploads." ON)

function(openyamm_bgfx_shader_platform outputVariable)
    if (ANDROID)
        set(shaderPlatform "android")
    elseif (WIN32)
        set(shaderPlatform "windows")
    elseif (IOS)
        set(shaderPlatform "ios")
    elseif (APPLE)
        set(shaderPlatform "osx")
    else()
        set(shaderPlatform "linux")
    endif()

    set(${outputVariable} "${shaderPlatform}" PARENT_SCOPE)
endfunction()

function(openyamm_bgfx_shader_targets outputVariable)
    if (ANDROID)
        set(shaderTargets "android|300_es|essl")
    # Desktop GLSL 1.50, the newest the bundled shaderc validates, has Android's ESSL 3.00 features (texelFetch, integer
    # maths, flat varyings), so one shader source behaves alike on both (docs/LIGHTING_AND_MATERIALS_ARCHITECTURE.md, D2).
    elseif (WIN32)
        set(shaderTargets "windows|150|glsl")
    elseif (APPLE)
        openyamm_bgfx_shader_platform(shaderPlatform)
        set(shaderTargets "${shaderPlatform}|metal|metal")
    else()
        set(shaderTargets "linux|150|glsl")
    endif()

    if (OPENYAMM_USE_VULKAN)
        openyamm_bgfx_shader_platform(shaderPlatform)
        list(APPEND shaderTargets "${shaderPlatform}|spirv|spirv")
    endif()

    set(${outputVariable} ${shaderTargets} PARENT_SCOPE)
endfunction()

function(openyamm_unpack_bgfx_shader_target targetValue platformVariable profileVariable directoryVariable)
    string(REPLACE "|" ";" targetParts "${targetValue}")
    list(GET targetParts 0 shaderPlatform)
    list(GET targetParts 1 shaderProfile)
    list(GET targetParts 2 shaderDirectory)
    set(${platformVariable} "${shaderPlatform}" PARENT_SCOPE)
    set(${profileVariable} "${shaderProfile}" PARENT_SCOPE)
    set(${directoryVariable} "${shaderDirectory}" PARENT_SCOPE)
endfunction()

function(openyamm_copy_runtime_shader_for_target shaderDirectory outputName)
    set(sourcePath "${OPENYAMM_BGFX_SOURCE_DIR}/examples/runtime/shaders/${shaderDirectory}/${outputName}")
    add_custom_command(
        OUTPUT "${OPENYAMM_RUNTIME_SHADER_DIR}/${shaderDirectory}/${outputName}"
        COMMAND ${CMAKE_COMMAND} -E make_directory "${OPENYAMM_RUNTIME_SHADER_DIR}/${shaderDirectory}"
        COMMAND ${CMAKE_COMMAND} -E copy_if_different
            "${sourcePath}"
            "${OPENYAMM_RUNTIME_SHADER_DIR}/${shaderDirectory}/${outputName}"
        DEPENDS "${sourcePath}"
        VERBATIM
    )
endfunction()

function(openyamm_copy_runtime_shader outputName)
    openyamm_bgfx_shader_targets(shaderTargets)
    foreach(shaderTarget IN LISTS shaderTargets)
        openyamm_unpack_bgfx_shader_target("${shaderTarget}" shaderPlatform shaderProfile shaderDirectory)
        openyamm_copy_runtime_shader_for_target("${shaderDirectory}" "${outputName}")
    endforeach()
endfunction()

function(openyamm_compile_bgfx_shader_for_target sourcePath shaderType outputName shaderPlatform shaderProfile shaderDirectory)
    set(shaderDefines)
    if (ARGN)
        list(APPEND shaderDefines --define "${ARGN}")
    endif()
    if (NOT TARGET openyamm_shaderc)
        message(FATAL_ERROR "openyamm_shaderc target is unavailable; set OPENYAMM_HOST_SHADERC when cross-compiling.")
    endif()

    add_custom_command(
        OUTPUT "${OPENYAMM_RUNTIME_SHADER_DIR}/${shaderDirectory}/${outputName}"
        COMMAND ${CMAKE_COMMAND} -E make_directory "${OPENYAMM_RUNTIME_SHADER_DIR}/${shaderDirectory}"
        COMMAND "$<TARGET_FILE:openyamm_shaderc>"
            --platform "${shaderPlatform}"
            -p "${shaderProfile}"
            --type "${shaderType}"
            ${shaderDefines}
            --varyingdef "${CMAKE_SOURCE_DIR}/game/shaders/varying.def.sc"
            -i "${CMAKE_SOURCE_DIR}/game/shaders"
            -i "${OPENYAMM_BGFX_SOURCE_DIR}/src"
            -i "${OPENYAMM_BGFX_SOURCE_DIR}/examples/common"
            -f "${sourcePath}"
            -o "${OPENYAMM_RUNTIME_SHADER_DIR}/${shaderDirectory}/${outputName}"
        DEPENDS
            "${sourcePath}"
            "${CMAKE_SOURCE_DIR}/game/shaders/varying.def.sc"
            "${CMAKE_SOURCE_DIR}/game/shaders/common.sh"
            "${CMAKE_SOURCE_DIR}/game/shaders/billboard_lit.sh"
            "${CMAKE_SOURCE_DIR}/game/shaders/sprite_indexed.sh"
            "${CMAKE_SOURCE_DIR}/game/shaders/outdoor_textured_fog.sh"
            "${CMAKE_SOURCE_DIR}/game/shaders/outdoor_terrain_materials.sh"
            "${CMAKE_SOURCE_DIR}/game/shaders/outdoor_terrain_vertex.sh"
            "${CMAKE_SOURCE_DIR}/game/shaders/terrain_material_layers.sh"
            "${CMAKE_SOURCE_DIR}/game/shaders/outdoor_sunlight.sh"
            "${CMAKE_SOURCE_DIR}/game/shaders/world_clip.sh"
            "${CMAKE_SOURCE_DIR}/game/shaders/water_surface.sh"
            "${CMAKE_SOURCE_DIR}/game/shaders/liquid_surface.sh"
            "${CMAKE_SOURCE_DIR}/game/shaders/outdoor_baked_lighting.sh"
            "${CMAKE_SOURCE_DIR}/game/shaders/sun_shadows.sh"
            "${CMAKE_SOURCE_DIR}/game/shaders/light_grid.sh"
            "${CMAKE_SOURCE_DIR}/game/shaders/ambient_occlusion.sh"
            "${CMAKE_SOURCE_DIR}/game/shaders/particle_shading.sh"
            "${CMAKE_SOURCE_DIR}/game/shaders/soft_particles.sh"
            "${CMAKE_SOURCE_DIR}/game/shaders/soft_particles_vertex.sh"
            "${CMAKE_SOURCE_DIR}/game/shaders/effect_ribbon.sh"
            "${CMAKE_SOURCE_DIR}/game/shaders/model_skin.sh"
            "${CMAKE_SOURCE_DIR}/game/shaders/model_static.sh"
            "${CMAKE_SOURCE_DIR}/game/shaders/outdoor_bmodel_lightmap.sh"
            "${CMAKE_SOURCE_DIR}/game/shaders/outdoor_lighting.sh"
            "${CMAKE_SOURCE_DIR}/game/shaders/sky_common.sh"
            "${CMAKE_SOURCE_DIR}/game/shaders/mist.sh"
            "${CMAKE_SOURCE_DIR}/game/shaders/weather_wetness.sh"
            "${CMAKE_SOURCE_DIR}/game/shaders/shield_common.sh"
            "${CMAKE_SOURCE_DIR}/game/shaders/surface_material.sh"
            "${CMAKE_SOURCE_DIR}/game/shaders/time_stop.sh"
            "${OPENYAMM_BGFX_SOURCE_DIR}/examples/common/shaderlib.sh"
            openyamm_shaderc
        VERBATIM
    )
endfunction()

function(openyamm_compile_bgfx_shader sourcePath shaderType outputName)
    openyamm_bgfx_shader_targets(shaderTargets)
    foreach(shaderTarget IN LISTS shaderTargets)
        openyamm_unpack_bgfx_shader_target("${shaderTarget}" shaderPlatform shaderProfile shaderDirectory)
        openyamm_compile_bgfx_shader_for_target(
            "${sourcePath}"
            "${shaderType}"
            "${outputName}"
            "${shaderPlatform}"
            "${shaderProfile}"
            "${shaderDirectory}"
            ${ARGN})
    endforeach()
endfunction()

function(openyamm_configure_bgfx_runtime)
    file(GLOB openyammAstcEncoderSources "${OPENYAMM_BIMG_SOURCE_DIR}/3rdparty/astc-encoder/source/*.cpp")
    set(openyammBxSources
        ${OPENYAMM_BX_SOURCE_DIR}/src/allocator.cpp
        ${OPENYAMM_BX_SOURCE_DIR}/src/bounds.cpp
        ${OPENYAMM_BX_SOURCE_DIR}/src/bx.cpp
        ${OPENYAMM_BX_SOURCE_DIR}/src/commandline.cpp
        ${OPENYAMM_BX_SOURCE_DIR}/src/crtnone.cpp
        ${OPENYAMM_BX_SOURCE_DIR}/src/debug.cpp
        ${OPENYAMM_BX_SOURCE_DIR}/src/dtoa.cpp
        ${OPENYAMM_BX_SOURCE_DIR}/src/easing.cpp
        ${OPENYAMM_BX_SOURCE_DIR}/src/file.cpp
        ${OPENYAMM_BX_SOURCE_DIR}/src/filepath.cpp
        ${OPENYAMM_BX_SOURCE_DIR}/src/hash.cpp
        ${OPENYAMM_BX_SOURCE_DIR}/src/math.cpp
        ${OPENYAMM_BX_SOURCE_DIR}/src/mutex.cpp
        ${OPENYAMM_BX_SOURCE_DIR}/src/os.cpp
        ${OPENYAMM_BX_SOURCE_DIR}/src/process.cpp
        ${OPENYAMM_BX_SOURCE_DIR}/src/semaphore.cpp
        ${OPENYAMM_BX_SOURCE_DIR}/src/settings.cpp
        ${OPENYAMM_BX_SOURCE_DIR}/src/sort.cpp
        ${OPENYAMM_BX_SOURCE_DIR}/src/string.cpp
        ${OPENYAMM_BX_SOURCE_DIR}/src/thread.cpp
        ${OPENYAMM_BX_SOURCE_DIR}/src/timer.cpp
        ${OPENYAMM_BX_SOURCE_DIR}/src/url.cpp
    )

    if (NOT TARGET openyamm_bgfx)
        find_package(Threads REQUIRED)

        if (NOT ANDROID AND NOT APPLE)
            find_package(OpenGL REQUIRED)
        endif()

        if (UNIX AND NOT APPLE AND NOT ANDROID)
            find_package(X11 REQUIRED)
        endif()

        add_library(openyamm_bgfx STATIC
            ${OPENYAMM_BGFX_SOURCE_DIR}/src/bgfx.cpp
            ${OPENYAMM_BGFX_SOURCE_DIR}/src/debug_renderdoc.cpp
            ${OPENYAMM_BGFX_SOURCE_DIR}/src/glcontext_egl.cpp
            ${OPENYAMM_BGFX_SOURCE_DIR}/src/glcontext_wgl.cpp
            ${OPENYAMM_BGFX_SOURCE_DIR}/src/renderer_agc.cpp
            ${OPENYAMM_BGFX_SOURCE_DIR}/src/renderer_d3d11.cpp
            ${OPENYAMM_BGFX_SOURCE_DIR}/src/renderer_d3d12.cpp
            ${OPENYAMM_BGFX_SOURCE_DIR}/src/renderer_gl.cpp
            ${OPENYAMM_BGFX_SOURCE_DIR}/src/renderer_gnm.cpp
            ${OPENYAMM_BGFX_SOURCE_DIR}/src/renderer_noop.cpp
            ${OPENYAMM_BGFX_SOURCE_DIR}/src/renderer_nvn.cpp
            ${OPENYAMM_BGFX_SOURCE_DIR}/src/renderer_vk.cpp
            ${OPENYAMM_BGFX_SOURCE_DIR}/src/renderer_webgpu.cpp
            ${OPENYAMM_BGFX_SOURCE_DIR}/src/shader.cpp
            ${OPENYAMM_BGFX_SOURCE_DIR}/src/shader_spirv.cpp
            ${OPENYAMM_BGFX_SOURCE_DIR}/src/topology.cpp
            ${OPENYAMM_BGFX_SOURCE_DIR}/src/vertexlayout.cpp
            ${openyammBxSources}
            ${OPENYAMM_BIMG_SOURCE_DIR}/src/image.cpp
            ${OPENYAMM_BIMG_SOURCE_DIR}/src/image_cubemap_filter.cpp
            ${OPENYAMM_BIMG_SOURCE_DIR}/src/image_decode.cpp
            ${OPENYAMM_BIMG_SOURCE_DIR}/src/image_encode.cpp
            ${OPENYAMM_BIMG_SOURCE_DIR}/src/image_gnf.cpp
            ${openyammAstcEncoderSources}
        )

        if (WIN32)
            target_sources(openyamm_bgfx PRIVATE
                ${OPENYAMM_BGFX_SOURCE_DIR}/src/dxgi.cpp
                ${OPENYAMM_BGFX_SOURCE_DIR}/src/nvapi.cpp
            )
        endif()

        if (APPLE)
            set(openyammMetalSource "${OPENYAMM_BGFX_SOURCE_DIR}/src/renderer_mtl.cpp")
            set_source_files_properties("${openyammMetalSource}" PROPERTIES LANGUAGE OBJCXX)
            target_sources(openyamm_bgfx PRIVATE "${openyammMetalSource}")
        endif()

        if (WIN32 OR OPENYAMM_USE_VULKAN OR APPLE)
            target_sources(openyamm_bgfx PRIVATE
                ${OPENYAMM_BGFX_SOURCE_DIR}/src/shader_dxbc.cpp
            )
        endif()

        target_include_directories(openyamm_bgfx
            PUBLIC
                ${OPENYAMM_BGFX_SOURCE_DIR}/include
                ${OPENYAMM_BX_SOURCE_DIR}/include
                ${OPENYAMM_BIMG_SOURCE_DIR}/include
            PRIVATE
                ${CMAKE_SOURCE_DIR}/engine
                ${OPENYAMM_BGFX_SOURCE_DIR}/3rdparty
                ${OPENYAMM_BGFX_SOURCE_DIR}/3rdparty/khronos
                ${OPENYAMM_BIMG_SOURCE_DIR}/3rdparty
                ${OPENYAMM_BIMG_SOURCE_DIR}/3rdparty/astc-encoder/include
                ${OPENYAMM_BIMG_SOURCE_DIR}/3rdparty/iqa/include
                ${OPENYAMM_BIMG_SOURCE_DIR}/3rdparty/tinyexr/deps
                ${OPENYAMM_BX_SOURCE_DIR}/3rdparty
        )

        target_compile_features(openyamm_bgfx PUBLIC cxx_std_20)
        if (IOS)
            target_include_directories(openyamm_bgfx PRIVATE ${OPENYAMM_BX_SOURCE_DIR}/include/compat/ios)
        elseif (APPLE)
            target_include_directories(openyamm_bgfx PRIVATE ${OPENYAMM_BX_SOURCE_DIR}/include/compat/osx)
        endif()
        if (APPLE)
            set(openyammBgfxOpenGlVersion 0)
            set(openyammBgfxOpenGlesVersion 0)
            set(openyammBgfxDebug "$<IF:$<CONFIG:Debug>,1,0>")
        elseif (ANDROID)
            set(openyammBgfxOpenGlVersion 0)
            set(openyammBgfxOpenGlesVersion 30)
            set(openyammBgfxDebug 0)
        else()
            set(openyammBgfxOpenGlVersion 33)
            set(openyammBgfxOpenGlesVersion 0)
            set(openyammBgfxDebug "$<IF:$<CONFIG:Debug>,1,0>")
        endif()
        # Diagnostic builds: bgfx checks every GL call and stops at the first GL error with the call and source line.
        if (OPENYAMM_BGFX_DEBUG)
            set(openyammBgfxDebug 1)
            # A failed check aborts, so the crash report shows the call that failed. Setting a uniform twice before
            # one draw is legal (the last value wins), so that bookkeeping check stays off.
            target_compile_definitions(openyamm_bgfx PUBLIC OPENYAMM_BGFX_ABORT_ON_CHECK=1
                PRIVATE BGFX_CONFIG_DEBUG_UNIFORM=0)
        endif()

        target_compile_definitions(openyamm_bgfx
            PUBLIC
                BX_CONFIG_DEBUG=${openyammBgfxDebug}
            PRIVATE
                BGFX_CONFIG_RENDERER_DIRECT3D11=0
                BGFX_CONFIG_RENDERER_DIRECT3D12=0
                BGFX_CONFIG_RENDERER_METAL=$<BOOL:${APPLE}>
                BGFX_CONFIG_RENDERER_VULKAN=$<BOOL:${OPENYAMM_USE_VULKAN}>
                BGFX_CONFIG_RENDERER_WEBGPU=0
                BGFX_CONFIG_RENDERER_OPENGL=${openyammBgfxOpenGlVersion}
                BGFX_CONFIG_RENDERER_OPENGLES=${openyammBgfxOpenGlesVersion}
        )

        if (NOT ANDROID AND NOT EMSCRIPTEN)
            target_compile_definitions(openyamm_bgfx PRIVATE
                OPENYAMM_BGFX_GL_UNIFORM_CACHE=$<BOOL:${OPENYAMM_GL_UNIFORM_CACHE}>)
        endif()

        if (MINGW)
            # MinGW-w64's dirent does not expose d_type, which bx's optional directory reader requires.
            target_compile_definitions(openyamm_bgfx PRIVATE BX_CONFIG_CRT_DIRECTORY_READER=0)
        endif()

        target_link_libraries(openyamm_bgfx PUBLIC Threads::Threads ${CMAKE_DL_LIBS})

        if (APPLE)
            target_link_libraries(openyamm_bgfx PUBLIC
                "-framework Foundation" "-framework Metal" "-framework QuartzCore"
            )
            if (NOT IOS)
                target_link_libraries(openyamm_bgfx PUBLIC "-framework IOKit")
            endif()
        elseif (ANDROID)
            target_link_libraries(openyamm_bgfx PUBLIC EGL GLESv3 android log)
        else()
            target_link_libraries(openyamm_bgfx PUBLIC OpenGL::GL)
        endif()

        if (UNIX AND NOT APPLE AND NOT ANDROID)
            target_link_libraries(openyamm_bgfx PUBLIC X11::X11 X11::Xext)
        endif()
    endif()

    if (NOT TARGET openyamm_fcpp)
        add_library(openyamm_fcpp STATIC
            ${OPENYAMM_BGFX_SOURCE_DIR}/3rdparty/fcpp/cpp1.c
            ${OPENYAMM_BGFX_SOURCE_DIR}/3rdparty/fcpp/cpp2.c
            ${OPENYAMM_BGFX_SOURCE_DIR}/3rdparty/fcpp/cpp3.c
            ${OPENYAMM_BGFX_SOURCE_DIR}/3rdparty/fcpp/cpp4.c
            ${OPENYAMM_BGFX_SOURCE_DIR}/3rdparty/fcpp/cpp5.c
            ${OPENYAMM_BGFX_SOURCE_DIR}/3rdparty/fcpp/cpp6.c
        )

        target_include_directories(openyamm_fcpp PUBLIC ${OPENYAMM_BGFX_SOURCE_DIR}/3rdparty/fcpp)
        target_compile_definitions(openyamm_fcpp PRIVATE
            NINCLUDE=64
            NWORK=65536
            NBUFF=65536
            OLD_PREPROCESSOR=0
        )

        if (UNIX AND NOT APPLE)
            target_compile_options(openyamm_fcpp PRIVATE
                -Wno-implicit-fallthrough
                -Wno-incompatible-pointer-types
                -Wno-parentheses-equality
            )
        endif()
    endif()

    if (NOT TARGET openyamm_glsl_optimizer)
        file(GLOB_RECURSE openyammGlslOptimizerSources
            "${OPENYAMM_BGFX_SOURCE_DIR}/3rdparty/glsl-optimizer/src/*.c"
            "${OPENYAMM_BGFX_SOURCE_DIR}/3rdparty/glsl-optimizer/src/*.cpp"
        )
        list(FILTER openyammGlslOptimizerSources EXCLUDE REGEX "/src/node/")
        list(REMOVE_ITEM openyammGlslOptimizerSources
            "${OPENYAMM_BGFX_SOURCE_DIR}/3rdparty/glsl-optimizer/src/glsl/glcpp/glcpp.c"
            "${OPENYAMM_BGFX_SOURCE_DIR}/3rdparty/glsl-optimizer/src/glsl/main.cpp"
            "${OPENYAMM_BGFX_SOURCE_DIR}/3rdparty/glsl-optimizer/src/glsl/builtin_stubs.cpp"
            "${OPENYAMM_BGFX_SOURCE_DIR}/3rdparty/glsl-optimizer/src/glsl/ir_set_program_inouts.cpp"
        )

        add_library(openyamm_glsl_optimizer STATIC ${openyammGlslOptimizerSources})
        target_include_directories(openyamm_glsl_optimizer
            PUBLIC
                ${OPENYAMM_BGFX_SOURCE_DIR}/3rdparty/glsl-optimizer/include
            PRIVATE
                ${OPENYAMM_BGFX_SOURCE_DIR}/3rdparty/glsl-optimizer/src
                ${OPENYAMM_BGFX_SOURCE_DIR}/3rdparty/glsl-optimizer/src/glsl
                ${OPENYAMM_BGFX_SOURCE_DIR}/3rdparty/glsl-optimizer/src/mesa
                ${OPENYAMM_BGFX_SOURCE_DIR}/3rdparty/glsl-optimizer/src/mesa/main
                ${OPENYAMM_BGFX_SOURCE_DIR}/3rdparty/glsl-optimizer/src/mesa/program
                ${OPENYAMM_BGFX_SOURCE_DIR}/3rdparty/glsl-optimizer/src/mapi
                ${OPENYAMM_BGFX_SOURCE_DIR}/3rdparty/glsl-optimizer/src/util
        )

        if (MINGW)
            target_compile_options(openyamm_glsl_optimizer PRIVATE -O1)
        endif()

        if (UNIX AND NOT APPLE)
            target_compile_options(openyamm_glsl_optimizer PRIVATE
                -fno-strict-aliasing
                -Wno-implicit-fallthrough
                -Wno-parentheses
                -Wno-sign-compare
                -Wno-unused-function
                -Wno-unused-parameter
                -Wno-misleading-indentation
            )
        endif()
    endif()

    set(OPENYAMM_HOST_SHADERC "" CACHE FILEPATH "Host bgfx shaderc executable used while cross-compiling.")

    if (NOT TARGET openyamm_shaderc AND CMAKE_CROSSCOMPILING)
        if (OPENYAMM_HOST_SHADERC STREQUAL "")
            message(FATAL_ERROR "Set OPENYAMM_HOST_SHADERC to a host bgfx shaderc executable for cross builds.")
        endif()

        if (NOT EXISTS "${OPENYAMM_HOST_SHADERC}")
            message(FATAL_ERROR "OPENYAMM_HOST_SHADERC does not exist: ${OPENYAMM_HOST_SHADERC}")
        endif()

        add_executable(openyamm_shaderc IMPORTED GLOBAL)
        set_target_properties(openyamm_shaderc PROPERTIES IMPORTED_LOCATION "${OPENYAMM_HOST_SHADERC}")
    elseif (NOT TARGET openyamm_shaderc)
        set(openyammShadercSources
            ${OPENYAMM_BGFX_SOURCE_DIR}/tools/shaderc/shaderc.cpp
            ${OPENYAMM_BGFX_SOURCE_DIR}/tools/shaderc/shaderc_glsl.cpp
            ${CMAKE_SOURCE_DIR}/tools/openyamm_shaderc_stubs.cpp
        )

        add_executable(openyamm_shaderc ${openyammShadercSources})

        if (OPENYAMM_USE_VULKAN OR APPLE)
            include(BgfxSpirv)
            openyamm_configure_spirv_compiler()
        endif()

        if (APPLE)
            target_sources(openyamm_shaderc PRIVATE ${OPENYAMM_BGFX_SOURCE_DIR}/tools/shaderc/shaderc_metal.cpp)
            target_compile_definitions(openyamm_shaderc PRIVATE OPENYAMM_SHADERC_ENABLE_METAL=1)
        endif()

        target_include_directories(openyamm_shaderc PRIVATE
            ${OPENYAMM_BIMG_SOURCE_DIR}/include
            ${OPENYAMM_BGFX_SOURCE_DIR}/include
            ${OPENYAMM_BGFX_SOURCE_DIR}/tools/shaderc
            ${OPENYAMM_BGFX_SOURCE_DIR}/3rdparty/directx-headers/include/directx
            ${OPENYAMM_BGFX_SOURCE_DIR}/3rdparty/fcpp
            ${OPENYAMM_BGFX_SOURCE_DIR}/3rdparty/glsl-optimizer/include
            ${OPENYAMM_BGFX_SOURCE_DIR}/3rdparty/glsl-optimizer/src/glsl
        )
        target_link_libraries(openyamm_shaderc PRIVATE openyamm_bgfx openyamm_fcpp openyamm_glsl_optimizer)
    endif()
endfunction()

function(openyamm_configure_runtime_shaders)
    if (TARGET openyamm_runtime_shaders)
        return()
    endif()

    openyamm_bgfx_shader_targets(shaderTargets)

    openyamm_copy_runtime_shader("vs_cubes.bin")
    openyamm_copy_runtime_shader("fs_cubes.bin")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/vs_screen_color.sc"
        "vertex"
        "vs_screen_color.bin")
    openyamm_copy_runtime_shader("vs_shadowmaps_texture.bin")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_menu_tint.sc"
        fragment
        "fs_menu_tint.bin")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/vs_hud.sc" "vertex" "vs_hud.bin")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_hud.sc" "fragment" "fs_hud.bin")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_shadowmaps_texture.sc"
        "fragment"
        "fs_shadowmaps_texture.bin")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/vs_weather.sc" "vertex" "vs_weather.bin")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_weather.sc" "fragment" "fs_weather.bin")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/vs_weather.sc" "vertex" "vs_weather_snow.bin" "WEATHER_SNOW=1")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_weather.sc" "fragment" "fs_weather_snow.bin" "WEATHER_SNOW=1")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/vs_weather.sc" "vertex" "vs_weather_curtain.bin" "WEATHER_CURTAIN=1")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_weather.sc" "fragment" "fs_weather_curtain.bin" "WEATHER_CURTAIN=1")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/vs_weather.sc" "vertex" "vs_weather_splash.bin" "WEATHER_SPLASH=1")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_weather.sc" "fragment" "fs_weather_splash.bin" "WEATHER_SPLASH=1")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/vs_water.sc" "vertex" "vs_water.bin")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_water.sc" "fragment" "fs_water.bin")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_water.sc" "fragment" "fs_water_ripples.bin"
        "WATER_MOVEMENT_RIPPLES=1")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/vs_outdoor_textured_fog.sc"
        "vertex"
        "vs_outdoor_textured_fog.bin")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/vs_outdoor_billboard_lit.sc"
        "vertex"
        "vs_outdoor_billboard_lit.bin")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_outdoor_textured_fog.sc"
        "fragment"
        "fs_outdoor_textured_fog.bin")
    foreach(lightmapShader vs_outdoor_bmodel_lightmap fs_outdoor_bmodel_lightmap fs_outdoor_bmodel_baked)
        if(lightmapShader MATCHES "^vs_")
            set(lightmapShaderType vertex)
        else()
            set(lightmapShaderType fragment)
        endif()
        openyamm_compile_bgfx_shader(
            "${CMAKE_SOURCE_DIR}/game/shaders/${lightmapShader}.sc"
            "${lightmapShaderType}" "${lightmapShader}.bin")
    endforeach()
    # Bmodel materials sampled from per-size texture arrays (static lightmapped groups, per-face draws).
    foreach(arrayShader fs_outdoor_bmodel_lightmap fs_outdoor_bmodel_baked fs_outdoor_textured_fog)
        openyamm_compile_bgfx_shader(
            "${CMAKE_SOURCE_DIR}/game/shaders/${arrayShader}.sc"
            "fragment" "${arrayShader}_array.bin" "BMODEL_TEXTURE_ARRAY=1")
    endforeach()
    foreach(arrayShader fs_outdoor_bmodel_baked fs_outdoor_textured_fog)
        openyamm_compile_bgfx_shader(
            "${CMAKE_SOURCE_DIR}/game/shaders/${arrayShader}.sc"
            "fragment" "${arrayShader}_array_shadow.bin" "BMODEL_TEXTURE_ARRAY=1$<SEMICOLON>SUN_SHADOWS=1")
    endforeach()
    # Bmodel faces whose textures have surface material maps (docs/SURFACE_MATERIALS_PLAN.md), baked maps only.
    openyamm_compile_bgfx_shader("${CMAKE_SOURCE_DIR}/game/shaders/fs_outdoor_bmodel_baked.sc"
        "fragment" "fs_outdoor_bmodel_baked_materials.bin" "SURFACE_MATERIALS=1")
    openyamm_compile_bgfx_shader("${CMAKE_SOURCE_DIR}/game/shaders/fs_outdoor_bmodel_baked.sc"
        "fragment" "fs_outdoor_bmodel_baked_shadow_materials.bin" "SUN_SHADOWS=1$<SEMICOLON>SURFACE_MATERIALS=1")
    openyamm_compile_bgfx_shader("${CMAKE_SOURCE_DIR}/game/shaders/fs_outdoor_bmodel_baked.sc"
        "fragment" "fs_outdoor_bmodel_baked_array_materials.bin" "BMODEL_TEXTURE_ARRAY=1$<SEMICOLON>SURFACE_MATERIALS=1")
    openyamm_compile_bgfx_shader("${CMAKE_SOURCE_DIR}/game/shaders/fs_outdoor_bmodel_baked.sc"
        "fragment" "fs_outdoor_bmodel_baked_array_shadow_materials.bin"
        "BMODEL_TEXTURE_ARRAY=1$<SEMICOLON>SUN_SHADOWS=1$<SEMICOLON>SURFACE_MATERIALS=1")
    # The same faces in a world whose glow is content with Surface materials off (D-55): the ordinary shading plus
    # the glow of the normal maps alone (SURFACE_GLOW_ONLY).
    openyamm_compile_bgfx_shader("${CMAKE_SOURCE_DIR}/game/shaders/fs_outdoor_bmodel_baked.sc"
        "fragment" "fs_outdoor_bmodel_baked_glow.bin" "SURFACE_GLOW_ONLY=1")
    openyamm_compile_bgfx_shader("${CMAKE_SOURCE_DIR}/game/shaders/fs_outdoor_bmodel_baked.sc"
        "fragment" "fs_outdoor_bmodel_baked_shadow_glow.bin" "SUN_SHADOWS=1$<SEMICOLON>SURFACE_GLOW_ONLY=1")
    openyamm_compile_bgfx_shader("${CMAKE_SOURCE_DIR}/game/shaders/fs_outdoor_bmodel_baked.sc"
        "fragment" "fs_outdoor_bmodel_baked_array_glow.bin" "BMODEL_TEXTURE_ARRAY=1$<SEMICOLON>SURFACE_GLOW_ONLY=1")
    openyamm_compile_bgfx_shader("${CMAKE_SOURCE_DIR}/game/shaders/fs_outdoor_bmodel_baked.sc"
        "fragment" "fs_outdoor_bmodel_baked_array_shadow_glow.bin"
        "BMODEL_TEXTURE_ARRAY=1$<SEMICOLON>SUN_SHADOWS=1$<SEMICOLON>SURFACE_GLOW_ONLY=1")
    # Only worlds opting into continuous bank projection use the extra vertex component.
    foreach(projection "" "_continuous")
        openyamm_compile_bgfx_shader(
            "${CMAKE_SOURCE_DIR}/game/shaders/vs_outdoor_terrain_materials${projection}.sc"
            "vertex" "vs_outdoor_terrain_materials${projection}.bin")
        foreach(lighting "" "_baked")
            set(materialShader "fs_outdoor_terrain_materials${lighting}${projection}")
            openyamm_compile_bgfx_shader(
                "${CMAKE_SOURCE_DIR}/game/shaders/${materialShader}.sc" "fragment" "${materialShader}.bin")
            openyamm_compile_bgfx_shader(
                "${CMAKE_SOURCE_DIR}/game/shaders/${materialShader}.sc" "fragment" "${materialShader}_shadow.bin"
                "SUN_SHADOWS=1")
            openyamm_compile_bgfx_shader(
                "${CMAKE_SOURCE_DIR}/game/shaders/${materialShader}.sc" "fragment" "${materialShader}_single.bin"
                "SINGLE_MATERIAL=1")
            openyamm_compile_bgfx_shader(
                "${CMAKE_SOURCE_DIR}/game/shaders/${materialShader}.sc" "fragment" "${materialShader}_single_shadow.bin"
                "SINGLE_MATERIAL=1$<SEMICOLON>SUN_SHADOWS=1")
        endforeach()
        # Its depth pre-pass in the main view, so each pixel is shaded once.
        openyamm_compile_bgfx_shader(
            "${CMAKE_SOURCE_DIR}/game/shaders/fs_outdoor_terrain_materials${projection}.sc"
            "fragment" "fs_outdoor_terrain_depth${projection}.bin" "TERRAIN_DEPTH_ONLY=1")
    endforeach()
    # The terrain as a sun shadow caster.
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/vs_terrain_shadow.sc" "vertex" "vs_terrain_shadow.bin")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_terrain_shadow.sc" "fragment" "fs_terrain_shadow.bin")
    # Ordinary scenes keep the original receiver-free programs; enable mesh receivers only with live casters.
    foreach(shadowShader fs_outdoor_textured_fog fs_outdoor_bmodel_baked fs_terrain_decoration
            fs_terrain_decoration_baked)
        openyamm_compile_bgfx_shader(
            "${CMAKE_SOURCE_DIR}/game/shaders/${shadowShader}.sc"
            "fragment" "${shadowShader}_shadow.bin" "SUN_SHADOWS=1")
    endforeach()
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_outdoor_billboard_lit.sc"
        "fragment"
        "fs_outdoor_billboard_lit.bin")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/vs_indoor_textured_lit.sc"
        "vertex"
        "vs_indoor_textured_lit.bin")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_sprite_outline.sc"
        "fragment"
        "fs_sprite_outline.bin")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_sprite_atlas.sc"
        "fragment"
        "fs_sprite_atlas.bin")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_sprite_atlas.sc"
        "fragment"
        "fs_sprite_indexed.bin" "SPRITE_INDEXED=1")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_sprite_outline.sc"
        "fragment"
        "fs_sprite_indexed_outline.bin" "SPRITE_INDEXED=1")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_indoor_water.sc"
        "fragment"
        "fs_indoor_water.bin")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_indoor_water.sc" "fragment" "fs_indoor_water_ripples.bin"
        "WATER_MOVEMENT_RIPPLES=1")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_indoor_textured_lit.sc"
        "fragment"
        "fs_indoor_textured_lit.bin")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_indoor_textured_lit.sc" "fragment" "fs_indoor_textured_lit_materials.bin"
        "SURFACE_MATERIALS=1")
    # Glow only (D-55, SURFACE_GLOW_ONLY): the ordinary shading plus the glow of the normal maps alone.
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_indoor_textured_lit.sc" "fragment" "fs_indoor_textured_lit_glow.bin"
        "SURFACE_GLOW_ONLY=1")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_indoor_textured_lit.sc" "fragment" "fs_indoor_textured_baked_glow.bin"
        "INDOOR_BAKED=1$<SEMICOLON>SURFACE_GLOW_ONLY=1")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_indoor_textured_lit.sc" "fragment" "fs_indoor_textured_lit_glow_fog.bin"
        "INDOOR_FOG=1$<SEMICOLON>SURFACE_GLOW_ONLY=1")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_indoor_textured_lit.sc" "fragment" "fs_indoor_textured_baked_glow_fog.bin"
        "INDOOR_BAKED=1$<SEMICOLON>INDOOR_FOG=1$<SEMICOLON>SURFACE_GLOW_ONLY=1")
    # Faces of a BLV with baked lighting (docs/INDOOR_BAKED_LIGHTING.md): the lightmap instead of the vertex bake.
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/vs_indoor_textured_baked.sc" "vertex" "vs_indoor_textured_baked.bin")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_indoor_textured_lit.sc" "fragment" "fs_indoor_textured_baked.bin"
        "INDOOR_BAKED=1")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_indoor_textured_lit.sc" "fragment"
        "fs_indoor_textured_baked_materials.bin" "INDOOR_BAKED=1$<SEMICOLON>SURFACE_MATERIALS=1")
    # Translucent BLV faces (docs/INDOOR_TRANSLUCENT_FACES.md): tinted and alpha-blended, vertex-lit or baked.
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_indoor_textured_lit.sc" "fragment" "fs_indoor_textured_translucent.bin"
        "INDOOR_TRANSLUCENT=1")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_indoor_textured_lit.sc" "fragment"
        "fs_indoor_textured_baked_translucent.bin" "INDOOR_BAKED=1$<SEMICOLON>INDOOR_TRANSLUCENT=1")
    # Their glow (D-55) on a glow-only map: an energy field drawn translucent (DD-16, XD-19) glows as when opaque.
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_indoor_textured_lit.sc" "fragment"
        "fs_indoor_textured_translucent_glow.bin" "INDOOR_TRANSLUCENT=1$<SEMICOLON>SURFACE_GLOW_ONLY=1")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_indoor_textured_lit.sc" "fragment"
        "fs_indoor_textured_baked_translucent_glow.bin"
        "INDOOR_BAKED=1$<SEMICOLON>INDOOR_TRANSLUCENT=1$<SEMICOLON>SURFACE_GLOW_ONLY=1")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_indoor_textured_lit.sc" "fragment"
        "fs_indoor_textured_translucent_glow_fog.bin"
        "INDOOR_FOG=1$<SEMICOLON>INDOOR_TRANSLUCENT=1$<SEMICOLON>SURFACE_GLOW_ONLY=1")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_indoor_textured_lit.sc" "fragment"
        "fs_indoor_textured_baked_translucent_glow_fog.bin"
        "INDOOR_BAKED=1$<SEMICOLON>INDOOR_FOG=1$<SEMICOLON>INDOOR_TRANSLUCENT=1$<SEMICOLON>SURFACE_GLOW_ONLY=1")
    # The terrain faces of an open-air BLV (IndoorTerrainMaterials): blended ground materials, smooth ground normal.
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_indoor_textured_lit.sc" "fragment" "fs_indoor_textured_terrain.bin"
        "INDOOR_TERRAIN=1")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_indoor_textured_lit.sc" "fragment" "fs_indoor_textured_terrain_fog.bin"
        "INDOOR_TERRAIN=1$<SEMICOLON>INDOOR_FOG=1")
    # Its depth pre-pass in the main view: the terrain's depth before it is shaded, so each pixel is shaded once.
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_indoor_textured_lit.sc" "fragment" "fs_indoor_textured_depth.bin"
        "INDOOR_DEPTH_ONLY=1")
    # Its faces that read one ground layer only (IndoorRenderer::markSingleMaterialTerrainFaces) sample that layer.
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_indoor_textured_lit.sc" "fragment"
        "fs_indoor_textured_terrain_single.bin" "INDOOR_TERRAIN=1$<SEMICOLON>SINGLE_MATERIAL=1")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_indoor_textured_lit.sc" "fragment"
        "fs_indoor_textured_terrain_single_fog.bin" "INDOOR_TERRAIN=1$<SEMICOLON>SINGLE_MATERIAL=1$<SEMICOLON>INDOOR_FOG=1")
    # Faces and water of a map with scene fog (docs/INDOOR_FOG.md): the same programs fading into its fog colour.
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_indoor_textured_lit.sc" "fragment" "fs_indoor_textured_lit_fog.bin"
        "INDOOR_FOG=1")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_indoor_textured_lit.sc" "fragment"
        "fs_indoor_textured_lit_materials_fog.bin" "INDOOR_FOG=1$<SEMICOLON>SURFACE_MATERIALS=1")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_indoor_textured_lit.sc" "fragment" "fs_indoor_textured_baked_fog.bin"
        "INDOOR_BAKED=1$<SEMICOLON>INDOOR_FOG=1")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_indoor_textured_lit.sc" "fragment"
        "fs_indoor_textured_baked_materials_fog.bin" "INDOOR_BAKED=1$<SEMICOLON>INDOOR_FOG=1$<SEMICOLON>SURFACE_MATERIALS=1")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_indoor_textured_lit.sc" "fragment"
        "fs_indoor_textured_translucent_fog.bin" "INDOOR_FOG=1$<SEMICOLON>INDOOR_TRANSLUCENT=1")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_indoor_textured_lit.sc" "fragment"
        "fs_indoor_textured_baked_translucent_fog.bin" "INDOOR_BAKED=1$<SEMICOLON>INDOOR_FOG=1$<SEMICOLON>INDOOR_TRANSLUCENT=1")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_indoor_water.sc" "fragment" "fs_indoor_water_fog.bin" "INDOOR_FOG=1")
    # Mirrors (liquids.yml kind: mirror), loaded only on a map that has one.
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_mirror.sc" "fragment" "fs_mirror.bin")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_mirror.sc" "fragment" "fs_indoor_mirror.bin" "MIRROR_INDOOR=1")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_mirror.sc" "fragment" "fs_indoor_mirror_fog.bin"
        "MIRROR_INDOOR=1$<SEMICOLON>INDOOR_FOG=1")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_indoor_water.sc" "fragment" "fs_indoor_water_ripples_fog.bin"
        "INDOOR_FOG=1$<SEMICOLON>WATER_MOVEMENT_RIPPLES=1")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/vs_particle.sc"
        "vertex"
        "vs_particle.bin")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_particle.sc"
        "fragment"
        "fs_particle.bin")
    # Soft particles: the variants that fade against the world depth (soft_particles.sh).
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/vs_particle_soft.sc" "vertex" "vs_particle_soft.bin")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_particle_soft.sc" "fragment" "fs_particle_soft.bin")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/vs_effect_ribbon_soft.sc" "vertex" "vs_effect_ribbon_soft.bin")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_effect_ribbon_soft.sc" "fragment" "fs_effect_ribbon_soft.bin")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/vs_effect_ribbon.sc" "vertex" "vs_effect_ribbon.bin")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_effect_ribbon.sc" "fragment" "fs_effect_ribbon.bin")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/vs_shield_dome.sc" "vertex" "vs_shield_dome.bin")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_shield_dome.sc" "fragment" "fs_shield_dome.bin")
    # Energy shield shells over creatures (loaded the first time a shielded creature draws).
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/vs_model_shield.sc" "vertex" "vs_model_shield.bin")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_model_shield.sc" "fragment" "fs_model_shield.bin")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/vs_model.sc"
        "vertex"
        "vs_model.bin")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_model.sc"
        "fragment"
        "fs_model.bin")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/vs_model_shadow.sc" "vertex" "vs_model_shadow.bin")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_model_shadow.sc" "fragment" "fs_model_shadow.bin")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/vs_model_instanced.sc" "vertex" "vs_model_instanced.bin")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_model.sc" "fragment" "fs_model_prepassed.bin" "MODEL_PREPASSED=1")
    # Materials with an emissive texture (loaded the first time such a model is prepared).
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_model.sc" "fragment" "fs_model_emissive.bin" "MODEL_EMISSIVE_MAP=1")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_model.sc" "fragment" "fs_model_detail.bin" "MODEL_SURFACE_DETAIL=1")
    # Alpha to coverage under multisample anti-aliasing: the foliage depth prepass and the grass. Loaded only while
    # anti-aliasing is on.
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_model.sc" "fragment" "fs_model_coverage.bin" "ALPHA_TO_COVERAGE=1")
    foreach(coverageShader fs_terrain_decoration fs_terrain_decoration_baked)
        openyamm_compile_bgfx_shader(
            "${CMAKE_SOURCE_DIR}/game/shaders/${coverageShader}.sc"
            "fragment" "${coverageShader}_coverage.bin" "ALPHA_TO_COVERAGE=1")
        openyamm_compile_bgfx_shader(
            "${CMAKE_SOURCE_DIR}/game/shaders/${coverageShader}.sc"
            "fragment" "${coverageShader}_shadow_coverage.bin" "SUN_SHADOWS=1$<SEMICOLON>ALPHA_TO_COVERAGE=1")
    endforeach()
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/vs_model_shadow_instanced.sc" "vertex" "vs_model_shadow_instanced.bin")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/vs_model_skinned_instanced.sc" "vertex" "vs_model_skinned_instanced.bin")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/vs_spell_area_preview.sc"
        "vertex"
        "vs_spell_area_preview.bin")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_spell_area_preview.sc"
        "fragment"
        "fs_spell_area_preview.bin")

    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/vs_terrain_decoration.sc"
        "vertex"
        "vs_terrain_decoration.bin")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_terrain_decoration.sc"
        "fragment"
        "fs_terrain_decoration.bin")

    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_terrain_decoration_baked.sc"
        "fragment"
        "fs_terrain_decoration_baked.bin")
    # Grass lit per vertex from the baked lightmap.
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/vs_terrain_decoration.sc" "vertex" "vs_terrain_decoration_baked.bin"
        "BAKED_SOURCES=1")

    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/vs_cinematic_grading.sc" "vertex" "vs_cinematic_grading.bin")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_cinematic_grading.sc" "fragment" "fs_cinematic_grading.bin")
    # Time Stop's screen (the grading pass's variant while a stop shows) and its shatter's shards and cracks.
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_cinematic_grading.sc" "fragment" "fs_cinematic_grading_time_stop.bin"
        "TIME_STOP=1")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/vs_time_stop_shard.sc" "vertex" "vs_time_stop_shard.bin")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_time_stop_shard.sc" "fragment" "fs_time_stop_shard.bin")

    openyamm_compile_bgfx_shader("${CMAKE_SOURCE_DIR}/game/shaders/vs_sky.sc" "vertex" "vs_sky.bin")
    openyamm_compile_bgfx_shader("${CMAKE_SOURCE_DIR}/game/shaders/fs_sky.sc" "fragment" "fs_sky.bin")
    openyamm_compile_bgfx_shader(
        "${CMAKE_SOURCE_DIR}/game/shaders/fs_sky_upscale.sc" "fragment" "fs_sky_upscale.bin")

    foreach(shader fs_ambient_occlusion_depth fs_ambient_occlusion fs_ambient_occlusion_blur
        fs_ambient_occlusion_composite fs_bloom_downsample fs_bloom_blur fs_reflection_history_color
        fs_reflection_history_position)
        openyamm_compile_bgfx_shader("${CMAKE_SOURCE_DIR}/game/shaders/${shader}.sc" "fragment" "${shader}.bin")
    endforeach()
    # The passes reading the world depth, on its first sample when multisampled (no depth resolve).
    foreach(shader fs_ambient_occlusion_depth fs_ambient_occlusion_composite fs_reflection_history_position)
        openyamm_compile_bgfx_shader(
            "${CMAKE_SOURCE_DIR}/game/shaders/${shader}.sc" "fragment" "${shader}_msaa.bin" "AO_MSAA_DEPTH=1")
    endforeach()

    set(runtimeShaderNames
        fs_ambient_occlusion_depth.bin
        fs_ambient_occlusion_depth_msaa.bin
        fs_ambient_occlusion.bin
        fs_ambient_occlusion_blur.bin
        fs_ambient_occlusion_composite.bin
        fs_ambient_occlusion_composite_msaa.bin
        fs_bloom_downsample.bin
        fs_bloom_blur.bin
        fs_reflection_history_color.bin
        fs_reflection_history_position.bin
        fs_reflection_history_position_msaa.bin
        vs_cinematic_grading.bin
        fs_cinematic_grading.bin
        fs_cinematic_grading_time_stop.bin
        vs_time_stop_shard.bin fs_time_stop_shard.bin
        vs_sky.bin
        fs_sky.bin
        fs_sky_upscale.bin
        fs_terrain_decoration_baked.bin
        vs_terrain_decoration.bin vs_terrain_decoration_baked.bin
        fs_terrain_decoration.bin
        vs_cubes.bin
        fs_cubes.bin
        vs_screen_color.bin
        vs_shadowmaps_texture.bin
        fs_shadowmaps_texture.bin
        fs_menu_tint.bin
        vs_hud.bin fs_hud.bin
        vs_water.bin fs_water.bin fs_indoor_water.bin fs_water_ripples.bin fs_indoor_water_ripples.bin
        vs_weather.bin fs_weather.bin vs_weather_snow.bin fs_weather_snow.bin vs_weather_curtain.bin
        fs_weather_curtain.bin vs_weather_splash.bin fs_weather_splash.bin
        vs_outdoor_textured_fog.bin
        vs_outdoor_billboard_lit.bin
        fs_outdoor_textured_fog.bin
        fs_outdoor_billboard_lit.bin
        fs_sprite_atlas.bin
        fs_sprite_outline.bin
        fs_sprite_indexed.bin
        fs_sprite_indexed_outline.bin
        vs_indoor_textured_lit.bin
        fs_indoor_textured_lit.bin
        vs_particle.bin
        fs_particle.bin
        vs_particle_soft.bin fs_particle_soft.bin
        vs_effect_ribbon.bin fs_effect_ribbon.bin
        vs_effect_ribbon_soft.bin fs_effect_ribbon_soft.bin
        vs_shield_dome.bin fs_shield_dome.bin
        vs_model_shield.bin fs_model_shield.bin
        vs_model.bin
        fs_model.bin
        vs_model_shadow.bin fs_model_shadow.bin
        vs_model_instanced.bin vs_model_shadow_instanced.bin fs_model_prepassed.bin vs_model_skinned_instanced.bin
        vs_spell_area_preview.bin
        fs_spell_area_preview.bin
    )
    list(APPEND runtimeShaderNames
        vs_outdoor_bmodel_lightmap.bin fs_outdoor_bmodel_lightmap.bin
        fs_outdoor_bmodel_baked.bin
        fs_outdoor_textured_fog_shadow.bin
        fs_outdoor_bmodel_baked_shadow.bin
        fs_terrain_decoration_shadow.bin fs_terrain_decoration_baked_shadow.bin
        vs_outdoor_terrain_materials.bin fs_outdoor_terrain_materials.bin fs_outdoor_terrain_materials_baked.bin
        fs_outdoor_terrain_materials_shadow.bin fs_outdoor_terrain_materials_baked_shadow.bin
        fs_outdoor_terrain_materials_single.bin fs_outdoor_terrain_materials_baked_single.bin
        fs_outdoor_terrain_materials_single_shadow.bin fs_outdoor_terrain_materials_baked_single_shadow.bin
        fs_outdoor_terrain_depth.bin vs_outdoor_terrain_materials_continuous.bin fs_outdoor_terrain_depth_continuous.bin
        fs_outdoor_terrain_materials_continuous.bin fs_outdoor_terrain_materials_baked_continuous.bin
        fs_outdoor_terrain_materials_continuous_shadow.bin fs_outdoor_terrain_materials_baked_continuous_shadow.bin
        fs_outdoor_terrain_materials_continuous_single.bin fs_outdoor_terrain_materials_baked_continuous_single.bin
        fs_outdoor_terrain_materials_continuous_single_shadow.bin
        fs_outdoor_terrain_materials_baked_continuous_single_shadow.bin
        vs_terrain_shadow.bin fs_terrain_shadow.bin
        fs_outdoor_bmodel_lightmap_array.bin fs_outdoor_bmodel_baked_array.bin fs_outdoor_textured_fog_array.bin
        fs_outdoor_bmodel_baked_array_shadow.bin fs_outdoor_textured_fog_array_shadow.bin
        fs_outdoor_bmodel_baked_materials.bin fs_outdoor_bmodel_baked_shadow_materials.bin
        fs_outdoor_bmodel_baked_array_materials.bin fs_outdoor_bmodel_baked_array_shadow_materials.bin
        fs_outdoor_bmodel_baked_glow.bin fs_outdoor_bmodel_baked_shadow_glow.bin
        fs_outdoor_bmodel_baked_array_glow.bin fs_outdoor_bmodel_baked_array_shadow_glow.bin
        fs_indoor_textured_lit_materials.bin
        fs_indoor_textured_lit_glow.bin fs_indoor_textured_baked_glow.bin fs_indoor_textured_lit_glow_fog.bin
        fs_indoor_textured_baked_glow_fog.bin
        vs_indoor_textured_baked.bin fs_indoor_textured_baked.bin fs_indoor_textured_baked_materials.bin
        fs_indoor_textured_translucent.bin fs_indoor_textured_baked_translucent.bin
        fs_indoor_textured_translucent_glow.bin fs_indoor_textured_baked_translucent_glow.bin
        fs_indoor_textured_translucent_glow_fog.bin fs_indoor_textured_baked_translucent_glow_fog.bin
        fs_indoor_textured_lit_fog.bin fs_indoor_textured_lit_materials_fog.bin fs_indoor_textured_baked_fog.bin
        fs_indoor_textured_baked_materials_fog.bin fs_indoor_textured_translucent_fog.bin
        fs_indoor_textured_baked_translucent_fog.bin fs_indoor_water_fog.bin fs_indoor_water_ripples_fog.bin
        fs_mirror.bin fs_indoor_mirror.bin fs_indoor_mirror_fog.bin
        fs_indoor_textured_terrain.bin fs_indoor_textured_terrain_fog.bin
        fs_indoor_textured_terrain_single.bin fs_indoor_textured_terrain_single_fog.bin fs_indoor_textured_depth.bin
        fs_model_coverage.bin fs_model_emissive.bin fs_model_detail.bin
        fs_terrain_decoration_coverage.bin fs_terrain_decoration_baked_coverage.bin
        fs_terrain_decoration_shadow_coverage.bin fs_terrain_decoration_baked_shadow_coverage.bin)

    # Android startup extracts exactly the shaders that this build produces.
    set_property(GLOBAL PROPERTY OPENYAMM_RUNTIME_SHADER_NAMES "${runtimeShaderNames}")

    set(runtimeShaderOutputs)
    foreach(shaderTarget IN LISTS shaderTargets)
        openyamm_unpack_bgfx_shader_target("${shaderTarget}" shaderPlatform shaderProfile shaderDirectory)
        foreach(runtimeShaderName IN LISTS runtimeShaderNames)
            list(APPEND runtimeShaderOutputs "${OPENYAMM_RUNTIME_SHADER_DIR}/${shaderDirectory}/${runtimeShaderName}")
        endforeach()
    endforeach()

    add_custom_target(openyamm_runtime_shaders ALL
        DEPENDS
            ${runtimeShaderOutputs}
    )
    # Apple app bundles carry the shader files as resources.
    set_property(GLOBAL PROPERTY OPENYAMM_RUNTIME_SHADER_OUTPUTS "${runtimeShaderOutputs}")
endfunction()
