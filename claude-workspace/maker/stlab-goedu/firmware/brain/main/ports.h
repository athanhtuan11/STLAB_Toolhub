// Cong A-D: doc dien tro ID (ADC1) -> loai khoi cam, bat nguon 5 V cong (EN), chong doi nut cam bien cham.
// Pull-up 10 kΩ len 3,3 V trong bo nao; dien tro ID xuong GND trong khoi (DE XUAT, TODO do tren mach that).
#pragma once

#include <stdbool.h>

#include "prog.h"

// Phan loai mV o chan ID -> loai khoi (nguong = trung diem 2 muc ke nhau). Thuan, dung duoc o moi task.
prog_dev_t ports_classify_mv(int mv);

// Loai khoi dang cam (da on dinh 2 lan doc lien tiep) o cong idx 0..PORT_COUNT-1. Ngoai khoang -> none.
prog_dev_t ports_dev(int idx);

// Goi 1 lan sau adc_hub_init(). on_change: cam/rut khoi (goi tu task ports). on_touch: suon nhan nut (idx cong).
void ports_init(void (*on_change)(void), void (*on_touch)(int idx));
