#include "wifi_board.h"
#include "stlab_loopback_codec.h"
#include "application.h"
#include "button.h"
#include "config.h"
#include "led/single_led.h"
#include "power_save_timer.h"
#include "backlight.h"
#include "owl_eyes_display.h"
#include "mcp_server.h"
#include "assets/lang_config.h"
#include <freertos/FreeRTOS.h>
#include <freertos/task.h>
#include <esp_log.h>
#include <esp_timer.h>
#include <esp_system.h>
#include <esp_attr.h>
#include <esp_heap_caps.h>
#include <driver/spi_common.h>
#include <driver/gpio.h>
#include <esp_lcd_panel_io.h>
#include <esp_lcd_panel_ops.h>
#include <esp_lcd_panel_vendor.h>
#include <esp_lcd_ili9341.h>

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <string>
#include <vector>

#define TAG "StlabS3"

// Log do AEC moi ~5 s khi co dang noi: RMS mic, RMS tham chieu, RMS sau AFE (AFE goi ham nay qua patch 0002).
// Dung de chinh STLAB_AEC_REF_DELAY_MS: sau AFE phai nho hon mic nhieu khi chi co loa phat (khong ai noi).
extern "C" void stlab_afe_out_hook(const int16_t* data, size_t samples) {
    auto& st = GetStlabAecStats();
    uint64_t sq = 0;
    for (size_t i = 0; i < samples; i++) {
        sq += (uint64_t)((int64_t)data[i] * data[i]);
    }
    st.out_sq += sq;
    st.out_n += samples;
    st.t_out_sq += sq;
    st.t_out_n += samples;
    int64_t now = esp_timer_get_time();
    if (now - st.last_log_us.load() < 5000000) {
        return;
    }
    st.last_log_us.store(now);
    uint64_t mn = st.mic_n.exchange(0), msq = st.mic_sq.exchange(0);
    uint64_t rn = st.ref_n.exchange(0), rsq = st.ref_sq.exchange(0);
    uint64_t on = st.out_n.exchange(0), osq = st.out_sq.exchange(0);
    if (now - st.last_play_us.load() > 1000000) {
        return;   // loa im: khong can log
    }
    auto rms = [](uint64_t s, uint64_t n) { return n ? (int)std::sqrt((double)s / (double)n) : 0; };
    ESP_LOGI("AEC", "[AEC] delay=%d ms rms mic=%d ref=%d afe_out=%d clip=%u", st.delay_ms.load(),
             rms(msq, mn), rms(rsq, rn), rms(osq, on), (unsigned)st.clip_n.exchange(0));
}

// AFE goi moi khung (patch 0005) voi afe_fetch_result_t::vad_state (VAD_SPEECH = 1). Chi cong so nguyen.
extern "C" void stlab_afe_vad_hook(int vad_state) {
    auto& st = GetStlabAecStats();
    st.t_vad_total++;
    if (vad_state == 1) {
        st.t_vad_speech++;
    }
}

#if STLAB_AEC_TELEM
namespace {
// Chay trong task chinh (Application::Schedule): doc + reset cua so, dong goi JSON, gui MCP notification.
void StlabAecTelemSend() {
    auto& st = GetStlabAecStats();
    auto rms = [](uint64_t s, uint64_t n) { return n ? (int)std::sqrt((double)s / (double)n) : 0; };
    const int mic = rms(st.t_mic_sq.exchange(0), st.t_mic_n.exchange(0));
    const int ref = rms(st.t_ref_sq.exchange(0), st.t_ref_n.exchange(0));
    const int out = rms(st.t_out_sq.exchange(0), st.t_out_n.exchange(0));
    const unsigned clip = (unsigned)st.t_clip.exchange(0);
    const uint32_t vs = st.t_vad_speech.exchange(0), vt = st.t_vad_total.exchange(0);
    const DeviceState ds = Application::GetInstance().GetDeviceState();
    if (ds != kDeviceStateListening && ds != kDeviceStateSpeaking) {
        return;
    }
    const int vad100 = vt ? (int)((vs * 100ULL + vt / 2) / vt) : 0;
    const int lag = st.lag_ms.load(), corr = st.lag_corr100.load();
    static char buf[320];
    int n = snprintf(buf, sizeof(buf),
                     "{\"jsonrpc\":\"2.0\",\"method\":\"notifications/stlab_aec\",\"params\":{"
                     "\"up\":%lu,\"st\":\"%s\",\"delay\":%d,\"mic\":%d,\"ref\":%d,\"out\":%d,\"clip\":%u,"
                     "\"vad\":%d.%02d,",
                     (unsigned long)(esp_timer_get_time() / 1000000), ds == kDeviceStateSpeaking ? "speak" : "listen",
                     st.delay_ms.load(), mic, ref, out, clip, vad100 / 100, vad100 % 100);
    if (n < 0 || n >= (int)sizeof(buf)) {
        return;
    }
    char lagbuf[24], corrbuf[16];
    snprintf(lagbuf, sizeof(lagbuf), "%d", lag);
    if (corr < 0) {
        snprintf(corrbuf, sizeof(corrbuf), "-1");
    } else {
        snprintf(corrbuf, sizeof(corrbuf), "%d.%02d", corr / 100, corr % 100);
    }
    snprintf(buf + n, sizeof(buf) - n, "\"lag\":%s,\"corr\":%s,\"heap\":%u,\"psram\":%u}}", lagbuf, corrbuf,
             (unsigned)(heap_caps_get_free_size(MALLOC_CAP_INTERNAL) / 1024),
             (unsigned)(heap_caps_get_free_size(MALLOC_CAP_SPIRAM) / 1024));
    Application::GetInstance().SendMcpMessage(buf);   // no tu Schedule vao task chinh; khong kenh -> bo qua
}

void StlabAecTelemTick(void*) {
    // timer chi lich viec sang task chinh, khong JSON/mang o day
    Application::GetInstance().Schedule([]() { StlabAecTelemSend(); });
}

void InitAecTelemetry() {
    static esp_timer_handle_t timer = nullptr;
    esp_timer_create_args_t args = {};
    args.callback = StlabAecTelemTick;
    args.name = "stlab_aec_telem";
    if (esp_timer_create(&args, &timer) == ESP_OK) {
        esp_timer_start_periodic(timer, (uint64_t)STLAB_AEC_TELEM_MS * 1000ULL);
    }
}
}  // namespace
#endif

// ---- Ly do reset (2026-11-29): doc esp_reset_reason() + luu RTC_NOINIT (uptime/min heap/min PSRAM lan chay truoc),
// gui kem trong JSON hoi OTA khoi "stlab_boot". Timer 1 s chi ghi 4 so vao RTC, khong log, khong mang.
namespace {
constexpr uint32_t kBootMagic = 0x53544C42;  // "STLB"
struct StlabBootRtc {
    uint32_t magic;
    uint32_t uptime_s;
    uint32_t min_heap;
    uint32_t min_psram;
    uint32_t boot_count;
    uint32_t crc;
};
RTC_NOINIT_ATTR StlabBootRtc g_boot_rtc;

struct StlabBootInfo {
    const char* reason = "UNKNOWN";
    bool rtc_valid = false;
    uint32_t prev_uptime_s = 0, prev_min_heap = 0, prev_min_psram = 0, boot_count = 1;
} g_boot_info;

uint32_t BootRtcCrc(const StlabBootRtc& r) {
    uint32_t c = 0x9E3779B9u;
    const uint32_t v[5] = {r.magic, r.uptime_s, r.min_heap, r.min_psram, r.boot_count};
    for (uint32_t x : v) c = (c ^ x) * 16777619u + 0x7F4A7C15u;
    return c;
}

const char* ResetReasonName(esp_reset_reason_t r) {
    switch (r) {
        case ESP_RST_POWERON: return "POWERON";
        case ESP_RST_EXT: return "EXT";
        case ESP_RST_SW: return "SW";
        case ESP_RST_PANIC: return "PANIC";
        case ESP_RST_INT_WDT: return "INT_WDT";
        case ESP_RST_TASK_WDT: return "TASK_WDT";
        case ESP_RST_WDT: return "WDT";
        case ESP_RST_DEEPSLEEP: return "DEEPSLEEP";
        case ESP_RST_BROWNOUT: return "BROWNOUT";
        case ESP_RST_SDIO: return "SDIO";
        case ESP_RST_USB: return "USB";
        case ESP_RST_JTAG: return "JTAG";
        case ESP_RST_EFUSE: return "EFUSE";
        case ESP_RST_PWR_GLITCH: return "PWR_GLITCH";
        case ESP_RST_CPU_LOCKUP: return "CPU_LOCKUP";
        default: return "UNKNOWN";
    }
}

void BootRtcTick(void*) {
    g_boot_rtc.magic = kBootMagic;
    g_boot_rtc.uptime_s = static_cast<uint32_t>(esp_timer_get_time() / 1000000);
    g_boot_rtc.min_heap = static_cast<uint32_t>(heap_caps_get_minimum_free_size(MALLOC_CAP_INTERNAL));
    g_boot_rtc.min_psram = static_cast<uint32_t>(heap_caps_get_minimum_free_size(MALLOC_CAP_SPIRAM));
    g_boot_rtc.crc = BootRtcCrc(g_boot_rtc);
}

void InitBootReason() {
    esp_reset_reason_t rr = esp_reset_reason();
    g_boot_info.reason = ResetReasonName(rr);
    bool valid = rr != ESP_RST_POWERON && g_boot_rtc.magic == kBootMagic &&
                 g_boot_rtc.crc == BootRtcCrc(g_boot_rtc);
    g_boot_info.rtc_valid = valid;
    if (valid) {
        g_boot_info.prev_uptime_s = g_boot_rtc.uptime_s;
        g_boot_info.prev_min_heap = g_boot_rtc.min_heap;
        g_boot_info.prev_min_psram = g_boot_rtc.min_psram;
        g_boot_info.boot_count = g_boot_rtc.boot_count + 1;
    }
    g_boot_rtc.boot_count = g_boot_info.boot_count;
    BootRtcTick(nullptr);
    static esp_timer_handle_t timer = nullptr;
    esp_timer_create_args_t args = {};
    args.callback = BootRtcTick;
    args.name = "stlab_boot_rtc";
    if (esp_timer_create(&args, &timer) == ESP_OK) {
        esp_timer_start_periodic(timer, 1000000);
    }
}
}  // namespace

class StlabS3Board : public WifiBoard {
private:
    Button talk_button_;   // GPIO1: switch MX ngoai vo (2 chan GPIO-GND, pull-up noi)
    Button boot_button_;   // GPIO0: nut BOOT tren devkit, chi de thu tren ban
    SingleLed* led_ = nullptr;
    OwlEyesDisplay* display_ = nullptr;   // nullptr neu khong dung duoc man -> NoDisplay, bo van chay
    PowerSaveTimer* power_save_timer_ = nullptr;
    volatile bool sleeping_ = false;
    volatile bool bye_pending_ = false;   // da xin ket thuc, dang cho co chao tam biet
    volatile bool seen_release_ = false;  // da thay tha nut it nhat 1 lan tu luc bat may
    volatile bool armed_ = false;         // nut da nha tu lan nhan duoc nhan truoc (dat trong constructor)

    // Co ngu cua bo + mat Cu Bong (nham mat, den nen xuong 8 %)
    void SetSleeping(bool on) {
        sleeping_ = on;
        if (display_ != nullptr) {
            display_->SetPowerSaveMode(on);
        }
    }

    // Tat den + ampli loa (dung chung cho ngu tu dong va ngu do giu nut)
    void SleepOutputs() {
        if (led_ != nullptr) {
            led_->OnStateChanged();
        }
        GetAudioCodec()->EnableOutput(false);
    }

    // Tu ngu sau STLAB_IDLE_SLEEP_S giay khong giao tiep; cpu_max_freq = -1: khong doi xung nhip, khong tat Wi-Fi
    void InitializePowerSaveTimer() {
        power_save_timer_ = new PowerSaveTimer(-1, STLAB_IDLE_SLEEP_S);
        power_save_timer_->OnEnterSleepMode([this]() {
            ESP_LOGI(TAG, "Ngu (khong giao tiep %d s)", STLAB_IDLE_SLEEP_S);
            SetSleeping(true);
            SleepOutputs();
        });
        power_save_timer_->OnExitSleepMode([this]() {
            ESP_LOGI(TAG, "Thuc day");
            SetSleeping(false);
            if (led_ != nullptr) {
                led_->OnStateChanged();
            }
        });
        power_save_timer_->SetEnabled(true);
    }

    static void SleepTask(void* arg) {
        auto* self = static_cast<StlabS3Board*>(arg);
        auto& app = Application::GetInstance();
        self->bye_pending_ = true;
        for (int i = 0; i < 10; i++) {
            auto st = app.GetDeviceState();
            if (st != kDeviceStateListening && st != kDeviceStateSpeaking && st != kDeviceStateConnecting) {
                break;
            }
            if (st != kDeviceStateConnecting) {
                app.ToggleChatState();
            }
            vTaskDelay(pdMS_TO_TICKS(150));
        }
        self->bye_pending_ = false;
        app.PlaySound(Lang::Sounds::OGG_POPUP);
        vTaskDelay(pdMS_TO_TICKS(600));
        self->SetSleeping(true);
        self->SleepOutputs();
        ESP_LOGI(TAG, "Ngu theo nut giu");
        vTaskDelete(nullptr);
    }

    // Nut noi (2.5.2.8, Tuan 2026-11-28): NHAN 1 lan = bat phien (chi khi Cu dang nghi); GIU 5 s = tat (ngu);
    // tat roi nhan lai = chay lai. Nhan ngan luc dang nghe/noi KHONG lam gi -> nut can/nay/nhieu khong the tat phien.
    // Chong nay: canh xuong chi la "ung vien"; 60 ms sau doc lai chan, van dang nhan moi tinh. Nhan xong phai NHA
    // (armed_) moi nhan lan sau. Ngat loi co: bang giong (AEC + BargeGate may chu), khong bang nut.
    static constexpr int kPressConfirmMs = 60;
    esp_timer_handle_t press_timer_ = nullptr;

    bool AnyButtonDown() const {
        return gpio_get_level(TALK_BUTTON_GPIO) == 0 || gpio_get_level(BOOT_BUTTON_GPIO) == 0;
    }

    void OnPressConfirmed() {
        if (!AnyButtonDown()) {
            return;   // nay tiep diem / nhieu: da nha truoc 60 ms
        }
        armed_ = false;
        auto& app = Application::GetInstance();
        const DeviceState st = app.GetDeviceState();
        ESP_LOGI(TAG, "Nut noi nhan (state=%d, ngu=%d)", (int)st, (int)sleeping_);
        power_save_timer_->WakeUp();
        if (st != kDeviceStateIdle) {
            return;   // dang khoi dong / ket noi / nghe / noi: bo qua (giu 5 s moi tat)
        }
        SetSleeping(false);
        app.ToggleChatState();   // Idle -> mo phien
    }

    void InitializeButtons() {
        esp_timer_create_args_t targs = {};
        targs.callback = [](void* arg) { static_cast<StlabS3Board*>(arg)->OnPressConfirmed(); };
        targs.arg = this;
        targs.name = "stlab_btn";
        ESP_ERROR_CHECK(esp_timer_create(&targs, &press_timer_));

        auto on_down = [this]() {
            if (!armed_) {
                return;
            }
            esp_timer_stop(press_timer_);
            esp_timer_start_once(press_timer_, kPressConfirmMs * 1000);
        };
        auto on_up = [this]() {
            seen_release_ = true;
            armed_ = true;
        };
        auto on_long = [this]() {
            if (!seen_release_) {
                return;   // chan nut doc "dang nhan" tu luc bat may (chap/dau day): khong ngu, khong cai Wi-Fi
            }
            if (Application::GetInstance().GetDeviceState() == kDeviceStateStarting) {
                ESP_LOGI(TAG, "Giu nut %d ms luc khoi dong -> che do cai Wi-Fi", STLAB_TALK_LONG_MS);
                EnterWifiConfigMode();
                return;
            }
            if (sleeping_) {
                return;   // da ngu: khong lam lai
            }
            ESP_LOGI(TAG, "Giu nut %d ms -> tat (ngu)", STLAB_TALK_LONG_MS);
            xTaskCreate(SleepTask, "stlab_sleep", 4096, this, 3, nullptr);
        };
        // Nut ngoai GPIO1 (switch MX) va nut BOOT GPIO0 (thu tren ban) cung hanh vi
        talk_button_.OnPressDown(on_down);
        talk_button_.OnPressUp(on_up);
        talk_button_.OnLongPress(on_long);
        boot_button_.OnPressDown(on_down);
        boot_button_.OnPressUp(on_up);
        boot_button_.OnLongPress(on_long);
    }

    // LCD + XPT2046 chung 1 bus SPI3 (MISO = GPIO13). Khong ESP_ERROR_CHECK: chua cam man van chay binh thuong.
    void InitializeDisplay() {
        GetBacklight()->SetBrightness(0);   // tat den nen cho toi khi ve xong khung dau (tranh nhay trang)
        spi_bus_config_t bus = {};
        bus.mosi_io_num = DISPLAY_MOSI_PIN;
        bus.miso_io_num = TOUCH_MISO_PIN;
        bus.sclk_io_num = DISPLAY_SCK_PIN;
        bus.quadwp_io_num = GPIO_NUM_NC;
        bus.quadhd_io_num = GPIO_NUM_NC;
        bus.max_transfer_sz = DISPLAY_WIDTH * 20 * sizeof(uint16_t);
        if (spi_bus_initialize(SPI3_HOST, &bus, SPI_DMA_CH_AUTO) != ESP_OK) {
            ESP_LOGW(TAG, "Khong khoi tao duoc bus SPI man hinh -> chay khong man");
            return;
        }
        esp_lcd_panel_io_handle_t panel_io = nullptr;
        esp_lcd_panel_io_spi_config_t io_cfg = {};
        io_cfg.cs_gpio_num = DISPLAY_CS_PIN;
        io_cfg.dc_gpio_num = DISPLAY_DC_PIN;
        io_cfg.spi_mode = DISPLAY_SPI_MODE;
        io_cfg.pclk_hz = DISPLAY_SPI_HZ;
        io_cfg.trans_queue_depth = 10;
        io_cfg.lcd_cmd_bits = 8;
        io_cfg.lcd_param_bits = 8;
        if (esp_lcd_new_panel_io_spi(SPI3_HOST, &io_cfg, &panel_io) != ESP_OK) {
            ESP_LOGW(TAG, "Khong tao duoc panel io -> chay khong man");
            return;
        }
        esp_lcd_panel_dev_config_t panel_cfg = {};
        panel_cfg.reset_gpio_num = DISPLAY_RST_PIN;
        panel_cfg.rgb_ele_order = DISPLAY_RGB_ORDER;
        panel_cfg.bits_per_pixel = 16;
        esp_lcd_panel_handle_t panel = nullptr;
#if STLAB_LCD_ST7789
        esp_err_t err = esp_lcd_new_panel_st7789(panel_io, &panel_cfg, &panel);
#else
        esp_err_t err = esp_lcd_new_panel_ili9341(panel_io, &panel_cfg, &panel);
#endif
        if (err != ESP_OK || panel == nullptr) {
            ESP_LOGW(TAG, "Khong tao duoc panel LCD (%s) -> chay khong man", esp_err_to_name(err));
            return;
        }
        esp_lcd_panel_reset(panel);
        esp_lcd_panel_init(panel);
        esp_lcd_panel_invert_color(panel, DISPLAY_INVERT_COLOR);
        esp_lcd_panel_swap_xy(panel, DISPLAY_SWAP_XY);
        esp_lcd_panel_mirror(panel, DISPLAY_MIRROR_X, DISPLAY_MIRROR_Y);
        display_ = new OwlEyesDisplay(panel_io, panel, DISPLAY_WIDTH, DISPLAY_HEIGHT, DISPLAY_OFFSET_X,
                                      DISPLAY_OFFSET_Y, DISPLAY_MIRROR_X, DISPLAY_MIRROR_Y, DISPLAY_SWAP_XY);
        display_->SetBacklightSetter([this](int pct) { GetBacklight()->SetBrightness(static_cast<uint8_t>(pct)); });
        // Cham man: danh thuc power save timer (chay trong task timer 30 ms cua man)
        // + bo co ngu cua bo (ngu do giu nut khong qua power save timer); khong goi display_ o day (dang trong task man)
        display_->EnableTap(SPI3_HOST, [this]() { sleeping_ = false; power_save_timer_->WakeUp(); });

        // Nut tren man (2.5.2.13). Am luong: ap ngay tren bo (tran STLAB_MAX_VOLUME), man chi doc/ghi qua 2 ham nay.
        display_->SetVolumeAccess([this]() { return GetAudioCodec()->output_volume(); },
                                  [this](int v) { GetAudioCodec()->SetOutputVolume(std::min(v, STLAB_MAX_VOLUME)); });
        // Giu nut trang 2 s = ngu (nhu giu nut noi 5 s): SleepTask ket thuc phien roi ngu
        display_->SetSleepHandler([this]() {
            if (!sleeping_) {
                xTaskCreate(SleepTask, "stlab_sleep", 4096, this, 3, nullptr);
            }
        });
        // Cham luc dang ngu = bat phien (nhu nut noi tren dau: chi khi Cu dang nghi); chay trong task timer cua man
        display_->SetWakeHandler([this]() {
            ESP_LOGI(TAG, "Cham man luc ngu -> bat phien");
            SetSleeping(false);
            power_save_timer_->WakeUp();
            if (Application::GetInstance().GetDeviceState() == kDeviceStateIdle) {
                Application::GetInstance().ToggleChatState();
            }
        });
        // Nut qua/lui bai, chu de, am luong, ngu -> notification JSON-RPC cho may chu (CHI khi kenh dang mo).
        // arg chi la hang co dinh trong firmware (hello/family/...), level chi co voi volume
        display_->SetControlNotifier([](const char* action, const char* arg, int level) {
            const DeviceState st = Application::GetInstance().GetDeviceState();
            if (st != kDeviceStateListening && st != kDeviceStateSpeaking) {
                ESP_LOGI(TAG, "Nut %s: kenh dong (khong co phien), bo qua bao may chu", action);
                return;
            }
            char buf[200];
            snprintf(buf, sizeof(buf),
                     "{\"jsonrpc\":\"2.0\",\"method\":\"notifications/stlab_control\",\"params\":{\"action\":\"%s\",\"arg\":\"%s\",\"level\":%d}}",
                     action, arg, level);
            Application::GetInstance().SendMcpMessage(buf);
        });
        // Chan doan cham (2.5.2.14): moi lan cham duoc nhan -> may chu ghi log [TAP]; CHI khi kenh dang mo (Listening/Speaking).
        // hit chi la hang co dinh (vol_up|vol_down|next|prev|topic|sleep|card|eyes|overlay|wake); goi tu Tick (task LVGL)
        display_->SetTapNotifier([](int x, int y, int rx, int ry, int z, const char* hit) {
            const DeviceState st = Application::GetInstance().GetDeviceState();
            if (st != kDeviceStateListening && st != kDeviceStateSpeaking) {
                return;
            }
            char buf[220];
            snprintf(buf, sizeof(buf),
                     "{\"jsonrpc\":\"2.0\",\"method\":\"notifications/stlab_tap\",\"params\":{\"x\":%d,\"y\":%d,\"rx\":%d,\"ry\":%d,\"z\":%d,\"hit\":\"%s\"}}",
                     x, y, rx, ry, z, hit);
            Application::GetInstance().SendMcpMessage(buf);
        });
    }

    // Man the chu viet (spec-literacy.md muc 0): may chu -> bo qua MCP tools/call; bo -> may chu khi be cham the.
    // Moi tool tra true ngay (khong cho ve xong). Tu khong co hinh -> the chi hien chu.
    void InitializeLiteracyTools() {
        if (display_ == nullptr) {
            return;   // khong co man: cac tool khong duoc khai bao, may chu nhan loi "tool khong ton tai" va bo qua
        }
        // Cham the -> notification JSON-RPC (khong co id), CHI khi kenh dang mo (be dang nghe/co dang noi)
        display_->SetTouchNotifier([](const char* screen, const std::string& word, int correct) {
            const DeviceState st = Application::GetInstance().GetDeviceState();
            if (st != kDeviceStateListening && st != kDeviceStateSpeaking) {
                return;
            }
            const char* c = correct < 0 ? "null" : (correct == 0 ? "false" : "true");
            char buf[256];
            snprintf(buf, sizeof(buf),
                     "{\"jsonrpc\":\"2.0\",\"method\":\"notifications/stlab_touch\",\"params\":{\"screen\":\"%s\",\"word\":\"%s\",\"correct\":%s}}",
                     screen, word.c_str(), c);
            Application::GetInstance().SendMcpMessage(buf);   // lich chay trong task chinh, an toan da luong
        });
        auto& mcp = McpServer::GetInstance();
        mcp.AddTool("self.screen.show_word",
                    "Show a word card (picture + lowercase word) on the owl's screen. word: a-z, spaces, hyphen.",
                    PropertyList({Property("word", kPropertyTypeString)}),
                    [this](const PropertyList& p) -> ReturnValue {
                        display_->ShowWordCard(p["word"].value<std::string>());
                        return true;
                    });
        mcp.AddTool("self.screen.show_sentence",
                    "Show the sentence being read (max 6 words; letters, apostrophe, hyphen, comma, period, ! ?) under the word card. "
                    "word: the target word card (may be empty).",
                    PropertyList({Property("text", kPropertyTypeString), Property("word", kPropertyTypeString, std::string(""))}),
                    [this](const PropertyList& p) -> ReturnValue {
                        display_->ShowSentence(p["text"].value<std::string>(), p["word"].value<std::string>());
                        return true;
                    });
        mcp.AddTool("self.screen.sentence_mark",
                    "Highlight word index of the shown sentence as being read (earlier words done); -1 = sentence finished.",
                    PropertyList({Property("index", kPropertyTypeInteger, -1, 12)}),
                    [this](const PropertyList& p) -> ReturnValue {
                        display_->SentenceMark(p["index"].value<int>());
                        return true;
                    });
        mcp.AddTool("self.screen.show_pick",
                    "Show two word cards side by side; the child taps the one named. Left/right is randomised on the device.",
                    PropertyList({Property("target", kPropertyTypeString), Property("other", kPropertyTypeString)}),
                    [this](const PropertyList& p) -> ReturnValue {
                        display_->ShowPickCards(p["target"].value<std::string>(), p["other"].value<std::string>());
                        return true;
                    });
        mcp.AddTool("self.screen.show_letter",
                    "Show the first letter of a word (big) next to a small word card; the child taps the letter.",
                    PropertyList({Property("word", kPropertyTypeString)}),
                    [this](const PropertyList& p) -> ReturnValue {
                        display_->ShowLetterCard(p["word"].value<std::string>());
                        return true;
                    });
        mcp.AddTool("self.screen.show_stickers",
                    "Show up to 3 sticker cards at the end of a lesson. words: comma separated.",
                    PropertyList({Property("words", kPropertyTypeString)}),
                    [this](const PropertyList& p) -> ReturnValue {
                        std::vector<std::string> ws;
                        std::string all = p["words"].value<std::string>();
                        if (all.size() > 200) {
                            all.resize(200);   // phong thu: chuoi qua dai tu may chu
                        }
                        size_t pos = 0;
                        while (pos <= all.size() && ws.size() < 3) {
                            size_t comma = all.find(',', pos);
                            if (comma == std::string::npos) {
                                comma = all.size();
                            }
                            ws.push_back(all.substr(pos, comma - pos));
                            pos = comma + 1;
                        }
                        display_->ShowStickers(ws);
                        return true;
                    });
        mcp.AddTool("self.screen.clear", "Clear any card and go back to the owl's eyes.", PropertyList(),
                    [this](const PropertyList&) -> ReturnValue {
                        display_->ClearCard();
                        return true;
                    });
    }

public:
    StlabS3Board()
        : WifiBoard(),
          talk_button_(TALK_BUTTON_GPIO, false, STLAB_TALK_LONG_MS),
          boot_button_(BOOT_BUTTON_GPIO, false, STLAB_TALK_LONG_MS) {
        InitBootReason();
        InitializeButtons();
        // Nut tich cuc muc thap (pull-up noi do iot_button bat): ca 2 chan muc 1 = dang nha -> nhan lenh ngay lan cham dau
        seen_release_ = gpio_get_level(TALK_BUTTON_GPIO) == 1 && gpio_get_level(BOOT_BUTTON_GPIO) == 1;
        armed_ = seen_release_;
        ESP_LOGI(TAG, "Nut luc bat may: GPIO1=%d GPIO0=%d -> %s", gpio_get_level(TALK_BUTTON_GPIO),
                 gpio_get_level(BOOT_BUTTON_GPIO), seen_release_ ? "san sang" : "dang bi giu, cho tha");
        InitializePowerSaveTimer();
        InitializeDisplay();
        InitializeLiteracyTools();
#if STLAB_AEC_TELEM
        InitAecTelemetry();
#endif
    }

    virtual std::string GetSystemInfoJson() override {
        std::string json = WifiBoard::GetSystemInfoJson();
        size_t end = json.find_last_of('}');
        if (end == std::string::npos) return json;
        char buf[256];
        snprintf(buf, sizeof(buf),
                 ",\"stlab_boot\":{\"reset_reason\":\"%s\",\"prev_uptime_s\":%lu,\"prev_min_heap\":%lu,"
                 "\"prev_min_psram\":%lu,\"boot_count\":%lu,\"rtc_valid\":%s}",
                 g_boot_info.reason, (unsigned long)g_boot_info.prev_uptime_s,
                 (unsigned long)g_boot_info.prev_min_heap, (unsigned long)g_boot_info.prev_min_psram,
                 (unsigned long)g_boot_info.boot_count, g_boot_info.rtc_valid ? "true" : "false");
        json.insert(end, buf);
        return json;
    }

    virtual Display* GetDisplay() override {
        return display_ != nullptr ? static_cast<Display*>(display_) : WifiBoard::GetDisplay();
    }

    virtual Backlight* GetBacklight() override {
        static PwmBacklight backlight(DISPLAY_BACKLIGHT_PIN, DISPLAY_BACKLIGHT_OUTPUT_INVERT);
        return &backlight;
    }

    virtual Led* GetLed() override {
        if (led_ == nullptr) {
            led_ = new SingleLed(BUILTIN_LED_GPIO);
        }
        return led_;
    }

    virtual AudioCodec* GetAudioCodec() override {
        static StlabLoopbackCodec audio_codec(
            AUDIO_INPUT_SAMPLE_RATE, AUDIO_OUTPUT_SAMPLE_RATE,
            AUDIO_I2S_SPK_GPIO_BCLK, AUDIO_I2S_SPK_GPIO_LRCK, AUDIO_I2S_SPK_GPIO_DOUT,
            AUDIO_I2S_MIC_GPIO_SCK, AUDIO_I2S_MIC_GPIO_WS, AUDIO_I2S_MIC_GPIO_DIN);
        if (audio_codec.output_volume() > STLAB_MAX_VOLUME) {
            audio_codec.SetOutputVolume(STLAB_MAX_VOLUME);   // gia tri cu 100 trong NVS -> 50
        }
        return &audio_codec;
    }
};

DECLARE_BOARD(StlabS3Board);
