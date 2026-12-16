// ADC1 dung chung (ID cong + pin): 1 unit, hieu chinh theo tung kenh, khoa mutex vi nhieu task doc.
#pragma once

#include <stdbool.h>

// Goi 1 lan. Tra false neu khong tao duoc unit.
bool adc_hub_init(void);

// Doc chan GPIO thuoc ADC1 (kenh tu adc_oneshot_io_to_channel; GPIO khong thuoc ADC1 -> -1), trung binh `samples` mau, tra mV o chan ADC (da hieu chinh). < 0 neu loi.
int adc_hub_read_mv(int gpio, int samples);
