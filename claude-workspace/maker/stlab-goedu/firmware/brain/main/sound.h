// Loa PWM (LEDC timer 2, kenh 4) tren PIN_SPEAKER: phat not gam Do truong C4..C6 (note 0..14), 50 % duty.
#pragma once

#include <stdbool.h>

bool sound_init(void);

// Tan so (Hz) cua not 0..14 (0 = Do C4 ... 7 = Do C5 ... 14 = Do C6); ngoai khoang -> 0. Thuan.
int sound_note_hz(int note);

// Bat not (khong cho het thoi gian). Tra 0 hoac -1 neu loa khong san sang / note sai.
int sound_play(int note);
void sound_off(void);
