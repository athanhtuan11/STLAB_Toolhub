// Do phan hoi: ESP32 <-> router (ping) va ESP32 <-> may chu RainMaker (gui goi, cho xac nhan). Khong dung toi relay.
#pragma once
#include <stdbool.h>
#include <stddef.h>

// send(i): nho bao 1 goi len may chu (chay o work queue), goi net_test_sent() NGAY TRUOC khi gui.
// done(): ket qua da co o net_test_text().
void net_test_init(void (*send)(int i), void (*done)(void));
bool net_test_start(void);       // false = dang do
void net_test_sent(void);
void net_test_text(char *buf, size_t len);
// Tat ngu Wi-Fi (modem sleep) de nhan lenh nhanh. Chi khi Bluetooth da tat (bat cung luc -> ESP-IDF abort).
void net_fast_wifi(void);
