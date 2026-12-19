// Kiem tra thuan C (khong ESP-IDF, bien dich duoc tren host) cho cai mang hub – PROTOCOL muc 16 (golden-net.json).
// Do dai tinh theo BYTE UTF-8.
#pragma once

#include <stdbool.h>

#define NETVAL_SSID_MAX 32
#define NETVAL_PASS_MAX 63
#define NETVAL_NAME_MAX 24

bool netval_ssid_ok(const char *s);   // 1-32 byte, khong byte < 0x20 hay 0x7F
bool netval_pass_ok(const char *s);   // "" (mang mo) hoac 8-63 byte 0x20-0x7E
bool netval_name_ok(const char *s);   // a-z 0-9 '-', 1-24 ky tu
bool netval_color_ok(const char *s);  // #RRGGBB
bool netval_utf8_ok(const char *s);   // chuoi UTF-8 hop le (loc ten Wi-Fi quet duoc truoc khi dua vao JSON)
