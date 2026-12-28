#include "pump.h"

#include "esp_log.h"

static const char *TAG = "relay";

void relays_init(void)
{
    const gpio_num_t pins[4] = {PUMP_RELAY_GPIO, VALVE1_RELAY_GPIO, VALVE2_RELAY_GPIO, LIGHT_RELAY_GPIO};
    for (int i = 0; i < 4; i++) {
        // Muc 0 TRUOC khi bat output de khong co xung dong relay luc khoi dong
        gpio_set_level(pins[i], 0);
        gpio_config_t io = {
            .pin_bit_mask = 1ULL << pins[i],
            .mode = GPIO_MODE_OUTPUT,
            .pull_down_en = GPIO_PULLDOWN_ENABLE,
        };
        ESP_ERROR_CHECK(gpio_config(&io));
        gpio_set_level(pins[i], 0);
    }
    // Phao: vao, pull-up TRONG CHIP (~45 kOhm), khong co dien tro ngoai; dut day -> HIGH = day = khong bom
    gpio_config_t fl = {
        .pin_bit_mask = 1ULL << FLOAT_GPIO,
        .mode = GPIO_MODE_INPUT,
        .pull_up_en = GPIO_PULLUP_ENABLE,
        .pull_down_en = GPIO_PULLDOWN_DISABLE,
    };
    ESP_ERROR_CHECK(gpio_config(&fl));
    ESP_LOGI(TAG, "bom GPIO%d / van1 GPIO%d / van2 GPIO%d = TAT; phao GPIO%d", PUMP_RELAY_GPIO, VALVE1_RELAY_GPIO,
             VALVE2_RELAY_GPIO, FLOAT_GPIO);
    ESP_LOGI(TAG, "den GPIO%d = TAT", LIGHT_RELAY_GPIO);
}

void relays_write(bool pump, bool valve1, bool valve2)
{
    gpio_set_level(PUMP_RELAY_GPIO, pump ? 1 : 0);
    gpio_set_level(VALVE1_RELAY_GPIO, valve1 ? 1 : 0);
    gpio_set_level(VALVE2_RELAY_GPIO, valve2 ? 1 : 0);
}

void light_write(bool on)
{
    gpio_set_level(LIGHT_RELAY_GPIO, on ? 1 : 0);
}

bool float_read_dry(void)
{
    return gpio_get_level(FLOAT_GPIO) == 0;
}
