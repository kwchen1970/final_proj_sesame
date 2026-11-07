/**
 * Sesame robot: one-leg test on the Raspberry Pi Pico 2 W
 *
 * Ported from the ESP32 code in sesame-robot/firmware:
 *   - serial commands from debugging-firmware/sesame-motor-tester.ino
 *   - pulse range, rest and stand poses from sesame-firmware-main.ino
 *     and movement-sequences.h
 *   - the step sequence from runTurnLeft() in movement-sequences.h
 *
 * A Sesame leg is two servos: a hip (R1, R2, L1, L2) and a foot
 * (R3, R4, L3, L4). The servos stay limp until the first command.
 *
 * HARDWARE CONNECTIONS
 *   - GPIO 4 ---> hip servo signal
 *   - GPIO 5 ---> foot servo signal
 *   - GPIO 0 ---> UART RX on the serial adapter (115200 baud)
 *   - GPIO 1 ---> UART TX on the serial adapter
 *   - External 5V supply ---> servo power (red wires)
 *   - External supply GND ---> servo GND and a Pico GND pin
 *
 * SERIAL COMMANDS (angles are 0-180 degrees)
 *   0,45            move servo 0 (hip) to 45 degrees
 *   1,120           move servo 1 (foot) to 120 degrees
 *   all,30          move both servos to 30 degrees
 *   pose 120,150    move hip to 120 and foot to 150 together
 *   speed 60        limit moves to 60 degrees per second (0 = full speed)
 *   sweep 0,45,135  swing servo 0 between 45 and 135 a few times
 *   rest            both servos to 90 degrees
 *   stand           standing pose
 *   step            lift, swing, plant and return the leg 4 times
 *   step 8          same, 8 times
 *   pos             print the angles and speed
 *   stop            stop the pulses so the servos go limp
 *   help            print the command list
 *
 * Pressing any key during sweep or step ends it after the current cycle.
 * The first move after a limp servo always runs at full speed, because
 * the code can't know where a limp servo has been pushed to.
 */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>

#include "pico/stdlib.h"
#include "pico/multicore.h"

#include "hardware/pwm.h"
#include "hardware/irq.h"

#include "pt_cornell_rp2040_v1_4.h"

// PWM wrap value and clock divide value
// For a CPU rate of 150 MHz, the divider gives a 1 MHz PWM clock, so
// one count is 1 us and the channel level is the pulse width in us.
// The wrap value then gives the 50 Hz period that servos expect.
#define WRAPVAL 19999
#define CLKDIV 150.0f

// Pulse widths for 0 and 180 degrees. This is the full 180 degrees of
// travel, centered on 1500 us at 90 degrees. The Sesame firmware asks for
// 732-2929 us, but ESP32Servo caps that to 732-2500 us, which only gives
// about 160 degrees of real movement.
#define MIN_PULSE 500
#define MAX_PULSE 2500

// Servo IDs used by the serial commands
#define HIP 0
#define FOOT 1
#define NUM_SERVOS 2

// GPIOs we're using for PWM (slice 2, channels A and B)
static const uint servo_pins[NUM_SERVOS] = {4, 5};

// Leg angles, taken from the R1/R3 leg in the Sesame firmware.
// These also fit the L2/L4 leg. For the mirrored R2/R4 and L1/L3 legs,
// change each angle to 180 minus the value here.
#define HIP_STAND 135
#define HIP_SWING 180
#define FOOT_STAND 180
#define FOOT_LIFT 135

// Time between step frames (frameDelay in the Sesame firmware)
#define FRAME_US 100000
#define STEP_CYCLES 4
#define MAX_CYCLES 50

// Sweep settings
#define SWEEP_CYCLES 3
#define SWEEP_PAUSE_US 500000

// Speed-limited moves update once per 50 Hz servo period
#define MOTION_TICK_US 20000
#define MOTION_TICK_S 0.02f

// Servo state
static float current_angle[NUM_SERVOS] ;
static int target_angle[NUM_SERVOS] ;
static bool limp[NUM_SERVOS] = {true, true} ;

// Move speed in degrees per second, 0 means full speed
static int speed = 0 ;

// Used by WAIT_FOR_MOVE
static uint64_t pause_end ;
static int pause_us ;

// The new level is latched at the next wrap, so no ISR is needed
static void write_servo(int id, float angle) {
    int pulse = MIN_PULSE + (int)(angle * (MAX_PULSE - MIN_PULSE) / 180.0f);
    pwm_set_gpio_level(servo_pins[id], pulse);
}

// Move one servo. Angles outside 0-180 are clamped.
static void set_servo_angle(int id, int angle) {
    if (angle < 0) angle = 0;
    if (angle > 180) angle = 180;
    target_angle[id] = angle;
    // Otherwise the motion thread walks the servo to the target
    if (speed == 0 || limp[id]) {
        limp[id] = false;
        current_angle[id] = angle;
        write_servo(id, angle);
    }
}

// A level of 0 holds the signal low, which leaves the servos limp
static void stop_servos(void) {
    for (int id = 0; id < NUM_SERVOS; id++) {
        limp[id] = true;
        pwm_set_gpio_level(servo_pins[id], 0);
    }
}

static void stand_pose(void) {
    set_servo_angle(HIP, HIP_STAND);
    set_servo_angle(FOOT, FOOT_STAND);
}

static bool servos_settled(void) {
    for (int id = 0; id < NUM_SERVOS; id++) {
        if (!limp[id] && current_angle[id] != target_angle[id]) return false;
    }
    return true;
}

static void start_pause(int us) {
    pause_us = us;
    pause_end = time_us_64() + us;
}

// True once the servos have been settled for the whole pause
static bool move_finished(void) {
    if (!servos_settled()) {
        pause_end = time_us_64() + pause_us;
        return false;
    }
    return time_us_64() >= pause_end;
}

// Wait for the servos to arrive, then pause. This has to stay a single
// yield, since protothreads can't have two yields on one source line.
#define WAIT_FOR_MOVE(us) do { \
    start_pause(us); \
    PT_YIELD_UNTIL(pt, move_finished()); \
} while(0)

static void print_help(void) {
    sprintf(pt_serial_out_buffer,
            "Angles are 0-180. Commands:\r\n"
            "  0,45  1,120  all,30  pose 120,150\r\n"
            "  speed 60  sweep 0,45,135  step  step 8\r\n"
            "  rest  stand  pos  stop  help\r\n");
}

// Motion thread: walks each servo toward its target at the set speed
static PT_THREAD (protothread_motion(struct pt *pt))
{
    PT_BEGIN(pt) ;
    while(1) {
        for (int id = 0; id < NUM_SERVOS; id++) {
            float delta = target_angle[id] - current_angle[id];
            float max_move = speed * MOTION_TICK_S;
            if (limp[id] || delta == 0.0f) continue;
            if (speed == 0 || fabsf(delta) <= max_move) {
                current_angle[id] = target_angle[id];
            }
            else {
                current_angle[id] += (delta > 0.0f) ? max_move : -max_move;
            }
            write_servo(id, current_angle[id]);
        }
        PT_YIELD_usec(MOTION_TICK_US) ;
    }
    PT_END(pt) ;
}

// User input thread
static PT_THREAD (protothread_serial(struct pt *pt))
{
    PT_BEGIN(pt) ;
    static int id ;
    static int angle ;
    static int angle2 ;
    static int count ;
    static int cycle ;

    print_help() ;
    serial_write ;

    while(1) {
        sprintf(pt_serial_out_buffer, "leg> ");
        serial_write ;
        // spawn a thread to do the non-blocking serial read
        serial_read ;

        if (strcmp(pt_serial_in_buffer, "stop") == 0) {
            stop_servos() ;
            sprintf(pt_serial_out_buffer, "OK: servos limp\r\n");
        }
        else if (strcmp(pt_serial_in_buffer, "rest") == 0) {
            set_servo_angle(HIP, 90) ;
            set_servo_angle(FOOT, 90) ;
            sprintf(pt_serial_out_buffer, "OK: rest\r\n");
        }
        else if (strcmp(pt_serial_in_buffer, "stand") == 0) {
            stand_pose() ;
            sprintf(pt_serial_out_buffer, "OK: stand\r\n");
        }
        else if (strcmp(pt_serial_in_buffer, "help") == 0) {
            print_help() ;
        }
        else if (strcmp(pt_serial_in_buffer, "pos") == 0) {
            sprintf(pt_serial_out_buffer, "hip %d%s, foot %d%s, speed %d\r\n",
                    target_angle[HIP], limp[HIP] ? " (limp)" : "",
                    target_angle[FOOT], limp[FOOT] ? " (limp)" : "",
                    speed);
        }
        else if (sscanf(pt_serial_in_buffer, "speed %d", &count) == 1) {
            if (count < 0) {
                sprintf(pt_serial_out_buffer, "Error: speed can't be negative\r\n");
            }
            else {
                speed = count ;
                sprintf(pt_serial_out_buffer, "OK: speed %d\r\n", speed);
            }
        }
        else if (sscanf(pt_serial_in_buffer, "pose %d,%d", &angle, &angle2) == 2) {
            set_servo_angle(HIP, angle) ;
            set_servo_angle(FOOT, angle2) ;
            sprintf(pt_serial_out_buffer, "OK: pose\r\n");
        }
        else if (sscanf(pt_serial_in_buffer, "sweep %d,%d,%d", &id, &angle, &angle2) == 3) {
            if (id < 0 || id >= NUM_SERVOS) {
                sprintf(pt_serial_out_buffer, "Error: servo ID must be 0 or 1\r\n");
            }
            else {
                for (cycle = 0; cycle < SWEEP_CYCLES && !uart_is_readable(UART_ID); cycle++) {
                    set_servo_angle(id, angle) ;
                    WAIT_FOR_MOVE(SWEEP_PAUSE_US) ;
                    set_servo_angle(id, angle2) ;
                    WAIT_FOR_MOVE(SWEEP_PAUSE_US) ;
                }
                sprintf(pt_serial_out_buffer, "OK: sweep done\r\n");
            }
        }
        else if (strncmp(pt_serial_in_buffer, "step", 4) == 0) {
            count = STEP_CYCLES ;
            sscanf(pt_serial_in_buffer, "step %d", &count) ;
            if (count < 1) count = 1 ;
            if (count > MAX_CYCLES) count = MAX_CYCLES ;
            stand_pose() ;
            WAIT_FOR_MOVE(FRAME_US) ;
            for (cycle = 0; cycle < count && !uart_is_readable(UART_ID); cycle++) {
                set_servo_angle(FOOT, FOOT_LIFT) ;
                WAIT_FOR_MOVE(FRAME_US) ;
                set_servo_angle(HIP, HIP_SWING) ;
                WAIT_FOR_MOVE(FRAME_US) ;
                set_servo_angle(FOOT, FOOT_STAND) ;
                WAIT_FOR_MOVE(FRAME_US) ;
                set_servo_angle(HIP, HIP_STAND) ;
                WAIT_FOR_MOVE(FRAME_US) ;
            }
            sprintf(pt_serial_out_buffer, "OK: step done\r\n");
        }
        else if (sscanf(pt_serial_in_buffer, "all,%d", &angle) == 1) {
            set_servo_angle(HIP, angle) ;
            set_servo_angle(FOOT, angle) ;
            sprintf(pt_serial_out_buffer, "OK: both servos moved\r\n");
        }
        else if (sscanf(pt_serial_in_buffer, "%d,%d", &id, &angle) == 2) {
            if (id < 0 || id >= NUM_SERVOS) {
                sprintf(pt_serial_out_buffer, "Error: servo ID must be 0 or 1\r\n");
            }
            else {
                set_servo_angle(id, angle) ;
                sprintf(pt_serial_out_buffer, "OK: servo %d moved\r\n", id);
            }
        }
        else {
            sprintf(pt_serial_out_buffer, "Error: unknown command\r\n");
        }
        serial_write ;
    }
    PT_END(pt) ;
}

int main() {

    // Initialize stdio
    stdio_init_all();

    ////////////////////////////////////////////////////////////////////////
    ///////////////////////// PWM CONFIGURATION ////////////////////////////
    ////////////////////////////////////////////////////////////////////////
    for (int id = 0; id < NUM_SERVOS; id++) {
        // Tell the GPIO that it is allocated to the PWM
        gpio_set_function(servo_pins[id], GPIO_FUNC_PWM);

        // This section configures the period of the PWM signals
        uint slice_num = pwm_gpio_to_slice_num(servo_pins[id]);
        pwm_set_wrap(slice_num, WRAPVAL);
        pwm_set_clkdiv(slice_num, CLKDIV);

        // Start with no pulses, then start the channel
        pwm_set_gpio_level(servo_pins[id], 0);
        pwm_set_enabled(slice_num, true);
    }

    ////////////////////////////////////////////////////////////////////////
    ///////////////////////////// ROCK AND ROLL ////////////////////////////
    ////////////////////////////////////////////////////////////////////////
    pt_add_thread(protothread_motion) ;
    pt_add_thread(protothread_serial) ;
    pt_schedule_start ;

}
