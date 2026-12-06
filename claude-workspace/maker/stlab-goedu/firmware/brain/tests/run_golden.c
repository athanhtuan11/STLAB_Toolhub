// Chay thu tren may tinh: run_golden <2|3|run> <file.json>. File = {"doc": <tai lieu>, "ports": {"A":"servo",...}}.
// In dung 1 dong JSON (cung dang golden-v2.json / golden-v3.json):
//   v2: {"ok":true,"steps":[[id,"op","port",arg],...],"ms":[...],"mismatch":[ids]} | {"ok":false,"code":"..."}
//   v3: {"ok":true,"main":[...],"on":{"C":[...]},"ms":{"main":[...],"on":{"C":[...]}},"armed":bool,"mismatch":[ids]}
// Che do `run` = bo nhan chon theo "v" (prog_parse_run): in dang v3 neu v = 3, nguoc lai dang v2.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "prog.h"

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
    if (buf == NULL) {
        fclose(f);
        return NULL;
    }
    size_t got = fread(buf, 1, (size_t)n, f);
    buf[got] = '\0';
    fclose(f);
    return buf;
}

static void print_steps(const prog_step_t *st, int n)
{
    printf("[");
    for (int i = 0; i < n; i++) {
        printf("%s[%d,\"%s\",\"%c\",%d]", i > 0 ? "," : "", st[i].id, prog_op_name(st[i].op), st[i].port != 0 ? st[i].port : ' ',
               st[i].arg);
    }
    printf("]");
}

static void print_ms(const prog_step_t *st, int n)
{
    printf("[");
    for (int i = 0; i < n; i++) {
        printf("%s%d", i > 0 ? "," : "", prog_duration_ms(&st[i]));
    }
    printf("]");
}

static void print_mismatch(const prog_run_t *r, const cJSON *ports)
{
    prog_dev_t devs[PROG_PORT_COUNT];
    const char *names[PROG_PORT_COUNT] = {"A", "B", "C", "D"};
    for (int i = 0; i < PROG_PORT_COUNT; i++) {
        const cJSON *d = cJSON_GetObjectItemCaseSensitive(ports, names[i]);
        devs[i] = cJSON_IsString(d) ? prog_dev_from_name(d->valuestring) : PROG_DEV_NONE;
    }
    int ids[32];
    int n = prog_mismatch(r, devs, ids, 32);
    printf("[");
    for (int i = 0; i < n; i++) {
        printf("%s%d", i > 0 ? "," : "", ids[i]);
    }
    printf("]");
}

static void print_v2(const prog_run_t *r, const cJSON *ports)
{
    printf("{\"ok\":true,\"steps\":");
    print_steps(r->main, r->n_main);
    printf(",\"ms\":");
    print_ms(r->main, r->n_main);
    printf(",\"mismatch\":");
    print_mismatch(r, ports);
    printf("}\n");
}

static void print_v3(const prog_run_t *r, const cJSON *ports)
{
    printf("{\"ok\":true,\"main\":");
    print_steps(r->main, r->n_main);
    printf(",\"on\":{");
    for (int e = 0; e < r->n_events; e++) {
        printf("%s\"%c\":", e > 0 ? "," : "", r->ev[e].port);
        print_steps(r->ev[e].steps, r->ev[e].n);
    }
    printf("},\"ms\":{\"main\":");
    print_ms(r->main, r->n_main);
    printf(",\"on\":{");
    for (int e = 0; e < r->n_events; e++) {
        printf("%s\"%c\":", e > 0 ? "," : "", r->ev[e].port);
        print_ms(r->ev[e].steps, r->ev[e].n);
    }
    printf("}},\"armed\":%s,\"mismatch\":", r->n_events > 0 ? "true" : "false");
    print_mismatch(r, ports);
    printf("}\n");
}

int main(int argc, char **argv)
{
    if (argc < 3) {
        fprintf(stderr, "dung: run_golden <2|3|run> <file.json>\n");
        return 2;
    }
    char *text = read_file(argv[2]);
    if (text == NULL) {
        fprintf(stderr, "khong doc duoc %s\n", argv[2]);
        return 2;
    }
    cJSON *wrap = cJSON_Parse(text);
    const cJSON *doc = cJSON_GetObjectItemCaseSensitive(wrap, "doc");
    const cJSON *ports = cJSON_GetObjectItemCaseSensitive(wrap, "ports");
    cJSON *empty = cJSON_CreateObject();
    if (!cJSON_IsObject(ports)) {
        ports = empty;
    }
    static prog_run_t run;
    const char *err = NULL;
    int rc;
    int ver = 0;
    if (strcmp(argv[1], "2") == 0) {
        memset(&run, 0, sizeof(run));
        rc = prog_parse_v2(doc, run.main, PROG_MAX_STEPS, &err);
        run.n_main = rc > 0 ? rc : 0;
        ver = 2;
    } else if (strcmp(argv[1], "3") == 0) {
        rc = prog_parse_v3(doc, &run, &err);
        ver = 3;
    } else {
        rc = prog_parse_run(doc, &run, &err);
        const cJSON *jv = cJSON_IsObject(doc) ? cJSON_GetObjectItemCaseSensitive(doc, "v") : NULL;
        ver = (cJSON_IsNumber(jv) && jv->valuedouble == 3.0) ? 3 : 2;
    }
    if (rc < 0) {
        printf("{\"ok\":false,\"code\":\"%s\"}\n", err != NULL ? err : "bad_json");
    } else if (ver == 3) {
        print_v3(&run, ports);
    } else {
        print_v2(&run, ports);
    }
    cJSON_Delete(empty);
    cJSON_Delete(wrap);
    free(text);
    return 0;
}
