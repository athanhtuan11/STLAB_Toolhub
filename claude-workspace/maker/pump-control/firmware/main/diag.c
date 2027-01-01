#include "diag.h"

#include <stdarg.h>
#include <stdio.h>
#include <string.h>
#include <time.h>

#include "esp_app_desc.h"
#include "esp_attr.h"
#include "esp_cpu.h"
#include "esp_cpu_utils.h"
#include "esp_debug_helpers.h"
#include "esp_heap_caps.h"
#include "esp_log.h"
#include "esp_private/panic_internal.h"
#include "esp_system.h"
#include "esp_timer.h"
#include "esp_wifi.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "nvs.h"
#include "xtensa_context.h"

#include "diag_log.h"

static const char *TAG = "diag";

static RTC_NOINIT_ATTR diag_mem_t s_mem;
static bool s_ready;       // s_mem da duoc kiem (truoc do khong duoc ghi)
static bool s_kept;        // nhat ky truoc lan khoi dong nay con giu duoc
static uint32_t s_total, s_poweron;
static portMUX_TYPE s_mux = portMUX_INITIALIZER_UNLOCKED;

static const char *reset_text(esp_reset_reason_t r)
{
    switch (r) {
    case ESP_RST_POWERON: return "MAT NGUON / cap dien lai";
    case ESP_RST_EXT: return "chan EN";
    case ESP_RST_SW: return "phan mem (lenh / cap nhat)";
    case ESP_RST_PANIC: return "LOI PHAN MEM (panic)";
    case ESP_RST_INT_WDT: return "TREO NGAT (int wdt)";
    case ESP_RST_TASK_WDT: return "TREO TASK (task wdt)";
    case ESP_RST_WDT: return "TREO (rtc wdt)";
    case ESP_RST_BROWNOUT: return "SUT AP NGUON (brownout)";
    default: return "khong ro";
    }
}

void diag_event(const char *fmt, ...)
{
    if (!s_ready) {
        return;
    }
    char msg[DIAG_LINE_LEN], line[DIAG_LINE_LEN + 112];
    va_list ap;
    va_start(ap, fmt);
    vsnprintf(msg, sizeof(msg), fmt, ap);
    va_end(ap);
    time_t now = time(NULL);
    struct tm t;
    localtime_r(&now, &t);
    if (t.tm_year >= 2024 - 1900) {
        snprintf(line, sizeof(line), "%u|%02d/%02d/%04d %02d:%02d:%02d %s", (unsigned)s_mem.boots,
                 t.tm_mday, t.tm_mon + 1, t.tm_year + 1900, t.tm_hour, t.tm_min, t.tm_sec, msg);
    } else {
        snprintf(line, sizeof(line), "%u|+%us %s", (unsigned)s_mem.boots, (unsigned)(esp_timer_get_time() / 1000000), msg);
    }
    taskENTER_CRITICAL(&s_mux);
    diag_log_add(&s_mem, line);
    taskEXIT_CRITICAL(&s_mux);
}

void diag_init(void)
{
    s_kept = diag_log_boot(&s_mem);
    s_ready = true;
    diag_event("BOOT %s: %s%s", esp_app_get_description()->version, reset_text(esp_reset_reason()),
               s_kept ? "" : " (mat log cu)");
    ESP_LOGW(TAG, "khoi dong %u: %s", (unsigned)s_mem.boots, reset_text(esp_reset_reason()));
}

void diag_count_boot_nvs(void)
{
    nvs_handle_t h;
    if (nvs_open("stlab", NVS_READWRITE, &h) != ESP_OK) {
        return;
    }
    nvs_get_u32(h, "boots", &s_total);
    nvs_get_u32(h, "boots_po", &s_poweron);
    nvs_set_u32(h, "boots", ++s_total);
    if (esp_reset_reason() == ESP_RST_POWERON) {
        nvs_set_u32(h, "boots_po", ++s_poweron);
    }
    nvs_commit(h);
    nvs_close(h);
}

uint32_t diag_seq(void)
{
    return s_mem.next_seq;
}

void diag_boot_text(char *buf, size_t len)
{
    snprintf(buf, len, "%s. Từ lúc có nguồn: lần %u; tổng %u lần, mất nguồn %u lần", reset_text(esp_reset_reason()),
             (unsigned)s_mem.boots, (unsigned)s_total, (unsigned)s_poweron);
}

void diag_panic_text(char *buf, size_t len)
{
    diag_panic_render(&s_mem, buf, len);
}

void diag_log_text(char *buf, size_t len)
{
    taskENTER_CRITICAL(&s_mux);
    static diag_mem_t copy;  // chi goi tu 1 task (work queue); chep ra de khong giu khoa luc ghep chu
    copy = s_mem;
    taskEXIT_CRITICAL(&s_mux);
    diag_log_render(&copy, buf, len);
}

static diag_mem_t s_rows;
static time_t s_boot_at;  // gio luc khoi dong (0 = chua co gio)

void diag_rows_begin(void)
{
    taskENTER_CRITICAL(&s_mux);
    s_rows = s_mem;
    taskEXIT_CRITICAL(&s_mux);
    time_t now = time(NULL);
    struct tm t;
    localtime_r(&now, &t);
    s_boot_at = t.tm_year >= 2024 - 1900 ? now - (time_t)(esp_timer_get_time() / 1000000) : 0;
}

static void when_text(uint32_t uptime_s, char *buf, size_t len)
{
    time_t at = s_boot_at + (time_t)uptime_s;
    struct tm t;
    localtime_r(&at, &t);
    strftime(buf, len, "%d/%m/%Y %H:%M:%S", &t);
}

void diag_row_text(int idx, char *buf, size_t len)
{
    char raw[DIAG_LINE_LEN];
    if (!diag_log_get(&s_rows, idx, raw, sizeof(raw))) {
        snprintf(buf, len, "–");
        return;
    }
    diag_line_pretty(raw, s_rows.boots, s_boot_at ? when_text : NULL, buf, len);
}

static unsigned stack_free(const char *task)
{
    TaskHandle_t h = xTaskGetHandle(task);
    return h ? (unsigned)uxTaskGetStackHighWaterMark(h) : 0;
}

void diag_health_text(char *buf, size_t len)
{
    wifi_ap_record_t ap;
    int rssi = esp_wifi_sta_get_ap_info(&ap) == ESP_OK ? ap.rssi : 0;
    snprintf(buf, len, "Chạy %u phút, Wi-Fi %d dBm, RAM %u (thấp nhất %u), stack trống: timer %u, event %u, rmaker %u, mqtt %u",
             (unsigned)(esp_timer_get_time() / 60000000), rssi, (unsigned)heap_caps_get_free_size(MALLOC_CAP_8BIT),
             (unsigned)heap_caps_get_minimum_free_size(MALLOC_CAP_8BIT), stack_free("esp_timer"), stack_free("sys_evt"),
             stack_free("rmaker_queue_ta"), stack_free("mqtt_task"));
}

// ---- Bat panic: --wrap=esp_panic_handler (CMakeLists.txt goc). Khong cap phat, khong khoa, khong printf. ----
void __real_esp_panic_handler(panic_info_t *info);

static void put(char *dst, size_t len, const char *src)
{
    size_t i = 0;
    for (; src && i + 1 < len && src[i]; i++) {
        dst[i] = src[i];
    }
    dst[i] = 0;
}

void __wrap_esp_panic_handler(panic_info_t *info)
{
    static bool s_entered;  // loi ngay trong ham nay -> lan 2 bo qua, de trinh xu ly goc reset
    if (s_ready && !s_entered && info->frame) {
        s_entered = true;
        diag_panic_t *p = &s_mem.panic;
        p->boot = s_mem.boots;
        p->bt_n = 0;
        put(p->version, sizeof(p->version), esp_app_get_description()->version);
        TaskHandle_t t = xTaskGetCurrentTaskHandleForCore(info->core);
        put(p->task, sizeof(p->task), t ? pcTaskGetName(t) : "?");
        put(p->reason, sizeof(p->reason), g_panic_abort && g_panic_abort_details ? g_panic_abort_details : info->reason);
        diag_panic_seal(p);  // du backtrace co hong van con ly do + task
        const XtExcFrame *f = info->frame;
        esp_backtrace_frame_t bt = {.pc = f->pc, .sp = f->a1, .next_pc = f->a0, .exc_frame = f};
        uint32_t n = 0;
        p->bt[n++] = esp_cpu_process_stack_pc(bt.pc);
        while (n < DIAG_BT_MAX && bt.next_pc != 0 && esp_stack_ptr_is_sane(bt.sp)) {
            bool ok = esp_backtrace_get_next_frame(&bt);
            p->bt[n++] = esp_cpu_process_stack_pc(bt.pc);
            if (!ok) {
                break;
            }
        }
        p->bt_n = n;
        diag_panic_seal(p);
    }
    __real_esp_panic_handler(info);
}
