// Chan doan tu xa: nhat ky song sot qua reset (RTC RAM), ly do khoi dong lai, ho so loi panic (task + backtrace).
// Chi GHI / DOC, khong dieu khien relay. Hien tren app o thiet bi "Nhật ký" (app_main.c). Giai ma: decode.ps1.
#pragma once

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

// Goi ngay sau relays_init (truoc NVS / Wi-Fi).
void diag_init(void);
// Goi sau nvs_flash_init: dem tong so lan khoi dong + so lan mat nguon.
void diag_count_boot_nvs(void);
// Ghi 1 dong ASCII ngan, tu them "lan-khoi-dong|gio". Goi tu task bat ky (khong goi tu ISR).
void diag_event(const char *fmt, ...) __attribute__((format(printf, 1, 2)));
uint32_t diag_seq(void);  // tang moi khi co dong moi
void diag_boot_text(char *buf, size_t len);    // UTF-8 co dau
void diag_panic_text(char *buf, size_t len);
void diag_log_text(char *buf, size_t len);
// Chup nhat ky roi lay tung dong de doc (0 = moi nhat); het dong -> "–". Chi goi tu 1 task (work queue).
void diag_rows_begin(void);
void diag_row_text(int idx, char *buf, size_t len);
void diag_health_text(char *buf, size_t len);
