// Host test cho main/netval.c: doc tung dong "<loai> <hex byte>" tu file, in "0"/"1" moi dong.
// loai: ssid | pass | name | color. hex rong = chuoi rong.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "netval.h"

int main(int argc, char **argv)
{
    if (argc != 2) {
        fprintf(stderr, "dung: run_netval <file>\n");
        return 2;
    }
    FILE *f = fopen(argv[1], "r");
    if (f == NULL) {
        fprintf(stderr, "khong mo duoc %s\n", argv[1]);
        return 2;
    }
    char line[1024];
    while (fgets(line, sizeof(line), f) != NULL) {
        char *nl = strpbrk(line, "\r\n");
        if (nl != NULL) {
            *nl = '\0';
        }
        char *sp = strchr(line, ' ');
        if (sp == NULL) {
            fprintf(stderr, "dong sai: %s\n", line);
            return 2;
        }
        *sp = '\0';
        const char *hex = sp + 1;
        char buf[512];
        size_t n = strlen(hex) / 2;
        if (n >= sizeof(buf)) {
            return 2;
        }
        for (size_t i = 0; i < n; i++) {
            char h[3] = {hex[2 * i], hex[2 * i + 1], 0};
            buf[i] = (char)strtol(h, NULL, 16);
        }
        buf[n] = '\0';
        bool ok;
        if (strcmp(line, "ssid") == 0) {
            ok = netval_ssid_ok(buf);
        } else if (strcmp(line, "pass") == 0) {
            ok = netval_pass_ok(buf);
        } else if (strcmp(line, "name") == 0) {
            ok = netval_name_ok(buf);
        } else if (strcmp(line, "color") == 0) {
            ok = netval_color_ok(buf);
        } else if (strcmp(line, "utf8") == 0) {
            ok = netval_utf8_ok(buf);
        } else {
            return 2;
        }
        printf("%d\n", ok ? 1 : 0);
    }
    fclose(f);
    return 0;
}
