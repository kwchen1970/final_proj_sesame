# == DO NOT EDIT THE FOLLOWING LINES for the Raspberry Pi Pico VS Code Extension to work ==
if(WIN32)
    set(USERHOME $ENV{USERPROFILE})
else()
    set(USERHOME $ENV{HOME})
endif()
set(sdkVersion 2.3.1)
set(toolchainVersion 15_2_Rel1)
set(picotoolVersion 2.3.1)
set(picoVscode ${USERHOME}/.pico-sdk/cmake/pico-vscode.cmake)
if (EXISTS ${picoVscode})
    include(${picoVscode})
endif()
# ====================================================================================
cmake_minimum_required(VERSION 3.13)

# Default to the current non-wireless board. For Pico 2 W configure a fresh
# build directory with -DPICO_BOARD=pico2_w instead.
if(NOT DEFINED PICO_BOARD)
    set(PICO_BOARD pico2 CACHE STRING "Pico board")
endif()

# Use a local SDK import if present, or the installed SDK via PICO_SDK_PATH.
if(EXISTS "${CMAKE_CURRENT_LIST_DIR}/pico_sdk_import.cmake")
    include("${CMAKE_CURRENT_LIST_DIR}/pico_sdk_import.cmake")
elseif(DEFINED PICO_SDK_PATH)
    include("${PICO_SDK_PATH}/external/pico_sdk_import.cmake")
elseif(DEFINED ENV{PICO_SDK_PATH})
    include("$ENV{PICO_SDK_PATH}/external/pico_sdk_import.cmake")
else()
    message(FATAL_ERROR "Set PICO_SDK_PATH to your installed Raspberry Pi Pico SDK directory")
endif()

project(sesame C CXX ASM)
set(CMAKE_C_STANDARD 11)
pico_sdk_init()

add_executable(sesame sesame.c)
target_link_libraries(sesame pico_stdlib hardware_pwm hardware_clocks)
# USB CDC serial through the Pico's USB connector; no UART adapter needed.
pico_enable_stdio_usb(sesame 1)
pico_enable_stdio_uart(sesame 0)
pico_add_extra_outputs(sesame)
