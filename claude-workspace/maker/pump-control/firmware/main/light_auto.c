#include "light_auto.h"

#include <stddef.h>

static bool in_window(const light_auto_t *l, int now)
{
    if (l->on_min <= l->off_min) {
        return now >= l->on_min && now < l->off_min;
    }
    return now >= l->on_min || now < l->off_min;  // qua nua dem
}

void light_auto_init(light_auto_t *l, bool enabled, int on_min, int off_min)
{
    l->enabled = enabled;
    l->on_min = on_min;
    l->off_min = off_min;
    l->was_in = -1;
}

light_action_t light_auto_step(light_auto_t *l, bool clock_ok, int now_min)
{
    if (!l->enabled) {
        l->was_in = -1;
        return LIGHT_KEEP;
    }
    if (!clock_ok || now_min < 0 || now_min >= LIGHT_DAY_MIN) {
        return LIGHT_KEEP;  // chua co gio: khong doan
    }
    int prev = l->was_in;
    int in = in_window(l, now_min);
    l->was_in = in;
    if (in && prev != 1) {
        return LIGHT_TURN_ON;
    }
    if (!in && prev == 1) {
        return LIGHT_TURN_OFF;
    }
    return LIGHT_KEEP;
}

static int two_digits(const char **p)
{
    int v = 0, n = 0;
    while (**p >= '0' && **p <= '9') {
        if (++n > 2) {
            return -1;
        }
        v = v * 10 + (*(*p)++ - '0');
    }
    return n ? v : -1;
}

int light_parse_time(const char *s)
{
    if (!s) {
        return -1;
    }
    while (*s == ' ') {
        s++;
    }
    int h = two_digits(&s), m = 0;
    if (h < 0 || h > 23) {
        return -1;
    }
    if (*s == ':' || *s == 'h' || *s == 'H' || *s == '.') {
        bool need = *s == ':' || *s == '.';
        s++;
        if (need || (*s >= '0' && *s <= '9')) {
            m = two_digits(&s);
        }
    }
    while (*s == ' ') {
        s++;
    }
    return (*s || m < 0 || m > 59) ? -1 : h * 60 + m;
}
