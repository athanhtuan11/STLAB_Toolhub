"""Gate tinh firmware bo nao: chan so lieu sai / ma gia truoc khi build that (build.ps1 chay sau)."""
import re
from pathlib import Path

import yaml

BRAIN = Path(__file__).resolve().parents[1]
MAIN = BRAIN / "main"
WIRING = BRAIN.parents[1] / "hardware" / "brain-wiring.yaml"

# Bang chan trong spec-fw-brain-v01.md (nguon su that)
PINS = {
    "PIN_PORT_A_ID": 1, "PIN_PORT_A_SIG": 4, "PIN_PORT_A_EN": 11,
    "PIN_PORT_B_ID": 2, "PIN_PORT_B_SIG": 5, "PIN_PORT_B_EN": 12,
    "PIN_PORT_C_ID": 8, "PIN_PORT_C_SIG": 6, "PIN_PORT_C_EN": 13,
    "PIN_PORT_D_ID": 9, "PIN_PORT_D_SIG": 7, "PIN_PORT_D_EN": 21,
    "PIN_M1_IA": 39, "PIN_M1_IB": 40, "PIN_M2_IA": 41, "PIN_M2_IB": 42,
    "PIN_BATT_ADC": 10, "PIN_BTN_STOP": 14, "PIN_LED_RGB": 38,
}
# Chan cam: strapping 0/3/45/46, USB 19/20, flash 26-32, PSRAM octal 33-37, UART0 43/44
FORBIDDEN = {0, 3, 45, 46, 19, 20, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 43, 44}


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
              "main/adc.c", "main/batt.c", "main/led.c", "main/netcfg.c", "tests/run_golden.c"]:
        assert (BRAIN / p).exists(), p


def test_pins_match_spec_table():
    pins = strip_comments(read("main/pins.h"))
    for name, gpio in PINS.items():
        m = re.search(rf"#define\s+{name}\s+(?:GPIO_NUM_)?(\d+)\b", pins)
        assert m, f"pins.h thieu {name}"
        assert int(m.group(1)) == gpio, f"{name}={m.group(1)} nhung spec = GPIO{gpio}"
    m = re.search(r"#define\s+PORT_COUNT\s+(\d+)", pins)
    assert m and int(m.group(1)) in (2, 3, 4), "PORT_COUNT 2..4 (mac dinh 2)"
    used = {int(n) for n in re.findall(r"#define\s+PIN_\w+\s+(?:GPIO_NUM_)?(\d+)\b", pins)}
    assert not (used & FORBIDDEN), f"dung chan cam GPIO{sorted(used & FORBIDDEN)}"
    assert len(used) == len(PINS), "co 2 ten PIN_ trung so GPIO"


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
        "ja.ID": "PIN_PORT_A_ID", "ja.SIG_A": "PIN_PORT_A_SIG", "swa.EN": "PIN_PORT_A_EN",
        "jb.ID": "PIN_PORT_B_ID", "jb.SIG_A": "PIN_PORT_B_SIG", "swb.EN": "PIN_PORT_B_EN",
        "drv.A-IA": "PIN_M1_IA", "drv.A-IB": "PIN_M1_IB", "drv.B-IA": "PIN_M2_IA", "drv.B-IB": "PIN_M2_IB",
        "div.Giữa": "PIN_BATT_ADC", "btn.1": "PIN_BTN_STOP",
    }
    for pin, name in want.items():
        assert g.get(pin) == PINS[name], f"brain-wiring.yaml {pin} = {g.get(pin)} nhung {name} = {PINS[name]}"


def test_protocol_constants():
    src = strip_comments(all_c())
    for code in ("busy", "batt_low", "bad_msg", "bad_json", "bad_version", "empty", "bad_op", "bad_arg", "dup_id",
                 "nested_repeat", "empty_repeat", "too_many_blocks", "bad_port", "port_mismatch", "bad_event",
                 "dup_event", "empty_event", "too_many_events"):
        assert f'"{code}"' in src, f"thieu ma loi {code}"
    for t in ("hello", "run", "stop", "dry", "started", "step", "done", "stopped", "err", "batt", "ports", "event"):
        assert f'"{t}"' in src, f"thieu loai thong diep {t}"
    for why in ("client", "button", "batt", "idle"):
        assert f'"{why}"' in src, f"thieu stopped why {why}"
    for k in ("kind", "brain", "proto", "armed", "chain", "touch"):
        assert f'\\"{k}\\"' in src or f'"{k}"' in src, f"thieu truong {k}"
    assert '"proto\\":[2,3]' in src or '\\"proto\\":[2,3]' in src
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
                 "ports_init", "act_init", "act_abort", "act_wave", "act_spin", "act_drive", "act_light"):
        assert call in src, f"khong goi {call}"


def test_prog_is_pure_c():
    for f in ("main/prog.c", "main/prog.h"):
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
    assert mw and "CH_MOTOR(m, 0)" in mw.group(1) and "CH_MOTOR(m, 1)" in mw.group(1), "ghi ca IA va IB"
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
    assert "gpio_set_level(PORTS[i].en_pin, 0)" in ports and "gpio_set_level(PORTS[i].en_pin, 1)" in ports
    assert re.search(r"d != PROG_DEV_NONE\)\s*\{\s*gpio_set_level\(PORTS\[i\]\.en_pin, 1\)", ports), "EN chi bat khi dev != none"
    assert "ID_SAMPLES      8" in ports and "ID_PERIOD_MS    200" in ports and "TOUCH_DEBOUNCE  3" in ports
    assert "s_cand_n[i] >= 2" in ports, "doi loai on dinh 2 lan doc"
    for t in ("TH_SERVO_BUTTON", "TH_BUTTON_LIGHT", "TH_LIGHT_MOTOR", "TH_MOTOR_NONE"):
        assert t in ports


def test_todo_markers_kept():
    raw = read("main/ports.c") + read("main/pins.h") + read("main/main.c") + read("main/batt.c") + read("main/act.c")
    assert re.search(r"TODO[^\n]*do tren mach that", read("main/ports.c")), "TODO nguong ID"
    assert re.search(r"MOTOR_DUTY_MAX[^\n]*TODO", read("main/pins.h")), "TODO duty"
    assert re.search(r"BATT_RUN_REFUSE_MV[^\n]*TODO", read("main/main.c")), "TODO nguong pin"
    assert re.search(r"BATT_RUN_STOP_MV[^\n]*TODO", read("main/main.c"))
    assert re.search(r"DIVIDER[^\n]*TODO", read("main/batt.c")), "TODO dien tro chia ap"
    assert re.search(r"PIN_LED_RGB[^\n]*TODO", read("main/pins.h")), "TODO LED GPIO48"
    assert raw.count("TODO") >= 8


def test_sdkconfig_partitions():
    d = read("sdkconfig.defaults")
    for k in ("CONFIG_IDF_TARGET=\"esp32s3\"", "CONFIG_ESPTOOLPY_FLASHSIZE_16MB=y", "CONFIG_PARTITION_TABLE_CUSTOM=y",
              "CONFIG_BOOTLOADER_APP_ROLLBACK_ENABLE=y", "CONFIG_HTTPD_WS_SUPPORT=y", "CONFIG_SPIRAM_MODE_OCT=y"):
        assert k in d, k
    p = read("partitions.csv")
    assert "ota_0" in p and "ota_1" in p and "otadata" in p
    assert "project(block_coding_brain)" in read("CMakeLists.txt")


def test_app_embedded_and_gitignore():
    cm = read("main/CMakeLists.txt")
    assert "www/index.html.gz" in cm and "EMBED_FILES" in cm
    for s in ("prog.c", "act.c", "ports.c", "adc.c", "batt.c", "led.c", "netcfg.c", "main.c"):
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
