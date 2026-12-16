// ADC1 dung chung cho ports.c (ID cong A-D) va batt.c (pin): adc_oneshot + adc_cali tung kenh. Nhan GPIO, kenh ADC lay qua adc_oneshot_io_to_channel (khong phu thuoc chip).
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

#define ADC_CHANNELS 10   // du cho moi chip (ESP32: CH0..7, ESP32-S3: CH0..9)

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

// Hieu chinh: chip co curve fitting (S3, C3...) dung curve fitting; ESP32 classic dung line fitting (eFuse Vref/two-point, thieu thi Vref mac dinh)
static esp_err_t cali_create(adc_channel_t ch, adc_cali_handle_t *out)
{
#if ADC_CALI_SCHEME_CURVE_FITTING_SUPPORTED
    adc_cali_curve_fitting_config_t cf = {
        .unit_id = ADC_UNIT_1,
        .chan = ch,
        .atten = ADC_ATTEN_DB_12,
        .bitwidth = ADC_BITWIDTH_DEFAULT,
    };
    return adc_cali_create_scheme_curve_fitting(&cf, out);
#else
    (void)ch;
    adc_cali_line_fitting_config_t lf = {
        .unit_id = ADC_UNIT_1,
        .atten = ADC_ATTEN_DB_12,
        .bitwidth = ADC_BITWIDTH_DEFAULT,
    };
    return adc_cali_create_scheme_line_fitting(&lf, out);
#endif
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
    if (cali_create((adc_channel_t)ch, &s_cali[ch]) != ESP_OK) {
        return false;
    }
    s_cfg[ch] = true;
    return true;
}

int adc_hub_read_mv(int gpio, int samples)
{
    adc_unit_t unit;
    adc_channel_t chan;
    if (s_unit == NULL || samples < 1 || adc_oneshot_io_to_channel(gpio, &unit, &chan) != ESP_OK ||
        unit != ADC_UNIT_1 || (int)chan < 0 || (int)chan >= ADC_CHANNELS) {
        return -1;
    }
    int channel = (int)chan;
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
