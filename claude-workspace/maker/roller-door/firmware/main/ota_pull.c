#include "ota_pull.h"

#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "cJSON.h"
#include "esp_app_desc.h"
#include "esp_crt_bundle.h"
#include "esp_http_client.h"
#include "esp_https_ota.h"
#include "esp_log.h"
#include "esp_system.h"
#include "esp_timer.h"
#include "nvs.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

// Noi Tuan dang ban moi (release.ps1 ghi file nay). raw.githubusercontent cache ~5 phut sau khi push.
#define MANIFEST_URL "https://raw.githubusercontent.com/athanhtuan11/STLAB_Toolhub/main/" \
                     "claude-workspace/maker/roller-door/firmware/releases/manifest.json"
#define MANIFEST_MAX 1024

static const char *TAG = "ota_pull";

#define NVS_NS "stlab"
#define NVS_KEY_OTA "ota_to"  // phien ban dang cai (<= 15 byte khoa)

static ota_pull_status_cb_t s_cb;
static ota_pull_work_cb_t s_work_cb;
static volatile bool s_busy;
static volatile bool s_installing;

typedef struct {
    char version[32];
    char url[256];
    char notes[96];
} manifest_t;

static void report(const char *fmt, ...)
{
    char buf[256];
    va_list ap;
    va_start(ap, fmt);
    vsnprintf(buf, sizeof(buf), fmt, ap);
    va_end(ap);
    ESP_LOGI(TAG, "%s", buf);
    if (s_cb) {
        s_cb(buf);
    }
}

// "1.2.10" -> so sanh tung so; tra >0 neu a moi hon b
static int ver_cmp(const char *a, const char *b)
{
    int a1 = 0, a2 = 0, a3 = 0, b1 = 0, b2 = 0, b3 = 0;
    sscanf(a, "%d.%d.%d", &a1, &a2, &a3);
    sscanf(b, "%d.%d.%d", &b1, &b2, &b3);
    if (a1 != b1) return a1 - b1;
    if (a2 != b2) return a2 - b2;
    return a3 - b3;
}

static esp_err_t fetch_manifest(manifest_t *m)
{
    esp_http_client_config_t cfg = {
        .url = MANIFEST_URL,
        .crt_bundle_attach = esp_crt_bundle_attach,
        .timeout_ms = 10000,
    };
    esp_http_client_handle_t c = esp_http_client_init(&cfg);
    esp_err_t err = esp_http_client_open(c, 0);
    char *body = calloc(1, MANIFEST_MAX + 1);
    int n = 0;
    if (err == ESP_OK && body) {
        esp_http_client_fetch_headers(c);
        int status = esp_http_client_get_status_code(c);
        n = esp_http_client_read_response(c, body, MANIFEST_MAX);
        if (status != 200 || n <= 0) {
            ESP_LOGW(TAG, "manifest HTTP %d, %d byte", status, n);
            err = ESP_FAIL;
        }
    }
    esp_http_client_close(c);
    esp_http_client_cleanup(c);
    if (err == ESP_OK) {
        cJSON *j = cJSON_Parse(body);
        const cJSON *v = cJSON_GetObjectItem(j, "version");
        const cJSON *u = cJSON_GetObjectItem(j, "url");
        const cJSON *t = cJSON_GetObjectItem(j, "notes");
        if (cJSON_IsString(v) && cJSON_IsString(u)) {
            strlcpy(m->version, v->valuestring, sizeof(m->version));
            strlcpy(m->url, u->valuestring, sizeof(m->url));
            strlcpy(m->notes, cJSON_IsString(t) ? t->valuestring : "", sizeof(m->notes));
        } else {
            err = ESP_ERR_INVALID_RESPONSE;
        }
        cJSON_Delete(j);
    }
    free(body);
    return err;
}

static void save_pending(const char *ver)
{
    nvs_handle_t h;
    if (nvs_open(NVS_NS, NVS_READWRITE, &h) == ESP_OK) {
        nvs_set_str(h, NVS_KEY_OTA, ver);
        nvs_commit(h);
        nvs_close(h);
    }
}

// Tai + cai. Tra ESP_OK khi da ghi xong ban moi.
static esp_err_t download(const manifest_t *m)
{
    esp_http_client_config_t http = {
        .url = m->url,
        .crt_bundle_attach = esp_crt_bundle_attach,
        .timeout_ms = 30000,
        .keep_alive_enable = true,
    };
    esp_https_ota_config_t ota = {.http_config = &http};
    esp_https_ota_handle_t h = NULL;
    esp_err_t err = esp_https_ota_begin(&ota, &h);
    if (err != ESP_OK) {
        return err;
    }
    int last_pct = -1;
    int64_t last_us = 0;
    while ((err = esp_https_ota_perform(h)) == ESP_ERR_HTTPS_OTA_IN_PROGRESS) {
        int total = esp_https_ota_get_image_size(h);
        if (total > 0) {
            int pct = (int)((int64_t)esp_https_ota_get_image_len_read(h) * 100 / total);
            int64_t now = esp_timer_get_time();
            if (pct / 10 != last_pct / 10 && now - last_us >= 3000000) {  // moi 10 %, khong day hon 3 s
                last_pct = pct;
                last_us = now;
                report("Đang tải %d %%…", pct / 10 * 10);
            }
        }
    }
    if (err == ESP_OK && esp_https_ota_is_complete_data_received(h)) {
        return esp_https_ota_finish(h);  // kiem sha256 anh + dat vung boot
    }
    esp_https_ota_abort(h);
    return err == ESP_OK ? ESP_FAIL : err;
}

static void ota_task(void *arg)
{
    bool install = (bool)(intptr_t)arg;
    manifest_t m = {0};
    const char *cur = ota_pull_current_version();
    if (fetch_manifest(&m) != ESP_OK) {
        report("Không kiểm được (mạng?) – đang chạy %s", cur);
    } else if (ver_cmp(m.version, cur) <= 0) {
        report("Đã là bản mới nhất (%s)", cur);
    } else if (!install) {
        report("Có bản %s: %s – bấm Cập nhật", m.version, m.notes);
    } else {
        s_installing = true;                 // chan viec moi (tick 200 ms thay co nay)
        vTaskDelay(pdMS_TO_TICKS(500));      // cho tick kip chot trang thai viec dang chay
        if (s_work_cb && s_work_cb()) {
            s_installing = false;
            report("Cửa đang nhận lệnh – chờ vài giây rồi bấm Cập nhật lại");
        } else {
            report("Đang tải %s… (khoảng 1 phút, không rút điện)", m.version);
            esp_err_t err = download(&m);
            if (err == ESP_OK) {
                save_pending(m.version);
                report("Đã tải xong %s – đang khởi động lại", m.version);
                vTaskDelay(pdMS_TO_TICKS(3000));  // cho kip bao len app
                esp_restart();
            }
            s_installing = false;
            report("Lỗi cập nhật (%s) – vẫn chạy %s", esp_err_to_name(err), cur);
        }
    }
    s_busy = false;
    vTaskDelete(NULL);
}

static bool start(bool install, bool verbose)
{
    if (s_busy) {
        return false;
    }
    s_busy = true;
    if (verbose) {
        report("Đang kiểm tra…");
    }
    if (xTaskCreate(ota_task, "ota_pull", 8192, (void *)(intptr_t)install, 5, NULL) != pdPASS) {
        s_busy = false;
        ESP_LOGE(TAG, "khong tao duoc task");
        return false;
    }
    return true;
}

void ota_pull_init(ota_pull_status_cb_t cb, ota_pull_work_cb_t work_cb)
{
    s_cb = cb;
    s_work_cb = work_cb;
}

bool ota_pull_check_async(bool verbose)
{
    return start(false, verbose);
}

bool ota_pull_update_async(void)
{
    return start(true, true);
}

bool ota_pull_busy(void)
{
    return s_busy;
}

bool ota_pull_installing(void)
{
    return s_installing;
}

const char *ota_pull_current_version(void)
{
    return esp_app_get_description()->version;
}

bool ota_pull_boot_note(char *buf, size_t len)
{
    nvs_handle_t h;
    char want[32] = {0};
    size_t n = sizeof(want);
    bool found = false;
    if (nvs_open(NVS_NS, NVS_READWRITE, &h) != ESP_OK) {
        return false;
    }
    if (nvs_get_str(h, NVS_KEY_OTA, want, &n) == ESP_OK) {
        found = true;
        nvs_erase_key(h, NVS_KEY_OTA);
        nvs_commit(h);
    }
    nvs_close(h);
    if (!found) {
        return false;
    }
    if (strcmp(want, ota_pull_current_version()) == 0) {
        snprintf(buf, len, "Đã cập nhật lên %s", want);
    } else {
        snprintf(buf, len, "Bản %s không chạy được – đã quay về %s", want, ota_pull_current_version());
    }
    return true;
}
