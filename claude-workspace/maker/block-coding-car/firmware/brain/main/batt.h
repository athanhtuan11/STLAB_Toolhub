// Do dien ap pin 2S qua chia ap 1/3 vao GPIO10 (ADC1_CH9), co hieu chinh ADC.
#pragma once

void batt_init(void);

// mV tai pin (da nhan 3), trung binh 8 mau, cap nhat moi 500 ms. 0 neu chua do lan nao.
int batt_mv(void);
