"""Host tests for the real sesame.c callbacks; no Pico/controller required.
Run: python3 week3/tests/test_controller.py
Only the hardware/Bluetooth boundary is stubbed; control and gait code is real.
"""
# ################## BEGIN AI-GENERATED CODE ##################
from pathlib import Path
import os
import subprocess

import tempfile
SOURCE = Path(__file__).resolve().parents[1] / "sesame.c"
# ################## END AI-GENERATED CODE ##################
# ################## BEGIN AI-GENERATED CODE ##################
STUBS = r"""
#pragma once
#include <stdbool.h>
#include <stdint.h>
#include <stddef.h>
#include <string.h>
typedef unsigned int uint;
static uint32_t fake_ms;
static unsigned scans, erased_keys;
#include "oled_face.h"
static face_t displayed_face;
void oled_face_init(void) {}
void oled_face_set(face_t f) { displayed_face=f; }
void oled_face_update(void) {}

static unsigned overlay_calls;

static char shown_text[3][16];
void oled_face_message(const char *a, const char *b, const char *c, uint32_t ms) {

 ++overlay_calls;

 (void)ms; const char *l[3]={a,b,c};
 for(int i=0;i<3;++i){ shown_text[i][0]=0; if(l[i]) strncpy(shown_text[i],l[i],15); }
}
#define PICO_ERROR_TIMEOUT (-1)
#define GPIO_FUNC_PWM 1
#define CYW43_WL_GPIO_LED_PIN 0
#define clk_sys 0
static uint32_t get_absolute_time(void) { return fake_ms; }
static uint32_t to_ms_since_boot(uint32_t t) { return t; }
static void stdio_init_all(void) {}
static int getchar_timeout_us(uint t) { (void)t; return PICO_ERROR_TIMEOUT; }
static int cyw43_arch_init(void) { return 0; }
static void cyw43_arch_gpio_put(uint p, bool v) { (void)p; (void)v; }
static uint clock_get_hz(uint c) { (void)c; return 150000000; }
typedef struct { int unused; } pwm_config;
static pwm_config pwm_get_default_config(void) { return (pwm_config){0}; }
static uint pwm_gpio_to_slice_num(uint p) { return p / 2; }
static void pwm_set_gpio_level(uint p, uint v) { (void)p; (void)v; }
static void pwm_config_set_clkdiv(pwm_config *c, float v) { (void)c; (void)v; }
static void pwm_config_set_wrap(pwm_config *c, uint v) { (void)c; (void)v; }
static void pwm_init(uint s, pwm_config *c, bool b) { (void)s; (void)c; (void)b; }
static void pwm_set_both_levels(uint s, uint a, uint b) { (void)s; (void)a; (void)b; }
static void gpio_set_function(uint p, uint f) { (void)p; (void)f; }
static void pwm_set_mask_enabled(uint m) { (void)m; }
typedef struct { int unused; } btstack_timer_source_t;
static void btstack_run_loop_set_timer(btstack_timer_source_t *t, uint ms) { (void)t; (void)ms; }
static void btstack_run_loop_add_timer(btstack_timer_source_t *t) { (void)t; }
static void btstack_run_loop_set_timer_handler(btstack_timer_source_t *t, void (*f)(btstack_timer_source_t*)) { (void)t; (void)f; }
static void btstack_run_loop_execute(void) {}
enum { CONTROLLER_TYPE_XBoxOneController=32, UNI_CONTROLLER_CLASS_GAMEPAD=1,
       UNI_HID_DEVICE_TYPE_GAMEPAD=1, BUTTON_A=1, BUTTON_B=2, BUTTON_X=4, BUTTON_Y=8, BUTTON_SHOULDER_R=128, BUTTON_SHOULDER_L=16 };
typedef enum { UNI_ERROR_SUCCESS, UNI_ERROR_INVALID_CONTROLLER } uni_error_t;
typedef enum { UNI_PLATFORM_OOB_GAMEPAD_SYSTEM_BUTTON, UNI_PLATFORM_OOB_BLUETOOTH_ENABLED } uni_platform_oob_event_t;
typedef struct { int controller_type; bool virtual_device; } uni_hid_device_t;
// ################## BEGIN AI-GENERATED CODE ##################
enum { DPAD_UP=1,DPAD_DOWN=2,DPAD_RIGHT=4,DPAD_LEFT=8 };
typedef struct { int32_t axis_x, axis_y; uint16_t buttons; uint8_t dpad; } uni_gamepad_t;
// ################## END AI-GENERATED CODE ##################

typedef struct { int klass; uni_gamepad_t gamepad; } uni_controller_t;
struct uni_platform {
 const char *name;
 void (*init)(int, const char**);
 void (*on_init_complete)(void);
 void (*on_device_connected)(uni_hid_device_t*);
 uni_error_t (*on_device_ready)(uni_hid_device_t*);
 void (*on_device_disconnected)(uni_hid_device_t*);
 void (*on_controller_data)(uni_hid_device_t*, uni_controller_t*);
 void (*on_oob_event)(uni_platform_oob_event_t, void*);
};
static bool uni_hid_device_is_virtual_device(uni_hid_device_t *d) { return d->virtual_device; }
static void uni_hid_device_set_allowed_types(uint t) { (void)t; }
static void uni_bt_le_scan_start(void) { ++scans; }
static bool bredr_on = true;
static void uni_bt_bredr_set_enabled(bool e) { bredr_on = e; }
static void uni_bt_del_keys_unsafe(void) { ++erased_keys; }
static void uni_hid_device_disconnect(uni_hid_device_t *d) { (void)d; }
static void uni_platform_set_custom(struct uni_platform *p) { (void)p; }
static void uni_init(int c, const char **v) { (void)c; (void)v; }
#define HCI_EVENT_PACKET 4
#define GAP_EVENT_ADVERTISING_REPORT 0xDA
typedef void (*btstack_packet_handler_t)(uint8_t, uint16_t, uint8_t*, uint16_t);
typedef struct { btstack_packet_handler_t callback; } btstack_packet_callback_registration_t;
static void hci_add_event_handler(btstack_packet_callback_registration_t *r) { (void)r; }
static uint8_t hci_event_packet_get_type(const uint8_t *p) { return p[0]; }
static const uint8_t *fake_adv; static uint8_t fake_adv_len, fake_rssi;
static const uint8_t *gap_event_advertising_report_get_data(const uint8_t *p) { (void)p; return fake_adv; }
static uint8_t gap_event_advertising_report_get_data_length(const uint8_t *p) { (void)p; return fake_adv_len; }
static uint8_t gap_event_advertising_report_get_rssi(const uint8_t *p) { (void)p; return fake_rssi; }
"""

TEST = r"""
#include <assert.h>
#define main sesame_firmware_main
#include "sesame_under_test.c"
#undef main
static uni_hid_device_t xbox = {.controller_type=CONTROLLER_TYPE_XBoxOneController};
static uni_hid_device_t other = {.controller_type=1};
static void report(int x, int y, unsigned buttons) {
 uni_controller_t ctl = {.klass=UNI_CONTROLLER_CLASS_GAMEPAD,
                         .gamepad={.axis_x=x, .axis_y=y, .buttons=buttons}};
 controller_data(&xbox, &ctl);
}
// ################## BEGIN AI-GENERATED CODE ##################
static void pad(uint8_t dpad) {
 uni_controller_t ctl={.klass=UNI_CONTROLLER_CLASS_GAMEPAD,.gamepad={.dpad=dpad}};
 controller_data(&xbox,&ctl);
}
// ################## END AI-GENERATED CODE ##################
static void send(const char *s) { char b[80]; strcpy(b,s); command(b); }
static void tick(uint32_t t) { fake_ms=t; motion_update(); servo_startup_update(); }
int main(void) {
 // Group commands queue all eight, then enable just one every 150 ms.
 send("R1 90 R2 90 L1 90 L2 90 R4 90 R3 90 L3 90 L4 90");
 for(int i=0;i<8;++i) assert(!servos[i].pulse_us && pending_pulse[i]==1500);
 tick(0); assert(servos[0].pulse_us==1500 && !servos[1].pulse_us);
 fake_ms=149;servo_startup_update();assert(!servos[1].pulse_us);
 fake_ms=150;servo_startup_update();assert(servos[1].pulse_us==1500 && !servos[2].pulse_us);
 send("STOP");fake_ms=1000;servo_startup_update();
 for(int i=2;i<8;++i) assert(!servos[i].pulse_us && !pending_pulse[i]);
 send("STAND");tick(1020);send("OFF");tick(2000);
 for(int i=0;i<8;++i)assert(!servos[i].pulse_us && !pending_pulse[i]);
 // Reset simulated time for the existing connection and gait tests.
 fake_ms=0;next_tick=0;servo_started=false;
 assert(xbox_platform.init && xbox_platform.on_device_connected && xbox_platform.on_oob_event);
 assert(joystick_motion(0,0)==HOLD);
 assert(joystick_motion(100,-100)==HOLD);
 assert(joystick_motion(0,-512)==FORWARD);
 assert(joystick_motion(0,511)==BACKWARD);
 assert(joystick_motion(-512,0)==LEFT);
 assert(joystick_motion(511,0)==RIGHT);
 assert(joystick_motion(200,-400)==FORWARD);
 assert(joystick_motion(-400,200)==LEFT);
 bluetooth_ready(); assert(scans==1 && erased_keys==0);
 assert(controller_ready(&other)==UNI_ERROR_INVALID_CONTROLLER);
 assert(controller_ready(&xbox)==UNI_ERROR_SUCCESS);
 for(int i=0;i<8;++i) assert(servos[i].pulse_us==0); // Pairing doesn't energize joints.
 assert(controller_ready(&other)==UNI_ERROR_INVALID_CONTROLLER);
 report(0,-500,0); assert(motion==HOLD); // Held stick cannot move on reconnect.
 report(0,0,0); assert(controller_armed);
 report(0,-500,0); assert(motion==FORWARD);
 uint32_t deadline=next_frame;
 fake_ms=100; report(0,-450,0); assert(next_frame==deadline);
 uint32_t prepared_at=0;
 for(uint32_t t=100;t<=1800;t+=20) {
  tick(t);
  if(gait_step==1){prepared_at=t;break;}
 }
 assert(prepared_at && prepared_at<1800); // Staggering only; no fixed 2s wait.
 // Repeat all four source phases twice, including the cycle boundary.
 for(int f=0;f<8;++f) {
  tick(prepared_at+(f+1)*260);
  for(int i=0;i<8;++i)
   if(gait_frames[0][f%4][i]>=0)
    assert(servos[i].pulse_us==angle_pulse(i,gait_frames[0][f%4][i]));
 }
 int phase=gait_step; deadline=next_frame;
 report(500,0,0); assert(motion==RIGHT && gait_step==phase && next_frame==deadline);
 report(-500,0,0); assert(motion==LEFT);
 report(0,500,0); assert(motion==BACKWARD);
 report(0,0,0); assert(motion==STAND);
 uint32_t stand_deadline=next_frame;
 report(0,0,0);assert(next_frame==stand_deadline);
 int old_error=abs((int)servos[0].pulse_us-(int)angle_pulse(0,stand_angles[0]));
 tick(5000);
 assert(abs((int)servos[0].pulse_us-(int)angle_pulse(0,stand_angles[0]))<=old_error);
 // Serial stop/off must win over a still-held joystick.
 report(0,-500,0); send("STOP"); report(0,-500,0); assert(motion==HOLD);
 report(0,0,0);report(0,-500,0);assert(motion==FORWARD);
 send("OFF");report(0,-500,0);tick(6000);
 for(int i=0;i<8;++i)assert(servos[i].pulse_us==0);
 // Serial stand/manual motion also works while an idle controller reports.
 send("STAND");report(0,0,0);report(0,0,0);assert(motion==STAND);
 report(0,-500,0);send("R1 90");report(0,-500,0);tick(7000);
 assert(motion==HOLD && servos[0].pulse_us==1500);
 // The Xbox button stops and requires neutral before resuming.
 report(0,0,0);report(0,-500,0);controller_event(UNI_PLATFORM_OOB_GAMEPAD_SYSTEM_BUTTON,&xbox);assert(motion==HOLD);
 report(0,-500,0);assert(motion==HOLD);
 report(0,0,0);report(0,-500,0);assert(motion==FORWARD);
 controller_event(UNI_PLATFORM_OOB_GAMEPAD_SYSTEM_BUTTON,&xbox);assert(motion==HOLD);
 report(0,0,0);report(0,-500,0);
 controller_disconnected(&other);assert(motion==FORWARD);
 controller_disconnected(&xbox);assert(motion==HOLD && !controller);
 tick(8000); assert(!controller_armed);
 assert(controller_ready(&xbox)==UNI_ERROR_SUCCESS);
 report(0,-500,0);assert(motion==HOLD);
 send("FRAME 180");assert(frame_delay_ms==180);
 send("FRAME 0");assert(frame_delay_ms==180);
 // X toggles on edges; release/center must preserve the lie pose.
 report(0,0,0);report(0,0,BUTTON_X);assert(motion==LIE);
 uint32_t lie_deadline=next_frame;
 report(0,0,BUTTON_X);assert(motion==LIE && next_frame==lie_deadline);
 report(0,0,0);assert(motion==LIE);
 report(0,0,BUTTON_X);assert(motion==STAND);
 report(0,0,0);report(0,0,BUTTON_X);assert(motion==LIE);
 report(0,0,0);report(0,-500,0);
 assert(motion==FORWARD && gait_step==-1);
 for(int i=0;i<8;++i)assert(target[i]==angle_pulse(i,stand_angles[i]));
 controller_event(UNI_PLATFORM_OOB_GAMEPAD_SYSTEM_BUTTON,&xbox);assert(motion==HOLD);
 report(0,0,0);report(0,-500,0);report(0,-500,BUTTON_X);
 assert(motion==LIE);report(0,-500,0);assert(motion==LIE);
 report(0,0,0);assert(motion==LIE);
 report(500,0,0);assert(motion==RIGHT && gait_step==-1);
 // When already standing, preparation must start within two motion ticks.
 send("STAND");
 for(uint32_t t=9000;t<=11000;t+=20)tick(t);
 report(0,0,0);report(0,-500,0);
 tick(11020);tick(11040);assert(gait_step==1);
 tick(11300);assert(gait_step==2); // First stride, no multi-second pause.
 send("PAIR");assert(motion==HOLD && erased_keys==1);
 // Dance button toggles once; dance frames finish and return to stand.
 report(0,0,0);report(0,0,BUTTON_Y);assert(motion==DANCE);
 report(0,0,BUTTON_Y);assert(motion==DANCE);
 update_robot_face();assert(displayed_face==FACE_DANCE);
 for(uint32_t t=12000;t<=14500 && dance_step<0;t+=20)tick(t);
 assert(dance_step==0);
 for(int f=0;f<DANCE_CYCLES*2;++f){
  tick(next_frame);
  assert(motion==DANCE && dance_step==f+1);
  for(int i=0;i<8;++i)assert(servos[i].pulse_us==angle_pulse(i,dance_frames[f%2][i]));
 }
 tick(next_frame);assert(motion==STAND);
 update_robot_face();assert(displayed_face==FACE_IDLE);
 report(0,0,0);report(0,0,BUTTON_Y);assert(motion==DANCE);
 report(0,0,0);report(0,0,BUTTON_Y);assert(motion==STAND);
 report(0,0,0);report(0,0,BUTTON_Y);report(0,0,0);report(500,0,0);
 assert(motion==RIGHT);update_robot_face();assert(displayed_face==FACE_WALK);
 controller_event(UNI_PLATFORM_OOB_GAMEPAD_SYSTEM_BUTTON,&xbox);assert(motion==HOLD);
 send("DANCE");assert(motion==DANCE);send("STOP");assert(motion==HOLD);
 // RB toggles only the OLED dab while stationary; movement cancels it.
 report(0,0,0);send("STAND");report(0,0,0);
 report(0,0,BUTTON_SHOULDER_R);assert(dab_active && motion==STAND);
 update_robot_face();assert(displayed_face==FACE_DAB);
 report(0,0,BUTTON_SHOULDER_R);assert(dab_active);
 report(0,0,0);report(0,0,BUTTON_SHOULDER_R);assert(!dab_active);
 report(0,0,0);report(0,0,BUTTON_SHOULDER_R);assert(dab_active);
 report(500,0,0);assert(motion==RIGHT && !dab_active);
 report(500,0,BUTTON_SHOULDER_R);assert(!dab_active);
 controller_event(UNI_PLATFORM_OOB_GAMEPAD_SYSTEM_BUTTON,&xbox);assert(motion==HOLD && !dab_active);
 // A waves a fixed number of times, then returns to stand.
 report(0,0,0);report(0,0,0);report(0,0,BUTTON_A);assert(motion==WAVE);
 report(0,0,BUTTON_A);assert(motion==WAVE);
 update_robot_face();assert(displayed_face==FACE_EXCITED);
 for(uint32_t t=20000;t<=24000 && dance_step<0;t+=20)tick(t);
 assert(dance_step==0);
 for(int f=0;f<WAVE_CYCLES*2;++f){
  tick(next_frame);
  assert(motion==WAVE && dance_step==f+1);
  for(int i=0;i<8;++i){
   int a=wave_frames[f%2][i]>=0?wave_frames[f%2][i]:wave_start_angles[i];
   assert(servos[i].pulse_us==angle_pulse(i,a));
  }
 }
 tick(next_frame);assert(motion==STAND);
 report(0,0,0);report(0,0,BUTTON_A);assert(motion==WAVE);
 report(0,0,0);report(0,0,BUTTON_A);assert(motion==STAND);
 // B toggles splay on edges; stick walks out of it.
 report(0,0,0);report(0,0,BUTTON_B);assert(motion==SPLAY);
 report(0,0,BUTTON_B);assert(motion==SPLAY);
 for(int i=0;i<8;++i)assert(target[i]==angle_pulse(i,splay_angles[i]));
 for(uint32_t t=30000;t<=34000;t+=20)tick(t);
 for(int i=0;i<8;++i)assert(servos[i].pulse_us==angle_pulse(i,splay_angles[i]));
 report(0,0,0);assert(motion==SPLAY);
 report(0,0,BUTTON_B);assert(motion==STAND);
 report(0,0,0);report(0,0,BUTTON_B);report(0,0,0);report(0,-500,0);assert(motion==FORWARD);
 send("WAVE");assert(motion==WAVE);send("SPLAY");assert(motion==SPLAY);
 // ---- Follow the leader ----
 // Wire format round trip; other advertisers are ignored.
 uint8_t adv[LINK_ADV_LEN]; link_packet_t pk={LINK_DANCE,true,250}, got;
 link_encode(adv,&pk);
 assert(link_decode(adv,LINK_ADV_LEN,&got) && got.move==LINK_DANCE && got.dab && got.frame_ms==250);
 adv[7]='X'; assert(!link_decode(adv,LINK_ADV_LEN,&got));
 uint8_t junk[]={0x05,0x09,'p','h','o','n'}; assert(!link_decode(junk,sizeof junk,&got));
 uint8_t cut[]={0x09,0xFF,0xFF}; assert(!link_decode(cut,sizeof cut,&got));
 link_packet_t bogus={LINK_MOVE_COUNT,false,250}; link_encode(adv,&bogus); assert(!link_decode(adv,LINK_ADV_LEN,&got));
 // Classic Bluetooth stays off so the radio keeps listening for the leader.
 xbox_platform.init(0,NULL); assert(!bredr_on);
 // Copy instantly for the wake/follow checks; the delay has its own test below.
 send("DELAY 0"); assert(mimic_delay_ms==0);
 // Asleep: ignores moves other than a slap, and slaps from too far away.
 send("SLEEP"); assert(follow_mode==FOLLOW_ASLEEP && motion==SPLAY);
 update_robot_face(); assert(displayed_face==FACE_SLEEP);
 uint32_t t=50000;
 #define HEAR(m,d,ms,r) do{ link_packet_t q={m,d,ms}; leader_heard(&q,r,t); }while(0)
 HEAR(LINK_FORWARD,false,250,-85); assert(follow_mode==FOLLOW_ASLEEP && motion==SPLAY);
 for(int i=0;i<10;++i){t+=100;HEAR(LINK_SLAP,false,250,-85);}
 assert(follow_mode==FOLLOW_ASLEEP && motion==SPLAY && far_slap_reported);
// ################## BEGIN AI-GENERATED CODE ##################
 assert(overlay_calls==0); // RSSI stays off the OLED.
// ################## END AI-GENERATED CODE ##################
 // Walking closer: the smoothed signal must climb past -60 dBm first.
 t+=100;HEAR(LINK_SLAP,false,250,-45); assert(follow_mode==FOLLOW_ASLEEP && leader_rssi==-75);
 for(int i=0;i<10 && !slapped;++i){t+=100;HEAR(LINK_SLAP,false,250,-45);}
 assert(slapped && follow_mode==FOLLOW_ASLEEP && motion==SPLAY && leader_rssi>=-60);
// ################## BEGIN AI-GENERATED CODE ##################
 assert(overlay_calls==0);
// ################## END AI-GENERATED CODE ##################
 // Felt the slap, but stays asleep while it goes on...
 for(int i=0;i<10;++i){t+=100;HEAR(LINK_SLAP,false,250,-45);fake_ms=t;follow_update();}
 assert(follow_mode==FOLLOW_ASLEEP && motion==SPLAY && !slap_ended);
 // ...and for WAKE_DELAY_MS after it ends, even with the leader nearby.
 t+=100;HEAR(LINK_STAND,false,250,-45); assert(slap_ended && slap_end_ms==t);
 uint32_t ended=t;
 while(t<ended+WAKE_DELAY_MS-100){
  t+=100;HEAR(LINK_STAND,false,250,-45);fake_ms=t;follow_update();
  assert(follow_mode==FOLLOW_ASLEEP && motion==SPLAY);
 }
 update_robot_face(); assert(displayed_face==FACE_SLEEP);
 fake_ms=ended+WAKE_DELAY_MS-1; follow_update(); assert(follow_mode==FOLLOW_ASLEEP);
 fake_ms=ended+WAKE_DELAY_MS; follow_update(); assert(follow_mode==FOLLOW_ON && motion==STAND && !slapped);
 t=fake_ms;
 update_robot_face(); assert(displayed_face==FACE_EXCITED);
 fake_ms=t+WAKE_FACE_MS; update_robot_face(); assert(displayed_face!=FACE_EXCITED);
 // Following: copy every change, at any distance, at the leader's pace.
 // Stays awake as long as the leader keeps broadcasting.
 for(int i=0;i<100;++i){t+=100;HEAR(LINK_STAND,false,250,-50);fake_ms=t;follow_update();}
 assert(follow_mode==FOLLOW_ON && motion==STAND);
 t+=100;HEAR(LINK_STAND,false,250,-50); assert(motion==STAND);
 t+=100;HEAR(LINK_FORWARD,false,400,-50); assert(motion==FORWARD && frame_delay_ms==400);
 t+=100;HEAR(LINK_FORWARD,false,400,-90); assert(motion==FORWARD && follow_mode==FOLLOW_ON);
 t+=100;HEAR(LINK_LEFT,false,400,-90); assert(motion==LEFT);
 t+=100;HEAR(LINK_HOLD,false,400,-90); assert(motion==HOLD);
 t+=100;HEAR(LINK_STAND,true,400,-90); assert(motion==STAND && dab_active);
 t+=100;HEAR(LINK_LIE,false,400,-90); assert(motion==LIE && !dab_active);
 t+=100;HEAR(LINK_DANCE,false,400,-90); assert(motion==DANCE);
 t+=100;HEAR(LINK_SLAP,false,400,-90); assert(motion==SLAP);
 // With a delay, each move is copied that much later, in order.
 send("DELAY 600"); assert(mimic_delay_ms==600);
 send("DELAY 9000"); send("DELAY -1"); assert(mimic_delay_ms==600);
 t+=100;HEAR(LINK_FORWARD,false,400,-90); uint32_t seen=t; assert(motion==SLAP && mimic_count==1);
 t+=200;HEAR(LINK_LEFT,false,400,-90); assert(motion==SLAP && mimic_count==2);
 t+=100;HEAR(LINK_LEFT,false,400,-90); assert(mimic_count==2); // repeats are not new moves
 fake_ms=seen+599; follow_update(); assert(motion==SLAP);
 fake_ms=seen+600; follow_update(); assert(motion==FORWARD && mimic_count==1);
 fake_ms=seen+799; follow_update(); assert(motion==FORWARD);
 fake_ms=seen+800; follow_update(); assert(motion==LEFT && mimic_count==0);
 t=fake_ms; HEAR(LINK_STAND,true,400,-90); fake_ms=t+600; follow_update(); assert(motion==STAND && dab_active);
 t=fake_ms; HEAR(LINK_SLAP,false,400,-90); fake_ms=t+600; follow_update(); assert(motion==SLAP);
 // Queue overflow keeps the oldest moves and the newest one.
 for(int i=0;i<MIMIC_QUEUE+3;++i){t+=10;HEAR(i%2?LINK_LEFT:LINK_RIGHT,false,400,-90);}
 assert(mimic_count==MIMIC_QUEUE);
 fake_ms=t+600; follow_update(); assert(mimic_count==0 && motion==RIGHT); // the newest move (i=10)
 // A move already waiting keeps its time when the delay changes.
 t=fake_ms; HEAR(LINK_FORWARD,false,400,-90); assert(mimic_count==1);
 send("DELAY 0"); fake_ms=t+600; follow_update(); assert(motion==FORWARD);
 t=fake_ms; HEAR(LINK_SLAP,false,400,-90); assert(motion==SLAP); // delay 0: instant
 // A controller connecting or dropping does not interrupt following.
 controller_disconnected(&xbox); assert(motion==SLAP && follow_mode==FOLLOW_ON);
 fake_ms=t; update_robot_face(); assert(displayed_face==FACE_EXCITED); // wave face, not sad
 assert(controller_ready(&xbox)==UNI_ERROR_SUCCESS); assert(motion==SLAP);
 // Leader silent for 7 s: back to sleep, and the face says why.
 fake_ms=t+LEADER_TIMEOUT_MS-1; follow_update(); assert(follow_mode==FOLLOW_ON);
 fake_ms=t+LEADER_TIMEOUT_MS; follow_update(); assert(follow_mode==FOLLOW_ASLEEP && motion==SPLAY);
 assert(LEADER_TIMEOUT_MS==7000u && !strcmp(sleep_reason,"lost the leader's signal for 7 s"));
// ################## BEGIN AI-GENERATED CODE ##################
 assert(overlay_calls==0); // Lost-leader handling keeps the face visible.
// ################## END AI-GENERATED CODE ##################
 // B wakes by hand; while manual, even a close slap is ignored.
 t=fake_ms;
 report(0,0,0);report(0,0,0);report(0,0,BUTTON_B); assert(follow_mode==FOLLOW_OFF && motion==STAND);
 for(int i=0;i<6;++i){t+=100;HEAR(LINK_SLAP,false,250,-40);}
 assert(follow_mode==FOLLOW_OFF && motion==STAND);
 // B again sleeps and waits; a close slap arrives through the HCI handler.
 report(0,0,0);report(0,0,BUTTON_B); assert(follow_mode==FOLLOW_ASLEEP && motion==SPLAY);
 assert(!strcmp(sleep_reason,"B button"));
 pk.move=LINK_SLAP; link_encode(adv,&pk); fake_adv=adv; fake_adv_len=LINK_ADV_LEN; fake_rssi=(uint8_t)(int8_t)-40;
 uint8_t event[1]={GAP_EVENT_ADVERTISING_REPORT};
 fake_ms=t+100; link_packet_handler(HCI_EVENT_PACKET,0,event,1);
 assert(follow_mode==FOLLOW_ASLEEP && slapped && leader_rssi==-40);
 // Slapping again during the wait restarts the countdown.
 t=fake_ms+100; HEAR(LINK_STAND,false,250,-40); uint32_t first_end=t;
 t+=2000; HEAR(LINK_SLAP,false,250,-40); assert(!slap_ended);
 t+=100; HEAR(LINK_STAND,false,250,-40);
 fake_ms=first_end+WAKE_DELAY_MS; follow_update(); assert(follow_mode==FOLLOW_ASLEEP);
 // On waking it joins whatever the leader is already doing.
 t+=100; HEAR(LINK_FORWARD,false,250,-40);
 fake_ms=slap_end_ms+WAKE_DELAY_MS; follow_update(); assert(follow_mode==FOLLOW_ON && motion==FORWARD);
 // The leader leaving before the wake-up cancels it.
 send("SLEEP"); t=fake_ms; HEAR(LINK_SLAP,false,250,-40); HEAR(LINK_STAND,false,250,-40);
 assert(slapped); fake_ms=t+LEADER_TIMEOUT_MS; follow_update();
 assert(follow_mode==FOLLOW_ASLEEP && !slapped);
 // Close slap again, then wake to test manual takeover below.
 t=fake_ms; HEAR(LINK_SLAP,false,250,-40); HEAR(LINK_STAND,false,250,-40);
 t+=WAKE_DELAY_MS-1; HEAR(LINK_STAND,false,250,-40); fake_ms=t+1; follow_update();
 assert(follow_mode==FOLLOW_ON);
 // The stick takes over.
 report(0,0,0);report(0,-500,0); assert(follow_mode==FOLLOW_OFF && motion==FORWARD);
 // Serial: near threshold, follow without a slap, manual takeover.
 send("NEAR -30"); assert(wake_rssi==-30); send("NEAR 5"); assert(wake_rssi==-30);
 send("NEAR -60"); assert(wake_rssi==-60);
 send("FOLLOW"); assert(follow_mode==FOLLOW_ON && motion==STAND);
 send("DELAY 500"); t=fake_ms; HEAR(LINK_DANCE,false,250,-40); assert(mimic_count==1 && motion==STAND);
 send("STATUS");
 send("LIE"); assert(follow_mode==FOLLOW_OFF && motion==LIE && mimic_count==0);
 fake_ms=t+1000; follow_update(); assert(motion==LIE);
// ################## BEGIN AI-GENERATED CODE ##################
 // All four sequences complete with interpolation and exactly the leader's timings.
 const char *commands[]={"SCISSOR","DRAGWALK","SNOWANGEL","CRABRAVE"};
 const link_move_t wire_moves[]={LINK_SCISSOR,LINK_DRAGWALK,LINK_SNOWANGEL,LINK_CRABRAVE};
 assert(LINK_HOLD==0 && LINK_SLAP==8 && LINK_SCISSOR==9); // Stable wire IDs.
 for(int m=0;m<4;++m){
  send(commands[m]);assert(motion==(motion_t)(SCISSOR+m) && follow_mode==FOLLOW_OFF);
// ################## BEGIN AI-GENERATED CODE ##################
  // The initial targets must be the requested pose, never the old dance pose.
  for(int i=0;i<8;++i)
   assert(target[i]==angle_pulse(i,custom_sequences[m].entry[i]));
// ################## END AI-GENERATED CODE ##################
  for(int k=0;k<180 && custom_step<0;++k)tick(fake_ms+20);
  assert(custom_step==0);
  const pose_sequence_t *seq=&custom_sequences[m];uint32_t began=fake_ms;
// ################## BEGIN AI-GENERATED CODE ##################
  update_robot_face();assert(displayed_face==((m==0||m==3)?FACE_SATISFIED:FACE_DROOLING));
// ################## END AI-GENERATED CODE ##################
  for(uint f=0;f<seq->frame_count*seq->cycles;++f){
   const pose_frame_t *pose=&seq->frames[f%seq->frame_count];
   uint32_t started=custom_started;uint from[8];memcpy(from,custom_from,sizeof(from));
   uint32_t half=pose->duration_ms/2;tick(started+half);
   for(int i=0;i<8;++i){
    int delta=(int)angle_pulse(i,pose->angles[i])-(int)from[i];
    assert(servos[i].pulse_us==(uint)((int)from[i]+(int)((int64_t)delta*half/pose->duration_ms)));
    assert(servos[i].pulse_us>=servos[i].min_us && servos[i].pulse_us<=servos[i].max_us);
   }
   tick(started+pose->duration_ms);
   for(int i=0;i<8;++i)assert(servos[i].pulse_us==angle_pulse(i,pose->angles[i]));
  }
  assert(motion==STAND);
  if(m==3)assert(fake_ms-began==4160);
// ################## BEGIN AI-GENERATED CODE ##################
  for(int i=0;i<8;++i)assert(target[i]==angle_pulse(i,stand_angles[i]));
  for(int k=0;k<100;++k)tick(fake_ms+20);
  for(int i=0;i<8;++i)assert(servos[i].pulse_us==angle_pulse(i,stand_angles[i]));
// ################## END AI-GENERATED CODE ##################
  send(commands[m]);tick(fake_ms+20);send("STOP");
  uint held[8];for(int i=0;i<8;++i)held[i]=servos[i].pulse_us;
  tick(fake_ms+500);for(int i=0;i<8;++i)assert(servos[i].pulse_us==held[i]);
  // New commands pass through the real BLE packet decoder and delay queue.
  send("FOLLOW");send("DELAY 500");
  t=fake_ms;HEAR(LINK_STAND,false,250,-40);fake_ms=t+500;follow_update();
  t=fake_ms;pk=(link_packet_t){wire_moves[m],false,250};link_encode(adv,&pk);
  assert(link_decode(adv,LINK_ADV_LEN,&got) && got.move==wire_moves[m]);
  fake_adv=adv;fake_adv_len=LINK_ADV_LEN;fake_rssi=(uint8_t)(int8_t)-40;
  uint8_t evt[1]={GAP_EVENT_ADVERTISING_REPORT};
  link_packet_handler(HCI_EVENT_PACKET,0,evt,1);
  assert(mimic_count==1 && motion==STAND);
  fake_ms=t+499;follow_update();assert(motion==STAND);
  fake_ms=t+500;follow_update();assert(motion==(motion_t)(SCISSOR+m));
// ################## BEGIN AI-GENERATED CODE ##################
  for(int i=0;i<8;++i)
   assert(target[i]==angle_pulse(i,custom_sequences[m].entry[i]));
// ################## END AI-GENERATED CODE ##################
  t=fake_ms;HEAR(wire_moves[m],false,250,-40);assert(!mimic_count); // No restart.
  t+=20;HEAR(LINK_HOLD,false,250,-40);fake_ms=t+500;follow_update();assert(motion==HOLD);
 }
 // A remains wave, B remains sleep/wake; new D-pad controls only take over on press.
 send("STAND");report(0,0,0);pad(DPAD_UP);assert(motion==SCISSOR && follow_mode==FOLLOW_OFF);
 tick(fake_ms+20);int step=custom_step;
 pad(DPAD_UP);assert(custom_step==step);
 pad(0);pad(DPAD_UP);assert(motion==STAND);
 pad(0);pad(DPAD_LEFT);assert(motion==DRAGWALK);
 pad(0);pad(DPAD_RIGHT);assert(motion==SNOWANGEL);
 pad(0);pad(DPAD_DOWN);assert(motion==CRABRAVE);
 pad(0);report(500,0,0);assert(motion==RIGHT);
 report(0,0,0);report(0,0,BUTTON_SHOULDER_L);assert(motion==SLAP);
 report(0,0,0);report(0,0,BUTTON_SHOULDER_L);assert(motion==STAND);
 send("SLAP");for(int k=0;k<180 && dance_step<0;++k)tick(fake_ms+20);
 for(int f=0;f<SLAP_CYCLES*2;++f){tick(next_frame);assert(motion==SLAP);}
 tick(next_frame);assert(motion==STAND);
 send("CRABRAVE");controller_event(UNI_PLATFORM_OOB_GAMEPAD_SYSTEM_BUTTON,&xbox);
 tick(fake_ms+300);assert(motion==HOLD);
 send("CRABRAVE");send("OFF");tick(fake_ms+300);
 for(int i=0;i<8;++i)assert(!servos[i].pulse_us && !pending_pulse[i]);
 send("CRABRAVE");controller_disconnected(&xbox);tick(fake_ms+300);assert(motion==HOLD);
 assert(overlay_calls==0);
// ################## BEGIN AI-GENERATED CODE ##################
 // Every wire command must select its own initial stance, even from a dance.
 static const int flat[8]={90,90,90,90,90,90,90,90};
 struct {link_move_t wire; motion_t mode; const int *entry;} poses[]={
  {LINK_STAND,STAND,stand_angles},{LINK_LIE,LIE,flat},
  {LINK_DANCE,DANCE,dance_start_angles},{LINK_SLAP,SLAP,slap_start_angles},
  {LINK_FORWARD,FORWARD,stand_angles},{LINK_BACKWARD,BACKWARD,stand_angles},
  {LINK_LEFT,LEFT,stand_angles},{LINK_RIGHT,RIGHT,stand_angles},
  {LINK_SCISSOR,SCISSOR,scissor_entry},{LINK_DRAGWALK,DRAGWALK,drag_entry},
  {LINK_SNOWANGEL,SNOWANGEL,snow_entry},{LINK_CRABRAVE,CRABRAVE,stand_angles}};
 for(unsigned m=0;m<sizeof(poses)/sizeof(poses[0]);++m){
  start_motion(poses[m].mode==DANCE ? LIE : DANCE);
  mimic(poses[m].wire);assert(motion==poses[m].mode);
  for(int i=0;i<8;++i)assert(target[i]==angle_pulse(i,poses[m].entry[i]));
 }
 start_motion(WAVE);for(int i=0;i<8;++i)assert(target[i]==angle_pulse(i,wave_start_angles[i]));
 start_motion(SPLAY);for(int i=0;i<8;++i)assert(target[i]==angle_pulse(i,splay_angles[i]));
 stop_motion();
 puts("PASS: all 12 leader-command entry stances plus follower wave/splay, and full custom return-to-stand");
// ################## END AI-GENERATED CODE ##################
// ################## BEGIN AI-GENERATED CODE ##################
 send("FOLLOW");send("DELAY 500");t=fake_ms;
 HEAR(LINK_STAND,false,250,-40);fake_ms=t+500;follow_update();
 t=fake_ms;HEAR(LINK_CRABRAVE,false,250,-40);assert(mimic_count==1);
 t+=10;HEAR(LINK_SLEEP,false,250,-40);
 assert(follow_mode==FOLLOW_ASLEEP && motion==SPLAY && !mimic_count && !slapped);
 uint32_t sleep_deadline=next_frame;
 t+=100;HEAR(LINK_SLEEP,false,250,-40);assert(next_frame==sleep_deadline);
 fake_ms=t+600;follow_update();assert(motion==SPLAY);
 update_robot_face();assert(displayed_face==FACE_SLEEP && overlay_calls==0);
 // Sleep cancels a pending slap wake-up too.
 t=fake_ms;HEAR(LINK_SLAP,false,250,-40);assert(slapped);
 t+=10;HEAR(LINK_SLEEP,false,250,-40);assert(!slapped && follow_mode==FOLLOW_ASLEEP);
 t+=100;HEAR(LINK_SLAP,false,250,-40);assert(slapped);
 t+=100;HEAR(LINK_STAND,false,250,-40);assert(slap_ended);
 fake_ms=t+WAKE_DELAY_MS;follow_update();assert(follow_mode==FOLLOW_ON);
 send("STAND");t=fake_ms;HEAR(LINK_SLEEP,false,250,-40);
 assert(follow_mode==FOLLOW_OFF && motion==STAND); // Preserve local manual priority.
 puts("PASS: remote sleep clears queue/wake countdown, shows sleep face and wakes by slap");
// ################## END AI-GENERATED CODE ##################
// ################## BEGIN AI-GENERATED CODE ##################
 struct {motion_t move;face_t face;} face_cases[]={
  {SCISSOR,FACE_SATISFIED},{CRABRAVE,FACE_SATISFIED},
  {SNOWANGEL,FACE_DROOLING},{DRAGWALK,FACE_DROOLING},
  {LIE,FACE_SAD},{DANCE,FACE_DANCE},{FORWARD,FACE_WALK},{SLAP,FACE_EXCITED}};
 follow_mode=FOLLOW_OFF;wake_face_until=0;
 for(unsigned f=0;f<sizeof(face_cases)/sizeof(face_cases[0]);++f){
  start_motion(face_cases[f].move);update_robot_face();assert(displayed_face==face_cases[f].face);
 }
 follow_mode=FOLLOW_ASLEEP;start_motion(SPLAY);update_robot_face();assert(displayed_face==FACE_SLEEP);
 puts("PASS: satisfied/drooling/sad pose mappings and separate actual sleep expression");
// ################## END AI-GENERATED CODE ##################
 puts("PASS: follower custom motion parity, interpolation, cycles, BLE decode, delayed copying, cancellation, controls and no OLED debug");
// ################## END AI-GENERATED CODE ##################
 puts("PASS: follower sleep, slap-to-wake by signal strength after a delay, delayed mimicking, leader timeout, manual takeover");
 puts("PASS: staggered activation and cancellation, joystick mapping, neutral arming, gait phases, steering, center-to-stand, X toggle, A wave, B splay, wake-and-walk, stop, disconnect, serial override and pairing");
}
"""
# ################## END AI-GENERATED CODE ##################
# ################## BEGIN AI-GENERATED CODE ##################
with tempfile.TemporaryDirectory(prefix="sesame-controller-tests-") as directory:
    root = Path(directory)
    (root / "oled_face.h").write_text((SOURCE.parent / "oled_face.h").read_text())
    (root / "sesame_link.h").write_text((SOURCE.parent / "sesame_link.h").read_text())
    (root / "stubs.h").write_text(STUBS)
    for name in ["pico/stdlib.h", "pico/cyw43_arch.h", "hardware/clocks.h",
                 "hardware/pwm.h", "btstack.h", "uni.h"]:
        header = root / name
        header.parent.mkdir(parents=True, exist_ok=True)
        header.write_text('#include "stubs.h"\n')
    (root / "sesame_under_test.c").write_text(SOURCE.read_text())
    (root / "test.c").write_text(TEST)
    subprocess.run([os.environ.get("CC", "cc"), "-std=c11", "-Wall", "-Wextra", "-Werror", "-I", str(root),
                    str(root / "test.c"), "-o", str(root / "test")], check=True)
    subprocess.run([str(root / "test")], check=True)
# ################## END AI-GENERATED CODE ##################
