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

# Defaults to the Pico 2 W. For a plain Pico 2, configure a fresh build
# directory with -DPICO_BOARD=pico2 instead.
set(PICO_BOARD pico2_w CACHE STRING "Board type")

# cmake version
cmake_minimum_required(VERSION 3.13)

# Use PICO_SDK_PATH if it's set, otherwise the VS Code extension's SDK
if (NOT PICO_SDK_PATH AND DEFINED ENV{PICO_SDK_PATH})
    set(PICO_SDK_PATH "$ENV{PICO_SDK_PATH}")
endif()
if (NOT PICO_SDK_PATH)
    set(PICO_SDK_PATH "${USERHOME}/.pico-sdk/sdk/${sdkVersion}")
endif()
include(${PICO_SDK_PATH}/external/pico_sdk_import.cmake)

# give the project a name (anything you want)
project(Sesame_Leg C CXX ASM)
set(CMAKE_C_STANDARD 11)

# initialize the sdk
pico_sdk_init()

# One-leg test. Keep this target first, it's the one VS Code flashes.
add_executable(Sesame_Leg)

# must match with executable name and source file names
target_sources(Sesame_Leg PRIVATE sesame-leg.c)

# Add pico_multicore which is required for multicore functionality
target_link_libraries(Sesame_Leg pico_stdlib pico_multicore pico_bootsel_via_double_reset hardware_pwm hardware_irq)

# The serial commands use UART0, not USB
pico_enable_stdio_uart(Sesame_Leg 1)
pico_enable_stdio_usb(Sesame_Leg 0)

# create map/bin/hex file etc.
pico_add_extra_outputs(Sesame_Leg)

# Eight-servo bench test
add_executable(sesame sesame.c)
target_link_libraries(sesame pico_stdlib hardware_pwm hardware_clocks)

# USB CDC serial through the Pico's USB connector; no UART adapter needed.
pico_enable_stdio_usb(sesame 1)
pico_enable_stdio_uart(sesame 0)
pico_add_extra_outputs(sesame)
