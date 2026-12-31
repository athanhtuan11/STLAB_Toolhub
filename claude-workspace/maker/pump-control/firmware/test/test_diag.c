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
    printf("test_diag: %d loi -> %s\n", g_fail, g_fail ? "FAIL" : "PASS");
    return g_fail ? 1 : 0;
}
