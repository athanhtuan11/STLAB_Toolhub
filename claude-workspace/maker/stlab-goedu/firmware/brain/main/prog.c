// Kiem tra + bung chuong trinh bo nao v2 (muc 6-9) va v3 (muc 10-11) theo PROTOCOL.md.
// Thuan C + cJSON (khong phu thuoc ESP-IDF) de chay host test voi golden-v2.json / golden-v3.json.
#include <math.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#include "prog.h"

typedef struct {
    const char *name;
    int lo;        // lo > hi: khoi khong co tham so n
    int hi;
    int dflt;
    bool has_port;
    bool is_repeat;
    int op;
} op_def_t;

static const op_def_t OPS[] = {
    {"wave", 1, 3, 1, true, false, PROG_OP_WAVE},
    {"spin", 1, 3, 1, true, false, PROG_OP_SPIN},
    {"fwd", 1, 3, 1, false, false, PROG_OP_FWD},
    {"back", 1, 3, 1, false, false, PROG_OP_BACK},
    {"left", 1, 0, 0, false, false, PROG_OP_LEFT},
    {"right", 1, 0, 0, false, false, PROG_OP_RIGHT},
    {"light", 0, 5, 0, true, false, PROG_OP_LIGHT},
    {"wait", 1, 3, 1, false, false, PROG_OP_WAIT},
    {"repeat", 2, 4, 2, false, true, -1},
};

#define OPS_COUNT ((int)(sizeof(OPS) / sizeof(OPS[0])))
#define MAX_IDS   256

typedef struct {
    prog_step_t *out;
    int max;
    int n_out;
    int count;               // tong so khoi da dem (moi chuoi)
    int ids[MAX_IDS];
    int n_ids;
    const char *err;
} ctx_t;

const char *prog_op_name(prog_op_t op)
{
    switch (op) {
    case PROG_OP_WAVE: return "wave";
    case PROG_OP_SPIN: return "spin";
    case PROG_OP_FWD: return "fwd";
    case PROG_OP_BACK: return "back";
    case PROG_OP_LEFT: return "left";
    case PROG_OP_RIGHT: return "right";
    case PROG_OP_LIGHT: return "light";
    case PROG_OP_WAIT: return "wait";
    default: return "?";
    }
}

const char *prog_dev_name(prog_dev_t dev)
{
    switch (dev) {
    case PROG_DEV_SERVO: return "servo";
    case PROG_DEV_BUTTON: return "button";
    case PROG_DEV_LIGHT: return "light";
    case PROG_DEV_MOTOR: return "motor";
    default: return "none";
    }
}

prog_dev_t prog_dev_from_name(const char *name)
{
    if (name == NULL) {
        return PROG_DEV_NONE;
    }
    for (int d = PROG_DEV_SERVO; d <= PROG_DEV_MOTOR; d++) {
        if (strcmp(name, prog_dev_name((prog_dev_t)d)) == 0) {
            return (prog_dev_t)d;
        }
    }
    return PROG_DEV_NONE;
}

int prog_duration_ms(const prog_step_t *s)
{
    switch (s->op) {
    case PROG_OP_LEFT:
    case PROG_OP_RIGHT:
        return 600;
    case PROG_OP_LIGHT:
        return 300;
    default:
        return 1000 * s->arg;
    }
}

// So nguyen: cJSON luu double; true/false khong phai so (cJSON_IsNumber da loai).
static bool get_int(const cJSON *item, int *v)
{
    if (!cJSON_IsNumber(item)) {
        return false;
    }
    double d = item->valuedouble;
    if (!(fabs(d) < 1000000.0)) {
        return false;
    }
    if (d != (double)(int)d) {
        return false;
    }
    *v = (int)d;
    return true;
}

static int fail(ctx_t *c, const char *code)
{
    c->err = code;
    return -1;
}

static int push_step(ctx_t *c, int id, int op, char port, int arg)
{
    if (c->n_out >= c->max) {
        return fail(c, "too_many_blocks");
    }
    c->out[c->n_out].id = id;
    c->out[c->n_out].op = (prog_op_t)op;
    c->out[c->n_out].port = port;
    c->out[c->n_out].arg = arg;
    c->n_out++;
    return 0;
}

// id 0..999, khong trung tren moi chuoi; dem khoi. Thu tu kiem: bad_arg -> dup_id.
static int take_id(ctx_t *c, const cJSON *blk, int *id_out)
{
    int id = 0;
    if (!get_int(cJSON_GetObjectItemCaseSensitive(blk, "id"), &id) || id < 0 || id > 999) {
        return fail(c, "bad_arg");
    }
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

static bool port_valid(const cJSON *jp, char *port)
{
    if (!cJSON_IsString(jp) || jp->valuestring == NULL) {
        return false;
    }
    const char *s = jp->valuestring;
    if (s[0] < 'A' || s[0] > 'D' || s[1] != '\0') {
        return false;
    }
    *port = s[0];
    return true;
}

// Kiem 1 khoi (thu tu: kieu khoi -> op -> id -> port -> n -> body) va them buoc. inside = dang trong body repeat.
static int check_block(ctx_t *c, const cJSON *blk, bool inside)
{
    if (!cJSON_IsObject(blk)) {
        return fail(c, "bad_json");
    }
    const cJSON *jop = cJSON_GetObjectItemCaseSensitive(blk, "op");
    const op_def_t *def = NULL;
    if (cJSON_IsString(jop) && jop->valuestring != NULL) {
        for (int i = 0; i < OPS_COUNT; i++) {
            if (strcmp(jop->valuestring, OPS[i].name) == 0) {
                def = &OPS[i];
                break;
            }
        }
    }
    if (def == NULL) {
        return fail(c, "bad_op");   // gom ca when_touch trong prog/body va sound/eye cua v1
    }
    int id = 0;
    if (take_id(c, blk, &id) != 0) {
        return -1;
    }
    char port = 0;
    if (def->has_port && !port_valid(cJSON_GetObjectItemCaseSensitive(blk, "port"), &port)) {
        return fail(c, "bad_port");
    }
    int arg = 0;
    if (def->lo <= def->hi) {
        arg = def->dflt;
        const cJSON *jn = cJSON_GetObjectItemCaseSensitive(blk, "n");
        if (jn != NULL) {
            if (!get_int(jn, &arg) || arg < def->lo || arg > def->hi) {
                return fail(c, "bad_arg");
            }
        }
    }
    if (!def->is_repeat) {
        return push_step(c, id, def->op, port, arg);
    }
    if (inside) {
        return fail(c, "nested_repeat");
    }
    const cJSON *body = cJSON_GetObjectItemCaseSensitive(blk, "body");
    if (!cJSON_IsArray(body) || cJSON_GetArraySize(body) == 0) {
        return fail(c, "empty_repeat");
    }
    if (cJSON_GetArraySize(body) > PROG_MAX_BODY) {
        return fail(c, "too_many_blocks");
    }
    int start = c->n_out;
    const cJSON *b = NULL;
    cJSON_ArrayForEach(b, body) {
        if (check_block(c, b, true) != 0) {
            return -1;
        }
    }
    int len = c->n_out - start;
    for (int rep = 1; rep < arg; rep++) {
        for (int k = 0; k < len; k++) {
            if (c->n_out >= c->max) {
                return fail(c, "too_many_blocks");
            }
            c->out[c->n_out] = c->out[start + k];
            c->n_out++;
        }
    }
    return 0;
}

static void set_err(const char **err, const char *code)
{
    if (err != NULL) {
        *err = code;
    }
}

// Kiem mang khoi cua chuoi chinh. Tra so buoc hoac -1.
static int parse_main(ctx_t *c, const cJSON *prog)
{
    const cJSON *b = NULL;
    cJSON_ArrayForEach(b, prog) {
        if (check_block(c, b, false) != 0) {
            return -1;
        }
    }
    return c->n_out;
}

int prog_parse_v2_array(const cJSON *prog, prog_step_t *out, int max, const char **err)
{
    if (!cJSON_IsArray(prog)) {
        set_err(err, "bad_json");
        return -1;
    }
    if (cJSON_GetArraySize(prog) == 0) {
        set_err(err, "empty");
        return -1;
    }
    ctx_t *c = (ctx_t *)calloc(1, sizeof(ctx_t));
    if (c == NULL) {
        set_err(err, "bad_json");
        return -1;
    }
    c->out = out;
    c->max = max;
    int r = parse_main(c, prog);
    if (r >= 0 && c->count > PROG_MAX_BLOCKS) {
        c->err = "too_many_blocks";
        r = -1;
    }
    if (r < 0) {
        set_err(err, c->err);
    }
    free(c);
    return r;
}

static const cJSON *doc_prog(const cJSON *doc)
{
    if (!cJSON_IsObject(doc)) {
        return NULL;
    }
    return cJSON_GetObjectItemCaseSensitive(doc, "prog");
}

static bool doc_version(const cJSON *doc, int *v)
{
    return get_int(cJSON_GetObjectItemCaseSensitive(doc, "v"), v);
}

int prog_parse_v2(const cJSON *doc, prog_step_t *out, int max, const char **err)
{
    const cJSON *prog = doc_prog(doc);
    if (prog == NULL) {
        set_err(err, "bad_json");
        return -1;
    }
    int ver = 0;
    if (!doc_version(doc, &ver) || ver != 2) {
        set_err(err, "bad_version");
        return -1;
    }
    return prog_parse_v2_array(prog, out, max, err);
}

int prog_parse_v3(const cJSON *doc, prog_run_t *out, const char **err)
{
    const cJSON *prog = doc_prog(doc);
    if (prog == NULL) {
        set_err(err, "bad_json");
        return -1;
    }
    int ver = 0;
    if (!doc_version(doc, &ver) || ver != 3) {
        set_err(err, "bad_version");
        return -1;
    }
    const cJSON *on = cJSON_GetObjectItemCaseSensitive(doc, "on");
    if (!cJSON_IsArray(prog) || (on != NULL && !cJSON_IsArray(on))) {
        set_err(err, "bad_json");
        return -1;
    }
    int n_on = on != NULL ? cJSON_GetArraySize(on) : 0;
    if (cJSON_GetArraySize(prog) == 0 && n_on == 0) {
        set_err(err, "empty");
        return -1;
    }
    if (n_on > PROG_MAX_EVENTS) {
        set_err(err, "too_many_events");
        return -1;
    }
    memset(out, 0, sizeof(*out));
    ctx_t *c = (ctx_t *)calloc(1, sizeof(ctx_t));
    if (c == NULL) {
        set_err(err, "bad_json");
        return -1;
    }
    int rc = -1;
    c->out = out->main;
    c->max = PROG_MAX_STEPS;
    if (parse_main(c, prog) < 0) {
        goto done;
    }
    out->n_main = c->n_out;
    const cJSON *ev = NULL;
    cJSON_ArrayForEach(ev, on) {
        if (!cJSON_IsObject(ev)) {
            c->err = "bad_json";
            goto done;
        }
        const cJSON *jop = cJSON_GetObjectItemCaseSensitive(ev, "op");
        if (!cJSON_IsString(jop) || jop->valuestring == NULL || strcmp(jop->valuestring, "when_touch") != 0) {
            c->err = "bad_event";
            goto done;
        }
        prog_chain_t *ch = &out->ev[out->n_events];
        int id = 0;
        if (take_id(c, ev, &id) != 0) {
            goto done;
        }
        char port = 0;
        if (!port_valid(cJSON_GetObjectItemCaseSensitive(ev, "port"), &port)) {
            c->err = "bad_port";
            goto done;
        }
        for (int i = 0; i < out->n_events; i++) {
            if (out->ev[i].port == port) {
                c->err = "dup_event";
                goto done;
            }
        }
        const cJSON *body = cJSON_GetObjectItemCaseSensitive(ev, "body");
        if (!cJSON_IsArray(body) || cJSON_GetArraySize(body) == 0) {
            c->err = "empty_event";
            goto done;
        }
        if (cJSON_GetArraySize(body) > PROG_MAX_BODY) {
            c->err = "too_many_blocks";
            goto done;
        }
        c->out = ch->steps;
        c->n_out = 0;
        if (parse_main(c, body) < 0) {
            goto done;
        }
        ch->id = id;
        ch->port = port;
        ch->n = c->n_out;
        out->n_events++;
    }
    if (c->count > PROG_MAX_BLOCKS) {
        c->err = "too_many_blocks";
        goto done;
    }
    rc = 0;
done:
    if (rc < 0) {
        set_err(err, c->err);
    }
    free(c);
    return rc;
}

int prog_parse_run(const cJSON *doc, prog_run_t *out, const char **err)
{
    const cJSON *prog = doc_prog(doc);
    if (prog == NULL) {
        set_err(err, "bad_json");
        return -1;
    }
    int ver = 0;
    if (!doc_version(doc, &ver)) {
        set_err(err, "bad_version");
        return -1;
    }
    if (ver == 3) {
        return prog_parse_v3(doc, out, err);
    }
    if (ver == 2) {
        memset(out, 0, sizeof(*out));
        int n = prog_parse_v2(doc, out->main, PROG_MAX_STEPS, err);
        if (n < 0) {
            return -1;
        }
        out->n_main = n;
        return 0;
    }
    set_err(err, "bad_version");
    return -1;
}

static const prog_dev_t DEV_OF_OP_NONE = PROG_DEV_NONE;

static prog_dev_t dev_needed(prog_op_t op)
{
    switch (op) {
    case PROG_OP_WAVE: return PROG_DEV_SERVO;
    case PROG_OP_SPIN: return PROG_DEV_MOTOR;
    case PROG_OP_LIGHT: return PROG_DEV_LIGHT;
    default: return DEV_OF_OP_NONE;
    }
}

static int add_id(int *ids, int max, int n, int id)
{
    for (int i = 0; i < n; i++) {
        if (ids[i] == id) {
            return n;
        }
    }
    if (n < max) {
        ids[n++] = id;
    }
    return n;
}

static int scan_steps(const prog_step_t *st, int cnt, const prog_dev_t devs[PROG_PORT_COUNT], int *ids, int max, int n)
{
    for (int i = 0; i < cnt; i++) {
        prog_dev_t need = dev_needed(st[i].op);
        if (need == PROG_DEV_NONE || st[i].port < 'A' || st[i].port > 'D') {
            continue;
        }
        if (devs[st[i].port - 'A'] != need) {
            n = add_id(ids, max, n, st[i].id);
        }
    }
    return n;
}

int prog_mismatch(const prog_run_t *r, const prog_dev_t devs[PROG_PORT_COUNT], int *ids, int max)
{
    int n = scan_steps(r->main, r->n_main, devs, ids, max, 0);
    for (int e = 0; e < r->n_events; e++) {
        n = scan_steps(r->ev[e].steps, r->ev[e].n, devs, ids, max, n);
    }
    for (int e = 0; e < r->n_events; e++) {
        if (devs[r->ev[e].port - 'A'] != PROG_DEV_BUTTON) {
            n = add_id(ids, max, n, r->ev[e].id);
        }
    }
    return n;
}
