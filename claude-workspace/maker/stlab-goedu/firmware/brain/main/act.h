// Co cau: servo (LEDC 50 Hz), motor L9110S (LEDC 20 kHz, duty toi da MOTOR_DUTY_MAX %), den WS2812 tren SIG_A (RMT),
// nut cam bien cham (SIG_A input keo len). Moi ham chay-buoc tra 0 neu xong, -1 neu bi huy (act_abort) hoac cong sai loai khoi.
#pragma once

#include <stdbool.h>

#include "prog.h"

void act_init(void);

// Cau hinh chan SIG cua cong idx theo loai khoi vua cam (servo -> LEDC 90 do, light -> led_strip, button -> input keo len).
// Khoi motor roi di: dung motor cong do ngay.
void act_port_configure(int idx, prog_dev_t dev);

// Nut cam bien cham o cong idx dang nhan (muc thap)?
bool act_button_low(int idx);

// Dung khan (goi tu task bat ky, <= 50 ms): dat co huy, motor IA=IB=0, tat den; servo giu goc.
void act_abort(void);
void act_clear_abort(void);
bool act_aborted(void);

int act_wave(char port, int n);          // 90 -> 150 -> 30 -> 90, 1,0 s moi lan
int act_spin(char port, int seconds);    // motor cong A/B quay thuan n giay (dac 200 ms)
int act_drive(int dir_a, int dir_b, int ms);   // 2 motor cung luc (A trai, B phai); dir = +1 / -1
int act_light(char port, int color);     // 0 do 1 xanh la 2 xanh duong 3 vang 4 tim 5 tat (dat ngay, khong cho)
int act_wait_ms(int ms);                 // doi co the huy

// ---- v4 (hub): cong theo chi so 0..3 = A..D. Tra 0 / -1 (bi huy) / -2 (cong khong con dung loai khoi)
int act_motor(int port_idx, int dir, int speed_pct);   // dir 0 = dung; speed 10..100 %; khong cho het thoi gian
int act_servo(int port_idx, int deg);
int act_light_idx(int port_idx, int color);                 // doi co the huy

void act_lights_off(void);
void act_motors_stop(void);
