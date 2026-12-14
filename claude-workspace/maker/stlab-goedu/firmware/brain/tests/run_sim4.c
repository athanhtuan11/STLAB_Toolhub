// Mo phong thoi gian chay hub v4 tren may tinh (dong ho ao): run_sim4 <file.json> | run_sim4 id <mV>...
// File = {"doc":<v4>,"ports":{"A":"motor",..},"script":[{"t":ms,"ev":"touch|btn|run|stop","port":"C"},..]} (script xep theo t).
// Dung dung p4_run_* / p4_sess_* cua firmware (main/run4.c), phan cung la ham gia ghi nhat ky. In 1 dong JSON:
//   {"log":[[t,"step",id],[t,"motor",port,dir,speed],[t,"servo",port,deg],[t,"light",port,color],[t,"matrix",color|-1],
//            [t,"sound",note],[t,"event",ev,port,run],[t,"done",armed],[t,"stopped",why],[t,"err",code],[t,"started"],[t,"alloff"]],"end":t}
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "portid.h"
#include "run4.h"

typedef struct {
    int64_t t;
    int kind;   // 0 touch, 1 btn, 2 run, 3 stop
    char port;
} sev_t;

static prog4_t P;
static p4_sess_t S;
static int64_t now;
static sev_t script[64];
static int n_script, next_ev;
static bool stopped;
static const char *why;
static long sleeps;
static bool first = true;

static void lg_start(const char *kind)
{
    printf("%s[%lld,\"%s\"", first ? "" : ",", (long long)now, kind);
    first = false;
}

static void lg_end(void)
{
    printf("]");
}

static void all_off(void)
{
    lg_start("alloff");
    lg_end();
}

static void handle_event_in_chain(const sev_t *e)
{
    if (e->kind <= 1) {
        p4_evres_t r = p4_sess_event(&S, &P, e->kind == 0 ? P4_EV_TOUCH : P4_EV_BTN, e->port, now);
        lg_start("event");
        printf(",\"%s\",\"%c\",%d", e->kind == 0 ? "touch" : "btn", e->port != 0 ? e->port : ' ', r.run ? 1 : 0);
        lg_end();
    } else if (e->kind == 2) {
        if (p4_sess_run_button(&S) == P4_BTN_STOP) {
            stopped = true;
            why = "button";
        }
    } else {
        stopped = true;
        why = "client";
    }
}

static int h_sleep(void *ud, int ms)
{
    (void)ud;
    if (++sleeps > 200000) {
        printf("],\"runaway\":true,\"end\":%lld}\n", (long long)now);
        exit(0);
    }
    int64_t target = now + ms;
    while (!stopped && next_ev < n_script && script[next_ev].t <= target) {
        now = script[next_ev].t > now ? script[next_ev].t : now;
        handle_event_in_chain(&script[next_ev++]);
    }
    if (stopped) {
        return P4_ABORT;
    }
    now = target;
    return P4_OK;
}

static int h_wait(void *ud, int kind, char port)
{
    (void)ud;
    S.waiting = true;
    S.wait_kind = kind;
    S.wait_port = port;
    S.wake = false;
    while (!stopped && !S.wake) {
        if (next_ev >= n_script) {
            lg_start("blocked");
            lg_end();
            stopped = true;
            why = "blocked";
            break;
        }
        now = script[next_ev].t > now ? script[next_ev].t : now;
        handle_event_in_chain(&script[next_ev++]);
    }
    S.waiting = false;
    return stopped ? P4_ABORT : P4_OK;
}

static void h_step(void *ud, int id)
{
    (void)ud;
    lg_start("step");
    printf(",%d", id);
    lg_end();
}

static int64_t h_now(void *ud)
{
    (void)ud;
    return now;
}

static int h_motor(void *ud, int p, int dir, int speed)
{
    (void)ud;
    lg_start("motor");
    printf(",\"%c\",%d,%d", 'A' + p, dir, speed);
    lg_end();
    return P4_OK;
}

static int h_servo(void *ud, int p, int a)
{
    (void)ud;
    lg_start("servo");
    printf(",\"%c\",%d", 'A' + p, a);
    lg_end();
    return P4_OK;
}

static int h_light(void *ud, int p, int c)
{
    (void)ud;
    lg_start("light");
    printf(",\"%c\",%d", 'A' + p, c);
    lg_end();
    return P4_OK;
}

static int h_matrix(void *ud, const char *img, int c)
{
    (void)ud;
    lg_start("matrix");
    printf(",%d", img != NULL ? c : -1);
    lg_end();
    return P4_OK;
}

static int h_sound(void *ud, int note)
{
    (void)ud;
    lg_start("sound");
    printf(",%d", note);
    lg_end();
    return P4_OK;
}

static const p4_hal_t HAL = {NULL, h_step, h_sleep, h_wait, h_now, h_motor, h_servo, h_light, h_matrix, h_sound};

static void finish(int rc)
{
    if (stopped || rc == P4_ABORT) {
        all_off();
        lg_start("stopped");
        printf(",\"%s\"", why != NULL ? why : "client");
        lg_end();
        S.busy = false;
        S.armed = false;
        S.waiting = false;
    } else if (rc == P4_DEVICE) {
        all_off();
        lg_start("err");
        printf(",\"port_mismatch\"");
        lg_end();
        S.busy = false;
        S.armed = false;
    } else {
        p4_sess_chain_done(&S, P.n_ev > 0, now);
        lg_start("done");
        printf(",%d", S.armed ? 1 : 0);
        lg_end();
        if (!S.armed) {
            all_off();
        }
    }
}

static void start_main(void)
{
    stopped = false;
    why = NULL;
    S.busy = true;
    S.armed = false;
    S.have_prog = true;
    lg_start("started");
    lg_end();
    finish(p4_run_main(&P, &HAL));
}

static char *read_file(const char *path)
{
    FILE *f = fopen(path, "rb");
    if (f == NULL) {
        return NULL;
    }
    fseek(f, 0, SEEK_END);
    long n = ftell(f);
    fseek(f, 0, SEEK_SET);
    char *b = (char *)malloc((size_t)n + 1);
    size_t got = fread(b, 1, (size_t)n, f);
    b[got] = '\0';
    fclose(f);
    return b;
}

int main(int argc, char **argv)
{
    if (argc >= 3 && strcmp(argv[1], "id") == 0) {   // nhan dang ID: moi doi so la 1 gia tri mV
        printf("[");
        for (int i = 2; i < argc; i++) {
            printf("%s\"%s\"", i > 2 ? "," : "", prog_dev_name(portid_classify_mv(atoi(argv[i]))));
        }
        printf("]\n");
        return 0;
    }
    if (argc < 2) {
        return 2;
    }
    char *text = read_file(argv[1]);
    cJSON *w = cJSON_Parse(text);
    const char *err = NULL;
    if (prog4_parse(cJSON_GetObjectItemCaseSensitive(w, "doc"), &P, &err) < 0) {
        printf("{\"parse_err\":\"%s\"}\n", err);
        return 0;
    }
    const cJSON *jp = cJSON_GetObjectItemCaseSensitive(w, "ports");
    prog_dev_t devs[4];
    const char *nm[4] = {"A", "B", "C", "D"};
    for (int i = 0; i < 4; i++) {
        const cJSON *d = cJSON_IsObject(jp) ? cJSON_GetObjectItemCaseSensitive(jp, nm[i]) : NULL;
        devs[i] = cJSON_IsString(d) ? prog_dev_from_name(d->valuestring) : PROG_DEV_NONE;
    }
    const cJSON *js = cJSON_GetObjectItemCaseSensitive(w, "script");
    const cJSON *e = NULL;
    cJSON_ArrayForEach(e, js)
    {
        sev_t *s = &script[n_script++];
        s->t = (int64_t)cJSON_GetObjectItemCaseSensitive(e, "t")->valuedouble;
        const char *k = cJSON_GetObjectItemCaseSensitive(e, "ev")->valuestring;
        s->kind = strcmp(k, "touch") == 0 ? 0 : strcmp(k, "btn") == 0 ? 1 : strcmp(k, "run") == 0 ? 2 : 3;
        const cJSON *jpt = cJSON_GetObjectItemCaseSensitive(e, "port");
        s->port = cJSON_IsString(jpt) ? jpt->valuestring[0] : 0;
    }
    printf("{\"log\":[");
    int ids[16];
    if (prog4_mismatch(&P, devs, ids, 16) > 0) {
        lg_start("err");
        printf(",\"port_mismatch\"");
        lg_end();
        printf("],\"end\":0}\n");
        return 0;
    }
    start_main();
    // pha armed / ranh: xu ly not cac su kien con lai theo thoi gian
    while (next_ev < n_script) {
        const sev_t *ev = &script[next_ev];
        if (S.armed && ev->t > S.deadline_ms) {
            break;
        }
        now = ev->t > now ? ev->t : now;
        next_ev++;
        if (ev->kind <= 1) {
            p4_evres_t r = p4_sess_event(&S, &P, ev->kind == 0 ? P4_EV_TOUCH : P4_EV_BTN, ev->port, now);
            lg_start("event");
            printf(",\"%s\",\"%c\",%d", ev->kind == 0 ? "touch" : "btn", ev->port != 0 ? ev->port : ' ', r.run ? 1 : 0);
            lg_end();
            if (r.run) {
                stopped = false;
                why = NULL;
                finish(p4_run_event(&P, r.chain, &HAL));
            }
        } else if (ev->kind == 2) {
            p4_btn_action_t a = p4_sess_run_button(&S);
            if (a == P4_BTN_RERUN) {
                start_main();
            }
        } else if (S.armed) {
            all_off();
            lg_start("stopped");
            printf(",\"client\"");
            lg_end();
            S.armed = false;
        }
    }
    if (S.armed && p4_sess_idle_expired(&S, S.deadline_ms + 1)) {
        now = S.deadline_ms + 1;
        all_off();
        lg_start("stopped");
        printf(",\"idle\"");
        lg_end();
    }
    printf("],\"end\":%lld}\n", (long long)now);
    cJSON_Delete(w);
    free(text);
    return 0;
}
