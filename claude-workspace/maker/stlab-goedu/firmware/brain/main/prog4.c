// Kiem tra + chuan hoa + bung chuong trinh hub v4 (PROTOCOL.md muc 12-15). Thuan C + cJSON (khong phu thuoc ESP-IDF).
// Ban dich tu make_golden_v4.py: cung ma loi, cung thu tu kiem (kieu khoi -> op -> id -> tham so theo cot "Tham so" -> body).
#include <math.h>
#include <stdbool.h>
#include <stdint.h>
#include <string.h>

#include "prog4.h"

#define EPS      1e-9
#define MAX_IDS  256   // id nhieu hon -> too_many_blocks (chuong trinh > 40 khoi da sai tu truoc)

typedef struct {
    const char *name;
    p4_op_t op;
} opname_t;

static const opname_t OPS[] = {
    {"motor_on", P4_MOTOR_ON}, {"motor_off", P4_MOTOR_OFF}, {"drive", P4_DRIVE}, {"servo", P4_SERVO},
    {"light", P4_LIGHT}, {"matrix", P4_MATRIX}, {"matrix_off", P4_MATRIX_OFF}, {"sound", P4_SOUND},
    {"wait", P4_WAIT}, {"repeat", P4_REPEAT}, {"wait_touch", P4_WAIT_TOUCH}, {"wait_btn", P4_WAIT_BTN},
    {"when_btn", P4_WHEN_BTN}, {"when_touch", P4_WHEN_TOUCH},
};
#define OPS_COUNT ((int)(sizeof(OPS) / sizeof(OPS[0])))

static const char *const DRIVE_NAMES[4] = {"fwd", "back", "left", "right"};
static const double SOUND_SECS[4] = {0.25, 0.5, 1.0, 2.0};

const char *prog4_op_name(p4_op_t op)
{
    for (int i = 0; i < OPS_COUNT; i++) {
        if (OPS[i].op == op) {
            return OPS[i].name;
        }
    }
    return "?";
}

const char *prog4_drive_name(int dir)
{
    return (dir >= 0 && dir < 4) ? DRIVE_NAMES[dir] : "?";
}

typedef struct {
    prog4_t *out;
    int count;           // tong so khoi da nhan id (ca khi vuot 40)
    int ids[MAX_IDS];
    int n_ids;
    const char *err;
} ctx_t;

static int fail(ctx_t *c, const char *code)
{
    c->err = code;
    return -1;
}

// ---- kieu du lieu (tuong duong _is_int / _is_num / _on_step cua ban Python) ----
static bool is_num(const cJSON *it)
{
    return cJSON_IsNumber(it) && isfinite(it->valuedouble);
}

static bool is_int(const cJSON *it)
{
    return is_num(it) && fabs(it->valuedouble) < 1e9 && it->valuedouble == floor(it->valuedouble);
}

static bool on_step(const cJSON *it, double lo, double hi, double step)
{
    if (!is_num(it)) {
        return false;
    }
    double v = it->valuedouble;
    if (v < lo - EPS || v > hi + EPS) {
        return false;
    }
    double k = (v - lo) / step;
    return fabs(k - round(k)) < EPS;
}

static const cJSON *item(const cJSON *blk, const char *key)
{
    return cJSON_GetObjectItemCaseSensitive(blk, key);
}

// Khoi tham so so (khong co -> mac dinh dflt)
static int num_param(ctx_t *c, const cJSON *blk, const char *key, int dflt, int lo, int hi, int step, int *out)
{
    const cJSON *it = item(blk, key);
    if (it == NULL) {
        *out = dflt;
        return 0;
    }
    if (!on_step(it, lo, hi, step)) {
        return fail(c, "bad_arg");
    }
    *out = (int)lround(it->valuedouble);
    return 0;
}

// secs: allow_zero = true cho motor_on (0 = quay mai); con lai 0,5..10 buoc 0,5. Tra ms.
static int secs_param(ctx_t *c, const cJSON *blk, double dflt, bool allow_zero, int *ms)
{
    const cJSON *it = item(blk, "secs");
    if (it == NULL) {
        *ms = (int)lround(dflt * 1000.0);
        return 0;
    }
    if (allow_zero && is_num(it) && fabs(it->valuedouble) < EPS) {
        *ms = 0;
        return 0;
    }
    if (!on_step(it, 0.5, 10.0, 0.5)) {
        return fail(c, "bad_arg");
    }
    *ms = (int)lround(it->valuedouble * 1000.0);
    return 0;
}

static int port_param(ctx_t *c, const cJSON *blk, char *port)
{
    const cJSON *p = item(blk, "port");
    if (!cJSON_IsString(p) || p->valuestring == NULL || p->valuestring[0] < 'A' || p->valuestring[0] > 'D' ||
        p->valuestring[1] != '\0') {
        return fail(c, "bad_port");
    }
    *port = p->valuestring[0];
    return 0;
}

static int sel_param(ctx_t *c, const cJSON *blk)
{
    const cJSON *b = item(blk, "btn");
    if (b == NULL) {
        return 0;
    }
    if (!cJSON_IsString(b) || b->valuestring == NULL || strcmp(b->valuestring, "sel") != 0) {
        return fail(c, "bad_arg");
    }
    return 0;
}

static int take_id(ctx_t *c, const cJSON *blk, int *id_out)
{
    const cJSON *jid = item(blk, "id");
    if (!is_int(jid) || jid->valuedouble < 0) {
        return fail(c, "bad_arg");
    }
    int id = (int)jid->valuedouble;
    for (int i = 0; i < c->n_ids; i++) {
        if (c->ids[i] == id) {
            return fail(c, "dup_id");
        }
    }
    if (c->n_ids >= MAX_IDS) {
        return fail(c, "too_many_blocks");
    }
    c->ids[c->n_ids++] = id;
    c->count++;
    *id_out = id;
    return 0;
}

// Cap phat node cho khoi vua nhan id (khoi thu c->count). Vuot 40 -> o dem; loi too_many_blocks bao o cuoi.
static p4_node_t *alloc_node(ctx_t *c, int *idx)
{
    int i = c->count - 1 < P4_MAX_NODES ? c->count - 1 : P4_MAX_NODES;
    if (c->count <= P4_MAX_NODES) {
        c->out->n_nodes = c->count;
    }
    p4_node_t *n = &c->out->nodes[i];
    memset(n, 0, sizeof(*n));
    *idx = i;
    return n;
}

static int params(ctx_t *c, p4_node_t *n, const cJSON *blk)
{
    switch (n->op) {
    case P4_MOTOR_ON: {
        if (port_param(c, blk, &n->port) != 0) {
            return -1;
        }
        const cJSON *d = item(blk, "dir");
        n->dir = 1;
        if (d != NULL) {
            if (!is_num(d) || (d->valuedouble != 1.0 && d->valuedouble != -1.0)) {
                return fail(c, "bad_arg");
            }
            n->dir = (int)d->valuedouble;
        }
        if (num_param(c, blk, "speed", 50, 10, 100, 10, &n->speed) != 0) {
            return -1;
        }
        return secs_param(c, blk, 1.0, true, &n->ms);
    }
    case P4_MOTOR_OFF:
    case P4_WAIT_TOUCH:
        return port_param(c, blk, &n->port);
    case P4_DRIVE: {
        const cJSON *d = item(blk, "dir");
        n->dir = P4_DRIVE_FWD;
        if (d != NULL) {
            int found = -1;
            if (cJSON_IsString(d) && d->valuestring != NULL) {
                for (int i = 0; i < 4; i++) {
                    if (strcmp(d->valuestring, DRIVE_NAMES[i]) == 0) {
                        found = i;
                    }
                }
            }
            if (found < 0) {
                return fail(c, "bad_arg");
            }
            n->dir = found;
        }
        if (secs_param(c, blk, 1.0, false, &n->ms) != 0) {
            return -1;
        }
        return num_param(c, blk, "speed", 50, 10, 100, 10, &n->speed);
    }
    case P4_SERVO:
        if (port_param(c, blk, &n->port) != 0) {
            return -1;
        }
        n->angle = 90;
        return num_param(c, blk, "angle", 90, 0, 180, 10, &n->angle);
    case P4_LIGHT: {
        if (port_param(c, blk, &n->port) != 0) {
            return -1;
        }
        const cJSON *col = item(blk, "color");
        if (col != NULL) {
            if (!is_int(col) || col->valuedouble < 0 || col->valuedouble > 5) {
                return fail(c, "bad_arg");
            }
            n->color = (int)col->valuedouble;
        }
        return 0;
    }
    case P4_MATRIX: {
        const cJSON *img = item(blk, "img");
        memset(n->img, '0', P4_IMG_LEN);
        n->img[P4_IMG_LEN] = '\0';
        if (img != NULL) {
            if (!cJSON_IsString(img) || img->valuestring == NULL || strlen(img->valuestring) != P4_IMG_LEN) {
                return fail(c, "bad_arg");
            }
            for (int i = 0; i < P4_IMG_LEN; i++) {
                if (img->valuestring[i] != '0' && img->valuestring[i] != '1') {
                    return fail(c, "bad_arg");
                }
            }
            memcpy(n->img, img->valuestring, P4_IMG_LEN);
        }
        n->color = 3;
        const cJSON *col = item(blk, "color");
        if (col != NULL) {
            if (!is_int(col) || col->valuedouble < 0 || col->valuedouble > 4) {
                return fail(c, "bad_arg");
            }
            n->color = (int)col->valuedouble;
        }
        return 0;
    }
    case P4_MATRIX_OFF:
        return 0;
    case P4_SOUND: {
        const cJSON *note = item(blk, "note");
        if (note != NULL) {
            if (!is_int(note) || note->valuedouble < 0 || note->valuedouble > 14) {
                return fail(c, "bad_arg");
            }
            n->note = (int)note->valuedouble;
        }
        n->ms = 500;
        const cJSON *s = item(blk, "secs");
        if (s != NULL) {
            int ok = -1;
            if (is_num(s)) {
                for (int i = 0; i < 4; i++) {
                    if (fabs(s->valuedouble - SOUND_SECS[i]) < EPS) {
                        ok = i;
                    }
                }
            }
            if (ok < 0) {
                return fail(c, "bad_arg");
            }
            n->ms = (int)lround(SOUND_SECS[ok] * 1000.0);
        }
        return 0;
    }
    case P4_WAIT:
        return secs_param(c, blk, 1.0, false, &n->ms);
    case P4_WAIT_BTN:
        return sel_param(c, blk);
    default:
        return fail(c, "bad_op");
    }
}

static int check_block(ctx_t *c, const cJSON *blk, int depth, int *idx_out);

// Kiem body (mang) cua repeat / when_*; empty_code = "empty" hoac "empty_event". Gan kids cho node parent.
static int check_body(ctx_t *c, const cJSON *body, int depth, int parent, const char *empty_code)
{
    if (!cJSON_IsArray(body) || cJSON_GetArraySize(body) == 0) {
        return fail(c, empty_code);
    }
    if (cJSON_GetArraySize(body) > P4_MAX_BODY) {
        return fail(c, "too_many_blocks");
    }
    int nk = 0;
    const cJSON *b = NULL;
    cJSON_ArrayForEach(b, body) {
        int ci = 0;
        if (check_block(c, b, depth, &ci) != 0) {
            return -1;
        }
        if (nk < P4_MAX_BODY) {
            c->out->nodes[parent].kids[nk++] = (uint8_t)ci;
        }
        c->out->nodes[parent].nkids = nk;
    }
    return 0;
}

static int check_block(ctx_t *c, const cJSON *blk, int depth, int *idx_out)
{
    if (!cJSON_IsObject(blk)) {
        return fail(c, "bad_json");
    }
    const cJSON *jop = item(blk, "op");
    int oi = -1;
    if (cJSON_IsString(jop) && jop->valuestring != NULL) {
        for (int i = 0; i < OPS_COUNT; i++) {
            if (strcmp(jop->valuestring, OPS[i].name) == 0 && OPS[i].op != P4_WHEN_BTN && OPS[i].op != P4_WHEN_TOUCH) {
                oi = i;   // when_* trong prog/body -> bad_op
            }
        }
    }
    if (oi < 0) {
        return fail(c, "bad_op");
    }
    int id = 0;
    if (take_id(c, blk, &id) != 0) {
        return -1;
    }
    int idx = 0;
    p4_node_t *n = alloc_node(c, &idx);
    n->id = id;
    n->op = OPS[oi].op;
    *idx_out = idx;
    if (n->op != P4_REPEAT) {
        return params(c, n, blk);
    }
    const cJSON *jn = item(blk, "n");
    n->n = 2;
    if (jn != NULL) {
        if (!is_int(jn) || !(jn->valuedouble == 0 || (jn->valuedouble >= 2 && jn->valuedouble <= 10))) {
            return fail(c, "bad_arg");
        }
        n->n = (int)jn->valuedouble;
    }
    if (depth + 1 > P4_MAX_DEPTH) {
        return fail(c, "too_deep");
    }
    return check_body(c, item(blk, "body"), depth + 1, idx, "empty");
}

int prog4_parse(const cJSON *doc, prog4_t *out, const char **err)
{
    memset(out, 0, sizeof(*out));
    ctx_t local;
    memset(&local, 0, sizeof(local));
    ctx_t *c = &local;
    c->out = out;
    int rc = -1;
    if (!cJSON_IsObject(doc)) {
        c->err = "bad_json";
        goto done;
    }
    const cJSON *jv = item(doc, "v");
    if (!is_num(jv) || jv->valuedouble != 4.0) {
        c->err = "bad_version";
        goto done;
    }
    const cJSON *prog = item(doc, "prog");
    if (!cJSON_IsArray(prog)) {
        c->err = "bad_json";
        goto done;
    }
    const cJSON *on = item(doc, "on");
    if (on != NULL && !cJSON_IsArray(on)) {
        c->err = "bad_json";
        goto done;
    }
    int n_on = on != NULL ? cJSON_GetArraySize(on) : 0;
    if (cJSON_GetArraySize(prog) == 0 && n_on == 0) {
        c->err = "empty";
        goto done;
    }
    if (n_on > P4_MAX_EVENTS) {
        c->err = "too_many_events";
        goto done;
    }
    const cJSON *b = NULL;
    cJSON_ArrayForEach(b, prog) {
        int ci = 0;
        if (check_block(c, b, 0, &ci) != 0) {
            goto done;
        }
        if (out->n_main < P4_MAX_NODES) {
            out->main[out->n_main++] = (uint8_t)ci;
        }
    }
    // chuoi su kien
    bool seen_btn = false;
    bool seen_touch[PROG_PORT_COUNT] = {false, false, false, false};
    const cJSON *ev = NULL;
    cJSON_ArrayForEach(ev, on) {
        if (!cJSON_IsObject(ev)) {
            c->err = "bad_json";
            goto done;
        }
        const cJSON *jop = item(ev, "op");
        p4_op_t op = P4_WAIT;
        bool is_when = false;
        bool known = false;
        if (cJSON_IsString(jop) && jop->valuestring != NULL) {
            for (int i = 0; i < OPS_COUNT; i++) {
                if (strcmp(jop->valuestring, OPS[i].name) == 0) {
                    known = true;
                    op = OPS[i].op;
                    is_when = (op == P4_WHEN_BTN || op == P4_WHEN_TOUCH);
                }
            }
        }
        if (!known) {
            c->err = "bad_op";
            goto done;
        }
        if (!is_when) {
            c->err = "bad_event";
            goto done;
        }
        int id = 0;
        if (take_id(c, ev, &id) != 0) {
            goto done;
        }
        int idx = 0;
        p4_node_t *n = alloc_node(c, &idx);
        n->id = id;
        n->op = op;
        if (op == P4_WHEN_TOUCH) {
            if (port_param(c, ev, &n->port) != 0) {
                goto done;
            }
            if (seen_touch[n->port - 'A']) {
                c->err = "dup_event";
                goto done;
            }
            seen_touch[n->port - 'A'] = true;
        } else {
            if (sel_param(c, ev) != 0) {
                goto done;
            }
            if (seen_btn) {
                c->err = "dup_event";
                goto done;
            }
            seen_btn = true;
        }
        if (check_body(c, item(ev, "body"), 0, idx, "empty_event") != 0) {
            goto done;
        }
        if (out->n_ev < P4_MAX_EVENTS) {
            out->ev[out->n_ev++] = (uint8_t)idx;
        }
    }
    if (c->count > P4_MAX_NODES) {
        c->err = "too_many_blocks";
        goto done;
    }
    rc = 0;
done:
    if (rc < 0 && err != NULL) {
        *err = c->err != NULL ? c->err : "bad_json";
    }
    return rc;
}

int prog4_duration_ms(const p4_node_t *n)
{
    switch (n->op) {
    case P4_MOTOR_ON:
    case P4_DRIVE:
    case P4_SOUND:
    case P4_WAIT:
        return n->ms;
    case P4_SERVO:
        return 500;
    case P4_LIGHT:
        return 300;
    case P4_MATRIX:
        return 200;
    default:
        return 0;
    }
}

typedef struct {
    const prog4_t *p;
    int *ids;
    p4_op_t *ops;
    int *ms;
    int max;
    int n;
} exp_t;

static int expand_list(exp_t *e, const uint8_t *list, int cnt)
{
    for (int i = 0; i < cnt; i++) {
        const p4_node_t *nd = &e->p->nodes[list[i]];
        if (nd->op == P4_WAIT_TOUCH || nd->op == P4_WAIT_BTN) {
            return -1;
        }
        if (nd->op == P4_REPEAT) {
            if (nd->n == 0) {
                return -1;
            }
            for (int r = 0; r < nd->n; r++) {
                if (expand_list(e, nd->kids, nd->nkids) != 0) {
                    return -1;
                }
            }
            continue;
        }
        if (e->n >= e->max) {
            return -1;
        }
        e->ids[e->n] = nd->id;
        e->ops[e->n] = nd->op;
        e->ms[e->n] = prog4_duration_ms(nd);
        e->n++;
    }
    return 0;
}

int prog4_expand(const prog4_t *p, int *ids, p4_op_t *ops, int *ms, int max)
{
    exp_t e = {p, ids, ops, ms, max, 0};
    return expand_list(&e, p->main, p->n_main) == 0 ? e.n : -1;
}

typedef struct {
    const prog4_t *p;
    const prog_dev_t *devs;
    int *ids;
    int max;
    int n;
} mm_t;

static void flag(mm_t *m, int id)
{
    for (int i = 0; i < m->n; i++) {
        if (m->ids[i] == id) {
            return;
        }
    }
    if (m->n < m->max) {
        m->ids[m->n++] = id;
    }
}

static void mm_walk(mm_t *m, const uint8_t *list, int cnt)
{
    for (int i = 0; i < cnt; i++) {
        const p4_node_t *nd = &m->p->nodes[list[i]];
        prog_dev_t need = PROG_DEV_NONE;
        switch (nd->op) {
        case P4_REPEAT:
        case P4_WHEN_BTN:
            mm_walk(m, nd->kids, nd->nkids);
            continue;
        case P4_WHEN_TOUCH:
            if (m->devs[nd->port - 'A'] != PROG_DEV_BUTTON) {
                flag(m, nd->id);
            }
            mm_walk(m, nd->kids, nd->nkids);
            continue;
        case P4_DRIVE:
            if (m->devs[0] != PROG_DEV_MOTOR || m->devs[1] != PROG_DEV_MOTOR) {
                flag(m, nd->id);
            }
            continue;
        case P4_MOTOR_ON:
        case P4_MOTOR_OFF:
            need = PROG_DEV_MOTOR;
            break;
        case P4_SERVO:
            need = PROG_DEV_SERVO;
            break;
        case P4_LIGHT:
            need = PROG_DEV_LIGHT;
            break;
        case P4_WAIT_TOUCH:
            need = PROG_DEV_BUTTON;
            break;
        default:
            continue;
        }
        if (m->devs[nd->port - 'A'] != need) {
            flag(m, nd->id);
        }
    }
}

int prog4_mismatch(const prog4_t *p, const prog_dev_t devs[PROG_PORT_COUNT], int *ids, int max)
{
    mm_t m = {p, devs, ids, max, 0};
    mm_walk(&m, p->main, p->n_main);
    mm_walk(&m, p->ev, p->n_ev);
    return m.n;
}

char prog4_port_of_id(const prog4_t *p, int id)
{
    for (int i = 0; i < p->n_nodes; i++) {
        if (p->nodes[i].id == id) {
            return p->nodes[i].port;
        }
    }
    return 0;
}
