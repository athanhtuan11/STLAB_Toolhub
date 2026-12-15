// Chan GPIO HUB chung (ESP32-S3-DevKitC-1 N16R8) – khop hardware/hub-wiring.yaml (nguon duy nhat; bang tom tat o hardware/WIRING.md muc 2).
// Tranh: GPIO0/3/45/46 (strapping), 19/20 (USB), 26-32 (flash), 33-37 (PSRAM octal), 43/44 (UART0 log), 48 (LED RGB v1.0).
// Doi chan: sua CA hub-wiring.yaml. Bo chan EN nguon tung cong (thay bang PTC tren mach).
#pragma once

// 4 cong A-D (hinh tam giac, sao, tron, vuong). ID = ADC1 (GPIO n = ADC1_CH(n-1)); SIG_A = servo PWM / den WS2812 / nut chạm.
#define PORT_COUNT      4

#define PIN_PORT_A_ID   1
#define PIN_PORT_A_SIG  4
#define PIN_PORT_B_ID   2
#define PIN_PORT_B_SIG  5
#define PIN_PORT_C_ID   6
#define PIN_PORT_C_SIG  15
#define PIN_PORT_D_ID   7
#define PIN_PORT_D_SIG  16

// 2 module L9110S = 4 kenh motor: kenh i -> cong i. IA / IB. Chi co PWM khi ID cong = motor, khac thi 2 chan de LOW.
#define PIN_M1_IA       39
#define PIN_M1_IB       40
#define PIN_M2_IA       41
#define PIN_M2_IB       42
#define PIN_M3_IA       17
#define PIN_M3_IB       18
#define PIN_M4_IA       21
#define PIN_M4_IB       47

#define PIN_MATRIX_DIN  13   // 25 LED WS2812 5x5 qua 74AHCT125 (3,3 -> 5 V)
#define PIN_BTN_RUN     14   // nut Chay: keo len noi, nhan = muc 0. Ranh = chay lai chuong trinh gan nhat, dang chay = Dung
#define PIN_BTN_SEL     12   // nut Chon: keo len noi, nhan = muc 0 -> su kien `btn sel`
#define PIN_SPEAKER     11   // loa + mach khuech dai: PWM (LEDC)
#define PIN_I2C_SDA     8    // gyro I2C: chi khai bao, chua co driver (TODO chon cam bien)
#define PIN_I2C_SCL     9
#define PIN_BATT_ADC    10   // ADC1_CH9, chia ap 1/3 (TODO dien tro)
#define PIN_LED_BTN     38   // den nut Chay + Chon qua NPN S8050 (tro 1k), muc cao = sang - TODO dong den nut that

// Gioi han an toan (PROTOCOL muc 7 + spec)
#define MOTOR_DUTY_MAX     60   // TODO theo dien ap dinh muc motor vang/030 (pin 7,4 V): toc do 100 % = duty nay
#define LED_MAX_PCT        25   // do sang den khoi/LED tren bo <= 25 %
#define MATRIX_MAX_PCT     20   // ma tran 25 LED: <= 20 % (gioi han dong 5 V, PROTOCOL/hub-wiring)
