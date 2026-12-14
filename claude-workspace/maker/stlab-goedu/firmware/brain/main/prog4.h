// Thong dich chuong trinh HUB v4 – C thuan + cJSON, bien dich duoc tren may tinh (gate host test).
// Nguon so lieu duy nhat: maker/stlab-goedu/protocol/PROTOCOL.md muc 12-15 (make_golden_v4.py -> golden-v4.json).
// Kiem + chuan hoa (dien mac dinh) ra cay khoi phang; ma loi va THU TU kiem y het make_golden_v4.py.
#pragma once

#include <stdbool.h>
#include <stdint.h>

#include "cJSON.h"
#include "prog.h"   // prog_dev_t

#ifdef __cplusplus
extern "C" {
#endif

#define P4_MAX_NODES   40   // tong so khoi moi chuong trinh (ca repeat, when_*)
#define P4_MAX_BODY    10   // khoi toi da trong body
#define P4_MAX_EVENTS  3    // chuoi `on` toi da
#define P4_MAX_DEPTH   2    // repeat long toi da 2 muc
#define P4_IMG_LEN     25

typedef enum {
    P4_MOTOR_ON = 0,
    P4_MOTOR_OFF,
    P4_DRIVE,
    P4_SERVO,
    P4_LIGHT,
    P4_MATRIX,
    P4_MATRIX_OFF,
    P4_SOUND,
    P4_WAIT,
    P4_REPEAT,
    P4_WAIT_TOUCH,
    P4_WAIT_BTN,
    P4_WHEN_BTN,
    P4_WHEN_TOUCH,
} p4_op_t;

typedef enum { P4_DRIVE_FWD = 0, P4_DRIVE_BACK, P4_DRIVE_LEFT, P4_DRIVE_RIGHT } p4_drive_t;

// Mot khoi da chuan hoa. Truong khong dung cua op = 0. ms = secs x 1000 (motor_on/drive/sound/wait).
typedef struct {
    int id;
    p4_op_t op;
    char port;              // 'A'..'D' (motor_on/off, servo, light, wait_touch, when_touch), 0 neu khong dung cong
    int dir;                // motor_on: +1 / -1; drive: p4_drive_t
    int speed;              // 10..100 (motor_on, drive)
    int ms;                 // thoi gian secs x 1000
    int angle;              // servo 0..180
    int note;               // sound 0..14
    int color;              // light 0..5, matrix 0..4
    int n;                  // repeat: 0 = mai mai, 2..10
    char img[P4_IMG_LEN + 1];
    int nkids;              // repeat / when_*: so khoi trong body
    uint8_t kids[P4_MAX_BODY];   // chi so vao prog4_t.nodes
} p4_node_t;

typedef struct {
    int n_nodes;                      // so node da luu (<= P4_MAX_NODES khi hop le)
    p4_node_t nodes[P4_MAX_NODES + 1];   // +1 o dem de van kiem tiep khi vuot 40 (ket qua cuoi la too_many_blocks)
    int n_main;
    uint8_t main[P4_MAX_NODES];       // chi so node cua chuoi chinh
    int n_ev;
    uint8_t ev[P4_MAX_EVENTS];        // chi so node when_* (body trong kids)
} prog4_t;

const char *prog4_op_name(p4_op_t op);
const char *prog4_drive_name(int dir);

// Kiem + chuan hoa tai lieu {"v":4,...}. Tra 0 hoac -1 (+ *err = ma loi PROTOCOL). out duoc xoa truoc.
int prog4_parse(const cJSON *doc, prog4_t *out, const char **err);

// Thoi gian 1 khoi, mili giay (muc 13): motor_on/drive/sound/wait = ms; servo 500; light 300; matrix 200; con lai 0.
int prog4_duration_ms(const p4_node_t *n);

// Bung chuoi chinh (muc 14) thanh [id, op, ms] theo thu tu chay. Tra so buoc, hoac -1 neu co repeat 0 / wait_touch / wait_btn
// hoac vuot max. (make_golden_v4.expand4)
int prog4_expand(const prog4_t *p, int *ids, p4_op_t *ops, int *ms, int max);

// Khop cong - loai khoi (muc 15): ghi id khoi sai (khong trung, thu tu prog roi on, theo chieu sau). devs[0..3] = cong A..D.
int prog4_mismatch(const prog4_t *p, const prog_dev_t devs[PROG_PORT_COUNT], int *ids, int max);

// Cong (A..D) cua khoi voi id, 0 neu khong co.
char prog4_port_of_id(const prog4_t *p, int id);

#ifdef __cplusplus
}
#endif
