// Cong A-D: task rieng. Moi 10 ms quet nut cam bien cham (chong doi 30 ms); moi 200 ms doc ID (TB 8 mau, ADC hieu chinh).
// Doi loai on dinh 2 lan doc lien tiep moi cong nhan. Nguon 5 V cong (EN) chi bat khi dev != none.
#include <stdbool.h>
#include <stdint.h>

#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "driver/gpio.h"
#include "esp_log.h"

#include "act.h"
#include "adc.h"
#include "pins.h"
#include "ports.h"

#define POLL_MS         10
#define ID_PERIOD_MS    200
#define ID_SAMPLES      8
#define TOUCH_DEBOUNCE  3          // 3 x 10 ms = 30 ms (TODO theo nut that)

// Muc mV chuan tung loai (DE XUAT, TODO do tren mach that): servo 1 kΩ ~ 300 · button 2,2 kΩ ~ 595 · light 4,7 kΩ ~ 1055
// · motor 10 kΩ ~ 1650 · ho ~ 3300. Nguong = trung diem 2 muc ke nhau.
#define MV_SERVO        300
#define MV_BUTTON       595
#define MV_LIGHT        1055
#define MV_MOTOR        1650
#define MV_NONE         3300
#define TH_SERVO_BUTTON ((MV_SERVO + MV_BUTTON) / 2)
#define TH_BUTTON_LIGHT ((MV_BUTTON + MV_LIGHT) / 2)
#define TH_LIGHT_MOTOR  ((MV_LIGHT + MV_MOTOR) / 2)
#define TH_MOTOR_NONE   ((MV_MOTOR + MV_NONE) / 2)

static const char *TAG = "ports";

typedef struct {
    int id_pin;
    int en_pin;
} port_pins_t;

static const port_pins_t PORTS[4] = {
    {PIN_PORT_A_ID, PIN_PORT_A_EN},
    {PIN_PORT_B_ID, PIN_PORT_B_EN},
    {PIN_PORT_C_ID, PIN_PORT_C_EN},
    {PIN_PORT_D_ID, PIN_PORT_D_EN},
};

static volatile prog_dev_t s_dev[4];
static prog_dev_t s_cand[4];
static int s_cand_n[4];
static void (*s_on_change)(void) = NULL;
static void (*s_on_touch)(int) = NULL;

prog_dev_t ports_classify_mv(int mv)
{
    if (mv < 0) {
        return PROG_DEV_NONE;
    }
    if (mv < TH_SERVO_BUTTON) {
        return PROG_DEV_SERVO;
    }
    if (mv < TH_BUTTON_LIGHT) {
        return PROG_DEV_BUTTON;
    }
    if (mv < TH_LIGHT_MOTOR) {
        return PROG_DEV_LIGHT;
    }
    if (mv < TH_MOTOR_NONE) {
        return PROG_DEV_MOTOR;
    }
    return PROG_DEV_NONE;
}

prog_dev_t ports_dev(int idx)
{
    if (idx < 0 || idx >= PORT_COUNT) {
        return PROG_DEV_NONE;
    }
    return s_dev[idx];
}

// Doc ID 1 lan quet; tra true neu co cong doi loai (da on dinh)
static bool scan_ids(void)
{
    bool changed = false;
    for (int i = 0; i < PORT_COUNT; i++) {
        int mv = adc_hub_read_mv(PORTS[i].id_pin - 1, ID_SAMPLES);   // GPIO n = ADC1_CH(n-1)
        if (mv < 0) {
            continue;
        }
        prog_dev_t d = ports_classify_mv(mv);
        if (d == s_dev[i]) {
            s_cand_n[i] = 0;
            continue;
        }
        if (d == s_cand[i]) {
            s_cand_n[i]++;
        } else {
            s_cand[i] = d;
            s_cand_n[i] = 1;
        }
        if (s_cand_n[i] >= 2) {
            s_cand_n[i] = 0;
            // Rut khoi: tat co cau cu truoc, doi loai: cau hinh chan SIG, roi moi bat nguon 5 V neu co khoi
            if (d == PROG_DEV_NONE) {
                gpio_set_level(PORTS[i].en_pin, 0);
            }
            s_dev[i] = d;
            act_port_configure(i, d);
            if (d != PROG_DEV_NONE) {
                gpio_set_level(PORTS[i].en_pin, 1);
            }
            ESP_LOGI(TAG, "cong %c: %s (%d mV)", 'A' + i, prog_dev_name(d), mv);
            changed = true;
        }
    }
    return changed;
}

static void ports_task(void *arg)
{
    (void)arg;
    int held[4] = {0};
    bool pressed[4] = {false};
    int ticks = 0;
    while (true) {
        vTaskDelay(pdMS_TO_TICKS(POLL_MS));
        for (int i = 0; i < PORT_COUNT; i++) {
            if (s_dev[i] != PROG_DEV_BUTTON) {
                held[i] = 0;
                pressed[i] = false;
                continue;
            }
            if (act_button_low(i)) {
                if (held[i] < TOUCH_DEBOUNCE) {
                    held[i]++;
                }
                if (held[i] >= TOUCH_DEBOUNCE && !pressed[i]) {
                    pressed[i] = true;   // suon nhan da on dinh
                    if (s_on_touch != NULL) {
                        s_on_touch(i);
                    }
                }
            } else {
                held[i] = 0;
                pressed[i] = false;
            }
        }
        ticks += POLL_MS;
        if (ticks >= ID_PERIOD_MS) {
            ticks = 0;
            if (scan_ids() && s_on_change != NULL) {
                s_on_change();
            }
        }
    }
}

void ports_init(void (*on_change)(void), void (*on_touch)(int idx))
{
    s_on_change = on_change;
    s_on_touch = on_touch;
    for (int i = 0; i < PORT_COUNT; i++) {
        // Nguon 5 V cong tat cho toi khi doc duoc khoi
        gpio_config_t io = {
            .pin_bit_mask = 1ULL << PORTS[i].en_pin,
            .mode = GPIO_MODE_OUTPUT,
        };
        ESP_ERROR_CHECK(gpio_config(&io));
        gpio_set_level(PORTS[i].en_pin, 0);
        s_dev[i] = PROG_DEV_NONE;
        s_cand[i] = PROG_DEV_NONE;
        s_cand_n[i] = 0;
        // Chan ID la ngo vao ADC (khong keo noi: pull-up 10 kΩ ngoai bo nao)
        adc_hub_read_mv(PORTS[i].id_pin - 1, 1);
    }
    xTaskCreate(ports_task, "ports", 4096, NULL, 6, NULL);
}
