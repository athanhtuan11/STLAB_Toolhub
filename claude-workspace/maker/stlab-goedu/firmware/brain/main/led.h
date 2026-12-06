// Den RGB WS2812 tren bo (GPIO38, TODO v1.0 la GPIO48): mau trang thai Wi-Fi/pin. Do sang <= LED_MAX_PCT %.
#pragma once

typedef enum {
    LED_ST_CONNECTING = 0,   // xanh duong nhap nhay – dang noi Wi-Fi
    LED_ST_WIFI_OK,          // xanh la – cho lenh
    LED_ST_AP,               // vang – che do diem phat
    LED_ST_BATT_LOW,         // do nhap nhay – pin yeu
} led_status_t;

void led_init(void);

// Mau trang thai (nhap nhay do task rieng)
void led_set_status(led_status_t st);
