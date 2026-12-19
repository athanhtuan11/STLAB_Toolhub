"""Gate tinh firmware HUB (thu muc brain/): chan so lieu sai / ma gia truoc khi build that (build.ps1 chay sau)."""
import re
from pathlib import Path

import yaml

BRAIN = Path(__file__).resolve().parents[1]
MAIN = BRAIN / "main"
WIRING = BRAIN.parents[1] / "hardware" / "hub-wiring.yaml"

# Bang chan HUB (hardware/hub-wiring.yaml la nguon duy nhat; spec-fw-hub-v04.md muc Viec 1)
PINS = {
    "PIN_PORT_A_ID": 36, "PIN_PORT_A_SIG": 25, "PIN_PORT_B_ID": 39, "PIN_PORT_B_SIG": 26,
    "PIN_PORT_C_ID": 34, "PIN_PORT_C_SIG": 27, "PIN_PORT_D_ID": 35, "PIN_PORT_D_SIG": 33,
    "PIN_M1_IA": 4, "PIN_M1_IB": 16, "PIN_M2_IA": 17, "PIN_M2_IB": 18,
    "PIN_M3_IA": 19, "PIN_M3_IB": 21, "PIN_M4_IA": 22, "PIN_M4_IB": 23,
    "PIN_MATRIX_DIN": 13, "PIN_BTN_RUN": 15, "PIN_BTN_SEL": 0, "PIN_SPEAKER": 14,
    "PIN_BATT_ADC": 32,
    "PIN_LED_BTN": 2,   # den nut Chay + Chon qua NPN (Tuan 2026-12-15: bo LED RGB tren bo)
}
# Gyro I2C chua gan chan (Tuan 2026-12-16): pins.h dat -1, yaml khong co day SDA/SCL
UNASSIGNED = ("PIN_I2C_SDA", "PIN_I2C_SCL")
# ESP32 classic (WROOM-32D): chan cam = UART0 log 1/3, flash 6-11, strapping dien ap flash 12 (khong keo len)
FORBIDDEN = {1, 3, 6, 7, 8, 9, 10, 11, 12}
INPUT_ONLY = {34, 35, 36, 39}   # chi vao: chi duoc la ID (ADC) -> khong the la ngo ra / can keo noi
ADC1_OK = {32, 33, 34, 35, 36, 37, 38, 39}
VALID_GPIO = set(range(0, 40)) - {20, 24, 28, 29, 30, 31}



def read(p):
    return (BRAIN / p).read_text(encoding="utf-8")


def all_c():
    return "\n".join(p.read_text(encoding="utf-8") for p in sorted(MAIN.glob("*.[ch]")))


def strip_comments(s):
    s = re.sub(r"/\*.*?\*/", "", s, flags=re.S)
    return re.sub(r"//[^\n]*", "", s)


def test_files_exist():
    for p in ["CMakeLists.txt", "main/CMakeLists.txt", "main/idf_component.yml", "sdkconfig.defaults",
              "partitions.csv", "build.ps1", "ota.py", "wifi-setup.py", ".gitignore", "README.md",
              "main/pins.h", "main/prog.c", "main/prog.h", "main/main.c", "main/ports.c", "main/act.c",
              "main/adc.c", "main/batt.c", "main/led.c", "main/netcfg.c", "tests/run_golden.c",
              "main/prog4.c", "main/prog4.h", "main/run4.c", "main/run4.h", "main/portid.h", "main/matrix.c", "main/matrix.h",
              "main/sound.c", "main/sound.h", "tests/run_golden4.c", "tests/run_sim4.c", "tests/test_golden_v4_fw.py"]:
        assert (BRAIN / p).exists(), p


def test_pins_match_spec_table():
    pins = strip_comments(read("main/pins.h"))
    for name, gpio in PINS.items():
        m = re.search(rf"#define\s+{name}\s+(?:GPIO_NUM_)?(\d+)\b", pins)
        assert m, f"pins.h thieu {name}"
        assert int(m.group(1)) == gpio, f"{name}={m.group(1)} nhung spec = GPIO{gpio}"
    m = re.search(r"#define\s+PORT_COUNT\s+(\d+)", pins)
    assert m and int(m.group(1)) == 4, "hub co 4 cong"
    assert not re.search(r"PIN_PORT_\w_EN", pins), "hub khong con chan EN cong (thay bang PTC)"
    assert "PIN_BTN_STOP" not in pins, "nut Dung rieng da bo (GPIO14 nay la nut Chay)"
    for name in UNASSIGNED:
        assert re.search(rf"#define\s+{name}\s+\(?-1\)?", pins), f"{name} phai = -1 (chua gan chan)"
    used = {int(n) for n in re.findall(r"#define\s+PIN_\w+\s+(?:GPIO_NUM_)?(\d+)\b", pins)}
    assert not (used & FORBIDDEN), f"dung chan cam GPIO{sorted(used & FORBIDDEN)}"
    assert used <= VALID_GPIO, f"GPIO khong ton tai tren ESP32: {sorted(used - VALID_GPIO)}"
    assert len(used) == len(PINS), "co 2 ten PIN_ trung so GPIO"
    ids = {PINS[f"PIN_PORT_{c}_ID"] for c in "ABCD"} | {PINS["PIN_BATT_ADC"]}
    assert ids <= ADC1_OK, "ID cong + do pin phai la chan ADC1 (ADC2 xung dot Wi-Fi)"
    outs = used - ids
    assert not (outs & INPUT_ONLY), f"chan chi-vao (34-39) dung lam ngo ra/keo noi: {sorted(outs & INPUT_ONLY)}"


def test_pins_match_wiring_yaml():
    w = yaml.safe_load(WIRING.read_text(encoding="utf-8"))
    g = {}
    for wire in w["wires"]:
        a, b = wire["from"], wire["to"]
        if b.startswith("esp.GPIO"):
            g[a] = int(b[len("esp.GPIO"):])
        elif a.startswith("esp.GPIO"):
            g[b] = int(a[len("esp.GPIO"):])
    want = {
        "ja.ID": "PIN_PORT_A_ID", "ja.SIG_A": "PIN_PORT_A_SIG", "jb.ID": "PIN_PORT_B_ID", "jb.SIG_A": "PIN_PORT_B_SIG",
        "jc.ID": "PIN_PORT_C_ID", "jc.SIG_A": "PIN_PORT_C_SIG", "jd.ID": "PIN_PORT_D_ID", "jd.SIG_A": "PIN_PORT_D_SIG",
        "drv1.A-IA": "PIN_M1_IA", "drv1.A-IB": "PIN_M1_IB", "drv1.B-IA": "PIN_M2_IA", "drv1.B-IB": "PIN_M2_IB",
        "drv2.A-IA": "PIN_M3_IA", "drv2.A-IB": "PIN_M3_IB", "drv2.B-IA": "PIN_M4_IA", "drv2.B-IB": "PIN_M4_IB",
        "lvl.1A": "PIN_MATRIX_DIN", "brun.NO": "PIN_BTN_RUN", "bsel.NO": "PIN_BTN_SEL", "spk.IN": "PIN_SPEAKER",
        "div.Giữa": "PIN_BATT_ADC", "qled.B": "PIN_LED_BTN",
    }
    for pin, name in want.items():
        assert g.get(pin) == PINS[name], f"hub-wiring.yaml {pin} = {g.get(pin)} nhung {name} = {PINS[name]}"
    # 2 chieu: moi GPIO trong yaml co trong pins.h va nguoc lai
    yaml_gpio = set(g.values())
    pins = strip_comments(read("main/pins.h"))
    h_gpio = {int(n) for n in re.findall(r"#define\s+PIN_\w+\s+(?:GPIO_NUM_)?(\d+)\b", pins)}
    assert yaml_gpio == h_gpio, f"yaml-pins.h lech: chi yaml {sorted(yaml_gpio - h_gpio)}, chi pins.h {sorted(h_gpio - yaml_gpio)}"
    assert not (yaml_gpio & FORBIDDEN), f"yaml dung chan cam {sorted(yaml_gpio & FORBIDDEN)}"
    assert not any(k.startswith("imu.S") for k in g), "gyro I2C chua gan chan: yaml khong duoc co day SDA/SCL"


def test_protocol_constants():
    src = strip_comments(all_c())
    for code in ("busy", "batt_low", "bad_msg", "bad_json", "bad_version", "empty", "bad_op", "bad_arg", "dup_id",
                 "nested_repeat", "empty_repeat", "too_many_blocks", "bad_port", "port_mismatch", "bad_event",
                 "dup_event", "empty_event", "too_many_events", "too_deep"):
        assert f'"{code}"' in src, f"thieu ma loi {code}"
    for t in ("hello", "run", "stop", "dry", "started", "step", "done", "stopped", "err", "batt", "ports", "event"):
        assert f'"{t}"' in src, f"thieu loai thong diep {t}"
    for why in ("client", "button", "batt", "idle"):
        assert f'"{why}"' in src, f"thieu stopped why {why}"
    for k in ("kind", "hub", "proto", "armed", "chain", "touch", "matrix", "sound", "buttons", "imu"):
        assert f'\\"{k}\\"' in src or f'"{k}"' in src, f"thieu truong {k}"
    assert '\\"proto\\":[2,3,4]' in src, "hello/ports phai bao proto [2,3,4]"
    assert '\\"kind\\":\\"hub\\"' in src
    assert re.search(r"#define\s+BATT_RUN_REFUSE_MV\s+6600\b", src)
    assert re.search(r"#define\s+BATT_RUN_STOP_MV\s+6400\b", src)
    assert re.search(r"#define\s+IDLE_ARMED_MS\s+\(5 \* 60 \* 1000\)", src), "het han cho cham 5 phut"
    for mv in ("300", "595", "1055", "1650", "3300"):
        assert re.search(rf"#define\s+MV_\w+\s+{mv}\b", src), f"thieu muc ID {mv} mV"


def test_no_stub_and_real_calls():
    src = strip_comments(all_c())
    assert not re.search(r"\)\s*\{\s*\}", src), "co ham/khoi rong"
    assert "TODO_IMPLEMENT" not in src
    for call in ("ledc_set_duty", "ledc_update_duty", "ledc_channel_config", "ledc_timer_config", "gpio_set_level",
                 "gpio_get_level", "httpd_ws_send_frame_async", "httpd_ws_recv_frame", "mdns_hostname_set",
                 "esp_ota_begin", "esp_ota_mark_app_valid_cancel_rollback", "led_strip_set_pixel",
                 "led_strip_new_rmt_device", "adc_oneshot_read", "adc_cali_raw_to_voltage", "cJSON_Parse",
                 "prog_parse_run", "prog_mismatch", "prog_duration_ms", "esp_wifi_set_mode", "WIFI_MODE_AP",
                 "ports_init", "act_init", "act_abort", "act_wave", "act_spin", "act_drive", "act_light",
                 "prog4_parse", "prog4_mismatch", "p4_run_main", "p4_run_event", "p4_sess_event", "p4_sess_run_button",
                 "matrix_show", "matrix_off", "sound_play", "ledc_set_freq", "act_motor", "act_servo"):
        assert call in src, f"khong goi {call}"


def test_prog_is_pure_c():
    for f in ("main/prog.c", "main/prog.h", "main/prog4.c", "main/prog4.h", "main/run4.c", "main/run4.h", "main/portid.h"):
        p = strip_comments(read(f))
        for inc in re.findall(r'#include\s*[<"]([^>"]+)', p):
            assert not inc.startswith(("esp_", "freertos", "driver")), f"{f} phai thuan C (host test), co {inc}"


def test_motors_released_on_stop():
    act = strip_comments(read("main/act.c"))
    m = re.search(r"void act_abort\(void\)\s*\{(.*?)\n\}", act, flags=re.S)
    assert m, "thieu act_abort"
    assert "motors_zero_locked" in m.group(1) and "s_abort = true" in m.group(1), "act_abort phai cat motor + dat co huy"
    z = re.search(r"static void motors_zero_locked\(void\)\s*\{(.*?)\n\}", act, flags=re.S)
    assert z and "motor_write_locked(m, 0, 0)" in z.group(1), "motors_zero_locked phai IA=IB=0"
    mw = re.search(r"static void motor_write_locked\(.*?\)\s*\{(.*?)\n\}", act, flags=re.S)
    assert mw and "CH_MOTOR(m)" in mw.group(1) and "motor_route_locked" in mw.group(1), "1 kenh LEDC/cong, noi sang IA hoac IB"
    src = strip_comments(all_c())
    assert len(re.findall(r"act_motors_stop\s*\(", src)) >= 4, "nha motor o xong/dung/loi/rut khoi"
    assert "act_abort()" in strip_comments(read("main/main.c")), "request_stop phai goi act_abort"
    # servo giu goc: act_abort khong tat kenh servo
    assert "CH_SERVO" not in m.group(1)
    # den tat khi dung
    assert "strip_color_locked(i, 5)" in m.group(1)


def test_limits_and_gating():
    src = strip_comments(all_c())
    m = re.search(r"#define\s+MOTOR_DUTY_MAX\s+(\d+)", src)
    assert m and int(m.group(1)) <= 60, "MOTOR_DUTY_MAX <= 60"
    act = strip_comments(read("main/act.c"))
    assert re.search(r"static int clamp_duty\(int pct\)", act) and "pct > MOTOR_DUTY_MAX" in act
    assert "clamp_duty(pct)" in act, "motor_write_locked phai gioi han duty"
    assert re.search(r"MOTOR_FREQ_HZ\s+20000", act) and re.search(r"MOTOR_RAMP_MS\s+200", act)
    assert re.search(r"SERVO_FREQ_HZ\s+50\b", act) and "SERVO_PULSE_MIN   500" in act and "SERVO_PULSE_MAX   2500" in act
    assert "WAVE_HIGH_DEG     150" in act and "WAVE_LOW_DEG      30" in act and "SERVO_CENTER_DEG  90" in act
    # chan motor chi co dien khi cong doc duoc `motor`
    assert re.search(r"ports_dev\(m\) == PROG_DEV_MOTOR", act), "motor chi chay khi cong cam khoi motor"
    m = re.search(r"#define\s+LED_MAX_PCT\s+(\d+)", src)
    assert m and int(m.group(1)) <= 25, "LED_MAX_PCT <= 25"
    ports = strip_comments(read("main/ports.c"))
    assert "en_pin" not in ports, "hub khong con chan EN cong"
    assert "act_port_configure(i, d)" in ports, "doi loai khoi -> cau hinh lai chan SIG/motor cua cong"
    # chan IN L9110S LOW luc len dien; chi noi PWM khi ID = motor (motor_set kiem ports_dev); 4 kenh LEDC cong + 1 kenh loa <= 8
    assert re.search(r"gpio_set_level\(MOTOR_PIN\[m\]\[side\], 0\)", act), "IN L9110S phai LOW luc len dien"
    assert "LEDC_CHANNEL_4" in strip_comments(read("main/sound.c"))
    assert int(re.search(r"#define\s+MATRIX_MAX_PCT\s+(\d+)", strip_comments(read("main/pins.h"))).group(1)) <= 20, "ma tran <= 20 %"
    assert "ID_SAMPLES      8" in ports and "ID_PERIOD_MS    200" in ports and "TOUCH_DEBOUNCE  3" in ports
    assert "s_cand_n[i] >= 2" in ports, "doi loai on dinh 2 lan doc"
    pid = strip_comments(read("main/portid.h"))
    for t in ("TH_SERVO_BUTTON", "TH_BUTTON_LIGHT", "TH_LIGHT_MOTOR", "TH_MOTOR_NONE"):
        assert t in pid


def test_todo_markers_kept():
    raw = read("main/ports.c") + read("main/pins.h") + read("main/main.c") + read("main/batt.c") + read("main/act.c")
    assert re.search(r"TODO[^\n]*do tren mach that", read("main/ports.c")), "TODO nguong ID"
    assert re.search(r"MOTOR_DUTY_MAX[^\n]*TODO", read("main/pins.h")), "TODO duty"
    assert re.search(r"BATT_RUN_REFUSE_MV[^\n]*TODO", read("main/main.c")), "TODO nguong pin"
    assert re.search(r"BATT_RUN_STOP_MV[^\n]*TODO", read("main/main.c"))
    assert re.search(r"DIVIDER[^\n]*TODO", read("main/batt.c")), "TODO dien tro chia ap"
    assert re.search(r"PIN_LED_BTN[^\n]*TODO", read("main/pins.h")), "TODO dong den nut"
    assert "led_strip" not in strip_comments(read("main/led.c")), "den nut la GPIO bat/tat, khong con WS2812 tren bo"
    assert "PIN_LED_RGB" not in strip_comments(all_c()), "con dung LED RGB tren bo"
    assert raw.count("TODO") >= 8


def test_sdkconfig_partitions():
    d = read("sdkconfig.defaults")
    for k in ("CONFIG_IDF_TARGET=\"esp32\"", "CONFIG_ESPTOOLPY_FLASHSIZE_4MB=y", "CONFIG_PARTITION_TABLE_CUSTOM=y",
              "CONFIG_BOOTLOADER_APP_ROLLBACK_ENABLE=y", "CONFIG_HTTPD_WS_SUPPORT=y"):
        assert k in d, k
    p = read("partitions.csv")
    assert "SPIRAM" not in d, "WROOM-32D khong co PSRAM"
    assert "ota_0" in p and "ota_1" in p and "otadata" in p
    assert "project(block_coding_brain)" in read("CMakeLists.txt")


def test_app_embedded_and_gitignore():
    cm = read("main/CMakeLists.txt")
    assert "www/index.html.gz" in cm and "EMBED_FILES" in cm
    for s in ("prog.c", "prog4.c", "run4.c", "matrix.c", "sound.c", "act.c", "ports.c", "adc.c", "batt.c", "led.c", "netcfg.c", "main.c"):
        assert f'"{s}"' in cm, f"main/CMakeLists.txt thieu {s}"
    b = read("build.ps1")
    assert "app-tablet" in b and "index.html.gz" in b and "block_coding_brain.bin" in b
    assert "Content-Encoding" in all_c() and "gzip" in all_c()
    gi = read(".gitignore")
    for k in ("build/", ".host-build/", "managed_components/", "sdkconfig.old", "*.log"):
        assert k in gi, f".gitignore thieu {k}"


def test_no_secrets():
    for p in list(MAIN.glob("*")) + [BRAIN / "sdkconfig.defaults", BRAIN / "ota.py", BRAIN / "wifi-setup.py"]:
        if p.is_file() and p.name != "index.html.gz":
            t = p.read_text(encoding="utf-8", errors="ignore")
            assert not re.search(r'(?i)(password|pass|ssid|key)\s*=\s*"[^"]{3,}"', t), f"nghi co bi mat trong {p.name}"


def _func_body(src, head):
    i = src.index(head)
    j = src.index("{", i)
    depth = 0
    for k in range(j, len(src)):
        depth += src[k] == "{"
        depth -= src[k] == "}"
        if depth == 0:
            return src[j:k + 1]
    raise AssertionError(head)


def test_net_setup_commands_and_codes():
    src = strip_comments(read("main/main.c"))
    body = _func_body(src, "static void handle_msg(int fd, const char *text)")
    for t in ("net_get", "net_scan", "net_set", "name_set", "net_cancel"):
        assert f'strcmp(t, "{t}") == 0' in body, f"handle_msg thieu lenh {t}"
    for code in ("bad_net", "bad_name", "busy", "confirm_cancel", "confirm_timeout"):
        assert f'"{code}"' in src, f"thieu ma loi {code}"
    for t in ("net", "net_scan", "confirm", "net_ok"):
        assert f'"{t}"' in src, f"thieu loai thong diep {t}"
    assert '"0111010001001100000000100"' in src, "ma tran cho xac nhan = dau ?"
    assert "CONFIRM_SECS 30" in src and "LED_ST_CONFIRM" in src
    assert "netval.c" in read("main/CMakeLists.txt")


def test_no_log_of_wifi_password():
    # moi cau lenh co ESP_LOG* / printf khong duoc nhac toi bien mat khau
    secret = re.compile(r"\b(pass|pw|s_pw|s_pass|password|\w*_pass|\w*_pw)\b|->pass\b|\.pass\b|\"pass\"")
    for p in sorted(MAIN.glob("*.c")):
        for stmt in strip_comments(p.read_text(encoding="utf-8")).replace("{", ";").replace("}", ";").split(";"):
            if re.search(r"\b(ESP_LOG[EWIDV]|printf|vprintf|puts|uart_write_bytes|uart_reply)\s*\(", stmt):
                assert not secret.search(stmt), f"{p.name}: in bien mat khau: {stmt.strip()[:100]}"
