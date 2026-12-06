// ADC1 dung chung cho ports.c (ID cong A-D) va batt.c (pin): adc_oneshot + adc_cali (curve fitting) tung kenh.
#include <stdbool.h>
#include <stdint.h>

#include "freertos/FreeRTOS.h"
#include "freertos/semphr.h"
#include "freertos/task.h"
#include "esp_adc/adc_oneshot.h"
#include "esp_adc/adc_cali.h"
#include "esp_adc/adc_cali_scheme.h"
#include "esp_log.h"

#include "adc.h"

#define ADC_CHANNELS 10   // ADC1 ESP32-S3: CH0..CH9 = GPIO1..GPIO10

static const char *TAG = "adc";

static adc_oneshot_unit_handle_t s_unit = NULL;
static adc_cali_handle_t s_cali[ADC_CHANNELS];
static bool s_cfg[ADC_CHANNELS];
static SemaphoreHandle_t s_lock = NULL;

bool adc_hub_init(void)
{
    if (s_unit != NULL) {
        return true;
    }
    adc_oneshot_unit_init_cfg_t uc = {
        .unit_id = ADC_UNIT_1,
    };
    if (adc_oneshot_new_unit(&uc, &s_unit) != ESP_OK) {
        ESP_LOGE(TAG, "khong tao duoc ADC1");
        s_unit = NULL;
        return false;
    }
    s_lock = xSemaphoreCreateMutex();
    return s_lock != NULL;
}

static bool setup_channel(int ch)
{
    adc_oneshot_chan_cfg_t cc = {
        .atten = ADC_ATTEN_DB_12,
        .bitwidth = ADC_BITWIDTH_DEFAULT,
    };
    if (adc_oneshot_config_channel(s_unit, (adc_channel_t)ch, &cc) != ESP_OK) {
        return false;
    }
    adc_cali_curve_fitting_config_t cf = {
        .unit_id = ADC_UNIT_1,
        .chan = (adc_channel_t)ch,
        .atten = ADC_ATTEN_DB_12,
        .bitwidth = ADC_BITWIDTH_DEFAULT,
    };
    if (adc_cali_create_scheme_curve_fitting(&cf, &s_cali[ch]) != ESP_OK) {
        return false;
    }
    s_cfg[ch] = true;
    return true;
}

int adc_hub_read_mv(int channel, int samples)
{
    if (s_unit == NULL || channel < 0 || channel >= ADC_CHANNELS || samples < 1) {
        return -1;
    }
    xSemaphoreTake(s_lock, portMAX_DELAY);
    int result = -1;
    if (s_cfg[channel] || setup_channel(channel)) {
        int sum = 0;
        int n = 0;
        for (int i = 0; i < samples; i++) {
            int raw = 0;
            int mv = 0;
            if (adc_oneshot_read(s_unit, (adc_channel_t)channel, &raw) == ESP_OK &&
                adc_cali_raw_to_voltage(s_cali[channel], raw, &mv) == ESP_OK) {
                sum += mv;
                n++;
            }
            vTaskDelay(1);
        }
        if (n > 0) {
            result = sum / n;
        }
    }
    xSemaphoreGive(s_lock);
    return result;
}
