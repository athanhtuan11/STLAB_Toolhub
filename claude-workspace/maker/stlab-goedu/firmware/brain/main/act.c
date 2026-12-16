// Co cau HUB (4 cong). Moi cong dung DUNG 1 kenh LEDC: servo tren SIG_A hoac motor tren IA/IB (L9110S; chi 1 chan co PWM, chan kia LOW)
// -> 4 kenh + 1 kenh loa (sound.c) <= 8 kenh LEDC toc do thap (ESP32 va S3 deu co 8). Moi lan ghi LEDC/RMT nam trong khoa s_lock (rat ngan, khong delay trong khoa) de act_abort cat motor <= 50 ms.
#include <stdbool.h>
#include <stdint.h>
#include <string.h>

#include "freertos/FreeRTOS.h"
#include "freertos/semphr.h"
#include "freertos/task.h"
#include "driver/gpio.h"
#include "driver/ledc.h"
#include "esp_log.h"
#include "led_strip.h"

#include "act.h"
#include "pins.h"
#include "matrix.h"
#include "ports.h"
#include "sound.h"

// ---- Servo: LEDC timer 0, 50 Hz, 14 bit; xung 500-2500 us <-> 0-180 do ----
#define SERVO_FREQ_HZ     50
#define SERVO_RES_BITS    14
#define SERVO_PULSE_MIN   500
#define SERVO_PULSE_MAX   2500
#define SERVO_CENTER_DEG  90
#define WAVE_HIGH_DEG     150
#define WAVE_LOW_DEG      30

// ---- Motor: LEDC timer 1, 20 kHz, 10 bit; chieu thuan = PWM tren IA (IB = 0), chieu nguoc = PWM tren IB ----
#define MOTOR_FREQ_HZ     20000
#define MOTOR_RES_BITS    10
#define MOTOR_RAMP_MS     200      // doc tang 0 -> duty toi da
#define MOTOR_RAMP_STEPS  10
// TODO kiem tren xe that: neu chieu quay nguoc mong doi thi doi dau
#define MOTOR1_POLARITY   (+1)
#define MOTOR2_POLARITY   (+1)

#define SLICE_MS          10

static const char *TAG = "act";

// Kenh LEDC: cong i (0..3 = A..D) dung kenh i, hoac cho servo (timer 0, chan SIG) hoac cho motor (timer 1, chan IA hay IB tuy chieu).
#define CH_SERVO(i)       ((ledc_channel_t)(i))
#define CH_MOTOR(m)       ((ledc_channel_t)(m))

static const int SIG_PIN[4] = {PIN_PORT_A_SIG, PIN_PORT_B_SIG, PIN_PORT_C_SIG, PIN_PORT_D_SIG};
static const int MOTOR_PIN[4][2] = {{PIN_M1_IA, PIN_M1_IB}, {PIN_M2_IA, PIN_M2_IB}, {PIN_M3_IA, PIN_M3_IB}, {PIN_M4_IA, PIN_M4_IB}};

typedef struct {
    uint8_t r, g, b;
} rgb_t;

// Thu tu theo PROTOCOL: 0 do, 1 xanh la, 2 xanh duong, 3 vang, 4 tim, 5 tat
static const rgb_t PALETTE[6] = {
    {255, 0, 0}, {0, 255, 0}, {0, 0, 255}, {255, 190, 0}, {160, 0, 255}, {0, 0, 0},
};

static SemaphoreHandle_t s_lock = NULL;
static volatile bool s_abort = false;
static bool s_servo_on[4];
static int s_mdir[4];                   // chieu dang noi PWM cua motor m: +1 = IA, -1 = IB, 0 = chua noi (ca 2 chan LOW)
static int s_mcur[4];                   // chieu dang quay (de biet co can doc tang toc)
static led_strip_handle_t s_strip[4];   // den: RMT, tao khi cam khoi den (TODO: ESP32 co 8 kenh RMT TX, S3 chi 4; 1 kenh dung cho ma tran)

// ---------------------------------------------------------------------------
// Motor
// ---------------------------------------------------------------------------
static int clamp_duty(int pct)
{
    if (pct > MOTOR_DUTY_MAX) {
        pct = MOTOR_DUTY_MAX;
    }
    if (pct < 0) {
        pct = 0;
    }
    return pct;
}

static void ledc_write(ledc_channel_t ch, uint32_t duty)
{
    ledc_set_duty(LEDC_LOW_SPEED_MODE, ch, duty);
    ledc_update_duty(LEDC_LOW_SPEED_MODE, ch);
}

// Noi PWM cua motor m sang chan IA (dir > 0) hoac IB (dir < 0); chan con lai ve GPIO LOW (khoa dang giu).
static void motor_route_locked(int m, int dir)
{
    int on = dir > 0 ? 0 : 1;
    int off = 1 - on;
    if (s_mdir[m] != 0) {
        ledc_write(CH_MOTOR(m), 0);   // doi chieu: ve 0 truoc khi chuyen chan
    }
    gpio_reset_pin(MOTOR_PIN[m][off]);
    gpio_set_direction(MOTOR_PIN[m][off], GPIO_MODE_OUTPUT);
    gpio_set_level(MOTOR_PIN[m][off], 0);
    ledc_channel_config_t cc = {
        .gpio_num = MOTOR_PIN[m][on],
        .speed_mode = LEDC_LOW_SPEED_MODE,
        .channel = CH_MOTOR(m),
        .intr_type = LEDC_INTR_DISABLE,
        .timer_sel = LEDC_TIMER_1,
        .duty = 0,
        .hpoint = 0,
    };
    ledc_channel_config(&cc);
    s_mdir[m] = dir;
}

// Ghi 1 motor (khoa dang giu). dir: +1 / -1 / 0. pct da gioi han boi clamp_duty. Chan khong co PWM luon LOW.
static void motor_write_locked(int m, int dir, int pct)
{
    uint32_t duty = (uint32_t)clamp_duty(pct) * ((1u << MOTOR_RES_BITS) - 1u) / 100u;
    if (dir == 0 || duty == 0) {
        if (s_mdir[m] != 0) {
            ledc_write(CH_MOTOR(m), 0);   // IA = IB = 0
        }
        s_mcur[m] = 0;
        return;
    }
    if (dir != s_mdir[m]) {
        motor_route_locked(m, dir);
    }
    ledc_write(CH_MOTOR(m), duty);
    s_mcur[m] = dir;
}

static void motors_zero_locked(void)
{
    for (int m = 0; m < 4; m++) {
        motor_write_locked(m, 0, 0);
    }
}

void act_motors_stop(void)
{
    xSemaphoreTake(s_lock, portMAX_DELAY);
    motors_zero_locked();
    xSemaphoreGive(s_lock);
}

// Dat motor m neu chua huy va cong m dang cam khoi motor. Khong dung dieu kien -> IA=IB=0, tra false.
static bool motor_set(int m, int dir, int pct)
{
    bool ok = false;
    xSemaphoreTake(s_lock, portMAX_DELAY);
    if (!s_abort && ports_dev(m) == PROG_DEV_MOTOR) {
        motor_write_locked(m, dir, pct);
        ok = true;
    } else {
        motor_write_locked(m, 0, 0);
    }
    xSemaphoreGive(s_lock);
    return ok;
}

static int motor_polarity(int m)
{
    return m == 0 ? MOTOR1_POLARITY : (m == 1 ? MOTOR2_POLARITY : +1);
}

static bool motor_ready(int m)
{
    return !s_abort && ports_dev(m) == PROG_DEV_MOTOR;
}

// Chay cac motor trong mask (bit m = motor cong m) voi chieu dirs[m] trong `ms` ms: doc tang MOTOR_RAMP_MS, giu, roi dung.
static int motors_run(unsigned mask, const int dirs[4], int ms)
{
    for (int m = 0; m < 4; m++) {
        if ((mask & (1u << m)) && !motor_ready(m)) {
            act_motors_stop();
            return -1;
        }
    }
    int ramp_ms = ms < MOTOR_RAMP_MS ? ms : MOTOR_RAMP_MS;
    int slice = ramp_ms / MOTOR_RAMP_STEPS;
    int elapsed = 0;
    int rc = 0;
    for (int k = 1; k <= MOTOR_RAMP_STEPS && rc == 0; k++) {
        int pct = MOTOR_DUTY_MAX * k / MOTOR_RAMP_STEPS;
        for (int m = 0; m < 4; m++) {
            if ((mask & (1u << m)) && !motor_set(m, dirs[m] * motor_polarity(m), pct)) {
                rc = -1;
            }
        }
        if (rc == 0 && slice > 0) {
            vTaskDelay(pdMS_TO_TICKS(slice));
            elapsed += slice;
        }
    }
    while (rc == 0 && elapsed < ms) {
        bool ready = !s_abort;
        for (int m = 0; m < 4; m++) {
            ready = ready && (!(mask & (1u << m)) || motor_ready(m));
        }
        if (!ready) {
            rc = -1;
            break;
        }
        int d = ms - elapsed < SLICE_MS ? ms - elapsed : SLICE_MS;
        vTaskDelay(pdMS_TO_TICKS(d));
        elapsed += d;
    }
    act_motors_stop();
    return rc;
}

int act_spin(char port, int seconds)
{
    int m = port - 'A';
    if (m < 0 || m >= PORT_COUNT) {
        return -1;
    }
    int dirs[4] = {0, 0, 0, 0};
    dirs[m] = +1;
    return motors_run(1u << m, dirs, seconds * 1000);
}

int act_drive(int dir_a, int dir_b, int ms)
{
    int dirs[4] = {dir_a, dir_b, 0, 0};
    return motors_run(3u, dirs, ms);
}

// v4: motor_on / motor_off / drive. dir 0 = dung. speed 10..100 % -> duty = speed x MOTOR_DUTY_MAX / 100. Khong cho het thoi gian
// (cau lenh sleep o nguoi goi). Bat dau tu dung -> tang toc 4 buoc x 25 ms. Tra 0 / -1 (huy) / -2 (cong khong con motor).
int act_motor(int port_idx, int dir, int speed_pct)
{
    if (port_idx < 0 || port_idx >= PORT_COUNT) {
        return -2;
    }
    if (dir == 0) {
        xSemaphoreTake(s_lock, portMAX_DELAY);
        motor_write_locked(port_idx, 0, 0);
        xSemaphoreGive(s_lock);
        return s_abort ? -1 : 0;
    }
    int target = speed_pct * MOTOR_DUTY_MAX / 100;
    int pol = motor_polarity(port_idx);
    bool ramp = s_mcur[port_idx] == 0;
    int steps = ramp ? 4 : 1;
    for (int k = 1; k <= steps; k++) {
        if (!motor_set(port_idx, dir * pol, target * k / steps)) {
            return s_abort ? -1 : -2;
        }
        if (k < steps) {
            vTaskDelay(pdMS_TO_TICKS(25));
        }
    }
    return 0;
}

// ---------------------------------------------------------------------------
// Servo
// ---------------------------------------------------------------------------
static void servo_angle_locked(int i, int deg)
{
    if (deg < 0) {
        deg = 0;
    }
    if (deg > 180) {
        deg = 180;
    }
    uint32_t us = SERVO_PULSE_MIN + (uint32_t)(SERVO_PULSE_MAX - SERVO_PULSE_MIN) * (uint32_t)deg / 180u;
    uint32_t duty = us * ((1u << SERVO_RES_BITS) - 1u) / (1000000u / SERVO_FREQ_HZ);
    ledc_write(CH_SERVO(i), duty);
}

static bool servo_set(int i, int deg)
{
    bool ok = false;
    xSemaphoreTake(s_lock, portMAX_DELAY);
    if (!s_abort && s_servo_on[i] && ports_dev(i) == PROG_DEV_SERVO) {
        servo_angle_locked(i, deg);
        ok = true;
    }
    xSemaphoreGive(s_lock);
    return ok;
}

int act_wave(char port, int n)
{
    int i = port - 'A';
    if (i < 0 || i >= PORT_COUNT) {
        return -1;
    }
    for (int k = 0; k < n; k++) {
        // 90 -> 150 (250 ms) -> 30 (500 ms) -> 90 (250 ms) = 1,0 s
        if (!servo_set(i, WAVE_HIGH_DEG) || act_wait_ms(250) != 0) {
            return -1;
        }
        if (!servo_set(i, WAVE_LOW_DEG) || act_wait_ms(500) != 0) {
            return -1;
        }
        if (!servo_set(i, SERVO_CENTER_DEG) || act_wait_ms(250) != 0) {
            return -1;
        }
    }
    return 0;
}

// ---------------------------------------------------------------------------
// Den + nut
// ---------------------------------------------------------------------------
static void strip_color_locked(int i, int color)
{
    if (s_strip[i] == NULL) {
        return;
    }
    rgb_t c = PALETTE[color];
    led_strip_set_pixel(s_strip[i], 0, (uint32_t)c.r * LED_MAX_PCT / 100, (uint32_t)c.g * LED_MAX_PCT / 100,
                        (uint32_t)c.b * LED_MAX_PCT / 100);
    led_strip_refresh(s_strip[i]);
}

int act_light(char port, int color)
{
    int i = port - 'A';
    if (i < 0 || i >= PORT_COUNT || color < 0 || color > 5) {
        return -1;
    }
    int rc = -1;
    xSemaphoreTake(s_lock, portMAX_DELAY);
    if (!s_abort && s_strip[i] != NULL && ports_dev(i) == PROG_DEV_LIGHT) {
        strip_color_locked(i, color);
        rc = 0;
    }
    xSemaphoreGive(s_lock);
    return rc;
}

int act_light_idx(int idx, int color)
{
    return act_light((char)('A' + idx), color);
}

int act_servo(int idx, int deg)
{
    if (idx < 0 || idx >= PORT_COUNT) {
        return -2;
    }
    return servo_set(idx, deg) ? 0 : (s_abort ? -1 : -2);
}

void act_lights_off(void)
{
    xSemaphoreTake(s_lock, portMAX_DELAY);
    for (int i = 0; i < PORT_COUNT; i++) {
        strip_color_locked(i, 5);
    }
    xSemaphoreGive(s_lock);
}

bool act_button_low(int idx)
{
    if (idx < 0 || idx >= PORT_COUNT) {
        return false;
    }
    return gpio_get_level(SIG_PIN[idx]) == 0;
}

// ---------------------------------------------------------------------------
// Cau hinh cong
// ---------------------------------------------------------------------------
static void strip_delete_locked(int i)
{
    if (s_strip[i] != NULL) {
        led_strip_clear(s_strip[i]);
        led_strip_del(s_strip[i]);
        s_strip[i] = NULL;
    }
}

void act_port_configure(int idx, prog_dev_t dev)
{
    if (idx < 0 || idx >= PORT_COUNT) {
        return;
    }
    xSemaphoreTake(s_lock, portMAX_DELAY);
    // Go cau hinh cu cua chan SIG
    if (s_servo_on[idx]) {
        ledc_stop(LEDC_LOW_SPEED_MODE, CH_SERVO(idx), 0);
        s_servo_on[idx] = false;
    }
    strip_delete_locked(idx);
    gpio_reset_pin(SIG_PIN[idx]);
    // Khoi motor vua rut/doi: cat dien cho chac (IA = IB = LOW). Khong phai motor -> kenh LEDC cua cong khong gan chan IA/IB
    motor_write_locked(idx, 0, 0);
    if (dev != PROG_DEV_MOTOR && s_mdir[idx] != 0) {
        ledc_stop(LEDC_LOW_SPEED_MODE, CH_MOTOR(idx), 0);
        for (int side = 0; side < 2; side++) {
            gpio_reset_pin(MOTOR_PIN[idx][side]);
            gpio_set_direction(MOTOR_PIN[idx][side], GPIO_MODE_OUTPUT);
            gpio_set_level(MOTOR_PIN[idx][side], 0);
        }
        s_mdir[idx] = 0;
    }
    if (dev == PROG_DEV_SERVO) {
        ledc_channel_config_t cc = {
            .gpio_num = SIG_PIN[idx],
            .speed_mode = LEDC_LOW_SPEED_MODE,
            .channel = CH_SERVO(idx),
            .intr_type = LEDC_INTR_DISABLE,
            .timer_sel = LEDC_TIMER_0,
            .duty = 0,
            .hpoint = 0,
        };
        if (ledc_channel_config(&cc) == ESP_OK) {
            s_servo_on[idx] = true;
            servo_angle_locked(idx, SERVO_CENTER_DEG);
        } else {
            ESP_LOGE(TAG, "servo cong %c: loi LEDC", 'A' + idx);
        }
    } else if (dev == PROG_DEV_LIGHT) {
        led_strip_config_t sc = {
            .strip_gpio_num = SIG_PIN[idx],
            .max_leds = 1,   // TODO khoi den KB003: 1 LED
            .led_model = LED_MODEL_WS2812,
            .color_component_format = LED_STRIP_COLOR_COMPONENT_FMT_GRB,
        };
        led_strip_rmt_config_t rc = {
            .clk_src = RMT_CLK_SRC_DEFAULT,
            .resolution_hz = 10 * 1000 * 1000,
            .flags = {.with_dma = false},
        };
        if (led_strip_new_rmt_device(&sc, &rc, &s_strip[idx]) != ESP_OK) {
            s_strip[idx] = NULL;
            ESP_LOGE(TAG, "den cong %c: khong tao duoc led_strip", 'A' + idx);
        } else {
            strip_color_locked(idx, 5);
        }
    } else if (dev == PROG_DEV_BUTTON) {
        gpio_config_t io = {
            .pin_bit_mask = 1ULL << SIG_PIN[idx],
            .mode = GPIO_MODE_INPUT,
            .pull_up_en = GPIO_PULLUP_ENABLE,   // nhan = muc thap (TODO theo nut that)
        };
        gpio_config(&io);
    }
    xSemaphoreGive(s_lock);
}

// ---------------------------------------------------------------------------
// Huy / doi
// ---------------------------------------------------------------------------
void act_abort(void)
{
    s_abort = true;
    xSemaphoreTake(s_lock, portMAX_DELAY);
    motors_zero_locked();   // IA = IB = 0 ngay
    for (int i = 0; i < PORT_COUNT; i++) {
        strip_color_locked(i, 5);   // den tat; servo giu goc
    }
    xSemaphoreGive(s_lock);
    matrix_off();   // ma tran + loa tat (khoa rieng, ngan)
    sound_off();
}

void act_clear_abort(void)
{
    s_abort = false;
}

bool act_aborted(void)
{
    return s_abort;
}

int act_wait_ms(int ms)
{
    int left = ms;
    while (left > 0) {
        if (s_abort) {
            return -1;
        }
        int d = left < SLICE_MS ? left : SLICE_MS;
        vTaskDelay(pdMS_TO_TICKS(d));
        left -= d;
    }
    return s_abort ? -1 : 0;
}

void act_init(void)
{
    s_lock = xSemaphoreCreateMutex();
    ledc_timer_config_t st = {
        .speed_mode = LEDC_LOW_SPEED_MODE,
        .duty_resolution = (ledc_timer_bit_t)SERVO_RES_BITS,
        .timer_num = LEDC_TIMER_0,
        .freq_hz = SERVO_FREQ_HZ,
        .clk_cfg = LEDC_AUTO_CLK,
    };
    ESP_ERROR_CHECK(ledc_timer_config(&st));
    ledc_timer_config_t mt = {
        .speed_mode = LEDC_LOW_SPEED_MODE,
        .duty_resolution = (ledc_timer_bit_t)MOTOR_RES_BITS,
        .timer_num = LEDC_TIMER_1,
        .freq_hz = MOTOR_FREQ_HZ,
        .clk_cfg = LEDC_AUTO_CLK,
    };
    ESP_ERROR_CHECK(ledc_timer_config(&mt));
    // 8 chan IN cua L9110S: GPIO output LOW tu luc len dien (khong PWM cho toi khi ID cong = motor)
    for (int m = 0; m < 4; m++) {
        for (int side = 0; side < 2; side++) {
            gpio_reset_pin(MOTOR_PIN[m][side]);
            gpio_set_direction(MOTOR_PIN[m][side], GPIO_MODE_OUTPUT);
            gpio_set_level(MOTOR_PIN[m][side], 0);
        }
    }
    ESP_LOGI(TAG, "co cau san sang (motor duty <= %d %%, den <= %d %%)", MOTOR_DUTY_MAX, LED_MAX_PCT);
}
