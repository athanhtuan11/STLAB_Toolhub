// Nhat ky vong tron THUAN (khong goi ESP-IDF) - test duoc tren may tinh (test/test_diag.c).
// Vung nho nam trong RTC RAM (khong bi xoa khi reset / panic / watchdog; MAT khi mat nguon han) -> moi dong co ma kiem
// de dong hong bi bo qua thay vi hien rac. Dong chi dung ASCII; khong co " va \ (JSON cua RainMaker khong escape).
#pragma once

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#define DIAG_LINES 28
#define DIAG_LINE_LEN 60
#define DIAG_BT_MAX 12
#define DIAG_MAGIC 0x5354D1A6u  // doi so nay khi doi cau truc diag_mem_t

typedef struct {
    uint32_t seq;  // 0 = trong
    uint32_t sum;
    char text[DIAG_LINE_LEN];
} diag_line_t;

typedef struct {
    uint32_t sum;
    uint32_t boot;  // lan khoi dong bi loi (0 = chua co)
    uint32_t bt_n;
    uint32_t bt[DIAG_BT_MAX];
    char version[16];
    char task[16];
    char reason[96];
} diag_panic_t;

typedef struct {
    uint32_t magic;
    uint32_t boots, boots_inv;  // dem khoi dong tu lan mat nguon gan nhat (inv = ~boots de kiem)
    uint32_t next_seq, next_seq_inv;
    diag_line_t line[DIAG_LINES];
    diag_panic_t panic;
} diag_mem_t;

// Goi 1 lan khi khoi dong. Tra true neu du lieu cu con dung duoc (false = da xoa trang).
bool diag_log_boot(diag_mem_t *m);
// Ghi 1 dong (tu cat ngan + thay ky tu la). KHONG tu khoa.
void diag_log_add(diag_mem_t *m, const char *text);
// Ghep cac dong MOI NHAT vua buf (cu -> moi, ngan cach " | "). Tra so dong.
int diag_log_render(const diag_mem_t *m, char *buf, size_t len);
// Dong tho moi thu `idx` (0 = moi nhat, bo qua dong hong). false = het dong.
bool diag_log_get(const diag_mem_t *m, int idx, char *buf, size_t len);
// Doi "giay tu luc khoi dong" cua lan chay nay -> "dd/mm/yyyy HH:MM:SS".
typedef void (*diag_when_fn)(uint32_t uptime_s, char *buf, size_t len);
// Dong tho -> chu cho khach doc: "01/01/2027 11:43:05 – Bơm CHẠY, mở van tưới". boot_now = lan khoi dong hien tai;
// when = NULL khi chua co gio (dong ghi luc chua co gio hien "lần 3, sau 6 giây").
void diag_line_pretty(const char *raw, uint32_t boot_now, diag_when_fn when, char *buf, size_t len);
// Dong dau ma kiem / kiem ho so loi.
void diag_panic_seal(diag_panic_t *p);
bool diag_panic_valid(const diag_panic_t *p);
// "lan 57 ban 1.5.2 task esp_timer: LoadProhibited bt 0x400d.. 0x400d.." ; chua co -> "Chưa có"
void diag_panic_render(const diag_mem_t *m, char *buf, size_t len);
