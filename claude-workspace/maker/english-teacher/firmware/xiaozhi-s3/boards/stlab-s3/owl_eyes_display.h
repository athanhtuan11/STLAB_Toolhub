#pragma once
// Doi mat Cu Bong tren man TFT 2,8" (320x240) + cam ung XPT2046. Mac dinh chi co mat: khong chu, khong thanh trang thai
// (tru man cai Wi-Fi cho nguoi lon). Tu ve bang LVGL 9 (doi tuong/cung/lv_anim).
// 2026-11-28: them lop THE chu viet (spec-literacy.md): the tu (A), chon 1 trong 2 (B), chu cai dau (C), sticker (D);
// mat thu nho o dai tren khi co the; hinh Twemoji RGB565A8 doc tu phan vung assets; cham the -> thong bao ve may chu.
#include "display/lcd_display.h"

#include <esp_lcd_touch.h>
#include <driver/spi_master.h>
#include <esp_timer.h>

#include <atomic>
#include <functional>
#include <string>
#include <vector>

class OwlEyesDisplay : public SpiLcdDisplay {
public:
    OwlEyesDisplay(esp_lcd_panel_io_handle_t panel_io, esp_lcd_panel_handle_t panel, int width, int height,
                   int offset_x, int offset_y, bool mirror_x, bool mirror_y, bool swap_xy);
    ~OwlEyesDisplay() override;

    void SetupUI() override;
    void SetEmotion(const char* emotion) override;
    void SetStatus(const char* status) override;
    void SetChatMessage(const char* role, const char* content) override;
    void ClearChatMessages() override;
    void ShowNotification(const char* notification, int duration_ms = 3000) override;
    void ShowNotification(const std::string& notification, int duration_ms = 3000) override;
    void SetPowerSaveMode(bool on) override;
    void UpdateStatusBar(bool update_all = false) override;
    // 2026-11-28: ban goc dat style cho thanh trang thai/o chat (khong dung o day -> con tro rong, crash luc Assets::Apply)
    void SetTheme(Theme* theme) override;
    void SetPreviewImage(std::unique_ptr<LvglImage> image) override;
    void SetHideSubtitle(bool hide) override;

    // Den nen: board noi ham dat do sang (0..100 %). Man chua ve xong khung dau thi den nen van tat.
    void SetBacklightSetter(std::function<void(int)> setter) { backlight_setter_ = std::move(setter); }
    // Cam ung XPT2046 tren bus SPI da khoi tao (host). Khong co man / khong khoi tao duoc -> bo qua, khong loi.
    // on_tap chay trong task timer 30 ms (board dung de danh thuc power save timer).
    void EnableTap(spi_host_device_t host, std::function<void()> on_tap);

    // ---- The chu viet (goi tu task MCP bat ky; tu khoa man hinh). Khong co hinh -> chi hien chu. ----
    // correct: -1 = khong ap dung (chi man B co y nghia), 0 = sai, 1 = dung
    using TouchNotify = std::function<void(const char* screen, const std::string& word, int correct)>;
    void SetTouchNotifier(TouchNotify notifier) { notifier_ = std::move(notifier); }
    void ShowWordCard(const std::string& word);                              // A
    void ShowPickCards(const std::string& target, const std::string& other); // B (vi tri trai/phai ngau nhien)
    void ShowLetterCard(const std::string& word);                            // C
    void ShowStickers(const std::vector<std::string>& words);                // D (toi da 3)
    void ClearCard();                                                        // ve doi mat
    // ---- Man BAI HOC DOC (2.5.2.15, spec-lesson-screen.md): the tu + dai cau karaoke bo cuc co dinh ----
    // text: <= 6 tu, chi a-z A-Z ' - , . ! ? va cach; word: tu dich (co the rong). Sai -> bo cau, dai duoi de khung trong.
    void ShowSentence(const std::string& text, const std::string& word);
    // index: tu dang doc (tu < index = da doc); -1 = doc xong (moi tu mau "da doc"). Chi doi mau chu + gach chan.
    void SentenceMark(int index);

    // ---- Nut dieu khien tren man (2026-11-29, mockup design/make_screen_controls.py): am luong +/-, qua/lui bai, chu de, ngu ----
    // Man chi doc/ghi qua cac ham board cap (khong goi codec/Application truc tiep tru trang thai).
    using ControlNotify = std::function<void(const char* action, const char* arg, int level)>;
    void SetControlNotifier(ControlNotify n) { control_notifier_ = std::move(n); }
    void SetVolumeAccess(std::function<int()> getter, std::function<void(int)> setter) {
        get_volume_ = std::move(getter);
        set_volume_ = std::move(setter);
    }
    void SetSleepHandler(std::function<void()> h) { sleep_cb_ = std::move(h); }
    // Chan doan cham: x,y pixel; rx,ry,z tho tu driver; hit la hang co dinh. Goi trong task LVGL (Tick).
    using TapNotify = std::function<void(int x, int y, int rx, int ry, int z, const char* hit)>;
    void SetTapNotifier(TapNotify n) { tap_notifier_ = std::move(n); }
    void SetWakeHandler(std::function<void()> h) { wake_cb_ = std::move(h); }   // cham luc dang ngu = bat phien

private:
    enum Look { kLookIdle, kLookListen, kLookSpeak, kLookThink, kLookPraise, kLookSleep, kLookError, kLookWifi, kLookBoot };
    struct Eye {
        lv_obj_t* ring = nullptr;    // vanh kem quanh mat (logo STLab)
        lv_obj_t* ball = nullptr;    // mat (elip)
        lv_obj_t* pupil = nullptr;   // con ngươi
        lv_obj_t* glint = nullptr;   // diem sang
        lv_obj_t* lid = nullptr;     // mi (chop)
        lv_obj_t* arc = nullptr;     // cung "tho" khi nghe
        lv_obj_t* smile = nullptr;   // mat cuoi (khen)
        lv_obj_t* cheek = nullptr;   // ma
        lv_obj_t* sleep = nullptr;   // mat nham (ngu)
    };
    static constexpr int kArcPts = 19;
    enum Mode { kModeEyes, kModeWord, kModePick, kModeLetter, kModeSticker };
    struct Hit {
        int x0, y0, x1, y1;
        std::string word;
        bool target = false;
        lv_obj_t* group = nullptr;   // gom the + hinh + chu (rung ca cum)
        lv_obj_t* bg = nullptr;      // nen the (vien)
    };
    struct Letter {
        lv_obj_t* label = nullptr;
        lv_obj_t* under = nullptr;   // gach chan vang
    };
    struct StarPt {
        float x, y, r;
    };

    Eye eye_[2];
    lv_point_precise_t smile_pts_[2][kArcPts];
    lv_point_precise_t sleep_pts_[2][kArcPts];
    lv_point_precise_t z_pts_[2][4];
    lv_obj_t* scene_ = nullptr;
    lv_obj_t* anim_host_ = nullptr;   // chu cua cac lv_anim theo trang thai
    lv_obj_t* stars_ = nullptr;       // 3 sao 4 canh (ve tay)
    lv_obj_t* zzz_[2] = {nullptr, nullptr};
    lv_obj_t* fade_ = nullptr;        // tam phu nen, mo dan 200 ms khi doi trang thai
    lv_obj_t* wifi_label_ = nullptr;
    lv_timer_t* tick_timer_ = nullptr;
    esp_timer_handle_t touch_timer_ = nullptr;
    esp_lcd_touch_handle_t touch_ = nullptr;
    std::function<void()> on_tap_;
    std::function<void(int)> backlight_setter_;

    Look look_ = kLookIdle;
    bool ui_ready_ = false;
    int star_scale_ = 100;     // % (lv_anim)
    int ticks_ = 0;
    int64_t next_blink_ms_ = 0;
    int last_bl_ = -1;

    // ---- Logo STLab (spec-logo.md, 2.5.2.16): anh nam o owl_pic, toa do lay tu stlab_logo.h ----
    lv_obj_t* logo_head_ = nullptr;
    lv_obj_t* logo_word_ = nullptr;
    lv_obj_t* logo_tag_ = nullptr;
    lv_obj_t* logo_word_sm_ = nullptr;
    bool logo_on_ = false;               // bo cuc hien tai la logo (dau cu + mat trong dau)
    bool wake_active_ = false;           // lv_anim thuc day / thu ve dang chay
    bool wake_done_ = false;
    bool wake_forward_ = true;
    Look wake_target_ = kLookIdle;
    lv_color_t wake_c0_ = {};
    lv_color_t wake_c1_ = {};
    int64_t next_glance_ms_ = 0;
    int64_t glance_end_ms_ = 0;

    std::atomic<bool> sleeping_{false};
    std::atomic<int64_t> praise_from_ms_{0};
    std::atomic<int64_t> praise_until_ms_{0};
    std::atomic<int64_t> error_until_ms_{0};
    std::atomic<bool> blink_req_{false};
    std::atomic<int> blink_ms_req_{0};
    std::atomic<int64_t> last_tap_ms_{-100000};
    int touch_hits_ = 0;
    // Cham the chu: task esp_timer (stack 3,5 KB) chi ghi toa do, viec LVGL lam trong Tick (task LVGL, stack 7 KB). -1 = khong co
    std::atomic<int> pending_touch_{-1};
    int last_x_ = 0;
    int last_y_ = 0;
    int lid_full_[2] = {148, 148};

    // ---- The chu viet ----
    Mode mode_ = kModeEyes;
    bool mini_ = false;                 // mat thu nho o dai tren (dang co the)
    float shift_k_ = 1.0f;              // ti le dich con ngươi theo co mat
    lv_obj_t* card_layer_ = nullptr;
    lv_obj_t* word_bg_ = nullptr;       // nen the man A
    lv_obj_t* icon_ = nullptr;          // loa man A
    lv_obj_t* card_stars_ = nullptr;
    std::vector<Hit> hits_;
    std::vector<Letter> letters_;       // man A
    std::vector<StarPt> star_pts_;
    std::string card_word_;
    // ---- Man bai hoc doc: the (lesson_card_) + dai cau (lesson_band_) nam trong card_layer_, doi tai cho ----
    struct SentWord {
        lv_obj_t* label = nullptr;
        int x0 = 0, y0 = 0, x1 = 0, y1 = 0;   // toa do man hinh (vung cham)
        int ul_x = 0, ul_y = 0, ul_w = 0;     // goc + rong gach chan
        std::string text;                     // da chuan hoa a-z (rong neu khong cham duoc)
    };
    lv_obj_t* lesson_card_ = nullptr;
    lv_obj_t* lesson_band_ = nullptr;
    lv_obj_t* sent_under_ = nullptr;
    std::vector<SentWord> sent_words_;
    void BuildLessonCard(const std::string& word);
    void ClearSentence();
    void FreePics();
    bool reading_ = false;              // co dang doc (Speaking) - man A
    bool pick_done_ = false;
    int64_t reading_start_ms_ = 0;
    int64_t card_deadline_ms_ = 0;
    int64_t card_timeout_ms_ = 8000;
    lv_image_dsc_t pic_dsc_[4];
    void* pic_buf_[4] = {nullptr, nullptr, nullptr, nullptr};
    int pic_n_ = 0;
    TouchNotify notifier_;

    // ---- Nut dieu khien ----
    enum CtlId { kCtlVolUp, kCtlVolDown, kCtlNext, kCtlTopic, kCtlPrev, kCtlSleep, kCtlPlay, kCtlYes, kCtlNo, kCtlClose, kCtlCount };
    enum CtlState { kCtlUnknown = -1, kCtlHidden, kCtlFull, kCtlCompact, kCtlAsleep, kCtlLesson };
    enum Overlay { kOvNone, kOvConfirm, kOvTopics };
    ControlNotify control_notifier_;
    std::function<int()> get_volume_;
    std::function<void(int)> set_volume_;
    std::function<void()> sleep_cb_;
    std::function<void()> wake_cb_;
    lv_obj_t* ctl_layer_ = nullptr;
    lv_obj_t* ov_layer_ = nullptr;
    lv_obj_t* ctl_btn_[kCtlCount] = {};
    lv_obj_t* vol_seg_[5] = {};          // vach muc nho (cot trai)
    lv_obj_t* volbig_ = nullptr;         // vach to giua man (1,5 s)
    lv_obj_t* volbig_seg_[5] = {};
    lv_obj_t* max_label_ = nullptr;
    lv_obj_t* hold_arc_ = nullptr;       // vong chay khi giu nut ngu
    // ---- Man bai hoc doc: nut loa nho (goc tren trai) + lop am luong 3 s ----
    lv_obj_t* spk_btn_ = nullptr;
    lv_obj_t* vol_pop_ = nullptr;        // lop am luong (nut to +/-, vach 5 muc, thanh dem 3 s)
    lv_obj_t* vol_pop_btn_[2] = {nullptr, nullptr};   // [0] giam, [1] tang
    lv_obj_t* vol_pop_seg_[5] = {};
    lv_obj_t* vol_pop_bar_ = nullptr;    // thanh dem nguoc
    bool vol_pop_on_ = false;
    int64_t vol_pop_until_ms_ = 0;
    void ShowVolPop();
    void HideVolPop();
    void TouchVolPop(int level);
    bool HandleLessonTouch(int x, int y);
    int ctl_state_ = kCtlUnknown;
    int vol_shown_ = -1;
    bool vol_show_ = false;              // dang hien vach to (mat nho len tren)
    int64_t vol_until_ms_ = 0;
    int64_t flash_until_ms_ = 0;         // nut dang sang (cham)
    int flash_btn_ = -1;
    std::atomic<int> ov_{kOvNone};
    int ov_dir_ = 1;                     // +1 qua bai, -1 lui bai
    int64_t ov_deadline_ms_ = 0;
    bool hold_active_ = false;
    int64_t hold_start_ms_ = 0;
    std::atomic<int> touch_now_{-1};     // toa do dang cham (x*1000+y), -1 = da nha (PollTouch ghi, Tick doc)
    int release_polls_ = 0;
    TapNotify tap_notifier_;
    std::atomic<bool> tap_diag_{false};   // PollTouch ghi, Tick gui
    std::atomic<bool> tap_wake_{false};
    std::atomic<int> tap_x_{0}, tap_y_{0}, tap_rx_{0}, tap_ry_{0}, tap_z_{0};
    const char* ClassifyHit(int x, int y) const;
    lv_image_dsc_t ov_dsc_[6];
    void* ov_buf_[6] = {nullptr, nullptr, nullptr, nullptr, nullptr, nullptr};
    int ov_pic_n_ = 0;

    static int64_t NowMs();
    Look WantedLook() const;
    void Tick();
    void ApplyLook(Look look, bool fade = true);
    void StartWake(Look color_look, bool forward);
    void WakeStep(float t);
    lv_color_t LookColor(Look look) const;
    void LogoGlance(int64_t now);
    void Blink(int total_ms);
    void ApplyBacklight(Look look);
    void SetEllipse(lv_obj_t* obj, float cx, float cy, float rx, float ry, lv_color_t color);
    void BuildArcPoints(lv_point_precise_t* pts, float cx, float cy, float rx, float ry, int a0, int a1);
    void PollTouch();
    void StartAnim(void* var, lv_anim_exec_xcb_t cb, int from, int to, int ms, int playback_ms, int repeat);
    void PupilShift(float dx, float dy);

    bool CanShowCard() const;
    void BeginCard(Mode mode, int timeout_ms);
    void ClearCardObjects();
    bool AddPic(lv_obj_t* parent, const std::string& word, int cx, int cy, int px);
    std::vector<Letter> BuildText(lv_obj_t* parent, const std::string& text, int cx, int cy, const lv_font_t* font,
                                  int max_w, lv_color_t first, lv_color_t rest, bool underline);
    lv_obj_t* AddCardBg(lv_obj_t* group, int w, int h, uint32_t fill, uint32_t border, int border_w);
    void HandleCardTouch(int x, int y);
    void CardTick(int64_t now);
    void FlashBorder(lv_obj_t* bg, int base_w);
    void Shake(lv_obj_t* group);
    void Notify(const char* screen, const std::string& word, int correct);
    void SetCardStars(const std::vector<StarPt>& pts);

    void BuildControls();
    void ControlTick(int64_t now);
    void ApplyControls(int state);
    void HandleTouch(int x, int y);
    bool HandleControlTouch(int x, int y);
    void HandleOverlayTouch(int x, int y);
    void EyeTap(int64_t now);
    void ChangeVolume(int delta);
    void SetVolSegs(lv_obj_t* const* segs, int level);
    void ShowVolOverlay(int level, bool at_max);
    void HideVolOverlay();
    void FlashButton(int id);
    void StartHold(int64_t now);
    void CancelHold();
    void OpenConfirm(int dir);
    void OpenTopics();
    void BeginOverlay(int type, int timeout_ms);
    void CloseOverlay();
    void ClearOverlayObjects();
    bool LoadOvPic(lv_obj_t* parent, const char* word, int cx, int cy, int px);
    void SendControl(const char* action, const char* arg, int level);
};
