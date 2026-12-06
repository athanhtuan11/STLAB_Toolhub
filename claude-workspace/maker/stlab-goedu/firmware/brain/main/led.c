// Den WS2812 tren bo qua led_strip (RMT). Moi mau nhan he so LED_MAX_PCT/100.
#include <stdbool.h>
#include <stdint.h>

#include "freertos/FreeRTOS.h"
#include "freertos/semphr.h"
#include "freertos/task.h"
#include "esp_log.h"
#include "led_strip.h"

#include "pins.h"
#include "led.h"

static const char *TAG = "led";

typedef struct {
    uint8_t r, g, b;
} rgb_t;

static const rgb_t C_RED = {255, 0, 0};
static const rgb_t C_GREEN = {0, 255, 0};
static const rgb_t C_BLUE = {0, 0, 255};
static const rgb_t C_YELLOW = {255, 190, 0};
static const rgb_t C_OFF = {0, 0, 0};

static led_strip_handle_t s_strip = NULL;
static SemaphoreHandle_t s_lock = NULL;
static led_status_t s_status = LED_ST_CONNECTING;
static bool s_blink_on = true;

static void apply_locked(void)
{
    rgb_t c = C_OFF;
    switch (s_status) {
    case LED_ST_CONNECTING:
        c = s_blink_on ? C_BLUE : C_OFF;
        break;
    case LED_ST_WIFI_OK:
        c = C_GREEN;
        break;
    case LED_ST_AP:
        c = C_YELLOW;
        break;
    case LED_ST_BATT_LOW:
        c = s_blink_on ? C_RED : C_OFF;
        break;
    }
    uint32_t r = (uint32_t)c.r * LED_MAX_PCT / 100;
    uint32_t g = (uint32_t)c.g * LED_MAX_PCT / 100;
    uint32_t b = (uint32_t)c.b * LED_MAX_PCT / 100;
    led_strip_set_pixel(s_strip, 0, r, g, b);
    led_strip_refresh(s_strip);
}

static void blink_task(void *arg)
{
    (void)arg;
    while (true) {
        vTaskDelay(pdMS_TO_TICKS(400));
        xSemaphoreTake(s_lock, portMAX_DELAY);
        s_blink_on = !s_blink_on;
        apply_locked();
        xSemaphoreGive(s_lock);
    }
}

void led_init(void)
{
    s_lock = xSemaphoreCreateMutex();
    led_strip_config_t sc = {
        .strip_gpio_num = PIN_LED_RGB,
        .max_leds = 1,
        .led_model = LED_MODEL_WS2812,
        .color_component_format = LED_STRIP_COLOR_COMPONENT_FMT_GRB,
    };
    led_strip_rmt_config_t rc = {
        .clk_src = RMT_CLK_SRC_DEFAULT,
        .resolution_hz = 10 * 1000 * 1000,
        .flags.with_dma = false,
    };
    if (led_strip_new_rmt_device(&sc, &rc, &s_strip) != ESP_OK) {
        ESP_LOGE(TAG, "khong tao duoc led_strip tren GPIO%d", PIN_LED_RGB);
        s_strip = NULL;
        return;
    }
    led_strip_clear(s_strip);
    xTaskCreate(blink_task, "led", 3072, NULL, 2, NULL);
}

void led_set_status(led_status_t st)
{
    if (s_strip == NULL) {
        return;
    }
    xSemaphoreTake(s_lock, portMAX_DELAY);
    s_status = st;
    s_blink_on = true;
    apply_locked();
    xSemaphoreGive(s_lock);
}
