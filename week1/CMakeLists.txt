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
set(PICO_BOARD pico2_w CACHE STRING "Board type")

# cmake version
cmake_minimum_required(VERSION 3.13)

# include the sdk.cmake file
if (NOT PICO_SDK_PATH)
    set(PICO_SDK_PATH "${USERHOME}/.pico-sdk/sdk/${sdkVersion}")
endif()
include(${PICO_SDK_PATH}/external/pico_sdk_import.cmake)

# give the project a name (anything you want)
project(Sesame_Leg C CXX ASM)

# initialize the sdk
pico_sdk_init()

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
