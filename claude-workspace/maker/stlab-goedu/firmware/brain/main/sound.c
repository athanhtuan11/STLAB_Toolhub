// Loa PWM bang LEDC: moi not = doi tan so timer 2, duty 50 %. Ngung = duty 0 (chan LOW).
#include <stdint.h>

#include "driver/ledc.h"
#include "esp_log.h"

#include "pins.h"
#include "sound.h"

#define SOUND_RES_BITS  10
#define SOUND_DUTY_HALF (1u << (SOUND_RES_BITS - 1))   // 50 %. TODO ha bien do theo loa that (bao ve tai tre)
#define SOUND_CHANNEL   LEDC_CHANNEL_4                 // kenh 0..3 la cac cong (act.c)

static const char *TAG = "sound";

// Gam Do truong C4..C6 (Hz, lam tron): Do Re Mi Fa Sol La Si, 2 quang tam
static const int NOTE_HZ[15] = {262, 294, 330, 349, 392, 440, 494, 523, 587, 659, 698, 784, 880, 988, 1047};

static bool s_ready = false;

int sound_note_hz(int note)
{
    return (note >= 0 && note < 15) ? NOTE_HZ[note] : 0;
}

bool sound_init(void)
{
    ledc_timer_config_t t = {
        .speed_mode = LEDC_LOW_SPEED_MODE,
        .duty_resolution = (ledc_timer_bit_t)SOUND_RES_BITS,
        .timer_num = LEDC_TIMER_2,
        .freq_hz = NOTE_HZ[0],
        .clk_cfg = LEDC_AUTO_CLK,
    };
    ledc_channel_config_t c = {
        .gpio_num = PIN_SPEAKER,
        .speed_mode = LEDC_LOW_SPEED_MODE,
        .channel = SOUND_CHANNEL,
        .intr_type = LEDC_INTR_DISABLE,
        .timer_sel = LEDC_TIMER_2,
        .duty = 0,
        .hpoint = 0,
    };
    if (ledc_timer_config(&t) != ESP_OK || ledc_channel_config(&c) != ESP_OK) {
        ESP_LOGE(TAG, "khong cau hinh duoc LEDC loa tren GPIO%d", PIN_SPEAKER);
        return false;
    }
    s_ready = true;
    return true;
}

int sound_play(int note)
{
    int hz = sound_note_hz(note);
    if (!s_ready || hz == 0) {
        return -1;
    }
    if (ledc_set_freq(LEDC_LOW_SPEED_MODE, LEDC_TIMER_2, (uint32_t)hz) != ESP_OK) {
        return -1;
    }
    ledc_set_duty(LEDC_LOW_SPEED_MODE, SOUND_CHANNEL, SOUND_DUTY_HALF);
    ledc_update_duty(LEDC_LOW_SPEED_MODE, SOUND_CHANNEL);
    return 0;
}

void sound_off(void)
{
    if (!s_ready) {
        return;
    }
    ledc_set_duty(LEDC_LOW_SPEED_MODE, SOUND_CHANNEL, 0);
    ledc_update_duty(LEDC_LOW_SPEED_MODE, SOUND_CHANNEL);
}
