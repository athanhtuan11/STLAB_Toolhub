// Den tu bat / tat theo gio - logic thuan C, khong phu thuoc ESP-IDF (test tren may tinh: test/test_light.c).
#pragma once
#include <stdbool.h>

#define LIGHT_ON_DEFAULT_MIN (18 * 60)   // 18:00
#define LIGHT_OFF_DEFAULT_MIN (22 * 60)  // 22:00
#define LIGHT_DAY_MIN (24 * 60)

typedef enum { LIGHT_KEEP = 0, LIGHT_TURN_ON, LIGHT_TURN_OFF } light_action_t;

typedef struct {
    bool enabled;
    int on_min;   // phut trong ngay 0..1439
    int off_min;  // nho hon on_min = qua nua dem; bang on_min = khong bao gio bat
    int was_in;   // -1 chua biet, 0 ngoai gio, 1 trong gio
} light_auto_t;

void light_auto_init(light_auto_t *l, bool enabled, int on_min, int off_min);

// Goi dinh ky. Chi ra lenh khi BUOC QUA gio bat / gio tat -> khach bam tay giua chung thi giu toi moc ke tiep.
// Vua khoi dong / vua bat che do ma dang trong gio -> TURN_ON; dang ngoai gio -> giu nguyen.
light_action_t light_auto_step(light_auto_t *l, bool clock_ok, int now_min);

// "18:30", "18h30", "18h", "18", "6:05" -> phut trong ngay; sai -> -1
int light_parse_time(const char *s);
