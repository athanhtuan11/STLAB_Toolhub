#include "door.h"

void door_init(door_t *d)
{
    d->phase = DOOR_IDLE;
    d->target = DOOR_CMD_STOP;
    d->t0 = 0;
}

static void enter(door_t *d, door_phase_t phase, uint32_t now)
{
    d->phase = phase;
    d->t0 = now;
}

bool door_cmd(door_t *d, uint32_t now, door_cmd_t cmd)
{
    if (cmd != DOOR_CMD_STOP && d->phase != DOOR_IDLE && d->target == cmd) {
        return false;
    }
    d->target = cmd;
    enter(d, DOOR_STOPPING, now);  // moi lenh bat dau bang DUNG; nhan LEN / XUONG dang do bi nha ngay
    return true;
}

door_out_t door_step(door_t *d, uint32_t now)
{
    uint32_t dt = now - d->t0;  // dung ca khi bo dem tran
    switch (d->phase) {
    case DOOR_STOPPING:
        if (dt >= DOOR_PULSE_MS) {
            enter(d, d->target == DOOR_CMD_STOP ? DOOR_IDLE : DOOR_GAP, now);
        }
        break;
    case DOOR_GAP:
        if (dt >= (d->target == DOOR_CMD_DOWN ? DOOR_GAP_DOWN_MS : DOOR_GAP_UP_MS)) {
            enter(d, DOOR_MOVING, now);
        }
        break;
    case DOOR_MOVING:
        if (dt >= DOOR_PULSE_MS) {
            enter(d, DOOR_IDLE, now);
        }
        break;
    case DOOR_IDLE:
        break;
    }
    door_out_t o = {
        .up = d->phase == DOOR_MOVING && d->target == DOOR_CMD_UP,
        .stop = d->phase == DOOR_STOPPING,
        .down = d->phase == DOOR_MOVING && d->target == DOOR_CMD_DOWN,
    };
    return o;
}

bool door_busy(const door_t *d)
{
    return d->phase != DOOR_IDLE;
}
