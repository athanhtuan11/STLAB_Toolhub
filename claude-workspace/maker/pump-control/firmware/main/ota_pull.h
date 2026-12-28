// Cap nhat firmware tu xa do KHACH bam nut "Cap nhat" tren app (Tuan 2026-10-25: khong vao duoc tai khoan khach).
// Tuan build o nha -> release.ps1 day .bin + manifest.json len GitHub (repo public) -> ESP32 tai qua HTTPS.
// Ban moi loi (khong len cloud trong 90 s) -> bootloader tu quay ve ban cu (RainMaker + APP_ROLLBACK).
#pragma once

#include <stdbool.h>
#include <stddef.h>

// Ket qua de lop app bao len RainMaker (chu UTF-8 co dau). Goi tu task OTA.
typedef void (*ota_pull_status_cb_t)(const char *latest_text);
// Tra true neu dang co viec (tuoi / bom bon / bom chay) -> khong duoc cai firmware luc nay
typedef bool (*ota_pull_work_cb_t)(void);

void ota_pull_init(ota_pull_status_cb_t cb, ota_pull_work_cb_t work_cb);
// Kiem manifest. verbose = true (khach bam nut) -> bao "Dang kiem tra..."; false (tu dong) -> im lang truoc khi co ket qua.
// Tra false neu bi bo qua (dang kiem / dang tai).
bool ota_pull_check_async(bool verbose);
bool ota_pull_update_async(void);  // kiem + tai + cai + khoi dong lai (neu co ban moi hon)
bool ota_pull_busy(void);          // dang kiem hoac tai
bool ota_pull_installing(void);    // dang tai firmware -> khong cho bat viec moi
const char *ota_pull_current_version(void);
// Sau khi khoi dong: neu vua cap nhat xong (hoac ban moi bi quay lui) -> ghi cau thong bao vao buf, xoa co NVS, tra true.
bool ota_pull_boot_note(char *buf, size_t len);
