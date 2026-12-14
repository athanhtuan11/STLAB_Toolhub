// Chay chuong trinh hub v4 (PROTOCOL.md muc 14): thong dich cay + bo quyet dinh su kien/nut. C thuan, khong phu thuoc ESP-IDF
// (phan cung di qua p4_hal_t) nen mo phong thoi gian duoc tren may tinh (tests/run_sim4.c).
#pragma once

#include <stdbool.h>
#include <stdint.h>

#include "prog4.h"

#ifdef __cplusplus
extern "C" {
#endif

#define P4_LOOP_MIN_MS   10                  // repeat mai mai: moi vong toi thieu 10 ms (muc 15)
#define P4_IDLE_ARMED_MS (5 * 60 * 1000)     // cho su kien toi da 5 phut -> stopped idle (TODO chinh khi co hub that)

enum { P4_EV_TOUCH = 0, P4_EV_BTN = 1 };
enum { P4_OK = 0, P4_ABORT = -1, P4_DEVICE = -2 };

// Phan cung. Moi ham tra P4_OK / P4_ABORT (bi dung) / P4_DEVICE (khoi bi rut, sai loai).
typedef struct {
    void *ud;
    void (*on_step)(void *ud, int id);
    int (*sleep_ms)(void *ud, int ms);                       // cho ms (co the huy)
    int (*wait_event)(void *ud, int kind, char port);        // chan toi khi su kien khop (wait_touch/wait_btn) hoac huy
    int64_t (*now_ms)(void *ud);
    int (*motor)(void *ud, int port_idx, int dir, int speed);   // dir 0 = dung; dir +1/-1, speed 10..100 %
    int (*servo)(void *ud, int port_idx, int angle);
    int (*light)(void *ud, int port_idx, int color);          // 0..5 (5 = tat)
    int (*matrix)(void *ud, const char *img, int color);      // img NULL = tat
    int (*sound)(void *ud, int note);                         // note < 0 = tat loa
} p4_hal_t;

// Chay danh sach khoi (chi so node). Tra P4_OK / P4_ABORT / P4_DEVICE.
int p4_run_list(const prog4_t *p, const uint8_t *list, int n, const p4_hal_t *h);
int p4_run_main(const prog4_t *p, const p4_hal_t *h);
int p4_run_event(const prog4_t *p, int ev_index, const p4_hal_t *h);   // chay body cua p->ev[ev_index]

// Trang thai phien chay (dung chung giua task ws, task nut, task chay – nguoi goi tu khoa).
typedef struct {
    bool busy;               // dang chay 1 chuoi (chinh hoac su kien)
    bool armed;              // chuoi chinh xong, cho su kien
    bool waiting;            // chuoi dang ket o wait_touch / wait_btn
    int wait_kind;
    char wait_port;
    bool wake;               // su kien da giai phong wait
    int64_t deadline_ms;     // het han armed
    bool have_prog;          // da co chuong trinh nap (nut Chay chay lai duoc)
} p4_sess_t;

typedef struct {
    bool run;    // true: chay chuoi `chain` (da dat busy)
    int chain;   // chi so p->ev
} p4_evres_t;

// Su kien cham (port) / nut Chon (port = 0). Quy tac: khong busy va khong armed -> run:false; chuoi dang cho dung su kien ->
// giai phong wait (run:false); khong busy + co chuoi khop -> run:true; con lai run:false (bo qua, khong xep hang).
p4_evres_t p4_sess_event(p4_sess_t *s, const prog4_t *p, int kind, char port, int64_t now_ms);

typedef enum { P4_BTN_STOP = 0, P4_BTN_RERUN, P4_BTN_NONE } p4_btn_action_t;
// Nut Chay: dang chay (busy) -> STOP; ranh va da co chuong trinh -> RERUN; chua co -> NONE.
p4_btn_action_t p4_sess_run_button(const p4_sess_t *s);

// Het han armed? (ranh, armed, qua deadline)
bool p4_sess_idle_expired(const p4_sess_t *s, int64_t now_ms);

// Ghi chuoi chinh/su kien xong: armed = co chuoi on; dat deadline.
void p4_sess_chain_done(p4_sess_t *s, bool has_events, int64_t now_ms);

#ifdef __cplusplus
}
#endif
