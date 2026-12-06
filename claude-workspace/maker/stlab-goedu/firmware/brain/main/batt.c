// Doc pin: adc_hub (ADC1 co hieu chinh) -> mV o chan ADC, nhan 3 (chia ap 1/3, TODO dien tro that) -> mV pin.
#include <stdbool.h>
#include <stdint.h>

#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "esp_log.h"

#include "adc.h"
#include "pins.h"
#include "batt.h"

#define ADC_CH       (PIN_BATT_ADC - 1)   // GPIO10 = ADC1_CH9 tren ESP32-S3
#define SAMPLES      8
#define PERIOD_MS    500
#define DIVIDER      3                    // chia ap 1/3 (TODO chon dien tro, 8,4 V -> 2,8 V)

static const char *TAG = "batt";

static volatile int s_mv = 0;

static int read_once(void)
{
    int mv = adc_hub_read_mv(ADC_CH, SAMPLES);
    return mv > 0 ? mv * DIVIDER : 0;
}

static void batt_task(void *arg)
{
    (void)arg;
    while (true) {
        s_mv = read_once();
        vTaskDelay(pdMS_TO_TICKS(PERIOD_MS));
    }
}

int batt_mv(void)
{
    return s_mv;
}

void batt_init(void)
{
    s_mv = read_once();
    xTaskCreate(batt_task, "batt", 3072, NULL, 3, NULL);
    ESP_LOGI(TAG, "pin %d mV (GPIO%d)", s_mv, PIN_BATT_ADC);
}
