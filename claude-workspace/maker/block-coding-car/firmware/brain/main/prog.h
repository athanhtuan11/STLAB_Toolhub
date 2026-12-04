// Thong dich chuong trinh bo nao (v2 + v3) – C thuan, bien dich duoc tren may tinh (gate host test).
// Nguon so lieu duy nhat: maker/block-coding-car/protocol/PROTOCOL.md muc 6-11 (golden-v2.json, golden-v3.json).
#pragma once

#include <stdbool.h>
#include <stdint.h>

#include "cJSON.h"

#ifdef __cplusplus
extern "C" {
#endif

#define PROG_MAX_BLOCKS 12   // tong so khoi moi chuoi (ca repeat, body, when_touch)
#define PROG_MAX_BODY   6    // so khoi toi da trong body
#define PROG_MAX_STEPS  40   // toi da buoc moi chuoi sau khi bung
#define PROG_MAX_EVENTS 2    // so chuoi `on` toi da (v3)
#define PROG_PORT_COUNT 4    // cong A-D

typedef enum {
    PROG_OP_WAVE = 0,
    PROG_OP_SPIN,
    PROG_OP_FWD,
    PROG_OP_BACK,
    PROG_OP_LEFT,
    PROG_OP_RIGHT,
    PROG_OP_LIGHT,
    PROG_OP_WAIT,
} prog_op_t;

// Loai khoi cam o cong (PROTOCOL muc 6 + 10)
typedef enum {
    PROG_DEV_NONE = 0,
    PROG_DEV_SERVO,
    PROG_DEV_BUTTON,
    PROG_DEV_LIGHT,
    PROG_DEV_MOTOR,
} prog_dev_t;

typedef struct {
    int id;
    prog_op_t op;
    char port;   // 'A'..'D', 0 neu op khong dung cong
    int arg;     // n da ap mac dinh (left/right = 0)
} prog_step_t;

typedef struct {
    int id;      // id khoi when_touch
    char port;   // cong cam bien cham
    int n;
    prog_step_t steps[PROG_MAX_STEPS];
} prog_chain_t;

typedef struct {
    int n_main;
    prog_step_t main[PROG_MAX_STEPS];
    int n_events;
    prog_chain_t ev[PROG_MAX_EVENTS];
} prog_run_t;

const char *prog_op_name(prog_op_t op);
const char *prog_dev_name(prog_dev_t dev);
prog_dev_t prog_dev_from_name(const char *name);   // khong nhan ra -> PROG_DEV_NONE

// Thoi gian 1 buoc, mili giay (PROTOCOL muc 8): left/right 600, light 300, con lai 1000 x arg.
int prog_duration_ms(const prog_step_t *s);

// Kiem + bung v2 tu mang `prog`. Tra so buoc >= 0 hoac -1 va *err = ma loi PROTOCOL. Khong kiem "v".
int prog_parse_v2_array(const cJSON *prog, prog_step_t *out, int max, const char **err);

// Kiem + bung ca tai lieu {"v":2,...}: v phai = 2 (bad_version).
int prog_parse_v2(const cJSON *doc, prog_step_t *out, int max, const char **err);

// Kiem + bung tai lieu {"v":3,"prog":[...],"on":[...]}: v phai = 3. Tra 0 hoac -1 (+ *err).
int prog_parse_v3(const cJSON *doc, prog_run_t *out, const char **err);

// Bo nhan `run`: v = 2 hoac 3 chon bo kiem tuong ung (v2 -> chi chuoi chinh), khac -> bad_version.
int prog_parse_run(const cJSON *doc, prog_run_t *out, const char **err);

// Khop cong - loai khoi (PROTOCOL muc 7 + 10): ghi id khoi sai vao ids (toi da max, khong trung), tra so id.
// Chi wave/spin/light + when_touch (dung theo golden). devs[0..3] = cong A..D.
int prog_mismatch(const prog_run_t *r, const prog_dev_t devs[PROG_PORT_COUNT], int *ids, int max);

#ifdef __cplusplus
}
#endif
