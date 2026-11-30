"""Sinh anh logo STLab cho man Cu Bong (phuong an B, Tuan duyet 2026-11-30: logo A dau cu + chu 5 mau, giu chu nho day man).
Nguon hinh: studio/design/brand/make_logo.py (Claude thiet ke; chu Figtree Black OFL-1.1).
Ra:
  boards/stlab-s3/stlab_logo_img.c 4 anh LVGL 9 RGB565A8 NHUNG TRONG APP (phan vung assets khong cap nhat qua OTA):
      stlab_owl_head    dau cu KHONG co mat (firmware tu ve vanh kem + mat de chop/liec/phong to)
      stlab_wordmark    chu STLAB 5 mau, cao chu hoa 40 px (man cho)
      stlab_wordmark_sm chu STLAB 5 mau, cao chu hoa 13 px (day man khi tro chuyen)
      stlab_tagline     "STEAM LAB · ĐỨC TRỌNG" trang 50 % (man khoi dong)
  boards/stlab-s3/stlab_logo.h     khai bao anh + toa do (px man 320x240) – firmware chi doc so o day, khong tu dat so
  assets/logo/preview-*.png        anh xem truoc ghep dung toa do (de Claude/Tuan doi chieu)
Du lieu anh = RGB565 (w*h*2) roi A8 (w*h), giong make_pics.py.   Chay: python make_logo_assets.py
"""
import struct
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "logo"
HDR = HERE.parent / "boards" / "stlab-s3" / "stlab_logo.h"
BRAND = HERE.parents[4] / "studio" / "design" / "brand"
sys.path.insert(0, str(BRAND))
import make_logo as L  # noqa: E402

LV_MAGIC, CF_RGB565A8 = 0x19, 0x14
CX, CY = 160, 116            # tam khoi logo (dau cu + chu) tren man
HEAD_W = 76                  # canh dau cu (px) = 1,9 x cao chu 40
WORD_CAP, WORD_SM_CAP = 40, 13
GAP = 12                     # dau cu -> chu
SM_CY = 226                  # chu nho day man (mat to: day mat y 192, cung nghe chi o nua tren)
TAG_CY = 204                 # dong tagline man khoi dong
EYE_R_SCREEN = 72            # = kEyeR trong owl_eyes_display (mat to)


def to_pix(im):
    im = im.convert("RGBA"); w, h = im.size; px = im.load()
    rgb, alpha = bytearray(), bytearray()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            rgb += struct.pack("<H", ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)); alpha.append(a)
    return bytes(rgb) + bytes(alpha)


def write_if_changed(p, text):
    """chi ghi khi noi dung doi -> khong lam mtime moi hon xiaozhi.bin (gate check_logo)."""
    if not p.exists() or p.read_text(encoding="utf-8") != text:
        p.write_text(text, encoding="utf-8")


def tagline():
    fo = ImageFont.truetype(L.LBL, 12)
    t = "STEAM LAB · ĐỨC TRỌNG"
    d = ImageDraw.Draw(Image.new("RGBA", (4, 4))); b = d.textbbox((0, 0), t, font=fo)
    im = Image.new("RGBA", (b[2] - b[0] + 2, b[3] - b[1] + 2), (255, 255, 255, 0))
    ImageDraw.Draw(im).text((1 - b[0], 1 - b[1]), t, font=fo, fill=(255, 255, 255, 128))
    return im


def main():
    OUT.mkdir(exist_ok=True)
    head = L.owl_head(HEAD_W, balls=False)
    word = L.wordmark(WORD_CAP); word_sm = L.wordmark(WORD_SM_CAP); tag = tagline()
    total = head.height + GAP + word.height
    top = round(CY - total / 2)
    head_x, head_y = CX - head.width // 2, top
    word_x, word_y = CX - word.width // 2, top + head.height + GAP
    sm_x, sm_y = CX - word_sm.width // 2, SM_CY - word_sm.height // 2
    tag_x, tag_y = CX - tag.width // 2, TAG_CY - tag.height // 2
    # hinh hoc mat trong dau cu (cung cong thuc make_logo.owl_head): tam, ban kinh trong, vanh kem
    s = HEAD_W; top_h = s * 0.16
    eye_cx = [head_x + s * .29, head_x + s * .71]; eye_cy = head_y + top_h + s * .42
    eye_r = s * .21; ring_r = eye_r + s * .035
    files = {"stlab_owl_head": head, "stlab_wordmark": word, "stlab_wordmark_sm": word_sm, "stlab_tagline": tag}
    c = ["// SINH TU DONG boi assets/make_logo_assets.py - KHONG sua tay. Logo STLab (studio/design/brand), Figtree Black OFL-1.1.",
         '#include "stlab_logo.h"', ""]
    for n, im in files.items():
        data = to_pix(im)
        c.append("static const uint8_t %s_map[%d] = {" % (n, len(data)))
        for i in range(0, len(data), 24):
            c.append("    " + ", ".join("0x%02X" % b for b in data[i:i + 24]) + ",")
        c.append("};")
        c.append("const lv_image_dsc_t %s = {" % n)
        c.append("    .header = {.magic = LV_IMAGE_HEADER_MAGIC, .cf = LV_COLOR_FORMAT_RGB565A8, .flags = 0, .w = %d, .h = %d, .stride = %d},"
                 % (im.width, im.height, im.width * 2))
        c.append("    .data_size = %d," % len(data))
        c.append("    .data = %s_map," % n)
        c.append("};")
        c.append("")
    write_if_changed(HDR.parent / "stlab_logo_img.c", "\n".join(c) + "\n")
    hx = lambda c: "0x" + c.lstrip("#").upper()
    lines = [
        "// SINH TU DONG boi assets/make_logo_assets.py - KHONG sua tay. Toa do px man 320x240 (goc tren-trai).",
        "#pragma once",
        "#include <lvgl.h>",
        "#ifdef __cplusplus",
        'extern "C" {',
        "#endif",
        "extern const lv_image_dsc_t stlab_owl_head;     // %dx%d" % (head.width, head.height),
        "extern const lv_image_dsc_t stlab_wordmark;     // %dx%d" % (word.width, word.height),
        "extern const lv_image_dsc_t stlab_wordmark_sm;  // %dx%d" % (word_sm.width, word_sm.height),
        "extern const lv_image_dsc_t stlab_tagline;      // %dx%d" % (tag.width, tag.height),
        "#ifdef __cplusplus",
        "}",
        "#endif",
        "#define STLAB_LOGO_HEAD_X %d" % head_x, "#define STLAB_LOGO_HEAD_Y %d" % head_y,
        "#define STLAB_LOGO_HEAD_W %d" % head.width, "#define STLAB_LOGO_HEAD_H %d" % head.height,
        "#define STLAB_LOGO_WORD_X %d" % word_x, "#define STLAB_LOGO_WORD_Y %d" % word_y,
        "#define STLAB_LOGO_WORD_SM_X %d" % sm_x, "#define STLAB_LOGO_WORD_SM_Y %d" % sm_y,
        "#define STLAB_LOGO_TAG_X %d" % tag_x, "#define STLAB_LOGO_TAG_Y %d" % tag_y,
        "// mat cu trong logo: tam (x trai, x phai, y), ban kinh trong, vanh kem; ti le so voi mat to r %d" % EYE_R_SCREEN,
        "#define STLAB_LOGO_EYE_X0 %.2ff" % eye_cx[0], "#define STLAB_LOGO_EYE_X1 %.2ff" % eye_cx[1],
        "#define STLAB_LOGO_EYE_Y %.2ff" % eye_cy, "#define STLAB_LOGO_EYE_R %.2ff" % eye_r,
        "#define STLAB_LOGO_RING_R %.2ff" % ring_r,
        "#define STLAB_LOGO_EYE_SCALE (STLAB_LOGO_EYE_R / %d.0f)" % EYE_R_SCREEN,
        "#define STLAB_LOGO_HEAD_HEX %s   // mi mat = mau dau cu" % hx(L.APRICOT),
        "#define STLAB_LOGO_RING_HEX %s   // vanh kem quanh mat" % hx(L.CREAM),
        "#define STLAB_LOGO_WAKE_MS 300   // mat cu phong to -> doi mat (va nguoc lai)",
        "#define STLAB_LOGO_FADE_MS 200   // dau cu + chu mo dan khi thuc",
    ]
    write_if_changed(HDR, "\n".join(lines) + "\n")

    # xem truoc: cho (mat xanh, ti le mat to) + tro chuyen (mat to + chu nho)
    def eyes(d, cxs, cy, k, col):
        for x in cxs:
            r = 72 * k
            d.ellipse([x - r, cy - r, x + r, cy + r], fill=col)
            p = 36 * k; d.ellipse([x - p, cy + 6 * k - p, x + p, cy + 6 * k + p], fill="#14203A")
            g = 10 * k; d.ellipse([x + 24 * k - g, cy - 24 * k - g, x + 24 * k + g, cy - 24 * k + g], fill="white")
    a = Image.new("RGBA", (320, 240), "#0A0F18"); d = ImageDraw.Draw(a)
    a.alpha_composite(head, (head_x, head_y)); a.alpha_composite(word, (word_x, word_y))
    for x in eye_cx:
        d.ellipse([x - ring_r, eye_cy - ring_r, x + ring_r, eye_cy + ring_r], fill=L.CREAM)
    eyes(d, eye_cx, eye_cy, eye_r / EYE_R_SCREEN, L.BLUE)
    b = Image.new("RGBA", (320, 240), "#0A0F18"); eyes(ImageDraw.Draw(b), (77, 243), 120, 1, L.BLUE)
    b.alpha_composite(word_sm, (sm_x, sm_y))
    c = Image.new("RGBA", (320, 240), "#0A0F18"); c.alpha_composite(a.crop((0, 0, 320, 240)), (0, 0))
    c.alpha_composite(tag, (tag_x, tag_y))
    for n, im in (("idle", a), ("talk", b), ("boot", c)):
        im.convert("RGB").save(OUT / ("preview-%s.png" % n))
    print("make_logo_assets OK:", ", ".join("%s %dx%d" % (n, im.width, im.height) for n, im in files.items()))


if __name__ == "__main__":
    main()
