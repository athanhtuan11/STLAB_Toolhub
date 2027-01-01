// Test ket luan do phan hoi (main/net_text.c)
#include <stdio.h>
#include <string.h>

#include "../main/net_text.h"

static int fails;
static void want(net_result_t r, const char *w)
{
    char b[224];
    net_result_text(&r, b, sizeof(b));
    if (strncmp(b, w, strlen(w)) != 0) {
        fails++;
        printf("LOI: \"%s\" khong bat dau bang \"%s\"\n", b, w);
    }
    for (size_t n = 1; n < sizeof(b); n++) {
        memset(b, 0x7f, sizeof(b));
        net_result_text(&r, b, n);
        if (!memchr(b, 0, n) || b[n] != 0x7f) {
            fails++;
        }
    }
}

int main(void)
{
    const net_result_t good = {.rssi = -61, .sent = 10, .gw_avg = 5, .cloud_ms = 180, .cloud_n = 5};
    want(good, "TỐT. Sóng -61 dBm; router 5 ms, mất 0/10; máy chủ 180 ms, mất 0/5; rớt mạng 0 lần");
    net_result_t r = good;
    r.rssi = 0;
    want(r, "XẤU: không có Wi-Fi");
    r = good, r.rssi = -75;
    want(r, "CHẬM (sóng Wi-Fi yếu)");
    r = good, r.rssi = -85;
    want(r, "XẤU (sóng Wi-Fi yếu)");
    r = good, r.lost = 1;
    want(r, "CHẬM (Wi-Fi chập chờn)");
    r = good, r.lost = 3;
    want(r, "XẤU (Wi-Fi chập chờn)");
    r = good, r.gw_avg = 250;
    want(r, "CHẬM (Wi-Fi chập chờn)");
    r = good, r.cloud_ms = 1500;
    want(r, "CHẬM (Internet chậm)");
    r = good, r.cloud_fail = 1;
    want(r, "CHẬM (Internet chậm)");
    r = good, r.cloud_ms = -1, r.cloud_fail = 5;
    want(r, "XẤU (Internet / máy chủ)");
    r.lost = 10;
    want(r, "XẤU (mất mạng)");
    r = good, r.lost = 10;  // router chan ping nhung may chu tot
    want(r, "TỐT. Sóng -61 dBm; router không trả lời ping");
    int a[] = {300, 100, 200, 5000, 150};
    fails += net_median(a, 5) != 200;
    int b[] = {9, 1};
    fails += net_median(b, 2) != 1;
    fails += net_median(b, 1) != 1 || net_median(b, 0) != -1;
    printf("test_net: %d loi -> %s\n", fails, fails ? "FAIL" : "PASS");
    return fails != 0;
}
