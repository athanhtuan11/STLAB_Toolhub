// Test nhat ky chan doan: goi THAT main/diag_log.c. Chay: run_tests.ps1
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "../main/diag_log.h"

static int g_fail;
#define CHECK(c)                                              \
    do {                                                      \
        if (!(c)) {                                           \
            printf("  FAIL %s:%d: %s\n", __FILE__, __LINE__, #c); \
            g_fail++;                                         \
        }                                                     \
    } while (0)

static diag_mem_t m;

static void fake_when(uint32_t up, char *b, size_t n)
{
    snprintf(b, n, "01/01/2027 08:00:%02u", (unsigned)up);
}

static void pretty(const char *raw, bool clock, const char *want)
{
    char b[160];
    diag_line_pretty(raw, 3, clock ? fake_when : NULL, b, sizeof(b));
    if (strcmp(b, want) != 0) {
        printf("  FAIL \"%s\" -> \"%s\", can \"%s\"\n", raw, b, want);
        g_fail++;
    }
    for (size_t n = 1; n < sizeof(b); n++) {  // bo dem ngan: khong tran
        memset(b, 0x7f, sizeof(b));
        diag_line_pretty(raw, 3, clock ? fake_when : NULL, b, n);
        CHECK(memchr(b, 0, n) && b[n] == 0x7f);
    }
}

int main(void)
{
    char buf[1200];
    // 1) RTC RAM rac sau khi cap nguon -> xoa trang, khong hien rac
    memset(&m, 0xA5, sizeof(m));
    CHECK(!diag_log_boot(&m));
    CHECK(m.boots == 1 && diag_log_render(&m, buf, sizeof(buf)) == 0 && buf[0] == 0);
    diag_panic_render(&m, buf, sizeof(buf));
    CHECK(strcmp(buf, "Chưa có") == 0);
    // 2) Reset (RTC giu nguyen) -> nhat ky + dem con
    diag_log_add(&m, "1|+6s BOM=1");
    CHECK(diag_log_boot(&m) && m.boots == 2);
    diag_log_add(&m, "2|+0s BOOT");
    CHECK(diag_log_render(&m, buf, sizeof(buf)) == 2 && strcmp(buf, "1|+6s BOM=1 | 2|+0s BOOT") == 0);
    // 3) Dong hong (sut ap lat bit) -> bo dong do, giu dong khac
    m.line[1].text[3] ^= 0x10;
    CHECK(diag_log_render(&m, buf, sizeof(buf)) == 1 && strcmp(buf, "2|+0s BOOT") == 0);
    // 4) Ky tu lam vo JSON bi thay
    diag_log_add(&m, "a\"b\\c\nd\xE1");
    diag_log_render(&m, buf, sizeof(buf));
    CHECK(strstr(buf, "a_b_c_d_") && !strpbrk(buf, "\"\\\n"));
    // 5) Quay vong + dong dai: giu dong moi nhat, dung thu tu, khong tran
    char s[200];
    for (int i = 0; i < 1000; i++) {
        snprintf(s, sizeof(s), "n%d %0100d", i, 0);
        diag_log_add(&m, s);
    }
    for (size_t len = 1; len <= sizeof(buf); len++) {
        memset(buf, 0x7f, sizeof(buf));
        int n = diag_log_render(&m, buf, len);
        CHECK(memchr(buf, 0, len) != NULL && (len == sizeof(buf) || buf[len] == 0x7f));
        if (n > 0) {
            snprintf(s, sizeof(s), "n%d ", 1000 - n);
            CHECK(strncmp(buf, s, strlen(s)) == 0 && strstr(buf, "n999 "));
        }
    }
    CHECK(diag_log_render(&m, buf, sizeof(buf)) >= 15);
    // 6) Ho so loi
    m.panic.boot = 7;
    strcpy(m.panic.version, "1.5.2");
    strcpy(m.panic.task, "esp_timer");
    strcpy(m.panic.reason, "Load\"Prohibited");
    m.panic.bt_n = 2;
    m.panic.bt[0] = 0x400da1e4;
    m.panic.bt[1] = 0x400dca30;
    diag_panic_seal(&m.panic);
    diag_panic_render(&m, buf, sizeof(buf));
    CHECK(strcmp(buf, "lan 7 ban 1.5.2 task esp_timer: Load_Prohibited bt 0x400da1e4 0x400dca30") == 0);
    m.panic.bt[1]++;
    CHECK(!diag_panic_valid(&m.panic));
    // 7) Dong de doc cho khach
#define D "3|01/01/2027 11:43:05 "
#define P "01/01/2027 11:43:05 – "
    pretty(D "BOM=1 VBON=0 VTUOI=1", true, P "Bơm CHẠY, mở van tưới");
    pretty(D "BOM=0 VBON=1 VTUOI=0", true, P "Bơm TẮT, mở van bồn");
    pretty(D "BOM=1 VBON=1 VTUOI=1", true, P "Bơm CHẠY, mở cả 2 van");
    pretty(D "BOM=0 VBON=0 VTUOI=0", true, P "Bơm TẮT, đóng 2 van");
    pretty(D "lenh TUOI=1 tu Cloud", true, P "Lệnh: Tưới cây BẬT (app qua Internet)");
    pretty(D "lenh BOMBON=0 tu Local", true, P "Lệnh: Bơm lên bồn TẮT (app cùng Wi-Fi)");
    pretty(D "TU BOM=1 tu Cloud", true, P "Tự bơm lên bồn BẬT (app qua Internet)");
    pretty(D "DEN=1 tu Schedule", true, P "Đèn BẬT (lịch hẹn)");
    pretty(D "DEN=0 theo gio", true, P "Đèn TẮT (theo giờ)");
    pretty(D "DEN TU DONG=1 tu Local", true, P "Đèn tự bật theo giờ BẬT (app cùng Wi-Fi)");
    pretty(D "GIO DEN bat 18:05", true, P "Đặt giờ bật đèn 18:05");
    pretty(D "GIO DEN tat 05:30", true, P "Đặt giờ tắt đèn 05:30");
    pretty(D "phao CAN", true, P "Bồn CẠN (phao)");
    pretty(D "LOI PHAO: qua 3 phut", true, P "LỖI PHAO: bơm quá 3 phút chưa đầy");
    pretty(D "mat Wi-Fi ly do 201, -70 dBm", true, P "MẤT Wi-Fi (mã 201, sóng -70 dBm)");
    pretty(D "TICK TRE 1500 ms", true, P "Chương trình bị chậm 1500 ms");
    pretty(D "BOOT 1.6.2: LOI PHAN MEM (panic)", true, P "KHỞI ĐỘNG 1.6.2: LỖI PHẦN MỀM");
    pretty(D "BOOT 1.6.2: SUT AP NGUON (brownout)", true, P "KHỞI ĐỘNG 1.6.2: SỤT ÁP NGUỒN");
    pretty(D "DO r-61 m0/10 g5 c180", true, P "Đo: sóng -61 dBm, router 5 ms (mất 0/10), máy chủ 180 ms");
    pretty(D "DO r-61 m10/10 g0 c-1", true, P "Đo: sóng -61 dBm, router mất 10/10, máy chủ KHÔNG phản hồi");
    pretty(D "gi do la", true, P "gi do la");
    pretty("3|+6s BOOT 1.6.2: MAT NGUON / cap dien lai", true, "01/01/2027 08:00:06 – KHỞI ĐỘNG 1.6.2: có điện lại");
    pretty("3|+6s co Wi-Fi", false, "lần 3, sau 6 giây – Có Wi-Fi");
    pretty("2|+6s co Wi-Fi", true, "lần 2, sau 6 giây – Có Wi-Fi");  // lan truoc: khong suy gio
    pretty("3|11:43:05 co MQTT", true, "11:43:05 – Đã nối máy chủ app");  // dong cua ban cu
    pretty("rac", true, "rac");
    // 8) Lay tung dong: 0 = moi nhat, bo dong hong, het thi false
    memset(&m, 0, sizeof(m));
    diag_log_boot(&m);
    CHECK(!diag_log_get(&m, 0, buf, sizeof(buf)));
    diag_log_add(&m, "a");
    diag_log_add(&m, "b");
    diag_log_add(&m, "c");
    m.line[2].text[0] ^= 1;
    CHECK(diag_log_get(&m, 0, buf, sizeof(buf)) && strcmp(buf, "c") == 0);
    CHECK(diag_log_get(&m, 1, buf, sizeof(buf)) && strcmp(buf, "a") == 0);
    CHECK(!diag_log_get(&m, 2, buf, sizeof(buf)));
    printf("test_diag: %d loi -> %s\n", g_fail, g_fail ? "FAIL" : "PASS");
    return g_fail ? 1 : 0;
}
