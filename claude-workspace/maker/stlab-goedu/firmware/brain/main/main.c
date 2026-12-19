// HUB chung STLab GoEdu v0.4 (ESP32-DevKitC V4 WROOM-32D; thu muc van ten brain/). Web app tu flash + WebSocket /ws + thong dich v2/v3/v4
// + 4 cong A-D (doc ID) + servo / motor L9110S / den / nut cam bien cham + ma tran 5x5, loa, nut Chay / Chon.
// Giao thuc: maker/stlab-goedu/protocol/PROTOCOL.md (muc 4, 6-15). Chan: pins.h. Chua thu tren mach that.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdbool.h>
#include <stdint.h>

#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "freertos/queue.h"
#include "freertos/semphr.h"
#include "esp_log.h"
#include "esp_err.h"
#include "esp_attr.h"
#include "esp_system.h"
#include "esp_timer.h"
#include "esp_http_server.h"
#include "esp_ota_ops.h"
#include "esp_app_desc.h"
#include "nvs_flash.h"
#include "driver/gpio.h"
#include "cJSON.h"

#include "act.h"
#include "adc.h"
#include "batt.h"
#include "led.h"
#include "netcfg.h"
#include "netval.h"
#include "pins.h"
#include "ports.h"
#include "matrix.h"
#include "prog.h"
#include "prog4.h"
#include "run4.h"
#include "sound.h"

static const char *TAG = "hub";

// ---- Hang so (PROTOCOL + spec-fw-brain-v01.md) ----
#define BATT_RUN_REFUSE_MV   6600   // pin 2S: < 6600 mV tu choi run (batt_low) – TODO chinh khi do pin that
#define BATT_RUN_STOP_MV     6400   // dang chay < 6400 mV lien tuc 2 s -> dung – TODO
#define BATT_STOP_HOLD_MS    2000
#define BATT_REPORT_MS       5000
#define IDLE_ARMED_MS        (5 * 60 * 1000)   // PROTOCOL muc 11/14: 5 phut khong su kien -> stopped idle – TODO chinh (= P4_IDLE_ARMED_MS)
_Static_assert(IDLE_ARMED_MS == P4_IDLE_ARMED_MS, "het han armed phai khop run4.h");
#define BTN_DEBOUNCE_MS      30   // TODO theo nut that
#define BTN_POLL_MS          10
#define WS_MAX_LEN           2048
#define OTA_MAX_BYTES        0x400000   // slot OTA 4 MB

extern const uint8_t index_html_gz_start[] asm("_binary_index_html_gz_start");
extern const uint8_t index_html_gz_end[] asm("_binary_index_html_gz_end");

enum { JOB_MAIN = 0, JOB_CHAIN = 1 };

typedef struct {
    int kind;
    int ev;   // chi so chuoi `on` khi JOB_CHAIN
} job_t;

static httpd_handle_t s_server = NULL;
static SemaphoreHandle_t s_send_lock = NULL;
static SemaphoreHandle_t s_state_lock = NULL;   // bao ve s_busy / s_armed / s_prog
static QueueHandle_t s_run_q = NULL;
static p4_sess_t s_sess;                        // trang thai phien (busy / armed / waiting...), doi trong s_state_lock
#define s_busy  (*(volatile bool *)&s_sess.busy)    // dang chay 1 chuoi (chinh hoac su kien)
#define s_armed (*(volatile bool *)&s_sess.armed)   // chuoi chinh xong, cho su kien
#define s_armed_deadline_ms (s_sess.deadline_ms)
static volatile bool s_ota_busy = false;
static const char *volatile s_stop_why = NULL;
static prog_run_t s_prog;                       // chuong trinh v2/v3 dang nap (chi doi khi !s_busy, trong s_state_lock)
static prog4_t s_prog4;                         // chuong trinh v4 dang nap (nhu tren)
static int s_ver = 0;                           // 2 / 3 / 4: phien ban chuong trinh dang nap (0 = chua co)

// ---- Cai mang tu app (PROTOCOL muc 16): 1 yeu cau cho xac nhan (nut Chon), dem 30 s ----
#define CONFIRM_SECS 30
#define CONFIRM_IMG  "0111010001001100000000100"   // dau ?
#define CONFIRM_COLOR 3
enum { NET_WIFI = 0, NET_NAME = 1 };

typedef struct {
    bool active;
    int what;   // NET_WIFI | NET_NAME
    char ssid[NETVAL_SSID_MAX + 1];
    char pass[NETVAL_PASS_MAX + 1];   // khong bao gio log / gui lai; memset sau khi luu
    char name[NETVAL_NAME_MAX + 1];
    char color[8];
    int64_t deadline_ms;
} net_req_t;

static net_req_t s_pend;                        // yeu cau dang cho xac nhan (doi trong s_net_lock)
static net_req_t s_apply;                       // yeu cau da xac nhan, cho timer luu + ap dung
static SemaphoreHandle_t s_net_lock = NULL;
static esp_timer_handle_t s_confirm_timer = NULL;
static esp_timer_handle_t s_apply_timer = NULL;
static volatile bool s_confirm_active = false;  // dang cho xac nhan: ma tran ?, den nhap nhanh, nut Chon/Chay doi nghia
static volatile bool s_apply_pending = false;   // da xac nhan, chua luu xong
static bool net_accept(void);
static bool net_take(net_req_t *out);

static const char SHAPES[4][7] = {"tri", "star", "circle", "square"};

static int64_t now_ms(void)
{
    return esp_timer_get_time() / 1000;
}

// ---------------------------------------------------------------------------
// Gui thong diep ws
// ---------------------------------------------------------------------------
static void send_one(int fd, const char *txt)
{
    httpd_ws_frame_t f;
    memset(&f, 0, sizeof(f));
    f.type = HTTPD_WS_TYPE_TEXT;
    f.payload = (uint8_t *)txt;
    f.len = strlen(txt);
    f.final = true;
    httpd_ws_send_frame_async(s_server, fd, &f);
}

// fd >= 0: gui 1 client; fd < 0: gui moi client ws dang noi
static void ws_send(int fd, const char *txt)
{
    if (s_server == NULL) {
        return;
    }
    xSemaphoreTake(s_send_lock, portMAX_DELAY);
    if (fd >= 0) {
        send_one(fd, txt);
    } else {
        int fds[16];
        size_t n = sizeof(fds) / sizeof(fds[0]);
        if (httpd_get_client_list(s_server, &n, fds) == ESP_OK) {
            for (size_t i = 0; i < n; i++) {
                if (httpd_ws_get_fd_info(s_server, fds[i]) == HTTPD_WS_CLIENT_WEBSOCKET) {
                    send_one(fds[i], txt);
                }
            }
        }
    }
    xSemaphoreGive(s_send_lock);
}

static int jt(char *b, size_t n, const char *type)
{
    return snprintf(b, n, "{\"t\":\"%s\"", type);
}


static const char *err_msg(const char *code)
{
    static const struct {
        const char *code;
        const char *msg;
    } MSGS[] = {
        {"busy", "Hub đang chạy chương trình khác."},
        {"batt_low", "Pin yếu, hãy thay pin mới."},
        {"bad_msg", "Thông điệp không hợp lệ."},
        {"bad_json", "Chương trình bị hỏng."},
        {"bad_version", "Phiên bản chương trình không đúng."},
        {"empty", "Chương trình hoặc khối lặp đang trống."},
        {"bad_op", "Có khối lệnh lạ."},
        {"bad_arg", "Có khối lệnh sai số hoặc thiếu số."},
        {"dup_id", "Có hai khối trùng số hiệu."},
        {"nested_repeat", "Không đặt khối lặp trong khối lặp."},
        {"empty_repeat", "Khối lặp đang trống."},
        {"too_many_blocks", "Quá nhiều khối lệnh."},
        {"bad_port", "Khối thiếu cổng hoặc cổng sai."},
        {"bad_event", "Khối sự kiện không hợp lệ."},
        {"dup_event", "Hai khối sự kiện giống nhau (cùng cổng hoặc cùng nút)."},
        {"empty_event", "Khối Khi chạm đang trống."},
        {"too_many_events", "Quá nhiều khối sự kiện (Khi chạm / Khi nhấn)."},
        {"too_deep", "Chỉ được đặt khối lặp trong khối lặp tối đa 2 lớp."},
        {"port_mismatch", "Khối cắm ở cổng không đúng loại."},
        {"bad_net", "Tên Wi-Fi hoặc mật khẩu không hợp lệ."},
        {"bad_name", "Tên hub hoặc màu không hợp lệ."},
        {"confirm_cancel", "Đã hủy cài đặt mạng."},
        {"confirm_timeout", "Hết 30 giây chưa xác nhận trên hub."},
    };
    for (size_t i = 0; i < sizeof(MSGS) / sizeof(MSGS[0]); i++) {
        if (strcmp(code, MSGS[i].code) == 0) {
            return MSGS[i].msg;
        }
    }
    return "Lỗi không rõ.";
}

static void send_err_msg(int fd, const char *code, const char *msg)
{
    char b[320];
    int o = jt(b, sizeof(b), "err");
    snprintf(b + o, sizeof(b) - (size_t)o, ",\"code\":\"%s\",\"msg\":\"%s\"}", code, msg);
    ws_send(fd, b);
}

static void send_err(int fd, const char *code)
{
    send_err_msg(fd, code, err_msg(code));
}

static const char *fw_version(void)
{
    return esp_app_get_description()->version;
}

// ghi `"proto":[2,3,4],"ports":[{"p":"A","shape":"tri","dev":"servo"},...]` (khong co dau { })
static int ports_json(char *b, size_t n)
{
    int o = snprintf(b, n, "\"proto\":[2,3,4],\"ports\":[");
    for (int i = 0; i < PORT_COUNT && o < (int)n; i++) {
        o += snprintf(b + o, n - (size_t)o, "%s{\"p\":\"%c\",\"shape\":\"%s\",\"dev\":\"%s\"}", i > 0 ? "," : "", 'A' + i,
                      SHAPES[i], prog_dev_name(ports_dev(i)));
    }
    if (o < (int)n) {
        o += snprintf(b + o, n - (size_t)o, "]");
    }
    return o;
}

static void build_hello(char *b, size_t n)
{
    int o = jt(b, n, "hello");
    o += snprintf(b + o, n - (size_t)o,
                  ",\"kind\":\"hub\",\"name\":\"%s\",\"color\":\"%s\",\"fw\":\"%s\",\"batt_mv\":%d,\"busy\":%s,"
                  "\"hub\":{\"matrix\":true,\"sound\":true,\"buttons\":[\"run\",\"sel\"],\"imu\":false},",
                  netcfg_name(), netcfg_color(), fw_version(), batt_mv(), s_busy ? "true" : "false");
    o += ports_json(b + o, n - (size_t)o);
    snprintf(b + o, n - (size_t)o, "}");
}

static void send_ports(int fd)
{
    char b[400];
    int o = jt(b, sizeof(b), "ports");
    o += snprintf(b + o, sizeof(b) - (size_t)o, ",");
    o += ports_json(b + o, sizeof(b) - (size_t)o);
    snprintf(b + o, sizeof(b) - (size_t)o, "}");
    ws_send(fd, b);
}

// Cam/rut khoi (goi tu task ports)
static void on_ports_change(void)
{
    send_ports(-1);
}

// ---------------------------------------------------------------------------
// Dung
// ---------------------------------------------------------------------------
static void send_stopped(const char *why)
{
    char b[96];
    int o = jt(b, sizeof(b), "stopped");
    snprintf(b + o, sizeof(b) - (size_t)o, ",\"why\":\"%s\"}", why);
    ws_send(-1, b);
}

// why: "client" | "button" | "batt" | "idle". Dang chay -> huy, runner gui `stopped`; ranh -> tat het + bao ngay.
// Moi lan dung deu thoat trang thai cho cham (armed).
static void request_stop(const char *why)
{
    xSemaphoreTake(s_state_lock, portMAX_DELAY);
    bool busy = s_busy;
    if (busy) {
        if (s_stop_why == NULL) {
            s_stop_why = why;
        }
    } else {
        s_armed = false;
    }
    xSemaphoreGive(s_state_lock);
    act_abort();   // motor IA = IB = 0 ngay (<= 50 ms), den tat, servo giu goc
    if (!busy) {
        act_clear_abort();
        send_stopped(why);
    }
}

// ---------------------------------------------------------------------------
// Chay chuong trinh
// ---------------------------------------------------------------------------
// Tra 0 neu xong buoc, -1 neu bi huy / khoi khong con dung cong
static int run_step(const prog_step_t *s)
{
    switch (s->op) {
    case PROG_OP_WAVE:
        return act_wave(s->port, s->arg);
    case PROG_OP_SPIN:
        return act_spin(s->port, s->arg);
    case PROG_OP_FWD:
        return act_drive(+1, +1, s->arg * 1000);
    case PROG_OP_BACK:
        return act_drive(-1, -1, s->arg * 1000);
    case PROG_OP_LEFT:
        return act_drive(-1, +1, prog_duration_ms(s));    // A lui + B tien
    case PROG_OP_RIGHT:
        return act_drive(+1, -1, prog_duration_ms(s));    // A tien + B lui
    case PROG_OP_LIGHT:
        if (act_light(s->port, s->arg) != 0) {
            return -1;
        }
        return act_wait_ms(prog_duration_ms(s));
    case PROG_OP_WAIT:
        return act_wait_ms(prog_duration_ms(s));
    default:
        return -1;
    }
}

// Chay 1 chuoi buoc, gui `step` khi bat dau moi buoc. Tra 0 hoac -1 (huy / loi cong).
static int run_chain(const prog_step_t *steps, int n)
{
    for (int i = 0; i < n; i++) {
        if (act_aborted() || s_stop_why != NULL) {
            return -1;
        }
        char b[64];
        int o = jt(b, sizeof(b), "step");
        snprintf(b + o, sizeof(b) - (size_t)o, ",\"i\":%d,\"id\":%d}", i, steps[i].id);
        ws_send(-1, b);
        if (run_step(&steps[i]) != 0) {
            return -1;
        }
    }
    return 0;
}

// ---- Phan cung cho thong dich v4 (run4.c): moi ham doi sang ma P4_* ----
static int p4_rc(int rc)
{
    return rc == 0 ? P4_OK : (rc == -1 ? P4_ABORT : P4_DEVICE);
}

static void hal_step(void *ud, int id)
{
    (void)ud;
    char b[48];
    int o = jt(b, sizeof(b), "step");
    snprintf(b + o, sizeof(b) - (size_t)o, ",\"id\":%d}", id);
    ws_send(-1, b);
}

static int hal_sleep(void *ud, int ms)
{
    (void)ud;
    return act_wait_ms(ms) == 0 ? P4_OK : P4_ABORT;
}

static int64_t hal_now(void *ud)
{
    (void)ud;
    return now_ms();
}

// Chan toi khi on_event giai phong (s_sess.wake) hoac bi huy
static int hal_wait_event(void *ud, int kind, char port)
{
    (void)ud;
    xSemaphoreTake(s_state_lock, portMAX_DELAY);
    s_sess.waiting = true;
    s_sess.wait_kind = kind;
    s_sess.wait_port = port;
    s_sess.wake = false;
    xSemaphoreGive(s_state_lock);
    while (true) {
        xSemaphoreTake(s_state_lock, portMAX_DELAY);
        bool aborted = act_aborted();
        bool woke = s_sess.wake;
        if (aborted || woke) {
            s_sess.waiting = false;
            s_sess.wake = false;
        }
        xSemaphoreGive(s_state_lock);
        if (aborted) {
            return P4_ABORT;
        }
        if (woke) {
            return P4_OK;
        }
        vTaskDelay(pdMS_TO_TICKS(10));
    }
}

static int hal_motor(void *ud, int port_idx, int dir, int speed)
{
    (void)ud;
    return p4_rc(act_motor(port_idx, dir, speed));
}

static int hal_servo(void *ud, int port_idx, int angle)
{
    (void)ud;
    return p4_rc(act_servo(port_idx, angle));
}

static int hal_light(void *ud, int port_idx, int color)
{
    (void)ud;
    return p4_rc(act_light_idx(port_idx, color));
}

static int hal_matrix(void *ud, const char *img, int color)
{
    (void)ud;
    if (act_aborted()) {
        return P4_ABORT;
    }
    if (img == NULL) {
        matrix_off();
    } else {
        matrix_show(img, color);
    }
    return P4_OK;
}

static int hal_sound(void *ud, int note)
{
    (void)ud;
    if (act_aborted()) {
        return P4_ABORT;
    }
    if (note < 0) {
        sound_off();
    } else {
        sound_play(note);
    }
    return P4_OK;
}

static const p4_hal_t P4_HAL = {NULL, hal_step, hal_sleep, hal_wait_event, hal_now, hal_motor, hal_servo, hal_light, hal_matrix, hal_sound};

static void runner_task(void *arg)
{
    (void)arg;
    job_t job;
    while (true) {
        if (xQueueReceive(s_run_q, &job, portMAX_DELAY) != pdTRUE) {
            continue;
        }
        char chain = 0;
        int rc;
        int n_ev;
        const int ver = s_ver;
        if (ver == 4) {
            n_ev = s_prog4.n_ev;
            if (job.kind == JOB_MAIN) {
                rc = p4_run_main(&s_prog4, &P4_HAL);
            } else {
                const p4_node_t *e = &s_prog4.nodes[s_prog4.ev[job.ev]];
                chain = e->op == P4_WHEN_BTN ? 's' : e->port;   // 's' = nut Chon (gui "chain":"sel")
                rc = p4_run_event(&s_prog4, job.ev, &P4_HAL);
            }
            rc = rc == P4_OK ? 0 : -1;
        } else {
            n_ev = s_prog.n_events;
            if (job.kind == JOB_MAIN) {
                rc = run_chain(s_prog.main, s_prog.n_main);
            } else {
                chain = s_prog.ev[job.ev].port;
                rc = run_chain(s_prog.ev[job.ev].steps, s_prog.ev[job.ev].n);
            }
        }
        const char *why = s_stop_why;
        xSemaphoreTake(s_state_lock, portMAX_DELAY);
        bool armed = (why == NULL && rc == 0) && n_ev > 0;
        s_armed = armed;
        if (armed) {
            s_armed_deadline_ms = now_ms() + IDLE_ARMED_MS;
        }
        s_sess.waiting = false;
        s_busy = false;
        xSemaphoreGive(s_state_lock);
        if (!armed) {
            act_motors_stop();   // xong / dung / loi: nha motor (con chuoi su kien thi motor dang quay van quay – muc 14); servo giu goc
            sound_off();
        }
        if (why != NULL) {
            act_lights_off();
            matrix_off();
            send_stopped(why);
        } else if (rc != 0) {
            // khoi bi rut/doi cong khi dang chay (khong ai bam Dung)
            act_lights_off();
            matrix_off();
            send_err_msg(-1, "port_mismatch", "Khối bị rút ra khi đang chạy.");
        } else {
            if (!armed && ver != 4) {
                act_lights_off();   // v4: hinh tren ma tran + den khoi giu nguyen toi khi chay lai (sim4 resetOutputs(false))
            }
            char b[96];
            int o = jt(b, sizeof(b), "done");
            if (chain == 's') {
                o += snprintf(b + o, sizeof(b) - (size_t)o, ",\"chain\":\"sel\"");
            } else if (chain != 0) {
                o += snprintf(b + o, sizeof(b) - (size_t)o, ",\"chain\":\"%c\"", chain);
            }
            snprintf(b + o, sizeof(b) - (size_t)o, "%s}", armed ? ",\"armed\":true" : (ver == 4 && chain == 0 ? ",\"armed\":false" : ""));
            ws_send(-1, b);
        }
    }
}

// Day 1 chuoi su kien (da dat s_busy) vao hang doi runner; day khong duoc -> tra lai trang thai ranh
static void queue_chain(int evi)
{
    job_t job = {.kind = JOB_CHAIN, .ev = evi};
    if (xQueueSend(s_run_q, &job, 0) != pdTRUE) {
        xSemaphoreTake(s_state_lock, portMAX_DELAY);
        s_busy = false;
        xSemaphoreGive(s_state_lock);
    }
}

static bool can_start_chain(void)
{
    return !s_ota_busy && batt_mv() >= BATT_RUN_REFUSE_MV;
}

// Suon nhan nut cam bien cham o cong idx (goi tu task ports): gui `event`, chay chuoi cua cong do neu ranh
// (v4: chuoi dang cho wait_touch cung duoc giai phong – run:false)
static void on_touch(int idx)
{
    char port = (char)('A' + idx);
    bool run = false;
    int evi = -1;
    xSemaphoreTake(s_state_lock, portMAX_DELAY);
    if (s_ver == 4) {
        p4_evres_t r = p4_sess_event(&s_sess, &s_prog4, P4_EV_TOUCH, port, now_ms());
        if (r.run) {
            if (can_start_chain()) {
                run = true;
                evi = r.chain;
                s_stop_why = NULL;
                act_clear_abort();
            } else {
                s_busy = false;   // pin yeu / dang OTA: khong chay, van con armed
            }
        }
    } else if (s_armed) {
        s_armed_deadline_ms = now_ms() + IDLE_ARMED_MS;   // cham la con "song"
        if (!s_busy && can_start_chain()) {
            for (int e = 0; e < s_prog.n_events; e++) {
                if (s_prog.ev[e].port == port) {
                    evi = e;
                    break;
                }
            }
            if (evi >= 0) {
                run = true;
                s_busy = true;
                s_stop_why = NULL;
                act_clear_abort();
            }
        }
    }
    xSemaphoreGive(s_state_lock);
    char b[96];
    int o = jt(b, sizeof(b), "event");
    snprintf(b + o, sizeof(b) - (size_t)o, ",\"ev\":\"touch\",\"port\":\"%c\",\"run\":%s}", port, run ? "true" : "false");
    ws_send(-1, b);
    if (run) {
        queue_chain(evi);
    }
}

// Nut Chon (v4): gui `event btn sel`; giai phong wait_btn hoac chay chuoi when_btn neu ranh
static void on_btn_sel(void)
{
    if (s_confirm_active) {   // dang cho xac nhan cai mang: nut Chon = dong y, khong gui event / chay chuoi
        net_accept();
        return;
    }
    bool run = false;
    int evi = -1;
    xSemaphoreTake(s_state_lock, portMAX_DELAY);
    if (s_ver == 4) {
        p4_evres_t r = p4_sess_event(&s_sess, &s_prog4, P4_EV_BTN, 0, now_ms());
        if (r.run) {
            if (can_start_chain()) {
                run = true;
                evi = r.chain;
                s_stop_why = NULL;
                act_clear_abort();
            } else {
                s_busy = false;
            }
        }
    }
    xSemaphoreGive(s_state_lock);
    char b[96];
    int o = jt(b, sizeof(b), "event");
    snprintf(b + o, sizeof(b) - (size_t)o, ",\"ev\":\"btn\",\"btn\":\"sel\",\"run\":%s}", run ? "true" : "false");
    ws_send(-1, b);
    if (run) {
        queue_chain(evi);
    }
}

// Gui `started` roi day chuoi chinh vao hang doi (s_busy da dat). fd < 0: gui moi client.
static void queue_main(int fd, int n_steps)
{
    char b[64];
    int o = jt(b, sizeof(b), "started");
    snprintf(b + o, sizeof(b) - (size_t)o, ",\"n\":%d}", n_steps);
    ws_send(-1, b);
    job_t job = {.kind = JOB_MAIN, .ev = 0};
    if (xQueueSend(s_run_q, &job, 0) != pdTRUE) {
        xSemaphoreTake(s_state_lock, portMAX_DELAY);
        s_busy = false;
        xSemaphoreGive(s_state_lock);
        act_motors_stop();
        send_err(fd, "busy");
    }
}

// Nut Chay: dang chay = Dung; ranh = chay lai chuong trinh nap gan nhat (RAM)
static void on_run_button(void)
{
    if (s_confirm_active) {   // nut Chay = huy cai mang, khong chay lai chuong trinh
        if (net_take(NULL)) {
            send_err(-1, "confirm_cancel");
        }
        return;
    }
    xSemaphoreTake(s_state_lock, portMAX_DELAY);
    p4_btn_action_t act = p4_sess_run_button(&s_sess);
    int n_steps = 0;
    bool start = false;
    if (act == P4_BTN_RERUN && !s_ota_busy && batt_mv() >= BATT_RUN_REFUSE_MV && s_ver != 0) {
        n_steps = s_ver == 4 ? s_prog4.n_main : s_prog.n_main;
        s_armed = false;
        s_stop_why = NULL;
        act_clear_abort();
        s_busy = true;
        s_sess.waiting = false;
        s_sess.wake = false;
        start = true;
    }
    xSemaphoreGive(s_state_lock);
    if (act == P4_BTN_STOP) {
        request_stop("button");
    } else if (start) {
        queue_main(-1, n_steps);
    }
}

// ---------------------------------------------------------------------------
// Nut Chay + nut Chon (chan: pins.h): quet 10 ms, chong doi 30 ms (TODO theo nut that), bat suon nhan
// ---------------------------------------------------------------------------
static void btn_task(void *arg)
{
    (void)arg;
    const int pins[2] = {PIN_BTN_RUN, PIN_BTN_SEL};
    int held[2] = {0, 0};
    bool pressed[2] = {false, false};
    while (true) {
        vTaskDelay(pdMS_TO_TICKS(BTN_POLL_MS));
        for (int i = 0; i < 2; i++) {
            if (gpio_get_level(pins[i]) == 0) {
                if (held[i] < BTN_DEBOUNCE_MS / BTN_POLL_MS) {
                    held[i]++;
                }
                if (held[i] >= BTN_DEBOUNCE_MS / BTN_POLL_MS && !pressed[i]) {
                    pressed[i] = true;   // suon nhan da on dinh
                    if (i == 0) {
                        on_run_button();
                    } else {
                        on_btn_sel();
                    }
                }
            } else {
                held[i] = 0;
                pressed[i] = false;
            }
        }
    }
}

static void btn_init(void)
{
    gpio_config_t io;
    memset(&io, 0, sizeof(io));
    io.pin_bit_mask = (1ULL << PIN_BTN_RUN) | (1ULL << PIN_BTN_SEL);
    io.mode = GPIO_MODE_INPUT;
    io.pull_up_en = GPIO_PULLUP_ENABLE;
    io.intr_type = GPIO_INTR_DISABLE;
    ESP_ERROR_CHECK(gpio_config(&io));
    xTaskCreate(btn_task, "btn", 4096, NULL, 10, NULL);
}

// ---------------------------------------------------------------------------
// Xu ly thong diep ws
// ---------------------------------------------------------------------------
// Cong cua id khoi (buoc hoac when_touch) – de bao `port_mismatch` neu ro cong
static char port_of_id(const prog_run_t *r, int id)
{
    for (int i = 0; i < r->n_main; i++) {
        if (r->main[i].id == id) {
            return r->main[i].port;
        }
    }
    for (int e = 0; e < r->n_events; e++) {
        if (r->ev[e].id == id) {
            return r->ev[e].port;
        }
        for (int i = 0; i < r->ev[e].n; i++) {
            if (r->ev[e].steps[i].id == id) {
                return r->ev[e].steps[i].port;
            }
        }
    }
    return 0;
}

static bool step_is_drive(prog_op_t op)
{
    return op == PROG_OP_FWD || op == PROG_OP_BACK || op == PROG_OP_LEFT || op == PROG_OP_RIGHT;
}

// Khop cong - loai khoi (muc 7/10) + xe lap ghep (fwd/back/left/right can motor o cong A va B). Tra true neu sai, da bao loi.
static bool report_mismatch(int fd, const prog_run_t *r)
{
    prog_dev_t devs[PROG_PORT_COUNT];
    for (int i = 0; i < PROG_PORT_COUNT; i++) {
        devs[i] = ports_dev(i);
    }
    int ids[16];
    int n = prog_mismatch(r, devs, ids, (int)(sizeof(ids) / sizeof(ids[0])));
    char port = n > 0 ? port_of_id(r, ids[0]) : 0;
    if (n == 0) {
        bool drive = false;
        for (int i = 0; i < r->n_main; i++) {
            drive = drive || step_is_drive(r->main[i].op);
        }
        for (int e = 0; e < r->n_events; e++) {
            for (int i = 0; i < r->ev[e].n; i++) {
                drive = drive || step_is_drive(r->ev[e].steps[i].op);
            }
        }
        if (drive && (devs[0] != PROG_DEV_MOTOR || devs[1] != PROG_DEV_MOTOR)) {
            port = devs[0] != PROG_DEV_MOTOR ? 'A' : 'B';
            n = 1;
        }
    }
    if (n == 0) {
        return false;
    }
    char msg[128];
    if (port >= 'A' && port <= 'D') {
        snprintf(msg, sizeof(msg), "Khối cắm ở cổng %c không đúng loại.", port);
        send_err_msg(fd, "port_mismatch", msg);
    } else {
        send_err(fd, "port_mismatch");
    }
    return true;
}

static void on_run23(int fd, const cJSON *root)
{
    static prog_run_t tmp;   // chi task httpd goi ham nay (1 task) nen dung chung duoc
    const char *err = NULL;
    if (prog_parse_run(root, &tmp, &err) < 0) {
        send_err(fd, err != NULL ? err : "bad_json");
        return;
    }
    if (report_mismatch(fd, &tmp)) {
        return;
    }
    if (s_busy || s_ota_busy) {
        send_err(fd, "busy");
        return;
    }
    if (batt_mv() < BATT_RUN_REFUSE_MV) {
        send_err(fd, "batt_low");
        return;
    }
    xSemaphoreTake(s_state_lock, portMAX_DELAY);
    if (s_busy) {
        xSemaphoreGive(s_state_lock);
        send_err(fd, "busy");
        return;
    }
    memcpy(&s_prog, &tmp, sizeof(s_prog));
    const cJSON *jv = cJSON_GetObjectItemCaseSensitive(root, "v");
    s_ver = (cJSON_IsNumber(jv) && jv->valuedouble == 3.0) ? 3 : 2;
    s_sess.have_prog = true;
    s_armed = false;   // `run` moi thay chuong trinh cu
    s_stop_why = NULL;
    act_clear_abort();
    s_busy = true;
    xSemaphoreGive(s_state_lock);
    queue_main(fd, tmp.n_main);
}

// Khop cong - loai khoi v4 (muc 15, prog4_mismatch) – bao `port_mismatch` kem cong cua khoi sai dau tien. Tra true neu sai.
static bool report_mismatch4(int fd, const prog4_t *p)
{
    prog_dev_t devs[PROG_PORT_COUNT];
    for (int i = 0; i < PROG_PORT_COUNT; i++) {
        devs[i] = ports_dev(i);
    }
    int ids[16];
    int n = prog4_mismatch(p, devs, ids, (int)(sizeof(ids) / sizeof(ids[0])));
    if (n == 0) {
        return false;
    }
    char port = prog4_port_of_id(p, ids[0]);
    if (port >= 'A' && port <= 'D') {
        char msg[128];
        snprintf(msg, sizeof(msg), "Khối cắm ở cổng %c không đúng loại.", port);
        send_err_msg(fd, "port_mismatch", msg);
    } else {
        send_err_msg(fd, "port_mismatch", "Khối Lái xe cần động cơ ở cả cổng A và B.");
    }
    return true;
}

static void on_run4(int fd, const cJSON *root)
{
    static prog4_t tmp4;   // chi task httpd goi ham nay
    const char *err = NULL;
    if (prog4_parse(root, &tmp4, &err) < 0) {
        send_err(fd, err != NULL ? err : "bad_json");
        return;
    }
    if (report_mismatch4(fd, &tmp4)) {
        return;
    }
    if (s_busy || s_ota_busy) {
        send_err(fd, "busy");
        return;
    }
    if (batt_mv() < BATT_RUN_REFUSE_MV) {
        send_err(fd, "batt_low");
        return;
    }
    xSemaphoreTake(s_state_lock, portMAX_DELAY);
    if (s_busy) {
        xSemaphoreGive(s_state_lock);
        send_err(fd, "busy");
        return;
    }
    memcpy(&s_prog4, &tmp4, sizeof(s_prog4));
    s_ver = 4;
    s_sess.have_prog = true;
    s_armed = false;
    s_stop_why = NULL;
    act_clear_abort();
    s_busy = true;
    s_sess.waiting = false;
    s_sess.wake = false;
    xSemaphoreGive(s_state_lock);
    queue_main(fd, tmp4.n_main);
}

// Phien ban tai lieu trong `run`/`dry`: so nguyen `v`, khong co/sai -> 0
static int doc_ver(const cJSON *root)
{
    const cJSON *jv = cJSON_GetObjectItemCaseSensitive(root, "v");
    return cJSON_IsNumber(jv) ? (int)jv->valuedouble : 0;
}

static void on_run(int fd, const cJSON *root)
{
    if (s_confirm_active || s_apply_pending) {
        send_err(fd, "busy");
        return;
    }
    if (doc_ver(root) == 4) {
        on_run4(fd, root);
    } else {
        on_run23(fd, root);
    }
}

// `dry` v4: kiem + bung, khong chay -> {"t":"dry","expand":[[id,"op",ms],...]|null,"mismatch":[ids]}
// (expand = null neu co repeat mai mai / wait_touch / wait_btn; mismatch theo cong dang cam). TODO PROTOCOL chua chot dang dry v4.
static void on_dry4(int fd, const cJSON *root)
{
    static prog4_t tmp4;
    const char *err = NULL;
    if (prog4_parse(root, &tmp4, &err) < 0) {
        send_err(fd, err != NULL ? err : "bad_json");
        return;
    }
    char *b = (char *)malloc(8192);
    if (b == NULL) {
        send_err(fd, "busy");
        return;
    }
    const size_t n = 8192;
    int ids[P4_MAX_NODES * 4];
    p4_op_t ops[P4_MAX_NODES * 4];
    int ms[P4_MAX_NODES * 4];
    int cnt = prog4_expand(&tmp4, ids, ops, ms, P4_MAX_NODES * 4);
    int o = jt(b, n, "dry");
    o += snprintf(b + o, n - (size_t)o, ",\"expand\":");
    if (cnt < 0) {
        o += snprintf(b + o, n - (size_t)o, "null");
    } else {
        o += snprintf(b + o, n - (size_t)o, "[");
        for (int i = 0; i < cnt && o < (int)n - 64; i++) {
            o += snprintf(b + o, n - (size_t)o, "%s[%d,\"%s\",%d]", i > 0 ? "," : "", ids[i], prog4_op_name(ops[i]), ms[i]);
        }
        o += snprintf(b + o, n - (size_t)o, "]");
    }
    prog_dev_t devs[PROG_PORT_COUNT];
    for (int i = 0; i < PROG_PORT_COUNT; i++) {
        devs[i] = ports_dev(i);
    }
    int mm[16];
    int k = prog4_mismatch(&tmp4, devs, mm, 16);
    o += snprintf(b + o, n - (size_t)o, ",\"mismatch\":[");
    for (int i = 0; i < k; i++) {
        o += snprintf(b + o, n - (size_t)o, "%s%d", i > 0 ? "," : "", mm[i]);
    }
    snprintf(b + o, n - (size_t)o, "]}");
    ws_send(fd, b);
    free(b);
}

static int steps_json(char *b, size_t n, const prog_step_t *st, int cnt)
{
    int o = snprintf(b, n, "[");
    for (int i = 0; i < cnt && o < (int)n; i++) {
        o += snprintf(b + o, n - (size_t)o, "%s[%d,\"%s\",\"%c\",%d]", i > 0 ? "," : "", st[i].id, prog_op_name(st[i].op),
                      st[i].port != 0 ? st[i].port : ' ', st[i].arg);
    }
    if (o < (int)n) {
        o += snprintf(b + o, n - (size_t)o, "]");
    }
    return o;
}

static void on_dry(int fd, const cJSON *root)
{
    if (doc_ver(root) == 4) {
        on_dry4(fd, root);
        return;
    }
    static prog_run_t tmp;
    const char *err = NULL;
    if (prog_parse_run(root, &tmp, &err) < 0) {
        send_err(fd, err != NULL ? err : "bad_json");
        return;
    }
    char *b = (char *)malloc(4096);
    if (b == NULL) {
        send_err(fd, "busy");
        return;
    }
    size_t n = 4096;
    int o = jt(b, n, "dry");
    int ver = 2;
    const cJSON *jv = cJSON_GetObjectItemCaseSensitive(root, "v");
    if (cJSON_IsNumber(jv)) {
        ver = (int)jv->valuedouble;
    }
    if (ver == 3) {
        o += snprintf(b + o, n - (size_t)o, ",\"main\":");
        o += steps_json(b + o, n - (size_t)o, tmp.main, tmp.n_main);
        o += snprintf(b + o, n - (size_t)o, ",\"on\":{");
        for (int e = 0; e < tmp.n_events; e++) {
            o += snprintf(b + o, n - (size_t)o, "%s\"%c\":", e > 0 ? "," : "", tmp.ev[e].port);
            o += steps_json(b + o, n - (size_t)o, tmp.ev[e].steps, tmp.ev[e].n);
        }
        snprintf(b + o, n - (size_t)o, "}}");
    } else {
        o += snprintf(b + o, n - (size_t)o, ",\"steps\":");
        o += steps_json(b + o, n - (size_t)o, tmp.main, tmp.n_main);
        snprintf(b + o, n - (size_t)o, "}");
    }
    ws_send(fd, b);
    free(b);
}

// ---------------------------------------------------------------------------
// Cai mang tu app (PROTOCOL muc 16)
// ---------------------------------------------------------------------------
static void send_net(int fd)
{
    char ssid[33];
    char ip[16];
    char ap[33];
    netcfg_saved_ssid(ssid, sizeof(ssid));
    netcfg_sta_ip(ip, sizeof(ip));
    netcfg_ap_ssid(ap, sizeof(ap));
    cJSON *o = cJSON_CreateObject();
    if (o == NULL) {
        return;
    }
    cJSON_AddStringToObject(o, "t", "net");
    cJSON_AddStringToObject(o, "name", netcfg_name());
    cJSON_AddStringToObject(o, "color", netcfg_color());
    cJSON_AddStringToObject(o, "ssid", ssid);   // chi SSID; khong bao gio gui mat khau
    cJSON_AddBoolToObject(o, "sta", netcfg_sta_connected());
    cJSON_AddStringToObject(o, "ip", ip);
    cJSON_AddBoolToObject(o, "ap", netcfg_ap_on());
    cJSON_AddStringToObject(o, "ap_ssid", ap);
    char *txt = cJSON_PrintUnformatted(o);
    cJSON_Delete(o);
    if (txt != NULL) {
        ws_send(fd, txt);
        cJSON_free(txt);
    }
}

static void send_net_scan(int fd, const netcfg_ap_t *aps, int n)
{
    cJSON *o = cJSON_CreateObject();
    cJSON *arr = cJSON_CreateArray();
    if (o == NULL || arr == NULL) {
        cJSON_Delete(o);
        cJSON_Delete(arr);
        return;
    }
    cJSON_AddStringToObject(o, "t", "net_scan");
    for (int i = 0; i < n; i++) {
        cJSON *e = cJSON_CreateObject();
        if (e == NULL) {
            break;
        }
        cJSON_AddStringToObject(e, "ssid", aps[i].ssid);
        cJSON_AddNumberToObject(e, "rssi", aps[i].rssi);
        cJSON_AddBoolToObject(e, "lock", aps[i].lock);
        cJSON_AddItemToArray(arr, e);
    }
    cJSON_AddItemToObject(o, "aps", arr);
    char *txt = cJSON_PrintUnformatted(o);
    cJSON_Delete(o);
    if (txt != NULL) {
        ws_send(fd, txt);
        cJSON_free(txt);
    }
}

// Quet xong (task su kien Wi-Fi): gui MOI client
static void on_scan_result(const netcfg_ap_t *aps, int n)
{
    send_net_scan(-1, aps, n);
}

// STA co IP / mat ket noi: gui `net` cho moi client
static void on_net_change(void)
{
    send_net(-1);
}

static void send_what(const char *type, int what, bool with_secs)
{
    char b[80];
    int o = jt(b, sizeof(b), type);
    o += snprintf(b + o, sizeof(b) - (size_t)o, ",\"what\":\"%s\"", what == NET_WIFI ? "wifi" : "name");
    if (with_secs) {
        o += snprintf(b + o, sizeof(b) - (size_t)o, ",\"secs\":%d", CONFIRM_SECS);
    }
    snprintf(b + o, sizeof(b) - (size_t)o, "}");
    ws_send(-1, b);
}

// Lay + xoa yeu cau dang cho (neu co); tat ma tran. Tra true neu co. out co the NULL.
static bool net_take(net_req_t *out)
{
    xSemaphoreTake(s_net_lock, portMAX_DELAY);
    bool had = s_pend.active;
    if (had && out != NULL) {
        memcpy(out, &s_pend, sizeof(*out));
    }
    memset(&s_pend, 0, sizeof(s_pend));
    s_confirm_active = false;
    esp_timer_stop(s_confirm_timer);
    xSemaphoreGive(s_net_lock);
    if (had) {
        matrix_off();
    }
    return had;
}

// Nut Chon trong luc cho: dong y -> giao timer luu NVS + ap dung (khong chan task nut)
static bool net_accept(void)
{
    xSemaphoreTake(s_net_lock, portMAX_DELAY);
    if (!s_pend.active) {
        xSemaphoreGive(s_net_lock);
        return false;
    }
    memcpy(&s_apply, &s_pend, sizeof(s_apply));
    memset(&s_pend, 0, sizeof(s_pend));
    s_confirm_active = false;
    s_apply_pending = true;
    esp_timer_stop(s_confirm_timer);
    xSemaphoreGive(s_net_lock);
    matrix_off();
    esp_timer_stop(s_apply_timer);
    esp_timer_start_once(s_apply_timer, 50 * 1000);
    return true;
}

// Task timer: luu NVS -> net_ok (moi client) -> ap dung (Wi-Fi: noi STA moi; ten: khoi dong lai sau 1 s)
static void net_apply_cb(void *arg)
{
    (void)arg;
    const int what = s_apply.what;
    bool ok = what == NET_WIFI ? netcfg_wifi_save(s_apply.ssid, s_apply.pass) : netcfg_name_save(s_apply.name, s_apply.color);
    memset(&s_apply, 0, sizeof(s_apply));   // xoa mat khau
    if (!ok) {
        s_apply_pending = false;
        send_err_msg(-1, what == NET_WIFI ? "bad_net" : "bad_name", "Không lưu được cài đặt, hãy thử lại.");
        return;
    }
    send_what("net_ok", what, false);
    if (what == NET_WIFI) {
        netcfg_wifi_apply();
        s_apply_pending = false;
        send_net(-1);
    } else {
        netcfg_restart_later(1000);   // s_apply_pending giu true toi khi khoi dong lai
    }
}

static void net_confirm_timeout_cb(void *arg)
{
    (void)arg;
    bool expired = false;
    xSemaphoreTake(s_net_lock, portMAX_DELAY);
    if (s_pend.active && now_ms() >= s_pend.deadline_ms) {
        memset(&s_pend, 0, sizeof(s_pend));
        s_confirm_active = false;
        expired = true;
    }
    xSemaphoreGive(s_net_lock);
    if (expired) {
        matrix_off();
        send_err(-1, "confirm_timeout");
    }
}

// Bat dau cho xac nhan (thay yeu cau cu, dem lai 30 s). rq bi xoa sau khi sao chep.
static void net_begin(net_req_t *rq)
{
    matrix_show(CONFIRM_IMG, CONFIRM_COLOR);
    led_set_status(LED_ST_CONFIRM);
    send_what("confirm", rq->what, true);
    rq->active = true;
    rq->deadline_ms = now_ms() + CONFIRM_SECS * 1000;
    xSemaphoreTake(s_net_lock, portMAX_DELAY);
    memcpy(&s_pend, rq, sizeof(s_pend));
    s_confirm_active = true;
    esp_timer_stop(s_confirm_timer);
    esp_timer_start_once(s_confirm_timer, (uint64_t)CONFIRM_SECS * 1000000ULL);
    xSemaphoreGive(s_net_lock);
    memset(rq, 0, sizeof(*rq));
}

static bool net_refused(int fd)
{
    if (s_busy || s_ota_busy || s_apply_pending) {
        send_err(fd, "busy");
        return true;
    }
    return false;
}

static void on_net_scan(int fd)
{
    if (!netcfg_scan_start()) {
        send_net_scan(fd, NULL, 0);   // khong quet duoc: bao danh sach rong de app khong cho mai
    }
}

static void on_net_set(int fd, const cJSON *root)
{
    const cJSON *js = cJSON_GetObjectItemCaseSensitive(root, "ssid");
    const cJSON *jp = cJSON_GetObjectItemCaseSensitive(root, "pass");
    const bool have = cJSON_IsString(js) && js->valuestring != NULL && cJSON_IsString(jp) && jp->valuestring != NULL;
    if (!have || !netval_ssid_ok(js->valuestring) || !netval_pass_ok(jp->valuestring)) {
        send_err(fd, "bad_net");
        return;
    }
    if (net_refused(fd)) {
        return;
    }
    net_req_t rq;
    memset(&rq, 0, sizeof(rq));
    rq.what = NET_WIFI;
    snprintf(rq.ssid, sizeof(rq.ssid), "%s", js->valuestring);
    snprintf(rq.pass, sizeof(rq.pass), "%s", jp->valuestring);
    memset(jp->valuestring, 0, strlen(jp->valuestring));   // xoa ban mat khau trong cay JSON
    net_begin(&rq);
}

static void on_name_set(int fd, const cJSON *root)
{
    const cJSON *jn = cJSON_GetObjectItemCaseSensitive(root, "name");
    const cJSON *jc = cJSON_GetObjectItemCaseSensitive(root, "color");
    const bool have = cJSON_IsString(jn) && jn->valuestring != NULL && cJSON_IsString(jc) && jc->valuestring != NULL;
    if (!have || !netval_name_ok(jn->valuestring) || !netval_color_ok(jc->valuestring)) {
        send_err(fd, "bad_name");
        return;
    }
    if (net_refused(fd)) {
        return;
    }
    net_req_t rq;
    memset(&rq, 0, sizeof(rq));
    rq.what = NET_NAME;
    snprintf(rq.name, sizeof(rq.name), "%s", jn->valuestring);
    snprintf(rq.color, sizeof(rq.color), "%s", jc->valuestring);
    net_begin(&rq);
}

static void on_net_cancel(void)
{
    if (net_take(NULL)) {
        send_err(-1, "confirm_cancel");
    }
}

static void net_init(void)
{
    s_net_lock = xSemaphoreCreateMutex();
    const esp_timer_create_args_t ca = {.callback = net_confirm_timeout_cb, .arg = NULL, .dispatch_method = ESP_TIMER_TASK, .name = "net_confirm"};
    const esp_timer_create_args_t aa = {.callback = net_apply_cb, .arg = NULL, .dispatch_method = ESP_TIMER_TASK, .name = "net_apply"};
    ESP_ERROR_CHECK(esp_timer_create(&ca, &s_confirm_timer));
    ESP_ERROR_CHECK(esp_timer_create(&aa, &s_apply_timer));
    netcfg_set_callbacks(on_net_change, on_scan_result);
}

static void handle_msg(int fd, const char *text)
{
    cJSON *root = cJSON_Parse(text);
    const cJSON *jt_ = cJSON_IsObject(root) ? cJSON_GetObjectItemCaseSensitive(root, "t") : NULL;
    if (!cJSON_IsString(jt_) || jt_->valuestring == NULL) {
        send_err(fd, "bad_msg");
        cJSON_Delete(root);
        return;
    }
    const char *t = jt_->valuestring;
    if (strcmp(t, "hello") == 0) {
        char b[640];
        build_hello(b, sizeof(b));
        ws_send(fd, b);
    } else if (strcmp(t, "run") == 0) {
        on_run(fd, root);
    } else if (strcmp(t, "stop") == 0) {
        request_stop("client");
    } else if (strcmp(t, "dry") == 0) {
        on_dry(fd, root);
    } else if (strcmp(t, "net_get") == 0) {
        send_net(fd);
    } else if (strcmp(t, "net_scan") == 0) {
        on_net_scan(fd);
    } else if (strcmp(t, "net_set") == 0) {
        on_net_set(fd, root);
    } else if (strcmp(t, "name_set") == 0) {
        on_name_set(fd, root);
    } else if (strcmp(t, "net_cancel") == 0) {
        on_net_cancel();
    } else {
        send_err(fd, "bad_msg");   // hub khong co `cal`
    }
    cJSON_Delete(root);
}

static esp_err_t ws_handler(httpd_req_t *req)
{
    if (req->method == HTTP_GET) {
        return ESP_OK;   // bat tay ws xong
    }
    int fd = httpd_req_to_sockfd(req);
    httpd_ws_frame_t f;
    memset(&f, 0, sizeof(f));
    f.type = HTTPD_WS_TYPE_TEXT;
    esp_err_t e = httpd_ws_recv_frame(req, &f, 0);
    if (e != ESP_OK) {
        return e;
    }
    if (f.len == 0) {
        return ESP_OK;
    }
    if (f.len > WS_MAX_LEN) {
        send_err(fd, "bad_msg");
        return ESP_FAIL;
    }
    uint8_t *buf = (uint8_t *)calloc(1, f.len + 1);
    if (buf == NULL) {
        return ESP_ERR_NO_MEM;
    }
    f.payload = buf;
    e = httpd_ws_recv_frame(req, &f, f.len);
    if (e == ESP_OK) {
        if (f.type == HTTPD_WS_TYPE_TEXT) {
            handle_msg(fd, (const char *)buf);
            memset(buf, 0, f.len);   // buffer co the chua mat khau Wi-Fi
        } else {
            send_err(fd, "bad_msg");
        }
    }
    memset(buf, 0, f.len);
    free(buf);
    return e;
}

// ---------------------------------------------------------------------------
// HTTP: /, /info, /ota
// ---------------------------------------------------------------------------
static esp_err_t root_get(httpd_req_t *req)
{
    httpd_resp_set_type(req, "text/html; charset=utf-8");
    httpd_resp_set_hdr(req, "Content-Encoding", "gzip");
    httpd_resp_set_hdr(req, "Cache-Control", "no-cache");
    return httpd_resp_send(req, (const char *)index_html_gz_start, (ssize_t)(index_html_gz_end - index_html_gz_start));
}

static esp_err_t info_get(httpd_req_t *req)
{
    char b[640];
    build_hello(b, sizeof(b));
    httpd_resp_set_type(req, "application/json");
    httpd_resp_set_hdr(req, "Cache-Control", "no-store");
    return httpd_resp_sendstr(req, b);
}

static void ota_drain(httpd_req_t *req)
{
    char tmp[256];
    size_t left = req->content_len < 16384 ? req->content_len : 16384;
    while (left > 0) {
        int r = httpd_req_recv(req, tmp, left < sizeof(tmp) ? left : sizeof(tmp));
        if (r <= 0) {
            break;
        }
        left -= (size_t)r;
    }
}

// POST /ota: body = .bin tho, header X-OTA-Key (khoa trong NVS, dat bang lenh UART OTAKEY)
static esp_err_t ota_post(httpd_req_t *req)
{
    char given[72] = "";
    size_t hl = httpd_req_get_hdr_value_len(req, "X-OTA-Key");
    bool auth = false;
    if (hl > 0 && hl < sizeof(given)) {
        if (httpd_req_get_hdr_value_str(req, "X-OTA-Key", given, sizeof(given)) == ESP_OK) {
            auth = ota_key_check(given);
        }
    }
    memset(given, 0, sizeof(given));
    if (!auth) {
        ota_drain(req);
        ESP_LOGW(TAG, "OTA tu choi: thieu/sai khoa hoac chua cai khoa");
        httpd_resp_set_status(req, "403 Forbidden");
        httpd_resp_set_type(req, "text/plain");
        return httpd_resp_sendstr(req, "Khoa OTA sai/thieu");
    }
    if (s_ota_busy || s_busy) {
        httpd_resp_set_status(req, "409 Conflict");
        httpd_resp_set_type(req, "text/plain");
        return httpd_resp_sendstr(req, "Xe dang ban");
    }
    size_t total = req->content_len;
    if (total == 0 || total > OTA_MAX_BYTES) {
        ota_drain(req);
        return httpd_resp_send_err(req, HTTPD_400_BAD_REQUEST, "kich thuoc khong hop le (toi da 4 MB)");
    }
    const esp_partition_t *part = esp_ota_get_next_update_partition(NULL);
    if (part == NULL) {
        return httpd_resp_send_err(req, HTTPD_500_INTERNAL_SERVER_ERROR, "khong co phan vung OTA");
    }
    s_ota_busy = true;
    ESP_LOGI(TAG, "OTA bat dau %u byte -> %s", (unsigned)total, part->label);
    esp_ota_handle_t oh = 0;
    esp_err_t e = esp_ota_begin(part, total, &oh);
    if (e != ESP_OK) {
        s_ota_busy = false;
        ESP_LOGE(TAG, "esp_ota_begin loi %s", esp_err_to_name(e));
        return httpd_resp_send_err(req, HTTPD_500_INTERNAL_SERVER_ERROR, "khong bat dau duoc OTA");
    }
    char *buf = malloc(4096);
    if (buf == NULL) {
        esp_ota_abort(oh);
        s_ota_busy = false;
        return httpd_resp_send_err(req, HTTPD_500_INTERNAL_SERVER_ERROR, "het bo nho");
    }
    size_t got = 0;
    int timeouts = 0;
    int bad = 0;   // 0 ok, 400 anh hong, 500 loi khac
    while (got < total) {
        size_t want = total - got < 4096 ? total - got : 4096;
        int r = httpd_req_recv(req, buf, want);
        if (r == HTTPD_SOCK_ERR_TIMEOUT) {
            if (++timeouts > 4) {
                bad = 500;
                break;
            }
            continue;
        }
        if (r <= 0) {
            bad = 500;
            break;
        }
        timeouts = 0;
        e = esp_ota_write(oh, buf, (size_t)r);
        if (e != ESP_OK) {
            bad = (e == ESP_ERR_OTA_VALIDATE_FAILED) ? 400 : 500;
            break;
        }
        got += (size_t)r;
    }
    free(buf);
    if (bad == 0) {
        e = esp_ota_end(oh);
        if (e != ESP_OK) {
            bad = (e == ESP_ERR_OTA_VALIDATE_FAILED) ? 400 : 500;
        }
    } else {
        esp_ota_abort(oh);
    }
    if (bad == 0) {
        e = esp_ota_set_boot_partition(part);
        if (e != ESP_OK) {
            bad = 500;
        }
    }
    if (bad != 0) {
        s_ota_busy = false;
        ESP_LOGE(TAG, "OTA that bai (%s) sau %u byte - giu ban cu", esp_err_to_name(e), (unsigned)got);
        return httpd_resp_send_err(req, bad == 400 ? HTTPD_400_BAD_REQUEST : HTTPD_500_INTERNAL_SERVER_ERROR,
                                   bad == 400 ? "anh firmware hong" : "loi ghi OTA");
    }
    ESP_LOGI(TAG, "OTA xong %u byte - khoi dong lai", (unsigned)got);
    httpd_resp_set_type(req, "text/plain");
    esp_err_t r = httpd_resp_sendstr(req, "OK, khoi dong lai");
    vTaskDelay(pdMS_TO_TICKS(500));
    esp_restart();
    return r;
}

static void http_start(void)
{
    static const httpd_uri_t uris[] = {
        {.uri = "/", .method = HTTP_GET, .handler = root_get, .user_ctx = NULL},
        {.uri = "/info", .method = HTTP_GET, .handler = info_get, .user_ctx = NULL},
        {.uri = "/ota", .method = HTTP_POST, .handler = ota_post, .user_ctx = NULL},
        {.uri = "/ws", .method = HTTP_GET, .handler = ws_handler, .user_ctx = NULL, .is_websocket = true,
         .handle_ws_control_frames = false},
    };
    httpd_config_t c = HTTPD_DEFAULT_CONFIG();
    c.stack_size = 8192;
    c.max_uri_handlers = 8;
    c.lru_purge_enable = true;
    c.send_wait_timeout = 3;
    if (httpd_start(&s_server, &c) != ESP_OK) {
        ESP_LOGE(TAG, "khong mo duoc HTTP server");
        s_server = NULL;
        return;
    }
    for (size_t i = 0; i < sizeof(uris) / sizeof(uris[0]); i++) {
        ESP_ERROR_CHECK(httpd_register_uri_handler(s_server, &uris[i]));
    }
}

// ---------------------------------------------------------------------------
// Trong nom: pin (dung khi yeu, bao 5 s), het han cho cham, den trang thai, danh dau OTA hop le
// ---------------------------------------------------------------------------
static void housekeeping_task(void *arg)
{
    (void)arg;
    int low_ms = 0;
    int report_ms = 0;
    bool marked = false;
    bool batt_shown = false;
    led_status_t last = (led_status_t)-1;
    while (true) {
        vTaskDelay(pdMS_TO_TICKS(500));
        int mv = batt_mv();

        led_status_t st = s_confirm_active ? LED_ST_CONFIRM : ((mv > 0 && mv < BATT_RUN_REFUSE_MV) ? LED_ST_BATT_LOW : netcfg_eye_status());
        if (st != last) {
            last = st;
            led_set_status(st);
        }

        // Pin yeu (< nguong tu choi run): ma tran bao dau cham than khi ranh; het yeu -> tat
        bool low = mv > 0 && mv < BATT_RUN_REFUSE_MV;
        if (s_confirm_active) {
            batt_shown = false;   // ma tran dang bao xac nhan; het cho thi ve trang thai binh thuong o vong sau
        } else if (low && !s_busy && !batt_shown) {
            matrix_show_batt_low();
            batt_shown = true;
        } else if (!low && batt_shown) {
            matrix_off();
            batt_shown = false;
        }

        if (s_busy && mv > 0 && mv < BATT_RUN_STOP_MV) {
            low_ms += 500;
            if (low_ms >= BATT_STOP_HOLD_MS) {
                request_stop("batt");
                low_ms = 0;
            }
        } else {
            low_ms = 0;
        }

        if (s_armed && !s_busy && now_ms() > s_armed_deadline_ms) {
            request_stop("idle");
        }

        report_ms += 500;
        if (report_ms >= BATT_REPORT_MS) {
            report_ms = 0;
            char b[48];
            int o = jt(b, sizeof(b), "batt");
            snprintf(b + o, sizeof(b) - (size_t)o, ",\"mv\":%d}", mv);
            ws_send(-1, b);
        }

        // Wi-Fi (STA hoac AP) + HTTP da chay on -> bo rollback
        if (!marked && s_server != NULL && (netcfg_sta_connected() || netcfg_ap_on())) {
            marked = true;
            esp_err_t e = esp_ota_mark_app_valid_cancel_rollback();
            ESP_LOGI(TAG, "danh dau ban hop le (%s)", esp_err_to_name(e));
        }
    }
}

void app_main(void)
{
    esp_err_t e = nvs_flash_init();
    if (e == ESP_ERR_NVS_NO_FREE_PAGES || e == ESP_ERR_NVS_NEW_VERSION_FOUND) {
        ESP_ERROR_CHECK(nvs_flash_erase());
        e = nvs_flash_init();
    }
    ESP_ERROR_CHECK(e);

    s_send_lock = xSemaphoreCreateMutex();
    s_state_lock = xSemaphoreCreateMutex();
    s_run_q = xQueueCreate(1, sizeof(job_t));

    act_init();       // 8 chan IN L9110S = LOW ngay khi len dien
    led_init();
    matrix_init();    // 25 LED 5x5 (hong -> van chay, chi mat hien thi)
    sound_init();
    ESP_ERROR_CHECK(adc_hub_init() ? ESP_OK : ESP_FAIL);
    batt_init();
    btn_init();
    xTaskCreate(runner_task, "runner", 6144, NULL, 5, NULL);
    ports_init(on_ports_change, on_touch);

    net_init();
    netcfg_start();
    http_start();
    xTaskCreate(housekeeping_task, "house", 4096, NULL, 3, NULL);
    ESP_LOGI(TAG, "hub %s san sang (%d cong)", fw_version(), PORT_COUNT);
}
