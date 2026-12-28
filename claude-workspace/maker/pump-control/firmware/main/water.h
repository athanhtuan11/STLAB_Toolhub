// Logic nuoc THUAN (khong goi ESP-IDF / RainMaker) - test duoc tren may tinh (test/test_water.c).
// 2 viec LOAI TRU NHAU (khong bao gio chay cung luc): tuoi cay (van 2) va bom len bon (van 1, nut tay hoac tu dong theo phao).
// 1 bom chung, 2 van thuong dong. Chuyen viec khi bom dang chay = mo van moi truoc, 2 s sau moi dong van cu.
// Bat bien an toan: bom BAT => co it nhat 1 van dang mo va da mo >= WATER_VALVE_LEAD_MS.
// Thoi gian: ms (uint32, tran so an toan khi tru). Goi water_step moi <= 200 ms.
#pragma once

#include <stdbool.h>
#include <stdint.h>

#define WATER_VALVE_LEAD_MS 2000u    // van mo truoc khi bat bom (VALVE_LEAD_S = 2)
#define WATER_VALVE_LAG_MS 2000u     // tat bom truoc, sau do moi dong van cuoi (VALVE_LAG_S = 2)
#define WATER_PUMP_MIN_OFF_MS 5000u  // chong bat/tat lien tuc (PUMP_MIN_OFF_S = 5)
#define WATER_FLOAT_STABLE_MS 5000u  // phao phai on dinh 5 s moi nhan (FLOAT_STABLE_S = 5)

#define WATER_MIN_MINUTES 1   // Tuan 2026-12-28: bom bon 3 phut -> cho xuong 1
#define WATER_MAX_MINUTES 30   // Tuan 2026-12-28: thang 1..30 cho de nhin (truoc 240)
#define WATER_IRRIGATE_DEFAULT_MIN 15  // Tuan 2026-12-28
#define WATER_TANK_MAX_DEFAULT_MIN 3   // Tuan 2026-12-28

typedef enum {
    WATER_LEVEL_UNKNOWN = 0,  // chua on dinh -> coi nhu DAY (khong bom)
    WATER_LEVEL_DRY,          // can
    WATER_LEVEL_FULL,         // day / dut day
} water_level_t;

typedef enum {
    WATER_ST_IDLE = 0,    // "Nghi"
    WATER_ST_IRRIGATE,    // "Dang tuoi"
    WATER_ST_TANK,        // "Dang bom len bon"
    WATER_ST_SWITCH,      // "Dang chuyen van" (bom chay, 2 van cung mo trong luc doi viec)
    WATER_ST_WAIT_VALVE,  // "Cho van mo" (co viec nhung bom chua bat: cho van / cho het khoa 5 s)
    WATER_ST_FLOAT_FAULT, // "Loi phao - kiem tra"
    WATER_ST_TANK_FULL    // "Bon day" (nghi, che do tu bom bat, phao day)
} water_status_t;

// Su kien (bitmask) tra ve moi buoc
#define WATER_EV_IRRIGATE_DONE 0x01u     // het gio tuoi -> bao "Da tuoi xong", app dat Power = Off
#define WATER_EV_FLOAT_FAULT 0x02u       // bon khong bao day sau X phut -> alert
#define WATER_EV_FLOAT_FAULT_CLEAR 0x04u // loi phao da xoa
#define WATER_EV_IRRIGATE_BLOCKED 0x08u  // lenh tuoi bi tu choi (dang OTA) -> app tra nut tuoi ve Off
#define WATER_EV_TANK_REFUSED_FULL 0x10u // nut bom bon bi tu choi vi bon da day -> app tra nut ve Off + alert
#define WATER_EV_TANK_DONE 0x20u         // dang bom bon thi phao bao day -> app dat nut bom bon Off

typedef struct {
    bool irrigate_req;      // yeu cau tuoi (muc: toggle Power cua app)
    bool tank_req;          // nut tay "Bom nuoc len bon" (app giu nut nay va irrigate_req loai tru nhau)
    bool tank_mode;         // che do tu bom len bon (uu tien thap: chi chay khi phao can va khong tuoi)
    bool float_dry;         // phao tho: true = LOW = can
    bool block_new;         // dang OTA: khong bat dau viec moi
    int irrigate_minutes;   // 1..30 (ngoai khoang -> kep lai)
    int tank_max_minutes;   // 1..30
} water_inputs_t;

typedef struct {
    bool pump;
    bool valve1;  // len bon
    bool valve2;  // tuoi vuon
    uint32_t events;
    water_status_t status;
    water_level_t level;
    bool fault;
    bool irrigating;
    bool tanking;
    int irrigate_left_min;  // phut tuoi con lai (lam tron len), 0 neu khong tuoi
} water_outputs_t;

typedef struct {
    // dau ra hien tai
    bool pump, valve1, valve2;
    uint32_t valve1_open_ms, valve2_open_ms;
    uint32_t pump_off_ms;  // luc bom tat gan nhat (luc khoi dong = luc init)
    // viec
    bool irrig_active, irrig_ignore;
    uint32_t irrig_start_ms;
    bool tank_active, fault;
    bool tank_ignore, prev_tank_req, prev_tank_mode;  // nut bom bon: da bi tu choi/xong -> cho tat roi bat lai
    uint32_t tank_start_ms;
    // phao
    water_level_t level;
    bool cand_valid, cand_dry;
    uint32_t cand_since_ms;
    uint32_t last_step_ms;  // khoang cach 2 buoc > 1 s -> bat dau dem on dinh phao lai (an toan)
} water_t;

// Khoi tao: tat ca TAT, phao chua ro; bom bi khoa them WATER_PUMP_MIN_OFF_MS tu now_ms.
void water_init(water_t *w, uint32_t now_ms);
// Mot buoc dieu khien (goi <= 200 ms/lan). Tra ve muc 3 relay + su kien.
water_outputs_t water_step(water_t *w, uint32_t now_ms, const water_inputs_t *in);
// Khach bam nut "Bom nuoc len bon" (sua yeu cau trong *in). Tuan 2026-12-28:
//  - BAT khi dang tuoi ma bon DAY -> tra false, KHONG doi gi (van tuoi tiep).
//  - BAT -> nut tuoi ve TAT.  TAT khi nut dang BAT -> tat luon che do tu bom (khong thi no tu bat lai ngay).
bool water_press_tank(const water_t *w, water_inputs_t *in, bool on);
