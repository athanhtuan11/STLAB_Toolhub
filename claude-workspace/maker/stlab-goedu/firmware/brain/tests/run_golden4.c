// Chay thu tren may tinh: run_golden4 <file.json>. File = {"doc": <tai lieu>, "ports": {"A":"motor",...}}.
// In 1 dong JSON cung dang golden-v4.json:
//   {"ok":true,"norm":{"v":4,"prog":[...],"on":[...]},"expand":[[id,"op",ms],...]|null,"mismatch":[ids]} | {"ok":false,"err":"..."}
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "prog4.h"

static char *read_file(const char *path)
{
    FILE *f = fopen(path, "rb");
    if (f == NULL) {
        return NULL;
    }
    fseek(f, 0, SEEK_END);
    long n = ftell(f);
    fseek(f, 0, SEEK_SET);
    char *buf = (char *)malloc((size_t)n + 1);
    size_t got = fread(buf, 1, (size_t)n, f);
    buf[got] = '\0';
    fclose(f);
    return buf;
}

static void print_secs(int ms)
{
    if (ms % 1000 == 0) {
        printf("%d", ms / 1000);
    } else {
        printf("%g", ms / 1000.0);
    }
}

static void print_list(const prog4_t *p, const uint8_t *list, int n);

static void print_node(const prog4_t *p, const p4_node_t *n)
{
    printf("{\"id\":%d,\"op\":\"%s\"", n->id, prog4_op_name(n->op));
    switch (n->op) {
    case P4_MOTOR_ON:
        printf(",\"port\":\"%c\",\"dir\":%d,\"speed\":%d,\"secs\":", n->port, n->dir, n->speed);
        print_secs(n->ms);
        break;
    case P4_MOTOR_OFF:
    case P4_WAIT_TOUCH:
        printf(",\"port\":\"%c\"", n->port);
        break;
    case P4_DRIVE:
        printf(",\"dir\":\"%s\",\"secs\":", prog4_drive_name(n->dir));
        print_secs(n->ms);
        printf(",\"speed\":%d", n->speed);
        break;
    case P4_SERVO:
        printf(",\"port\":\"%c\",\"angle\":%d", n->port, n->angle);
        break;
    case P4_LIGHT:
        printf(",\"port\":\"%c\",\"color\":%d", n->port, n->color);
        break;
    case P4_MATRIX:
        printf(",\"img\":\"%s\",\"color\":%d", n->img, n->color);
        break;
    case P4_SOUND:
        printf(",\"note\":%d,\"secs\":", n->note);
        print_secs(n->ms);
        break;
    case P4_WAIT:
        printf(",\"secs\":");
        print_secs(n->ms);
        break;
    case P4_WAIT_BTN:
        printf(",\"btn\":\"sel\"");
        break;
    case P4_REPEAT:
        printf(",\"n\":%d,\"body\":", n->n);
        print_list(p, n->kids, n->nkids);
        break;
    case P4_WHEN_BTN:
        printf(",\"btn\":\"sel\",\"body\":");
        print_list(p, n->kids, n->nkids);
        break;
    case P4_WHEN_TOUCH:
        printf(",\"port\":\"%c\",\"body\":", n->port);
        print_list(p, n->kids, n->nkids);
        break;
    default:
        break;
    }
    printf("}");
}

static void print_list(const prog4_t *p, const uint8_t *list, int n)
{
    printf("[");
    for (int i = 0; i < n; i++) {
        printf("%s", i > 0 ? "," : "");
        print_node(p, &p->nodes[list[i]]);
    }
    printf("]");
}

int main(int argc, char **argv)
{
    if (argc < 2) {
        fprintf(stderr, "dung: run_golden4 <file.json>\n");
        return 2;
    }
    char *text = read_file(argv[1]);
    if (text == NULL) {
        return 2;
    }
    cJSON *wrap = cJSON_Parse(text);
    const cJSON *doc = cJSON_GetObjectItemCaseSensitive(wrap, "doc");
    const cJSON *ports = cJSON_GetObjectItemCaseSensitive(wrap, "ports");
    static prog4_t p;
    const char *err = NULL;
    if (prog4_parse(doc, &p, &err) < 0) {
        printf("{\"ok\":false,\"err\":\"%s\"}\n", err != NULL ? err : "bad_json");
    } else {
        printf("{\"ok\":true,\"norm\":{\"v\":4,\"prog\":");
        print_list(&p, p.main, p.n_main);
        printf(",\"on\":");
        print_list(&p, p.ev, p.n_ev);
        printf("},\"expand\":");
        static int ids[4096];
        static p4_op_t ops[4096];
        static int ms[4096];
        int n = prog4_expand(&p, ids, ops, ms, 4096);
        if (n < 0) {
            printf("null");
        } else {
            printf("[");
            for (int i = 0; i < n; i++) {
                printf("%s[%d,\"%s\",%d]", i > 0 ? "," : "", ids[i], prog4_op_name(ops[i]), ms[i]);
            }
            printf("]");
        }
        prog_dev_t devs[PROG_PORT_COUNT];
        const char *names[PROG_PORT_COUNT] = {"A", "B", "C", "D"};
        for (int i = 0; i < PROG_PORT_COUNT; i++) {
            const cJSON *d = cJSON_IsObject(ports) ? cJSON_GetObjectItemCaseSensitive(ports, names[i]) : NULL;
            devs[i] = cJSON_IsString(d) ? prog_dev_from_name(d->valuestring) : PROG_DEV_NONE;
        }
        int mm[64];
        int k = prog4_mismatch(&p, devs, mm, 64);
        printf(",\"mismatch\":[");
        for (int i = 0; i < k; i++) {
            printf("%s%d", i > 0 ? "," : "", mm[i]);
        }
        printf("]}\n");
    }
    cJSON_Delete(wrap);
    free(text);
    return 0;
}
