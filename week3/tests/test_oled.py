from pathlib import Path
import subprocess,tempfile
source=Path(__file__).resolve().parents[1] / 'oled_face.c'
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'pico').mkdir();(p/'hardware').mkdir()
 (p/'pico/stdlib.h').write_text('''#pragma once
#include <stdint.h>
#include <stdbool.h>
#include <stddef.h>
static uint32_t now;
#define GPIO_FUNC_I2C 1
static uint32_t get_absolute_time(void){return now;}
static uint32_t to_ms_since_boot(uint32_t t){return t;}
static void gpio_set_function(int p,int f){(void)p;(void)f;}
static void gpio_pull_up(int p){(void)p;}
static void sleep_ms(int ms){(void)ms;}
''')
 (p/'hardware/i2c.h').write_text('''#pragma once
#include "pico/stdlib.h"
#define i2c1 1
static unsigned writes;
static int i2c_init(int p,int h){(void)p;return h;}
static int i2c_write_timeout_us(int p,int a,const uint8_t*b,size_t n,bool s,int t){(void)p;(void)a;(void)b;(void)s;(void)t;++writes;return (int)n;}
''')
 test='''#include <assert.h>
#include <stdio.h>
#include "SOURCE"
static void frame(uint32_t t){now=t;for(int i=0;i<8;++i)oled_face_update();}
int main(void){
 oled_face_init();oled_face_set(FACE_IDLE);frame(0);
 uint8_t opened[1024];memcpy(opened,buffer,1024);
 frame(2320);assert(eye_height==1 && memcmp(opened,buffer,1024));
 frame(2600);assert(eye_height==15);
 frame(3800);assert(look_x==3 && mouth_open);
 oled_face_set(FACE_IDLE);assert(animation_started==0);
 frame(7520);assert(eye_height==1);
 frame(8000);assert(eye_height==1); // second blink in alternate cycle
 oled_face_set(FACE_WALK);frame(8160);assert(face_bob==-2);
 oled_face_set(FACE_SLEEP);frame(9000);assert(eye_height==15);
 oled_face_set(FACE_DANCE);frame(9200);assert(dance_offset==-4);
 uint8_t dance[1024];memcpy(dance,buffer,1024);
 frame(9400);assert(dance_offset==4 && memcmp(dance,buffer,1024));
 frame(11320);assert(eye_height==1); // Dance blink is rendered as closed eyes.
 oled_face_set(FACE_DANCE);assert(animation_started==9000);
 unsigned before=writes;now+=80;oled_face_update();assert(writes-before==2);
 puts("PASS: visible blink, double blink, glance, mouth, bounce, stable state and one-page updates");
}
'''.replace('SOURCE',str(source))
 (p/'test.c').write_text(test)
 subprocess.run(['cc','-std=c11','-Wall','-Wextra','-Werror','-I',str(p),str(p/'test.c'),'-o',str(p/'test')],check=True)
 subprocess.run([str(p/'test')],check=True)
