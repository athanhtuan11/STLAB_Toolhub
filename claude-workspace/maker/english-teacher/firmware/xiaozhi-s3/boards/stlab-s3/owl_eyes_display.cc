#include "owl_eyes_display.h"

#include "application.h"
#include "assets.h"
#include "assets/lang_config.h"
#include "config.h"
#include "lvgl_theme.h"
#include "owl_pic.h"
#include "stlab_logo.h"
#include "misc/cache/instance/lv_image_cache.h"

#include <driver/gpio.h>
#include <esp_lcd_panel_io.h>
#include <esp_lcd_touch_xpt2046.h>
#include <esp_heap_caps.h>
#include <esp_log.h>
#include <esp_random.h>

#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <cstring>

#define TAG "OwlEyes"

// Phong Andika Bold (OFL), file C sinh bang assets/gen_fonts.py
extern "C" {
extern const lv_font_t andika_bold_52;
extern const lv_font_t andika_bold_42;
extern const lv_font_t andika_bold_34;
extern const lv_font_t andika_bold_120;
}

namespace {
// Mau (spec-display.md muc 2.1)
const uint32_t kBgHex = 0x0A0F18;        // nen
const uint32_t kBlueHex = 0x4FC3F7;      // nghe / cho / nghi
const uint32_t kYellowHex = 0xFFC83D;    // noi
const uint32_t kPinkHex = 0xFF7FB0;      // khen
const uint32_t kPurpleHex = 0xA99BE0;    // ngu (pha 55 % len nen)
const uint32_t kPupilHex = 0x14203A;     // con ngươi
const uint32_t kGrayHex = 0x7A8699;      // loi / mat mang

// Hinh hoc (pixel, goc tren-trai, man 320 x 240): tam hai mat x = 160 -/+ 83 = 77 / 243, y = 120 (ngu: 130), r = 72
const int kEyeX[2] = {77, 243};
const int kCenterX = 160;
const int kEyeY = 120;
const int kSleepY = 130;
const int kEyeR = 72;
const int kRingR = 84;                   // cung "tho" khi nghe, day 5, 200 -> 340 do
const int kSpeakRx = 62;                 // mat noi: elip 62 x 82
const int kSpeakRy = 82;
const int kPupilR = 36;                  // con ngươi r = 36, lech y +6
const float kPupilSpeakRx = 31.0f;       // elip 31 x 35,6
const float kPupilSpeakRy = 35.6f;
const int kPupilDy = 6;
const int kGlintR = 10;                  // diem sang tam (x + 24, y - 24)
const int kGlintDx = 24;
const int kGlintDy = -24;

// Thoi gian (ms)
const int kBlinkMs = 150;                // chop mat: mi xuong + len, tong 150 ms
const int kBlinkMinGapMs = 2500;         // khoang cach ngau nhien 2,5 - 6 s
const int kBlinkMaxGapMs = 6000;
const int kPraiseMs = 2500;              // khen tu ve sau 2,5 s
const int kFadeMs = 200;                 // doi trang thai
const int kErrorHoldMs = 5000;
const int kTapBlinkMs = 300;             // cham: nham 300 ms roi mat cuoi 600 ms
const int kTapPraiseMs = 900;
const int kTouchPollMs = 30;
const int kTouchMaxJumpPx = 30;
const int kTickMs = 50;
// Bo cuc co nut (mockup make_screen_controls.py): mat thu nho giua man (2 cot nut hai ben)
const float kMainScale = 0.55f;          // mat chinh: x 160 -/+ 83 * 0.55, r 72 * 0.55
const int kMainEyeY = 112;
const float kVolScale = 0.36f;           // khi hien vach to: mat len tren, cuoi
const int kVolEyeY = 80;
const float kSleepScale = 0.6f;          // dang ngu: mat nham, nut Play to duoi
const int kSleepEyeY = 84;
const int kBacklightWarmupTicks = 5;     // cho khung dau ve xong roi moi bat den nen

// ---- The chu viet: mau/hinh hoc lay tu design/make_screen_literacy.py (K = 1, dung pixel 320 x 240) ----
const uint32_t kCardHex = 0xFFF3DF;      // the kem
const uint32_t kInkHex = 0x22304A;       // chu
const uint32_t kOrangeHex = 0xFF8A3D;    // chu cai dau
const uint32_t kGreenHex = 0x5BD27A;     // dung
const uint32_t kDimHex = 0x5A6273;       // the mo / khong chon
const uint32_t kDimInkHex = 0x3A4150;    // chu tren the mo
const uint32_t kSpeakerHex = 0x8FA3BF;   // loa (khong doc)
const int kCardRadius = 18;
const int kMiniEyeX[2] = {134, 186};     // mat thu nho o dai tren
const int kMiniEyeY = 26;
const int kMiniEyeR = 17;
const int kWordTimeoutMs = 8000;         // tu ve doi mat sau 8 s khong cham
const int kPickTimeoutMs = 15000;        // man B: 15 s
const int kUnderlineMsPerLetter = 220;   // gach chan vang chay ~220 ms / chu
const int kShakeMs = 300;
const int kShakePx = 6;
const int kLvImageMagic = 0x19;          // LV_IMAGE_HEADER_MAGIC
const int kLvCfRgb565a8 = 0x14;          // LV_COLOR_FORMAT_RGB565A8
// ---- Man BAI HOC DOC (2.5.2.15): hang lay tu design/make_screen_lesson.py (K = 1, dung pixel 320 x 240) ----
const int kCardX = 10, kCardY = 46, kCardW = 300, kCardH = 94;       // Z_CARD (10,46,310,140)
const int kBandX = 10, kBandY = 146, kBandW = 300, kBandH = 86;      // Z_BAND (10,146,310,232)
const int kSentW = 282;                  // SENT_W: be rong toi da 1 dong cau
const size_t kMaxSentenceWords = 6;
const size_t kMaxSentenceChars = 64;
const uint32_t kUnreadHex = 0xA9A394;    // tu chua doc (UNREAD)
const uint32_t kBandLineHex = 0x2A3448;  // khung dai cau khi trong
const int kVolPopMs = 3000;              // lop am luong tu an sau 3 s khong cham

lv_color_t Bg() { return lv_color_hex(kBgHex); }

lv_obj_t* NewObj(lv_obj_t* parent, void* owner) {
    lv_obj_t* o = lv_obj_create(parent);
    lv_obj_remove_style_all(o);
    lv_obj_remove_flag(o, static_cast<lv_obj_flag_t>(LV_OBJ_FLAG_CLICKABLE | LV_OBJ_FLAG_SCROLLABLE));
    lv_obj_add_flag(o, LV_OBJ_FLAG_HIDDEN);
    lv_obj_set_user_data(o, owner);
    return o;
}

lv_obj_t* NewLine(lv_obj_t* parent, void* owner) {
    lv_obj_t* o = lv_line_create(parent);
    lv_obj_remove_flag(o, static_cast<lv_obj_flag_t>(LV_OBJ_FLAG_CLICKABLE | LV_OBJ_FLAG_SCROLLABLE));
    lv_obj_add_flag(o, LV_OBJ_FLAG_HIDDEN);
    lv_obj_set_pos(o, 0, 0);
    lv_obj_set_user_data(o, owner);
    return o;
}

void Show(lv_obj_t* o, bool on) {
    if (on) {
        lv_obj_remove_flag(o, LV_OBJ_FLAG_HIDDEN);
    } else {
        lv_obj_add_flag(o, LV_OBJ_FLAG_HIDDEN);
    }
}

OwlEyesDisplay* OwnerOf(void* var) {
    return static_cast<OwlEyesDisplay*>(lv_obj_get_user_data(static_cast<lv_obj_t*>(var)));
}
}  // namespace

int64_t OwlEyesDisplay::NowMs() { return esp_timer_get_time() / 1000; }

OwlEyesDisplay::OwlEyesDisplay(esp_lcd_panel_io_handle_t panel_io, esp_lcd_panel_handle_t panel, int width,
                               int height, int offset_x, int offset_y, bool mirror_x, bool mirror_y,
                               bool swap_xy)
    : SpiLcdDisplay(panel_io, panel, width, height, offset_x, offset_y, mirror_x, mirror_y, swap_xy) {
    next_blink_ms_ = NowMs() + kBlinkMinGapMs;
}

OwlEyesDisplay::~OwlEyesDisplay() {
    if (touch_timer_ != nullptr) {
        esp_timer_stop(touch_timer_);
        esp_timer_delete(touch_timer_);
    }
    if (tick_timer_ != nullptr) {
        lv_timer_delete(tick_timer_);
    }
}

void OwlEyesDisplay::SetupUI() {
    if (setup_ui_called_) {
        return;
    }
    Display::SetupUI();
    DisplayLockGuard lock(this);

    lv_obj_t* scr = lv_screen_active();
    lv_obj_remove_flag(scr, LV_OBJ_FLAG_SCROLLABLE);
    lv_obj_set_style_bg_color(scr, Bg(), 0);
    lv_obj_set_style_bg_opa(scr, LV_OPA_COVER, 0);

    scene_ = lv_obj_create(scr);
    lv_obj_remove_style_all(scene_);
    lv_obj_set_size(scene_, width_, height_);
    lv_obj_set_pos(scene_, 0, 0);
    lv_obj_remove_flag(scene_, static_cast<lv_obj_flag_t>(LV_OBJ_FLAG_CLICKABLE | LV_OBJ_FLAG_SCROLLABLE));
    anim_host_ = NewObj(scene_, this);

    // Logo STLab: tao TRUOC mat (mat ve de len dau cu)
    logo_head_ = OwlLogoCreate(scene_, &stlab_owl_head, STLAB_LOGO_HEAD_X, STLAB_LOGO_HEAD_Y);
    logo_word_ = OwlLogoCreate(scene_, &stlab_wordmark, STLAB_LOGO_WORD_X, STLAB_LOGO_WORD_Y);
    logo_tag_ = OwlLogoCreate(scene_, &stlab_tagline, STLAB_LOGO_TAG_X, STLAB_LOGO_TAG_Y);
    logo_word_sm_ = OwlLogoCreate(scene_, &stlab_wordmark_sm, STLAB_LOGO_WORD_SM_X, STLAB_LOGO_WORD_SM_Y);
    for (lv_obj_t* img : {logo_head_, logo_word_, logo_tag_, logo_word_sm_}) {
        lv_obj_set_user_data(img, this);
    }

    for (int i = 0; i < 2; i++) {
        Eye& e = eye_[i];
        e.ring = NewObj(scene_, this);
        e.ball = NewObj(scene_, this);
        e.pupil = NewObj(scene_, this);
        e.glint = NewObj(scene_, this);
        e.smile = NewLine(scene_, this);
        e.cheek = NewObj(scene_, this);
        e.sleep = NewLine(scene_, this);
        e.lid = NewObj(scene_, this);
        Show(e.lid, true);
        lv_obj_set_style_bg_color(e.lid, Bg(), 0);
        lv_obj_set_style_bg_opa(e.lid, LV_OPA_COVER, 0);
        lv_obj_set_height(e.lid, 0);
        e.arc = lv_arc_create(scene_);
        lv_obj_remove_flag(e.arc, static_cast<lv_obj_flag_t>(LV_OBJ_FLAG_CLICKABLE | LV_OBJ_FLAG_SCROLLABLE));
        lv_obj_remove_style(e.arc, nullptr, LV_PART_KNOB);
        lv_obj_set_style_bg_opa(e.arc, LV_OPA_TRANSP, 0);
        lv_obj_set_style_border_width(e.arc, 0, 0);
        lv_obj_set_style_pad_all(e.arc, 0, 0);
        lv_obj_set_style_arc_rounded(e.arc, false, LV_PART_MAIN);
        lv_obj_set_style_arc_opa(e.arc, LV_OPA_TRANSP, LV_PART_INDICATOR);
        lv_arc_set_bg_angles(e.arc, 200, 340);
        lv_arc_set_value(e.arc, 0);
        lv_obj_set_user_data(e.arc, this);
        lv_obj_add_flag(e.arc, LV_OBJ_FLAG_HIDDEN);
    }

    stars_ = NewObj(scene_, this);
    lv_obj_set_size(stars_, width_, height_);
    lv_obj_set_pos(stars_, 0, 0);
    lv_obj_add_event_cb(
        stars_,
        [](lv_event_t* ev) {
            auto* self = static_cast<OwlEyesDisplay*>(lv_event_get_user_data(ev));
            lv_layer_t* layer = lv_event_get_layer(ev);
            // 3 sao 4 canh: tam (160, 40) r 16; (30, 50) r 10; (290, 45) r 11; ban kinh trong 0,3 r
            static const float kStar[3][3] = {{160, 40, 16}, {30, 50, 10}, {290, 45, 11}};
            for (const auto& st : kStar) {
                float r = st[2] * static_cast<float>(self->star_scale_) / 100.0f;
                float vx[8], vy[8];
                for (int k = 0; k < 8; k++) {
                    float rad = (k % 2 == 0) ? r : r * 0.3f;
                    float ang = static_cast<float>(M_PI) * static_cast<float>(k) / 4.0f;
                    vx[k] = st[0] + rad * sinf(ang);
                    vy[k] = st[1] - rad * cosf(ang);
                }
                for (int k = 0; k < 8; k++) {
                    lv_draw_triangle_dsc_t dsc;
                    lv_draw_triangle_dsc_init(&dsc);
                    dsc.color = lv_color_hex(kPinkHex);
                    dsc.opa = LV_OPA_COVER;
                    dsc.p[0].x = static_cast<lv_value_precise_t>(st[0]);
                    dsc.p[0].y = static_cast<lv_value_precise_t>(st[1]);
                    dsc.p[1].x = static_cast<lv_value_precise_t>(vx[k]);
                    dsc.p[1].y = static_cast<lv_value_precise_t>(vy[k]);
                    dsc.p[2].x = static_cast<lv_value_precise_t>(vx[(k + 1) % 8]);
                    dsc.p[2].y = static_cast<lv_value_precise_t>(vy[(k + 1) % 8]);
                    lv_draw_triangle(layer, &dsc);
                }
            }
        },
        LV_EVENT_DRAW_MAIN, this);

    // Chu "Z" khi ngu: (240, 40) co 22 va (268, 20) co 14, net 3
    const int zx[2] = {240, 268}, zy[2] = {40, 20}, zs[2] = {22, 14};
    for (int i = 0; i < 2; i++) {
        zzz_[i] = NewLine(scene_, this);
        z_pts_[i][0] = {static_cast<lv_value_precise_t>(zx[i]), static_cast<lv_value_precise_t>(zy[i])};
        z_pts_[i][1] = {static_cast<lv_value_precise_t>(zx[i] + zs[i]), static_cast<lv_value_precise_t>(zy[i])};
        z_pts_[i][2] = {static_cast<lv_value_precise_t>(zx[i]), static_cast<lv_value_precise_t>(zy[i] + zs[i])};
        z_pts_[i][3] = {static_cast<lv_value_precise_t>(zx[i] + zs[i]), static_cast<lv_value_precise_t>(zy[i] + zs[i])};
        lv_line_set_points(zzz_[i], z_pts_[i], 4);
        lv_obj_set_style_line_width(zzz_[i], 3, 0);
        lv_obj_set_style_line_rounded(zzz_[i], false, 0);
    }

    // Man cai Wi-Fi (cho nguoi lon): 2 dong chu trang nua duoi, font co san cua xiaozhi
    wifi_label_ = lv_label_create(scene_);
    lv_label_set_long_mode(wifi_label_, LV_LABEL_LONG_MODE_WRAP);
    lv_label_set_text(wifi_label_, "");
    lv_obj_set_width(wifi_label_, width_ - 20);
    lv_obj_set_pos(wifi_label_, 10, height_ / 2 + 10);
    lv_obj_set_style_text_align(wifi_label_, LV_TEXT_ALIGN_CENTER, 0);
    lv_obj_set_style_text_color(wifi_label_, lv_color_white(), 0);
    auto* theme = static_cast<LvglTheme*>(current_theme_);
    if (theme != nullptr && theme->text_font() != nullptr) {
        lv_obj_set_style_text_font(wifi_label_, theme->text_font()->font(), 0);
    }
    lv_obj_add_flag(wifi_label_, LV_OBJ_FLAG_HIDDEN);

    // Lop the chu viet (an khi chi co mat); nam tren mat, duoi lop fade
    card_layer_ = lv_obj_create(scene_);
    lv_obj_remove_style_all(card_layer_);
    lv_obj_set_size(card_layer_, width_, height_);
    lv_obj_set_pos(card_layer_, 0, 0);
    lv_obj_remove_flag(card_layer_, static_cast<lv_obj_flag_t>(LV_OBJ_FLAG_CLICKABLE | LV_OBJ_FLAG_SCROLLABLE));
    lv_obj_add_flag(card_layer_, LV_OBJ_FLAG_HIDDEN);

    BuildControls();

    fade_ = NewObj(scr, this);
    lv_obj_set_size(fade_, width_, height_);
    lv_obj_set_pos(fade_, 0, 0);
    Show(fade_, true);
    lv_obj_set_style_bg_color(fade_, Bg(), 0);
    lv_obj_set_style_bg_opa(fade_, LV_OPA_COVER, 0);

    ApplyLook(kLookIdle);
    tick_timer_ = lv_timer_create(
        [](lv_timer_t* t) { static_cast<OwlEyesDisplay*>(lv_timer_get_user_data(t))->Tick(); }, kTickMs, this);
    ui_ready_ = true;
}

void OwlEyesDisplay::StartAnim(void* var, lv_anim_exec_xcb_t cb, int from, int to, int ms, int playback_ms,
                               int repeat) {
    lv_anim_t a;
    lv_anim_init(&a);
    lv_anim_set_var(&a, var);
    lv_anim_set_exec_cb(&a, cb);
    lv_anim_set_values(&a, from, to);
    lv_anim_set_duration(&a, ms);
    if (playback_ms > 0) {
        lv_anim_set_reverse_duration(&a, playback_ms);
    }
    lv_anim_set_repeat_count(&a, repeat);
    lv_anim_set_path_cb(&a, lv_anim_path_ease_in_out);
    lv_anim_start(&a);
}

// Elip tam (cx, cy) ban kinh rx, ry: doi tuong tron duong kinh 2 rx, keo gian theo y quanh tam.
void OwlEyesDisplay::SetEllipse(lv_obj_t* obj, float cx, float cy, float rx, float ry, lv_color_t color) {
    int d = std::max(2, static_cast<int>(lroundf(rx * 2)));
    lv_obj_set_size(obj, d, d);
    lv_obj_set_pos(obj, static_cast<int>(lroundf(cx - rx)), static_cast<int>(lroundf(cy - rx)));
    lv_obj_set_style_radius(obj, LV_RADIUS_CIRCLE, 0);
    lv_obj_set_style_bg_color(obj, color, 0);
    lv_obj_set_style_bg_opa(obj, LV_OPA_COVER, 0);
    lv_obj_set_style_transform_pivot_x(obj, d / 2, 0);
    lv_obj_set_style_transform_pivot_y(obj, d / 2, 0);
    lv_obj_set_style_transform_scale_x(obj, 256, 0);
    lv_obj_set_style_transform_scale_y(obj, static_cast<int>(lroundf(256.0f * ry / rx)), 0);
    lv_obj_set_style_translate_x(obj, 0, 0);
    lv_obj_set_style_translate_y(obj, 0, 0);
}

// Cung elip: goc a0 -> a1 (do, tinh tu 3 gio, chieu kim dong ho nhu PIL/LVGL), thanh duong gap khuc kArcPts diem
void OwlEyesDisplay::BuildArcPoints(lv_point_precise_t* pts, float cx, float cy, float rx, float ry, int a0,
                                    int a1) {
    for (int k = 0; k < kArcPts; k++) {
        float a = (static_cast<float>(a0) + static_cast<float>(a1 - a0) * static_cast<float>(k) /
                                                static_cast<float>(kArcPts - 1)) *
                  static_cast<float>(M_PI) / 180.0f;
        pts[k].x = static_cast<lv_value_precise_t>(cx + rx * cosf(a));
        pts[k].y = static_cast<lv_value_precise_t>(cy + ry * sinf(a));
    }
}

void OwlEyesDisplay::PupilShift(float dx, float dy) {
    dx *= shift_k_;
    dy *= shift_k_;
    for (auto& e : eye_) {
        lv_obj_set_style_translate_x(e.pupil, static_cast<int>(lroundf(dx)), 0);
        lv_obj_set_style_translate_y(e.pupil, static_cast<int>(lroundf(dy)), 0);
        lv_obj_set_style_translate_x(e.glint, static_cast<int>(lroundf(dx)), 0);
        lv_obj_set_style_translate_y(e.glint, static_cast<int>(lroundf(dy)), 0);
    }
}

lv_color_t OwlEyesDisplay::LookColor(Look look) const {
    switch (look) {
        case kLookSpeak: return lv_color_hex(kYellowHex);
        case kLookPraise: return lv_color_hex(kPinkHex);
        case kLookError: return lv_color_hex(kGrayHex);
        default: return lv_color_hex(kBlueHex);
    }
}

void OwlEyesDisplay::ApplyLook(Look look, bool fade) {
    const bool wifi = (look == kLookWifi);
    Look shape = wifi ? kLookIdle : look;      // man Wi-Fi = mat Cho thu nho 50 %
    if (shape == kLookBoot) {
        shape = kLookIdle;                     // Boot = Idle (chi them tagline khi o bo cuc logo)
    }
    // Bo cuc logo: Boot / Idle / Sleep / Error khi khong co the chu, lop phu, vach am luong, man Wi-Fi
    const bool logo = !wifi && !mini_ && !vol_show_ &&
                      (look == kLookBoot || look == kLookIdle || look == kLookSleep || look == kLookError);
    const bool word_sm_on = !wifi && !mini_ && !vol_show_ && mode_ == kModeEyes &&
                            (shape == kLookListen || shape == kLookSpeak || shape == kLookThink || shape == kLookPraise);
    // mat thu nho o dai tren khi co the: r 17 (so voi 72), tam y 26, x 134 / 186 (spec-literacy.md muc 1)
    const bool mini = mini_ && !wifi;
    const bool asleep = (shape == kLookSleep);
    const float s = logo ? STLAB_LOGO_EYE_SCALE
                  : wifi ? 0.5f
                         : (mini ? static_cast<float>(kMiniEyeR) / static_cast<float>(kEyeR)
                                 : (asleep ? kSleepScale : (vol_show_ ? kVolScale : kMainScale)));
    const float cy = logo ? STLAB_LOGO_EYE_Y : mini ? static_cast<float>(kMiniEyeY)
                          : (wifi ? 66.0f : (asleep ? static_cast<float>(kSleepEyeY)
                                                    : (vol_show_ ? static_cast<float>(kVolEyeY) : static_cast<float>(kMainEyeY))));
    shift_k_ = logo ? 1.0f : s;   // logo: PupilShift nhan pixel that
    const lv_color_t bg = Bg();
    lv_color_t color = lv_color_hex(kBlueHex);
    switch (shape) {
        case kLookSpeak: color = lv_color_hex(kYellowHex); break;
        case kLookPraise: color = lv_color_hex(kPinkHex); break;
        case kLookSleep: color = lv_color_mix(lv_color_hex(kPurpleHex), bg, 140); break;   // 55 % len nen
        case kLookError: color = lv_color_hex(kGrayHex); break;
        case kLookIdle: color = logo ? lv_color_hex(kBlueHex) : lv_color_mix(lv_color_hex(kBlueHex), bg, 179); break;   // logo 100 %, con lai 70 %
        default: break;
    }
    const bool round_eye = (shape == kLookIdle || shape == kLookListen || shape == kLookThink || shape == kLookError);
    const bool open_eye = round_eye || shape == kLookSpeak;

    lv_anim_delete(anim_host_, nullptr);
    lv_anim_delete(logo_head_, nullptr);   // huy anim thuc day/thu ve (neu co) truoc khi dat bo cuc moi
    wake_active_ = false;
    wake_done_ = false;
    for (auto& e : eye_) {
        lv_anim_delete(e.lid, nullptr);
        lv_obj_set_height(e.lid, 0);
        lv_obj_set_style_bg_color(e.lid, logo ? lv_color_hex(STLAB_LOGO_HEAD_HEX) : Bg(), 0);   // mi = mau dau cu o logo
    }
    lv_anim_delete(stars_, nullptr);
    logo_on_ = logo;
    glance_end_ms_ = 0;
    next_glance_ms_ = NowMs() + 3000 + static_cast<int64_t>(esp_random() % 3000);
    PupilShift(0, 0);
    // Anh logo: hien theo bo cuc, tra opa/recolor ve mac dinh (Sleep/Error ap lai ben duoi)
    Show(logo_head_, logo);
    Show(logo_word_, logo && shape != kLookSleep);   // Ngu: nut Play (110..210 x 150..220) nam cho chu -> chi dau cu nham mat
    Show(logo_tag_, logo && look == kLookBoot);
    Show(logo_word_sm_, word_sm_on);
    for (lv_obj_t* img : {logo_head_, logo_word_, logo_tag_, logo_word_sm_}) {
        lv_obj_set_style_image_opa(img, LV_OPA_COVER, 0);
        lv_obj_set_style_image_recolor_opa(img, LV_OPA_TRANSP, 0);
    }
    if (logo && shape == kLookError) {
        for (lv_obj_t* img : {logo_head_, logo_word_}) {
            lv_obj_set_style_image_recolor(img, lv_color_hex(kGrayHex), 0);
            lv_obj_set_style_image_recolor_opa(img, 179, 0);   // 70 %
        }
    }

    for (int i = 0; i < 2; i++) {
        Eye& e = eye_[i];
        const float x = logo ? (i == 0 ? STLAB_LOGO_EYE_X0 : STLAB_LOGO_EYE_X1)
                      : mini ? static_cast<float>(kMiniEyeX[i])
                             : static_cast<float>(kCenterX) + static_cast<float>(kEyeX[i] - kCenterX) * s;
        const float sign = (i == 0) ? -1.0f : 1.0f;   // -1: ra phia ngoai ben trai
        Show(e.ring, logo && open_eye);
        Show(e.ball, open_eye);
        Show(e.pupil, open_eye);
        Show(e.glint, open_eye);
        Show(e.arc, shape == kLookListen);
        Show(e.smile, shape == kLookPraise);
        Show(e.cheek, shape == kLookPraise);
        Show(e.sleep, shape == kLookSleep);

        if (open_eye) {
            const float rx = (shape == kLookSpeak ? kSpeakRx : kEyeR) * s;
            const float ry = (shape == kLookSpeak ? kSpeakRy : kEyeR) * s;
            SetEllipse(e.ball, x, cy, rx, ry, color);
            if (shape == kLookSpeak) {
                SetEllipse(e.pupil, x, cy + kPupilDy * s, kPupilSpeakRx * s, kPupilSpeakRy * s, lv_color_hex(kPupilHex));
            } else {
                SetEllipse(e.pupil, x, cy + kPupilDy * s, kPupilR * s, kPupilR * s, lv_color_hex(kPupilHex));
            }
            SetEllipse(e.glint, x + kGlintDx * s, cy + kGlintDy * s, kGlintR * s, kGlintR * s, lv_color_white());
            if (logo) {
                // vanh kem duoi bong; mi che ca vanh: rong/cao 2 * RING_R + 4, mau dau cu
                const lv_color_t ring_c = (shape == kLookError) ? lv_color_mix(lv_color_hex(kGrayHex), lv_color_hex(STLAB_LOGO_RING_HEX), 128)
                                                                : lv_color_hex(STLAB_LOGO_RING_HEX);
                SetEllipse(e.ring, x, cy, STLAB_LOGO_RING_R, STLAB_LOGO_RING_R, ring_c);
                const int lw = static_cast<int>(lroundf(2 * STLAB_LOGO_RING_R)) + 4;
                lv_obj_set_width(e.lid, lw);
                lv_obj_set_pos(e.lid, static_cast<int>(lroundf(x - STLAB_LOGO_RING_R)) - 2,
                               static_cast<int>(lroundf(cy - STLAB_LOGO_RING_R)) - 2);
                lid_full_[i] = lw;
            } else {
                // Mi: hinh chu nhat mau nen, rong hon mat 4 px moi ben, keo xuong tu dinh mat
                lv_obj_set_width(e.lid, static_cast<int>(lroundf(rx * 2)) + 8);
                lv_obj_set_pos(e.lid, static_cast<int>(lroundf(x - rx)) - 4, static_cast<int>(lroundf(cy - ry)) - 2);
                lid_full_[i] = static_cast<int>(lroundf(ry * 2)) + 4;
            }
        }
        if (shape == kLookListen) {
            const int ring = std::max(4, static_cast<int>(lroundf(static_cast<float>(kRingR) * s)));
            lv_obj_set_size(e.arc, ring * 2, ring * 2);
            lv_obj_set_pos(e.arc, static_cast<int>(lroundf(x)) - ring, static_cast<int>(lroundf(cy)) - ring);
            lv_obj_set_style_arc_width(e.arc, std::max(2, static_cast<int>(lroundf(5.0f * s))), LV_PART_MAIN);
            lv_obj_set_style_arc_color(e.arc, color, LV_PART_MAIN);
            lv_obj_set_style_arc_opa(e.arc, LV_OPA_COVER, LV_PART_MAIN);
        }
        if (shape == kLookPraise) {
            // mat cuoi: cung elip hop (x +/- 62, y - 30 ... y + 70) goc 205 -> 335, day 16
            BuildArcPoints(smile_pts_[i], x, cy + 20 * s, 62 * s, 50 * s, 205, 335);
            lv_line_set_points(e.smile, smile_pts_[i], kArcPts);
            lv_obj_set_style_line_width(e.smile, std::max(4, static_cast<int>(lroundf(16.0f * s))), 0);
            lv_obj_set_style_line_color(e.smile, color, 0);
            lv_obj_set_style_line_rounded(e.smile, false, 0);
            // ma: elip 44 x 24 tam (x ra ngoai 50, y + 52)
            SetEllipse(e.cheek, x + sign * 50 * s, cy + 52 * s, 22 * s, 12 * s, color);
        }
        if (shape == kLookSleep) {
            // mat nham: cung elip hop (x +/- 62, y - 62 ... y + 28) goc 25 -> 155, day 14 (tam y = 130)
            if (logo) {
                // mat nham trong dau cu: cung rx = EYE_R, ry = 0,7 EYE_R, 20 -> 160 do, day 3, mau con ngươi
                BuildArcPoints(sleep_pts_[i], x, cy, STLAB_LOGO_EYE_R, 0.7f * STLAB_LOGO_EYE_R, 20, 160);
                lv_line_set_points(e.sleep, sleep_pts_[i], kArcPts);
                lv_obj_set_style_line_width(e.sleep, 3, 0);
                lv_obj_set_style_line_color(e.sleep, lv_color_hex(kPupilHex), 0);
                lv_obj_set_style_line_opa(e.sleep, LV_OPA_COVER, 0);
            } else {
                BuildArcPoints(sleep_pts_[i], x, cy - 17 * s, 62 * s, 45 * s, 25, 155);
                lv_line_set_points(e.sleep, sleep_pts_[i], kArcPts);
                lv_obj_set_style_line_width(e.sleep, std::max(4, static_cast<int>(lroundf(14.0f * s))), 0);
                lv_obj_set_style_line_color(e.sleep, color, 0);
            }
            lv_obj_set_style_line_rounded(e.sleep, false, 0);
        }
    }
    for (auto* z : zzz_) {
        Show(z, shape == kLookSleep);
        lv_obj_set_style_line_color(z, color, 0);
    }
    Show(stars_, shape == kLookPraise && !mini && !vol_show_);
    Show(wifi_label_, wifi);

    // Dong: tho (cung nghe, mat ngu), con ngươi co gian (noi), quet (nghi), sao nhap nhay (khen)
    switch (shape) {
        case kLookListen:
            StartAnim(anim_host_, [](void* v, int32_t o) {
                auto* self = OwnerOf(v);
                for (auto& e : self->eye_) lv_obj_set_style_arc_opa(e.arc, static_cast<lv_opa_t>(o), LV_PART_MAIN);
            }, 102, 255, 500, 500, LV_ANIM_REPEAT_INFINITE);      // opacity 40 <-> 100 %, chu ky 1 s
            break;
        case kLookSpeak:
            StartAnim(anim_host_, [](void* v, int32_t o) {
                auto* self = OwnerOf(v);
                for (auto& e : self->eye_) {
                    lv_obj_set_style_transform_scale_x(e.pupil, 256 * (1000 + o) / 1000, 0);
                    lv_obj_set_style_transform_scale_y(e.pupil, static_cast<int>(256.0f * kPupilSpeakRy / kPupilSpeakRx) * (1000 + o) / 1000, 0);
                }
            }, -80, 80, 200, 200, LV_ANIM_REPEAT_INFINITE);        // +/- 8 %, chu ky 400 ms
            break;
        case kLookThink:
            PupilShift(0, -14);
            StartAnim(anim_host_, [](void* v, int32_t o) { OwnerOf(v)->PupilShift(static_cast<float>(o), -14); },
                      -14, 14, 1000, 1000, LV_ANIM_REPEAT_INFINITE);   // quet +/- 14 px, chu ky 2 s
            break;
        case kLookError:
            PupilShift(0, logo ? 0.3f * STLAB_LOGO_EYE_R : 16.0f);
            break;
        case kLookPraise:
            star_scale_ = 100;
            StartAnim(stars_, [](void* v, int32_t o) {
                OwnerOf(v)->star_scale_ = o;
                lv_obj_invalidate(static_cast<lv_obj_t*>(v));
            }, 100, 70, 250, 250, 2);                               // nhap nhay 2 lan roi giu 100 %
            break;
        case kLookSleep:
            if (logo) {
                // logo tho: opa anh 64 <-> 102 (25-40 %), chu ky 4 s; "Z" nhay theo
                StartAnim(anim_host_, [](void* v, int32_t o) {
                    auto* self = OwnerOf(v);
                    for (lv_obj_t* img : {self->logo_head_, self->logo_word_}) {
                        lv_obj_set_style_image_opa(img, static_cast<lv_opa_t>(o), 0);
                    }
                    const lv_opa_t zo = static_cast<lv_opa_t>(153 + (o - 64) * 102 / 38);
                    for (auto* z : self->zzz_) lv_obj_set_style_line_opa(z, zo, 0);
                }, 64, 102, 2000, 2000, LV_ANIM_REPEAT_INFINITE);
                break;
            }
            StartAnim(anim_host_, [](void* v, int32_t o) {
                auto* self = OwnerOf(v);
                for (auto& e : self->eye_) lv_obj_set_style_line_opa(e.sleep, static_cast<lv_opa_t>(o), 0);
                for (auto* z : self->zzz_) lv_obj_set_style_line_opa(z, static_cast<lv_opa_t>(o), 0);
            }, 153, 255, 2000, 2000, LV_ANIM_REPEAT_INFINITE);     // opacity 60 <-> 100 %, chu ky 4 s
            break;
        default:
            break;
    }

    // Fade 200 ms: tam phu nen mo dan
    lv_anim_delete(fade_, nullptr);
    lv_obj_move_foreground(fade_);
    if (fade) {
        lv_obj_set_style_bg_opa(fade_, LV_OPA_COVER, 0);
        StartAnim(fade_, [](void* v, int32_t o) { lv_obj_set_style_bg_opa(static_cast<lv_obj_t*>(v), static_cast<lv_opa_t>(o), 0); },
                  255, 0, kFadeMs, 0, 1);
    } else {
        lv_obj_set_style_bg_opa(fade_, LV_OPA_TRANSP, 0);   // thuc day/thu ve da tu muot: khong phu den
    }

    look_ = look;
    next_blink_ms_ = NowMs() + kBlinkMinGapMs + static_cast<int>(esp_random() % (kBlinkMaxGapMs - kBlinkMinGapMs));
    if (ticks_ >= kBacklightWarmupTicks) {
        ApplyBacklight(look);
    }
}

void OwlEyesDisplay::Blink(int total_ms) {
    for (int i = 0; i < 2; i++) {
        lv_obj_t* lid = eye_[i].lid;
        lv_anim_delete(lid, nullptr);
        StartAnim(lid, [](void* v, int32_t h) { lv_obj_set_height(static_cast<lv_obj_t*>(v), h); }, 0, lid_full_[i],
                  total_ms / 2, total_ms / 2, 1);
    }
}

void OwlEyesDisplay::ApplyBacklight(Look look) {
    int pct = STLAB_BL_IDLE;
    switch (look) {
        case kLookListen:
        case kLookSpeak:
        case kLookPraise:
        case kLookThink: pct = STLAB_BL_ACTIVE; break;
        case kLookSleep: pct = STLAB_BL_SLEEP; break;
        case kLookWifi: pct = STLAB_BL_WIFI; break;
        default: pct = STLAB_BL_IDLE; break;
    }
    if (mode_ != kModeEyes) {
        pct = std::max(pct, STLAB_BL_ACTIVE);   // dang co the chu: du sang de doc
    }
    pct = std::min(pct, STLAB_BL_MAX);
    if (pct == last_bl_ || !backlight_setter_) {
        return;
    }
    last_bl_ = pct;
    backlight_setter_(pct);
}

OwlEyesDisplay::Look OwlEyesDisplay::WantedLook() const {
    const int64_t now = NowMs();
    const DeviceState st = Application::GetInstance().GetDeviceState();
    if (st == kDeviceStateWifiConfiguring) {
        return kLookWifi;
    }
    if (sleeping_.load()) {
        return kLookSleep;
    }
    if (now >= praise_from_ms_.load() && now < praise_until_ms_.load()) {
        return kLookPraise;
    }
    if (now < error_until_ms_.load()) {
        return kLookError;
    }
    switch (st) {
        case kDeviceStateListening: return kLookListen;
        case kDeviceStateSpeaking:
        case kDeviceStateNotifying: return kLookSpeak;
        case kDeviceStateStarting:
        case kDeviceStateActivating: return kLookBoot;
        case kDeviceStateConnecting:
        case kDeviceStateUpgrading: return kLookThink;
        case kDeviceStateFatalError: return kLookError;
        default: return kLookIdle;
    }
}

void OwlEyesDisplay::Tick() {
    if (!ui_ready_) {
        return;
    }
    ticks_++;
    const int64_t now = NowMs();
    const int pt = pending_touch_.exchange(-1);   // cham tu PollTouch: xu ly o task LVGL (da giu khoa)
    const bool diag = tap_diag_.exchange(false);
    const bool wake = tap_wake_.exchange(false);
    const char* hit = wake ? "wake" : "eyes";
    if (diag && !wake) {
        hit = ClassifyHit(tap_x_.load(), tap_y_.load());   // phan loai TRUOC khi HandleTouch doi trang thai
    }
    if (pt >= 0) {
        HandleTouch(pt / 1000, pt % 1000);
    }
    if (diag) {
        ESP_LOGI(TAG, "[TAP] %d,%d raw %d,%d z=%d hit=%s", tap_x_.load(), tap_y_.load(), tap_rx_.load(), tap_ry_.load(),
                 tap_z_.load(), hit);
        if (tap_notifier_) {
            tap_notifier_(tap_x_.load(), tap_y_.load(), tap_rx_.load(), tap_ry_.load(), tap_z_.load(), hit);
        }
    }
    Look want = WantedLook();
    if (wake_active_) {
        if (want != wake_target_) {
            ApplyLook(want);   // doi y giua chung: chuyen thang, ApplyLook huy anim cu
        } else if (wake_done_) {
            const bool fwd = wake_forward_;
            wake_active_ = false;
            wake_done_ = false;
            if (fwd) {
                ApplyLook(want, false);   // mat da to: dat bo cuc dich
            }
        }
    } else if (want != look_) {
        const bool big_target = (want == kLookListen || want == kLookSpeak || want == kLookThink);
        if (logo_on_ && (look_ == kLookIdle || look_ == kLookBoot) && big_target) {
            wake_target_ = want;
            wake_forward_ = true;
            StartWake(want, true);
            ApplyBacklight(want);
        } else if (want == kLookIdle && (look_ == kLookListen || look_ == kLookSpeak || look_ == kLookThink) &&
                   !mini_ && !vol_show_ && mode_ == kModeEyes) {
            const Look prev = look_;
            ApplyLook(kLookIdle, false);
            if (logo_on_) {
                wake_target_ = kLookIdle;
                wake_forward_ = false;
                StartWake(prev, false);
            }
        } else {
            ApplyLook(want);
        }
    } else if (ticks_ == kBacklightWarmupTicks) {
        ApplyBacklight(look_);
    }
    if (mode_ != kModeEyes) {
        CardTick(now);
    }
    ControlTick(now);
    const bool can_blink = !wake_active_ && (look_ == kLookIdle || look_ == kLookBoot || look_ == kLookListen ||
                                             look_ == kLookSpeak || look_ == kLookThink);
    int req = blink_ms_req_.exchange(0);
    if (req > 0) {
        Blink(req);
    } else if (now >= next_blink_ms_ && can_blink) {
        Blink(kBlinkMs);
        next_blink_ms_ = now + kBlinkMinGapMs + static_cast<int>(esp_random() % (kBlinkMaxGapMs - kBlinkMinGapMs));
    }
    LogoGlance(now);
}

// Liec: 3 - 6 s doi con ngươi + diem sang 1 trong 3 huong (+-0,3 EYE_R, 0), (0, -0,3 EYE_R), giu 1,2 s roi ve giua
void OwlEyesDisplay::LogoGlance(int64_t now) {
    if (!logo_on_ || wake_active_ || (look_ != kLookIdle && look_ != kLookBoot)) {
        return;
    }
    if (glance_end_ms_ != 0) {
        if (now >= glance_end_ms_) {
            PupilShift(0, 0);
            glance_end_ms_ = 0;
            next_glance_ms_ = now + 3000 + static_cast<int64_t>(esp_random() % 3000);
        }
        return;
    }
    if (now < next_glance_ms_) {
        return;
    }
    const float d = 0.3f * STLAB_LOGO_EYE_R;
    switch (esp_random() % 3) {
        case 0: PupilShift(d, 0); break;
        case 1: PupilShift(-d, 0); break;
        default: PupilShift(0, -d); break;
    }
    glance_end_ms_ = now + 1200;
}

// Thuc day: t 0 -> 1 mat tu cho trong dau cu ra mat to cua look dich; t 1 -> 0 la thu ve. Dau cu/chu/vanh mo dan.
void OwlEyesDisplay::StartWake(Look color_look, bool forward) {
    lv_anim_delete(logo_head_, nullptr);
    wake_c0_ = lv_color_hex(kBlueHex);
    wake_c1_ = LookColor(color_look);
    wake_active_ = true;
    wake_done_ = false;
    glance_end_ms_ = 0;
    PupilShift(0, 0);
    lv_anim_t a;
    lv_anim_init(&a);
    lv_anim_set_var(&a, logo_head_);
    lv_anim_set_exec_cb(&a, [](void* v, int32_t o) { OwnerOf(v)->WakeStep(static_cast<float>(o) / 1000.0f); });
    lv_anim_set_values(&a, forward ? 0 : 1000, forward ? 1000 : 0);
    lv_anim_set_duration(&a, STLAB_LOGO_WAKE_MS);
    lv_anim_set_path_cb(&a, lv_anim_path_ease_in_out);
    lv_anim_set_completed_cb(&a, [](lv_anim_t* an) { OwnerOf(an->var)->wake_done_ = true; });
    lv_anim_start(&a);
}

void OwlEyesDisplay::WakeStep(float t) {
    const float s0 = STLAB_LOGO_EYE_SCALE;
    const float s = s0 + (kMainScale - s0) * t;
    const float lx[2] = {STLAB_LOGO_EYE_X0, STLAB_LOGO_EYE_X1};
    const lv_color_t c = lv_color_mix(wake_c1_, wake_c0_, static_cast<uint8_t>(t * 255.0f));
    const float fade_k = std::clamp(1.0f - t * static_cast<float>(STLAB_LOGO_WAKE_MS) / static_cast<float>(STLAB_LOGO_FADE_MS), 0.0f, 1.0f);
    const lv_opa_t op = static_cast<lv_opa_t>(255.0f * fade_k);
    for (int i = 0; i < 2; i++) {
        Eye& e = eye_[i];
        const float bx = static_cast<float>(kCenterX) + static_cast<float>(kEyeX[i] - kCenterX) * kMainScale;
        const float x = lx[i] + (bx - lx[i]) * t;
        const float cy = STLAB_LOGO_EYE_Y + (static_cast<float>(kMainEyeY) - STLAB_LOGO_EYE_Y) * t;
        SetEllipse(e.ball, x, cy, kEyeR * s, kEyeR * s, c);
        SetEllipse(e.pupil, x, cy + kPupilDy * s, kPupilR * s, kPupilR * s, lv_color_hex(kPupilHex));
        SetEllipse(e.glint, x + kGlintDx * s, cy + kGlintDy * s, kGlintR * s, kGlintR * s, lv_color_white());
        const float rr = STLAB_LOGO_RING_R * s / s0;
        SetEllipse(e.ring, x, cy, rr, rr, lv_color_hex(STLAB_LOGO_RING_HEX));
        lv_obj_set_style_bg_opa(e.ring, op, 0);
    }
    for (lv_obj_t* img : {logo_head_, logo_word_, logo_tag_}) {
        lv_obj_set_style_image_opa(img, op, 0);
    }
}

void OwlEyesDisplay::SetEmotion(const char* emotion) {
    if (emotion == nullptr) {
        return;
    }
    static const char* const kPraise[] = {"happy", "laughing", "loving", "funny", "winking",
                                          "cool", "delicious", "kissy", "confident"};
    for (const char* name : kPraise) {
        if (strcmp(emotion, name) == 0) {
            const int64_t now = NowMs();
            praise_from_ms_ = now;
            praise_until_ms_ = now + kPraiseMs;
            return;
        }
    }
}

void OwlEyesDisplay::SetStatus(const char* status) {
    if (status != nullptr && strcmp(status, Lang::Strings::ERROR) == 0) {
        error_until_ms_ = NowMs() + kErrorHoldMs;
    }
}

void OwlEyesDisplay::SetChatMessage(const char* role, const char* content) {
    (void)role;
    if (content == nullptr || content[0] == '\0' || wifi_label_ == nullptr) {
        return;
    }
    if (Application::GetInstance().GetDeviceState() != kDeviceStateWifiConfiguring) {
        return;   // be khong doc chu: chi giu huong dan cai Wi-Fi cho nguoi lon
    }
    DisplayLockGuard lock(this);
    lv_label_set_text(wifi_label_, content);
}

void OwlEyesDisplay::ClearChatMessages() {
    // Khong co khung chat tren man: nhan nay duoc bo qua co chu y
    ESP_LOGD(TAG, "ClearChatMessages: man chi co mat");
}

void OwlEyesDisplay::ShowNotification(const char* notification, int duration_ms) {
    (void)duration_ms;
    if (notification == nullptr || wifi_label_ == nullptr) {
        return;
    }
    // Chi hien khi dang cai Wi-Fi (thong bao "vao che do cai Wi-Fi"); chu cu duoc thay khi co huong dan day du
    const DeviceState st = Application::GetInstance().GetDeviceState();
    if (st == kDeviceStateWifiConfiguring || st == kDeviceStateStarting) {
        DisplayLockGuard lock(this);
        lv_label_set_text(wifi_label_, notification);
    }
}

void OwlEyesDisplay::ShowNotification(const std::string& notification, int duration_ms) {
    ShowNotification(notification.c_str(), duration_ms);
}

void OwlEyesDisplay::SetPowerSaveMode(bool on) {
    sleeping_ = on;
}

void OwlEyesDisplay::UpdateStatusBar(bool update_all) {
    (void)update_all;   // khong co thanh trang thai
}

void OwlEyesDisplay::SetTheme(Theme* theme) {
    // KHONG goi LcdDisplay::SetTheme: no dat style cho mute/battery/network label + o chat ma lop mat khong tao (EXCVADDR 0x28).
    // Phai gan lai phong MOI cho o chu Wi-Fi ngay day: LvglDisplay::SetTextFont giai phong phong cu sau khi goi SetTheme,
    // o chu (ke ca dang an) van duoc LVGL tinh kich thuoc -> con tro phong treo -> Cache error (2026-11-28).
    // lvgl_port_lock la khoa long nhau -> lay lai khoa o day an toan ca khi SetTextFont dang giu.
    DisplayLockGuard lock(this);
    current_theme_ = theme;
    auto* t = static_cast<LvglTheme*>(theme);
    if (wifi_label_ != nullptr && t != nullptr && t->text_font() != nullptr && t->text_font()->font() != nullptr) {
        lv_obj_set_style_text_font(wifi_label_, t->text_font()->font(), 0);
    }
}

void OwlEyesDisplay::SetPreviewImage(std::unique_ptr<LvglImage> image) {
    image.reset();   // khong hien anh xem truoc tren mat
}

void OwlEyesDisplay::SetHideSubtitle(bool hide) {
    (void)hide;      // khong co phu de
}

// ---------------- Cam ung XPT2046 ----------------

void OwlEyesDisplay::EnableTap(spi_host_device_t host, std::function<void()> on_tap) {
    on_tap_ = std::move(on_tap);
    // T_IRQ keo len: chua cam man thi chan noi, khong "cham ma"
    gpio_config_t irq = {};
    irq.pin_bit_mask = 1ULL << TOUCH_IRQ_PIN;
    irq.mode = GPIO_MODE_INPUT;
    irq.pull_up_en = GPIO_PULLUP_ENABLE;
    gpio_config(&irq);

    esp_lcd_panel_io_handle_t io = nullptr;
    esp_lcd_panel_io_spi_config_t io_cfg = ESP_LCD_TOUCH_IO_SPI_XPT2046_CONFIG(TOUCH_CS_PIN);
    io_cfg.pclk_hz = TOUCH_SPI_HZ;
    esp_err_t err = esp_lcd_new_panel_io_spi(host, &io_cfg, &io);
    if (err != ESP_OK) {
        ESP_LOGW(TAG, "XPT2046 io loi %s - bo qua cam ung", esp_err_to_name(err));
        return;
    }
    esp_lcd_touch_config_t cfg = {};
    // Toa do tho 0..4095 (khong swap/mirror o driver); PollTouch tu doi sang pixel man theo TOUCH_SWAP_XY/MIRROR_X/MIRROR_Y
    cfg.x_max = 4095;
    cfg.y_max = 4095;
    cfg.rst_gpio_num = GPIO_NUM_NC;
    cfg.int_gpio_num = GPIO_NUM_NC;   // IRQ doc tay trong PollTouch (muc thap = dang cham)
    err = esp_lcd_touch_new_spi_xpt2046(io, &cfg, &touch_);
    if (err != ESP_OK) {
        ESP_LOGW(TAG, "XPT2046 loi %s - bo qua cam ung", esp_err_to_name(err));
        touch_ = nullptr;
        return;
    }
    esp_timer_create_args_t args = {};
    args.callback = [](void* arg) { static_cast<OwlEyesDisplay*>(arg)->PollTouch(); };
    args.arg = this;
    args.dispatch_method = ESP_TIMER_TASK;
    args.name = "owl_touch";
    if (esp_timer_create(&args, &touch_timer_) == ESP_OK) {
        esp_timer_start_periodic(touch_timer_, kTouchPollMs * 1000);
        ESP_LOGI(TAG, "XPT2046 san sang (doc moi %d ms)", kTouchPollMs);
    }
}

// Loc cham ma: T_IRQ phai o muc thap + doc duoc toa do + 2 lan doc lien tiep lech <= 30 px
void OwlEyesDisplay::PollTouch() {
    if (touch_ == nullptr) {
        return;
    }
    // Nha tay: 3 lan doc (~90 ms) khong thay cham moi tinh la nha (giu nut ngu 2 s can biet con cham hay khong)
    auto released = [this]() {
        touch_hits_ = 0;
        if (++release_polls_ >= 3) {
            touch_now_ = -1;
        }
    };
    if (gpio_get_level(TOUCH_IRQ_PIN) != 0) {
        released();
        return;
    }
    if (esp_lcd_touch_read_data(touch_) != ESP_OK) {
        released();
        return;
    }
    esp_lcd_touch_point_data_t pt[1] = {};
    uint8_t count = 0;
    if (esp_lcd_touch_get_data(touch_, pt, &count, 1) != ESP_OK || count == 0) {
        released();
        return;
    }
    release_polls_ = 0;
    // hieu chinh: truc tho -> pixel man (320 x 240)
    // chuan hoa theo TOUCH_RAW_*_MIN/MAX (mac dinh 0/4095), roi swap/mirror
    const float fa = std::clamp((static_cast<float>(pt[0].x) - static_cast<float>(TOUCH_RAW_X_MIN)) /
                                    static_cast<float>(TOUCH_RAW_X_MAX - TOUCH_RAW_X_MIN),
                                0.0f, 1.0f);
    const float fb = std::clamp((static_cast<float>(pt[0].y) - static_cast<float>(TOUCH_RAW_Y_MIN)) /
                                    static_cast<float>(TOUCH_RAW_Y_MAX - TOUCH_RAW_Y_MIN),
                                0.0f, 1.0f);
    float u = TOUCH_SWAP_XY ? fb : fa;
    float v = TOUCH_SWAP_XY ? fa : fb;
    if (TOUCH_MIRROR_X) u = 1.0f - u;
    if (TOUCH_MIRROR_Y) v = 1.0f - v;
    const int tx = std::clamp(static_cast<int>(u * static_cast<float>(width_)), 0, width_ - 1);
    const int ty = std::clamp(static_cast<int>(v * static_cast<float>(height_)), 0, height_ - 1);
    if (touch_hits_ > 0 && (std::abs(tx - last_x_) > kTouchMaxJumpPx || std::abs(ty - last_y_) > kTouchMaxJumpPx)) {
        touch_hits_ = 0;
    }
    last_x_ = tx;
    last_y_ = ty;
    if (++touch_hits_ < 2) {
        return;
    }
    touch_hits_ = 0;
    touch_now_ = tx * 1000 + ty;   // dang cham (cho giu nut ngu)
    const int64_t now = NowMs();
    if (now - last_tap_ms_.load() < STLAB_TOUCH_DEBOUNCE_MS) {
        return;   // 1 lan cham / 300 ms (truoc 2.5.2.13: 400 ms)
    }
    last_tap_ms_ = now;
    // chan doan [TAP]: chi ghi bien atomic, Tick() moi gui (khong goi mang tu task esp_timer)
    tap_x_ = tx;
    tap_y_ = ty;
    tap_rx_ = static_cast<int>(pt[0].x);
    tap_ry_ = static_cast<int>(pt[0].y);
    tap_z_ = static_cast<int>(pt[0].strength);
    if (on_tap_) {
        on_tap_();
    }
    if (sleeping_.load()) {
        sleeping_ = false;   // dang ngu: cham bat ky dau = bat phien (nhu nut noi tren dau), do board lam
        tap_wake_ = true;
        tap_diag_ = true;
        if (wake_cb_) {
            wake_cb_();
        }
        return;
    }
    tap_diag_ = true;
    // Moi xu ly con lai (nut, the chu, mat cuoi) lam trong Tick() o task LVGL: KHONG goi LVGL o day (task esp_timer stack nho)
    pending_touch_ = tx * 1000 + ty;
}

// Cham vao vung mat (khong phai nut/the): nham 300 ms roi mat cuoi Khen 600 ms
void OwlEyesDisplay::EyeTap(int64_t now) {
    const DeviceState st = Application::GetInstance().GetDeviceState();
    if (st == kDeviceStateIdle || st == kDeviceStateListening) {
        praise_from_ms_ = now + kTapBlinkMs;
        praise_until_ms_ = now + kTapPraiseMs;
        blink_ms_req_ = kTapBlinkMs;
    } else {
        // Dang noi (hoac nghi...): chi chop mat, khong lam gian doan
        blink_ms_req_ = kBlinkMs;
    }
}

// ---------------- The chu viet (spec-literacy.md muc 1) ----------------

namespace {
lv_obj_t* Box(lv_obj_t* parent, int x, int y, int w, int h) {
    lv_obj_t* o = lv_obj_create(parent);
    lv_obj_remove_style_all(o);
    lv_obj_remove_flag(o, static_cast<lv_obj_flag_t>(LV_OBJ_FLAG_CLICKABLE | LV_OBJ_FLAG_SCROLLABLE));
    lv_obj_set_pos(o, x, y);
    lv_obj_set_size(o, w, h);
    return o;
}

// Chi giu a-z, khoang trang, '-', dau nhay don; chu thuong; gop khoang trang
const size_t kMaxWordLen = 24;
std::string CleanWord(const std::string& in) {
    std::string out;
    for (char c : in) {
        if (c >= 'A' && c <= 'Z') {
            c = static_cast<char>(c - 'A' + 'a');
        }
        const bool ok = (c >= 'a' && c <= 'z') || c == '-' || c == '\'';
        if (out.size() >= kMaxWordLen) {
            break;   // chan tu qua dai (moi chu cai = 1-2 doi tuong LVGL, ton RAM noi)
        }
        if (ok) {
            out.push_back(c);
        } else if (c == ' ' && !out.empty() && out.back() != ' ') {
            out.push_back(' ');
        }
    }
    while (!out.empty() && out.back() == ' ') {
        out.pop_back();
    }
    return out;
}

int TextWidth(const lv_font_t* f, const std::string& t) {
    int w = 0;
    for (size_t i = 0; i < t.size(); i++) {
        const uint32_t next = (i + 1 < t.size()) ? static_cast<uint8_t>(t[i + 1]) : 0;
        w += lv_font_get_glyph_width(f, static_cast<uint8_t>(t[i]), next);
    }
    return w;
}

void DrawStar(lv_layer_t* layer, float cx, float cy, float r, lv_color_t color) {
    float vx[8], vy[8];
    for (int k = 0; k < 8; k++) {
        const float rad = (k % 2 == 0) ? r : r * 0.35f;
        const float ang = static_cast<float>(M_PI) * static_cast<float>(k) / 4.0f;
        vx[k] = cx + rad * sinf(ang);
        vy[k] = cy - rad * cosf(ang);
    }
    for (int k = 0; k < 8; k++) {
        lv_draw_triangle_dsc_t dsc;
        lv_draw_triangle_dsc_init(&dsc);
        dsc.color = color;
        dsc.opa = LV_OPA_COVER;
        dsc.p[0].x = static_cast<lv_value_precise_t>(cx);
        dsc.p[0].y = static_cast<lv_value_precise_t>(cy);
        dsc.p[1].x = static_cast<lv_value_precise_t>(vx[k]);
        dsc.p[1].y = static_cast<lv_value_precise_t>(vy[k]);
        dsc.p[2].x = static_cast<lv_value_precise_t>(vx[(k + 1) % 8]);
        dsc.p[2].y = static_cast<lv_value_precise_t>(vy[(k + 1) % 8]);
        lv_draw_triangle(layer, &dsc);
    }
}

void DrawTri(lv_layer_t* layer, int x0, int y0, int x1, int y1, int x2, int y2, lv_color_t color) {
    lv_draw_triangle_dsc_t dsc;
    lv_draw_triangle_dsc_init(&dsc);
    dsc.color = color;
    dsc.opa = LV_OPA_COVER;
    dsc.p[0].x = x0;
    dsc.p[0].y = y0;
    dsc.p[1].x = x1;
    dsc.p[1].y = y1;
    dsc.p[2].x = x2;
    dsc.p[2].y = y2;
    lv_draw_triangle(layer, &dsc);
}
}  // namespace

bool OwlEyesDisplay::CanShowCard() const {
    if (!ui_ready_ || sleeping_.load() || look_ == kLookWifi || ov_.load() != kOvNone) {
        return false;
    }
    return Application::GetInstance().GetDeviceState() != kDeviceStateWifiConfiguring;
}

void OwlEyesDisplay::FreePics() {
    for (int k = 0; k < pic_n_; k++) {
        lv_image_cache_drop(&pic_dsc_[k]);   // dia chi dsc duoc dung lai cho hinh khac: bo cache theo con tro
        if (pic_buf_[k] != nullptr) {
            heap_caps_free(pic_buf_[k]);
            pic_buf_[k] = nullptr;
        }
    }
    pic_n_ = 0;
}

void OwlEyesDisplay::ClearCardObjects() {
    if (card_layer_ == nullptr) {
        return;
    }
    lv_obj_clean(card_layer_);
    for (int k = 0; k < pic_n_; k++) {   // giong FreePics (gate check_literacy doc nguyen van trong ham nay)
        lv_image_cache_drop(&pic_dsc_[k]);
        if (pic_buf_[k] != nullptr) {
            heap_caps_free(pic_buf_[k]);
            pic_buf_[k] = nullptr;
        }
    }
    pic_n_ = 0;
    lesson_card_ = nullptr;
    lesson_band_ = nullptr;
    sent_under_ = nullptr;
    sent_words_.clear();
    hits_.clear();
    letters_.clear();
    star_pts_.clear();
    word_bg_ = nullptr;
    icon_ = nullptr;
    card_stars_ = nullptr;
}

void OwlEyesDisplay::BeginCard(Mode mode, int timeout_ms) {
    ClearCardObjects();
    const bool entering = (mode_ == kModeEyes);
    mode_ = mode;
    card_timeout_ms_ = timeout_ms;
    card_deadline_ms_ = NowMs() + timeout_ms;
    reading_ = false;
    pick_done_ = false;
    Show(card_layer_, true);
    if (entering) {
        mini_ = true;
        ApplyLook(look_);   // mat thu nho o dai tren
    }
}

void OwlEyesDisplay::ClearCard() {
    if (card_layer_ == nullptr) {
        return;
    }
    DisplayLockGuard lock(this);
    if (mode_ == kModeEyes) {
        return;
    }
    ClearCardObjects();
    Show(card_layer_, false);
    mode_ = kModeEyes;
    mini_ = false;
    ApplyLook(look_);
}

// Hinh Twemoji RGB565A8 (.bin: lv_image_header_t 12 byte + RGB565 + A8) trong phan vung assets (GetAssetData, mmap).
// Chep phan diem anh vao PSRAM (<= 15,6 KB/hinh, toi da 4): con tro mmap + 2 byte "ZZ" co the le 2 byte, LVGL doc 16 bit.
bool OwlEyesDisplay::AddPic(lv_obj_t* parent, const std::string& word, int cx, int cy, int px) {
    if (pic_n_ >= 4) {
        return false;
    }
    std::string name = word;
    std::replace(name.begin(), name.end(), ' ', '_');
    name += ".bin";
    void* ptr = nullptr;
    size_t size = 0;
    if (!Assets::GetInstance().GetAssetData(name, ptr, size) || ptr == nullptr || size < sizeof(lv_image_header_t)) {
        return false;
    }
    lv_image_header_t hd;
    memcpy(&hd, ptr, sizeof(hd));
    if (hd.magic != kLvImageMagic || hd.cf != kLvCfRgb565a8 || hd.w == 0 || hd.h == 0 || hd.w > 128 || hd.h > 128) {
        ESP_LOGW(TAG, "hinh %s sai dinh dang", name.c_str());
        return false;
    }
    const size_t pix = static_cast<size_t>(hd.w) * hd.h * 3;   // RGB565 (2 byte) + A8 (1 byte)
    if (size < sizeof(hd) + pix) {
        return false;
    }
    void* buf = heap_caps_malloc(pix, MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT);
    if (buf == nullptr && pix <= 20000) {   // PSRAM het: chi cho phep RAM noi cho hinh nho, khong an het heap noi
        buf = heap_caps_malloc(pix, MALLOC_CAP_8BIT);
    }
    if (buf == nullptr) {
        return false;
    }
    memcpy(buf, static_cast<const uint8_t*>(ptr) + sizeof(hd), pix);
    const int k = pic_n_++;
    pic_buf_[k] = buf;
    pic_dsc_[k] = {};
    pic_dsc_[k].header = hd;
    pic_dsc_[k].data_size = static_cast<uint32_t>(pix);
    pic_dsc_[k].data = static_cast<const uint8_t*>(buf);
    OwlPicCreate(parent, &pic_dsc_[k], cx, cy, px);
    return true;
}

lv_obj_t* OwlEyesDisplay::AddCardBg(lv_obj_t* group, int w, int h, uint32_t fill, uint32_t border, int border_w) {
    lv_obj_t* o = Box(group, 0, 0, w, h);
    lv_obj_set_style_radius(o, kCardRadius, 0);
    lv_obj_set_style_bg_color(o, lv_color_hex(fill), 0);
    lv_obj_set_style_bg_opa(o, LV_OPA_COVER, 0);
    lv_obj_set_style_border_color(o, lv_color_hex(border), 0);
    lv_obj_set_style_border_width(o, border_w, 0);
    lv_obj_set_style_border_opa(o, LV_OPA_COVER, 0);
    return o;
}

// Chu thuong, tung chu cai 1 nhan (de to mau chu dau + gach chan vang chay theo tieng). Qua rong -> co 34 -> tach 2 dong.
std::vector<OwlEyesDisplay::Letter> OwlEyesDisplay::BuildText(lv_obj_t* parent, const std::string& text, int cx, int cy,
                                                              const lv_font_t* font, int max_w, lv_color_t first,
                                                              lv_color_t rest, bool underline) {
    std::vector<Letter> out;
    const lv_font_t* f = font;
    if (TextWidth(f, text) > max_w && f == &andika_bold_52) {
        f = &andika_bold_34;
    }
    std::vector<std::string> lines{text};
    if (TextWidth(f, text) > max_w) {
        int best = -1;
        int best_w = 1 << 30;
        for (size_t i = 0; i < text.size(); i++) {
            if (text[i] != ' ') {
                continue;
            }
            const int w = std::max(TextWidth(f, text.substr(0, i)), TextWidth(f, text.substr(i + 1)));
            if (w < best_w) {
                best_w = w;
                best = static_cast<int>(i);
            }
        }
        if (best >= 0) {
            lines = {text.substr(0, best), text.substr(best + 1)};
        }
    }
    const int lh = f->line_height;
    const int asc = lh - f->base_line;
    const int n = static_cast<int>(lines.size());
    bool first_done = false;
    for (int li = 0; li < n; li++) {
        const std::string& ln = lines[li];
        const int ytop = cy - (n * lh) / 2 + li * lh;
        int x = cx - TextWidth(f, ln) / 2;
        for (size_t i = 0; i < ln.size(); i++) {
            const uint32_t next = (i + 1 < ln.size()) ? static_cast<uint8_t>(ln[i + 1]) : 0;
            const int adv = lv_font_get_glyph_width(f, static_cast<uint8_t>(ln[i]), next);
            if (ln[i] != ' ') {
                Letter L;
                L.label = lv_label_create(parent);
                const char one[2] = {ln[i], '\0'};
                lv_label_set_text(L.label, one);
                lv_obj_set_style_text_font(L.label, f, 0);
                lv_obj_set_style_text_color(L.label, first_done ? rest : first, 0);
                lv_obj_set_pos(L.label, x, ytop);
                first_done = true;
                if (underline) {
                    L.under = Box(parent, x, ytop + asc + 4, std::max(adv, 4), 5);
                    lv_obj_set_style_radius(L.under, 3, 0);
                    lv_obj_set_style_bg_color(L.under, lv_color_hex(kYellowHex), 0);
                    lv_obj_set_style_bg_opa(L.under, LV_OPA_COVER, 0);
                    lv_obj_add_flag(L.under, LV_OBJ_FLAG_HIDDEN);
                }
                out.push_back(L);
            }
            x += adv;
        }
    }
    return out;
}

void OwlEyesDisplay::SetCardStars(const std::vector<StarPt>& pts) {
    star_pts_ = pts;
    if (card_stars_ == nullptr) {
        card_stars_ = Box(card_layer_, 0, 0, width_, height_);
        lv_obj_add_event_cb(
            card_stars_,
            [](lv_event_t* ev) {
                auto* self = static_cast<OwlEyesDisplay*>(lv_event_get_user_data(ev));
                lv_layer_t* layer = lv_event_get_layer(ev);
                for (const auto& st : self->star_pts_) {
                    DrawStar(layer, st.x, st.y, st.r, lv_color_hex(kYellowHex));
                }
            },
            LV_EVENT_DRAW_MAIN, this);
    }
    lv_obj_invalidate(card_stars_);
}

// ---- Man BAI HOC DOC (spec-lesson-screen.md): the tu tren, dai cau karaoke duoi, bo cuc co dinh ca buoi ----

namespace {
// Kieu dai cau: co cau = nen kem, khong vien; trong = khung vien mo (cau qua dai / chua co cau)
void StyleBand(lv_obj_t* band, bool filled) {
    lv_obj_set_style_radius(band, 14, 0);
    lv_obj_set_style_bg_color(band, lv_color_hex(kCardHex), 0);
    lv_obj_set_style_bg_opa(band, filled ? LV_OPA_COVER : LV_OPA_TRANSP, 0);
    lv_obj_set_style_border_color(band, lv_color_hex(kBandLineHex), 0);
    lv_obj_set_style_border_width(band, filled ? 0 : 2, 0);
    lv_obj_set_style_border_opa(band, LV_OPA_COVER, 0);
}

struct SentLayout {
    const lv_font_t* font = nullptr;
    int lines = 1;
    int split = 0;   // 2 dong: so tu o dong 1
};

int LineWidth(const lv_font_t* f, const std::vector<std::string>& w, size_t a, size_t b) {
    int t = 0;
    for (size_t i = a; i < b; i++) {
        t += TextWidth(f, w[i]);
        if (i + 1 < b) {
            t += TextWidth(f, " ");
        }
    }
    return t;
}

// Co theo so tu (mockup: 1 dong co lon nhat vua kSentW, khong vua thi 2 dong can bang co 34). false = khong vua (bo cau)
bool LayoutSentence(const std::vector<std::string>& w, SentLayout& out) {
    const lv_font_t* big[2] = {&andika_bold_52, &andika_bold_42};
    for (const lv_font_t* f : big) {
        if (LineWidth(f, w, 0, w.size()) <= kSentW) {
            out.font = f;
            out.lines = 1;
            return true;
        }
    }
    const lv_font_t* f = &andika_bold_34;
    int best = -1;
    int best_w = 1 << 30;
    for (size_t i = 1; i < w.size(); i++) {
        const int m = std::max(LineWidth(f, w, 0, i), LineWidth(f, w, i, w.size()));
        if (m < best_w) {
            best_w = m;
            best = static_cast<int>(i);
        }
    }
    if (best < 0 || best_w > kSentW) {
        return false;
    }
    out.font = f;
    out.lines = 2;
    out.split = best;
    return true;
}

// Bo '-' va dau nhay o hai dau tu (tu cham duoc: a-z, '-' ' o giua)
std::string TrimWord(std::string c) {
    while (!c.empty() && (c.front() == '-' || c.front() == '\'')) {
        c.erase(c.begin());
    }
    while (!c.empty() && (c.back() == '-' || c.back() == '\'')) {
        c.pop_back();
    }
    return c;
}
}  // namespace

// Dung (hoac dung lai tai cho) the tu cua man bai hoc: hinh Twemoji + chu Andika 52 (chu dau cam). Ben goi giu khoa LVGL.
void OwlEyesDisplay::BuildLessonCard(const std::string& word) {
    lv_obj_clean(lesson_card_);
    FreePics();
    letters_.clear();
    hits_.clear();
    card_word_ = word;
    word_bg_ = AddCardBg(lesson_card_, kCardW, kCardH, kCardHex, kYellowHex, reading_ ? 4 : 0);
    const bool pic = AddPic(lesson_card_, word, kCardW / 2, 23, 34);
    letters_ = BuildText(lesson_card_, word, kCardW / 2, pic ? 66 : kCardH / 2, &andika_bold_52, 280,
                         lv_color_hex(kOrangeHex), lv_color_hex(kInkHex), false);
    Hit h;
    h.x0 = kCardX;
    h.y0 = kCardY;
    h.x1 = kCardX + kCardW;
    h.y1 = kCardY + kCardH;
    h.word = word;
    h.group = lesson_card_;
    h.bg = word_bg_;
    hits_.push_back(h);
}

void OwlEyesDisplay::ClearSentence() {
    if (lesson_band_ == nullptr) {
        return;
    }
    lv_obj_clean(lesson_band_);
    sent_words_.clear();
    sent_under_ = nullptr;
    StyleBand(lesson_band_, false);
}

// A. The tu (bo cuc bai hoc): the + dai cau trong. Cung tu dang hien -> khong dung lai (khong nhay)
void OwlEyesDisplay::ShowWordCard(const std::string& word_in) {
    const std::string word = CleanWord(word_in);
    if (word.empty() || !CanShowCard()) {
        return;
    }
    DisplayLockGuard lock(this);
    if (mode_ == kModeWord && lesson_card_ != nullptr) {
        card_deadline_ms_ = NowMs() + card_timeout_ms_;
        if (word != card_word_) {
            BuildLessonCard(word);   // tu moi: doi the tai cho, dai cau ve khung trong cho cau moi
            ClearSentence();
        }
        return;
    }
    BeginCard(kModeWord, kWordTimeoutMs);
    lesson_card_ = Box(card_layer_, kCardX, kCardY, kCardW, kCardH);
    lesson_band_ = Box(card_layer_, kBandX, kBandY, kBandW, kBandH);
    StyleBand(lesson_band_, false);
    BuildLessonCard(word);
}

// Dat cau o dai duoi (moi tu mau "chua doc"). Cau sai/qua 6 tu/khong vua -> bo cau, dai trong, the giu.
void OwlEyesDisplay::ShowSentence(const std::string& text, const std::string& word) {
    if (!ui_ready_) {
        return;
    }
    DisplayLockGuard lock(this);
    const std::string w = CleanWord(word);
    if (mode_ != kModeWord || lesson_card_ == nullptr) {
        if (w.empty() || !CanShowCard()) {
            return;
        }
        ShowWordCard(w);
        if (mode_ != kModeWord || lesson_card_ == nullptr) {
            return;
        }
    } else {
        card_deadline_ms_ = NowMs() + card_timeout_ms_;
        if (!w.empty() && w != card_word_) {
            BuildLessonCard(w);
        }
    }
    ClearSentence();
    // Kiem tra ky tu (a-z A-Z ' - , . ! ? va cach) + tach tu; sai -> bo cau
    std::vector<std::string> words;
    bool ok = !text.empty() && text.size() <= kMaxSentenceChars;
    std::string cur;
    for (size_t i = 0; ok && i <= text.size(); i++) {
        const char c = i < text.size() ? text[i] : ' ';
        const bool letter = (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z');
        const bool punct = c == '\'' || c == '-' || c == ',' || c == '.' || c == '!' || c == '?';
        if (c == ' ') {
            if (!cur.empty()) {
                words.push_back(cur);
                cur.clear();
            }
        } else if (letter || punct) {
            cur.push_back(c);
        } else {
            ok = false;
        }
    }
    if (!ok || words.empty() || words.size() > kMaxSentenceWords) {
        return;
    }
    SentLayout lay;
    if (!LayoutSentence(words, lay)) {
        return;
    }
    StyleBand(lesson_band_, true);
    const lv_font_t* f = lay.font;
    const int lh = f->line_height;
    const int pitch = lay.lines > 1 ? lh * 92 / 100 : lh;
    const int sp = TextWidth(f, " ");
    for (int li = 0; li < lay.lines; li++) {
        const size_t a = (li == 0) ? 0 : static_cast<size_t>(lay.split);
        const size_t b = (lay.lines == 1) ? words.size() : (li == 0 ? static_cast<size_t>(lay.split) : words.size());
        int x = kBandW / 2 - LineWidth(f, words, a, b) / 2;
        const int ytop = kBandH / 2 + (li * 2 - (lay.lines - 1)) * pitch / 2 - lh / 2;
        const int hit_y0 = (lay.lines == 1 || li == 0) ? kBandY : kBandY + kBandH / 2;
        const int hit_y1 = (lay.lines == 1 || li == 1) ? kBandY + kBandH : kBandY + kBandH / 2;
        for (size_t i = a; i < b; i++) {
            SentWord sw;
            sw.label = lv_label_create(lesson_band_);
            lv_label_set_text(sw.label, words[i].c_str());
            lv_obj_set_style_text_font(sw.label, f, 0);
            lv_obj_set_style_text_color(sw.label, lv_color_hex(kUnreadHex), 0);
            lv_obj_set_pos(sw.label, x, ytop);
            const int tw = TextWidth(f, words[i]);
            sw.x0 = kBandX + x - sp / 2;
            sw.x1 = kBandX + x + tw + sp / 2;
            sw.y0 = hit_y0;
            sw.y1 = hit_y1;
            sw.ul_x = x;
            sw.ul_y = ytop + lh - f->base_line + 2;
            sw.ul_w = tw;
            sw.text = TrimWord(CleanWord(words[i]));
            sent_words_.push_back(sw);
            x += tw + sp;
        }
    }
    sent_under_ = Box(lesson_band_, 0, 0, 10, 4);
    lv_obj_set_style_radius(sent_under_, 2, 0);
    lv_obj_set_style_bg_color(sent_under_, lv_color_hex(kYellowHex), 0);
    lv_obj_set_style_bg_opa(sent_under_, LV_OPA_COVER, 0);
    lv_obj_add_flag(sent_under_, LV_OBJ_FLAG_HIDDEN);
}

// Tu `index` = dang doc (cam + gach chan vang), < index = da doc (muc), > index = chua doc (xam). -1 = doc xong.
// CHI doi mau chu + dich gach chan: khong tao/xoa doi tuong, khong ve lai bo cuc.
void OwlEyesDisplay::SentenceMark(int index) {
    DisplayLockGuard lock(this);
    if (sent_words_.empty() || mode_ != kModeWord) {
        return;
    }
    const int n = static_cast<int>(sent_words_.size());
    for (int i = 0; i < n; i++) {
        const uint32_t col = (index < 0 || i < index) ? kInkHex : (i == index ? kOrangeHex : kUnreadHex);
        lv_obj_set_style_text_color(sent_words_[i].label, lv_color_hex(col), 0);
    }
    if (sent_under_ != nullptr) {
        if (index >= 0 && index < n) {
            lv_obj_set_size(sent_under_, sent_words_[index].ul_w, 4);
            lv_obj_set_pos(sent_under_, sent_words_[index].ul_x, sent_words_[index].ul_y);
            Show(sent_under_, true);
        } else {
            Show(sent_under_, false);
        }
    }
    card_deadline_ms_ = NowMs() + card_timeout_ms_;
}

// B. Chon 1 trong 2 theo loi co: vi tri trai/phai ngau nhien
void OwlEyesDisplay::ShowPickCards(const std::string& target_in, const std::string& other_in) {
    const std::string target = CleanWord(target_in);
    const std::string other = CleanWord(other_in);
    if (target.empty() || other.empty() || !CanShowCard()) {
        return;
    }
    DisplayLockGuard lock(this);
    BeginCard(kModePick, kPickTimeoutMs);
    const bool target_left = (esp_random() & 1) != 0;
    for (int i = 0; i < 2; i++) {
        const bool is_target = ((i == 0) == target_left);
        const std::string& w = is_target ? target : other;
        const int x0 = (i == 0) ? 10 : 166;
        lv_obj_t* group = Box(card_layer_, x0, 52, 144, 180);
        lv_obj_t* bg = AddCardBg(group, 144, 180, kCardHex, kYellowHex, 0);
        const bool pic = AddPic(group, w, 72, 66, 60);
        BuildText(group, w, 72, pic ? 144 : 90, pic ? &andika_bold_34 : &andika_bold_52, 124, lv_color_hex(kOrangeHex),
                  lv_color_hex(kInkHex), false);
        Hit h;
        h.x0 = x0;
        h.y0 = 52;
        h.x1 = x0 + 144;
        h.y1 = 232;
        h.word = w;
        h.target = is_target;
        h.group = group;
        h.bg = bg;
        hits_.push_back(h);
    }
}

// C. Chu cai dau (be > 3 tuoi): cham chu -> "c says /k/ ... cat"
void OwlEyesDisplay::ShowLetterCard(const std::string& word_in) {
    const std::string word = CleanWord(word_in);
    if (word.empty() || !CanShowCard()) {
        return;
    }
    DisplayLockGuard lock(this);
    BeginCard(kModeLetter, kWordTimeoutMs);
    card_word_ = word;
    lv_obj_t* g1 = Box(card_layer_, 18, 52, 144, 180);
    lv_obj_t* bg1 = AddCardBg(g1, 144, 180, kCardHex, kOrangeHex, 4);
    BuildText(g1, word.substr(0, 1), 72, 84, &andika_bold_120, 130, lv_color_hex(kOrangeHex), lv_color_hex(kOrangeHex),
              false);
    Hit h;
    h.x0 = 18;
    h.y0 = 52;
    h.x1 = 162;
    h.y1 = 232;
    h.word = word;
    h.group = g1;
    h.bg = bg1;
    hits_.push_back(h);

    lv_obj_t* g2 = Box(card_layer_, 172, 52, 130, 180);
    AddCardBg(g2, 130, 180, kCardHex, kYellowHex, 0);
    const bool pic = AddPic(g2, word, 65, 60, 54);
    BuildText(g2, word, 65, pic ? 138 : 90, pic ? &andika_bold_34 : &andika_bold_52, 118, lv_color_hex(kOrangeHex),
              lv_color_hex(kInkHex), false);
}

// D. Sticker cuoi buoi: toi da 3 tu, cham tung cai de nghe lai
void OwlEyesDisplay::ShowStickers(const std::vector<std::string>& words_in) {
    std::vector<std::string> words;
    for (const auto& w : words_in) {
        const std::string c = CleanWord(w);
        if (!c.empty() && words.size() < 3) {
            words.push_back(c);
        }
    }
    if (words.empty() || !CanShowCard()) {
        return;
    }
    DisplayLockGuard lock(this);
    BeginCard(kModeSticker, kWordTimeoutMs);
    const int n = static_cast<int>(words.size());
    for (int i = 0; i < n; i++) {
        const int cx = static_cast<int>(
            lroundf(160.0f + (static_cast<float>(i) - static_cast<float>(n - 1) / 2.0f) * 102.0f));
        lv_obj_t* group = Box(card_layer_, cx - 51, 60, 102, 160);
        lv_obj_t* disc = Box(group, 5, 6, 92, 92);
        lv_obj_set_style_radius(disc, LV_RADIUS_CIRCLE, 0);
        lv_obj_set_style_bg_color(disc, lv_color_hex(kCardHex), 0);
        lv_obj_set_style_bg_opa(disc, LV_OPA_COVER, 0);
        lv_obj_set_style_border_color(disc, lv_color_hex(kYellowHex), 0);
        lv_obj_set_style_border_width(disc, 4, 0);
        lv_obj_set_style_border_opa(disc, LV_OPA_COVER, 0);
        const bool pic = AddPic(group, words[i], 51, 52, 50);
        BuildText(group, words[i], 51, pic ? 130 : 52, &andika_bold_34, 98, lv_color_hex(kOrangeHex), lv_color_white(),
                  false);
        Hit h;
        h.x0 = cx - 51;
        h.y0 = 60;
        h.x1 = cx + 51;
        h.y1 = 220;
        h.word = words[i];
        h.group = group;
        h.bg = disc;
        hits_.push_back(h);
    }
    SetCardStars({{160, 222, 9}, {40, 224, 6}, {282, 222, 7}});
    const int64_t now = NowMs();   // mat cuoi trong luc hien sticker
    praise_from_ms_ = now;
    praise_until_ms_ = now + kPraiseMs;
}

void OwlEyesDisplay::FlashBorder(lv_obj_t* bg, int base_w) {
    lv_anim_delete(bg, nullptr);
    lv_obj_set_style_border_width(bg, base_w, 0);
    StartAnim(bg, [](void* v, int32_t o) { lv_obj_set_style_border_width(static_cast<lv_obj_t*>(v), o, 0); }, base_w,
              base_w + 5, 120, 120, 1);
}

// Rung +/- 6 px trong 300 ms (2 dao dong) roi ve vi tri cu
void OwlEyesDisplay::Shake(lv_obj_t* group) {
    lv_anim_delete(group, nullptr);
    lv_anim_t a;
    lv_anim_init(&a);
    lv_anim_set_var(&a, group);
    lv_anim_set_exec_cb(&a, [](void* v, int32_t o) {
        const float ph = static_cast<float>(o) * 4.0f * static_cast<float>(M_PI) / static_cast<float>(kShakeMs);
        lv_obj_set_style_translate_x(static_cast<lv_obj_t*>(v), static_cast<int>(lroundf(kShakePx * sinf(ph))), 0);
    });
    lv_anim_set_values(&a, 0, kShakeMs);
    lv_anim_set_duration(&a, kShakeMs);
    lv_anim_start(&a);
}

void OwlEyesDisplay::Notify(const char* screen, const std::string& word, int correct) {
    if (notifier_) {
        notifier_(screen, word, correct);
    }
}

void OwlEyesDisplay::HandleCardTouch(int x, int y) {
    DisplayLockGuard lock(this);
    if (mode_ == kModeEyes) {
        return;
    }
    const int64_t now = NowMs();
    card_deadline_ms_ = now + card_timeout_ms_;   // cham = con tuong tac, giu the
    for (auto& h : hits_) {
        if (x < h.x0 || x >= h.x1 || y < h.y0 || y >= h.y1) {
            continue;
        }
        switch (mode_) {
            case kModeWord:
                FlashBorder(h.bg, reading_ ? 4 : 0);
                Notify("word", h.word, -1);
                break;
            case kModeLetter:
                FlashBorder(h.bg, 4);
                Notify("letter", h.word, -1);
                break;
            case kModeSticker:
                FlashBorder(h.bg, 4);
                Notify("sticker", h.word, -1);
                break;
            case kModePick:
                if (pick_done_) {
                    break;
                }
                if (h.target) {
                    pick_done_ = true;
                    lv_anim_delete(h.bg, nullptr);
                    lv_obj_set_style_border_color(h.bg, lv_color_hex(kGreenHex), 0);
                    lv_obj_set_style_border_width(h.bg, 6, 0);
                    for (auto& o : hits_) {
                        if (&o == &h) {
                            continue;
                        }
                        lv_obj_set_style_bg_color(o.bg, lv_color_hex(kDimHex), 0);   // the kia mo
                        const uint32_t n = lv_obj_get_child_count(o.group);
                        for (uint32_t i = 0; i < n; i++) {
                            lv_obj_t* c = lv_obj_get_child(o.group, static_cast<int32_t>(i));
                            if (lv_obj_check_type(c, &lv_label_class)) {
                                lv_obj_set_style_text_color(c, lv_color_hex(kDimInkHex), 0);
                            }
                        }
                    }
                    // sao quanh the dung (mockup: the dung ben trai; ben phai thi lat ngang)
                    const bool left = (h.x0 < 160);
                    auto fx = [left](float v) { return left ? v : 320.0f - v; };
                    SetCardStars({{fx(30), 62, 12}, {fx(140), 70, 9}, {fx(120), 222, 8}});
                    praise_from_ms_ = now;
                    praise_until_ms_ = now + kPraiseMs;   // mat nho cuoi
                    card_deadline_ms_ = now + kWordTimeoutMs;
                    Notify("pick", h.word, 1);
                } else {
                    Shake(h.group);
                    Notify("pick", h.word, 0);
                }
                break;
            default:
                break;
        }
        return;
    }
}

void OwlEyesDisplay::CardTick(int64_t now) {
    // Dang trong phien (nghe/noi/ket noi): the giu toi khi tu moi thay hoac phien ket thuc, khong nhay ve mat giua 2 tu
    const DeviceState st = Application::GetInstance().GetDeviceState();
    if (st == kDeviceStateListening || st == kDeviceStateSpeaking || st == kDeviceStateConnecting) {
        card_deadline_ms_ = now + card_timeout_ms_;
    }
    if (sleeping_.load() || look_ == kLookWifi || now >= card_deadline_ms_) {
        ClearCard();
        return;
    }
    if (mode_ != kModeWord || word_bg_ == nullptr) {
        return;
    }
    // Co dang noi (Speaking): vien vang + loa 2 song + gach chan chay ~220 ms / chu
    const bool speaking = Application::GetInstance().GetDeviceState() == kDeviceStateSpeaking;
    if (speaking != reading_) {
        reading_ = speaking;
        if (speaking) {
            reading_start_ms_ = now;
        }
        lv_anim_delete(word_bg_, nullptr);
        lv_obj_set_style_border_width(word_bg_, speaking ? 4 : 0, 0);
        if (icon_ != nullptr) {
            lv_obj_invalidate(icon_);
        }
    }
    const int hi = reading_ ? static_cast<int>((now - reading_start_ms_) / kUnderlineMsPerLetter) : 0;
    for (size_t i = 0; i < letters_.size(); i++) {
        if (letters_[i].under != nullptr) {
            Show(letters_[i].under, static_cast<int>(i) < hi);
        }
    }
}

// ---------------- Nut dieu khien tren man (mockup design/make_screen_controls.py, Tuan duyet 2026-11-29) ----------------
// Quy tac: PollTouch (esp_timer) chi ghi toa do; moi xu ly cham + ve LVGL nam o Tick() (task LVGL). Chi ve lai khi doi trang thai.

namespace {
const uint32_t kBtnHex = 0x1E2A40;       // nen nut
const uint32_t kBtnOnHex = 0x2C3D5E;     // nut dang cham
const uint32_t kSegOffHex = 0x2A3448;    // vach tat
const uint32_t kYesHex = 0x24543A;       // nut dong y
const uint32_t kNoHex = 0x5A2A2A;        // nut thoi
const uint32_t kCloseHex = 0x8FA3BF;
const int kVolShowMs = 1500;             // vach to hien 1,5 s
const int kFlashMs = 150;
const int kConfirmMs = 10000;            // hoi qua/lui bai: 10 s khong chon thi dong
const int kTopicsMs = 20000;
const int kIdArrowRight = 100;           // ma hinh ve ngoai nut
const int kIdArrowLeft = 101;
const int kIdSpeaker = 102;              // nut loa nho (bai hoc doc) + bieu tuong giua lop am luong
const int kIdPopMinus = 103;             // nut to giam am luong (lop am luong)
const int kIdPopPlus = 104;

struct Zone {
    int x0, y0, x1, y1;
};
// Vung cham >= nut mockup (be 2-5 tuoi cham to tay)
const Zone kZoneFull[6] = {{0, 0, 68, 72},      {0, 168, 68, 240},   {252, 0, 320, 66},
                           {252, 66, 320, 128}, {252, 128, 320, 180}, {252, 180, 320, 240}};   // vol+, vol-, next, topic, prev, sleep
const Zone kZoneCompact[2] = {{0, 0, 56, 60}, {0, 180, 56, 240}};                              // the chu hien: chi am luong
const Zone kZoneYes = {60, 150, 164, 240};
const Zone kZoneNo = {164, 150, 268, 240};
const Zone kZoneClose = {270, 0, 320, 38};
// Man bai hoc doc: nut loa goc tren trai (mockup Z_SPK 6,4,46,40 -> vung cham to hon) + 2 nut to cua lop am luong (112 px)
const Zone kZoneSpk = {0, 0, 58, 46};
const Zone kZonePopMinus = {20, 76, 140, 196};
const Zone kZonePopPlus = {180, 76, 300, 196};

bool In(const Zone& z, int x, int y) { return x >= z.x0 && x < z.x1 && y >= z.y0 && y < z.y1; }

const char* const kTopicName[6] = {"hello", "family", "colours", "animals", "food", "outside"};   // gui ve may chu
const char* const kTopicLabel[6] = {"Hello", "Family", "Colours", "Animals", "Food", "Outside"};
const char* const kTopicPic[6] = {"hello", "family", "red", "dog", "apple", "tree"};            // Twemoji co san trong assets

void DrawBar(lv_layer_t* layer, int x0, int y0, int x1, int y1, int radius, lv_color_t col) {
    lv_draw_rect_dsc_t r;
    lv_draw_rect_dsc_init(&r);
    r.bg_color = col;
    r.bg_opa = LV_OPA_COVER;
    r.radius = radius;
    lv_area_t a;
    a.x1 = x0;
    a.y1 = y0;
    a.x2 = x1;
    a.y2 = y1;
    lv_draw_rect(layer, &r, &a);
}

void DrawStroke(lv_layer_t* layer, int x0, int y0, int x1, int y1, int w, lv_color_t col) {
    lv_draw_line_dsc_t d;
    lv_draw_line_dsc_init(&d);
    d.p1.x = static_cast<lv_value_precise_t>(x0);
    d.p1.y = static_cast<lv_value_precise_t>(y0);
    d.p2.x = static_cast<lv_value_precise_t>(x1);
    d.p2.y = static_cast<lv_value_precise_t>(y1);
    d.color = col;
    d.width = w;
    d.opa = LV_OPA_COVER;
    d.round_start = 1;
    d.round_end = 1;
    lv_draw_line(layer, &d);
}

// Ve bieu tuong theo ma nut (user_data cua doi tuong). Tam = giua doi tuong.
void CtlIconCb(lv_event_t* ev) {
    lv_obj_t* o = lv_event_get_target_obj(ev);
    lv_layer_t* layer = lv_event_get_layer(ev);
    lv_area_t a;
    lv_obj_get_coords(o, &a);
    const int w = a.x2 - a.x1 + 1;
    const int h = a.y2 - a.y1 + 1;
    const int cx = a.x1 + w / 2;
    const int cy = a.y1 + h / 2;
    const int id = static_cast<int>(reinterpret_cast<intptr_t>(lv_obj_get_user_data(o)));
    const lv_color_t white = lv_color_white();
    switch (id) {
        case 0:    // vol +
        case 1: {  // vol -
            const int sx = a.x1 + w * 32 / 100 - 6;   // loa nho ben trai
            DrawTri(layer, sx, cy - 5, sx + 6, cy - 5, sx + 6, cy + 5, white);
            DrawTri(layer, sx, cy - 5, sx + 6, cy + 5, sx, cy + 5, white);
            DrawTri(layer, sx + 6, cy - 5, sx + 14, cy - 12, sx + 14, cy + 12, white);
            DrawTri(layer, sx + 6, cy - 5, sx + 14, cy + 12, sx + 6, cy + 5, white);
            const int px = a.x1 + w * 72 / 100;       // dau +/- to ben phai (be phan biet bang dau)
            DrawBar(layer, px - 9, cy - 3, px + 9, cy + 3, 3, white);
            if (id == 0) {
                DrawBar(layer, px - 3, cy - 9, px + 3, cy + 9, 3, white);
            }
            break;
        }
        case 2:    // qua bai: tam giac phai + vach
            DrawTri(layer, cx - 10, cy - 12, cx - 10, cy + 12, cx + 6, cy, white);
            DrawBar(layer, cx + 9, cy - 12, cx + 13, cy + 12, 2, white);
            break;
        case 4:    // lui bai
            DrawTri(layer, cx + 10, cy - 12, cx + 10, cy + 12, cx - 6, cy, white);
            DrawBar(layer, cx - 13, cy - 12, cx - 9, cy + 12, 2, white);
            break;
        case 3:    // chu de: 4 o vuong (sach/luoi)
            for (int i = 0; i < 4; i++) {
                const int x0 = cx - 14 + (i % 2) * 16;
                const int y0 = cy - 14 + (i / 2) * 16;
                DrawBar(layer, x0, y0, x0 + 11, y0 + 11, 3, white);
            }
            break;
        case 5: {  // ngu: trang khuyet
            DrawBar(layer, cx - 11, cy - 11, cx + 9, cy + 9, LV_RADIUS_CIRCLE, white);
            DrawBar(layer, cx - 3, cy - 15, cx + 15, cy + 3, LV_RADIUS_CIRCLE, lv_obj_get_style_bg_color(o, LV_PART_MAIN));
            break;
        }
        case 6:    // Play to
            DrawTri(layer, cx - 12, cy - 18, cx - 12, cy + 18, cx + 18, cy, white);
            break;
        case 7:    // dong y: dau tick
            DrawStroke(layer, cx - 15, cy + 1, cx - 5, cy + 11, 8, white);
            DrawStroke(layer, cx - 5, cy + 11, cx + 15, cy - 11, 8, white);
            break;
        case 8:    // thoi: dau X
            DrawStroke(layer, cx - 12, cy - 12, cx + 12, cy + 12, 8, white);
            DrawStroke(layer, cx - 12, cy + 12, cx + 12, cy - 12, 8, white);
            break;
        case 9:    // dong luoi chu de
            DrawStroke(layer, cx - 7, cy - 7, cx + 7, cy + 7, 3, lv_color_hex(kCloseHex));
            DrawStroke(layer, cx - 7, cy + 7, cx + 7, cy - 7, 3, lv_color_hex(kCloseHex));
            break;
        case kIdSpeaker: {   // loa + song (trang)
            const int sx = cx - 12;
            DrawTri(layer, sx, cy - 5, sx + 6, cy - 5, sx + 6, cy + 5, white);
            DrawTri(layer, sx, cy - 5, sx + 6, cy + 5, sx, cy + 5, white);
            DrawTri(layer, sx + 6, cy - 5, sx + 14, cy - 11, sx + 14, cy + 11, white);
            DrawTri(layer, sx + 6, cy - 5, sx + 14, cy + 11, sx + 6, cy + 5, white);
            for (int i = 0; i < 2; i++) {
                lv_draw_arc_dsc_t arc;
                lv_draw_arc_dsc_init(&arc);
                arc.color = white;
                arc.width = 3;
                arc.center.x = sx + 14;
                arc.center.y = cy;
                arc.radius = static_cast<uint16_t>(9 + 7 * i);
                arc.start_angle = 320;
                arc.end_angle = 40;
                lv_draw_arc(layer, &arc);
            }
            break;
        }
        case kIdPopMinus:
        case kIdPopPlus:   // dau -/+ to (mockup: 56 x 14 px)
            DrawBar(layer, cx - 28, cy - 7, cx + 28, cy + 7, 7, white);
            if (id == kIdPopPlus) {
                DrawBar(layer, cx - 7, cy - 28, cx + 7, cy + 28, 7, white);
            }
            break;
        case kIdArrowRight:
            DrawTri(layer, cx - 11, cy - 13, cx - 11, cy + 13, cx + 11, cy, lv_color_hex(kOrangeHex));
            break;
        case kIdArrowLeft:
            DrawTri(layer, cx + 11, cy - 13, cx + 11, cy + 13, cx - 11, cy, lv_color_hex(kOrangeHex));
            break;
        default:
            break;
    }
}

lv_obj_t* MakeBtn(lv_obj_t* parent, int id, int x, int y, int w, int h, uint32_t fill) {
    lv_obj_t* o = Box(parent, x, y, w, h);
    lv_obj_set_style_radius(o, 14, 0);
    lv_obj_set_style_bg_color(o, lv_color_hex(fill), 0);
    lv_obj_set_style_bg_opa(o, LV_OPA_COVER, 0);
    lv_obj_set_user_data(o, reinterpret_cast<void*>(static_cast<intptr_t>(id)));
    lv_obj_add_event_cb(o, CtlIconCb, LV_EVENT_DRAW_MAIN, nullptr);
    return o;
}

const uint32_t kSegHex[5] = {0x5BD27A, 0x5BD27A, 0xFFC83D, 0xFFC83D, 0xFF8A3D};   // xanh, xanh, vang, vang, cam (tran)
}  // namespace

void OwlEyesDisplay::BuildControls() {
    ctl_layer_ = lv_obj_create(scene_);
    lv_obj_remove_style_all(ctl_layer_);
    lv_obj_set_size(ctl_layer_, width_, height_);
    lv_obj_set_pos(ctl_layer_, 0, 0);
    lv_obj_remove_flag(ctl_layer_, static_cast<lv_obj_flag_t>(LV_OBJ_FLAG_CLICKABLE | LV_OBJ_FLAG_SCROLLABLE));

    for (int i = 0; i < 6; i++) {   // vol+, vol-, next, topic, prev, sleep (vi tri/kich thuoc dat o ApplyControls)
        ctl_btn_[i] = MakeBtn(ctl_layer_, i, 0, 0, 56, 56, kBtnHex);
        Show(ctl_btn_[i], false);
    }
    ctl_btn_[kCtlPlay] = MakeBtn(ctl_layer_, kCtlPlay, 110, 150, 100, 70, kYesHex);
    Show(ctl_btn_[kCtlPlay], false);
    for (int i = 0; i < 5; i++) {   // vach muc nho: x 28, rong 10, cao 16, cach 3, day y 164
        vol_seg_[i] = Box(ctl_layer_, 28, 148 - i * 19, 10, 16);
        lv_obj_set_style_radius(vol_seg_[i], 3, 0);
        lv_obj_set_style_bg_opa(vol_seg_[i], LV_OPA_COVER, 0);
        lv_obj_set_style_bg_color(vol_seg_[i], lv_color_hex(kSegOffHex), 0);
        Show(vol_seg_[i], false);
    }
    // vach to giua man (mockup: x 149, y 120, rong 22, cao ~100)
    volbig_ = Box(ctl_layer_, 149, 120, 22, 100);
    for (int i = 0; i < 5; i++) {
        volbig_seg_[i] = Box(volbig_, 0, 80 - i * 20, 22, 16);
        lv_obj_set_style_radius(volbig_seg_[i], 3, 0);
        lv_obj_set_style_bg_opa(volbig_seg_[i], LV_OPA_COVER, 0);
        lv_obj_set_style_bg_color(volbig_seg_[i], lv_color_hex(kSegOffHex), 0);
    }
    Show(volbig_, false);
    max_label_ = lv_label_create(ctl_layer_);
    lv_label_set_text(max_label_, "MAX");
    lv_obj_set_style_text_font(max_label_, &lv_font_montserrat_14, 0);
    lv_obj_set_style_text_color(max_label_, lv_color_hex(kOrangeHex), 0);
    lv_obj_set_pos(max_label_, 182, 162);
    lv_obj_add_flag(max_label_, LV_OBJ_FLAG_HIDDEN);
    // vong chay khi giu nut ngu (tam 286, 209; r 32)
    hold_arc_ = lv_arc_create(ctl_layer_);
    lv_obj_remove_flag(hold_arc_, static_cast<lv_obj_flag_t>(LV_OBJ_FLAG_CLICKABLE | LV_OBJ_FLAG_SCROLLABLE));
    lv_obj_remove_style(hold_arc_, nullptr, LV_PART_KNOB);
    lv_obj_set_size(hold_arc_, 64, 64);
    lv_obj_set_pos(hold_arc_, 254, 177);
    lv_obj_set_style_bg_opa(hold_arc_, LV_OPA_TRANSP, 0);
    lv_obj_set_style_border_width(hold_arc_, 0, 0);
    lv_obj_set_style_pad_all(hold_arc_, 0, 0);
    lv_arc_set_rotation(hold_arc_, 270);
    lv_arc_set_bg_angles(hold_arc_, 0, 360);
    lv_arc_set_range(hold_arc_, 0, 100);
    lv_arc_set_value(hold_arc_, 0);
    lv_obj_set_style_arc_opa(hold_arc_, LV_OPA_TRANSP, LV_PART_MAIN);
    lv_obj_set_style_arc_width(hold_arc_, 5, LV_PART_INDICATOR);
    lv_obj_set_style_arc_color(hold_arc_, lv_color_hex(kPinkHex), LV_PART_INDICATOR);
    lv_obj_set_style_arc_rounded(hold_arc_, false, LV_PART_INDICATOR);
    lv_obj_add_flag(hold_arc_, LV_OBJ_FLAG_HIDDEN);

    // Man bai hoc doc: lop am luong (nut to +/-, vach 5 muc, thanh dem 3 s) + nut loa nho goc tren trai
    vol_pop_ = Box(ctl_layer_, 0, 0, width_, height_);
    lv_obj_t* panel = Box(vol_pop_, 10, 48, 300, 184);
    lv_obj_set_style_radius(panel, 16, 0);
    lv_obj_set_style_bg_color(panel, lv_color_hex(kBtnHex), 0);
    lv_obj_set_style_bg_opa(panel, LV_OPA_COVER, 0);
    lv_obj_set_style_border_color(panel, lv_color_hex(kYellowHex), 0);
    lv_obj_set_style_border_width(panel, 3, 0);
    lv_obj_set_style_border_opa(panel, LV_OPA_COVER, 0);
    vol_pop_btn_[0] = MakeBtn(vol_pop_, kIdPopMinus, 24, 80, 112, 112, kBtnOnHex);
    vol_pop_btn_[1] = MakeBtn(vol_pop_, kIdPopPlus, 184, 80, 112, 112, kBtnOnHex);
    lv_obj_set_style_radius(vol_pop_btn_[0], 20, 0);
    lv_obj_set_style_radius(vol_pop_btn_[1], 20, 0);
    for (int i = 0; i < 5; i++) {   // vach 5 muc giua 2 nut: cao 14 + 10 * i
        const int hh = 14 + 10 * i;
        vol_pop_seg_[i] = Box(vol_pop_, 148 + i * 5, 170 - hh / 2, 3, hh);
        lv_obj_set_style_radius(vol_pop_seg_[i], 1, 0);
        lv_obj_set_style_bg_opa(vol_pop_seg_[i], LV_OPA_COVER, 0);
        lv_obj_set_style_bg_color(vol_pop_seg_[i], lv_color_hex(kSegOffHex), 0);
    }
    lv_obj_t* pop_icon = Box(vol_pop_, 140, 92, 40, 40);
    lv_obj_set_user_data(pop_icon, reinterpret_cast<void*>(static_cast<intptr_t>(kIdSpeaker)));
    lv_obj_add_event_cb(pop_icon, CtlIconCb, LV_EVENT_DRAW_MAIN, nullptr);
    lv_obj_t* track = Box(vol_pop_, 40, 212, 240, 8);
    lv_obj_set_style_radius(track, 4, 0);
    lv_obj_set_style_bg_color(track, lv_color_hex(kSegOffHex), 0);
    lv_obj_set_style_bg_opa(track, LV_OPA_COVER, 0);
    vol_pop_bar_ = Box(vol_pop_, 40, 212, 240, 8);
    lv_obj_set_style_radius(vol_pop_bar_, 4, 0);
    lv_obj_set_style_bg_color(vol_pop_bar_, lv_color_hex(kYellowHex), 0);
    lv_obj_set_style_bg_opa(vol_pop_bar_, LV_OPA_COVER, 0);
    Show(vol_pop_, false);
    spk_btn_ = MakeBtn(ctl_layer_, kIdSpeaker, 6, 4, 40, 36, kBtnHex);
    Show(spk_btn_, false);

    // lop hop thoai (hoi qua/lui bai, luoi chu de): tren cung, trong suot
    ov_layer_ = lv_obj_create(scene_);
    lv_obj_remove_style_all(ov_layer_);
    lv_obj_set_size(ov_layer_, width_, height_);
    lv_obj_set_pos(ov_layer_, 0, 0);
    lv_obj_remove_flag(ov_layer_, static_cast<lv_obj_flag_t>(LV_OBJ_FLAG_CLICKABLE | LV_OBJ_FLAG_SCROLLABLE));
    lv_obj_add_flag(ov_layer_, LV_OBJ_FLAG_HIDDEN);
}

void OwlEyesDisplay::SetVolSegs(lv_obj_t* const* segs, int level) {
    DisplayLockGuard lock(this);
    // 5 vach chia deu tren 0..STLAB_MAX_VOLUME (2.5.2.14: tran 80 -> moi vach 16; level > 0 luon sang it nhat 1 vach)
    int on = (level * 5 + STLAB_MAX_VOLUME / 2) / STLAB_MAX_VOLUME;
    if (level > 0 && on == 0) {
        on = 1;
    }
    on = std::clamp(on, 0, 5);
    for (int i = 0; i < 5; i++) {
        if (segs[i] != nullptr) {
            lv_obj_set_style_bg_color(segs[i], lv_color_hex(i < on ? kSegHex[i] : kSegOffHex), 0);
        }
    }
}

// state: Full = du nut; Compact = chi 2 nut am luong (dang hien the chu); Asleep = nut Play; Hidden = Wi-Fi / hop thoai
void OwlEyesDisplay::ApplyControls(int state) {
    DisplayLockGuard lock(this);
    ctl_state_ = state;
    const bool full = (state == kCtlFull);
    const bool compact = (state == kCtlCompact);
    static const int kFullGeo[6][4] = {{6, 8, 56, 56},    {6, 176, 56, 56},  {258, 8, 56, 56},
                                       {258, 70, 56, 56}, {258, 132, 56, 40}, {258, 186, 56, 46}};
    static const int kCompactGeo[2][4] = {{4, 8, 44, 44}, {4, 188, 44, 44}};
    for (int i = 0; i < 6; i++) {
        const bool vis = full || (compact && i < 2);
        Show(ctl_btn_[i], vis);
        if (vis) {
            const int* g = compact ? kCompactGeo[i] : kFullGeo[i];
            lv_obj_set_pos(ctl_btn_[i], g[0], g[1]);
            lv_obj_set_size(ctl_btn_[i], g[2], g[3]);
            lv_obj_set_style_bg_color(ctl_btn_[i], lv_color_hex(kBtnHex), 0);
        }
    }
    Show(ctl_btn_[kCtlPlay], state == kCtlAsleep);
    Show(spk_btn_, state == kCtlLesson);   // bai hoc doc: chi 1 nut loa nho, khong ve cot am luong
    if (state != kCtlLesson) {
        HideVolPop();
    }
    for (int i = 0; i < 5; i++) {
        Show(vol_seg_[i], full);
    }
    if (!full && vol_show_) {
        HideVolOverlay();
    }
    if (!full) {
        CancelHold();
    }
    flash_btn_ = -1;
}

void OwlEyesDisplay::FlashButton(int id) {
    DisplayLockGuard lock(this);
    if (id < 0 || id >= kCtlCount || ctl_btn_[id] == nullptr) {
        return;
    }
    lv_obj_set_style_bg_color(ctl_btn_[id], lv_color_hex(kBtnOnHex), 0);
    flash_btn_ = id;
    flash_until_ms_ = NowMs() + kFlashMs;
}

void OwlEyesDisplay::SendControl(const char* action, const char* arg, int level) {
    if (control_notifier_) {
        control_notifier_(action, arg != nullptr ? arg : "", level);
    }
}

// Cham +/-: moi lan STLAB_VOL_STEP (10) tren thang 0..STLAB_MAX_VOLUME (50). Ap ngay tren bo + bao may chu.
void OwlEyesDisplay::ChangeVolume(int delta) {
    DisplayLockGuard lock(this);
    if (!get_volume_ || !set_volume_) {
        return;
    }
    const int cur = std::clamp(get_volume_(), 0, STLAB_MAX_VOLUME);
    FlashButton(delta > 0 ? kCtlVolUp : kCtlVolDown);
    if (delta > 0 && cur >= STLAB_MAX_VOLUME) {
        ShowVolOverlay(cur, true);   // dang o tran: khong to them, vach cam nhay + MAX
        TouchVolPop(cur);
        return;
    }
    const int nv = std::clamp(cur + delta, 0, STLAB_MAX_VOLUME);
    if (nv != cur) {
        set_volume_(nv);
        vol_shown_ = nv;
        SetVolSegs(vol_seg_, nv);
        SendControl("volume", "", nv);
    }
    ShowVolOverlay(nv, false);
    TouchVolPop(nv);
}

// ---- Lop am luong cua man bai hoc doc: cham nut loa -> hien 3 s, cham +/- thi tinh lai 3 s ----
void OwlEyesDisplay::ShowVolPop() {
    DisplayLockGuard lock(this);
    if (vol_pop_ == nullptr) {
        return;
    }
    const int level = get_volume_ ? std::clamp(get_volume_(), 0, STLAB_MAX_VOLUME) : 0;
    SetVolSegs(vol_pop_seg_, level);
    lv_obj_set_width(vol_pop_bar_, 240);
    Show(vol_pop_, true);
    vol_pop_on_ = true;
    vol_pop_until_ms_ = NowMs() + kVolPopMs;
    lv_obj_set_style_bg_color(spk_btn_, lv_color_hex(kBtnOnHex), 0);
    lv_obj_set_style_border_color(spk_btn_, lv_color_hex(kYellowHex), 0);
    lv_obj_set_style_border_width(spk_btn_, 2, 0);
    lv_obj_set_style_border_opa(spk_btn_, LV_OPA_COVER, 0);
}

void OwlEyesDisplay::HideVolPop() {
    DisplayLockGuard lock(this);
    vol_pop_on_ = false;
    if (vol_pop_ != nullptr) {
        Show(vol_pop_, false);
    }
    if (spk_btn_ != nullptr) {
        lv_obj_set_style_bg_color(spk_btn_, lv_color_hex(kBtnHex), 0);
        lv_obj_set_style_border_width(spk_btn_, 0, 0);
    }
}

void OwlEyesDisplay::TouchVolPop(int level) {
    if (!vol_pop_on_) {
        return;
    }
    SetVolSegs(vol_pop_seg_, level);
    vol_pop_until_ms_ = NowMs() + kVolPopMs;
}

// Cham trong man bai hoc doc (che do the tu): nut loa -> lop am luong; tu trong cau -> thong bao; con lai -> the.
// Tra true neu da xu ly (khong chuyen tiep cho the).
bool OwlEyesDisplay::HandleLessonTouch(int x, int y) {
    DisplayLockGuard lock(this);
    if (mode_ != kModeWord || ctl_state_ != kCtlLesson) {
        return false;
    }
    const int64_t now = NowMs();
    card_deadline_ms_ = now + card_timeout_ms_;
    if (vol_pop_on_) {
        if (In(kZoneSpk, x, y)) {
            HideVolPop();
        } else if (In(kZonePopMinus, x, y)) {
            ChangeVolume(-STLAB_VOL_STEP);
        } else if (In(kZonePopPlus, x, y)) {
            ChangeVolume(STLAB_VOL_STEP);
        } else {
            vol_pop_until_ms_ = now + kVolPopMs;
        }
        return true;
    }
    if (In(kZoneSpk, x, y)) {
        ShowVolPop();
        return true;
    }
    for (const auto& sw : sent_words_) {
        if (x >= sw.x0 && x < sw.x1 && y >= sw.y0 && y < sw.y1) {
            if (!sw.text.empty()) {
                Notify("word", sw.text, -1);
            }
            return true;
        }
    }
    return false;
}

void OwlEyesDisplay::ShowVolOverlay(int level, bool at_max) {
    DisplayLockGuard lock(this);
    if (mode_ != kModeEyes || ctl_state_ != kCtlFull) {
        return;   // dang the chu: chi doi vach nho/nut, khong che the
    }
    const int64_t now = NowMs();
    SetVolSegs(volbig_seg_, level);
    lv_anim_delete(volbig_, nullptr);
    lv_obj_set_style_opa(volbig_, LV_OPA_COVER, 0);
    Show(volbig_, true);
    Show(max_label_, at_max);
    if (at_max) {
        StartAnim(volbig_, [](void* v, int32_t o) { lv_obj_set_style_opa(static_cast<lv_obj_t*>(v), static_cast<lv_opa_t>(o), 0); },
                  255, 70, 150, 150, 3);   // nhay cam
    }
    vol_until_ms_ = now + kVolShowMs;
    praise_from_ms_ = now;
    praise_until_ms_ = now + kVolShowMs;   // mat cuoi
    if (!vol_show_) {
        vol_show_ = true;
        ApplyLook(look_);   // mat nho len tren
    }
}

void OwlEyesDisplay::HideVolOverlay() {
    DisplayLockGuard lock(this);
    lv_anim_delete(volbig_, nullptr);
    lv_obj_set_style_opa(volbig_, LV_OPA_COVER, 0);
    Show(volbig_, false);
    Show(max_label_, false);
    if (vol_show_) {
        vol_show_ = false;
        ApplyLook(look_);
    }
}

void OwlEyesDisplay::StartHold(int64_t now) {
    DisplayLockGuard lock(this);
    hold_active_ = true;
    hold_start_ms_ = now;
    lv_arc_set_value(hold_arc_, 0);
    Show(hold_arc_, true);
    lv_obj_set_style_bg_color(ctl_btn_[kCtlSleep], lv_color_hex(kBtnOnHex), 0);
}

void OwlEyesDisplay::CancelHold() {
    DisplayLockGuard lock(this);
    if (!hold_active_) {
        return;
    }
    hold_active_ = false;
    Show(hold_arc_, false);
    lv_obj_set_style_bg_color(ctl_btn_[kCtlSleep], lv_color_hex(kBtnHex), 0);
}

// Cham trong che do mat + du nut. Tra true neu cham trung nut.
bool OwlEyesDisplay::HandleControlTouch(int x, int y) {
    DisplayLockGuard lock(this);
    if (ctl_state_ != kCtlFull) {
        return false;
    }
    if (In(kZoneFull[0], x, y)) {
        ChangeVolume(STLAB_VOL_STEP);
    } else if (In(kZoneFull[1], x, y)) {
        ChangeVolume(-STLAB_VOL_STEP);
    } else if (In(kZoneFull[2], x, y)) {
        FlashButton(kCtlNext);
        OpenConfirm(1);
    } else if (In(kZoneFull[3], x, y)) {
        FlashButton(kCtlTopic);
        OpenTopics();
    } else if (In(kZoneFull[4], x, y)) {
        FlashButton(kCtlPrev);
        OpenConfirm(-1);
    } else if (In(kZoneFull[5], x, y)) {
        StartHold(NowMs());   // nut trang: GIU 2 s moi ngu, cham nhanh khong tinh
    } else {
        return false;
    }
    return true;
}

// Ten vung cham (hang co dinh) cho chan doan stlab_tap; goi truoc HandleTouch, cung logic phan vung
const char* OwlEyesDisplay::ClassifyHit(int x, int y) const {
    if (sleeping_.load()) {
        return "wake";
    }
    if (ov_.load() != kOvNone) {
        return "overlay";
    }
    if (mode_ != kModeEyes) {
        if (ctl_state_ == kCtlLesson) {
            if (In(kZoneSpk, x, y)) {
                return "spk";
            }
            if (vol_pop_on_) {
                return In(kZonePopMinus, x, y) ? "vol_down" : (In(kZonePopPlus, x, y) ? "vol_up" : "vol_pop");
            }
            for (const auto& sw : sent_words_) {
                if (x >= sw.x0 && x < sw.x1 && y >= sw.y0 && y < sw.y1) {
                    return "sentence_word";
                }
            }
            return "card";
        }
        if (ctl_state_ == kCtlCompact) {
            if (In(kZoneCompact[0], x, y)) {
                return "vol_up";
            }
            if (In(kZoneCompact[1], x, y)) {
                return "vol_down";
            }
        }
        return "card";
    }
    if (ctl_state_ == kCtlFull) {
        if (In(kZoneFull[0], x, y)) {
            return "vol_up";
        }
        if (In(kZoneFull[1], x, y)) {
            return "vol_down";
        }
        if (In(kZoneFull[2], x, y)) {
            return "next";
        }
        if (In(kZoneFull[3], x, y)) {
            return "topic";
        }
        if (In(kZoneFull[4], x, y)) {
            return "prev";
        }
        if (In(kZoneFull[5], x, y)) {
            return "sleep";
        }
    }
    return "eyes";
}

void OwlEyesDisplay::HandleTouch(int x, int y) {
    DisplayLockGuard lock(this);
    const int64_t now = NowMs();
    if (sleeping_.load()) {
        return;   // PollTouch da danh thuc + bat phien
    }
    if (ov_.load() != kOvNone) {
        HandleOverlayTouch(x, y);
        return;
    }
    if (mode_ != kModeEyes) {
        if (ctl_state_ == kCtlLesson && HandleLessonTouch(x, y)) {
            return;
        }
        if (ctl_state_ == kCtlCompact) {   // the chu dang hien: chi con 2 nut am luong
            if (In(kZoneCompact[0], x, y)) {
                ChangeVolume(STLAB_VOL_STEP);
                return;
            }
            if (In(kZoneCompact[1], x, y)) {
                ChangeVolume(-STLAB_VOL_STEP);
                return;
            }
        }
        HandleCardTouch(x, y);
        return;
    }
    if (!HandleControlTouch(x, y)) {
        EyeTap(now);
    }
}

void OwlEyesDisplay::ControlTick(int64_t now) {
    DisplayLockGuard lock(this);
    int want = kCtlFull;
    if (look_ == kLookWifi || ov_.load() != kOvNone) {
        want = kCtlHidden;
    } else if (sleeping_.load()) {
        want = kCtlAsleep;
    } else if (mode_ == kModeWord) {
        want = kCtlLesson;   // bai hoc doc: khong cot am luong, chi nut loa nho
    } else if (mode_ != kModeEyes) {
        want = kCtlCompact;
    }
    if (want != ctl_state_) {
        ApplyControls(want);
    }
    if (get_volume_) {   // dong bo vach khi am luong doi tu noi khac (may chu / Gemini / bo)
        const int cur = std::clamp(get_volume_(), 0, STLAB_MAX_VOLUME);
        if (cur != vol_shown_) {
            vol_shown_ = cur;
            SetVolSegs(vol_seg_, cur);
            if (vol_pop_on_) {
                SetVolSegs(vol_pop_seg_, cur);
            }
        }
    }
    if (vol_pop_on_) {
        const int64_t left = vol_pop_until_ms_ - now;
        if (left <= 0) {
            HideVolPop();
        } else {
            lv_obj_set_width(vol_pop_bar_, static_cast<int32_t>(240 * left / kVolPopMs));
        }
    }
    if (flash_btn_ >= 0 && now >= flash_until_ms_) {
        if (ctl_btn_[flash_btn_] != nullptr && !(flash_btn_ == kCtlSleep && hold_active_)) {
            lv_obj_set_style_bg_color(ctl_btn_[flash_btn_], lv_color_hex(kBtnHex), 0);
        }
        flash_btn_ = -1;
    }
    if (vol_show_ && now >= vol_until_ms_) {
        HideVolOverlay();
    }
    if (ov_.load() != kOvNone && now >= ov_deadline_ms_) {
        CloseOverlay();
    }
    if (hold_active_) {
        const int tn = touch_now_.load();
        const bool inside = tn >= 0 && In(kZoneFull[5], tn / 1000, tn % 1000);
        if (!inside || ctl_state_ != kCtlFull) {
            CancelHold();   // nha tay / truot ra ngoai = khong ngu
        } else {
            const int64_t held = now - hold_start_ms_;
            lv_arc_set_value(hold_arc_, static_cast<int32_t>(std::min<int64_t>(100, held * 100 / STLAB_SLEEP_HOLD_MS)));
            if (held >= STLAB_SLEEP_HOLD_MS) {
                CancelHold();
                SendControl("sleep", "", -1);
                if (sleep_cb_) {
                    sleep_cb_();
                }
            }
        }
    }
}

// ---- Hop thoai ----

void OwlEyesDisplay::ClearOverlayObjects() {
    if (ov_layer_ == nullptr) {
        return;
    }
    lv_obj_clean(ov_layer_);
    for (int k = 0; k < ov_pic_n_; k++) {
        lv_image_cache_drop(&ov_dsc_[k]);
        if (ov_buf_[k] != nullptr) {
            heap_caps_free(ov_buf_[k]);
            ov_buf_[k] = nullptr;
        }
    }
    ov_pic_n_ = 0;
    ctl_btn_[kCtlYes] = ctl_btn_[kCtlNo] = ctl_btn_[kCtlClose] = nullptr;
}

// Hinh Twemoji cho hop thoai (toi da 6, PSRAM): cung dinh dang + kiem tra nhu AddPic
bool OwlEyesDisplay::LoadOvPic(lv_obj_t* parent, const char* word, int cx, int cy, int px) {
    if (ov_pic_n_ >= 6) {
        return false;
    }
    const std::string name = std::string(word) + ".bin";
    void* ptr = nullptr;
    size_t size = 0;
    if (!Assets::GetInstance().GetAssetData(name, ptr, size) || ptr == nullptr || size < sizeof(lv_image_header_t)) {
        return false;
    }
    lv_image_header_t hd;
    memcpy(&hd, ptr, sizeof(hd));
    if (hd.magic != kLvImageMagic || hd.cf != kLvCfRgb565a8 || hd.w == 0 || hd.h == 0 || hd.w > 128 || hd.h > 128) {
        return false;
    }
    const size_t pix = static_cast<size_t>(hd.w) * hd.h * 3;
    if (size < sizeof(hd) + pix) {
        return false;
    }
    void* buf = heap_caps_malloc(pix, MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT);
    if (buf == nullptr && pix <= 20000) {
        buf = heap_caps_malloc(pix, MALLOC_CAP_8BIT);
    }
    if (buf == nullptr) {
        return false;
    }
    memcpy(buf, static_cast<const uint8_t*>(ptr) + sizeof(hd), pix);
    const int k = ov_pic_n_++;
    ov_buf_[k] = buf;
    ov_dsc_[k] = {};
    ov_dsc_[k].header = hd;
    ov_dsc_[k].data_size = static_cast<uint32_t>(pix);
    ov_dsc_[k].data = static_cast<const uint8_t*>(buf);
    OwlPicCreate(parent, &ov_dsc_[k], cx, cy, px);
    return true;
}

void OwlEyesDisplay::BeginOverlay(int type, int timeout_ms) {
    ClearOverlayObjects();
    ov_ = type;
    ov_deadline_ms_ = NowMs() + timeout_ms;
    mini_ = true;       // mat thu nho o dai tren
    ApplyLook(look_);
    ApplyControls(kCtlHidden);
    Show(ov_layer_, true);
}

void OwlEyesDisplay::CloseOverlay() {
    DisplayLockGuard lock(this);
    if (ov_.load() == kOvNone) {
        return;
    }
    ClearOverlayObjects();
    Show(ov_layer_, false);
    ov_ = kOvNone;
    mini_ = (mode_ != kModeEyes);
    ApplyLook(look_);
    ctl_state_ = kCtlUnknown;   // ControlTick ve lai nut
}

// Hoi lai bang hinh: the "bai moi" + nut xanh dong y / do thoi (khong chu, be khong doc duoc)
void OwlEyesDisplay::OpenConfirm(int dir) {
    DisplayLockGuard lock(this);
    if (mode_ != kModeEyes || sleeping_.load() || ov_.load() != kOvNone) {
        return;
    }
    BeginOverlay(kOvConfirm, kConfirmMs);
    ov_dir_ = dir;
    lv_obj_t* card = Box(ov_layer_, 70, 50, 180, 100);
    lv_obj_set_style_radius(card, kCardRadius, 0);
    lv_obj_set_style_bg_color(card, lv_color_hex(kCardHex), 0);
    lv_obj_set_style_bg_opa(card, LV_OPA_COVER, 0);
    LoadOvPic(ov_layer_, dir > 0 ? "cat" : "apple", 118, 100, 44);
    LoadOvPic(ov_layer_, dir > 0 ? "apple" : "cat", 202, 100, 44);
    lv_obj_t* arrow = Box(ov_layer_, 148, 84, 24, 32);
    lv_obj_set_user_data(arrow, reinterpret_cast<void*>(static_cast<intptr_t>(dir > 0 ? kIdArrowRight : kIdArrowLeft)));
    lv_obj_add_event_cb(arrow, CtlIconCb, LV_EVENT_DRAW_MAIN, nullptr);
    ctl_btn_[kCtlYes] = MakeBtn(ov_layer_, 7, 76, 162, 76, 66, kYesHex);
    ctl_btn_[kCtlNo] = MakeBtn(ov_layer_, 8, 168, 162, 76, 66, kNoHex);
}

// Luoi 6 the chu de (hinh to, chu nho cho nguoi lon)
void OwlEyesDisplay::OpenTopics() {
    DisplayLockGuard lock(this);
    if (mode_ != kModeEyes || sleeping_.load() || ov_.load() != kOvNone) {
        return;
    }
    BeginOverlay(kOvTopics, kTopicsMs);
    for (int i = 0; i < 6; i++) {
        const int x = 12 + (i % 3) * 100;
        const int y = 42 + (i / 3) * 96;
        lv_obj_t* card = Box(ov_layer_, x, y, 92, 88);
        lv_obj_set_style_radius(card, kCardRadius, 0);
        lv_obj_set_style_bg_color(card, lv_color_hex(kCardHex), 0);
        lv_obj_set_style_bg_opa(card, LV_OPA_COVER, 0);
        LoadOvPic(ov_layer_, kTopicPic[i], x + 46, y + 36, 44);
        lv_obj_t* lb = lv_label_create(ov_layer_);
        lv_label_set_text(lb, kTopicLabel[i]);
        lv_obj_set_style_text_font(lb, &lv_font_montserrat_14, 0);
        lv_obj_set_style_text_color(lb, lv_color_hex(kInkHex), 0);
        lv_obj_set_width(lb, 92);
        lv_obj_set_style_text_align(lb, LV_TEXT_ALIGN_CENTER, 0);
        lv_obj_set_pos(lb, x, y + 66);
    }
    ctl_btn_[kCtlClose] = MakeBtn(ov_layer_, 9, 276, 4, 36, 30, kBtnHex);
}

void OwlEyesDisplay::HandleOverlayTouch(int x, int y) {
    DisplayLockGuard lock(this);
    const int type = ov_.load();
    const int64_t now = NowMs();
    if (type == kOvConfirm) {
        if (In(kZoneYes, x, y)) {
            SendControl(ov_dir_ > 0 ? "next" : "prev", "", -1);
            praise_from_ms_ = now;
            praise_until_ms_ = now + kTapPraiseMs;
            CloseOverlay();
        } else if (In(kZoneNo, x, y)) {
            CloseOverlay();
        } else {
            ov_deadline_ms_ = now + kConfirmMs;
        }
    } else if (type == kOvTopics) {
        if (In(kZoneClose, x, y)) {
            CloseOverlay();
            return;
        }
        for (int i = 0; i < 6; i++) {
            const int x0 = 12 + (i % 3) * 100;
            const int y0 = 42 + (i / 3) * 96;
            if (x >= x0 - 4 && x < x0 + 96 && y >= y0 - 4 && y < y0 + 92) {
                SendControl("topic", kTopicName[i], -1);
                praise_from_ms_ = now;
                praise_until_ms_ = now + kTapPraiseMs;
                CloseOverlay();
                return;
            }
        }
        ov_deadline_ms_ = now + kTopicsMs;
    }
}
