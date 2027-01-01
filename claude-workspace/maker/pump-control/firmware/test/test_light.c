// Test logic den tu bat theo gio (main/light_auto.c)
#include <stdio.h>

#include "../main/light_auto.h"

static int fails, checks;
#define CHECK(c) do { checks++; if (!(c)) { fails++; printf("LOI dong %d: %s\n", __LINE__, #c); } } while (0)
#define T(h, m) ((h) * 60 + (m))

int main(void)
{
    light_auto_t l;
    // 1. moc bat / tat dung phut, moi moc dung 1 lenh, nhieu ngay
    light_auto_init(&l, true, T(18, 0), T(22, 0));
    CHECK(light_auto_step(&l, true, T(12, 0)) == LIGHT_KEEP);
    for (int i = T(12, 1); i < T(12, 1) + 3 * LIGHT_DAY_MIN; i++) {
        int now = i % LIGHT_DAY_MIN;
        light_action_t want = now == T(18, 0) ? LIGHT_TURN_ON : now == T(22, 0) ? LIGHT_TURN_OFF : LIGHT_KEEP;
        for (int k = 0; k < 3; k++) {
            CHECK(light_auto_step(&l, true, now) == (k ? LIGHT_KEEP : want));
        }
    }
    // 2. moi cap gio bat / tat (buoc 30 phut), moi phut: den dung cua so, ke ca qua nua dem
    for (int on = 0; on < LIGHT_DAY_MIN; on += 30) {
        for (int off = 0; off < LIGHT_DAY_MIN; off += 30) {
            light_auto_init(&l, true, on, off);
            bool lamp = false;
            int len = (off - on + LIGHT_DAY_MIN) % LIGHT_DAY_MIN;
            for (int i = 0; i < 2 * LIGHT_DAY_MIN; i++) {
                int now = i % LIGHT_DAY_MIN;
                light_action_t a = light_auto_step(&l, true, now);
                lamp = a == LIGHT_TURN_ON ? true : a == LIGHT_TURN_OFF ? false : lamp;
                CHECK(lamp == ((now - on + LIGHT_DAY_MIN) % LIGHT_DAY_MIN < len));
            }
        }
    }
    // 3. mat dien co lai giua gio sang -> bat lai; ngoai gio -> khong dung toi
    light_auto_init(&l, true, T(18, 0), T(5, 30));
    CHECK(light_auto_step(&l, false, 0) == LIGHT_KEEP);  // chua co gio
    CHECK(light_auto_step(&l, true, T(2, 0)) == LIGHT_TURN_ON);
    CHECK(light_auto_step(&l, false, 0) == LIGHT_KEEP);  // mat gio giua chung: giu nguyen
    CHECK(light_auto_step(&l, true, T(2, 1)) == LIGHT_KEEP);
    light_auto_init(&l, true, T(18, 0), T(5, 30));
    CHECK(light_auto_step(&l, true, T(9, 0)) == LIGHT_KEEP);
    // 4. tat che do -> khong ra lenh; bat lai trong gio -> bat den
    l.enabled = false;
    CHECK(light_auto_step(&l, true, T(18, 0)) == LIGHT_KEEP);
    l.enabled = true;
    CHECK(light_auto_step(&l, true, T(19, 0)) == LIGHT_TURN_ON);
    // 5. doi gio khi dang sang: ra khoi cua so -> tat
    l.off_min = T(18, 30);
    CHECK(light_auto_step(&l, true, T(19, 0)) == LIGHT_TURN_OFF);
    // 6. doc gio
    const struct { const char *s; int v; } p[] = {
        {"18:30", T(18, 30)}, {"18h30", T(18, 30)}, {"18h", T(18, 0)}, {"18", T(18, 0)}, {" 6:05 ", T(6, 5)},
        {"0:00", 0}, {"23:59", T(23, 59)}, {"5H5", T(5, 5)}, {"18.15", T(18, 15)},
        {"24:00", -1}, {"18:60", -1}, {"", -1}, {"abc", -1}, {"18:", -1}, {"018:00", -1}, {"1800", -1},
        {"18:30x", -1}, {"-1:00", -1}, {"6 giờ", -1}, {"18:300", -1}};
    for (unsigned i = 0; i < sizeof(p) / sizeof(p[0]); i++) {
        CHECK(light_parse_time(p[i].s) == p[i].v);
    }
    CHECK(light_parse_time(NULL) == -1);
    printf("test_light: %d kiem, %d loi -> %s\n", checks, fails, fails ? "FAIL" : "PASS");
    return fails != 0;
}
