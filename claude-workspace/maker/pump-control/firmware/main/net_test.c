#include "net_test.h"

#include <stdio.h>
#include <string.h>

#include "esp_bt.h"
#include "esp_event.h"
#include "esp_log.h"
#include "esp_netif.h"
#include "esp_rmaker_common_events.h"
#include "esp_timer.h"
#include "esp_wifi.h"
#include "freertos/FreeRTOS.h"
#include "freertos/semphr.h"
#include "freertos/task.h"
#include "ping/ping_sock.h"

#include "diag.h"
#include "net_text.h"

#define PING_N 10
#define CLOUD_N 5
#define CLOUD_WAIT_MS 5000

static const char *TAG = "net_test";
static void (*s_send)(int);
static void (*s_done)(void);
static SemaphoreHandle_t s_ack, s_ping_end;
static portMUX_TYPE s_mux = portMUX_INITIALIZER_UNLOCKED;
static bool s_running, s_mqtt_up, s_wifi_up;
static int s_drops;
static int64_t s_t0;  // 0 = khong cho xac nhan
static int s_rtt;
static char s_text[224] = "Chưa đo";
static struct {
    int ok, sum, max;
} s_ping;

static void event_cb(void *arg, esp_event_base_t base, int32_t id, void *data)
{
    bool give = false;
    taskENTER_CRITICAL(&s_mux);
    if (base == WIFI_EVENT) {
        if (id == WIFI_EVENT_STA_CONNECTED) {
            s_wifi_up = true;
        } else if (id == WIFI_EVENT_STA_DISCONNECTED) {
            s_drops += s_wifi_up;  // thu noi lai lien tuc chi tinh 1 lan
            s_wifi_up = false;
        }
    } else if (id == RMAKER_MQTT_EVENT_CONNECTED) {
        s_mqtt_up = true;
    } else if (id == RMAKER_MQTT_EVENT_DISCONNECTED) {
        s_drops += s_mqtt_up && s_wifi_up;  // rot Wi-Fi da tinh roi
        s_mqtt_up = false;
    } else if (id == RMAKER_MQTT_EVENT_PUBLISHED && s_t0) {
        s_rtt = (int)((esp_timer_get_time() - s_t0) / 1000);
        s_t0 = 0;
        give = true;
    }
    taskEXIT_CRITICAL(&s_mux);
    if (give) {
        xSemaphoreGive(s_ack);
    }
}

void net_test_sent(void)
{
    taskENTER_CRITICAL(&s_mux);
    s_t0 = esp_timer_get_time();
    taskEXIT_CRITICAL(&s_mux);
}

static void set_text(const char *t)
{
    taskENTER_CRITICAL(&s_mux);
    strlcpy(s_text, t, sizeof(s_text));
    taskEXIT_CRITICAL(&s_mux);
}

void net_test_text(char *buf, size_t len)
{
    taskENTER_CRITICAL(&s_mux);
    strlcpy(buf, s_text, len);
    taskEXIT_CRITICAL(&s_mux);
}

static void ping_ok(esp_ping_handle_t h, void *arg)
{
    uint32_t ms = 0;
    esp_ping_get_profile(h, ESP_PING_PROF_TIMEGAP, &ms, sizeof(ms));
    s_ping.ok++;
    s_ping.sum += (int)ms;
    if ((int)ms > s_ping.max) {
        s_ping.max = (int)ms;
    }
}

static void ping_end(esp_ping_handle_t h, void *arg)
{
    xSemaphoreGive(s_ping_end);
}

static void ping_router(net_result_t *r)
{
    r->sent = r->lost = PING_N;
    esp_netif_ip_info_t ip;
    esp_netif_t *sta = esp_netif_get_handle_from_ifkey("WIFI_STA_DEF");
    if (!sta || esp_netif_get_ip_info(sta, &ip) != ESP_OK || ip.gw.addr == 0) {
        return;
    }
    esp_ping_config_t c = ESP_PING_DEFAULT_CONFIG();
    c.count = PING_N;
    c.interval_ms = 200;
    c.timeout_ms = 1000;
    ip_addr_set_ip4_u32(&c.target_addr, ip.gw.addr);
    const esp_ping_callbacks_t cb = {.on_ping_success = ping_ok, .on_ping_end = ping_end};
    memset(&s_ping, 0, sizeof(s_ping));
    xSemaphoreTake(s_ping_end, 0);
    esp_ping_handle_t h;
    if (esp_ping_new_session(&c, &cb, &h) != ESP_OK) {
        return;
    }
    esp_ping_start(h);
    xSemaphoreTake(s_ping_end, pdMS_TO_TICKS(PING_N * 1300 + 2000));
    esp_ping_stop(h);
    esp_ping_delete_session(h);
    r->lost = PING_N - s_ping.ok;
    r->gw_avg = s_ping.ok ? s_ping.sum / s_ping.ok : 0;
    r->gw_max = s_ping.max;
}

static void task(void *arg)
{
    net_result_t r = {.cloud_ms = -1, .cloud_n = CLOUD_N};
    wifi_ap_record_t ap;
    r.rssi = esp_wifi_sta_get_ap_info(&ap) == ESP_OK ? ap.rssi : 0;
    if (r.rssi) {
        ping_router(&r);
    }
    int v[CLOUD_N], n = 0;
    for (int i = 0; i < CLOUD_N && s_mqtt_up; i++) {
        char t[64];
        snprintf(t, sizeof(t), "Đang đo… %d/%d", i + 1, CLOUD_N);
        set_text(t);
        xSemaphoreTake(s_ack, 0);
        s_send(i);
        if (xSemaphoreTake(s_ack, pdMS_TO_TICKS(CLOUD_WAIT_MS)) == pdTRUE) {
            v[n++] = s_rtt;
        }
        taskENTER_CRITICAL(&s_mux);
        s_t0 = 0;
        taskEXIT_CRITICAL(&s_mux);
        vTaskDelay(pdMS_TO_TICKS(400));
    }
    r.cloud_ms = net_median(v, n);
    r.cloud_fail = CLOUD_N - n;
    r.drops = s_drops;
    char buf[sizeof(s_text)];
    net_result_text(&r, buf, sizeof(buf));
    set_text(buf);
    diag_event("DO r%d m%d/%d g%d c%d", r.rssi, r.lost, r.sent, r.gw_avg, r.cloud_ms);
    ESP_LOGI(TAG, "%s", buf);
    s_running = false;
    s_done();
    vTaskDelete(NULL);
}

bool net_test_start(void)
{
    if (s_running || !s_ack || !s_ping_end) {
        return false;
    }
    s_running = true;
    set_text("Đang đo… (khoảng 10 giây)");
    if (xTaskCreate(task, "net_test", 4096, NULL, 2, NULL) != pdPASS) {
        set_text("Không đo được (thiếu bộ nhớ)");
        s_running = false;
    }
    return true;
}

void net_test_init(void (*send)(int), void (*done)(void))
{
    s_send = send;
    s_done = done;
    s_ack = xSemaphoreCreateBinary();
    s_ping_end = xSemaphoreCreateBinary();
    ESP_ERROR_CHECK(esp_event_handler_register(WIFI_EVENT, ESP_EVENT_ANY_ID, event_cb, NULL));
    ESP_ERROR_CHECK(esp_event_handler_register(RMAKER_COMMON_EVENT, ESP_EVENT_ANY_ID, event_cb, NULL));
}

void net_fast_wifi(void)
{
    wifi_ps_type_t ps;
    if (esp_bt_controller_get_status() != ESP_BT_CONTROLLER_STATUS_IDLE || esp_wifi_get_ps(&ps) != ESP_OK ||
        ps == WIFI_PS_NONE) {
        return;
    }
    if (esp_wifi_set_ps(WIFI_PS_NONE) == ESP_OK) {
        diag_event("Wi-Fi nhanh");
    }
}
