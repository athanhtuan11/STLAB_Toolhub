// Logic cua cuon THUAN (khong goi ESP-IDF) - test tren may tinh: test/test_door.c.
// ESP32 dong vai BO NUT THU HAI: chi "nhan nut" LEN / DUNG / XUONG bang 3 relay, khong biet cua dang o dau.
// Moi lenh MO / DONG deu nhan DUNG truoc (nut tuong co the vua cho cua chay nguoc chieu), nghi, roi moi nhan chieu moi.
#pragma once

#include <stdbool.h>
#include <stdint.h>

#define DOOR_PULSE_MS      800   // do dai 1 lan "nhan nut" - TODO thu tren motor that
#define DOOR_GAP_UP_MS     1000  // DUNG -> LEN: cho motor dung han
#define DOOR_GAP_DOWN_MS   3000  // DUNG -> XUONG: them thoi gian bam Dung neu lo tay (cua dong co the kep nguoi)

typedef enum { DOOR_CMD_STOP, DOOR_CMD_UP, DOOR_CMD_DOWN } door_cmd_t;
typedef enum { DOOR_IDLE, DOOR_STOPPING, DOOR_GAP, DOOR_MOVING } door_phase_t;

typedef struct {
    door_phase_t phase;
    door_cmd_t target;
    uint32_t t0;
} door_t;

typedef struct {
    bool up, stop, down;  // relay dong = true
} door_out_t;

void door_init(door_t *d);
// Tra true neu nhan lenh; false = lenh MO / DONG trung voi chuoi dang chay (bo qua). DUNG luon duoc nhan.
bool door_cmd(door_t *d, uint32_t now_ms, door_cmd_t cmd);
door_out_t door_step(door_t *d, uint32_t now_ms);
bool door_busy(const door_t *d);
