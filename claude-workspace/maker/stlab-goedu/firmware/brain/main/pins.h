// Chan GPIO HUB chung – CHIP: ESP32-DevKitC V4 38 chan, module ESP32-WROOM-32D (ESP32 classic, flash 4 MB, KHONG PSRAM) – Tuan chot 2026-12-16.
// Khop hardware/hub-wiring.yaml (nguon duy nhat; bang tom tat o hardware/WIRING.md muc 3). Doi chip = sua file nay + build.ps1 ($Chip) + sdkconfig.defaults + yaml.
// Tranh: GPIO1/3 (UART0 log + lenh), 6-11 (flash SPI), 12 (strapping dien ap flash – KHONG keo len luc khoi dong, de trong), 34-39 chi vao (khong keo noi).
// Strapping khac dang dung: GPIO0 (nut Chon = nut BOOT tren bo: giu luc cap dien = vao che do nap), GPIO2 (den nut qua NPN, mac dinh thap), GPIO15 (nut Chay keo len: nhan luc khoi dong chi tat log boot).
// Chan trong con lai: GPIO5, GPIO12 (chi dung ngo ra/khong keo len). Doi chan: sua CA hub-wiring.yaml. Bo chan EN nguon tung cong (thay bang PTC tren mach).
#pragma once

// 4 cong A-D (hinh tam giac, sao, tron, vuong). ID = ADC1 (kenh lay qua adc_oneshot_io_to_channel trong adc.c; chan 34-39 chi vao, keo len 10 kΩ NGOAI tren day);
// SIG_A = servo PWM / den WS2812 / nut cham (2 chieu, can keo noi).
#define PORT_COUNT      4

#define PIN_PORT_A_ID   36   // VP, ADC1_CH0
#define PIN_PORT_A_SIG  25
#define PIN_PORT_B_ID   39   // VN, ADC1_CH3
#define PIN_PORT_B_SIG  26
#define PIN_PORT_C_ID   34   // ADC1_CH6
#define PIN_PORT_C_SIG  27
#define PIN_PORT_D_ID   35   // ADC1_CH7
#define PIN_PORT_D_SIG  33

// 2 module L9110S = 4 kenh motor: kenh i -> cong i. IA / IB. Chi co PWM khi ID cong = motor, khac thi 2 chan de LOW.
#define PIN_M1_IA       4
#define PIN_M1_IB       16
#define PIN_M2_IA       17
#define PIN_M2_IB       18
#define PIN_M3_IA       19
#define PIN_M3_IB       21
#define PIN_M4_IA       22
#define PIN_M4_IB       23

#define PIN_MATRIX_DIN  13   // 25 LED WS2812 5x5 qua 74AHCT125 (3,3 -> 5 V)
#define PIN_BTN_RUN     15   // nut Chay: keo len noi, nhan = muc 0. Ranh = chay lai chuong trinh gan nhat, dang chay = Dung
#define PIN_BTN_SEL     0    // nut Chon (trung nut BOOT tren bo): keo len noi, nhan = muc 0 -> su kien `btn sel`
#define PIN_SPEAKER     14   // loa + mach khuech dai: PWM (LEDC)
#define PIN_I2C_SDA     (-1) // gyro I2C: CHUA GAN chan (het chan an toan, GPIO12 cam keo len) – code I2C phai bo qua khi -1; hien chua co driver
#define PIN_I2C_SCL     (-1)
#define PIN_BATT_ADC    32   // ADC1_CH4, chia ap 1/3 (TODO dien tro)
#define PIN_LED_BTN     2    // den nut Chay + Chon qua NPN S8050 (tro 1k), muc cao = sang - TODO dong den nut that

// Gioi han an toan (PROTOCOL muc 7 + spec)
#define MOTOR_DUTY_MAX     60   // TODO theo dien ap dinh muc motor vang/030 (pin 7,4 V): toc do 100 % = duty nay
#define LED_MAX_PCT        25   // do sang den khoi/LED tren bo <= 25 %
#define MATRIX_MAX_PCT     20   // ma tran 25 LED: <= 20 % (gioi han dong 5 V, PROTOCOL/hub-wiring)
