/*
 * Sesame eight-servo bench test: Pico 2 now, Pico 2 W later.
 * Connect using USB serial (115200 baud, newline or CR line ending).
 *
 * Proposed wiring -- GP numbers are GPIO numbers, NOT header pin numbers.
 * Diagram ID  Label  Joint shown in supplied schematic   GPIO  Header pin
 *     00       R1    right upper/body joint              GP2      4
 *     01       R2    right lower/body joint              GlP3      5
 *     02       L1    left upper/body joint               GP4      6
 *     03       L2    left lower/body joint               GP5      7
 *     04       R4    right lower/outer leg joint         GP6      9
 *     05       R3    right upper/outer leg joint         GP7     10
 *     06       L3    left upper/outer leg joint          GP8     11
 *     07       L4    left lower/outer leg joint          GP9     12
 * "Upper/lower" means position in the image, not an assumed front/back.
 * The schematic numbers 00..07 identify servos; they are NOT GPIO numbers.
 *
 * Wire each servo SIGNAL to its GPIO. Use a separate servo-rated supply
 * at the voltage specified for your servos, with its ground connected to
 * Pico GND (e.g. header pin 3). Do not power eight servos from Pico 3V3.
 * Support the robot and test one joint at a time before fitting linkages.
 *
 * 50 Hz PWM = one pulse every 20 ms. Pulse WIDTH sets servo position.
 * The demo's 1 kHz PWM is not the usual hobby-servo control signal.
 * Default 500..2500 us limits give MG90S-style servos their full ~180
 * degrees with 90 at 1500 us. Units vary: if one strains or buzzes at an
 * end, narrow that servo's limits below (e.g. 600..2400).
 * "Degrees" below are nominal electrical commands, not calibrated leg angles.
 * The schematic's mirrored directions require mechanical calibration later.
 * No PWM pulses at boot. A first position command may move a joint suddenly.
 * 'off' stops pulses; it does not disconnect servo power or guarantee release.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include "pico/stdlib.h"
#include "hardware/clocks.h"
#include "hardware/pwm.h"

#define SERVO_COUNT 8
#define FRAME_US 20000u

typedef struct {
    const char *name;
    uint gpio;
    uint min_us;     // Edit individually after checking servo/linkage limits.
    uint max_us;
    uint pulse_us;   // Zero means pulses are off.
} servo_t;

// Array order is exactly the diagram's 00..07 numbering.
static servo_t servos[SERVO_COUNT] = {
    {"R1", 2, 500, 2500, 0}, // 00: right upper body
    {"R2", 3, 500, 2500, 0}, // 01: right lower body
    {"L1", 4, 500, 2500, 0}, // 02: left upper body
    {"L2", 5, 500, 2500, 0}, // 03: left lower body
    {"R4", 6, 500, 2500, 0}, // 04: right lower outer leg
    {"R3", 7, 500, 2500, 0}, // 05: right upper outer leg
    {"L3", 8, 500, 2500, 0}, // 06: left upper outer leg
    {"L4", 9, 500, 2500, 0}, // 07: left lower outer leg
};

static void set_pulse(servo_t *servo, uint us) {
    servo->pulse_us = us;
    pwm_set_gpio_level(servo->gpio, us);
}

static void init_servos(void) {
    // One counter tick per microsecond, using the actual system clock.
    // GP2/3, GP4/5, GP6/7, GP8/9 share slices, but have separate A/B outputs.
    // Configure each slice ONCE so initializing B never resets channel A.
    uint32_t configured = 0;
    for (int i = 0; i < SERVO_COUNT; ++i) {
        uint slice = pwm_gpio_to_slice_num(servos[i].gpio);
        if (!(configured & (1u << slice))) {
            pwm_config config = pwm_get_default_config();
            pwm_config_set_clkdiv(&config, (float)clock_get_hz(clk_sys) / 1000000.0f);
            pwm_config_set_wrap(&config, FRAME_US - 1);
            pwm_init(slice, &config, false);
            pwm_set_both_levels(slice, 0, 0);
            configured |= 1u << slice;
        }
        gpio_set_function(servos[i].gpio, GPIO_FUNC_PWM);
    }
    pwm_set_mask_enabled(configured);
}

static void help(void) {
    puts("Commands (press Enter):\n"
         "  R1 90       nominal angle 0..180; also L1..L4, R1..R4\n"
         "  00 90       same, using schematic ID 00..07\n"
         "  us R1 1500  pulse width, within that servo's configured limits\n"
         "  L1 90 L3 45         move several servos together (up to all 8)\n"
         "  us L1 1500 L3 1600  same, using pulse widths\n"
         "  off R1      stop pulses for one servo\n"
         "  off         stop pulses for all eight servos\n"
         "  status      show wiring, limits and current pulse widths\n"
         "  help        show commands\n"
         "Starts with pulses OFF. Test one supported joint at a time.");
}

static int servo_index(const char *name) {
    for (int i = 0; i < SERVO_COUNT; ++i)
        if (!strcmp(name, servos[i].name)) return i;
    // Only accept the eight exact diagram IDs, not partially parsed numbers.
    if (strlen(name) == 2 && name[0] == '0' && name[1] >= '0' && name[1] <= '7')
        return name[1] - '0';
    return -1;
}

// Longest command: US plus a name and number for all eight servos.
#define MAX_ARGS (1 + 2 * SERVO_COUNT)

static void command(char *line) {
    char *args[MAX_ARGS];
    int count = 0;
    for (char *s = strtok(line, " \t"); s; s = strtok(NULL, " \t")) {
        if (count == MAX_ARGS) { puts("Too many arguments."); return; }
        args[count++] = s;
    }
    if (!count) return;
    if (count == 1 && !strcmp(args[0], "HELP")) { help(); return; }
    if (count == 1 && !strcmp(args[0], "STATUS")) {
        for (int i = 0; i < SERVO_COUNT; ++i)
            printf("%02d %s GP%u: %u us (0=off), limits %u..%u us\n",
                   i, servos[i].name, servos[i].gpio, servos[i].pulse_us,
                   servos[i].min_us, servos[i].max_us);
        return;
    }
    if (!strcmp(args[0], "OFF") && count <= 2) {
        int index = count == 2 ? servo_index(args[1]) : -1;
        if (count == 2 && index < 0) { puts("Unknown servo."); return; }
        for (int i = 0; i < SERVO_COUNT; ++i)
            if (count == 1 || i == index) set_pulse(&servos[i], 0);
        puts("Pulses off.");
        return;
    }
    // One or more "servo value" pairs, optionally after US.
    bool raw = !strcmp(args[0], "US");
    int first = raw ? 1 : 0;
    int pairs = (count - first) / 2;
    if (pairs < 1 || (count - first) % 2) { puts("Invalid command. Type help."); return; }

    // Check every pair before moving anything, so a typo moves nothing.
    int index[SERVO_COUNT];
    uint us[SERVO_COUNT];
    for (int p = 0; p < pairs; ++p) {
        char *name = args[first + 2 * p];
        char *number = args[first + 2 * p + 1];
        index[p] = servo_index(name);
        if (index[p] < 0) {
            printf("Unknown servo %s. Use R1..R4, L1..L4 or 00..07. No change.\n", name);
            return;
        }
        for (int q = 0; q < p; ++q)
            if (index[q] == index[p]) {
                printf("%s is listed twice. No change.\n", servos[index[p]].name);
                return;
            }
        // Require short, unsigned decimal input before calling strtol.
        if (strlen(number) > 5 || !*number) { puts("Invalid number. No change."); return; }
        for (char *s = number; *s; ++s)
            if (!isdigit((unsigned char)*s)) {
                puts("Use a whole positive number. No change.");
                return;
            }
        long value = strtol(number, NULL, 10);
        servo_t *servo = &servos[index[p]];
        if ((raw && (value < servo->min_us || value > servo->max_us)) ||
            (!raw && value > 180)) {
            printf("%s: outside configured range; no change.\n", servo->name);
            return;
        }
        us[p] = raw ? (uint)value : servo->min_us +
            ((uint)value * (servo->max_us - servo->min_us) + 90u) / 180u;
    }

    // All slices share one 20 ms frame, so these land on the same pulse.
    for (int p = 0; p < pairs; ++p) set_pulse(&servos[index[p]], us[p]);
    for (int p = 0; p < pairs; ++p)
        printf("%s GP%u -> %u us\n", servos[index[p]].name, servos[index[p]].gpio, us[p]);
}

int main(void) {
    stdio_init_all();
    init_servos();
    // Hardware keeps generating pulses while the CPU reads USB commands.
    char line[80];
    size_t used = 0;
    bool overflow = false;
    bool previous_cr = false;
    while (true) {
        int c = getchar_timeout_us(10000);
        if (c == PICO_ERROR_TIMEOUT) continue;
        if (c == '\r' || c == '\n') {
            if (c == '\n' && previous_cr) { previous_cr = false; continue; }
            previous_cr = c == '\r';
            putchar('\n');
            line[used] = '\0';
            if (overflow) puts("Line too long; ignored.");
            else command(line);
            used = 0;
            overflow = false;
            printf("> ");
            fflush(stdout);
        } else {
            previous_cr = false;
            if ((c == 8 || c == 127) && !overflow && used) {
                --used;
                printf("\b \b");
            } else if (c >= 32 && c <= 126 && !overflow) {
                if (used < sizeof(line) - 1) {
                    line[used++] = (char)toupper((unsigned char)c);
                    putchar(c);
                } else overflow = true;
            }
        }
    }
}
