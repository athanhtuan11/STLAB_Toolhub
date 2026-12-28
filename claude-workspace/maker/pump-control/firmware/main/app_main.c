// May bom dieu khien tu xa - ESP32-WROOM-32D + ESP RainMaker (app "ESP RainMaker" iOS/Android).
// 1 bom + 2 van thuong dong (van 1 len bon, van 2 tuoi vuon) + phao bon. Logic o water.c (test tren may tinh).
// Giao dien tren app (thiet bi "Máy bơm", chu tieng Viet co dau, xem PARAM_* ben duoi):
//   - nut chinh (primary) = TUOI VUON (toggle, KHONG luu -> co dien lai luon TAT)
//   - thoi gian tuoi, tu bom len bon, bom bon toi da: LUU qua mat dien bang NVS "stlab" (khoa ngan, khong dung PROP_FLAG_*)
//   - con lai, muc bon, trang thai, gio thiet bi, phien ban, ban moi (chi doc) + 2 nut kiem / cai firmware (ota_pull.c)
//   + Lich hen gio (Schedules) co san trong app.
// Ket noi Wi-Fi lan dau: app RainMaker -> Add device -> quet ma QR / Bluetooth (in log Serial).
// Nut BOOT (GPIO0): giu 3 s = xoa Wi-Fi, giu 10 s = reset nha may.
#include <stdio.h>
#include <string.h>
#include <time.h>

#include "esp_event.h"
#include "esp_system.h"
#include "esp_log.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/semphr.h"
#include "nvs.h"
#include "nvs_flash.h"

#include "esp_rmaker_core.h"
#include "esp_rmaker_ota.h"
#include "esp_rmaker_schedule.h"
#include "esp_rmaker_standard_params.h"
#include "esp_rmaker_standard_types.h"

#include "esp_rmaker_common_events.h"

#include "app_network.h"
#include "app_reset.h"

#include "ota_pull.h"
#include "pump.h"
#include "water.h"

#define RESET_BUTTON_GPIO GPIO_NUM_0   // nut BOOT tren bo DevKitC
#define WATER_TICK_MS     200          // chu ky water_step (<= 200 ms)

#define PARAM_POWER "Tưới cây"
#define PARAM_TANKBTN "Bơm nước lên bồn"
#define PARAM_IRRIGATE "Thời gian tưới (phút)"
#define PARAM_LEFT  "Còn lại (phút)"
#define PARAM_TANK  "Tự bơm lên bồn"
#define PARAM_TANKMAX "Bơm bồn tối đa (phút)"
#define PARAM_LEVEL "Mức bồn"
#define PARAM_STATE "Trạng thái"
#define PARAM_CLOCK "Giờ thiết bị"
#define PARAM_VER   "Phiên bản"
#define PARAM_NEW   "Bản mới"
#define PARAM_CHECK "Kiểm tra bản mới"
#define PARAM_UPD   "Cập nhật"
#define PARAM_REBOOT "Khởi động lại"
#define OTA_CHECK_HOURS 1
#define OTA_FIRST_CHECK_S 30  // kiem ban moi 30 s sau khi MQTT ket noi

// NVS cai dat (khoa <= 15 byte)
#define NVS_NS "stlab"
#define NVS_KEY_IRR "irr_min"
#define NVS_KEY_TANK "tank_on"
#define NVS_KEY_TMAX "tank_max"
#define NO_CLOCK_TEXT "chưa có giờ (chờ Internet)"

static const char *TAG = "app";

static esp_rmaker_param_t *s_power;
static esp_rmaker_param_t *s_tankbtn;
static esp_rmaker_param_t *s_irr;
static esp_rmaker_param_t *s_tank;
static esp_rmaker_param_t *s_tmax;
static esp_rmaker_param_t *s_check;
static esp_rmaker_param_t *s_upd;
static esp_rmaker_param_t *s_reboot;
static esp_timer_handle_t s_reboot_timer;

// Khoi dong lai sau 2 s (de kip bao len app); relay TAT truoc
static void reboot_cb(void *arg)
{
    relays_write(false, false, false);
    esp_restart();
}
static esp_rmaker_param_t *s_left;
static esp_rmaker_param_t *s_level;
static esp_rmaker_param_t *s_state;
static esp_rmaker_param_t *s_clock;
static esp_rmaker_param_t *s_new;
static esp_timer_handle_t s_water_tick;
static esp_timer_handle_t s_clock_tick;
static esp_timer_handle_t s_ota_tick;
static esp_timer_handle_t s_ota_first;
static char s_new_text[256] = "Chưa kiểm tra";  // chu "Bản mới" hien tai (de bao lai khi MQTT noi lai)
static char s_clock_text[64] = NO_CLOCK_TEXT;
static portMUX_TYPE s_txt_mux = portMUX_INITIALIZER_UNLOCKED;
static volatile int s_cur_state;  // water_status_t / water_level_t / phut con lai hien tai (cho dong bo)
static volatile int s_cur_level;
static volatile int s_cur_left;

static SemaphoreHandle_t s_lock;  // bao ve s_water + s_in (rmaker task / esp_timer task)
static water_t s_water;
static water_inputs_t s_in = {
    .irrigate_minutes = WATER_IRRIGATE_DEFAULT_MIN,
    .tank_max_minutes = WATER_TANK_MAX_DEFAULT_MIN,
};
static volatile bool s_ready;  // RainMaker da start -> moi duoc bao len app
static bool s_busy;  // co viec dang chay (cho nut cai firmware)
static bool s_tank_by_auto;  // nut "Bơm nước lên bồn" dang BAT do che do tu bom bat (khong phai khach bam)

static const char *const STATE_TEXT[] = {
    [WATER_ST_IDLE] = "Nghỉ",
    [WATER_ST_IRRIGATE] = "Đang tưới cây",
    [WATER_ST_TANK] = "Đang bơm lên bồn",
    [WATER_ST_SWITCH] = "Đang chuyển van",
    [WATER_ST_WAIT_VALVE] = "Đang mở van",
    [WATER_ST_FLOAT_FAULT] = "Lỗi phao – kiểm tra",
    [WATER_ST_TANK_FULL] = "Bồn đầy",
};

static const char *level_text(water_level_t l)
{
    return l == WATER_LEVEL_DRY ? "Cạn" : (l == WATER_LEVEL_FULL ? "Đầy" : "Chưa rõ");
}

// Cap nhat gia tri param (chua bao). Bao gop bang report_updated().
static void upd(esp_rmaker_param_t *p, esp_rmaker_param_val_t v)
{
    if (p) {
        esp_rmaker_param_update(p, v);
    }
}

static void report_updated(void)
{
    if (s_ready) {
        esp_rmaker_report_updated_params();
    }
}

static void set_new_text(const char *text)
{
    taskENTER_CRITICAL(&s_txt_mux);
    strlcpy(s_new_text, text, sizeof(s_new_text));
    taskEXIT_CRITICAL(&s_txt_mux);
}

static void ota_status_cb(const char *text)
{
    set_new_text(text);
    if (s_new) {
        esp_rmaker_param_update_and_report(s_new, esp_rmaker_str(text));
    }
}

static bool ota_work_cb(void)
{
    xSemaphoreTake(s_lock, portMAX_DELAY);
    bool busy = s_busy;
    xSemaphoreGive(s_lock);
    return busy;
}

static void ota_tick_cb(void *arg)
{
    ota_pull_check_async(false);  // chi kiem, khong tu cai
}

static void clock_cb(void *arg)
{
    time_t now = time(NULL);
    struct tm t;
    localtime_r(&now, &t);
    char buf[64];
    if (t.tm_year < (2024 - 1900)) {
        snprintf(buf, sizeof(buf), NO_CLOCK_TEXT);
    } else {
        strftime(buf, sizeof(buf), "%H:%M %d/%m/%Y", &t);
    }
    taskENTER_CRITICAL(&s_txt_mux);
    strlcpy(s_clock_text, buf, sizeof(s_clock_text));
    taskEXIT_CRITICAL(&s_txt_mux);
    if (s_clock) {
        esp_rmaker_param_update_and_report(s_clock, esp_rmaker_str(buf));
    }
}

// Bao lai TOAN BO param chi doc + trang thai hien tai (khi MQTT ket noi / noi lai)
static void sync_all(void)
{
    char buf[256];
    xSemaphoreTake(s_lock, portMAX_DELAY);
    water_inputs_t in = s_in;
    xSemaphoreGive(s_lock);
    upd(s_state, esp_rmaker_str(STATE_TEXT[s_cur_state]));
    upd(s_level, esp_rmaker_str(level_text((water_level_t)s_cur_level)));
    upd(s_left, esp_rmaker_int(s_cur_left));
    taskENTER_CRITICAL(&s_txt_mux);
    strlcpy(buf, s_clock_text, sizeof(buf));
    taskEXIT_CRITICAL(&s_txt_mux);
    upd(s_clock, esp_rmaker_str(buf));
    taskENTER_CRITICAL(&s_txt_mux);
    strlcpy(buf, s_new_text, sizeof(buf));
    taskEXIT_CRITICAL(&s_txt_mux);
    upd(s_new, esp_rmaker_str(buf));
    upd(s_power, esp_rmaker_bool(in.irrigate_req));
    upd(s_tankbtn, esp_rmaker_bool(in.tank_req));
    upd(s_tank, esp_rmaker_bool(in.tank_mode));
    upd(s_irr, esp_rmaker_int(in.irrigate_minutes));
    upd(s_tmax, esp_rmaker_int(in.tank_max_minutes));
    upd(s_check, esp_rmaker_bool(false));
    upd(s_upd, esp_rmaker_bool(false));
    esp_rmaker_report_updated_params();
}

// ---- Den (thiet bi rieng tren app; relay GPIO27; mat dien co lai = TAT) ----
static esp_rmaker_param_t *s_light;
static bool s_light_on;

static esp_err_t light_cb(const esp_rmaker_device_t *device, const esp_rmaker_param_t *param,
                          const esp_rmaker_param_val_t val, void *priv_data, esp_rmaker_write_ctx_t *ctx)
{
    if (param == s_light) {
        s_light_on = val.val.b;
        light_write(s_light_on);
        ESP_LOGI(TAG, "den %s tu %s", s_light_on ? "BAT" : "TAT", esp_rmaker_device_cb_src_to_str(ctx->src));
        esp_rmaker_param_update_and_report(param, val);
    }
    return ESP_OK;
}

static void mqtt_event_handler(void *arg, esp_event_base_t base, int32_t id, void *data)
{
    if (!s_ready) {
        return;
    }
    ESP_LOGI(TAG, "MQTT ket noi -> dong bo app, kiem ban moi sau %d s", OTA_FIRST_CHECK_S);
    sync_all();
    if (s_light) {
        esp_rmaker_param_update_and_report(s_light, esp_rmaker_bool(s_light_on));
    }
    if (s_ota_first) {
        esp_timer_stop(s_ota_first);
        esp_timer_start_once(s_ota_first, OTA_FIRST_CHECK_S * 1000000LL);
    }
}

// NVS: doc/ghi cai dat
static void settings_load(int *irr, bool *tank, int *tmax)
{
    *irr = WATER_IRRIGATE_DEFAULT_MIN;
    *tank = false;
    *tmax = WATER_TANK_MAX_DEFAULT_MIN;
    nvs_handle_t h;
    if (nvs_open(NVS_NS, NVS_READONLY, &h) != ESP_OK) {
        return;  // chua co -> mac dinh
    }
    int32_t v;
    uint8_t b;
    if (nvs_get_i32(h, NVS_KEY_IRR, &v) == ESP_OK && v >= WATER_MIN_MINUTES && v <= WATER_MAX_MINUTES) {
        *irr = v;
    }
    if (nvs_get_u8(h, NVS_KEY_TANK, &b) == ESP_OK) {
        *tank = b != 0;
    }
    if (nvs_get_i32(h, NVS_KEY_TMAX, &v) == ESP_OK && v >= WATER_MIN_MINUTES && v <= WATER_MAX_MINUTES) {
        *tmax = v;
    }
    nvs_close(h);
}

static void settings_save_i32(const char *key, int32_t v)
{
    nvs_handle_t h;
    if (nvs_open(NVS_NS, NVS_READWRITE, &h) == ESP_OK) {
        nvs_set_i32(h, key, v);
        nvs_commit(h);
        nvs_close(h);
    } else {
        ESP_LOGW(TAG, "khong luu duoc %s", key);
    }
}

static void settings_save_u8(const char *key, uint8_t v)
{
    nvs_handle_t h;
    if (nvs_open(NVS_NS, NVS_READWRITE, &h) == ESP_OK) {
        nvs_set_u8(h, key, v);
        nvs_commit(h);
        nvs_close(h);
    } else {
        ESP_LOGW(TAG, "khong luu duoc %s", key);
    }
}

static void alert_fmt(const char *fmt, int v)
{
    char msg[160];
    snprintf(msg, sizeof(msg), fmt, v);
    esp_rmaker_raise_alert(msg);
}

// Chay moi WATER_TICK_MS: doc phao -> water_step -> ghi 3 relay -> bao app khi doi
static void water_tick_cb(void *arg)
{
    static water_status_t last_status = (water_status_t)-1;
    static water_level_t last_level = (water_level_t)-1;
    static int last_left = -1;
    static int left_ticks;

    xSemaphoreTake(s_lock, portMAX_DELAY);
    water_inputs_t in = s_in;
    in.float_dry = float_read_dry();
    in.block_new = ota_pull_installing();
    uint32_t now = (uint32_t)(esp_timer_get_time() / 1000);
    water_outputs_t o = water_step(&s_water, now, &in);
    relays_write(o.pump, o.valve1, o.valve2);
    if (o.events & (WATER_EV_IRRIGATE_DONE | WATER_EV_IRRIGATE_BLOCKED)) {
        s_in.irrigate_req = false;  // tuoi da xong / bi tu choi -> yeu cau ve Off
    }
    if (o.events & (WATER_EV_TANK_DONE | WATER_EV_TANK_REFUSED_FULL | WATER_EV_FLOAT_FAULT)) {
        s_in.tank_req = false;  // nut bom bon ve TAT
        s_tank_by_auto = false;
    }
    bool tank_mirror = false;
    if (o.tanking && !s_in.tank_req && !s_in.irrigate_req) {
        s_in.tank_req = true;  // tu bom dang chay -> nut "Bơm nước lên bồn" hien BAT
        s_tank_by_auto = true;
        tank_mirror = true;
    }
    bool tank_btn_off = (o.events & (WATER_EV_TANK_DONE | WATER_EV_TANK_REFUSED_FULL | WATER_EV_FLOAT_FAULT)) != 0;
    s_busy = o.irrigating || o.tanking || o.pump;
    xSemaphoreGive(s_lock);

    s_cur_state = o.status;
    s_cur_level = o.level;
    s_cur_left = o.irrigate_left_min;

    if (!s_ready) {
        return;  // relay da ghi o tren; bao app sau khi esp_rmaker_start
    }
    bool dirty = false;
    if (o.events & WATER_EV_IRRIGATE_DONE) {
        ESP_LOGI(TAG, "tuoi xong");
        alert_fmt("Đã tưới xong (hết %d phút)", in.irrigate_minutes);
    }
    if (o.events & WATER_EV_FLOAT_FAULT) {
        ESP_LOGW(TAG, "loi phao: bom bon qua gioi han");
        alert_fmt("Bồn không báo đầy sau %d phút – kiểm tra phao", in.tank_max_minutes);
    }
    if (o.events & (WATER_EV_IRRIGATE_DONE | WATER_EV_IRRIGATE_BLOCKED)) {
        upd(s_power, esp_rmaker_bool(false));
        dirty = true;
    }
    if (o.events & WATER_EV_TANK_REFUSED_FULL) {
        esp_rmaker_raise_alert("Bồn đã đầy");
    }
    if (tank_btn_off || tank_mirror) {
        upd(s_tankbtn, esp_rmaker_bool(tank_mirror && !tank_btn_off));
        dirty = true;
    }
    if (o.events & WATER_EV_IRRIGATE_BLOCKED) {
        ota_status_cb("Đang cập nhật firmware – chưa tưới được");
    }
    if (o.status != last_status) {
        last_status = o.status;
        ESP_LOGI(TAG, "trang thai: %d (bom=%d van1=%d van2=%d)", (int)o.status, o.pump, o.valve1, o.valve2);
        upd(s_state, esp_rmaker_str(STATE_TEXT[o.status]));
        dirty = true;
    }
    if (o.level != last_level) {
        last_level = o.level;
        upd(s_level, esp_rmaker_str(level_text(o.level)));
        dirty = true;
    }
    // "Con lai": khi doi (bat dau/ket thuc/moi phut) + nhac lai moi 30 s khi dang tuoi
    left_ticks++;
    if (o.irrigate_left_min != last_left || (o.irrigate_left_min > 0 && left_ticks >= 30000 / WATER_TICK_MS)) {
        last_left = o.irrigate_left_min;
        left_ticks = 0;
        upd(s_left, esp_rmaker_int(o.irrigate_left_min));
        dirty = true;
    }
    if (dirty) {
        report_updated();  // gop cac param doi trong cung 1 tick thanh 1 lan bao
    }
}

static esp_err_t write_cb(const esp_rmaker_device_t *device, const esp_rmaker_param_t *param,
                          const esp_rmaker_param_val_t val, void *priv_data, esp_rmaker_write_ctx_t *ctx)
{
    const char *name = esp_rmaker_param_get_name(param);
    if (strcmp(name, PARAM_POWER) == 0) {
        ESP_LOGI(TAG, "lenh TUOI %s tu %s", val.val.b ? "BAT" : "TAT", esp_rmaker_device_cb_src_to_str(ctx->src));
        xSemaphoreTake(s_lock, portMAX_DELAY);
        s_in.irrigate_req = val.val.b;
        bool tank_was = s_in.tank_req;
        if (val.val.b) {
            s_in.tank_req = false;  // 2 nut loai tru nhau
        }
        xSemaphoreGive(s_lock);
        esp_rmaker_param_update(param, val);
        if (val.val.b && tank_was) {
            upd(s_tankbtn, esp_rmaker_bool(false));
        }
        esp_rmaker_report_updated_params();
    } else if (strcmp(name, PARAM_TANKBTN) == 0) {
        ESP_LOGI(TAG, "lenh BOM BON %s tu %s", val.val.b ? "BAT" : "TAT", esp_rmaker_device_cb_src_to_str(ctx->src));
        xSemaphoreTake(s_lock, portMAX_DELAY);
        bool irr_was = s_in.irrigate_req;
        bool mode_was = s_in.tank_mode;
        bool ok = water_press_tank(&s_water, &s_in, val.val.b);
        if (ok) {
            s_tank_by_auto = false;  // khach bam tay -> tu do la lenh tay
        }
        bool mode_off = mode_was && !s_in.tank_mode;
        xSemaphoreGive(s_lock);
        if (!ok) {
            esp_rmaker_raise_alert("Bồn đã đầy – vẫn tưới tiếp");
            esp_rmaker_param_update_and_report(param, esp_rmaker_bool(false));
            return ESP_OK;
        }
        esp_rmaker_param_update(param, val);
        if (val.val.b && irr_was) {
            upd(s_power, esp_rmaker_bool(false));
        }
        if (mode_off) {
            settings_save_u8(NVS_KEY_TANK, 0);
            upd(s_tank, esp_rmaker_bool(false));
        }
        esp_rmaker_report_updated_params();
    } else if (strcmp(name, PARAM_IRRIGATE) == 0 || strcmp(name, PARAM_TANKMAX) == 0) {
        int m = val.val.i;
        if (m < WATER_MIN_MINUTES) {
            m = WATER_MIN_MINUTES;
        } else if (m > WATER_MAX_MINUTES) {
            m = WATER_MAX_MINUTES;
        }
        bool is_irr = strcmp(name, PARAM_IRRIGATE) == 0;
        xSemaphoreTake(s_lock, portMAX_DELAY);
        if (is_irr) {
            s_in.irrigate_minutes = m;
        } else {
            s_in.tank_max_minutes = m;
        }
        xSemaphoreGive(s_lock);
        settings_save_i32(is_irr ? NVS_KEY_IRR : NVS_KEY_TMAX, m);
        esp_rmaker_param_update_and_report(param, esp_rmaker_int(m));  // gia tri sau khi kep
    } else if (strcmp(name, PARAM_TANK) == 0) {
        xSemaphoreTake(s_lock, portMAX_DELAY);
        s_in.tank_mode = val.val.b;
        // Tat che do tu bom -> dung luon lan bom ma che do tu dong da bat (Tuan 2026-12-28: nut van ON la loi)
        bool stop_auto = !val.val.b && s_tank_by_auto && s_in.tank_req;
        if (stop_auto) {
            s_in.tank_req = false;
            s_tank_by_auto = false;
        }
        xSemaphoreGive(s_lock);
        settings_save_u8(NVS_KEY_TANK, val.val.b ? 1 : 0);  // mat dien co lai van giu che do
        esp_rmaker_param_update(param, val);
        if (stop_auto) {
            upd(s_tankbtn, esp_rmaker_bool(false));
        }
        esp_rmaker_report_updated_params();
    } else if (strcmp(name, PARAM_CHECK) == 0) {
        if (val.val.b) {
            ota_pull_check_async(true);  // dang kiem/tai -> bo qua
        }
        esp_rmaker_param_update_and_report(param, esp_rmaker_bool(false));
    } else if (strcmp(name, PARAM_REBOOT) == 0) {
        if (val.val.b) {
            if (ota_pull_installing()) {
                esp_rmaker_raise_alert("Đang tải bản mới – chưa khởi động lại được");
            } else if (ota_work_cb()) {
                esp_rmaker_raise_alert("Đang tưới/bơm – tắt rồi bấm Khởi động lại");  // khong ngat giua luc bom
            } else if (!s_reboot_timer) {
                const esp_timer_create_args_t a = {.callback = reboot_cb, .name = "reboot"};
                if (esp_timer_create(&a, &s_reboot_timer) == ESP_OK) {
                    ESP_LOGW(TAG, "khoi dong lai theo lenh app sau 2 s");
                    esp_timer_start_once(s_reboot_timer, 2000LL * 1000);
                }
            }
        }
        esp_rmaker_param_update_and_report(param, esp_rmaker_bool(false));
    } else if (strcmp(name, PARAM_UPD) == 0) {
        if (val.val.b) {
            if (ota_pull_installing()) {
                // dang tai -> bo qua lan bam
            } else if (ota_work_cb()) {
                ota_status_cb("Đang tưới/bơm – tắt rồi bấm Cập nhật lại");  // khong ngat giua luc bom
            } else {
                ota_pull_update_async();
            }
        }
        esp_rmaker_param_update_and_report(param, esp_rmaker_bool(false));
    }
    return ESP_OK;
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

    int set_irr, set_tmax;
    bool set_tank;
    settings_load(&set_irr, &set_tank, &set_tmax);
    xSemaphoreTake(s_lock, portMAX_DELAY);
    s_in.irrigate_minutes = set_irr;
    s_in.tank_mode = set_tank;
    s_in.tank_max_minutes = set_tmax;
    xSemaphoreGive(s_lock);
    char note[256];
    if (ota_pull_boot_note(note, sizeof(note))) {
        strlcpy(s_new_text, note, sizeof(s_new_text));
    }

    app_network_init();

    esp_rmaker_config_t cfg = {.enable_time_sync = true};  // SNTP: lich hen gio can gio dung
    esp_rmaker_node_t *node = esp_rmaker_node_init(&cfg, "STLab Máy bơm", "Pump");
    if (!node) {
        ESP_LOGE(TAG, "khong khoi tao duoc RainMaker node");
        abort();
    }

    esp_rmaker_device_t *dev = esp_rmaker_device_create("Máy bơm", ESP_RMAKER_DEVICE_SWITCH, NULL);
    esp_rmaker_device_add_cb(dev, write_cb, NULL);
    esp_rmaker_device_add_param(dev, esp_rmaker_name_param_create(ESP_RMAKER_DEF_NAME_PARAM, "Máy bơm"));

    // Nut chinh = TUOI VUON. KHONG luu -> sau mat dien luon TAT (quyet dinh Tuan)
    s_power = esp_rmaker_param_create(PARAM_POWER, ESP_RMAKER_PARAM_POWER, esp_rmaker_bool(false),
                                      PROP_FLAG_READ | PROP_FLAG_WRITE);
    esp_rmaker_param_add_ui_type(s_power, ESP_RMAKER_UI_TOGGLE);
    esp_rmaker_device_add_param(dev, s_power);
    esp_rmaker_device_assign_primary_param(dev, s_power);

    s_tankbtn = esp_rmaker_param_create(PARAM_TANKBTN, "stlab.param.tank-pump", esp_rmaker_bool(false),
                                        PROP_FLAG_READ | PROP_FLAG_WRITE);
    esp_rmaker_param_add_ui_type(s_tankbtn, ESP_RMAKER_UI_TOGGLE);
    esp_rmaker_device_add_param(dev, s_tankbtn);

    esp_rmaker_param_t *irr = esp_rmaker_param_create(PARAM_IRRIGATE, "stlab.param.irrigate-minutes",
                                                      esp_rmaker_int(set_irr), PROP_FLAG_READ | PROP_FLAG_WRITE);
    s_irr = irr;
    esp_rmaker_param_add_ui_type(irr, ESP_RMAKER_UI_SLIDER);
    esp_rmaker_param_add_bounds(irr, esp_rmaker_int(WATER_MIN_MINUTES), esp_rmaker_int(WATER_MAX_MINUTES),
                                esp_rmaker_int(1));
    esp_rmaker_device_add_param(dev, irr);

    s_left = esp_rmaker_param_create(PARAM_LEFT, "stlab.param.minutes-left", esp_rmaker_int(0), PROP_FLAG_READ);
    esp_rmaker_param_add_ui_type(s_left, ESP_RMAKER_UI_TEXT);
    esp_rmaker_device_add_param(dev, s_left);

    esp_rmaker_param_t *tank = esp_rmaker_param_create(PARAM_TANK, "stlab.param.tank-auto", esp_rmaker_bool(set_tank),
                                                       PROP_FLAG_READ | PROP_FLAG_WRITE);
    s_tank = tank;
    esp_rmaker_param_add_ui_type(tank, ESP_RMAKER_UI_TOGGLE);
    esp_rmaker_device_add_param(dev, tank);

    esp_rmaker_param_t *tmax = esp_rmaker_param_create(PARAM_TANKMAX, "stlab.param.tank-max-minutes",
                                                       esp_rmaker_int(set_tmax), PROP_FLAG_READ | PROP_FLAG_WRITE);
    s_tmax = tmax;
    esp_rmaker_param_add_ui_type(tmax, ESP_RMAKER_UI_SLIDER);
    esp_rmaker_param_add_bounds(tmax, esp_rmaker_int(WATER_MIN_MINUTES), esp_rmaker_int(WATER_MAX_MINUTES),
                                esp_rmaker_int(1));
    esp_rmaker_device_add_param(dev, tmax);

    s_level = esp_rmaker_param_create(PARAM_LEVEL, "stlab.param.tank-level", esp_rmaker_str("Chưa rõ"), PROP_FLAG_READ);
    esp_rmaker_param_add_ui_type(s_level, ESP_RMAKER_UI_TEXT);
    esp_rmaker_device_add_param(dev, s_level);

    s_state = esp_rmaker_param_create(PARAM_STATE, "stlab.param.state", esp_rmaker_str(STATE_TEXT[WATER_ST_IDLE]),
                                      PROP_FLAG_READ);
    esp_rmaker_param_add_ui_type(s_state, ESP_RMAKER_UI_TEXT);
    esp_rmaker_device_add_param(dev, s_state);

    s_clock = esp_rmaker_param_create(PARAM_CLOCK, "stlab.param.device-time", esp_rmaker_str(NO_CLOCK_TEXT),
                                      PROP_FLAG_READ);
    esp_rmaker_param_add_ui_type(s_clock, ESP_RMAKER_UI_TEXT);
    esp_rmaker_device_add_param(dev, s_clock);

    esp_rmaker_device_add_param(dev, esp_rmaker_param_create(PARAM_VER, "stlab.param.fw-version",
                                     esp_rmaker_str(ota_pull_current_version()), PROP_FLAG_READ));
    s_new = esp_rmaker_param_create(PARAM_NEW, "stlab.param.fw-latest", esp_rmaker_str(s_new_text), PROP_FLAG_READ);
    esp_rmaker_param_add_ui_type(s_new, ESP_RMAKER_UI_TEXT);
    esp_rmaker_device_add_param(dev, s_new);
    s_check = esp_rmaker_param_create(PARAM_CHECK, "stlab.param.fw-check", esp_rmaker_bool(false),
                                      PROP_FLAG_READ | PROP_FLAG_WRITE);
    esp_rmaker_param_add_ui_type(s_check, ESP_RMAKER_UI_TRIGGER);
    esp_rmaker_device_add_param(dev, s_check);
    s_upd = esp_rmaker_param_create(PARAM_UPD, "stlab.param.fw-update", esp_rmaker_bool(false),
                                    PROP_FLAG_READ | PROP_FLAG_WRITE);
    esp_rmaker_param_add_ui_type(s_upd, ESP_RMAKER_UI_TRIGGER);
    esp_rmaker_device_add_param(dev, s_upd);
    s_reboot = esp_rmaker_param_create(PARAM_REBOOT, "stlab.param.reboot", esp_rmaker_bool(false),
                                       PROP_FLAG_READ | PROP_FLAG_WRITE);
    esp_rmaker_param_add_ui_type(s_reboot, ESP_RMAKER_UI_TRIGGER);
    esp_rmaker_device_add_param(dev, s_reboot);
    ota_pull_init(ota_status_cb, ota_work_cb);

    esp_rmaker_node_add_device(node, dev);

    esp_rmaker_device_t *light = esp_rmaker_device_create("Đèn", ESP_RMAKER_DEVICE_LIGHTBULB, NULL);
    esp_rmaker_device_add_cb(light, light_cb, NULL);
    esp_rmaker_device_add_param(light, esp_rmaker_name_param_create(ESP_RMAKER_DEF_NAME_PARAM, "Đèn trụ + hắt"));
    s_light = esp_rmaker_param_create("Bật/Tắt", ESP_RMAKER_PARAM_POWER, esp_rmaker_bool(false),
                                      PROP_FLAG_READ | PROP_FLAG_WRITE);  // khong luu: mat dien co lai = TAT
    esp_rmaker_param_add_ui_type(s_light, ESP_RMAKER_UI_TOGGLE);
    esp_rmaker_device_add_param(light, s_light);
    esp_rmaker_device_assign_primary_param(light, s_light);
    esp_rmaker_node_add_device(node, light);

    esp_rmaker_ota_enable_default();
    esp_rmaker_timezone_service_enable();
    esp_rmaker_schedule_enable();  // hen gio trong app: nut chinh = On = tuoi, tu tat sau thoi gian tuoi
    esp_rmaker_system_serv_config_t sys = {
        .flags = SYSTEM_SERV_FLAGS_ALL, .reboot_seconds = 2, .reset_seconds = 2, .reset_reboot_seconds = 2};
    esp_rmaker_system_service_enable(&sys);

    const esp_timer_create_args_t fargs = {.callback = ota_tick_cb, .name = "ota_first"};
    ESP_ERROR_CHECK(esp_timer_create(&fargs, &s_ota_first));
    ESP_ERROR_CHECK(esp_event_handler_register(RMAKER_COMMON_EVENT, RMAKER_MQTT_EVENT_CONNECTED, mqtt_event_handler, NULL));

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
    }
}
