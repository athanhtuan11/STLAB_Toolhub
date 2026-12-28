// Lop relay (bom + 2 van) - chi dieu khien chan GPIO, KHONG co logic (logic o water.c, test duoc tren may tinh).
// Module relay opto jumper H (kich muc cao): HIGH = dong relay.
#pragma once

#include <stdbool.h>
#include "driver/gpio.h"

#define PUMP_RELAY_GPIO GPIO_NUM_26   // bom -> cuon hut contactor
#define VALVE1_RELAY_GPIO GPIO_NUM_33 // van 1: len bon chua (thuong dong)
#define VALVE2_RELAY_GPIO GPIO_NUM_32 // van 2: tuoi vuon (thuong dong)
#define LIGHT_RELAY_GPIO GPIO_NUM_27 // den tru + den hat chung 1 relay (Tuan 2026-12-28)
#define FLOAT_GPIO GPIO_NUM_25        // phao JY-121: LOW = bon can; pull-up TRONG CHIP (Tuan 2026-12-28 bo dien tro/tu ngoai)

// Dat ca 3 relay = TAT ngay (goi DAU TIEN trong app_main, truoc NVS / Wi-Fi / RainMaker).
void relays_init(void);
// Ghi muc 3 relay (true = bat / mo van).
void relays_write(bool pump, bool valve1, bool valve2);
// Doc phao tho: true = LOW = can.
bool float_read_dry(void);
// Relay den (doc lap voi bom/van).
void light_write(bool on);
