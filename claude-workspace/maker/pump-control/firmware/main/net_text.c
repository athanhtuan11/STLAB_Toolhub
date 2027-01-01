#include "net_text.h"

#include <stdio.h>

// Nguong tu chon de khach de hieu, khong phai so cua hang
#define RSSI_BAD (-80)
#define RSSI_WEAK (-70)
#define GW_SLOW_MS 100
#define CLOUD_SLOW_MS 800

int net_median(int *v, int n)
{
    for (int i = 1; i < n; i++) {
        for (int j = i; j > 0 && v[j - 1] > v[j]; j--) {
            int t = v[j];
            v[j] = v[j - 1];
            v[j - 1] = t;
        }
    }
    return n > 0 ? v[(n - 1) / 2] : -1;
}

void net_result_text(const net_result_t *r, char *buf, size_t len)
{
    if (r->rssi == 0) {
        snprintf(buf, len, "XẤU: không có Wi-Fi");
        return;
    }
    int gw_silent = r->sent > 0 && r->lost >= r->sent;  // nhieu router chan ping -> khong tinh la loi neu may chu van tot
    int bad = r->cloud_ms < 0 || r->rssi <= RSSI_BAD || (!gw_silent && r->lost * 5 >= r->sent && r->lost > 0);
    int slow = r->cloud_fail > 0 || r->rssi <= RSSI_WEAK || (!gw_silent && (r->lost > 0 || r->gw_avg > GW_SLOW_MS)) ||
               r->cloud_ms > CLOUD_SLOW_MS;
    const char *why = "";
    if (r->rssi <= RSSI_WEAK) {
        why = " (sóng Wi-Fi yếu)";
    } else if (r->cloud_ms < 0) {
        why = gw_silent ? " (mất mạng)" : " (Internet / máy chủ)";
    } else if (!gw_silent && (r->lost > 0 || r->gw_avg > GW_SLOW_MS)) {
        why = " (Wi-Fi chập chờn)";
    } else if (slow) {
        why = " (Internet chậm)";
    }
    char gw[64], cloud[64];
    if (gw_silent) {
        snprintf(gw, sizeof(gw), "không trả lời ping");
    } else {
        snprintf(gw, sizeof(gw), "%d ms, mất %d/%d", r->gw_avg, r->lost, r->sent);
    }
    if (r->cloud_ms < 0) {
        snprintf(cloud, sizeof(cloud), "KHÔNG phản hồi");
    } else {
        snprintf(cloud, sizeof(cloud), "%d ms, mất %d/%d", r->cloud_ms, r->cloud_fail, r->cloud_n);
    }
    snprintf(buf, len, "%s%s. Sóng %d dBm; router %s; máy chủ %s; rớt mạng %d lần", bad ? "XẤU" : slow ? "CHẬM" : "TỐT", why,
             r->rssi, gw, cloud, r->drops);
}
