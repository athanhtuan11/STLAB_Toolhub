// May bom dieu khien tu xa - ESP32-WROOM-32D + ESP RainMaker (app "ESP RainMaker" iOS/Android).
// 1 bom + 2 van thuong dong (van 1 len bon, van 2 tuoi vuon) + phao bon. Logic o water.c (test tren may tinh).
// Giao dien tren app (thiet bi "May bom"):
//   - Power (primary)        = TUOI VUON (toggle, KHONG luu -> co dien lai luon TAT); lich cu "Power = On" thanh lich tuoi
//   - Tuoi (phut)            (thanh keo 5..240, luu qua mat dien, mac dinh 30)
//   - Con lai (phut)         (chi doc, phut tuoi con lai)
//   - Tu bom len bon         (toggle, LUU qua mat dien)
//   - Bom bon toi da (phut)  (thanh keo 5..240, luu, mac dinh 60)
//   - Muc bon / Trang thai   (chi doc)
//   - Gio thiet bi, Phien ban / Ban moi (chi doc) + nut "Cap nhat": tai firmware moi tren GitHub (ota_pull.c)
//   + Lich hen gio (Schedules) co san trong app.
// Ket noi Wi-Fi lan dau: app RainMaker -> Add device -> quet ma QR / Bluetooth (in log Serial).
// Nut BOOT (GPIO0): giu 3 s = xoa Wi-Fi, giu 10 s = reset nha may.
#include <stdio.h>
#include <string.h>
#include <time.h>

#include "esp_log.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/semphr.h"
#include "nvs_flash.h"

#include "esp_rmaker_core.h"
#include "esp_rmaker_ota.h"
#include "esp_rmaker_schedule.h"
#include "esp_rmaker_standard_params.h"
#include "esp_rmaker_standard_types.h"

#include "app_network.h"
#include "app_reset.h"

#include "ota_pull.h"
#include "pump.h"
#include "water.h"

#define RESET_BUTTON_GPIO GPIO_NUM_0   // nut BOOT tren bo DevKitC
#define WATER_TICK_MS     200          // chu ky water_step (<= 200 ms)

#define PARAM_IRRIGATE "Tuoi (phut)"
#define PARAM_LEFT  "Con lai (phut)"
#define PARAM_TANK  "Tu bom len bon"
#define PARAM_TANKMAX "Bom bon toi da (phut)"
#define PARAM_LEVEL "Muc bon"
#define PARAM_STATE "Trang thai"
#define PARAM_CLOCK "Gio thiet bi"
#define PARAM_VER   "Phien ban"
#define PARAM_NEW   "Ban moi"
#define PARAM_UPD   "Cap nhat"
#define OTA_CHECK_HOURS 6

static const char *TAG = "app";

static esp_rmaker_param_t *s_power;
static esp_rmaker_param_t *s_left;
static esp_rmaker_param_t *s_level;
static esp_rmaker_param_t *s_state;
static esp_rmaker_param_t *s_clock;
static esp_rmaker_param_t *s_new;
static esp_timer_handle_t s_water_tick;
static esp_timer_handle_t s_clock_tick;
static esp_timer_handle_t s_ota_tick;

static SemaphoreHandle_t s_lock;  // bao ve s_water + s_in (rmaker task / esp_timer task)
static water_t s_water;
static water_inputs_t s_in = {
    .irrigate_minutes = WATER_IRRIGATE_DEFAULT_MIN,
    .tank_max_minutes = WATER_TANK_MAX_DEFAULT_MIN,
};
static volatile bool s_ready;  // RainMaker da start -> moi duoc bao len app
static bool s_busy;  // co viec dang chay (cho nut Cap nhat)

static const char *const STATE_TEXT[] = {
    [WATER_ST_IDLE] = "Nghi",
    [WATER_ST_IRRIGATE] = "Dang tuoi",
    [WATER_ST_TANK] = "Dang bom len bon",
    [WATER_ST_BOTH] = "Tuoi + bom bon",
    [WATER_ST_WAIT_VALVE] = "Cho van mo",
    [WATER_ST_FLOAT_FAULT] = "Loi phao - kiem tra",
};

static const char *level_text(water_level_t l)
{
    return l == WATER_LEVEL_DRY ? "Can" : (l == WATER_LEVEL_FULL ? "Day" : "Chua ro");
}

static void ota_status_cb(const char *text)
{
    if (s_new) {
        esp_rmaker_param_update_and_report(s_new, esp_rmaker_str(text));
    }
}

static void ota_tick_cb(void *arg)
{
    ota_pull_check_async();  // chi kiem, khong tu cai
}

static void clock_cb(void *arg)
{
    time_t now = time(NULL);
    struct tm t;
    localtime_r(&now, &t);
    char buf[32];
    if (t.tm_year < (2024 - 1900)) {
        snprintf(buf, sizeof(buf), "chua co gio (cho Internet)");
    } else {
        strftime(buf, sizeof(buf), "%H:%M %d/%m/%Y", &t);
    }
    if (s_clock) {
        esp_rmaker_param_update_and_report(s_clock, esp_rmaker_str(buf));
    }
}

static void alert_fmt(const char *fmt, int v)
{
    char msg[96];
    snprintf(msg, sizeof(msg), fmt, v);
    esp_rmaker_raise_alert(msg);
}

// Chay moi WATER_TICK_MS: doc phao -> water_step -> ghi 3 relay -> bao app khi doi
static void water_tick_cb(void *arg)
{
    static water_status_t last_status = (water_status_t)-1;
    static water_level_t last_level = (water_level_t)-1;
    static int last_left = -1;

    xSemaphoreTake(s_lock, portMAX_DELAY);
    water_inputs_t in = s_in;
    in.float_dry = float_read_dry();
    in.block_new = ota_pull_busy();
    uint32_t now = (uint32_t)(esp_timer_get_time() / 1000);
    water_outputs_t o = water_step(&s_water, now, &in);
    relays_write(o.pump, o.valve1, o.valve2);
    if (o.events & (WATER_EV_IRRIGATE_DONE | WATER_EV_IRRIGATE_BLOCKED)) {
        s_in.irrigate_req = false;  // tuoi da xong / bi tu choi -> yeu cau ve Off
    }
    s_busy = o.irrigating || o.tanking || o.pump;
    xSemaphoreGive(s_lock);

    if (!s_ready) {
        return;  // relay da ghi o tren; bao app sau khi esp_rmaker_start
    }
    if (o.events & WATER_EV_IRRIGATE_DONE) {
        ESP_LOGI(TAG, "tuoi xong");
        alert_fmt("Da tuoi xong (het %d phut)", in.irrigate_minutes);
    }
    if (o.events & WATER_EV_FLOAT_FAULT) {
        ESP_LOGW(TAG, "loi phao: bom bon qua gioi han");
        alert_fmt("Bon khong bao day sau %d phut - kiem tra phao", in.tank_max_minutes);
    }
    if (o.events & (WATER_EV_IRRIGATE_DONE | WATER_EV_IRRIGATE_BLOCKED)) {
        if (s_power) {
            esp_rmaker_param_update_and_report(s_power, esp_rmaker_bool(false));
        }
    }
    if (o.events & WATER_EV_IRRIGATE_BLOCKED) {
        ota_status_cb("Dang cap nhat firmware - chua tuoi duoc");
    }
    if (o.status != last_status) {
        last_status = o.status;
        ESP_LOGI(TAG, "trang thai: %s (bom=%d van1=%d van2=%d)", STATE_TEXT[o.status], o.pump, o.valve1, o.valve2);
        if (s_state) {
            esp_rmaker_param_update_and_report(s_state, esp_rmaker_str(STATE_TEXT[o.status]));
        }
    }
    if (o.level != last_level) {
        last_level = o.level;
        if (s_level) {
            esp_rmaker_param_update_and_report(s_level, esp_rmaker_str(level_text(o.level)));
        }
    }
    if (o.irrigate_left_min != last_left) {
        last_left = o.irrigate_left_min;
        if (s_left) {
            esp_rmaker_param_update_and_report(s_left, esp_rmaker_int(o.irrigate_left_min));
        }
    }
}

static esp_err_t write_cb(const esp_rmaker_device_t *device, const esp_rmaker_param_t *param,
                          const esp_rmaker_param_val_t val, void *priv_data, esp_rmaker_write_ctx_t *ctx)
{
    const char *name = esp_rmaker_param_get_name(param);
    if (strcmp(name, ESP_RMAKER_DEF_POWER_NAME) == 0) {
        ESP_LOGI(TAG, "lenh TUOI %s tu %s", val.val.b ? "BAT" : "TAT", esp_rmaker_device_cb_src_to_str(ctx->src));
        xSemaphoreTake(s_lock, portMAX_DELAY);
        s_in.irrigate_req = val.val.b;
        xSemaphoreGive(s_lock);
        esp_rmaker_param_update(param, val);
    } else if (strcmp(name, PARAM_IRRIGATE) == 0 || strcmp(name, PARAM_TANKMAX) == 0) {
        int m = val.val.i;
        if (m < WATER_MIN_MINUTES || m > WATER_MAX_MINUTES) {
            return ESP_ERR_INVALID_ARG;
        }
        xSemaphoreTake(s_lock, portMAX_DELAY);
        if (strcmp(name, PARAM_IRRIGATE) == 0) {
            s_in.irrigate_minutes = m;
        } else {
            s_in.tank_max_minutes = m;
        }
        xSemaphoreGive(s_lock);
        esp_rmaker_param_update(param, val);  // co PROP_FLAG_PERSIST -> luu NVS
    } else if (strcmp(name, PARAM_TANK) == 0) {
        xSemaphoreTake(s_lock, portMAX_DELAY);
        s_in.tank_mode = val.val.b;
        xSemaphoreGive(s_lock);
        esp_rmaker_param_update(param, val);  // luu NVS: mat dien co lai van giu che do
    } else if (strcmp(name, PARAM_UPD) == 0) {
        xSemaphoreTake(s_lock, portMAX_DELAY);
        bool busy = s_busy;
        xSemaphoreGive(s_lock);
        if (busy) {
            ota_status_cb("Dang chay - tat het roi bam Cap nhat lai");  // khong ngat giua luc bom
        } else {
            ota_pull_update_async();
        }
    }
    return ESP_OK;
}

// Doc lai gia tri da luu (NVS) cua param persist sau khi them vao thiet bi
static void load_persisted(esp_rmaker_param_t *p, int *ival, bool *bval)
{
    esp_rmaker_param_val_t *v = esp_rmaker_param_get_val(p);
    if (!v) {
        return;
    }
    if (ival) {
        *ival = v->val.i;
    }
    if (bval) {
        *bval = v->val.b;
    }
}

void app_main(void)
{
    // 1) CA 3 relay TAT truoc moi thu khac (truoc NVS / Wi-Fi / RainMaker)
    relays_init();
    s_lock = xSemaphoreCreateMutex();
    water_init(&s_water, (uint32_t)(esp_timer_get_time() / 1000));
    const esp_timer_create_args_t targs = {.callback = water_tick_cb, .name = "water_tick"};
    ESP_ERROR_CHECK(esp_timer_create(&targs, &s_water_tick));
    // Chay ngay de phao/relay duoc cap nhat dung han (tat nhiem vu khong phu thuoc mang)
    ESP_ERROR_CHECK(esp_timer_start_periodic(s_water_tick, WATER_TICK_MS * 1000LL));

    button_handle_t btn = app_reset_button_create(RESET_BUTTON_GPIO, 0);
    if (btn) {
        app_reset_button_register(btn, 3, 10);
    }

    esp_err_t err = nvs_flash_init();
    if (err == ESP_ERR_NVS_NO_FREE_PAGES || err == ESP_ERR_NVS_NEW_VERSION_FOUND) {
        ESP_ERROR_CHECK(nvs_flash_erase());
        err = nvs_flash_init();
    }
    ESP_ERROR_CHECK(err);

    app_network_init();

    esp_rmaker_config_t cfg = {.enable_time_sync = true};  // SNTP: lich hen gio can gio dung
    esp_rmaker_node_t *node = esp_rmaker_node_init(&cfg, "STLab May bom", "Pump");
    if (!node) {
        ESP_LOGE(TAG, "khong khoi tao duoc RainMaker node");
        abort();
    }

    esp_rmaker_device_t *dev = esp_rmaker_device_create("May bom", ESP_RMAKER_DEVICE_SWITCH, NULL);
    esp_rmaker_device_add_cb(dev, write_cb, NULL);
    esp_rmaker_device_add_param(dev, esp_rmaker_name_param_create(ESP_RMAKER_DEF_NAME_PARAM, "May bom"));

    // Power = TUOI VUON. KHONG co PROP_FLAG_PERSIST -> sau mat dien luon TAT (quyet dinh Tuan)
    s_power = esp_rmaker_param_create(ESP_RMAKER_DEF_POWER_NAME, ESP_RMAKER_PARAM_POWER, esp_rmaker_bool(false),
                                      PROP_FLAG_READ | PROP_FLAG_WRITE);
    esp_rmaker_param_add_ui_type(s_power, ESP_RMAKER_UI_TOGGLE);
    esp_rmaker_device_add_param(dev, s_power);
    esp_rmaker_device_assign_primary_param(dev, s_power);

    esp_rmaker_param_t *irr = esp_rmaker_param_create(PARAM_IRRIGATE, "stlab.param.irrigate-minutes",
                                                      esp_rmaker_int(WATER_IRRIGATE_DEFAULT_MIN),
                                                      PROP_FLAG_READ | PROP_FLAG_WRITE | PROP_FLAG_PERSIST);
    esp_rmaker_param_add_ui_type(irr, ESP_RMAKER_UI_SLIDER);
    esp_rmaker_param_add_bounds(irr, esp_rmaker_int(WATER_MIN_MINUTES), esp_rmaker_int(WATER_MAX_MINUTES),
                                esp_rmaker_int(5));
    esp_rmaker_device_add_param(dev, irr);

    s_left = esp_rmaker_param_create(PARAM_LEFT, "stlab.param.minutes-left", esp_rmaker_int(0), PROP_FLAG_READ);
    esp_rmaker_param_add_ui_type(s_left, ESP_RMAKER_UI_TEXT);
    esp_rmaker_device_add_param(dev, s_left);

    esp_rmaker_param_t *tank = esp_rmaker_param_create(PARAM_TANK, "stlab.param.tank-auto", esp_rmaker_bool(false),
                                                       PROP_FLAG_READ | PROP_FLAG_WRITE | PROP_FLAG_PERSIST);
    esp_rmaker_param_add_ui_type(tank, ESP_RMAKER_UI_TOGGLE);
    esp_rmaker_device_add_param(dev, tank);

    esp_rmaker_param_t *tmax = esp_rmaker_param_create(PARAM_TANKMAX, "stlab.param.tank-max-minutes",
                                                       esp_rmaker_int(WATER_TANK_MAX_DEFAULT_MIN),
                                                       PROP_FLAG_READ | PROP_FLAG_WRITE | PROP_FLAG_PERSIST);
    esp_rmaker_param_add_ui_type(tmax, ESP_RMAKER_UI_SLIDER);
    esp_rmaker_param_add_bounds(tmax, esp_rmaker_int(WATER_MIN_MINUTES), esp_rmaker_int(WATER_MAX_MINUTES),
                                esp_rmaker_int(5));
    esp_rmaker_device_add_param(dev, tmax);

    s_level = esp_rmaker_param_create(PARAM_LEVEL, "stlab.param.tank-level", esp_rmaker_str("Chua ro"), PROP_FLAG_READ);
    esp_rmaker_param_add_ui_type(s_level, ESP_RMAKER_UI_TEXT);
    esp_rmaker_device_add_param(dev, s_level);

    s_state = esp_rmaker_param_create(PARAM_STATE, "stlab.param.state", esp_rmaker_str(STATE_TEXT[WATER_ST_IDLE]),
                                      PROP_FLAG_READ);
    esp_rmaker_param_add_ui_type(s_state, ESP_RMAKER_UI_TEXT);
    esp_rmaker_device_add_param(dev, s_state);

    // Gia tri luu (NVS) cua 3 param persist -> dua vao logic (khong phu thuoc write_cb luc khoi dong)
    xSemaphoreTake(s_lock, portMAX_DELAY);
    load_persisted(irr, &s_in.irrigate_minutes, NULL);
    load_persisted(tmax, &s_in.tank_max_minutes, NULL);
    load_persisted(tank, NULL, &s_in.tank_mode);
    xSemaphoreGive(s_lock);

    s_clock = esp_rmaker_param_create(PARAM_CLOCK, "stlab.param.device-time", esp_rmaker_str("chua co gio (cho Internet)"),
                                      PROP_FLAG_READ);
    esp_rmaker_param_add_ui_type(s_clock, ESP_RMAKER_UI_TEXT);
    esp_rmaker_device_add_param(dev, s_clock);

    esp_rmaker_device_add_param(dev, esp_rmaker_param_create(PARAM_VER, "stlab.param.fw-version",
                                     esp_rmaker_str(ota_pull_current_version()), PROP_FLAG_READ));
    s_new = esp_rmaker_param_create(PARAM_NEW, "stlab.param.fw-latest", esp_rmaker_str("chua kiem"), PROP_FLAG_READ);
    esp_rmaker_param_add_ui_type(s_new, ESP_RMAKER_UI_TEXT);
    esp_rmaker_device_add_param(dev, s_new);
    esp_rmaker_param_t *upd = esp_rmaker_param_create(PARAM_UPD, "stlab.param.fw-update", esp_rmaker_bool(false),
                                                      PROP_FLAG_READ | PROP_FLAG_WRITE);
    esp_rmaker_param_add_ui_type(upd, ESP_RMAKER_UI_TRIGGER);
    esp_rmaker_device_add_param(dev, upd);
    ota_pull_init(ota_status_cb);

    esp_rmaker_node_add_device(node, dev);

    esp_rmaker_ota_enable_default();
    esp_rmaker_timezone_service_enable();
    esp_rmaker_schedule_enable();  // hen gio trong app: Power = On = tuoi, tu tat sau "Tuoi (phut)"
    esp_rmaker_system_serv_config_t sys = {
        .flags = SYSTEM_SERV_FLAGS_ALL, .reboot_seconds = 2, .reset_seconds = 2, .reset_reboot_seconds = 2};
    esp_rmaker_system_service_enable(&sys);

    esp_rmaker_start();
    s_ready = true;

    const esp_timer_create_args_t cargs = {.callback = clock_cb, .name = "clock_tick"};
    ESP_ERROR_CHECK(esp_timer_create(&cargs, &s_clock_tick));
    esp_timer_start_periodic(s_clock_tick, 60LL * 1000000);
    const esp_timer_create_args_t oargs = {.callback = ota_tick_cb, .name = "ota_tick"};
    ESP_ERROR_CHECK(esp_timer_create(&oargs, &s_ota_tick));
    esp_timer_start_periodic(s_ota_tick, OTA_CHECK_HOURS * 3600LL * 1000000);

    err = app_network_start(POP_TYPE_RANDOM);
    if (err != ESP_OK) {
        ESP_LOGE(TAG, "khong ket noi duoc Wi-Fi (%s) - relay giu nguyen theo logic", esp_err_to_name(err));
    } else {
        // app_network_start tra ve truoc khi Wi-Fi ket noi xong -> kiem ban moi lan dau sau 90 s
        static esp_timer_handle_t first;
        const esp_timer_create_args_t fargs = {.callback = ota_tick_cb, .name = "ota_first"};
        if (esp_timer_create(&fargs, &first) == ESP_OK) {
            esp_timer_start_once(first, 90LL * 1000000);
        }
    }
}
