// Cua cuon dieu khien tu xa - ESP32 + ESP RainMaker. ESP32 = bo nut thu hai (so do "Double button switch" tren tem motor).
// Logic o door.c (test tren may tinh). Chi nhan lenh bam tay tu app: KHONG bat lich hen gio / canh, de cua khong tu dong.
// Nut BOOT (GPIO0): giu 3 s = xoa Wi-Fi, giu 10 s = reset nha may.
#include <stdio.h>
#include <string.h>

#include "driver/gpio.h"
#include "esp_bt.h"
#include "esp_event.h"
#include "esp_log.h"
#include "esp_timer.h"
#include "esp_wifi.h"
#include "freertos/FreeRTOS.h"
#include "nvs_flash.h"

#include "esp_rmaker_common_events.h"
#include "esp_rmaker_core.h"
#include "esp_rmaker_ota.h"
#include "esp_rmaker_standard_params.h"
#include "esp_rmaker_standard_types.h"
#include "esp_rmaker_work_queue.h"

#include "app_network.h"
#include "app_reset.h"

#include "door.h"
#include "ota_pull.h"

// Relay kich muc CAO (jumper H). Ba chan nay khong nhay muc khi ESP32 khoi dong.
#define RELAY_UP_GPIO     GPIO_NUM_26  // NO, song song nut LEN (W-Y)
#define RELAY_STOP_GPIO   GPIO_NUM_33  // NC, noi tiep nut DUNG (Y-R): mat dien van thong mach -> nut tuong van chay
#define RELAY_DOWN_GPIO   GPIO_NUM_32  // NO, song song nut XUONG (R-G)
#define RESET_BUTTON_GPIO GPIO_NUM_0
#define TICK_MS           50
#define OTA_CHECK_US      (3600LL * 1000000)
#define OTA_FIRST_US      (30LL * 1000000)

#define PARAM_STATE "Trạng thái"
#define PARAM_UP    "Mở cửa"
#define PARAM_STOP  "Dừng"
#define PARAM_DOWN  "Đóng cửa"
#define PARAM_VER   "Phiên bản"
#define PARAM_NEW   "Bản mới"
#define PARAM_CHECK "Kiểm tra bản mới"
#define PARAM_UPD   "Cập nhật"

static const char *TAG = "app";
static esp_rmaker_param_t *s_state, *s_new;
static esp_timer_handle_t s_ota_tick;
static volatile bool s_ready;

static portMUX_TYPE s_mux = portMUX_INITIALIZER_UNLOCKED;  // bao ve s_door, relay va cac chuoi / co ben duoi
static door_t s_door;
static const char *s_state_text = "Chưa có lệnh";
static char s_new_text[256] = "Chưa kiểm tra";
static const char *s_alert;
static bool s_report_queued;

// Ghi relay: nha truoc, dong sau. Goi khi dang giu s_mux.
static void relays_write(door_out_t o)
{
    if (!o.up) gpio_set_level(RELAY_UP_GPIO, 0);
    if (!o.down) gpio_set_level(RELAY_DOWN_GPIO, 0);
    gpio_set_level(RELAY_STOP_GPIO, o.stop);
    if (o.up) gpio_set_level(RELAY_UP_GPIO, 1);
    if (o.down) gpio_set_level(RELAY_DOWN_GPIO, 1);
}

static void relays_init(void)
{
    const gpio_num_t pins[] = {RELAY_UP_GPIO, RELAY_STOP_GPIO, RELAY_DOWN_GPIO};
    for (int i = 0; i < 3; i++) {
        gpio_set_level(pins[i], 0);  // muc 0 TRUOC khi bat output
        gpio_config_t io = {
            .pin_bit_mask = 1ULL << pins[i], .mode = GPIO_MODE_OUTPUT, .pull_down_en = GPIO_PULLDOWN_ENABLE};
        ESP_ERROR_CHECK(gpio_config(&io));
    }
}

// ---- Bao len app: chi trong work queue cua RainMaker (esp_rmaker_param_update khong an toan khi goi tu nhieu task) ----
static void report_work(void *arg)
{
    static char text[sizeof(s_new_text)];
    taskENTER_CRITICAL(&s_mux);
    s_report_queued = false;
    const char *state = s_state_text, *alert = s_alert;
    s_alert = NULL;
    strlcpy(text, s_new_text, sizeof(text));
    taskEXIT_CRITICAL(&s_mux);
    esp_rmaker_param_update(s_new, esp_rmaker_str(text));
    esp_rmaker_param_update_and_report(s_state, esp_rmaker_str(state));
    if (alert) {
        esp_rmaker_raise_alert(alert);
    }
}

static void post_report(void)
{
    taskENTER_CRITICAL(&s_mux);
    bool add = s_ready && !s_report_queued;
    if (add) s_report_queued = true;
    taskEXIT_CRITICAL(&s_mux);
    if (add && esp_rmaker_work_queue_add_task(report_work, NULL) != ESP_OK) {
        taskENTER_CRITICAL(&s_mux);
        s_report_queued = false;
        taskEXIT_CRITICAL(&s_mux);
    }
}

static void door_tick_cb(void *arg)
{
    static door_phase_t last = DOOR_IDLE;
    taskENTER_CRITICAL(&s_mux);
    door_out_t o = door_step(&s_door, (uint32_t)(esp_timer_get_time() / 1000));
    relays_write(o);
    bool changed = s_door.phase != last;
    last = s_door.phase;
    if (changed) {
        // Khong co cam bien vi tri: chi noi da gui lenh gi, khong noi cua dang mo / dong
        if (s_door.phase == DOOR_GAP && s_door.target == DOOR_CMD_DOWN) s_state_text = "SẮP ĐÓNG – bấm Dừng để hủy";
        else if (o.up) s_state_text = "Đã gửi lệnh MỞ";
        else if (o.down) s_state_text = "Đã gửi lệnh ĐÓNG";
        else if (o.stop && s_door.target == DOOR_CMD_STOP) s_state_text = "Đã gửi lệnh DỪNG";
    }
    taskEXIT_CRITICAL(&s_mux);
    if (changed) {
        ESP_LOGI(TAG, "pha %d: LEN=%d DUNG=%d XUONG=%d", last, o.up, o.stop, o.down);
        post_report();
    }
}

static void door_request(door_cmd_t cmd, esp_rmaker_req_src_t src)
{
    // Chi nhan lenh bam truc tiep; lich / canh / gia tri khoi tao khong duoc lam cua chay
    bool direct = src == ESP_RMAKER_REQ_SRC_CLOUD || src == ESP_RMAKER_REQ_SRC_LOCAL || src == ESP_RMAKER_REQ_SRC_CMD_RESP;
    bool blocked = cmd != DOOR_CMD_STOP && (!direct || ota_pull_installing());
    ESP_LOGI(TAG, "lenh %d tu %s%s", cmd, esp_rmaker_device_cb_src_to_str(src), blocked ? " - TU CHOI" : "");
    if (blocked) {
        return;
    }
    taskENTER_CRITICAL(&s_mux);
    if (door_cmd(&s_door, (uint32_t)(esp_timer_get_time() / 1000), cmd) && cmd != DOOR_CMD_STOP) {
        s_alert = cmd == DOOR_CMD_UP ? "Cửa cuốn: có lệnh MỞ từ app" : "Cửa cuốn: có lệnh ĐÓNG từ app";
    }
    taskEXIT_CRITICAL(&s_mux);
}

static esp_err_t write_cb(const esp_rmaker_device_t *device, const esp_rmaker_param_t *param,
                          const esp_rmaker_param_val_t val, void *priv_data, esp_rmaker_write_ctx_t *ctx)
{
    const char *name = esp_rmaker_param_get_name(param);
    if (val.type != RMAKER_VAL_TYPE_BOOLEAN) {
        return ESP_OK;
    }
    if (val.val.b) {
        if (strcmp(name, PARAM_STOP) == 0) door_request(DOOR_CMD_STOP, ctx->src);
        else if (strcmp(name, PARAM_UP) == 0) door_request(DOOR_CMD_UP, ctx->src);
        else if (strcmp(name, PARAM_DOWN) == 0) door_request(DOOR_CMD_DOWN, ctx->src);
        else if (strcmp(name, PARAM_CHECK) == 0) ota_pull_check_async(true);
        else if (strcmp(name, PARAM_UPD) == 0) ota_pull_update_async();
    }
    esp_rmaker_param_update(param, esp_rmaker_bool(false));  // nut nhan: tra ve ngay, gui len app trong work queue
    post_report();
    return ESP_OK;
}

static void ota_status_cb(const char *text)
{
    taskENTER_CRITICAL(&s_mux);
    strlcpy(s_new_text, text, sizeof(s_new_text));
    taskEXIT_CRITICAL(&s_mux);
    post_report();
}

static bool ota_work_cb(void)
{
    taskENTER_CRITICAL(&s_mux);
    bool busy = door_busy(&s_door);
    taskEXIT_CRITICAL(&s_mux);
    return busy;
}

static void ota_tick_cb(void *arg)
{
    // Tat ngu Wi-Fi cho lenh toi nhanh; chi duoc khi Bluetooth (luc cai Wi-Fi) da tat han
    if (esp_bt_controller_get_status() == ESP_BT_CONTROLLER_STATUS_IDLE) {
        esp_wifi_set_ps(WIFI_PS_NONE);
    }
    ota_pull_check_async(false);
    esp_timer_start_once(s_ota_tick, OTA_CHECK_US);
}

static void mqtt_up_cb(void *arg, esp_event_base_t base, int32_t id, void *data)
{
    ESP_LOGI(TAG, "MQTT ket noi");
    post_report();
    esp_timer_stop(s_ota_tick);
    esp_timer_start_once(s_ota_tick, OTA_FIRST_US);
}

static esp_rmaker_param_t *add_param(esp_rmaker_device_t *dev, const char *name, const char *type,
                                     esp_rmaker_param_val_t val, bool button)
{
    esp_rmaker_param_t *p = esp_rmaker_param_create(name, type, val, PROP_FLAG_READ | (button ? PROP_FLAG_WRITE : 0));
    esp_rmaker_param_add_ui_type(p, button ? ESP_RMAKER_UI_TRIGGER : ESP_RMAKER_UI_TEXT);
    esp_rmaker_device_add_param(dev, p);
    return p;
}

void app_main(void)
{
    relays_init();  // truoc moi thu khac
    door_init(&s_door);
    esp_timer_handle_t tick;
    const esp_timer_create_args_t targs = {.callback = door_tick_cb, .name = "door"};
    ESP_ERROR_CHECK(esp_timer_create(&targs, &tick));
    ESP_ERROR_CHECK(esp_timer_start_periodic(tick, TICK_MS * 1000LL));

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
    char note[256];
    if (ota_pull_boot_note(note, sizeof(note))) {
        strlcpy(s_new_text, note, sizeof(s_new_text));
    }
    app_network_init();

    esp_rmaker_config_t cfg = {.enable_time_sync = true};
    esp_rmaker_node_t *node = esp_rmaker_node_init(&cfg, "STLab Cửa cuốn", "Roller Door");
    if (!node) {
        ESP_LOGE(TAG, "khong khoi tao duoc RainMaker node");
        abort();
    }
    esp_rmaker_device_t *dev = esp_rmaker_device_create("Cửa cuốn", ESP_RMAKER_DEVICE_OTHER, NULL);
    esp_rmaker_device_add_cb(dev, write_cb, NULL);
    esp_rmaker_device_add_param(dev, esp_rmaker_name_param_create(ESP_RMAKER_DEF_NAME_PARAM, "Cửa cuốn"));
    s_state = add_param(dev, PARAM_STATE, "stlab.param.state", esp_rmaker_str(s_state_text), false);
    esp_rmaker_device_assign_primary_param(dev, s_state);  // the ngoai danh sach chi hien chu, khong co nut de bam nham
    add_param(dev, PARAM_UP, "stlab.param.door-up", esp_rmaker_bool(false), true);
    add_param(dev, PARAM_STOP, "stlab.param.door-stop", esp_rmaker_bool(false), true);
    add_param(dev, PARAM_DOWN, "stlab.param.door-down", esp_rmaker_bool(false), true);
    add_param(dev, PARAM_VER, "stlab.param.fw-version", esp_rmaker_str(ota_pull_current_version()), false);
    s_new = add_param(dev, PARAM_NEW, "stlab.param.fw-latest", esp_rmaker_str(s_new_text), false);
    add_param(dev, PARAM_CHECK, "stlab.param.fw-check", esp_rmaker_bool(false), true);
    add_param(dev, PARAM_UPD, "stlab.param.fw-update", esp_rmaker_bool(false), true);
    esp_rmaker_node_add_device(node, dev);

    ota_pull_init(ota_status_cb, ota_work_cb);
    esp_rmaker_ota_enable_default();  // kem xac nhan ban moi chay duoc / tu quay ve ban cu
    esp_rmaker_timezone_service_enable();
    esp_rmaker_system_serv_config_t sys = {
        .flags = SYSTEM_SERV_FLAGS_ALL, .reboot_seconds = 2, .reset_seconds = 2, .reset_reboot_seconds = 2};
    esp_rmaker_system_service_enable(&sys);

    const esp_timer_create_args_t oargs = {.callback = ota_tick_cb, .name = "ota_tick"};
    ESP_ERROR_CHECK(esp_timer_create(&oargs, &s_ota_tick));
    ESP_ERROR_CHECK(esp_event_handler_register(RMAKER_COMMON_EVENT, RMAKER_MQTT_EVENT_CONNECTED, mqtt_up_cb, NULL));

    esp_rmaker_start();
    s_ready = true;
    err = app_network_start(POP_TYPE_RANDOM);
    if (err != ESP_OK) {
        ESP_LOGE(TAG, "khong ket noi duoc Wi-Fi (%s)", esp_err_to_name(err));
    }
}
