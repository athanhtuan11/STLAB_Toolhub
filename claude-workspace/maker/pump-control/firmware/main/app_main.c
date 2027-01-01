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
#include "esp_rmaker_work_queue.h"
#include "esp_wifi.h"

#include "app_network.h"
#include "app_reset.h"

#include "diag.h"
#include "light_auto.h"
#include "net_test.h"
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
#define PARAM_LT_AUTO "Tự bật theo giờ"
#define PARAM_LT_ON "Giờ bật"
#define PARAM_LT_OFF "Giờ tắt"
#define PARAM_BOOT "Lần khởi động"
#define PARAM_PANIC "Lỗi gần nhất"
#define PARAM_LOG "Nhật ký thô"   // cho ky thuat / pull_log.py
#define LOG_ROWS 12               // so dong de doc tren app, moi su kien 1 dong
#define PARAM_HEALTH "Sức khỏe"
#define PARAM_NET "Đo phản hồi"
#define PARAM_NETRES "Kết quả phản hồi"
#define LOG_QUIET_MS 3000      // cho 3 s khong co su kien moi roi moi gui nhat ky (goi nang, khong chen vao luc bao lenh)
#define LOG_MIN_GAP_MS 15000   // day nhat ky len app khong day hon 15 s (han muc MQTT cua RainMaker)
#define HEALTH_EVERY_MIN 5
#define OTA_CHECK_HOURS 1
#define OTA_FIRST_CHECK_S 30  // kiem ban moi 30 s sau khi MQTT ket noi

// NVS cai dat (khoa <= 15 byte)
#define NVS_NS "stlab"
#define NVS_KEY_IRR "irr_min"
#define NVS_KEY_TANK "tank_on"
#define NVS_KEY_TMAX "tank_max"
#define NVS_KEY_LT_AUTO "lt_auto"
#define NVS_KEY_LT_ON "lt_on"
#define NVS_KEY_LT_OFF "lt_off"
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
    diag_event("khoi dong lai theo lenh app");
    relays_write(false, false, false);
    esp_restart();
}
static esp_rmaker_param_t *s_left;
static esp_rmaker_param_t *s_level;
static esp_rmaker_param_t *s_state;
static esp_rmaker_param_t *s_clock;
static esp_rmaker_param_t *s_new;
static esp_rmaker_param_t *s_boot, *s_panic, *s_log, *s_health;  // thiet bi "Nhật ký"
static esp_rmaker_param_t *s_row[LOG_ROWS];
static esp_rmaker_param_t *s_net, *s_netres;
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

// ---- Bao len app: CHI chay trong work queue cua RainMaker ----
// Ly do (1.5.2): esp_rmaker_param_update() free() chuoi cu khong khoa, bo dem JSON cung dung chung; truoc day goi tu 4 task
// (esp_timer, sys_evt, ota_pull, mqtt) -> co the doc vung nho da free. Ngoai ra MQTT publish co the cho mang nhieu giay,
// goi thang trong timer 200 ms thi dung ca viec doc phao / tat bom.
// Task khac chi dat co REP_*; gia tri lay luc bao (moi nhat), co gop lai nen khong mat.
#define REP_STATE 0x0001u
#define REP_LEVEL 0x0002u
#define REP_LEFT 0x0004u
#define REP_BUTTONS 0x0008u  // 2 nut tuoi / bom bon theo s_in
#define REP_NEW 0x0010u
#define REP_CLOCK 0x0020u
#define REP_LOG 0x0040u
#define REP_HEALTH 0x0080u
#define REP_SYNC 0x0100u     // toan bo (MQTT vua noi)
#define REP_FLUSH 0x0200u    // param da update san, chi can gui
#define REP_AL_IRR_DONE 0x0400u
#define REP_AL_FLOAT 0x0800u
#define REP_AL_FULL 0x1000u
#define REP_AL_FULL_KEEP 0x2000u
#define REP_AL_OTA 0x4000u
#define REP_AL_BUSY 0x8000u
#define REP_LIGHT 0x10000u    // den + cai dat gio den
#define REP_AL_LTIME 0x20000u
#define REP_NET 0x40000u      // chu ket qua do phan hoi
#define REP_NET_SEND 0x80000u // nhu REP_NET + bam gio gui goi

static uint32_t s_rep;
static bool s_rep_queued;
static void report_work(void *arg);

static void post(uint32_t bits)
{
    taskENTER_CRITICAL(&s_txt_mux);
    s_rep |= bits;
    bool add = s_ready && s_rep && !s_rep_queued;
    if (add) {
        s_rep_queued = true;
    }
    taskEXIT_CRITICAL(&s_txt_mux);
    if (add && esp_rmaker_work_queue_add_task(report_work, NULL) != ESP_OK) {
        taskENTER_CRITICAL(&s_txt_mux);
        s_rep_queued = false;  // hang doi day -> tick sau goi post(0) thu lai
        taskEXIT_CRITICAL(&s_txt_mux);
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
    post(REP_NEW);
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
    net_fast_wifi();  // vua cai Wi-Fi qua Bluetooth: luc do chua bat duoc -> thu lai moi phut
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
    static int minutes;
    post(REP_CLOCK | (++minutes % HEALTH_EVERY_MIN == 0 ? REP_HEALTH : 0));
}

static void alert_fmt(const char *fmt, int v)
{
    char msg[160];
    snprintf(msg, sizeof(msg), fmt, v);
    esp_rmaker_raise_alert(msg);
}

// ---- Den (thiet bi rieng tren app; relay GPIO27) ----
// Mat dien co lai = TAT, tru khi bat "Tự bật theo giờ" va dang trong gio sang (light_auto.c).
static esp_rmaker_param_t *s_light, *s_lt_auto, *s_lt_on, *s_lt_off;
static bool s_light_on;            // s_light_on + s_la: giu s_lock khi doc / ghi
static light_auto_t s_la;
static esp_timer_handle_t s_light_tick;

static void fmt_hhmm(char *buf, size_t n, int min)
{
    snprintf(buf, n, "%02d:%02d", (min / 60) % 24, min % 60);
}

static void light_tick_cb(void *arg)
{
    time_t now = time(NULL);
    struct tm t;
    localtime_r(&now, &t);
    xSemaphoreTake(s_lock, portMAX_DELAY);
    light_action_t a = light_auto_step(&s_la, t.tm_year >= (2024 - 1900), t.tm_hour * 60 + t.tm_min);
    bool want = a == LIGHT_TURN_ON;
    bool change = a != LIGHT_KEEP && want != s_light_on;
    if (change) {
        s_light_on = want;
        diag_event("DEN=%d theo gio", want);
        light_write(want);
    }
    xSemaphoreGive(s_lock);
    if (change) {
        post(REP_LIGHT);
    }
}

// Chay trong work queue: gop moi thu da doi thanh 1 lan bao
static void report_work(void *arg)
{
    static char buf[1200];  // chi task nay dung
    taskENTER_CRITICAL(&s_txt_mux);
    uint32_t b = s_rep;
    s_rep = 0;
    s_rep_queued = false;
    taskEXIT_CRITICAL(&s_txt_mux);
    if (b & REP_SYNC) {
        b |= REP_STATE | REP_LEVEL | REP_LEFT | REP_BUTTONS | REP_NEW | REP_CLOCK | REP_LOG | REP_HEALTH | REP_LIGHT | REP_NET;
    }
    xSemaphoreTake(s_lock, portMAX_DELAY);
    water_inputs_t in = s_in;
    light_auto_t la = s_la;
    bool light_on = s_light_on;
    xSemaphoreGive(s_lock);

    if (b & REP_AL_IRR_DONE) {
        alert_fmt("Đã tưới xong (hết %d phút)", in.irrigate_minutes);
    }
    if (b & REP_AL_FLOAT) {
        alert_fmt("Bồn không báo đầy sau %d phút – kiểm tra phao", in.tank_max_minutes);
    }
    if (b & REP_AL_FULL) {
        esp_rmaker_raise_alert("Bồn đã đầy");
    }
    if (b & REP_AL_FULL_KEEP) {
        esp_rmaker_raise_alert("Bồn đã đầy – vẫn tưới tiếp");
    }
    if (b & REP_AL_OTA) {
        esp_rmaker_raise_alert("Đang tải bản mới – chưa khởi động lại được");
    }
    if (b & REP_AL_BUSY) {
        esp_rmaker_raise_alert("Đang tưới/bơm – tắt rồi bấm Khởi động lại");  // khong ngat giua luc bom
    }

    if (b & REP_AL_LTIME) {
        esp_rmaker_raise_alert("Giờ đèn không đúng – nhập dạng 18:30");
    }

    if (b & REP_LIGHT) {
        upd(s_light, esp_rmaker_bool(light_on));
        upd(s_lt_auto, esp_rmaker_bool(la.enabled));
        fmt_hhmm(buf, sizeof(buf), la.on_min);
        upd(s_lt_on, esp_rmaker_str(buf));
        fmt_hhmm(buf, sizeof(buf), la.off_min);
        upd(s_lt_off, esp_rmaker_str(buf));
    }
    if (b & REP_STATE) {
        upd(s_state, esp_rmaker_str(STATE_TEXT[s_cur_state]));
    }
    if (b & REP_LEVEL) {
        upd(s_level, esp_rmaker_str(level_text((water_level_t)s_cur_level)));
    }
    if (b & REP_LEFT) {
        upd(s_left, esp_rmaker_int(s_cur_left));
    }
    if (b & REP_BUTTONS) {
        upd(s_power, esp_rmaker_bool(in.irrigate_req));
        upd(s_tankbtn, esp_rmaker_bool(in.tank_req));
    }
    if (b & REP_CLOCK) {
        taskENTER_CRITICAL(&s_txt_mux);
        strlcpy(buf, s_clock_text, sizeof(buf));
        taskEXIT_CRITICAL(&s_txt_mux);
        upd(s_clock, esp_rmaker_str(buf));
    }
    if (b & REP_NEW) {
        taskENTER_CRITICAL(&s_txt_mux);
        strlcpy(buf, s_new_text, sizeof(buf));
        taskEXIT_CRITICAL(&s_txt_mux);
        upd(s_new, esp_rmaker_str(buf));
    }
    if (b & REP_LOG) {
        diag_rows_begin();
        for (int i = 0; i < LOG_ROWS; i++) {
            diag_row_text(i, buf, sizeof(buf));
            upd(s_row[i], esp_rmaker_str(buf));
        }
        diag_log_text(buf, sizeof(buf));
        upd(s_log, esp_rmaker_str(buf));
    }
    if (b & REP_HEALTH) {
        diag_health_text(buf, sizeof(buf));
        upd(s_health, esp_rmaker_str(buf));
    }
    if (b & REP_SYNC) {
        upd(s_tank, esp_rmaker_bool(in.tank_mode));
        upd(s_irr, esp_rmaker_int(in.irrigate_minutes));
        upd(s_tmax, esp_rmaker_int(in.tank_max_minutes));
        upd(s_check, esp_rmaker_bool(false));
        upd(s_upd, esp_rmaker_bool(false));
        diag_boot_text(buf, sizeof(buf));
        upd(s_boot, esp_rmaker_str(buf));
        diag_panic_text(buf, sizeof(buf));
        upd(s_panic, esp_rmaker_str(buf));
    }
    if (b & (REP_NET | REP_NET_SEND)) {
        net_test_text(buf, sizeof(buf));
        upd(s_netres, esp_rmaker_str(buf));
        upd(s_net, esp_rmaker_bool(false));
    }
    if (b & REP_NET_SEND) {
        net_test_sent();
    }
    if (b) {
        esp_rmaker_report_updated_params();
    }
}

static void settings_save_i32(const char *key, int32_t v);
static void settings_save_u8(const char *key, uint8_t v);

static esp_err_t light_cb(const esp_rmaker_device_t *device, const esp_rmaker_param_t *param,
                          const esp_rmaker_param_val_t val, void *priv_data, esp_rmaker_write_ctx_t *ctx)
{
    if (param == s_light) {
        xSemaphoreTake(s_lock, portMAX_DELAY);
        s_light_on = val.val.b;
        diag_event("DEN=%d tu %s", val.val.b, esp_rmaker_device_cb_src_to_str(ctx->src));
        light_write(val.val.b);
        xSemaphoreGive(s_lock);
        ESP_LOGI(TAG, "den %s tu %s", val.val.b ? "BAT" : "TAT", esp_rmaker_device_cb_src_to_str(ctx->src));
        esp_rmaker_param_update(param, val);
        post(REP_FLUSH);
    } else if (param == s_lt_auto) {
        diag_event("DEN TU DONG=%d tu %s", val.val.b, esp_rmaker_device_cb_src_to_str(ctx->src));
        xSemaphoreTake(s_lock, portMAX_DELAY);
        s_la.enabled = val.val.b;  // tat che do: den giu nguyen; bat khi dang trong gio: den sang ngay
        xSemaphoreGive(s_lock);
        settings_save_u8(NVS_KEY_LT_AUTO, val.val.b ? 1 : 0);
        post(REP_LIGHT);
    } else if (param == s_lt_on || param == s_lt_off) {
        bool is_on = param == s_lt_on;
        int m = light_parse_time(val.val.s);
        if (m < 0) {
            post(REP_LIGHT | REP_AL_LTIME);  // tra lai gio cu tren app
            return ESP_OK;
        }
        diag_event("GIO DEN %s %02d:%02d", is_on ? "bat" : "tat", m / 60, m % 60);
        xSemaphoreTake(s_lock, portMAX_DELAY);
        if (is_on) {
            s_la.on_min = m;
        } else {
            s_la.off_min = m;
        }
        xSemaphoreGive(s_lock);
        settings_save_i32(is_on ? NVS_KEY_LT_ON : NVS_KEY_LT_OFF, m);
        post(REP_LIGHT);
    }
    return ESP_OK;
}

static void net_send_cb(int i)
{
    post(REP_NET_SEND);
}

static void net_done_cb(void)
{
    post(REP_NET);
}

static esp_err_t diag_cb(const esp_rmaker_device_t *device, const esp_rmaker_param_t *param,
                         const esp_rmaker_param_val_t val, void *priv_data, esp_rmaker_write_ctx_t *ctx)
{
    if (param == s_net) {
        if (val.val.b) {
            net_test_start();  // dang do -> bo qua lan bam
        }
        post(REP_NET);
    }
    return ESP_OK;
}

static void wifi_event_handler(void *arg, esp_event_base_t base, int32_t id, void *data)
{
    static uint8_t last_reason;  // thu noi lai lien tuc cung ly do -> ghi 1 dong, khong lam troi nhat ky
    if (id == WIFI_EVENT_STA_DISCONNECTED) {
        const wifi_event_sta_disconnected_t *d = data;
        if (d->reason != last_reason) {
            last_reason = d->reason;
            diag_event("mat Wi-Fi ly do %d, %d dBm", d->reason, d->rssi);
        }
    } else if (id == WIFI_EVENT_STA_CONNECTED) {
        last_reason = 0;
        diag_event("co Wi-Fi");
    }
}

static void mqtt_lost_handler(void *arg, esp_event_base_t base, int32_t id, void *data)
{
    diag_event("mat MQTT");
}

static void mqtt_event_handler(void *arg, esp_event_base_t base, int32_t id, void *data)
{
    if (!s_ready) {
        return;
    }
    ESP_LOGI(TAG, "MQTT ket noi -> dong bo app, kiem ban moi sau %d s", OTA_FIRST_CHECK_S);
    diag_event("co MQTT");
    net_fast_wifi();
    post(REP_SYNC);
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

static void light_settings_load(light_auto_t *l)
{
    uint8_t en = 0;  // mac dinh TAT: cap nhat xong den khong tu doi cach chay
    int32_t on = LIGHT_ON_DEFAULT_MIN, off = LIGHT_OFF_DEFAULT_MIN;
    nvs_handle_t h;
    if (nvs_open(NVS_NS, NVS_READONLY, &h) == ESP_OK) {
        nvs_get_u8(h, NVS_KEY_LT_AUTO, &en);
        nvs_get_i32(h, NVS_KEY_LT_ON, &on);
        nvs_get_i32(h, NVS_KEY_LT_OFF, &off);
        nvs_close(h);
    }
    if (on < 0 || on >= LIGHT_DAY_MIN) {
        on = LIGHT_ON_DEFAULT_MIN;
    }
    if (off < 0 || off >= LIGHT_DAY_MIN) {
        off = LIGHT_OFF_DEFAULT_MIN;
    }
    light_auto_init(l, en != 0, on, off);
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

// Chay moi WATER_TICK_MS: doc phao -> water_step -> ghi 3 relay -> bao app khi doi
static void water_tick_cb(void *arg)
{
    static water_status_t last_status = (water_status_t)-1;
    static water_level_t last_level = (water_level_t)-1;
    static int last_left = -1;
    static int left_ticks;
    static int last_relays;
    static uint32_t last_ms, log_ms, log_seq, seen_seq, seen_ms;

    xSemaphoreTake(s_lock, portMAX_DELAY);
    water_inputs_t in = s_in;
    in.float_dry = float_read_dry();
    in.block_new = ota_pull_installing();
    uint32_t now = (uint32_t)(esp_timer_get_time() / 1000);
    water_outputs_t o = water_step(&s_water, now, &in);
    // Ghi nhat ky TRUOC khi dong relay: neu dong contactor lam sap / nhieu ESP32 thi dong cuoi chi dung thu pham
    int relays = o.pump | o.valve1 << 1 | o.valve2 << 2;
    if (relays != last_relays) {
        last_relays = relays;
        diag_event("BOM=%d VBON=%d VTUOI=%d", o.pump, o.valve1, o.valve2);
    }
    relays_write(o.pump, o.valve1, o.valve2);
    if (last_ms && now - last_ms > 1000) {
        diag_event("TICK TRE %u ms", (unsigned)(now - last_ms));
    }
    last_ms = now;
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
    uint32_t rep = 0;
    if (o.events & WATER_EV_IRRIGATE_DONE) {
        ESP_LOGI(TAG, "tuoi xong");
        rep |= REP_AL_IRR_DONE;
    }
    if (o.events & WATER_EV_FLOAT_FAULT) {
        ESP_LOGW(TAG, "loi phao: bom bon qua gioi han");
        diag_event("LOI PHAO: qua %d phut", in.tank_max_minutes);
        rep |= REP_AL_FLOAT;
    }
    if (o.events & (WATER_EV_IRRIGATE_DONE | WATER_EV_IRRIGATE_BLOCKED)) {
        rep |= REP_BUTTONS;
    }
    if (o.events & WATER_EV_TANK_REFUSED_FULL) {
        rep |= REP_AL_FULL;
    }
    if (tank_btn_off || tank_mirror) {
        rep |= REP_BUTTONS;
    }
    if (o.events & WATER_EV_IRRIGATE_BLOCKED) {
        ota_status_cb("Đang cập nhật firmware – chưa tưới được");
    }
    if (o.status != last_status) {
        last_status = o.status;
        ESP_LOGI(TAG, "trang thai: %d (bom=%d van1=%d van2=%d)", (int)o.status, o.pump, o.valve1, o.valve2);
        rep |= REP_STATE;
    }
    if (o.level != last_level) {
        last_level = o.level;
        diag_event("phao %s", o.level == WATER_LEVEL_DRY ? "CAN" : (o.level == WATER_LEVEL_FULL ? "DAY" : "?"));
        rep |= REP_LEVEL;
    }
    // "Con lai": khi doi (bat dau/ket thuc/moi phut) + nhac lai moi 30 s khi dang tuoi
    left_ticks++;
    if (o.irrigate_left_min != last_left || (o.irrigate_left_min > 0 && left_ticks >= 30000 / WATER_TICK_MS)) {
        last_left = o.irrigate_left_min;
        left_ticks = 0;
        rep |= REP_LEFT;
    }
    if (diag_seq() != seen_seq) {
        seen_seq = diag_seq();
        seen_ms = now;
    }
    if (diag_seq() != log_seq && now - log_ms >= LOG_MIN_GAP_MS &&
        (now - seen_ms >= LOG_QUIET_MS || now - log_ms >= 2 * LOG_MIN_GAP_MS)) {
        log_seq = diag_seq();
        log_ms = now;
        rep |= REP_LOG;
    }
    post(rep);  // rep = 0: van goi de thu lai neu lan truoc hang doi day
}

static esp_err_t write_cb(const esp_rmaker_device_t *device, const esp_rmaker_param_t *param,
                          const esp_rmaker_param_val_t val, void *priv_data, esp_rmaker_write_ctx_t *ctx)
{
    const char *name = esp_rmaker_param_get_name(param);
    if (strcmp(name, PARAM_POWER) == 0) {
        diag_event("lenh TUOI=%d tu %s", val.val.b, esp_rmaker_device_cb_src_to_str(ctx->src));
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
        post(REP_FLUSH);
    } else if (strcmp(name, PARAM_TANKBTN) == 0) {
        diag_event("lenh BOMBON=%d tu %s", val.val.b, esp_rmaker_device_cb_src_to_str(ctx->src));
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
            esp_rmaker_param_update(param, esp_rmaker_bool(false));
            post(REP_FLUSH | REP_AL_FULL_KEEP);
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
        post(REP_FLUSH);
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
        esp_rmaker_param_update(param, esp_rmaker_int(m));  // gia tri sau khi kep
        post(REP_FLUSH);
    } else if (strcmp(name, PARAM_TANK) == 0) {
        diag_event("TU BOM=%d tu %s", val.val.b, esp_rmaker_device_cb_src_to_str(ctx->src));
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
        post(REP_FLUSH);
    } else if (strcmp(name, PARAM_CHECK) == 0) {
        if (val.val.b) {
            ota_pull_check_async(true);  // dang kiem/tai -> bo qua
        }
        esp_rmaker_param_update(param, esp_rmaker_bool(false));
        post(REP_FLUSH);
    } else if (strcmp(name, PARAM_REBOOT) == 0) {
        if (val.val.b) {
            if (ota_pull_installing()) {
                post(REP_AL_OTA);
            } else if (ota_work_cb()) {
                post(REP_AL_BUSY);  // khong ngat giua luc bom
            } else if (!s_reboot_timer) {
                const esp_timer_create_args_t a = {.callback = reboot_cb, .name = "reboot"};
                if (esp_timer_create(&a, &s_reboot_timer) == ESP_OK) {
                    ESP_LOGW(TAG, "khoi dong lai theo lenh app sau 2 s");
                    esp_timer_start_once(s_reboot_timer, 2000LL * 1000);
                }
            }
        }
        esp_rmaker_param_update(param, esp_rmaker_bool(false));
        post(REP_FLUSH);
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
        esp_rmaker_param_update(param, esp_rmaker_bool(false));
        post(REP_FLUSH);
    }
    return ESP_OK;
}

void app_main(void)
{
    // 1) CA 3 relay TAT truoc moi thu khac (truoc NVS / Wi-Fi / RainMaker)
    relays_init();
    diag_init();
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
    diag_count_boot_nvs();

    int set_irr, set_tmax;
    bool set_tank;
    settings_load(&set_irr, &set_tank, &set_tmax);
    xSemaphoreTake(s_lock, portMAX_DELAY);
    s_in.irrigate_minutes = set_irr;
    s_in.tank_mode = set_tank;
    s_in.tank_max_minutes = set_tmax;
    light_settings_load(&s_la);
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
    s_lt_auto = esp_rmaker_param_create(PARAM_LT_AUTO, "stlab.param.light-auto", esp_rmaker_bool(s_la.enabled),
                                        PROP_FLAG_READ | PROP_FLAG_WRITE);
    esp_rmaker_param_add_ui_type(s_lt_auto, ESP_RMAKER_UI_TOGGLE);
    esp_rmaker_device_add_param(light, s_lt_auto);
    char hhmm[16];
    fmt_hhmm(hhmm, sizeof(hhmm), s_la.on_min);
    s_lt_on = esp_rmaker_param_create(PARAM_LT_ON, "stlab.param.light-on-time", esp_rmaker_str(hhmm),
                                      PROP_FLAG_READ | PROP_FLAG_WRITE);
    esp_rmaker_param_add_ui_type(s_lt_on, ESP_RMAKER_UI_TEXT);
    esp_rmaker_device_add_param(light, s_lt_on);
    fmt_hhmm(hhmm, sizeof(hhmm), s_la.off_min);
    s_lt_off = esp_rmaker_param_create(PARAM_LT_OFF, "stlab.param.light-off-time", esp_rmaker_str(hhmm),
                                       PROP_FLAG_READ | PROP_FLAG_WRITE);
    esp_rmaker_param_add_ui_type(s_lt_off, ESP_RMAKER_UI_TEXT);
    esp_rmaker_device_add_param(light, s_lt_off);
    esp_rmaker_node_add_device(node, light);

    // Chan doan tu xa (1.5.2): chi doc, khong dieu khien gi
    esp_rmaker_device_t *diag = esp_rmaker_device_create("Nhật ký", "stlab.device.diag", NULL);
    esp_rmaker_device_add_param(diag, esp_rmaker_name_param_create(ESP_RMAKER_DEF_NAME_PARAM, "Nhật ký lỗi"));
    esp_rmaker_device_add_cb(diag, diag_cb, NULL);
    s_net = esp_rmaker_param_create(PARAM_NET, "stlab.param.net-test", esp_rmaker_bool(false),
                                    PROP_FLAG_READ | PROP_FLAG_WRITE);
    esp_rmaker_param_add_ui_type(s_net, ESP_RMAKER_UI_TRIGGER);
    esp_rmaker_device_add_param(diag, s_net);
    s_netres = esp_rmaker_param_create(PARAM_NETRES, "stlab.param.net-result", esp_rmaker_str("Chưa đo"), PROP_FLAG_READ);
    esp_rmaker_param_add_ui_type(s_netres, ESP_RMAKER_UI_TEXT);
    esp_rmaker_device_add_param(diag, s_netres);
    for (int i = 0; i < LOG_ROWS; i++) {
        char name[32], type[32];
        snprintf(name, sizeof(name), i ? "Dòng %02d" : "Dòng %02d (mới nhất)", i + 1);
        snprintf(type, sizeof(type), "stlab.param.log-%02d", i + 1);
        s_row[i] = esp_rmaker_param_create(name, type, esp_rmaker_str("–"), PROP_FLAG_READ);
        esp_rmaker_param_add_ui_type(s_row[i], ESP_RMAKER_UI_TEXT);
        esp_rmaker_device_add_param(diag, s_row[i]);
    }
    const struct {
        esp_rmaker_param_t **p;
        const char *name, *type;
    } dp[] = {{&s_boot, PARAM_BOOT, "stlab.param.boot"},
              {&s_panic, PARAM_PANIC, "stlab.param.panic"},
              {&s_health, PARAM_HEALTH, "stlab.param.health"},
              {&s_log, PARAM_LOG, "stlab.param.log"}};
    for (size_t i = 0; i < sizeof(dp) / sizeof(dp[0]); i++) {
        *dp[i].p = esp_rmaker_param_create(dp[i].name, dp[i].type, esp_rmaker_str("…"), PROP_FLAG_READ);
        esp_rmaker_param_add_ui_type(*dp[i].p, ESP_RMAKER_UI_TEXT);
        esp_rmaker_device_add_param(diag, *dp[i].p);
    }
    esp_rmaker_node_add_device(node, diag);

    esp_rmaker_ota_enable_default();
    esp_rmaker_timezone_service_enable();
    esp_rmaker_schedule_enable();  // hen gio trong app: nut chinh = On = tuoi, tu tat sau thoi gian tuoi
    esp_rmaker_system_serv_config_t sys = {
        .flags = SYSTEM_SERV_FLAGS_ALL, .reboot_seconds = 2, .reset_seconds = 2, .reset_reboot_seconds = 2};
    esp_rmaker_system_service_enable(&sys);

    const esp_timer_create_args_t fargs = {.callback = ota_tick_cb, .name = "ota_first"};
    ESP_ERROR_CHECK(esp_timer_create(&fargs, &s_ota_first));
    ESP_ERROR_CHECK(esp_event_handler_register(RMAKER_COMMON_EVENT, RMAKER_MQTT_EVENT_CONNECTED, mqtt_event_handler, NULL));
    ESP_ERROR_CHECK(esp_event_handler_register(RMAKER_COMMON_EVENT, RMAKER_MQTT_EVENT_DISCONNECTED, mqtt_lost_handler, NULL));
    ESP_ERROR_CHECK(esp_event_handler_register(WIFI_EVENT, ESP_EVENT_ANY_ID, wifi_event_handler, NULL));

    net_test_init(net_send_cb, net_done_cb);
    esp_rmaker_start();
    s_ready = true;

    const esp_timer_create_args_t cargs = {.callback = clock_cb, .name = "clock_tick"};
    ESP_ERROR_CHECK(esp_timer_create(&cargs, &s_clock_tick));
    esp_timer_start_periodic(s_clock_tick, 60LL * 1000000);
    const esp_timer_create_args_t largs = {.callback = light_tick_cb, .name = "light_tick"};
    ESP_ERROR_CHECK(esp_timer_create(&largs, &s_light_tick));
    esp_timer_start_periodic(s_light_tick, 1000000);
    const esp_timer_create_args_t oargs = {.callback = ota_tick_cb, .name = "ota_tick"};
    ESP_ERROR_CHECK(esp_timer_create(&oargs, &s_ota_tick));
    esp_timer_start_periodic(s_ota_tick, OTA_CHECK_HOURS * 3600LL * 1000000);

    err = app_network_start(POP_TYPE_RANDOM);
    if (err != ESP_OK) {
        ESP_LOGE(TAG, "khong ket noi duoc Wi-Fi (%s) - relay giu nguyen theo logic", esp_err_to_name(err));
    }
}
