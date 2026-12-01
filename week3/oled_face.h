// ################## BEGIN AI-GENERATED CODE ##################

#ifndef OLED_FACE_H
#define OLED_FACE_H

typedef enum {
    FACE_IDLE,
    FACE_WALK,
    FACE_SLEEP,
    FACE_DANCE,
    FACE_SAD,
    FACE_EXCITED
} face_t;

void oled_face_init(void);
void oled_face_set(face_t face);
void oled_face_update(void);

// ################## END AI-GENERATED CODE ##################

#endif