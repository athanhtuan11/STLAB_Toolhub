// SINH TU DONG boi assets/make_logo_assets.py - KHONG sua tay. Toa do px man 320x240 (goc tren-trai).
#pragma once
#include <lvgl.h>
#ifdef __cplusplus
extern "C" {
#endif
extern const lv_image_dsc_t stlab_owl_head;     // 76x85
extern const lv_image_dsc_t stlab_wordmark;     // 163x41
extern const lv_image_dsc_t stlab_wordmark_sm;  // 53x14
extern const lv_image_dsc_t stlab_tagline;      // 161x18
#ifdef __cplusplus
}
#endif
#define STLAB_LOGO_HEAD_X 122
#define STLAB_LOGO_HEAD_Y 47
#define STLAB_LOGO_HEAD_W 76
#define STLAB_LOGO_HEAD_H 85
#define STLAB_LOGO_WORD_X 79
#define STLAB_LOGO_WORD_Y 144
#define STLAB_LOGO_WORD_SM_X 134
#define STLAB_LOGO_WORD_SM_Y 219
#define STLAB_LOGO_TAG_X 80
#define STLAB_LOGO_TAG_Y 195
// mat cu trong logo: tam (x trai, x phai, y), ban kinh trong, vanh kem; ti le so voi mat to r 72
#define STLAB_LOGO_EYE_X0 144.04f
#define STLAB_LOGO_EYE_X1 175.96f
#define STLAB_LOGO_EYE_Y 91.08f
#define STLAB_LOGO_EYE_R 15.96f
#define STLAB_LOGO_RING_R 18.62f
#define STLAB_LOGO_EYE_SCALE (STLAB_LOGO_EYE_R / 72.0f)
#define STLAB_LOGO_HEAD_HEX 0xFFB067   // mi mat = mau dau cu
#define STLAB_LOGO_RING_HEX 0xF4EFE6   // vanh kem quanh mat
#define STLAB_LOGO_WAKE_MS 300   // mat cu phong to -> doi mat (va nguoc lai)
#define STLAB_LOGO_FADE_MS 200   // dau cu + chu mo dan khi thuc
