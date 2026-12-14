// Thong dich cay hub v4 + quyet dinh su kien/nut (xem run4.h). Thuan C.
#include <stdbool.h>
#include <string.h>

#include "run4.h"

static int run_node(const prog4_t *p, const p4_node_t *n, const p4_hal_t *h);

static int motor_idx(const p4_node_t *n)
{
    return n->port - 'A';
}

static int drive_dirs(int dir, int *da, int *db)
{
    switch (dir) {
    case P4_DRIVE_FWD: *da = 1; *db = 1; return 0;
    case P4_DRIVE_BACK: *da = -1; *db = -1; return 0;
    case P4_DRIVE_LEFT: *da = -1; *db = 1; return 0;   // trai: A lui, B tien
    case P4_DRIVE_RIGHT: *da = 1; *db = -1; return 0;
    default: return -1;
    }
}

static int run_repeat(const prog4_t *p, const p4_node_t *n, const p4_hal_t *h)
{
    if (n->n == 0) {
        for (;;) {
            int64_t t0 = h->now_ms(h->ud);
            int rc = p4_run_list(p, n->kids, n->nkids, h);
            if (rc != P4_OK) {
                return rc;
            }
            int64_t el = h->now_ms(h->ud) - t0;
            if (el < P4_LOOP_MIN_MS) {   // body toan khoi 0 ms: nhuong CPU, khong treo
                rc = h->sleep_ms(h->ud, (int)(P4_LOOP_MIN_MS - el));
                if (rc != P4_OK) {
                    return rc;
                }
            }
        }
    }
    for (int i = 0; i < n->n; i++) {
        int rc = p4_run_list(p, n->kids, n->nkids, h);
        if (rc != P4_OK) {
            return rc;
        }
    }
    return P4_OK;
}

static int run_node(const prog4_t *p, const p4_node_t *n, const p4_hal_t *h)
{
    if (n->op == P4_REPEAT) {
        return run_repeat(p, n, h);
    }
    h->on_step(h->ud, n->id);
    int rc = P4_OK;
    switch (n->op) {
    case P4_MOTOR_ON:
        rc = h->motor(h->ud, motor_idx(n), n->dir, n->speed);
        if (rc == P4_OK && n->ms > 0) {   // secs 0 = quay mai, khong cho
            rc = h->sleep_ms(h->ud, n->ms);
            if (rc == P4_OK) {
                rc = h->motor(h->ud, motor_idx(n), 0, 0);
            }
        }
        return rc;
    case P4_MOTOR_OFF:
        return h->motor(h->ud, motor_idx(n), 0, 0);
    case P4_DRIVE: {
        int da = 0;
        int db = 0;
        if (drive_dirs(n->dir, &da, &db) != 0) {
            return P4_DEVICE;
        }
        rc = h->motor(h->ud, 0, da, n->speed);
        if (rc == P4_OK) {
            rc = h->motor(h->ud, 1, db, n->speed);
        }
        if (rc == P4_OK) {
            rc = h->sleep_ms(h->ud, n->ms);
        }
        if (rc == P4_OK) {
            rc = h->motor(h->ud, 0, 0, 0);
            int rb = h->motor(h->ud, 1, 0, 0);
            rc = rc != P4_OK ? rc : rb;
        }
        return rc;
    }
    case P4_SERVO:
        rc = h->servo(h->ud, motor_idx(n), n->angle);
        return rc != P4_OK ? rc : h->sleep_ms(h->ud, 500);
    case P4_LIGHT:
        rc = h->light(h->ud, motor_idx(n), n->color);
        return rc != P4_OK ? rc : h->sleep_ms(h->ud, 300);
    case P4_MATRIX:
        rc = h->matrix(h->ud, n->img, n->color);
        return rc != P4_OK ? rc : h->sleep_ms(h->ud, 200);
    case P4_MATRIX_OFF:
        return h->matrix(h->ud, NULL, 0);
    case P4_SOUND:
        rc = h->sound(h->ud, n->note);
        if (rc == P4_OK) {
            rc = h->sleep_ms(h->ud, n->ms);
        }
        if (rc == P4_OK) {
            rc = h->sound(h->ud, -1);
        }
        return rc;
    case P4_WAIT:
        return h->sleep_ms(h->ud, n->ms);
    case P4_WAIT_TOUCH:
        return h->wait_event(h->ud, P4_EV_TOUCH, n->port);
    case P4_WAIT_BTN:
        return h->wait_event(h->ud, P4_EV_BTN, 0);
    default:
        return P4_DEVICE;   // when_* khong chay trong chuoi
    }
}

int p4_run_list(const prog4_t *p, const uint8_t *list, int n, const p4_hal_t *h)
{
    for (int i = 0; i < n; i++) {
        int rc = run_node(p, &p->nodes[list[i]], h);
        if (rc != P4_OK) {
            return rc;
        }
    }
    return P4_OK;
}

int p4_run_main(const prog4_t *p, const p4_hal_t *h)
{
    return p4_run_list(p, p->main, p->n_main, h);
}

int p4_run_event(const prog4_t *p, int ev_index, const p4_hal_t *h)
{
    if (ev_index < 0 || ev_index >= p->n_ev) {
        return P4_DEVICE;
    }
    const p4_node_t *e = &p->nodes[p->ev[ev_index]];
    return p4_run_list(p, e->kids, e->nkids, h);
}

p4_evres_t p4_sess_event(p4_sess_t *s, const prog4_t *p, int kind, char port, int64_t now_ms)
{
    p4_evres_t r = {false, -1};
    if (!s->busy && !s->armed) {
        return r;
    }
    if (s->waiting && s->wait_kind == kind && (kind == P4_EV_BTN || s->wait_port == port)) {
        s->waiting = false;
        s->wake = true;
        s->deadline_ms = now_ms + P4_IDLE_ARMED_MS;
        return r;   // da giai phong cho, khong chay chuoi moi
    }
    if (s->busy) {
        return r;   // dang chay chuoi khac: bo qua, khong xep hang
    }
    for (int e = 0; e < p->n_ev; e++) {
        const p4_node_t *nd = &p->nodes[p->ev[e]];
        bool match = kind == P4_EV_BTN ? nd->op == P4_WHEN_BTN : (nd->op == P4_WHEN_TOUCH && nd->port == port);
        if (match) {
            r.run = true;
            r.chain = e;
            s->busy = true;
            s->deadline_ms = now_ms + P4_IDLE_ARMED_MS;
            return r;
        }
    }
    s->deadline_ms = now_ms + P4_IDLE_ARMED_MS;   // co su kien: con "song"
    return r;
}

p4_btn_action_t p4_sess_run_button(const p4_sess_t *s)
{
    if (s->busy) {
        return P4_BTN_STOP;
    }
    return s->have_prog ? P4_BTN_RERUN : P4_BTN_NONE;
}

bool p4_sess_idle_expired(const p4_sess_t *s, int64_t now_ms)
{
    return s->armed && !s->busy && now_ms > s->deadline_ms;
}

void p4_sess_chain_done(p4_sess_t *s, bool has_events, int64_t now_ms)
{
    s->busy = false;
    s->waiting = false;
    s->armed = has_events;
    if (has_events) {
        s->deadline_ms = now_ms + P4_IDLE_ARMED_MS;
    }
}
