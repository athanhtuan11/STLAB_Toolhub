// Nhan dang khoi o cong qua dien tro ID (form-spec 3.0, keo len 10 kOhm -> 3V3 trong hub). Thuan C, header-only (host test).
// Muc mV chuan tung loai (DE XUAT, TODO do tren mach that): servo 1 kOhm ~ 300 · button 2,2 kOhm ~ 595 · light 4,7 kOhm ~ 1055
// · motor 10 kOhm ~ 1650 · ho ~ 3300. Nguong = trung diem 2 muc ke nhau.
#pragma once

#include "prog.h"

#define MV_SERVO        300
#define MV_BUTTON       595
#define MV_LIGHT        1055
#define MV_MOTOR        1650
#define MV_NONE         3300
#define TH_SERVO_BUTTON ((MV_SERVO + MV_BUTTON) / 2)
#define TH_BUTTON_LIGHT ((MV_BUTTON + MV_LIGHT) / 2)
#define TH_LIGHT_MOTOR  ((MV_LIGHT + MV_MOTOR) / 2)
#define TH_MOTOR_NONE   ((MV_MOTOR + MV_NONE) / 2)

static inline prog_dev_t portid_classify_mv(int mv)
{
    if (mv < 0) {
        return PROG_DEV_NONE;
    }
    if (mv < TH_SERVO_BUTTON) {
        return PROG_DEV_SERVO;
    }
    if (mv < TH_BUTTON_LIGHT) {
        return PROG_DEV_BUTTON;
    }
    if (mv < TH_LIGHT_MOTOR) {
        return PROG_DEV_LIGHT;
    }
    if (mv < TH_MOTOR_NONE) {
        return PROG_DEV_MOTOR;
    }
    return PROG_DEV_NONE;
}
