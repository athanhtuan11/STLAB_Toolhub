// Cong A-D cua HUB: task rieng. Moi 10 ms quet nut cam bien cham (chong doi 30 ms); moi 200 ms doc ID (TB 8 mau, ADC hieu chinh).
// Doi loai on dinh 2 lan doc lien tiep moi cong nhan. Nguon 5 V cong qua PTC tren mach (khong con chan EN).
// Pull-up 10 kΩ len 3,3 V trong hub; nguong ID o portid.h (muc mV DE XUAT, TODO do tren mach that).
#include <stdbool.h>
#include <stdint.h>

#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "driver/gpio.h"
#include "esp_log.h"

#include "act.h"
#include "adc.h"
#include "pins.h"
#include "portid.h"
#include "ports.h"

#define POLL_MS         10
#define ID_PERIOD_MS    200
#define ID_SAMPLES      8
#define TOUCH_DEBOUNCE  3          // 3 x 10 ms = 30 ms (TODO theo nut that)

// Nguong ID nam trong portid.h (thuan C, host test co ban) – TH_SERVO_BUTTON / TH_BUTTON_LIGHT / TH_LIGHT_MOTOR / TH_MOTOR_NONE.

static const char *TAG = "ports";

static const int ID_PIN[4] = {PIN_PORT_A_ID, PIN_PORT_B_ID, PIN_PORT_C_ID, PIN_PORT_D_ID};

static volatile prog_dev_t s_dev[4];
static prog_dev_t s_cand[4];
static int s_cand_n[4];
static void (*s_on_change)(void) = NULL;
static void (*s_on_touch)(int) = NULL;

prog_dev_t ports_classify_mv(int mv)
{
    return portid_classify_mv(mv);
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
        int mv = adc_hub_read_mv(ID_PIN[i] - 1, ID_SAMPLES);   // GPIO n = ADC1_CH(n-1)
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
            // Rut khoi / doi loai: cau hinh lai chan SIG va chan motor cua cong (motor chi co PWM khi ID = motor)
            s_dev[i] = d;
            act_port_configure(i, d);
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
        s_dev[i] = PROG_DEV_NONE;
        s_cand[i] = PROG_DEV_NONE;
        s_cand_n[i] = 0;
        // Chan ID la ngo vao ADC (khong keo noi: pull-up 10 kΩ ngoai bo nao)
        adc_hub_read_mv(ID_PIN[i] - 1, 1);
    }
    xTaskCreate(ports_task, "ports", 4096, NULL, 6, NULL);
}
