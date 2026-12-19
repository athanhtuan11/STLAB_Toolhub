// Wi-Fi (STA theo NVS, AP du phong), mDNS, ten/mau xe, khoa OTA, lenh UART0.
// Lenh UART (ket thuc xuong dong): WIFI <ssid><TAB><mat khau> · WIFI? · WIFI_CLEAR · OTAKEY <khoa> · OTAKEY? · NAME <ten> <#mau>
// Mat khau va khoa OTA khong bao gio in ra log/UART.
#pragma once

#include <stdbool.h>
#include <stddef.h>

#include "led.h"

// Goi sau nvs_flash_init(). Khoi dong Wi-Fi (khong chan), mDNS, task lenh UART; 20 s chua noi duoc -> bat AP.
void netcfg_start(void);

const char *netcfg_name(void);    // vd "hub-xanh"
const char *netcfg_color(void);   // vd "#E0453A"
bool netcfg_sta_connected(void);
bool netcfg_ap_on(void);
void netcfg_ip(char *buf, size_t n);          // IP STA neu co, khong thi 192.168.4.1 khi AP
led_status_t netcfg_eye_status(void);

bool ota_key_check(const char *given);

// ---- Cai mang tu app (PROTOCOL muc 16). Mat khau khong bao gio in ra log. ----
#include <stdint.h>

#define NETCFG_SCAN_REC 20                   // doc toi da 20 ban ghi quet
#define NETCFG_SCAN_OUT 12                   // gui toi da 12 mang
#define NETCFG_SCAN_GUARD_US (10 * 1000000LL)   // quet treo > 10 s thi cho quet lai

typedef struct {
    char ssid[33];
    int rssi;
    bool lock;   // authmode != OPEN
} netcfg_ap_t;

typedef void (*netcfg_net_cb_t)(void);                            // STA co IP / mat ket noi (chay trong task su kien Wi-Fi)
typedef void (*netcfg_scan_cb_t)(const netcfg_ap_t *aps, int n);   // quet xong: da loc + sap manh truoc (task su kien Wi-Fi)

void netcfg_set_callbacks(netcfg_net_cb_t net_cb, netcfg_scan_cb_t scan_cb);
void netcfg_saved_ssid(char *buf, size_t n);   // SSID da luu ("" = chua co)
void netcfg_sta_ip(char *buf, size_t n);       // IP STA hoac ""
void netcfg_ap_ssid(char *buf, size_t n);      // ten diem phat hub-<mau>
bool netcfg_scan_start(void);                  // khong chan; true = dang quet (ke ca quet san), false = loi
bool netcfg_wifi_save(const char *ssid, const char *pw);   // kiem + luu NVS (chua ap dung)
void netcfg_wifi_apply(void);                  // noi STA theo cau hinh da luu (nhu lenh UART WIFI), diem phat van bat
bool netcfg_name_save(const char *name, const char *color);   // kiem + luu NVS (chua khoi dong lai)
void netcfg_restart_later(int ms);             // esp_restart sau ms (timer, khong chan)
