#include "owl_pic.h"

lv_obj_t* OwlPicCreate(lv_obj_t* parent, const lv_image_dsc_t* dsc, int cx, int cy, int px) {
    const int w = static_cast<int>(dsc->header.w);
    const int h = static_cast<int>(dsc->header.h);
    lv_obj_t* img = lv_image_create(parent);
    lv_image_set_src(img, dsc);
    lv_image_set_pivot(img, w / 2, h / 2);
    lv_image_set_scale(img, static_cast<uint32_t>(256 * px / w));
    lv_image_set_antialias(img, true);
    lv_obj_set_pos(img, cx - w / 2, cy - h / 2);
    return img;
}

lv_obj_t* OwlLogoCreate(lv_obj_t* parent, const lv_image_dsc_t* dsc, int x, int y) {
    lv_obj_t* img = lv_image_create(parent);
    lv_image_set_src(img, dsc);
    lv_image_set_scale(img, 256);
    lv_obj_set_pos(img, x, y);
    lv_obj_remove_flag(img, static_cast<lv_obj_flag_t>(LV_OBJ_FLAG_CLICKABLE | LV_OBJ_FLAG_SCROLLABLE));
    lv_obj_add_flag(img, LV_OBJ_FLAG_HIDDEN);
    return img;
}
