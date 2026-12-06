// Chan GPIO bo nao ESP32-S3-DevKitC-1 N16R8 – khop hardware/brain-wiring.yaml va spec-fw-brain-v01.md (test_static_fw.py so khop).
// Tranh: GPIO0/3/45/46 (strapping), 19/20 (USB), 26-32 (flash), 33-37 (PSRAM octal), 43/44 (UART0 log).
// Doi chan: sua CA brain-wiring.yaml + spec.
#pragma once

// So cong dang dung (A, B; C, D du phong – dat 4 de bat them). Toi da 4.
#define PORT_COUNT      2

// Cong A: ID (ADC1_CH0) / SIG_A / EN nguon 5 V cong
#define PIN_PORT_A_ID   1
#define PIN_PORT_A_SIG  4
#define PIN_PORT_A_EN   11
// Cong B
#define PIN_PORT_B_ID   2
#define PIN_PORT_B_SIG  5
#define PIN_PORT_B_EN   12
// Cong C (du phong)
#define PIN_PORT_C_ID   8
#define PIN_PORT_C_SIG  6
#define PIN_PORT_C_EN   13
// Cong D (du phong)
#define PIN_PORT_D_ID   9
#define PIN_PORT_D_SIG  7
#define PIN_PORT_D_EN   21

// L9110S kenh 1 (motor cong A) va kenh 2 (motor cong B): IA / IB
#define PIN_M1_IA       39
#define PIN_M1_IB       40
#define PIN_M2_IA       41
#define PIN_M2_IB       42

#define PIN_BATT_ADC    10   // ADC1_CH9, chia ap 1/3 (TODO dien tro)
#define PIN_BTN_STOP    14   // keo len noi, nhan = muc 0
#define PIN_LED_RGB     38   // WS2812 tren bo. TODO: DevKitC-1 v1.0 la GPIO48

// Gioi han an toan (PROTOCOL muc 7 + spec)
#define MOTOR_DUTY_MAX     60   // TODO theo dien ap dinh muc motor vang/030 (pin 7,4 V)
#define LED_MAX_PCT        25   // do sang den/LED <= 25 %
