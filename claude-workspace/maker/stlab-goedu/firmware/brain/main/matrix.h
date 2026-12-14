// Ma tran 5x5 WS2812 (25 LED) tren PIN_MATRIX_DIN: hien 1 hinh 1 mau. Do sang <= MATRIX_MAX_PCT % (gioi han dong 5 V).
#pragma once

#include <stdbool.h>

// Goi 1 lan. Tra false neu khong tao duoc led_strip (RMT het kenh).
bool matrix_init(void);

// img = 25 ky tu '0'/'1' (hang tren truoc, trai -> phai), color 0..4 (do, xanh la, xanh duong, vang, tim). img NULL = tat.
// Tra 0 hoac -1 neu ma tran khong san sang. Thread-safe, ngan (khong delay).
int matrix_show(const char *img, int color);
void matrix_off(void);

// Bieu tuong pin yeu (dau cham than do) – dung khi pin < nguong va dang ranh.
void matrix_show_batt_low(void);
