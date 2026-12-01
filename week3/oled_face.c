// ################## BEGIN AI-GENERATED CODE ##################

#include "oled_face.h"
#include "pico/stdlib.h"
#include "hardware/i2c.h"
#include <string.h>

#define OLED_I2C i2c1
#define OLED_SDA 14
#define OLED_SCL 15
#define OLED_ADDR 0x3C

#define OLED_WIDTH 128
#define OLED_HEIGHT 64

static uint8_t buffer[1024];

static face_t current_face = FACE_SAD;
static bool oled_ready = false;
static bool dirty = true;

static int page = 8;
static uint32_t next_animation = 0;
static uint32_t animation_started;
static int eye_height = 15;
static int look_x, look_y, face_bob;
static bool mouth_open;
static int dance_offset = 0;

// Send commands to SSD1306
static bool oled_commands(const uint8_t *cmd, size_t len) {
    uint8_t packet[32];

    if (len > sizeof(packet) - 1)
        return false;

    packet[0] = 0x00;
    memcpy(packet + 1, cmd, len);

    return i2c_write_timeout_us(
        OLED_I2C, OLED_ADDR,
        packet, len + 1,
        false, 5000
    ) == (int)(len + 1);
}

// Initialize the display
void oled_face_init(void) {
    i2c_init(OLED_I2C, 400000);

    gpio_set_function(OLED_SDA, GPIO_FUNC_I2C);
    gpio_set_function(OLED_SCL, GPIO_FUNC_I2C);

    gpio_pull_up(OLED_SDA);
    gpio_pull_up(OLED_SCL);

    sleep_ms(100);

    const uint8_t init[] = {
        0xAE,       // Display off
        0xD5, 0x80, // Clock
        0xA8, 0x3F, // 64 rows
        0xD3, 0x00, // Offset
        0x40,       // Start line
        0x8D, 0x14, // Charge pump
        0x20, 0x02, // Page addressing
        0xA1,       // Segment mapping
        0xC8,       // COM scan direction
        0xDA, 0x12,
        0x81, 0x7F, // Contrast
        0xD9, 0xF1,
        0xDB, 0x40,
        0xA4,
        0xA6,       // Normal display
        0xAF        // Display on
    };

    oled_ready = oled_commands(init, sizeof(init));
    animation_started = to_ms_since_boot(get_absolute_time());
    dirty = true;
}

// Set one pixel
static void pixel(int x, int y, bool on) {
    y += face_bob;
    if (x < 0 || x >= OLED_WIDTH ||
        y < 0 || y >= OLED_HEIGHT)
        return;

    int index = x + (y / 8) * OLED_WIDTH;
    uint8_t mask = 1u << (y % 8);

    if (on)
        buffer[index] |= mask;
    else
        buffer[index] &= ~mask;
}

// Filled ellipse
static void ellipse(int cx, int cy,
                    int rx, int ry, bool on) {
    for (int y = -ry; y <= ry; y++) {
        for (int x = -rx; x <= rx; x++) {
            if (x*x*ry*ry + y*y*rx*rx
                <= rx*rx*ry*ry) {

                pixel(cx+x, cy+y, on);
            }
        }
    }
}

// Draw a line
static void line(int x0, int y0,
                 int x1, int y1) {

    int dx = x1 - x0;
    int dy = y1 - y0;

    int ax = dx < 0 ? -dx : dx;
    int ay = dy < 0 ? -dy : dy;

    int steps = ax > ay ? ax : ay;

    if (steps == 0) {
        pixel(x0, y0, true);
        return;
    }

    for (int i = 0; i <= steps; i++) {
        pixel(
            x0 + dx*i/steps,
            y0 + dy*i/steps,
            true
        );
    }
}

// Large kawaii eye with highlights
static void cute_eye(int x, int y) {
    x += look_x;
    y += look_y;
    ellipse(x, y, 12, eye_height, true);

    // Highlights shrink with the eyelids rather than floating outside the eye.
    if (eye_height >= 8) {
        ellipse(x+4, y-eye_height*2/5, 4, eye_height/3, false);
        ellipse(x-4, y+eye_height*2/5, 2, 1, false);
    }
}

// Happy or sleeping curved eye
static void curved_eye(int cx, int cy,
                       bool sleeping) {

    for (int x = -12; x <= 12; x++) {
        int y = x*x / 24;

        if (sleeping)
            y = -y;

        for (int t = 0; t < 3; t++) {
            pixel(cx+x, cy+y+t, true);
        }
    }
}

// Small anime sparkle
static void sparkle(int x, int y) {
    line(x-5, y, x+5, y);
    line(x, y-5, x, y+5);

    line(x-2, y-2, x+2, y+2);
    line(x-2, y+2, x+2, y-2);
}

// Blush marks
static void blush(void) {
    for (int i = 0; i < 3; i++) {
        int x = 14 + i*4;

        line(x, 45, x-2, 49);
        line(x+90, 45, x+88, 49);
    }
}

// Cat-shaped mouth
static void cat_mouth(void) {
    for (int x = -10; x <= 10; x++) {
        int a = x < 0 ? -x : x;
        int d = a - 5;

        int y = 49 + (25-d*d)/5;

        pixel(64+x, y, true);
        pixel(64+x, y+1, true);
    }
}

// Happy open mouth
static void smile(void) {
    for (int x = -10; x <= 10; x++) {
        int depth = 8 - x*x*8/100;

        for (int y = 0; y <= depth; y++)
            pixel(64+x, 48+y, true);
    }
}

// Render the current expression
static void draw_face(void) {
    memset(buffer, 0, sizeof(buffer));

    switch (current_face) {

        case FACE_IDLE:
            cute_eye(38, 31);
            cute_eye(90, 31);
            blush();
            if (mouth_open) {
                ellipse(64, 51, 5, 4, true);
                line(62, 52, 66, 52); // Tiny happy open-mouth expression.
            } else cat_mouth();
            break;

        case FACE_WALK:
            curved_eye(38, 23, eye_height == 1);
            curved_eye(90, 23, eye_height == 1);

            blush();
            smile();
            break;

        case FACE_SLEEP:
            curved_eye(38, 34, true);
            curved_eye(90, 34, true);

            ellipse(64, 49, 4, 3, true);

            // Small Z
            line(104, 5, 113, 5);
            line(113, 5, 104, 12);
            line(104, 12, 113, 12);
            break;

        case FACE_DANCE:
            if (eye_height == 1) {
                curved_eye(38, 30+dance_offset, true);
                curved_eye(90, 30-dance_offset, true);
            } else {
                sparkle(38, 30+dance_offset);
                sparkle(90, 30-dance_offset);
            }

            sparkle(15, 8);
            sparkle(112, 8);

            blush();
            smile();
            break;

        case FACE_SAD:
            cute_eye(38, 33);
            cute_eye(90, 33);

            // Worried eyebrows
            line(25, 16, 43, 9);
            line(85, 9, 103, 16);

            ellipse(64, 51, 4, 3, true);
            break;

        case FACE_EXCITED:
            cute_eye(38, 30);
            cute_eye(90, 30);

            sparkle(16, 8);
            sparkle(112, 8);

            blush();
            smile();
            break;
    }
}

void oled_face_set(face_t face) {
    if (current_face != face) {
        current_face = face;
        animation_started = to_ms_since_boot(get_absolute_time());
        eye_height = 15;
        look_x = look_y = face_bob = 0;
        mouth_open = false;
        next_animation = animation_started;
        dirty = true;
    }
}

// Transfer just one 128-byte display page
static bool send_page(int p) {
    uint8_t cmd[] = {
        (uint8_t)(0xB0 | p),
        0x00,
        0x10
    };

    if (!oled_commands(cmd, sizeof(cmd)))
        return false;

    uint8_t packet[129];
    packet[0] = 0x40;

    memcpy(packet+1, buffer+p*128, 128);

    return i2c_write_timeout_us(
        OLED_I2C, OLED_ADDR,
        packet, sizeof(packet),
        false, 5000
    ) == (int)sizeof(packet);
}

// Called repeatedly by main program
void oled_face_update(void) {
    if (!oled_ready)
        return;

    uint32_t now = to_ms_since_boot(
        get_absolute_time()
    );

    if ((int32_t)(now-next_animation) >= 0) {
        // About 12 fps, with no animation delays. A framebuffer is only redrawn
        // after its previous eight pages finish transferring below.
        uint32_t elapsed = now - animation_started;
        uint32_t phase = elapsed % 5200u;
        static const int bob[] = {0,0,0,-1,-1,-2,-2,-1,-1,0,0,1,1,1,0,0};
        face_bob = bob[(elapsed / 160u) % 16u];
        look_x = look_y = 0;
        eye_height = 15;
        mouth_open = false;

        if (current_face == FACE_IDLE || current_face == FACE_SAD ||
            current_face == FACE_EXCITED || current_face == FACE_WALK ||
            current_face == FACE_DANCE) {
            // Close, hold, reopen; every other cycle adds a cute double blink.
            uint32_t blink_phase = phase >= 2200u ? phase - 2200u : 1000u;
            if ((elapsed / 5200u) % 2u && phase >= 2680u)
                blink_phase = phase - 2680u;
            if (blink_phase < 80u) eye_height = 8;
            else if (blink_phase < 240u) eye_height = 1;
            else if (blink_phase < 320u) eye_height = 8;

            // Short glances ease outward and back instead of jumping sideways.
            if (phase >= 3200u && phase < 4400u) {
                uint32_t glance = phase - 3200u;
                int amount = glance < 240u ? (int)(glance / 80u) :
                    glance < 960u ? 3 : (int)((1200u - glance) / 80u);
                look_x = ((elapsed / 5200u) % 2u ? -1 : 1) * amount;
                look_y = -1;
            }
            mouth_open = phase >= 3600u && phase < 4080u;
        }
        if (current_face == FACE_WALK)
            face_bob = (elapsed / 160u) % 2u ? -2 : 1;
        if (current_face == FACE_DANCE)
            dance_offset = (elapsed / 200u) % 2u ? -4 : 4;
        next_animation = now + 80u;
        dirty = true;
    }

    if (page >= 8 && dirty) {
        draw_face();
        dirty = false;
        page = 0;
    }

    if (page < 8) {
        if (send_page(page))
            page++;
        else {
            oled_ready = false;
            page = 8;
        }
    }
}

// ################## END AI-GENERATED CODE ##################