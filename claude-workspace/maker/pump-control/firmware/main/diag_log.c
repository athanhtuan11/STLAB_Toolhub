#include "diag_log.h"

#include <stdio.h>
#include <string.h>

static uint32_t hash(const void *data, size_t n, uint32_t h)
{
    const uint8_t *p = data;
    while (n--) {
        h = (h ^ *p++) * 16777619u;  // FNV-1a
    }
    return h;
}

static uint32_t line_sum(const diag_line_t *l)
{
    return hash(l->text, sizeof(l->text), 2166136261u ^ l->seq);
}

static uint32_t panic_sum(const diag_panic_t *p)
{
    return hash((const uint8_t *)p + sizeof(p->sum), sizeof(*p) - sizeof(p->sum), 2166136261u);
}

static void copy_clean(char *dst, const char *src, size_t len)
{
    size_t i = 0;
    for (; i + 1 < len && src[i]; i++) {
        char c = src[i];
        dst[i] = (c < 0x20 || c > 0x7e || c == '"' || c == '\\') ? '_' : c;
    }
    memset(dst + i, 0, len - i);
}

bool diag_log_boot(diag_mem_t *m)
{
    bool ok = m->magic == DIAG_MAGIC && m->boots == ~m->boots_inv && m->next_seq == ~m->next_seq_inv;
    if (!ok) {
        memset(m, 0, sizeof(*m));
        m->magic = DIAG_MAGIC;
        m->next_seq = 1;
        m->next_seq_inv = ~1u;
    }
    m->boots++;
    m->boots_inv = ~m->boots;
    return ok;
}

void diag_log_add(diag_mem_t *m, const char *text)
{
    uint32_t s = m->next_seq ? m->next_seq : 1;
    diag_line_t *l = &m->line[s % DIAG_LINES];
    copy_clean(l->text, text, sizeof(l->text));
    l->seq = s;
    l->sum = line_sum(l);
    m->next_seq = s + 1;
    m->next_seq_inv = ~m->next_seq;
}

int diag_log_render(const diag_mem_t *m, char *buf, size_t len)
{
    static const char SEP[] = " | ";
    const diag_line_t *pick[DIAG_LINES];
    int n = 0;
    size_t used = 1;  // '\0'
    if (len == 0) {
        return 0;
    }
    buf[0] = 0;
    for (uint32_t back = 1; back <= DIAG_LINES && back < m->next_seq; back++) {
        uint32_t s = m->next_seq - back;
        const diag_line_t *l = &m->line[s % DIAG_LINES];
        if (l->seq != s || l->sum != line_sum(l)) {
            continue;  // dong hong
        }
        size_t need = strlen(l->text) + (n ? sizeof(SEP) - 1 : 0);
        if (used + need > len) {
            break;
        }
        used += need;
        pick[n++] = l;
    }
    char *p = buf;
    for (int i = n - 1; i >= 0; i--) {
        p += snprintf(p, len - (size_t)(p - buf), "%s%s", pick[i]->text, i ? SEP : "");
    }
    return n;
}

bool diag_log_get(const diag_mem_t *m, int idx, char *buf, size_t len)
{
    for (uint32_t back = 1; back <= DIAG_LINES && back < m->next_seq; back++) {
        uint32_t s = m->next_seq - back;
        const diag_line_t *l = &m->line[s % DIAG_LINES];
        if (l->seq == s && l->sum == line_sum(l) && idx-- == 0) {
            snprintf(buf, len, "%s", l->text);
            return true;
        }
    }
    return false;
}

static const char *onoff(int v)
{
    return v ? "BẬT" : "TẮT";
}

// Nguon lenh cua RainMaker (esp_rmaker_device_cb_src_to_str)
static const char *src_text(const char *s)
{
    static const char *const T[][2] = {{"Cloud", "app qua Internet"}, {"Local", "app cùng Wi-Fi"}, {"Schedule", "lịch hẹn"},
                                       {"Scene", "ngữ cảnh"}, {"Automation", "tự động hóa"}, {"Init", "khởi động"}};
    for (size_t i = 0; i < sizeof(T) / sizeof(T[0]); i++) {
        if (strncmp(s, T[i][0], strlen(T[i][0])) == 0) {
            return T[i][1];
        }
    }
    return s;
}

static void pretty_msg(const char *s, char *buf, size_t len)
{
    static const struct {
        const char *raw, *text;
    } SAME[] = {{"phao CAN", "Bồn CẠN (phao)"},
                {"phao DAY", "Bồn ĐẦY (phao)"},
                {"phao ?", "Phao: chưa rõ mức"},
                {"co Wi-Fi", "Có Wi-Fi"},
                {"Wi-Fi nhanh", "Wi-Fi chế độ phản hồi nhanh"},
                {"co MQTT", "Đã nối máy chủ app"},
                {"mat MQTT", "MẤT kết nối máy chủ app"},
                {"DEN=1 theo gio", "Đèn BẬT (theo giờ)"},
                {"DEN=0 theo gio", "Đèn TẮT (theo giờ)"},
                {"khoi dong lai theo lenh app", "Khởi động lại theo lệnh app"}};
    for (size_t i = 0; i < sizeof(SAME) / sizeof(SAME[0]); i++) {
        if (strcmp(s, SAME[i].raw) == 0) {
            snprintf(buf, len, "%s", SAME[i].text);
            return;
        }
    }
    static const struct {
        const char *key, *text;
    } CMD[] = {{"lenh TUOI=", "Lệnh: Tưới cây"},
               {"lenh BOMBON=", "Lệnh: Bơm lên bồn"},
               {"TU BOM=", "Tự bơm lên bồn"},
               {"DEN TU DONG=", "Đèn tự bật theo giờ"},
               {"DEN=", "Đèn"}};
    for (size_t i = 0; i < sizeof(CMD) / sizeof(CMD[0]); i++) {
        size_t n = strlen(CMD[i].key);
        if (strncmp(s, CMD[i].key, n) == 0 && (s[n] == '0' || s[n] == '1') && strncmp(s + n + 1, " tu ", 4) == 0) {
            snprintf(buf, len, "%s %s (%s)", CMD[i].text, onoff(s[n] == '1'), src_text(s + n + 5));
            return;
        }
    }
    int a, b, c, d, e;
    unsigned u;
    char w[8];
    if (sscanf(s, "BOM=%d VBON=%d VTUOI=%d", &a, &b, &c) == 3) {
        snprintf(buf, len, "Bơm %s, %s", a ? "CHẠY" : "TẮT",
                 b && c ? "mở cả 2 van" : b ? "mở van bồn" : c ? "mở van tưới" : "đóng 2 van");
    } else if (sscanf(s, "mat Wi-Fi ly do %d, %d dBm", &a, &b) == 2) {
        snprintf(buf, len, "MẤT Wi-Fi (mã %d, sóng %d dBm)", a, b);
    } else if (sscanf(s, "GIO DEN %7s %d:%d", w, &a, &b) == 3) {
        snprintf(buf, len, "Đặt giờ %s đèn %02d:%02d", strcmp(w, "bat") == 0 ? "bật" : "tắt", a, b);
    } else if (sscanf(s, "LOI PHAO: qua %d phut", &a) == 1) {
        snprintf(buf, len, "LỖI PHAO: bơm quá %d phút chưa đầy", a);
    } else if (sscanf(s, "DO r%d m%d/%d g%d c%d", &a, &b, &c, &d, &e) == 5) {
        if (e < 0) {
            snprintf(buf, len, "Đo: sóng %d dBm, router mất %d/%d, máy chủ KHÔNG phản hồi", a, b, c);
        } else {
            snprintf(buf, len, "Đo: sóng %d dBm, router %d ms (mất %d/%d), máy chủ %d ms", a, d, b, c, e);
        }
    } else if (sscanf(s, "TICK TRE %u ms", &u) == 1) {
        snprintf(buf, len, "Chương trình bị chậm %u ms", u);
    } else if (strncmp(s, "BOOT ", 5) == 0) {
        const char *r = strchr(s, ':');
        static const struct {
            const char *raw, *text;
        } WHY[] = {{"MAT NGUON", "có điện lại"}, {"chan EN", "bấm nút EN"}, {"phan mem", "theo lệnh / cập nhật"},
                   {"LOI PHAN MEM", "LỖI PHẦN MỀM"}, {"TREO", "BỊ TREO"}, {"SUT AP", "SỤT ÁP NGUỒN"}};
        const char *why = r ? r + 1 : "";
        while (*why == ' ') {
            why++;
        }
        for (size_t i = 0; i < sizeof(WHY) / sizeof(WHY[0]); i++) {
            if (strncmp(why, WHY[i].raw, strlen(WHY[i].raw)) == 0) {
                why = WHY[i].text;
                break;
            }
        }
        snprintf(buf, len, "KHỞI ĐỘNG %.*s: %s", r ? (int)(r - s - 5) : 0, s + 5, why);
    } else {
        snprintf(buf, len, "%s", s);  // dong chua biet: giu nguyen
    }
}

void diag_line_pretty(const char *raw, uint32_t boot_now, diag_when_fn when, char *buf, size_t len)
{
    unsigned boot = 0, up = 0;
    int pos = 0;
    char t[40], msg[128];
    const char *s = strchr(raw, '|');
    if (!s || sscanf(raw, "%u|", &boot) != 1) {
        snprintf(buf, len, "%s", raw);
        return;
    }
    s++;
    if (sscanf(s, "+%us %n", &up, &pos) == 1 && pos > 0) {
        if (boot == boot_now && when) {
            when(up, t, sizeof(t));
        } else {
            snprintf(t, sizeof(t), "lần %u, sau %u giây", boot, up);
        }
        s += pos;
    } else {
        // "dd/mm/yyyy HH:MM:SS " hoac "HH:MM:SS " (ban 1.6.1 tro ve truoc)
        const char *e = strchr(s, ' ');
        if (e && e - s == 10 && s[2] == '/') {
            e = strchr(e + 1, ' ');
        }
        if (!e) {
            snprintf(buf, len, "%s", raw);
            return;
        }
        snprintf(t, sizeof(t), "%.*s", (int)(e - s), s);
        s = e + 1;
    }
    pretty_msg(s, msg, sizeof(msg));
    snprintf(buf, len, "%s – %s", t, msg);
}

void diag_panic_seal(diag_panic_t *p)
{
    p->sum = panic_sum(p);
}

bool diag_panic_valid(const diag_panic_t *p)
{
    return p->boot != 0 && p->bt_n <= DIAG_BT_MAX && p->sum == panic_sum(p);
}

void diag_panic_render(const diag_mem_t *m, char *buf, size_t len)
{
    const diag_panic_t *p = &m->panic;
    if (!diag_panic_valid(p)) {
        snprintf(buf, len, "Chưa có");
        return;
    }
    char ver[sizeof(p->version)], task[sizeof(p->task)], reason[sizeof(p->reason)];
    copy_clean(ver, p->version, sizeof(ver));
    copy_clean(task, p->task, sizeof(task));
    copy_clean(reason, p->reason, sizeof(reason));
    int n = snprintf(buf, len, "lan %u ban %s task %s: %s bt", (unsigned)p->boot, ver, task, reason);
    for (uint32_t i = 0; i < p->bt_n && n > 0 && (size_t)n + 12 < len; i++) {
        n += snprintf(buf + n, len - (size_t)n, " 0x%08x", (unsigned)p->bt[i]);
    }
}
