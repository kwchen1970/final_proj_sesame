"""Host tests for the real sesame.c callbacks; no Pico/controller required.
Run: python3 week3/tests/test_controller.py
Only the hardware/Bluetooth boundary is stubbed; control and gait code is real.
"""
from pathlib import Path
import os
import subprocess
import tempfile

SOURCE = Path(__file__).resolve().parents[1] / "sesame.c"
STUBS = r"""
#pragma once
#include <stdbool.h>
#include <stdint.h>
#include <stddef.h>
typedef unsigned int uint;
static uint32_t fake_ms;
static unsigned scans, erased_keys;
#include "oled_face.h"
static face_t displayed_face;
void oled_face_init(void) {}
void oled_face_set(face_t f) { displayed_face=f; }
void oled_face_update(void) {}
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
enum { CONTROLLER_TYPE_XBoxOneController=32, CONTROLLER_TYPE_PS5Controller=45, UNI_CONTROLLER_CLASS_GAMEPAD=1,
       UNI_HID_DEVICE_TYPE_GAMEPAD=1, BUTTON_A=1, BUTTON_B=2, BUTTON_X=4, BUTTON_Y=8, BUTTON_SHOULDER_L=16, BUTTON_THUMB_R=512, BUTTON_SHOULDER_R=128 };
typedef enum { UNI_ERROR_SUCCESS, UNI_ERROR_INVALID_CONTROLLER } uni_error_t;
typedef enum { UNI_PLATFORM_OOB_GAMEPAD_SYSTEM_BUTTON, UNI_PLATFORM_OOB_BLUETOOTH_ENABLED } uni_platform_oob_event_t;
typedef struct { int controller_type; bool virtual_device; } uni_hid_device_t;
// ################## BEGIN AI-GENERATED CODE ##################
enum { DPAD_UP=1, DPAD_DOWN=2, DPAD_RIGHT=4, DPAD_LEFT=8 };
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
static bool scanning;
static void uni_bt_start_scanning_and_autoconnect_unsafe(void) { ++scans; scanning=true; }
static void uni_bt_stop_scanning_unsafe(void) { scanning=false; }
static void uni_bt_del_keys_unsafe(void) { ++erased_keys; }
static void uni_hid_device_disconnect(uni_hid_device_t *d) { (void)d; }
static void uni_platform_set_custom(struct uni_platform *p) { (void)p; }
static void uni_init(int c, const char **v) { (void)c; (void)v; }
typedef uint8_t bd_addr_t[6];
static bool bp32_service = true, advertising;
static uint8_t adv_type_set; static uint16_t adv_interval;
static const uint8_t *adv_data; static uint8_t adv_len; static unsigned adv_updates;
static bool uni_bt_service_is_enabled(void) { return bp32_service; }
static void uni_bt_service_set_enabled(bool e) { bp32_service = e; }
static void gap_advertisements_set_params(uint16_t mn, uint16_t mx, uint8_t type, uint8_t own,
    bd_addr_t peer, uint8_t channels, uint8_t filter) {
 (void)mx; (void)own; (void)peer; (void)channels; (void)filter; adv_interval=mn; adv_type_set=type; }
static void gap_advertisements_set_data(uint8_t len, uint8_t *data) { adv_len=len; adv_data=data; ++adv_updates; }
static void gap_advertisements_enable(int e) { advertising = e; }
"""
TEST = r"""
#include <assert.h>
#define main sesame_firmware_main
#include "sesame_under_test.c"
#undef main
static uni_hid_device_t primary = {.controller_type=CONTROLLER_TYPE_PS5Controller};
static uni_hid_device_t other = {.controller_type=1};
static void report(int x, int y, unsigned buttons) {
 uni_controller_t ctl = {.klass=UNI_CONTROLLER_CLASS_GAMEPAD,
                         .gamepad={.axis_x=x, .axis_y=y, .buttons=buttons}};
 controller_data(&primary, &ctl);
}
// ################## BEGIN AI-GENERATED CODE ##################
static void pad(uint8_t bits) {
 uni_controller_t ctl={.klass=UNI_CONTROLLER_CLASS_GAMEPAD,.gamepad={.dpad=bits}};
 controller_data(&primary,&ctl);
}
// ################## END AI-GENERATED CODE ##################
static void send(const char *s) { char b[80]; strcpy(b,s); command(b); }
static void tick(uint32_t t) { fake_ms=t; motion_update(); servo_startup_update(); }
int main(int argc, char **argv) {
 if(argc>1) primary.controller_type=atoi(argv[1]);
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
 assert(gamepad_platform.init && gamepad_platform.on_device_connected && gamepad_platform.on_oob_event);
 assert(joystick_motion(0,0)==HOLD);
 assert(joystick_motion(100,-100)==HOLD);
 assert(joystick_motion(0,-512)==FORWARD);
 assert(joystick_motion(0,511)==BACKWARD);
 assert(joystick_motion(-512,0)==LEFT);
 assert(joystick_motion(511,0)==RIGHT);
 assert(joystick_motion(200,-400)==FORWARD);
 assert(joystick_motion(-400,200)==LEFT);
 bluetooth_ready(); assert(scans==1 && erased_keys==0);
 uni_hid_device_t virtual_sony={.controller_type=CONTROLLER_TYPE_PS5Controller,.virtual_device=true};
 assert(controller_ready(&virtual_sony)==UNI_ERROR_INVALID_CONTROLLER);
 assert(controller_ready(&other)==UNI_ERROR_INVALID_CONTROLLER);
 assert(scanning);
 assert(controller_ready(&primary)==UNI_ERROR_SUCCESS);
 assert(!scanning); // Connected: stop searching so the broadcast gets radio time.
 for(int i=0;i<8;++i) assert(servos[i].pulse_us==0); // Pairing doesn't energize joints.
 uni_hid_device_t second_sony={.controller_type=CONTROLLER_TYPE_PS5Controller};
 assert(controller_ready(&second_sony)==UNI_ERROR_INVALID_CONTROLLER);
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
 // Circle and PS stop; both require neutral before resuming.
 report(0,0,0);report(0,-500,0);report(0,-500,BUTTON_B);assert(motion==HOLD);
 report(0,-500,0);assert(motion==HOLD);
 report(0,0,0);report(0,-500,0);assert(motion==FORWARD);
 controller_event(UNI_PLATFORM_OOB_GAMEPAD_SYSTEM_BUTTON,&primary);assert(motion==HOLD);
 report(0,0,0);report(0,-500,0);
 controller_disconnected(&other);assert(motion==FORWARD);
 controller_disconnected(&primary);assert(motion==HOLD && !controller);
 tick(8000); assert(!controller_armed);
 assert(controller_ready(&primary)==UNI_ERROR_SUCCESS);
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
 report(0,-500,BUTTON_B);assert(motion==HOLD);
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
 report(0,0,BUTTON_B);assert(motion==HOLD);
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
 report(0,0,BUTTON_B);assert(motion==HOLD && !dab_active);
 // Swap to the other supported controller without clearing pairing keys.
 controller_disconnected(&primary);assert(motion==HOLD && !controller);
 uni_hid_device_t alternate={.controller_type=primary.controller_type==CONTROLLER_TYPE_PS5Controller ?
     CONTROLLER_TYPE_XBoxOneController : CONTROLLER_TYPE_PS5Controller};
 unsigned erased_before=erased_keys;
 assert(controller_ready(&alternate)==UNI_ERROR_SUCCESS);
 uni_controller_t input={.klass=UNI_CONTROLLER_CLASS_GAMEPAD,.gamepad={.axis_y=-500}};
 controller_data(&alternate,&input);assert(motion==HOLD); // Require neutral on swap.
 input.gamepad.axis_y=0;controller_data(&alternate,&input);
 input.gamepad.axis_y=-500;controller_data(&alternate,&input);assert(motion==FORWARD);
 controller_data(&primary,&input);assert(controller==&alternate);
 input.gamepad.buttons=BUTTON_B;controller_data(&alternate,&input);assert(motion==HOLD);
 assert(erased_keys==erased_before);
 controller_disconnected(&alternate);assert(!controller && motion==HOLD);
 // ---- Slap and broadcast to the follower ----
 link_packet_t heard;
 assert(advertising && !bp32_service && adv_type_set==0x03 && adv_interval==0x00A0);
 assert(link_decode(adv_data,adv_len,&heard) && heard.move==LINK_HOLD);
 link_broadcast_update(); unsigned updates=adv_updates;
 link_broadcast_update(); assert(adv_updates==updates); // no change, no radio work
 assert(controller_ready(&primary)==UNI_ERROR_SUCCESS);
 report(0,0,0);report(0,0,BUTTON_SHOULDER_L);assert(motion==SLAP);
 link_broadcast_update();assert(link_decode(adv_data,adv_len,&heard) && heard.move==LINK_SLAP);
 update_robot_face();assert(displayed_face==FACE_EXCITED);
 for(int i=0;i<8;++i)assert(target[i]==angle_pulse(i,slap_start_angles[i]));
 for(uint32_t t=40000;t<=46000 && dance_step<0;t+=20)tick(t);
 assert(dance_step==0);
 for(int f=0;f<SLAP_CYCLES*2;++f){
  tick(next_frame);
  assert(motion==SLAP && dance_step==f+1);
  for(int i=0;i<8;++i){
   int a=slap_frames[f%2][i]>=0?slap_frames[f%2][i]:slap_start_angles[i];
   assert(servos[i].pulse_us==angle_pulse(i,a));
  }
 }
 tick(next_frame);assert(motion==STAND);
 link_broadcast_update();assert(link_decode(adv_data,adv_len,&heard) && heard.move==LINK_STAND);
 // LB again mid-slap cancels back to stand; serial works too.
 report(0,0,0);report(0,0,BUTTON_SHOULDER_L);assert(motion==SLAP);
 report(0,0,0);report(0,0,BUTTON_SHOULDER_L);assert(motion==STAND);
 send("SLAP");assert(motion==SLAP);send("FORWARD");assert(motion==FORWARD);
 send("FRAME 400");link_broadcast_update();
 assert(link_decode(adv_data,adv_len,&heard) && heard.move==LINK_FORWARD && heard.frame_ms==400);
 send("STAND");report(0,0,0);report(0,0,BUTTON_SHOULDER_R);link_broadcast_update();
 assert(link_decode(adv_data,adv_len,&heard) && heard.move==LINK_STAND && heard.dab);
 send("STOP");link_broadcast_update();assert(link_decode(adv_data,adv_len,&heard) && heard.move==LINK_HOLD);
// ################## BEGIN AI-GENERATED CODE ##################
 // Exercise every custom phase and its interpolation, not just its tables.
 const char *custom_commands[]={"SCISSOR","DRAGWALK","SNOWANGEL"};
 assert(scissor_frames[0].angles[1]==90 && scissor_frames[1].angles[1]==10);
 assert(scissor_frames[0].angles[3]==90 && scissor_frames[1].angles[3]==170);
 assert(drag_frames[1].angles[1]==20 && drag_frames[4].angles[1]==70);
 for(int m=0;m<3;++m){
  send(custom_commands[m]);assert(motion==(motion_t)(SCISSOR+m));
  for(int t=0;t<180 && custom_step<0;++t)tick(fake_ms+20);
  assert(custom_step==0);
  const pose_sequence_t *seq=&custom_sequences[m];
  for(uint i=0;i<8;++i)assert(servos[i].pulse_us==angle_pulse(i,seq->entry[i]));
  update_robot_face();assert(displayed_face==(m==0 ? FACE_SATISFIED : FACE_DROOLING));
  link_broadcast_update();assert(link_decode(adv_data,adv_len,&heard) && heard.move==(link_move_t)(LINK_SCISSOR+m));
  for(uint f=0;f<seq->frame_count*seq->cycles;++f){
   const pose_frame_t *pose=&seq->frames[f%seq->frame_count];
   uint32_t began=custom_started;uint initial[8];memcpy(initial,custom_from,sizeof(initial));
   uint32_t half=pose->duration_ms/2;tick(began+half);
   for(int i=0;i<8;++i){
    int delta=(int)angle_pulse(i,pose->angles[i])-(int)initial[i];
    uint expected=(uint)((int)initial[i]+(int)((int64_t)delta*half/pose->duration_ms));
    assert(servos[i].pulse_us==expected);
    if(m==0 && (i==4||i==7))assert(expected==1500); // Swapped scissor pair stays flat.
    if(m==0 && i==5)assert(expected==angle_pulse(5,180));
    if(m==0 && i==6)assert(expected==angle_pulse(6,0));
    if(m==1 && (i==5||i==6))assert(expected==1500); // Drag rear legs stay flat.
    if(m==2 && i>=4)assert(expected==1500); // All snow-angel legs flat.
   }
   tick(began+pose->duration_ms);
   for(int i=0;i<8;++i)assert(servos[i].pulse_us==angle_pulse(i,pose->angles[i]));
   if(f+1<seq->frame_count*seq->cycles)assert(custom_step==(int)f+1);
  }
  assert(motion==STAND); // Exactly five cycles, then return to stand.
  send(custom_commands[m]);
  for(int t=0;t<180 && custom_step<0;++t)tick(fake_ms+20);
  assert(custom_step==0);tick(custom_started+80);
  send("STOP");uint frozen[8];
  for(int i=0;i<8;++i)frozen[i]=servos[i].pulse_us;
  tick(fake_ms+600);
  for(int i=0;i<8;++i)assert(servos[i].pulse_us==frozen[i] && !pending_pulse[i]);
 }
 // Button edges, same-direction cancellation, and joystick override.
 report(0,0,0);pad(DPAD_UP);assert(motion==SCISSOR);
 tick(fake_ms+20);int saved_step=custom_step;uint32_t saved_start=custom_started;
 pad(DPAD_UP);assert(custom_step==saved_step && custom_started==saved_start);
 pad(0);pad(DPAD_UP);assert(motion==STAND);
 pad(0);pad(DPAD_LEFT);assert(motion==DRAGWALK);
 pad(0);report(500,0,0);assert(motion==RIGHT);
 report(0,0,0);pad(DPAD_RIGHT);assert(motion==SNOWANGEL);
 report(0,0,BUTTON_B);assert(motion==HOLD);
 report(0,0,0);pad(DPAD_LEFT);send("OFF");tick(fake_ms+500);
 for(int i=0;i<8;++i)assert(!servos[i].pulse_us && !pending_pulse[i]);
 report(0,0,0);pad(DPAD_RIGHT);controller_disconnected(&primary);tick(fake_ms+500);
 assert(motion==HOLD);
// ################## BEGIN AI-GENERATED CODE ##################
 // Check mirroring and the 4.16-second dance against independent expectations.
 const int expected_crab[4][8]={
  {135,45,45,135,5,175,70,110}, {135,45,45,135,5,175,5,175},
  {135,45,45,135,70,110,5,175}, {135,45,45,135,5,175,5,175}};
 for(int f=0;f<4;++f)for(int i=0;i<8;++i){
  assert(crab_rave_frames[f].angles[i]==expected_crab[f][i]);
  assert(crab_rave_frames[f].angles[i]>=0 && crab_rave_frames[f].angles[i]<=180);
 }
 assert(crab_rave_frames[0].angles[4]==crab_rave_frames[2].angles[6]);
 assert(crab_rave_frames[0].angles[5]==crab_rave_frames[2].angles[7]);
 assert(controller_ready(&primary)==UNI_ERROR_SUCCESS);
 send("STAND");for(int t=0;t<180;++t)tick(fake_ms+20);
 send("CRABRAVE");assert(motion==CRABRAVE);
 tick(fake_ms+20);assert(custom_step==0);
 uint32_t dance_began=custom_started;
 for(uint f=0;f<CRAB_CYCLES*4;++f){
  const pose_frame_t *pose=&crab_rave_frames[f%4];
  uint32_t began=custom_started;uint initial[8];memcpy(initial,custom_from,sizeof(initial));
  uint32_t half=pose->duration_ms/2;tick(began+half);
  assert(motion==CRABRAVE && custom_step==(int)f);
  for(int i=0;i<8;++i){
   int delta=(int)angle_pulse(i,pose->angles[i])-(int)initial[i];
   assert(servos[i].pulse_us==(uint)((int)initial[i]+(int)((int64_t)delta*half/pose->duration_ms)));
   if(i<4)assert(servos[i].pulse_us==angle_pulse(i,stand_angles[i]));
   assert(servos[i].pulse_us>=servos[i].min_us && servos[i].pulse_us<=servos[i].max_us);
  }
  tick(began+pose->duration_ms);
  for(int i=0;i<8;++i)assert(servos[i].pulse_us==angle_pulse(i,pose->angles[i]));
 }
 assert(fake_ms-dance_began==4160u && motion==STAND);
 for(int t=0;t<20;++t)tick(fake_ms+20);
 for(int i=0;i<8;++i)assert(servos[i].pulse_us==angle_pulse(i,stand_angles[i]));
 // Interrupt each distinct phase in flight; no stale frame may resume afterward.
 for(int f=0;f<4;++f){
  send("CRABRAVE");for(int t=0;t<180 && custom_step<0;++t)tick(fake_ms+20);
  for(int prior=0;prior<f;++prior)tick(custom_started+crab_rave_frames[prior].duration_ms);
  tick(custom_started+40);
  if(f%2)report(0,0,BUTTON_B);else send("STOP");
  assert(motion==HOLD);uint frozen[8];for(int i=0;i<8;++i)frozen[i]=servos[i].pulse_us;
  tick(fake_ms+600);for(int i=0;i<8;++i)assert(servos[i].pulse_us==frozen[i]);
 }
 report(0,0,0);pad(DPAD_DOWN);assert(motion==CRABRAVE);
 tick(fake_ms+20);saved_step=custom_step;saved_start=custom_started;
 pad(DPAD_DOWN);assert(custom_step==saved_step && custom_started==saved_start);
 pad(0);pad(DPAD_DOWN);assert(motion==STAND);
 pad(0);pad(DPAD_DOWN);assert(motion==CRABRAVE);
 link_broadcast_update();assert(link_decode(adv_data,adv_len,&heard) && heard.move==LINK_CRABRAVE);
 update_robot_face();assert(displayed_face==FACE_SATISFIED);
 pad(0);report(500,0,0);assert(motion==RIGHT);
 send("CRABRAVE");send("FORWARD");assert(motion==FORWARD);
 send("CRABRAVE");send("OFF");tick(fake_ms+300);
 for(int i=0;i<8;++i)assert(!servos[i].pulse_us && !pending_pulse[i]);
 report(0,0,0);pad(DPAD_DOWN);controller_disconnected(&primary);tick(fake_ms+300);
 assert(motion==HOLD);
 puts("PASS: Crab Rave mirrors, fixed hips, calibrated pulse bounds, interpolation, 8 cycles / 4160 ms, stand, D-pad and interruption");
// ################## END AI-GENERATED CODE ##################
// ################## BEGIN AI-GENERATED CODE ##################
 assert(controller_ready(&primary)==UNI_ERROR_SUCCESS);
 report(0,0,0);report(0,-500,0);assert(motion==FORWARD);
 report(0,-500,BUTTON_THUMB_R);assert(motion==FORWARD && follower_sleep_requested);
 link_broadcast_update();assert(link_decode(adv_data,adv_len,&heard) && heard.move==LINK_SLEEP);
 report(0,-500,BUTTON_THUMB_R);assert(follower_sleep_requested);
 report(500,0,0);assert(motion==RIGHT && link_move()==LINK_SLEEP);
 report(0,0,0);report(0,0,BUTTON_SHOULDER_L);
 assert(motion==SLAP && !follower_sleep_requested && link_move()==LINK_SLAP);
 report(0,0,0);report(0,0,BUTTON_THUMB_R);assert(follower_sleep_requested);
 report(0,0,BUTTON_B);assert(motion==HOLD && follower_sleep_requested);
 puts("PASS: right-stick sleep latch, leader keeps moving, repeated press and slap-to-wake");
// ################## END AI-GENERATED CODE ##################
// ################## BEGIN AI-GENERATED CODE ##################
 struct {motion_t move;face_t face;} face_cases[]={
  {SCISSOR,FACE_SATISFIED},{CRABRAVE,FACE_SATISFIED},
  {SNOWANGEL,FACE_DROOLING},{DRAGWALK,FACE_DROOLING},
  {LIE,FACE_SAD},{DANCE,FACE_DANCE},{FORWARD,FACE_WALK},{SLAP,FACE_EXCITED}};
 for(unsigned f=0;f<sizeof(face_cases)/sizeof(face_cases[0]);++f){
  start_motion(face_cases[f].move);update_robot_face();assert(displayed_face==face_cases[f].face);
 }
 puts("PASS: satisfied/drooling/sad pose mappings and separate actual sleep expression");
// ################## END AI-GENERATED CODE ##################
 puts("PASS: all custom endpoints, flat-leg invariants, interpolation, five cycles, D-pad, stop/off/disconnect and link compatibility");
// ################## END AI-GENERATED CODE ##################
 puts("PASS: LB slap, move broadcast to follower");
 puts("PASS: staggered activation and cancellation, joystick mapping, neutral arming, gait phases, steering, center-to-stand, Square toggle, Triangle dance, R1 dab, wake-and-walk, stop, disconnect, serial override and pairing");
}
"""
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
    for controller_type in (45, 32):
        subprocess.run([str(root / "test"), str(controller_type)], check=True)
