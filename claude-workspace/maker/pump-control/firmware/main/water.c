#include "water.h"

#include <string.h>

static uint32_t age(uint32_t now, uint32_t since)
{
    return now - since;  // unsigned: dung ca khi tran so
}

static int clamp_min(int m)
{
    if (m < WATER_MIN_MINUTES) {
        return WATER_MIN_MINUTES;
    }
    if (m > WATER_MAX_MINUTES) {
        return WATER_MAX_MINUTES;
    }
    return m;
}

void water_init(water_t *w, uint32_t now_ms)
{
    memset(w, 0, sizeof(*w));
    w->level = WATER_LEVEL_UNKNOWN;
    w->pump_off_ms = now_ms;  // co dien lai -> cung phai cho het khoa 5 s
    w->last_step_ms = now_ms;
}

// Van "dung duoc" de bom: dang mo, dang duoc viec can, va da mo >= LEAD
static bool valve_ready(bool open, bool wanted, uint32_t open_ms, uint32_t now)
{
    return open && wanted && age(now, open_ms) >= WATER_VALVE_LEAD_MS;
}

bool water_press_tank(const water_t *w, water_inputs_t *in, bool on)
{
    if (on) {
        if (in->irrigate_req && w->level == WATER_LEVEL_FULL) {
            return false;
        }
        in->irrigate_req = false;  // 2 nut loai tru nhau
    } else if (in->tank_req) {
        in->tank_mode = false;
    }
    in->tank_req = on;
    return true;
}

water_outputs_t water_step(water_t *w, uint32_t now, const water_inputs_t *in)
{
    uint32_t events = 0;
    uint32_t irrig_ms = (uint32_t)clamp_min(in->irrigate_minutes) * 60000u;
    uint32_t tank_ms = (uint32_t)clamp_min(in->tank_max_minutes) * 60000u;

    // 1) Phao: chi nhan muc moi khi giu nguyen >= 5 s; luc khoi dong = chua ro (coi nhu day)
    if (age(now, w->last_step_ms) > 1000u) {
        w->cand_valid = false;  // buoc bi tre -> khong tin thoi gian da dem
    }
    w->last_step_ms = now;
    if (!w->cand_valid || w->cand_dry != in->float_dry) {
        w->cand_valid = true;
        w->cand_dry = in->float_dry;
        w->cand_since_ms = now;
    }
    if (age(now, w->cand_since_ms) >= WATER_FLOAT_STABLE_MS) {
        w->level = w->cand_dry ? WATER_LEVEL_DRY : WATER_LEVEL_FULL;
    }

    // 2) Loi phao: xoa khi tat che do tu dong, hoac phao bao DAY;
    //    nut tay vua bat (canh len) cung xoa loi (khach chu dong thu lai)
    bool tr = in->tank_req;
    if (!tr) {
        w->tank_ignore = false;
    }
    bool mode_off_edge = !in->tank_mode && w->prev_tank_mode;  // tat che do tu dong = xoa loi (nhu cu)
    w->prev_tank_mode = in->tank_mode;
    if (w->fault && (mode_off_edge || w->level == WATER_LEVEL_FULL || (tr && !w->prev_tank_req))) {
        w->fault = false;
        events |= WATER_EV_FLOAT_FAULT_CLEAR;
    }
    w->prev_tank_req = tr;

    // 3) Viec tuoi vuon (muc yeu cau; viec moi bi chan khi OTA)
    if (!in->irrigate_req) {
        w->irrig_active = false;
        w->irrig_ignore = false;
    } else if (!w->irrig_active && !w->irrig_ignore) {
        if (in->block_new) {
            w->irrig_ignore = true;
            events |= WATER_EV_IRRIGATE_BLOCKED;
        } else {
            w->irrig_active = true;
            w->irrig_start_ms = now;
        }
    }
    if (w->irrig_active && age(now, w->irrig_start_ms) >= irrig_ms) {
        w->irrig_active = false;
        w->irrig_ignore = true;  // yeu cau van con: khong tu chay lai cho toi khi app dat Off
        events |= WATER_EV_IRRIGATE_DONE;
    }

    // 4) Viec bom len bon (loai tru voi tuoi: dang tuoi thi bom bon nhuong; tuoi xong thi tu bom tiep neu van can)
    bool manual = tr && !w->tank_ignore;
    if (manual && w->level == WATER_LEVEL_FULL) {
        events |= w->tank_active ? WATER_EV_TANK_DONE : WATER_EV_TANK_REFUSED_FULL;
        w->tank_ignore = true;  // cho app tat nut roi moi nhan lai
        manual = false;
    }
    bool can_tank = !w->fault && !w->irrig_active && w->level == WATER_LEVEL_DRY && (manual || in->tank_mode);
    if (!can_tank) {
        w->tank_active = false;
    } else if (!w->tank_active && !in->block_new) {
        w->tank_active = true;
        w->tank_start_ms = now;
    }
    if (w->tank_active && age(now, w->tank_start_ms) >= tank_ms) {
        w->tank_active = false;
        w->fault = true;
        events |= WATER_EV_FLOAT_FAULT;
    }

    bool want1 = w->tank_active;
    bool want2 = w->irrig_active;
    bool pump_want = want1 || want2;

    // 5) Tat bom TRUOC
    if (w->pump && !pump_want) {
        w->pump = false;
        w->pump_off_ms = now;
    }

    // 6) Mo van can cho viec
    if (want1 && !w->valve1) {
        w->valve1 = true;
        w->valve1_open_ms = now;
    }
    if (want2 && !w->valve2) {
        w->valve2 = true;
        w->valve2_open_ms = now;
    }

    // 7) Dong van het viec: bom dang chay -> chi dong khi van kia da san sang; bom tat -> sau LAG
    bool r1 = valve_ready(w->valve1, want1, w->valve1_open_ms, now);
    bool r2 = valve_ready(w->valve2, want2, w->valve2_open_ms, now);
    bool lag_ok = !w->pump && age(now, w->pump_off_ms) >= WATER_VALVE_LAG_MS;
    if (w->valve1 && !want1 && (w->pump ? r2 : lag_ok)) {
        w->valve1 = false;
    }
    if (w->valve2 && !want2 && (w->pump ? r1 : lag_ok)) {
        w->valve2 = false;
    }

    // 8) Bat bom SAU: het khoa 5 s va co van san sang (da mo >= 2 s)
    if (!w->pump && pump_want && age(now, w->pump_off_ms) >= WATER_PUMP_MIN_OFF_MS && (r1 || r2)) {
        w->pump = true;
    }

    water_outputs_t o;
    memset(&o, 0, sizeof(o));
    o.pump = w->pump;
    o.valve1 = w->valve1;
    o.valve2 = w->valve2;
    o.events = events;
    o.level = w->level;
    o.fault = w->fault;
    o.irrigating = w->irrig_active;
    o.tanking = w->tank_active;
    if (w->irrig_active) {
        uint32_t left = irrig_ms - age(now, w->irrig_start_ms);
        o.irrigate_left_min = (int)((left + 59999u) / 60000u);
    }
    if (pump_want && !w->pump) {
        o.status = WATER_ST_WAIT_VALVE;
    } else if (w->pump && w->valve1 && w->valve2) {
        o.status = WATER_ST_SWITCH;
    } else if (want2) {
        o.status = WATER_ST_IRRIGATE;
    } else if (want1) {
        o.status = WATER_ST_TANK;
    } else if (w->fault) {
        o.status = WATER_ST_FLOAT_FAULT;
    } else if (w->level == WATER_LEVEL_FULL && in->tank_mode) {
        o.status = WATER_ST_TANK_FULL;
    } else {
        o.status = WATER_ST_IDLE;
    }
    return o;
}
