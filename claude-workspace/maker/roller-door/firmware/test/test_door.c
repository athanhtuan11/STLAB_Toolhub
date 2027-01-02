// Test logic cua cuon tren may tinh (goi that ma trong main/door.c)
#include <stdio.h>
#include <stdlib.h>
#include "../main/door.h"

static int fails;
#define CHECK(c) do { if (!(c)) { fails++; printf("LOI dong %d: %s\n", __LINE__, #c); } } while (0)
#define TICK 50

static door_t d;
static uint32_t now;
typedef struct { int up, stop, down, first_up, first_down; } run_t;

static run_t run(int ms)
{
    run_t r = {0, 0, 0, -1, -1};
    for (int t = 0; t < ms; t += TICK) {
        door_out_t o = door_step(&d, now);
        if (o.up && r.first_up < 0) r.first_up = t;
        if (o.down && r.first_down < 0) r.first_down = t;
        r.up += o.up * TICK; r.stop += o.stop * TICK; r.down += o.down * TICK;
        now += TICK;
    }
    return r;
}

static void sequences(uint32_t start)
{
    now = start;
    door_init(&d);
    run_t r = run(10000);  // co dien lai: khong relay nao dong
    CHECK(!r.up && !r.stop && !r.down);

    CHECK(door_cmd(&d, now, DOOR_CMD_UP));
    r = run(10000);
    CHECK(r.stop == 800 && r.up == 800 && r.down == 0 && r.first_up == 1800 && !door_busy(&d));

    CHECK(door_cmd(&d, now, DOOR_CMD_DOWN));
    CHECK(!door_cmd(&d, now, DOOR_CMD_DOWN));  // bam lap: khong keo dai
    r = run(10000);
    CHECK(r.stop == 800 && r.down == 800 && r.up == 0 && r.first_down == 3800);

    door_cmd(&d, now, DOOR_CMD_DOWN);  // bam Dung trong luc dem nguoc -> khong dong nua
    run(3000);
    CHECK(door_cmd(&d, now, DOOR_CMD_STOP));
    r = run(10000);
    CHECK(r.stop == 800 && !r.down && !r.up);

    door_cmd(&d, now, DOOR_CMD_DOWN);  // dang nhan XUONG ma bam Mo -> nha XUONG ngay
    run(4000);
    CHECK(door_step(&d, now).down);
    CHECK(door_cmd(&d, now, DOOR_CMD_UP));
    r = run(10000);
    CHECK(!r.down && r.stop == 800 && r.up == 800);
}

int main(void)
{
    sequences(0);
    sequences(0xFFFFFFFFu - 12000);  // bo dem ms tran giua chung
    // Ngau nhien: khong bao gio 2 relay cung dong; LEN <-> XUONG cach nhau >= 1 s; khong nhan qua 1 nhip
    srand(1);
    door_init(&d);
    int last = 0, idle = 1 << 20, held = 0, steps = 200000;
    for (int i = 0; i < steps; i++) {
        if (rand() % 20 == 0) door_cmd(&d, now, (door_cmd_t)(rand() % 3));
        door_out_t o = door_step(&d, now);
        CHECK(o.up + o.stop + o.down <= 1);
        int dir = o.up ? 1 : (o.down ? 2 : 0);
        if (dir) {
            if (last && last != dir) CHECK(idle >= 1000);
            held = idle ? TICK : held + TICK;
            CHECK(held <= DOOR_PULSE_MS);
            last = dir;
            idle = 0;
        } else {
            idle += TICK;
        }
        now += TICK;
    }
    printf("test_door: %d buoc ngau nhien, %d loi -> %s\n", steps, fails, fails ? "FAIL" : "PASS");
    return fails ? 1 : 0;
}
