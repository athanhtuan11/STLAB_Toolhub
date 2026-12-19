// Den nut Chay + Chon (LED 5 V trong nut kim loai, bat chung qua NPN, GPIO38 muc cao = sang): trang thai bang kieu nhap nhay.
#pragma once

typedef enum {
    LED_ST_CONNECTING = 0,   // nhap cham 1 Hz – dang noi Wi-Fi
    LED_ST_WIFI_OK,          // sang lien tuc – cho lenh
    LED_ST_AP,               // nhap doi (150/150/150/550 ms) – che do diem phat
    LED_ST_BATT_LOW,         // nhap nhanh 4 Hz – pin yeu
    LED_ST_CONFIRM,          // nhap rat nhanh 6 Hz – cho nhan nut Chon xac nhan cai mang
} led_status_t;

void led_init(void);

// Kieu nhap nhay do task rieng
void led_set_status(led_status_t st);
