// Ket luan do phan hoi - thuan C (test: test/test_net.c).
#pragma once
#include <stddef.h>

typedef struct {
    int rssi;               // dBm, 0 = khong co Wi-Fi
    int sent, lost;         // ping router
    int gw_avg, gw_max;     // ms (chi dung khi lost < sent)
    int cloud_ms;           // gui 1 goi len may chu RainMaker -> nhan xac nhan (trung vi), -1 = khong phan hoi
    int cloud_fail;         // so lan khong phan hoi
    int cloud_n;            // so lan do may chu
    int drops;              // so lan rot Wi-Fi + may chu tu luc khoi dong
} net_result_t;

int net_median(int *v, int n);  // sap xep tai cho; n = 0 -> -1
void net_result_text(const net_result_t *r, char *buf, size_t len);
