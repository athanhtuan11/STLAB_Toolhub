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
