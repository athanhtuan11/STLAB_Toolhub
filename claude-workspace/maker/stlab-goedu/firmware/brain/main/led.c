// Den nut Chay + Chon: GPIO38 -> 1k -> NPN, muc cao = sang. Don sac, trang thai = kieu nhap nhay.
#include <stdbool.h>
#include <stdint.h>

#include "driver/gpio.h"
#include "freertos/FreeRTOS.h"
#include "freertos/semphr.h"
#include "freertos/task.h"
#include "esp_log.h"

#include "pins.h"
#include "led.h"

static const char *TAG = "led";

#define TICK_MS 25

typedef struct {
    uint16_t ms;
    bool on;
} step_t;

static const step_t P_CONNECTING[] = {{500, true}, {500, false}};
static const step_t P_AP[] = {{150, true}, {150, false}, {150, true}, {550, false}};
static const step_t P_BATT[] = {{125, true}, {125, false}};
static const step_t P_CONFIRM[] = {{75, true}, {75, false}};

static SemaphoreHandle_t s_lock = NULL;
static led_status_t s_status = LED_ST_CONNECTING;
static const step_t *s_pat = P_CONNECTING;
static int s_pat_len = 2;
static int s_idx = 0;
static uint32_t s_left_ms = 0;
static bool s_ready = false;

static void select_pattern_locked(void)
{
    switch (s_status) {
    case LED_ST_CONNECTING:
        s_pat = P_CONNECTING;
        s_pat_len = (int)(sizeof(P_CONNECTING) / sizeof(P_CONNECTING[0]));
        break;
    case LED_ST_AP:
        s_pat = P_AP;
        s_pat_len = (int)(sizeof(P_AP) / sizeof(P_AP[0]));
        break;
    case LED_ST_BATT_LOW:
        s_pat = P_BATT;
        s_pat_len = (int)(sizeof(P_BATT) / sizeof(P_BATT[0]));
        break;
    case LED_ST_CONFIRM:
        s_pat = P_CONFIRM;
        s_pat_len = (int)(sizeof(P_CONFIRM) / sizeof(P_CONFIRM[0]));
        break;
    case LED_ST_WIFI_OK:
    default:
        s_pat = NULL;   // sang lien tuc
        s_pat_len = 0;
        break;
    }
    s_idx = 0;
    if (s_pat != NULL) {
        s_left_ms = s_pat[0].ms;
        gpio_set_level(PIN_LED_BTN, s_pat[0].on ? 1 : 0);
    } else {
        s_left_ms = 0;
        gpio_set_level(PIN_LED_BTN, 1);
    }
}

static void blink_task(void *arg)
{
    (void)arg;
    while (true) {
        vTaskDelay(pdMS_TO_TICKS(TICK_MS));
        xSemaphoreTake(s_lock, portMAX_DELAY);
        if (s_pat != NULL) {
            if (s_left_ms > TICK_MS) {
                s_left_ms -= TICK_MS;
            } else {
                s_idx = (s_idx + 1) % s_pat_len;
                s_left_ms = s_pat[s_idx].ms;
                gpio_set_level(PIN_LED_BTN, s_pat[s_idx].on ? 1 : 0);
            }
        }
        xSemaphoreGive(s_lock);
    }
}

void led_init(void)
{
    s_lock = xSemaphoreCreateMutex();
    gpio_config_t cfg = {
        .pin_bit_mask = 1ULL << PIN_LED_BTN,
        .mode = GPIO_MODE_OUTPUT,
        .pull_up_en = GPIO_PULLUP_DISABLE,
        .pull_down_en = GPIO_PULLDOWN_DISABLE,
        .intr_type = GPIO_INTR_DISABLE,
    };
    if (s_lock == NULL || gpio_config(&cfg) != ESP_OK) {
        ESP_LOGE(TAG, "khong khoi tao duoc den nut tren GPIO%d", PIN_LED_BTN);
        return;
    }
    gpio_set_level(PIN_LED_BTN, 0);
    s_ready = true;
    xSemaphoreTake(s_lock, portMAX_DELAY);
    select_pattern_locked();
    xSemaphoreGive(s_lock);
    xTaskCreate(blink_task, "led", 3072, NULL, 2, NULL);
}

void led_set_status(led_status_t st)
{
    if (!s_ready) {
        return;
    }
    xSemaphoreTake(s_lock, portMAX_DELAY);
    s_status = st;
    select_pattern_locked();
    xSemaphoreGive(s_lock);
}
