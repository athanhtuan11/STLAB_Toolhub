"""Gate tinh firmware HUB (thu muc brain/): chan so lieu sai / ma gia truoc khi build that (build.ps1 chay sau)."""
import re
from pathlib import Path

import yaml

BRAIN = Path(__file__).resolve().parents[1]
MAIN = BRAIN / "main"
WIRING = BRAIN.parents[1] / "hardware" / "hub-wiring.yaml"

# Bang chan HUB (hardware/hub-wiring.yaml la nguon duy nhat; spec-fw-hub-v04.md muc Viec 1)
PINS = {
    "PIN_PORT_A_ID": 1, "PIN_PORT_A_SIG": 4, "PIN_PORT_B_ID": 2, "PIN_PORT_B_SIG": 5,
    "PIN_PORT_C_ID": 6, "PIN_PORT_C_SIG": 15, "PIN_PORT_D_ID": 7, "PIN_PORT_D_SIG": 16,
    "PIN_M1_IA": 39, "PIN_M1_IB": 40, "PIN_M2_IA": 41, "PIN_M2_IB": 42,
    "PIN_M3_IA": 17, "PIN_M3_IB": 18, "PIN_M4_IA": 21, "PIN_M4_IB": 47,
    "PIN_MATRIX_DIN": 13, "PIN_BTN_RUN": 14, "PIN_BTN_SEL": 12, "PIN_SPEAKER": 11,
    "PIN_I2C_SDA": 8, "PIN_I2C_SCL": 9, "PIN_BATT_ADC": 10,
    "PIN_LED_BTN": 38,   # den nut Chay + Chon qua NPN (Tuan 2026-12-15: bo LED RGB tren bo)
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
        "ja.ID": "PIN_PORT_A_ID", "ja.SIG_A": "PIN_PORT_A_SIG", "jb.ID": "PIN_PORT_B_ID", "jb.SIG_A": "PIN_PORT_B_SIG",
        "jc.ID": "PIN_PORT_C_ID", "jc.SIG_A": "PIN_PORT_C_SIG", "jd.ID": "PIN_PORT_D_ID", "jd.SIG_A": "PIN_PORT_D_SIG",
        "drv1.A-IA": "PIN_M1_IA", "drv1.A-IB": "PIN_M1_IB", "drv1.B-IA": "PIN_M2_IA", "drv1.B-IB": "PIN_M2_IB",
        "drv2.A-IA": "PIN_M3_IA", "drv2.A-IB": "PIN_M3_IB", "drv2.B-IA": "PIN_M4_IA", "drv2.B-IB": "PIN_M4_IB",
        "lvl.1A": "PIN_MATRIX_DIN", "brun.NO": "PIN_BTN_RUN", "bsel.NO": "PIN_BTN_SEL", "spk.IN": "PIN_SPEAKER",
        "imu.SDA": "PIN_I2C_SDA", "imu.SCL": "PIN_I2C_SCL", "div.Giữa": "PIN_BATT_ADC", "qled.B": "PIN_LED_BTN",
    }
    for pin, name in want.items():
        assert g.get(pin) == PINS[name], f"hub-wiring.yaml {pin} = {g.get(pin)} nhung {name} = {PINS[name]}"
    # 2 chieu: moi GPIO trong yaml co trong pins.h va nguoc lai
    yaml_gpio = set(g.values())
    pins = strip_comments(read("main/pins.h"))
    h_gpio = {int(n) for n in re.findall(r"#define\s+PIN_\w+\s+(?:GPIO_NUM_)?(\d+)\b", pins)}
    assert yaml_gpio == h_gpio, f"yaml-pins.h lech: chi yaml {sorted(yaml_gpio - h_gpio)}, chi pins.h {sorted(h_gpio - yaml_gpio)}"
    assert not (yaml_gpio & FORBIDDEN), f"yaml dung chan cam {sorted(yaml_gpio & FORBIDDEN)}"
    assert 48 not in yaml_gpio and 48 not in h_gpio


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
    for k in ("CONFIG_IDF_TARGET=\"esp32s3\"", "CONFIG_ESPTOOLPY_FLASHSIZE_16MB=y", "CONFIG_PARTITION_TABLE_CUSTOM=y",
              "CONFIG_BOOTLOADER_APP_ROLLBACK_ENABLE=y", "CONFIG_HTTPD_WS_SUPPORT=y", "CONFIG_SPIRAM_MODE_OCT=y"):
        assert k in d, k
    p = read("partitions.csv")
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
