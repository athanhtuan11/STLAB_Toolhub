// Test logic nuoc tren may tinh: goi THAT main/water.c (khong chep logic).
// Bien dich + chay: run_tests.ps1 (hoac run_tests.sh).
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "../main/water.h"

static long g_checks;  // so buoc da kiem bat bien
static int g_cases, g_fail;

#define CHECK(cond, ...)                                                  \
    do {                                                                  \
        if (!(cond)) {                                                    \
            printf("  FAIL %s:%d: ", __FILE__, __LINE__);                 \
            printf(__VA_ARGS__);                                          \
            printf("\n");                                                 \
            g_fail++;                                                     \
        }                                                                 \
    } while (0)

// Bo mo phong: tu theo doi dau ra de kiem bat bien 1-4 (khong tin trang thai noi bo)
typedef struct {
    water_t w;
    uint32_t t;
    water_inputs_t in;
    water_outputs_t o;
    uint32_t open1, open2, pump_off, pump_on_at, last_valve_close_chk;
    bool p_pump, p_v1, p_v2;
    uint32_t ev;      // su kien cong don
    int viol;         // so lan vi pham bat bien
    uint32_t t0;
} sim_t;

static void sim_init(sim_t *s, uint32_t t0)
{
    memset(s, 0, sizeof(*s));
    s->t = t0;
    s->t0 = t0;
    water_init(&s->w, t0);
    s->in.irrigate_minutes = 30;
    s->in.tank_max_minutes = 60;
    s->in.float_dry = false;
    s->pump_off = t0;
}

static void sim_step(sim_t *s, uint32_t dt)
{
    s->t += dt;
    s->o = water_step(&s->w, s->t, &s->in);
    s->ev |= s->o.events;
    // theo doi mo van / tat bom tu dau ra
    if (s->o.valve1 && !s->p_v1) s->open1 = s->t;
    if (s->o.valve2 && !s->p_v2) s->open2 = s->t;
    bool r1 = s->o.valve1 && (s->t - s->open1) >= WATER_VALVE_LEAD_MS;
    bool r2 = s->o.valve2 && (s->t - s->open2) >= WATER_VALVE_LEAD_MS;
    g_checks++;
    // BAT BIEN 1: bom bat => co van mo >= 2 s
    if (s->o.pump && !(r1 || r2)) {
        s->viol++;
        CHECK(0, "bat bien 1: bom bat nhung khong co van mo >= 2 s (t=%u)", (unsigned)(s->t - s->t0));
    }
    // BAT BIEN 2: dong van cuoi chi khi bom da tat >= 2 s
    bool closed_last = (s->p_v1 || s->p_v2) && !(s->o.valve1 || s->o.valve2);
    if (closed_last && (s->o.pump || (s->t - s->pump_off) < WATER_VALVE_LAG_MS)) {
        s->viol++;
        CHECK(0, "bat bien 2: dong van cuoi khi bom chua tat du 2 s (t=%u)", (unsigned)(s->t - s->t0));
    }
    // BAT BIEN 4: bom bat lai chi sau >= 5 s ke tu luc tat (hoac khoi dong)
    if (s->o.pump && !s->p_pump && (s->t - s->pump_off) < WATER_PUMP_MIN_OFF_MS) {
        s->viol++;
        CHECK(0, "bat bien 4: bat bom khi chua het khoa 5 s (t=%u)", (unsigned)(s->t - s->t0));
    }
    // Khong bao gio dong van ngay khi con bom (khong co van mo)
    if (s->o.pump && !(s->o.valve1 || s->o.valve2)) {
        s->viol++;
        CHECK(0, "bom bat nhung khong van nao mo");
    }
    if (!s->o.pump && s->p_pump) s->pump_off = s->t;
    s->p_pump = s->o.pump;
    s->p_v1 = s->o.valve1;
    s->p_v2 = s->o.valve2;
}

static void run_ms(sim_t *s, uint32_t ms)
{
    for (uint32_t d = 0; d < ms; d += 100) sim_step(s, 100);
}

// chay toi khi dieu kien dung hoac het gioi han (ms)
static void run_until_pump(sim_t *s, bool want, uint32_t limit)
{
    for (uint32_t d = 0; d < limit && s->o.pump != want; d += 100) sim_step(s, 100);
}

// dua phao ve DAY on dinh + qua khoa khoi dong
static void settle_full(sim_t *s)
{
    s->in.float_dry = false;
    run_ms(s, 6000);
}

static void begin(const char *name)
{
    g_cases++;
    printf("[ca %02d] %s\n", g_cases, name);
}

static void case_irrigate_basic(void)
{
    begin("bat tuoi: van2 mo ngay, bom bat dung sau 2 s (da qua khoa khoi dong)");
    sim_t s;
    sim_init(&s, 1000);
    settle_full(&s);
    s.in.irrigate_req = true;
    sim_step(&s, 100);
    uint32_t t_req = s.t;
    CHECK(s.o.valve2 && !s.o.valve1, "van2 phai mo ngay");
    CHECK(!s.o.pump, "bom chua duoc bat");
    CHECK(s.o.status == WATER_ST_WAIT_VALVE, "trang thai cho van");
    run_until_pump(&s, true, 5000);
    CHECK(s.o.pump, "bom phai bat");
    CHECK(s.open2 + WATER_VALVE_LEAD_MS <= s.t, "bom bat khi van da mo >= 2 s");
    CHECK(s.t - t_req <= WATER_VALVE_LEAD_MS + 100, "bom bat khong muon qua 2 s (%u ms)", (unsigned)(s.t - t_req));
    CHECK(s.o.status == WATER_ST_IRRIGATE, "trang thai Dang tuoi");
    CHECK(s.o.irrigate_left_min == 30, "con lai 30 phut (%d)", s.o.irrigate_left_min);
    CHECK(s.viol == 0, "vi pham bat bien");
}

static void case_irrigate_off(void)
{
    begin("tat tuoi: bom tat TRUOC, van dong sau 2 s");
    sim_t s;
    sim_init(&s, 0);
    settle_full(&s);
    s.in.irrigate_req = true;
    run_ms(&s, 3000);
    CHECK(s.o.pump && s.o.valve2, "dang tuoi");
    s.in.irrigate_req = false;
    sim_step(&s, 100);
    CHECK(!s.o.pump, "bom tat ngay");
    CHECK(s.o.valve2, "van con mo ngay luc bom tat");
    uint32_t t_off = s.t;
    run_ms(&s, 1800);
    CHECK(s.o.valve2, "van con mo sau 1,9 s");
    run_ms(&s, 300);
    CHECK(!s.o.valve2, "van dong sau 2 s");
    CHECK(s.t - t_off >= WATER_VALVE_LAG_MS, "lag >= 2 s");
    CHECK(s.viol == 0, "vi pham bat bien");
}

static void case_irrigate_timeout(void)
{
    begin("tuoi het gio -> su kien DONE, tat bom truoc roi dong van, khong tu chay lai");
    sim_t s;
    sim_init(&s, 0);
    settle_full(&s);
    s.in.irrigate_minutes = 5;
    s.in.irrigate_req = true;
    uint32_t t_req = s.t;
    run_ms(&s, 5u * 60000u - 500);
    CHECK(s.o.pump && !(s.ev & WATER_EV_IRRIGATE_DONE), "chua het gio");
    CHECK(s.o.irrigate_left_min == 1, "con 1 phut (%d)", s.o.irrigate_left_min);
    run_ms(&s, 1000);
    CHECK(s.ev & WATER_EV_IRRIGATE_DONE, "co su kien tuoi xong");
    CHECK(!s.o.pump && !s.o.irrigating, "bom tat");
    CHECK(s.t - t_req >= 5u * 60000u, "dung 5 phut");
    run_ms(&s, 3000);
    CHECK(!s.o.valve2, "van dong sau 2 s");
    // yeu cau con True (app chua dat Off) -> khong tu chay lai
    run_ms(&s, 20000);
    CHECK(!s.o.pump && !s.o.valve2, "khong tu chay lai");
    s.in.irrigate_req = false;
    run_ms(&s, 6000);
    s.in.irrigate_req = true;
    run_ms(&s, 3000);
    CHECK(s.o.pump, "bat lai duoc sau khi Off roi On");
    CHECK(s.viol == 0, "vi pham bat bien");
}

static void case_tank_basic(void)
{
    begin("phao can -> bom bon (van1); day -> dung");
    sim_t s;
    sim_init(&s, 0);
    s.in.tank_mode = true;
    s.in.float_dry = true;
    run_ms(&s, 4000);
    CHECK(!s.o.pump && !s.o.valve1, "phao can chua du 5 s -> chua bom");
    CHECK(s.o.level == WATER_LEVEL_UNKNOWN, "muc chua ro");
    run_ms(&s, 1500);
    CHECK(s.o.level == WATER_LEVEL_DRY, "muc can sau 5 s");
    CHECK(s.o.valve1 && !s.o.valve2, "van1 mo");
    run_until_pump(&s, true, 4000);
    CHECK(s.o.pump, "bom bat");
    CHECK(s.o.status == WATER_ST_TANK, "Dang bom len bon");
    run_ms(&s, 60000);
    CHECK(s.o.pump, "van bom khi chua day");
    s.in.float_dry = false;
    run_ms(&s, 4000);
    CHECK(s.o.pump, "phao day < 5 s chua dung");
    run_ms(&s, 1500);
    CHECK(!s.o.pump, "day on dinh -> bom tat");
    CHECK(s.o.valve1, "van1 con mo ngay luc tat");
    run_ms(&s, 2200);
    CHECK(!s.o.valve1, "van1 dong sau 2 s");
    CHECK(s.o.level == WATER_LEVEL_FULL, "muc day");
    CHECK(s.viol == 0, "vi pham bat bien");
}

static void case_float_noise(void)
{
    begin("phao nhieu < 5 s khong doi trang thai");
    sim_t s;
    sim_init(&s, 0);
    s.in.tank_mode = true;
    settle_full(&s);
    CHECK(s.o.level == WATER_LEVEL_FULL, "day on dinh");
    for (int k = 0; k < 20; k++) {
        s.in.float_dry = true;
        run_ms(&s, 4500);  // < 5 s
        s.in.float_dry = false;
        run_ms(&s, 300);
        CHECK(!s.o.pump && !s.o.valve1, "khong bom do nhieu (k=%d)", k);
    }
    // nhap nhay nhanh
    for (int k = 0; k < 400; k++) {
        s.in.float_dry = (k & 1);
        run_ms(&s, 200);
    }
    CHECK(s.o.level == WATER_LEVEL_FULL && !s.o.valve1, "nhap nhay nhanh khong doi muc");
    CHECK(s.viol == 0, "vi pham bat bien");
}

static void case_float_unknown_boot(void)
{
    begin("khoi dong: phao chua ro -> khong bom, ke ca phao can + che do bom bon bat");
    sim_t s;
    sim_init(&s, 123456);
    s.in.tank_mode = true;
    s.in.float_dry = true;
    for (uint32_t d = 0; d < WATER_FLOAT_STABLE_MS - 200; d += 100) {
        sim_step(&s, 100);
        CHECK(!s.o.pump && !s.o.valve1 && !s.o.valve2, "tat het truoc khi phao on dinh");
        CHECK(s.o.level == WATER_LEVEL_UNKNOWN, "chua ro");
    }
    // sau khi khoi dong, relay deu TAT ngay buoc dau tien
    sim_t s2;
    sim_init(&s2, 0);
    sim_step(&s2, 0);
    CHECK(!s2.o.pump && !s2.o.valve1 && !s2.o.valve2, "buoc dau: 3 relay tat");
    CHECK(s.viol == 0, "vi pham bat bien");
}

static void case_tank_fault(void)
{
    begin("bom bon qua gioi han -> loi phao, khong chay lai tu khi tat roi bat lai che do");
    sim_t s;
    sim_init(&s, 0);
    s.in.tank_mode = true;
    s.in.tank_max_minutes = 5;
    s.in.float_dry = true;
    run_ms(&s, 6000);
    CHECK(s.o.valve1, "bat dau bom");
    run_ms(&s, 5u * 60000u + 1000);
    CHECK(s.ev & WATER_EV_FLOAT_FAULT, "co su kien loi phao");
    CHECK(s.o.fault && !s.o.pump, "loi + bom tat");
    CHECK(s.o.status == WATER_ST_FLOAT_FAULT, "trang thai Loi phao");
    run_ms(&s, 3000);
    CHECK(!s.o.valve1, "van dong");
    run_ms(&s, 600000);
    CHECK(!s.o.pump && !s.o.valve1 && s.o.fault, "phao van can nhung khong tu chay lai");
    s.in.tank_mode = false;
    run_ms(&s, 300);
    CHECK(!s.o.fault, "tat che do -> xoa loi");
    s.in.tank_mode = true;
    run_ms(&s, 1000);
    CHECK(s.o.valve1, "bat lai che do -> chay lai (phao van can)");
    // loi xoa khi phao bao day
    s.in.tank_max_minutes = 5;
    run_ms(&s, 5u * 60000u + 1000);
    CHECK(s.o.fault, "loi lan 2");
    s.in.float_dry = false;
    run_ms(&s, 6000);
    CHECK(!s.o.fault, "phao day on dinh -> xoa loi");
    CHECK(s.viol == 0, "vi pham bat bien");
}

static void case_overlap(void)
{
    begin("2 viec chong nhau roi ket thuc lan luot");
    sim_t s;
    sim_init(&s, 0);
    s.in.tank_mode = true;
    s.in.float_dry = true;
    run_ms(&s, 10000);
    CHECK(s.o.pump && s.o.valve1, "dang bom bon");
    s.in.irrigate_req = true;
    sim_step(&s, 100);
    CHECK(s.o.valve1 && s.o.valve2 && s.o.pump, "mo them van2, bom van chay");
    CHECK(s.o.status == WATER_ST_BOTH, "Tuoi + bom bon");
    run_ms(&s, 5000);
    // bon day truoc: dong van1 ngay, bom van chay
    s.in.float_dry = false;
    run_ms(&s, 5300);
    CHECK(s.o.pump && s.o.valve2 && !s.o.valve1, "bon day: van1 dong ngay, bom chay tiep cho tuoi");
    CHECK(s.o.status == WATER_ST_IRRIGATE, "con tuoi");
    s.in.irrigate_req = false;
    sim_step(&s, 100);
    CHECK(!s.o.pump && s.o.valve2, "tat tuoi: bom tat truoc");
    run_ms(&s, 2200);
    CHECK(!s.o.valve2, "van2 dong sau 2 s");
    // dao nguoc: tuoi xong truoc, bon con
    s.in.float_dry = true;
    run_ms(&s, 10000);
    s.in.irrigate_req = true;
    run_ms(&s, 4000);
    s.in.irrigate_req = false;
    sim_step(&s, 100);
    CHECK(s.o.pump && s.o.valve1 && !s.o.valve2, "tuoi xong: van2 dong ngay, bom van chay cho bon");
    CHECK(s.viol == 0, "vi pham bat bien");
}

static void case_new_job_not_ready(void)
{
    begin("viec 1 xong khi viec 2 vua mo van (<2 s): van viec 1 giu cho den khi van 2 san sang");
    sim_t s;
    sim_init(&s, 0);
    s.in.tank_mode = true;
    s.in.float_dry = true;
    run_ms(&s, 10000);
    CHECK(s.o.pump, "dang bom bon");
    s.in.irrigate_req = true;
    sim_step(&s, 100);
    s.in.float_dry = false;
    run_ms(&s, 5100);  // phao day on dinh, nhung van2 moi mo them chua toi 2 s? (da > 2 s) kiem bang bat bien
    CHECK(s.viol == 0, "vi pham bat bien");
    // truong hop ngat: tat bon dung luc van2 vua mo
    sim_t u;
    sim_init(&u, 0);
    u.in.tank_mode = true;
    u.in.float_dry = true;
    run_ms(&u, 10000);
    u.in.tank_mode = false;  // dung bon
    sim_step(&u, 100);
    u.in.irrigate_req = true;  // tuoi vua mo
    for (int k = 0; k < 30; k++) sim_step(&u, 100);
    CHECK(u.viol == 0, "vi pham bat bien (chuyen viec)");
    CHECK(u.o.valve2, "van2 mo");
}

static void case_lockout(void)
{
    begin("bat/tat don dap trong khoa 5 s: van mo cho, bom bat khi het khoa");
    sim_t s;
    sim_init(&s, 0);
    settle_full(&s);
    s.in.irrigate_req = true;
    run_ms(&s, 3000);
    CHECK(s.o.pump, "dang bom");
    s.in.irrigate_req = false;
    sim_step(&s, 100);
    uint32_t t_off = s.t;
    s.in.irrigate_req = true;  // bat lai ngay
    run_ms(&s, 2500);
    CHECK(s.o.valve2, "van van mo");
    CHECK(!s.o.pump, "bom dang bi khoa 5 s");
    CHECK(s.o.status == WATER_ST_WAIT_VALVE, "trang thai cho");
    run_until_pump(&s, true, 6000);
    CHECK(s.o.pump, "bom bat khi het khoa");
    CHECK(s.t - t_off >= WATER_PUMP_MIN_OFF_MS, "khoa >= 5 s (%u)", (unsigned)(s.t - t_off));
    CHECK(s.t - t_off <= WATER_PUMP_MIN_OFF_MS + 200, "bat khong tre qua (%u)", (unsigned)(s.t - t_off));
    // don dap
    for (int k = 0; k < 40; k++) {
        s.in.irrigate_req = (k % 3) != 0;
        run_ms(&s, 700);
    }
    CHECK(s.viol == 0, "vi pham bat bien");
}

static void case_boot_lockout(void)
{
    begin("co dien lai: bom khoa them 5 s ke tu luc khoi dong");
    sim_t s;
    sim_init(&s, 777);
    s.in.irrigate_req = true;
    run_ms(&s, 4900);
    CHECK(!s.o.pump && s.o.valve2, "van mo, bom dang khoa");
    run_ms(&s, 300);
    CHECK(s.o.pump, "bom bat sau 5 s tu khoi dong");
    CHECK(s.viol == 0, "vi pham bat bien");
}

static void case_ota_block(void)
{
    begin("dang OTA: khong bat dau viec moi; viec dang chay van chay");
    sim_t s;
    sim_init(&s, 0);
    settle_full(&s);
    s.in.block_new = true;
    s.in.irrigate_req = true;
    run_ms(&s, 5000);
    CHECK(!s.o.pump && !s.o.valve2, "khong tuoi khi OTA");
    CHECK(s.ev & WATER_EV_IRRIGATE_BLOCKED, "co su kien bi chan");
    s.in.irrigate_req = false;
    s.in.block_new = false;
    run_ms(&s, 300);
    s.in.irrigate_req = true;
    run_ms(&s, 3000);
    CHECK(s.o.pump, "het OTA -> tuoi duoc");
    s.in.block_new = true;
    run_ms(&s, 3000);
    CHECK(s.o.pump, "viec dang chay khong bi ngat");
    // bom bon khi OTA
    sim_t u;
    sim_init(&u, 0);
    u.in.tank_mode = true;
    u.in.float_dry = true;
    u.in.block_new = true;
    run_ms(&u, 20000);
    CHECK(!u.o.pump && !u.o.valve1, "khong bom bon khi OTA");
    CHECK(s.viol == 0 && u.viol == 0, "vi pham bat bien");
}

static void case_minutes_clamp(void)
{
    begin("so phut ngoai khoang bi kep 5..240");
    sim_t s;
    sim_init(&s, 0);
    settle_full(&s);
    s.in.irrigate_minutes = 0;
    s.in.irrigate_req = true;
    sim_step(&s, 100);
    CHECK(s.o.irrigate_left_min == 5, "kep len 5 (%d)", s.o.irrigate_left_min);
    s.in.irrigate_minutes = 100000;
    sim_step(&s, 100);
    CHECK(s.o.irrigate_left_min == 240, "kep xuong 240 (%d)", s.o.irrigate_left_min);
}

static void case_time_wrap(void)
{
    begin("tran so thoi gian uint32 khong lam hong logic");
    sim_t s;
    sim_init(&s, 0xFFFFFFFFu - 20000u);
    settle_full(&s);
    s.in.irrigate_req = true;
    run_ms(&s, 6000);
    CHECK(s.o.pump && s.o.valve2, "tuoi qua moc tran so");
    run_ms(&s, 30000);
    CHECK(s.o.pump && s.viol == 0, "van chay dung sau khi tran so");
}

// Quet ngau nhien: dau vao doi bat ky luc nao (ke ca moi 100 ms), kiem bat bien o MOI buoc
static long case_random_sweep(void)
{
    begin("quet ngau nhien >= 10000 buoc (seed co dinh) kiem bat bien moi buoc");
    long total = 0;
    uint32_t seed = 20261228u;
    const int runs = 40;
    const int steps = 5000;  // 40 x 5000 = 200000 buoc
    for (int r = 0; r < runs; r++) {
        sim_t s;
        sim_init(&s, (uint32_t)(r * 7777u) + (r == 3 ? 0xFFFFF000u : 0));
        // moi lan co kieu dao dong khac: nhanh (don dap) / cham (on dinh dai)
        uint32_t flip_mask = (r % 4 == 0) ? 0x7 : (r % 4 == 1) ? 0x3F : (r % 4 == 2) ? 0x1FF : 0x7FF;
        for (int k = 0; k < steps; k++) {
            seed = seed * 1664525u + 1013904223u;
            uint32_t rnd = seed >> 8;
            if ((rnd & flip_mask) == 0) s.in.irrigate_req = !s.in.irrigate_req;
            if (((rnd >> 12) & flip_mask) == 0) s.in.tank_mode = !s.in.tank_mode;
            if (((rnd >> 4) & (flip_mask >> 1)) == 0) s.in.float_dry = !s.in.float_dry;
            if (((rnd >> 16) & 0x3FFF) == 0) s.in.block_new = !s.in.block_new;
            if (((rnd >> 18) & 0x7FF) == 0) s.in.irrigate_minutes = 5 + 5 * (int)((rnd >> 9) % 48);
            if (((rnd >> 20) & 0x7FF) == 0) s.in.tank_max_minutes = 5 + 5 * (int)((rnd >> 9) % 48);
            if ((rnd & 0xFFFFF) == 5) s.in.irrigate_minutes = 5, s.in.tank_max_minutes = 5;
            uint32_t dt = ((seed >> 5) & 0x1F) == 0 ? 200 : 100;
            sim_step(&s, dt);
            total++;
        }
        CHECK(s.viol == 0, "vi pham bat bien trong quet ngau nhien run %d", r);
    }
    printf("  (quet: %ld buoc)\n", total);
    return total;
}

int main(void)
{
    case_irrigate_basic();
    case_irrigate_off();
    case_irrigate_timeout();
    case_tank_basic();
    case_float_noise();
    case_float_unknown_boot();
    case_tank_fault();
    case_overlap();
    case_new_job_not_ready();
    case_lockout();
    case_boot_lockout();
    case_ota_block();
    case_minutes_clamp();
    case_time_wrap();
    long sweep = case_random_sweep();
    if (sweep < 10000) {
        printf("FAIL: quet < 10000 buoc\n");
        g_fail++;
    }
    printf("test_water: %d ca, %ld buoc kiem bat bien, %d loi -> %s\n", g_cases, g_checks, g_fail,
           g_fail ? "FAIL" : "PASS");
    return g_fail ? 1 : 0;
}
