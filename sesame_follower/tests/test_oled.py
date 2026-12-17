# ################## BEGIN AI-GENERATED CODE ##################
from pathlib import Path

import os,subprocess,tempfile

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
static void render(uint32_t t){now=t;for(int i=0;i<8;++i)oled_face_update();}
int main(void){
 oled_face_init();oled_face_set(FACE_IDLE);render(0);
 assert(frame==0 && !memcmp(buffer,anya_idle_frames[0],1024));
 render(2999);assert(frame==0);
 render(3000);assert(frame==1 && !memcmp(buffer,anya_idle_frames[1],1024));
 assert(memcmp(anya_idle_frames[0],anya_idle_frames[1],1024));
 oled_face_set(FACE_IDLE);render(3159);assert(frame==1);
 render(3160);assert(frame==0);
 // ################## BEGIN AI-GENERATED CODE ##################
 // The renamed header's new frames are used directly, not procedural stand-ins.
 oled_face_set(FACE_SAD);render(now+1);assert(!memcmp(buffer,anya_sad_frames[0],1024));
 assert(memcmp(buffer,anya_sleep_frames[0],1024));
 oled_face_set(FACE_SATISFIED);render(now+1);assert(!memcmp(buffer,anya_satisfied_frames[0],1024));
 oled_face_set(FACE_DROOLING);render(now+1);assert(!memcmp(buffer,anya_drooling_frames[0],1024));
 oled_face_set(FACE_DANCE);render(now+1);assert(!memcmp(buffer,anya_dance_frames[0],1024));
 oled_face_set(FACE_SLEEP);render(now+1);assert(!memcmp(buffer,anya_sleep_frames[0],1024));
 // ################## END AI-GENERATED CODE ##################
 const face_t faces[]={FACE_WALK,FACE_SLEEP,FACE_DANCE,FACE_SAD,FACE_EXCITED,FACE_DAB,FACE_TIRED,FACE_CRAB,FACE_SATISFIED,FACE_DROOLING};
 for(unsigned f=0;f<sizeof(faces)/sizeof(faces[0]);++f){
  oled_face_set(faces[f]);render(now+1);assert(frame==0);
  uint8_t count;uint32_t duration;bitmap(&count,&duration);
  for(unsigned i=0;i<count*2u;++i){
   uint8_t expected=(frame+1)%count;
   render(deadline);assert(frame==expected);
   const uint8_t *src=bitmap(&count,&duration);assert(!memcmp(buffer,src,1024));
  }
 }
 // Switching expressions during a transfer must not mix framebuffers.
 oled_face_set(FACE_IDLE);now+=1;oled_face_update();assert(page==1);
 uint8_t snapshot[1024];memcpy(snapshot,buffer,1024);
 oled_face_set(FACE_DAB);
 for(int i=0;i<7;++i)oled_face_update();
 assert(page==8 && !memcmp(snapshot,buffer,1024));
 oled_face_update();assert(page==1 && !memcmp(buffer,anya_dab_frames[0],1024));
 unsigned before=writes;oled_face_update();assert(writes-before==2);
 // Text messages replace the face for a while, then the face comes back.
 while(page<8)oled_face_update(); // finish the face being sent
 now+=10;oled_face_message("lost","Leader",NULL,4000);
 uint32_t shown=now;
 for(int i=0;i<8;++i)oled_face_update();
 assert(page==8 && !memcmp(buffer,message,1024));
 int lit=0;for(int i=0;i<1024;++i)lit+=buffer[i]!=0;assert(lit>0);
 assert(!memcmp(glyph('l'),glyph('L'),5) && glyph('?')==glyph(' '));
 now=shown+3999;oled_face_update();assert(page==8 && !memcmp(buffer,message,1024));
 now=shown+4000;for(int i=0;i<8;++i)oled_face_update();
 assert(!message_on && page==8 && memcmp(buffer,message,1024));
 oled_face_message("12345678901234",NULL,NULL,10);for(int i=0;i<8;++i)oled_face_update(); // clipped to 10
 puts("PASS: text messages");
 puts("PASS: idle blink, all bitmap loops, dab timing, state transitions and one-page updates");

}
'''.replace('SOURCE',str(source))
 (p/'test.c').write_text(test)
 subprocess.run([os.environ.get('CC','cc'),'-std=c11','-Wall','-Wextra','-Werror','-I',str(p),str(p/'test.c'),'-o',str(p/'test')],check=True)
 subprocess.run([str(p/'test')],check=True)
# ################## END AI-GENERATED CODE ##################
