// Ma tran 5x5 WS2812 qua led_strip (RMT). Moi kenh mau nhan he so MATRIX_MAX_PCT / 100.
#include <stdint.h>
#include <string.h>

#include "freertos/FreeRTOS.h"
#include "freertos/semphr.h"
#include "esp_log.h"
#include "led_strip.h"

#include "matrix.h"
#include "pins.h"

#define MATRIX_LEDS 25

static const char *TAG = "matrix";

typedef struct {
    uint8_t r, g, b;
} rgb_t;

// Thu tu theo PROTOCOL muc 13: 0 do, 1 xanh la, 2 xanh duong, 3 vang, 4 tim
static const rgb_t PALETTE[5] = {{255, 0, 0}, {0, 255, 0}, {0, 0, 255}, {255, 190, 0}, {160, 0, 255}};

// Dau cham than: cot giua hang 0-2 va hang 4
static const char IMG_BATT_LOW[MATRIX_LEDS + 1] = "00100" "00100" "00100" "00000" "00100";

static led_strip_handle_t s_strip = NULL;
static SemaphoreHandle_t s_lock = NULL;

bool matrix_init(void)
{
    s_lock = xSemaphoreCreateMutex();
    led_strip_config_t sc = {
        .strip_gpio_num = PIN_MATRIX_DIN,
        .max_leds = MATRIX_LEDS,
        .led_model = LED_MODEL_WS2812,
        .color_component_format = LED_STRIP_COLOR_COMPONENT_FMT_GRB,
    };
    led_strip_rmt_config_t rc = {
        .clk_src = RMT_CLK_SRC_DEFAULT,
        .resolution_hz = 10 * 1000 * 1000,
        .flags.with_dma = false,
    };
    if (s_lock == NULL || led_strip_new_rmt_device(&sc, &rc, &s_strip) != ESP_OK) {
        ESP_LOGE(TAG, "khong tao duoc led_strip ma tran tren GPIO%d (het kenh RMT?)", PIN_MATRIX_DIN);
        s_strip = NULL;
        return false;
    }
    led_strip_clear(s_strip);
    return true;
}

static int draw(const char *img, int color)
{
    if (s_strip == NULL || s_lock == NULL) {
        return -1;
    }
    rgb_t c = {0, 0, 0};
    if (img != NULL && color >= 0 && color <= 4) {
        c = PALETTE[color];
    }
    uint32_t r = (uint32_t)c.r * MATRIX_MAX_PCT / 100;
    uint32_t g = (uint32_t)c.g * MATRIX_MAX_PCT / 100;
    uint32_t b = (uint32_t)c.b * MATRIX_MAX_PCT / 100;
    xSemaphoreTake(s_lock, portMAX_DELAY);
    for (int i = 0; i < MATRIX_LEDS; i++) {
        bool on = img != NULL && img[i] == '1';
        led_strip_set_pixel(s_strip, (uint32_t)i, on ? r : 0, on ? g : 0, on ? b : 0);
    }
    led_strip_refresh(s_strip);
    xSemaphoreGive(s_lock);
    return 0;
}

int matrix_show(const char *img, int color)
{
    if (img == NULL || strlen(img) != MATRIX_LEDS) {
        return -1;
    }
    return draw(img, color);
}

void matrix_off(void)
{
    draw(NULL, 0);
}

void matrix_show_batt_low(void)
{
    draw(IMG_BATT_LOW, 0);
}
