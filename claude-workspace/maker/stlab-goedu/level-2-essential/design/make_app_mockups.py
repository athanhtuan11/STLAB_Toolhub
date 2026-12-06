#!/usr/bin/env python3
"""Dựng mockup app cấp 2 (STLab GoEdu, 6-10 tuổi) – bước 0.

HTML/CSS + SVG tự vẽ -> chụp bằng Chrome/Edge headless -> ui-mockups/app-{A,B,C}-N-*.png (1366x1024).
Chạy:  python make_app_mockups.py            (dựng + chụp tất cả)
       python make_app_mockups.py A          (chỉ phương án A)
Ghép contact sheet: python compose_app.py
Không dùng icon/giao diện LEGO, Scratch. Màu theo brick-system.json (xanh #2E6FD8, cam #F28C28, tím #8E44AD, vàng #F5C400).
"""
import os, subprocess, sys, html

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "ui-mockups")
SRC = os.path.join(HERE, "_app-html")
os.makedirs(OUT, exist_ok=True)
os.makedirs(SRC, exist_ok=True)
BROWSERS = [r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"]
BROWSER = next(b for b in BROWSERS if os.path.exists(b))

# ---------------------------------------------------------------- icon (viewBox 64)
def S(inner, extra=""):
    return f'<svg viewBox="0 0 64 64" {extra}>{inner}</svg>'

W = 'fill="none" stroke="var(--ic)" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"'
F = 'fill="var(--ic)"'
ICONS = {
    "turn": S(f'<path d="M11 34 A21 21 0 0 1 53 34" {W}/><polygon points="45,31 61,31 53,45" {F}/>'
              f'<circle cx="32" cy="42" r="10" {F}/><path d="M32 36V48M26 42H38" stroke="var(--c)" stroke-width="3.5" stroke-linecap="round"/>'),
    "turn_ccw": S(f'<g transform="translate(64,0) scale(-1,1)"><path d="M11 34 A21 21 0 0 1 53 34" {W}/><polygon points="45,31 61,31 53,45" {F}/></g>'
                  f'<circle cx="32" cy="42" r="10" {F}/><path d="M32 36V48M26 42H38" stroke="var(--c)" stroke-width="3.5" stroke-linecap="round"/>'),
    "drive": S(f'<rect x="19" y="10" width="26" height="44" rx="9" {F}/>'
               f'<rect x="11" y="14" width="7" height="14" rx="3" {F}/><rect x="46" y="14" width="7" height="14" rx="3" {F}/>'
               f'<rect x="11" y="36" width="7" height="14" rx="3" {F}/><rect x="46" y="36" width="7" height="14" rx="3" {F}/>'
               f'<path d="M32 42V22M24 29L32 21L40 29" fill="none" stroke="var(--c)" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>'),
    "waitcolor": S(f'<path d="M5 32 Q32 8 59 32 Q32 56 5 32Z" {F}/><circle cx="32" cy="32" r="11" fill="#E5484D"/><circle cx="32" cy="32" r="4" fill="#fff"/>'),
    "wait": S(f'<polygon points="18,10 46,10 46,15 34,32 46,49 46,54 18,54 18,49 30,32 18,15" {F}/>'),
    "repeat": S(f'<path d="M32 12 A20 20 0 1 1 13 27" {W}/><polygon points="3,24 24,24 13,38" {F}/>'),
    "ifdist": S(f'<path d="M10 12V52M54 12V52" {W}/><path d="M19 32H45M26 24L18 32L26 40M38 24L46 32L38 40" fill="none" stroke="var(--ic)" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'),
    "matrix": "",  # điền bên dưới (sau khi có HEART)
    "sound": S(f'<polygon points="8,25 19,25 32,14 32,50 19,39 8,39" {F}/>'
               f'<path d="M40 24Q48 32 40 40M46 17Q60 32 46 47" {W.replace("stroke-width=\"5\"", "stroke-width=\"4\"")}/>'),
    "button": S(f'<circle cx="32" cy="40" r="15" {F}/><path d="M32 7V15M15 13L20 19M49 13L44 19" {W}/>'),
}
HEART = {(0, 1), (0, 3), (1, 0), (1, 1), (1, 2), (1, 3), (1, 4), (2, 0), (2, 1), (2, 2), (2, 3), (2, 4), (3, 1), (3, 2), (3, 3), (4, 2)}
ICONS["matrix"] = S("".join(
    f'<circle cx="{12+10*c}" cy="{12+10*r}" r="4.2" fill="var(--ic)" opacity="{1 if (r,c) in HEART else .28}"/>'
    for r in range(5) for c in range(5)))

PORT = {  # ký hiệu cổng như hub
    "▲": ("#E5484D", '<polygon points="12,4 21,20 3,20" fill="{c}"/>'),
    "★": ("#8E44AD", '<polygon points="12,2 14.9,8.8 22,9.4 16.6,14.1 18.2,21 12,17.4 5.8,21 7.4,14.1 2,9.4 9.1,8.8" fill="{c}"/>'),
    "●": ("#2E9E57", '<circle cx="12" cy="12" r="9" fill="{c}"/>'),
    "■": ("#2E88E8", '<rect x="4" y="4" width="16" height="16" rx="2.5" fill="{c}"/>'),
}

def port(sym, size=30, solid=False):
    col, shape = PORT[sym]
    if solid:  # ô màu, ký hiệu trắng
        return (f'<span class="pb" style="width:{size}px;height:{size}px;background:{col}"><svg viewBox="0 0 24 24">'
                f'{shape.format(c="#fff")}</svg></span>')
    return (f'<span class="pb" style="width:{size}px;height:{size}px;border-color:{col}"><svg viewBox="0 0 24 24">'
            f'{shape.format(c=col)}</svg></span>')

def ico(name, size=64):
    return f'<span class="ic" style="width:{size}px;height:{size}px">{ICONS[name]}</span>'

# ---------------------------------------------------------------- ma trận mini
def mini(pattern=HEART, cell=11):
    cs = "".join(f'<i class="{"on" if (r,c) in pattern else ""}"></i>' for r in range(5) for c in range(5))
    return f'<span class="mini" style="--cell:{cell}px">{cs}</span>'

# ---------------------------------------------------------------- chương trình mẫu
PROG = [
    dict(k="when", cat="event"),
    dict(k="turn", cat="motion", port="▲", n=90, unit="độ", cw=True, sel=True),
    dict(k="waitcolor", cat="ctrl", port="★"),
    dict(k="repeat", cat="ctrl", n=3, kids=[
        dict(k="drive", cat="motion", port="▲■", n=2, unit="vòng"),
        dict(k="ifdist", cat="ctrl", port="●", n=10, unit="cm", kids=[
            dict(k="matrix", cat="light"), dict(k="sound", cat="light")]),
        dict(k="turn", cat="motion", port="▲", n=3, unit="giây", cw=False),
    ]),
]
LABEL = dict(when="Khi nhấn nút", turn="Motor quay", waitcolor="Chờ màu", repeat="Lặp", drive="Hai motor chạy",
             ifdist="Nếu gần", matrix="Hiện hình", sound="Phát âm")

def ports_html(p, size=28):
    if p == "▲■":
        return port("▲", size, True) + port("■", size, True)
    return port(p, size, True) if p else ""

def icon_for(b):
    if b["k"] == "turn" and not b.get("cw", True):
        return "turn_ccw"
    return {"when": "button", "turn": "turn", "waitcolor": "waitcolor", "repeat": "repeat", "drive": "drive",
            "ifdist": "ifdist", "matrix": "matrix", "sound": "sound", "wait": "wait"}[b["k"]]

# --- khối hình
def stepper(b):
    k = b["k"]
    if k == "waitcolor":
        cols = "".join(f'<i style="background:{c};{"box-shadow:0 0 0 3px #fff" if c=="#E5484D" else ""}"></i>'
                       for c in ("#E5484D", "#2E9E57", "#2E88E8", "#F5C400"))
        return f'<div class="st dots">{cols}</div>'
    if k == "when":
        return '<div class="st lab">nút Chạy</div>'
    if k == "matrix":
        return '<div class="st lab">chạm để vẽ</div>'
    if k == "sound":
        return '<div class="st lab">Bíp ▾</div>'
    unit = {"ifdist": "&lt; cm", "repeat": "lần"}.get(k, b.get("unit",""))
    return (f'<div class="st"><u>−</u><span>{b["n"]}<small>{unit}</small></span><u>+</u></div>')

def shape_block(b):
    cat = b["cat"]
    badge = f'<span class="pbs">{ports_html(b.get("port"), 26)}</span>' if b.get("port") else ""
    sel = " sel" if b.get("sel") else ""
    return (f'<div class="sb {cat}{sel}">{badge}{ico(icon_for(b), 62)}{stepper(b)}</div>')

def shape_seq(seq):
    out = []
    for b in seq:
        if b.get("kids"):
            out.append(f'<div class="cwrap"><div class="chead">{shape_block(b)}</div>'
                       f'<div class="ckids">{shape_seq(b["kids"])}</div></div>')
        else:
            out.append(shape_block(b))
    return "".join(out)

# --- khối chữ
def fld(t, cls=""):
    return f'<span class="fld {cls}">{t}</span>'

def text_line(b):
    k = b["k"]
    if k == "when":
        t = f'Khi nhấn nút {fld("Chạy ▾")} của hub'
    elif k == "turn":
        d = fld("↻ theo kim đồng hồ ▾") if b.get("cw", True) else fld("↺ ngược kim đồng hồ ▾")
        t = f'Motor {port("▲",26)} quay {fld(b["n"],"num")} {fld(b["unit"]+" ▾")} {d}'
    elif k == "waitcolor":
        t = f'Chờ đến khi cảm biến màu {port("★",26)} thấy {fld("<i class=sw style=background:#E5484D></i>đỏ ▾")}'
    elif k == "repeat":
        t = f'Lặp {fld(b["n"],"num")} lần'
    elif k == "drive":
        t = f'Hai motor {port("▲",26)}{port("■",26)} chạy tiến {fld(b["n"],"num")} {fld("vòng ▾")}'
    elif k == "ifdist":
        t = f'Nếu khoảng cách {port("●",26)} {fld("&lt; ▾","op")} {fld(b["n"],"num")} cm'
    elif k == "matrix":
        t = f'Ma trận đèn hiện {mini(HEART, 7)} <span class="hint">chạm để vẽ</span>'
    elif k == "sound":
        t = f'Phát âm thanh {fld("Bíp ▾")}'
    return t

def text_block(b):
    cat = b["cat"]
    sel = " sel" if b.get("sel") else ""
    return f'<div class="tb {cat}{sel}"><span class="grip">⋮⋮</span>{ico(icon_for(b), 40)}<span class="tx">{text_line(b)}</span></div>'

def text_seq(seq):
    out = []
    for b in seq:
        out.append(text_block(b))
        if b.get("kids"):
            out.append(f'<div class="tkids {b["cat"]}">{text_seq(b["kids"])}</div>')
    return "".join(out)

# ---------------------------------------------------------------- bảng khối (kho)
PALETTE = {
    "motion": ("Chuyển động", [("turn", "Motor quay", "▲"), ("drive", "Hai motor chạy", "▲■"), ("turn_ccw", "Quay ngược", "▲")]),
    "event": ("Sự kiện", [("button", "Khi nhấn nút", ""), ("waitcolor", "Khi màu thấy", "★"), ("ifdist", "Khi gần", "●")]),
    "light": ("Đèn và âm", [("matrix", "Hiện hình", ""), ("sound", "Phát âm", ""), ("matrix", "Đèn hub", "")]),
    "ctrl": ("Điều khiển", [("repeat", "Lặp", ""), ("wait", "Chờ giây", ""), ("waitcolor", "Chờ đến khi", "★"), ("ifdist", "Nếu", "●")]),
}
TEXT_PAL = {
    "motion": ["Motor ▲ quay [90] độ", "Hai motor chạy tiến [2] vòng", "Motor ▲ quay [3] giây", "Dừng motor"],
    "event": ["Khi nhấn nút [Chạy]", "Khi màu ★ thấy [đỏ]", "Khi khoảng cách ● < [10] cm"],
    "light": ["Ma trận hiện hình", "Phát âm thanh [Bíp]", "Đèn hub [xanh]"],
    "ctrl": ["Lặp [3] lần", "Chờ [1] giây", "Chờ đến khi màu ★ thấy [đỏ]", "Nếu khoảng cách ● < [10] cm"],
}
CATNAMES = [("motion", "Chuyển động"), ("event", "Sự kiện"), ("light", "Đèn và âm"), ("ctrl", "Điều khiển")]
CATICON = {"motion": "turn", "event": "button", "light": "matrix", "ctrl": "repeat"}

def cat_tabs(active, vertical=False, compact=False):
    items = []
    for c, n in CATNAMES:
        a = " on" if c == active else ""
        items.append(f'<div class="ctab {c}{a}">{ico(CATICON[c], 34)}<b>{n}</b></div>')
    return f'<div class="ctabs{" v" if vertical else ""}{" cp" if compact else ""}">{"".join(items)}</div>'

def pal_shape(active, cols=None):
    name, items = PALETTE[active]
    out = []
    for ic, lab, p in items:
        badge = f'<span class="pbs">{ports_html(p, 22)}</span>' if p else ""
        out.append(f'<div class="pi {active}">{badge}{ico(ic, 52)}<em>{lab}</em></div>')
    return f'<div class="pal shape">{"".join(out)}</div>'

def pal_text(active):
    return '<div class="pal text">' + "".join(
        f'<div class="pt {active}">{html.escape(t)}</div>' for t in TEXT_PAL[active]) + '</div>'

# ---------------------------------------------------------------- thanh trạng thái / cổng
PORT_STATE = [("▲", "Motor", "turn", "motion"), ("■", "Motor", "turn", "motion"),
              ("★", "Màu", "waitcolor", "event"), ("●", "Khoảng cách", "ifdist", "event")]

def status_ports(size="m"):
    out = []
    for s, n, ic, cat in PORT_STATE:
        out.append(f'<div class="sp {cat}">{port(s, 30)}<span class="spi {cat}">{ico(ic, 30)}</span><b>{n}</b></div>')
    return f'<div class="ports {size}">{"".join(out)}</div>'

LOGO = ('<span class="logo"><svg viewBox="0 0 40 40"><circle cx="20" cy="22" r="16" fill="#1E5A45"/>'
        '<path d="M8 12L13 20M32 12L27 20" stroke="#1E5A45" stroke-width="5" stroke-linecap="round"/>'
        '<circle cx="14" cy="21" r="5.5" fill="#fff"/><circle cx="26" cy="21" r="5.5" fill="#fff"/>'
        '<circle cx="15" cy="21.5" r="2.4" fill="#16231D"/><circle cx="25" cy="21.5" r="2.4" fill="#16231D"/>'
        '<path d="M17 29L20 33L23 29Z" fill="#F5C400"/></svg><b>STLab</b></span>')

WIFI = '<svg viewBox="0 0 24 24"><path d="M2 9a15 15 0 0 1 20 0M5.5 13a10 10 0 0 1 13 0M9 17a5 5 0 0 1 6 0" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/><circle cx="12" cy="20.5" r="1.8" fill="currentColor"/></svg>'
HOME = '<svg viewBox="0 0 24 24"><path d="M3 11L12 3L21 11V21H15V14H9V21H3Z" fill="currentColor"/></svg>'
TRASH = '<svg viewBox="0 0 24 24"><path d="M5 7H19M9 7V4H15V7M7 7L8 21H16L17 7" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>'
UNDO = '<svg viewBox="0 0 24 24"><path d="M9 6L4 11L9 16M4 11H15A5 5 0 0 1 15 21H11" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>'
LOCK = '<svg viewBox="0 0 24 24"><rect x="5" y="11" width="14" height="10" rx="2" fill="currentColor"/><path d="M8 11V8a4 4 0 0 1 8 0v3" fill="none" stroke="currentColor" stroke-width="2.4"/></svg>'

def battery(pct=82):
    return (f'<span class="bat"><svg viewBox="0 0 34 18"><rect x="1" y="2" width="28" height="14" rx="4" fill="none" stroke="#1E5A45" stroke-width="2"/>'
            f'<rect x="31" y="6" width="2.5" height="6" rx="1" fill="#1E5A45"/><rect x="4" y="5" width="{22*pct/100:.0f}" height="8" rx="2" fill="#1F9A47"/></svg><b>{pct}%</b></span>')

def conn_chip(full=True):
    return (f'<div class="conn"><span class="dot"></span><b>Hub A-07</b><span class="wf">{WIFI}</span>{battery()}</div>')

TABS = [("Soạn", "turn"), ("Thiết bị", "ifdist"), ("Bài học", "repeat")]
def topbar(active, extra=""):
    tabs = "".join(f'<div class="tab{" on" if i==active else ""}">{n}</div>' for i, (n, _) in enumerate(TABS))
    return (f'<header><div class="hb">{HOME}</div>{LOGO}<span class="lvl">Cấp 2 · Khám phá</span>'
            f'<nav>{tabs}</nav><span class="sp1"></span>{extra}{conn_chip()}<div class="hb dim">{LOCK}</div></header>')

def toggle(mode):
    return (f'<div class="tog"><div class="{"on" if mode=="shape" else ""}"><svg viewBox="0 0 24 24"><rect x="3" y="3" width="8" height="8" rx="2" fill="currentColor"/><rect x="13" y="3" width="8" height="8" rx="2" fill="currentColor"/><rect x="3" y="13" width="8" height="8" rx="2" fill="currentColor"/><rect x="13" y="13" width="8" height="8" rx="2" fill="currentColor" opacity=".4"/></svg>Hình</div>'
            f'<div class="{"on" if mode=="text" else ""}"><svg viewBox="0 0 24 24"><path d="M3 6H21M3 12H21M3 18H14" stroke="currentColor" stroke-width="3" stroke-linecap="round"/></svg>Chữ</div></div>')

def runbtns(vertical=True, sm=False):
    return (f'<div class="run{" sm" if sm else ""}"><button class="go"><svg viewBox="0 0 24 24"><polygon points="7,4 21,12 7,20" fill="#fff"/></svg><span>Chạy</span></button>'
            f'<button class="stop"><svg viewBox="0 0 24 24"><rect x="5" y="5" width="14" height="14" rx="2.5" fill="#fff"/></svg><span>Dừng</span></button></div>')

# ---------------------------------------------------------------- hub vẽ (phác, mặt trước)
def hub_svg(w=560, ports_labels=True):
    h = int(w * 0.50)
    pcols = [("▲", "#E5484D"), ("★", "#8E44AD"), ("●", "#2E9E57"), ("■", "#2E88E8")]
    ports_svg = ""
    for i, (s, col) in enumerate(pcols):
        x = 64 + i * 118
        ports_svg += (f'<g transform="translate({x},210)"><rect width="92" height="64" rx="12" fill="#fff" stroke="{col}" stroke-width="7"/>'
                      f'<rect x="20" y="14" width="52" height="36" rx="5" fill="#2a2f35"/>'
                      + "".join(f'<rect x="{26+i2*7.5}" y="18" width="3.4" height="14" fill="#E4B94E"/>' for i2 in range(6))
                      + f'<g transform="translate(34,-34) scale(1.1)">{PORT[s][1].format(c=col)}</g></g>')
    cells = "".join(f'<rect x="{150+c*30}" y="{30+r*30}" width="24" height="24" rx="5" fill="{"#FFD84D" if (r,c) in HEART else "#2c3138"}"/>'
                    for r in range(5) for c in range(5))
    return (f'<svg viewBox="0 0 560 300" width="{w}" height="{int(w*300/560)}">'
            f'<ellipse cx="280" cy="292" rx="250" ry="8" fill="#000" opacity=".12"/>'
            f'<rect x="20" y="6" width="520" height="278" rx="34" fill="#F5C400"/>'
            f'<rect x="20" y="6" width="520" height="190" rx="34" fill="#EDEDE7"/><rect x="20" y="150" width="520" height="46" fill="#EDEDE7"/>'
            f'<rect x="20" y="196" width="520" height="6" fill="#d8a800"/>'
            f'<rect x="132" y="16" width="176" height="176" rx="22" fill="#15181c"/>{cells}'
            f'<circle cx="378" cy="62" r="24" fill="#fff" stroke="#7fd0c0" stroke-width="7"/><circle cx="378" cy="62" r="8" fill="#16231D"/>'
            f'<circle cx="440" cy="62" r="24" fill="#2E9E57"/><polygon points="433,50 433,74 452,62" fill="#fff"/>'
            f'<circle cx="502" cy="62" r="20" fill="#D8D8D2"/><rect x="494" y="54" width="16" height="16" rx="3" fill="#8a8f93"/>'
            f'<path d="M378 118H520" stroke="#cfcfc8" stroke-width="3" stroke-dasharray="1 9" stroke-linecap="round"/>'
            f'<g transform="translate(46,26) scale(.9)"><circle cx="20" cy="22" r="16" fill="#1E5A45"/><circle cx="14" cy="21" r="5.5" fill="#fff"/><circle cx="26" cy="21" r="5.5" fill="#fff"/><circle cx="15" cy="21.5" r="2.4" fill="#16231D"/><circle cx="25" cy="21.5" r="2.4" fill="#16231D"/></g>'
            f'{ports_svg}</svg>')

# ---------------------------------------------------------------- ảnh mô hình (hình phác 2D, màu theo khối)
def model_svg(kind, w=300):
    studs = lambda x, y, n, col: "".join(f'<rect x="{x+i*18+4}" y="{y-5}" width="10" height="6" rx="2" fill="{col}"/>' for i in range(n))
    base = '<rect x="10" y="150" width="280" height="14" rx="4" fill="#4DAA57"/>' + studs(14, 150, 15, "#3f9449")
    wheel = lambda x: f'<circle cx="{x}" cy="146" r="22" fill="#2a2f35"/><circle cx="{x}" cy="146" r="10" fill="#d6d9dc"/>'
    hubb = '<rect x="100" y="92" width="100" height="58" rx="8" fill="#F5C400"/><rect x="100" y="92" width="100" height="14" rx="6" fill="#EDEDE7"/>' + studs(104, 92, 5, "#EDEDE7")
    motorL = '<rect x="44" y="104" width="56" height="46" rx="7" fill="#2E6FD8"/>' + studs(46, 104, 3, "#2E6FD8")
    g = f'<svg viewBox="0 0 300 190" width="{w}" height="{int(w*190/300)}">'
    if kind == "car":
        g += base + motorL + '<rect x="200" y="104" width="56" height="46" rx="7" fill="#2E6FD8"/>' + studs(202, 104, 3, "#2E6FD8") + hubb + wheel(66) + wheel(236)
    elif kind == "sensorcar":
        g += (base + motorL + hubb + wheel(66) +
              '<rect x="200" y="112" width="70" height="38" rx="7" fill="#F28C28"/>' + studs(204, 112, 3, "#F28C28") +
              '<circle cx="262" cy="131" r="9" fill="#d6d9dc"/><circle cx="262" cy="131" r="4" fill="#2a2f35"/>'
              '<path d="M285 120L296 131L285 142" fill="none" stroke="#E5484D" stroke-width="4" stroke-linecap="round"/>')
    elif kind == "gate":  # rào chắn nâng hạ
        g += (base + '<rect x="60" y="100" width="56" height="50" rx="7" fill="#2E6FD8"/>' + studs(62, 100, 3, "#2E6FD8") +
              '<rect x="116" y="112" width="60" height="38" rx="7" fill="#F5C400"/>' +
              '<rect x="84" y="86" width="190" height="12" rx="5" fill="#E5484D" transform="rotate(-18 88 92)"/>' +
              '<rect x="84" y="86" width="40" height="12" rx="5" fill="#fff" transform="rotate(-18 88 92)"/>' +
              '<circle cx="88" cy="92" r="9" fill="#d6d9dc"/>')
    elif kind == "lamp":  # đèn tín hiệu
        g += (base + '<rect x="110" y="104" width="80" height="46" rx="7" fill="#F5C400"/>' + studs(114, 104, 4, "#F5C400") +
              '<rect x="132" y="40" width="36" height="66" rx="8" fill="#EDEDE7"/>' +
              '<circle cx="150" cy="58" r="9" fill="#E5484D"/><circle cx="150" cy="82" r="9" fill="#FFD84D" opacity=".35"/>'
              '<rect x="206" y="116" width="56" height="34" rx="7" fill="#F28C28"/>' + studs(208, 116, 3, "#F28C28"))
    elif kind == "spinner":  # đĩa quay
        g += (base + '<rect x="94" y="104" width="112" height="46" rx="7" fill="#2E6FD8"/>' + studs(98, 104, 6, "#2E6FD8") +
              '<ellipse cx="150" cy="86" rx="70" ry="13" fill="#8E44AD"/><ellipse cx="150" cy="82" rx="70" ry="13" fill="#B473D2"/>' +
              '<circle cx="124" cy="82" r="5" fill="#fff"/><circle cx="172" cy="80" r="5" fill="#FFD84D"/>' +
              '<path d="M60 70A100 36 0 0 1 100 52" fill="none" stroke="#2E6FD8" stroke-width="5" stroke-linecap="round"/><polygon points="96,44 108,54 94,60" fill="#2E6FD8"/>')
    elif kind == "dance":  # robot đèn + âm
        g += (base + '<rect x="100" y="104" width="100" height="46" rx="7" fill="#F5C400"/><rect x="112" y="48" width="76" height="58" rx="10" fill="#EDEDE7"/>' +
              '<rect x="120" y="56" width="60" height="42" rx="6" fill="#15181c"/>' +
              "".join(f'<rect x="{124+c*11}" y="{60+r*7.5}" width="8" height="6" rx="2" fill="{"#FFD84D" if (r,c) in {(0,1),(0,3),(1,0),(1,1),(1,2),(1,3),(1,4),(2,1),(2,2),(2,3),(3,2)} else "#2c3138"}"/>' for r in range(5) for c in range(5)) +
              '<path d="M208 70Q222 84 208 98M218 60Q240 84 218 108" fill="none" stroke="#8E44AD" stroke-width="5" stroke-linecap="round"/>')
    return g + "</svg>"

# ---------------------------------------------------------------- CSS
CSS = r"""
*{box-sizing:border-box;margin:0;padding:0}
:root{--bg:#ECF1EF;--card:#fff;--ink:#16231D;--pine:#1E5A45;--line:#C9D6D0;--pass:#1F9A47;--fail:#D1392E;
 --motion:#2E6FD8;--event:#F28C28;--light:#8E44AD;--ctrl:#F5C400}
body{width:1366px;height:1024px;overflow:hidden;background:var(--bg);color:var(--ink);font-family:"Segoe UI",system-ui,Arial,sans-serif;font-size:20px;display:flex;flex-direction:column}
.motion{--c:#2E6FD8;--ic:#fff}.event{--c:#F28C28;--ic:#fff}.light{--c:#8E44AD;--ic:#fff}.ctrl{--c:#F5C400;--ic:#2B2200}
.ic{display:inline-block;flex:none}.ic svg{width:100%;height:100%;display:block}
.pb{display:inline-flex;align-items:center;justify-content:center;border-radius:50%;border:3px solid;background:#fff;flex:none;vertical-align:middle}
.pb svg{width:68%;height:68%}
.pbs{display:inline-flex;gap:2px;position:absolute;top:-9px;right:-9px}
.pbs .pb{border-color:#fff;box-shadow:0 2px 0 rgba(0,0,0,.2)}
/* thanh trên */
header *{white-space:nowrap}header{height:76px;flex:none;background:#fff;border-bottom:2px solid var(--line);display:flex;align-items:center;gap:14px;padding:0 18px}
.hb{width:54px;height:54px;border-radius:17px;background:var(--bg);color:var(--pine);display:flex;align-items:center;justify-content:center}
.hb svg{width:60%;height:60%}.hb.dim{color:#8aa196}
.logo{display:flex;align-items:center;gap:6px}.logo svg{width:38px;height:38px}.logo b{font-size:25px;color:var(--pine);letter-spacing:.3px}
.lvl{font-size:16px;color:#5d7268;background:var(--bg);border-radius:20px;padding:4px 12px}
nav{display:flex;gap:6px;margin-left:12px;background:var(--bg);border-radius:30px;padding:5px}
.tab{padding:9px 24px;border-radius:25px;font-weight:600;color:#4b6258;font-size:21px}
.tab.on{background:var(--pine);color:#fff}
.sp1{flex:1}
.conn{display:flex;align-items:center;gap:10px;background:var(--bg);border-radius:40px;padding:6px 16px;height:54px}
.conn .dot{width:16px;height:16px;border-radius:50%;background:var(--pass);box-shadow:0 0 0 5px rgba(31,154,71,.25)}
.conn b{font-size:19px}.wf{width:28px;height:28px;color:var(--pass)}.wf svg{width:100%;height:100%}
.bat{display:flex;align-items:center;gap:5px}.bat svg{width:34px;height:18px}.bat b{font-size:18px;color:var(--pine)}
/* chuyển Hình/Chữ */
.tog{display:flex;background:var(--bg);border-radius:28px;padding:4px;gap:4px}
.tog div{display:flex;align-items:center;gap:8px;padding:8px 20px;border-radius:24px;font-weight:600;font-size:19px;color:#4b6258}
.tog div svg{width:22px;height:22px}.tog div.on{background:#fff;color:var(--pine);box-shadow:0 2px 0 rgba(0,0,0,.14)}
/* nút chạy/dừng */
.run{display:flex;flex-direction:column;gap:18px;align-items:center}
.run button{border:0;border-radius:50%;width:122px;height:122px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;color:#fff;font:700 21px "Segoe UI";font-family:inherit}
.run button svg{width:54px;height:54px}
.run .go{background:#1F9A47;box-shadow:0 8px 0 #146B30}.run .stop{background:#D1392E;box-shadow:0 8px 0 #8F231B}
.run.sm button{width:96px;height:96px;font-size:18px}.run.sm button svg{width:42px;height:42px}
/* khối hình */
.sb{position:relative;width:108px;height:158px;border-radius:24px;background:var(--c);display:flex;flex-direction:column;align-items:center;justify-content:space-between;padding:12px 6px 8px;box-shadow:0 7px 0 color-mix(in srgb,var(--c) 62%,#000);flex:none}
.sb.sel{outline:5px solid #16231D;outline-offset:3px}
.st{width:100%;height:50px;border-radius:25px;background:rgba(255,255,255,.92);display:flex;align-items:center;justify-content:space-between;padding:0 4px;color:#16231D;font-weight:700}
.st u{text-decoration:none;width:30px;height:30px;flex:none;border-radius:50%;background:var(--c);color:var(--ic);display:flex;align-items:center;justify-content:center;font-size:26px;line-height:1;font-weight:700}
.st span{font-size:23px;display:flex;flex-direction:column;align-items:center;line-height:1}.st small{white-space:nowrap;font-size:13px;font-weight:600;margin-top:2px;color:#4b6258}
.st.lab{justify-content:center;font-size:16px;font-weight:600;color:#4b6258}
.st.dots{justify-content:space-around;padding:0 8px}.st.dots i{width:22px;height:22px;border-radius:50%;display:block}
.cwrap{display:flex;align-items:stretch;border-radius:30px;background:rgba(245,196,0,.20);border:4px solid #F5C400;padding:10px 12px 18px 10px;gap:10px}
.cwrap .chead{display:flex}.ckids{display:flex;gap:12px;align-items:flex-start;padding-left:10px;border-left:4px dashed rgba(245,196,0,.7)}
.ckids .cwrap{background:rgba(245,196,0,.18)}
.seq{display:flex;gap:16px;flex-wrap:wrap;align-items:flex-start}
.rowline{display:flex;gap:12px;align-items:flex-start;margin-bottom:26px}
/* khối chữ */
.tb{position:relative;display:flex;align-items:center;gap:12px;height:62px;border-radius:18px;background:var(--c);color:#fff;padding:0 16px 0 8px;margin-bottom:9px;box-shadow:0 5px 0 color-mix(in srgb,var(--c) 62%,#000);font-size:21px;font-weight:600}
.tb.ctrl{color:#2B2200}.tb.sel{outline:5px solid #16231D;outline-offset:2px}
.tb .grip{opacity:.5;font-size:22px;letter-spacing:-3px;width:14px;flex:none}
.tb .tx{display:flex;align-items:center;gap:8px;white-space:nowrap}
.fld{display:inline-flex;align-items:center;gap:6px;background:#fff;color:#16231D;border-radius:12px;padding:3px 12px;font-weight:700;font-size:20px}
.fld.num{min-width:50px;justify-content:center;font-size:23px}
.sw{display:inline-block;width:16px;height:16px;border-radius:50%}
.tb .pb{width:26px;height:26px}
.tkids{margin-left:34px;padding-left:16px;border-left:6px solid var(--c);margin-bottom:9px;border-radius:0 0 0 8px}
.hint{font-size:16px;font-weight:500;opacity:.85;margin-left:6px}
.mini{display:inline-grid;grid-template-columns:repeat(5,var(--cell));gap:2px;background:#15181c;padding:4px;border-radius:6px;vertical-align:middle}
.mini i{display:block;width:var(--cell);height:var(--cell);border-radius:2px;background:#2c3138}.mini i.on{background:#FFD84D}
/* kho khối */
.ctabs{display:flex;gap:10px}.ctab{display:flex;align-items:center;gap:8px;background:color-mix(in srgb,var(--c) 18%,#fff);border-radius:20px;padding:6px 14px 6px 8px;border:3px solid transparent;font-size:18px}
.ctab .ic{background:var(--c);border-radius:50%;padding:4px;width:42px!important;height:42px!important}.ctab.on{border-color:var(--c);background:#fff}
.ctabs.v{flex-direction:column}.ctabs.cp .ctab b{display:none}.ctabs.cp .ctab{padding:5px}
.pal.shape{display:flex;gap:16px;flex-wrap:wrap}
.pi{position:relative;width:104px;height:112px;border-radius:20px;background:var(--c);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;box-shadow:0 5px 0 color-mix(in srgb,var(--c) 62%,#000);color:var(--ic)}
.pi em{font-style:normal;font-size:14px;font-weight:600;text-align:center;line-height:1.05;padding:0 4px}
.pal.text{display:flex;flex-direction:column;gap:8px}
.pt{background:var(--c);border-radius:14px;padding:11px 14px;font-size:17px;font-weight:600;color:#fff;box-shadow:0 4px 0 color-mix(in srgb,var(--c) 62%,#000)}.pt.ctrl{color:#2B2200}
/* cổng */
.ports{display:flex;gap:12px}
.sp{display:flex;align-items:center;gap:8px;background:#fff;border:2px solid var(--line);border-radius:22px;padding:6px 14px 6px 8px;font-size:18px}
.spi{display:inline-flex;background:var(--c);border-radius:50%;padding:4px}
.spi .ic{width:28px!important;height:28px!important}
.ports.s .sp b{display:none}.ports.s .sp{padding:5px 8px 5px 6px;gap:5px}
/* thẻ chung */
.card{background:#fff;border-radius:28px;border:2px solid var(--line)}
h2{font-size:26px;color:var(--pine)}
.small{font-size:16px;color:#5d7268}
.note{font-size:15px;color:#5d7268}
.btn{white-space:nowrap;display:inline-flex;align-items:center;gap:8px;border-radius:26px;padding:10px 22px;background:var(--pine);color:#fff;font-weight:700;font-size:20px;box-shadow:0 5px 0 #123a2c}
.btn.g{background:#fff;color:var(--pine);box-shadow:0 5px 0 var(--line);border:2px solid var(--line)}
.badge{display:inline-flex;align-items:center;gap:6px;background:#E5F5EA;color:#146B30;border-radius:20px;padding:4px 12px;font-size:16px;font-weight:700}
.badge.todo{background:#EEF1F0;color:#5d7268}
/* thiết bị */
.dev{padding:20px;display:flex;flex-direction:column;gap:14px;position:relative}
.dev .top{display:flex;align-items:center;gap:12px}.dev .top .name{font-size:24px;font-weight:700;flex:1}
.big{font-size:56px;font-weight:700;line-height:1}.big small{font-size:22px;font-weight:600;color:#5d7268;margin-left:6px}
.gauge{width:150px;height:150px;flex:none}
.bar{height:26px;border-radius:13px;background:#E3EBE7;position:relative;overflow:hidden}.bar i{position:absolute;left:0;top:0;bottom:0;border-radius:13px;background:var(--c)}
.rgbs{display:flex;flex-direction:column;gap:7px;width:200px}.rgbs div{display:flex;align-items:center;gap:8px;font-size:15px;font-weight:700}.rgbs .bar{flex:1;height:14px;border-radius:7px}
.try{display:flex;gap:10px}
.try .btn{padding:8px 16px;font-size:18px;box-shadow:0 4px 0 #123a2c}
.try .btn.m{background:var(--motion);box-shadow:0 4px 0 #1c4590}
.swatch{width:96px;height:96px;border-radius:24px;background:#E5484D;border:5px solid #fff;box-shadow:0 0 0 3px var(--line)}
.empty{color:#8aa196;border:3px dashed var(--line);border-radius:20px;padding:12px;text-align:center}
/* ma trận vẽ */
.grid5{display:grid;grid-template-columns:repeat(5,1fr);gap:12px;background:#15181c;padding:20px;border-radius:30px}
.grid5 i{display:block;aspect-ratio:1;border-radius:16px;background:#2c3138}.grid5 i.on{background:#FFD84D;box-shadow:0 0 22px rgba(255,216,77,.75)}.grid5 i.on2{background:#B58A00}
.prs{display:flex;gap:12px}.prs .pr{background:#15181c;border-radius:14px;padding:8px}
.lv{display:flex;gap:10px;align-items:center}.lv i{width:44px;height:44px;border-radius:12px;display:block;border:3px solid var(--line)}
/* bài học */
.lcard{background:#fff;border-radius:28px;border:2px solid var(--line);overflow:hidden;display:flex;flex-direction:column;position:relative}
.lcard .pic{background:linear-gradient(#EFF5F2,#DDE8E2);display:flex;align-items:center;justify-content:center}
.lcard .tx{padding:12px 16px 14px;display:flex;flex-direction:column;gap:6px}
.lcard h3{font-size:22px}.lcard p{font-size:17px;color:#46594f;line-height:1.25}
.chips{display:flex;gap:10px}.chip{padding:8px 20px;border-radius:24px;background:#fff;border:2px solid var(--line);font-weight:600;font-size:19px;color:#4b6258}.chip.on{background:var(--pine);border-color:var(--pine);color:#fff}
.starb{width:44px;height:44px;border-radius:50%;background:#FFD84D;display:flex;align-items:center;justify-content:center;position:absolute;top:12px;right:12px;box-shadow:0 3px 0 #C99B00}
.starb svg{width:26px;height:26px}
.lvlbar{display:flex;gap:6px;align-items:center;font-size:15px;color:#5d7268}
.dotp{width:12px;height:12px;border-radius:50%;background:#DDE8E2}.dotp.d{background:#F5C400}
.foot{font-size:14px;color:#7d9088}
"""

STAR = '<svg viewBox="0 0 24 24"><polygon points="12,2 14.9,8.8 22,9.4 16.6,14.1 18.2,21 12,17.4 5.8,21 7.4,14.1 2,9.4 9.1,8.8" fill="#fff"/></svg>'

def page(body, extra_css=""):
    return f'<!doctype html><html lang="vi"><meta charset="utf-8"><style>{CSS}{extra_css}</style><body>{body}</body></html>'

# ---------------------------------------------------------------- nội dung chung các màn
def program_canvas(mode):
    if mode == "shape":
        r1 = shape_seq(PROG[:3])
        r2 = shape_seq(PROG[3:])
        return f'<div class="rowline">{r1}</div><div class="rowline">{r2}</div>'
    return text_seq(PROG)

def spark(col, pts, label="30 giây gần nhất"):
    n = len(pts)
    d = " ".join(f"{i*300/(n-1):.0f},{100-v:.0f}" for i, v in enumerate(pts))
    return (f'<div style="flex:1;min-height:70px;background:#F3F7F5;border-radius:18px;position:relative;overflow:hidden">'
            f'<svg viewBox="0 0 300 100" preserveAspectRatio="none" style="width:100%;height:100%"><polyline points="{d}" fill="none" stroke="{col}" stroke-width="4" stroke-linejoin="round" vector-effect="non-scaling-stroke"/></svg>'
            f'<span class="note" style="position:absolute;left:12px;top:6px">{label}</span></div>')

def cards_dev(variant):
    """4 thẻ cổng cho màn thiết bị. trả về list html."""
    gauge = ('<svg class="gauge" viewBox="0 0 150 150"><circle cx="75" cy="75" r="62" fill="#fff" stroke="#E3EBE7" stroke-width="14"/>'
             '<path d="M75 13A62 62 0 0 1 137 75" fill="none" stroke="#2E6FD8" stroke-width="14" stroke-linecap="round"/>'
             '<g transform="rotate(90 75 75)"><rect x="71" y="16" width="8" height="52" rx="4" fill="#16231D"/></g><circle cx="75" cy="75" r="9" fill="#16231D"/>'
             '<text x="75" y="118" text-anchor="middle" font-size="15" font-weight="700" fill="#5d7268" font-family="Segoe UI">0° ở trên</text></svg>')
    c1 = (f'<div class="card dev motion"><div class="top">{port("▲",40,True)}<span class="spi motion">{ico("turn",36)}</span><span class="name">Motor ▲</span><span class="badge">Đang nối</span></div>'
          f'<div style="display:flex;gap:18px;align-items:center">{gauge}<div><div class="big">128<small>độ</small></div><div class="small" style="margin-top:6px">2,4 vòng · 36 độ/giây</div></div></div>'
          f'<div class="try"><span class="btn m">↺ Quay thử</span><span class="btn m">Quay thử ↻</span><span class="btn g">Về 0°</span></div>{spark("#2E6FD8",[10,10,30,55,80,90,90,70,40,20,50,80,100,100])}</div>')
    c2 = (f'<div class="card dev event"><div class="top">{port("★",40,True)}<span class="spi event">{ico("waitcolor",36)}</span><span class="name">Cảm biến màu ★</span><span class="badge">Đang nối</span></div>'
          f'<div style="display:flex;gap:22px;align-items:center"><div class="swatch"></div><div><div class="big" style="font-size:46px">Đỏ</div><div class="small" style="margin-top:6px">độ sáng 71%</div></div>'
          f'<div class="rgbs"><div>R<span class="bar event" style="--c:#E5484D"><i style="width:92%"></i></span></div><div>G<span class="bar" style="--c:#2E9E57"><i style="width:18%;background:#2E9E57"></i></span></div><div>B<span class="bar"><i style="width:22%;background:#2E88E8"></i></span></div></div></div>'
          f'<div class="small">Đưa vật màu trước cảm biến, số đo đổi ngay.</div>{spark("#E5484D",[20,20,20,70,90,90,90,40,25,25,60,90,92,92],"độ đỏ")}</div>')
    c3 = (f'<div class="card dev event"><div class="top">{port("●",40,True)}<span class="spi event">{ico("ifdist",36)}</span><span class="name">Khoảng cách ●</span><span class="badge">Đang nối</span></div>'
          f'<div class="big">14<small>cm</small></div><div class="bar" style="--c:#F28C28"><i style="width:28%"></i></div>'
          f'<div style="display:flex;justify-content:space-between" class="small"><span>gần 0</span><span>vạch "gần" &lt; 10 cm</span><span>xa 50</span></div>{spark("#F28C28",[80,78,70,60,45,30,28,28,35,50,60,45,30,28],"cm")}</div>')
    c4 = (f'<div class="card dev motion"><div class="top">{port("■",40,True)}<span class="spi motion">{ico("turn",36)}</span><span class="name">Motor ■</span><span class="badge">Đang nối</span></div>'
          f'<div class="big">0<small>độ</small></div><div class="small">đang đứng yên</div>'
          f'<div class="try"><span class="btn m">↺ Quay thử</span><span class="btn m">Quay thử ↻</span></div>{spark("#2E6FD8",[5,5,5,5,5,5,5,5,5,5,5,5,5,5])}</div>')
    return [c1, c2, c3, c4]

def lesson_data():
    return [
        ("car", "Xe đi thẳng 2 vòng bánh", "Lắp xe, cho 2 motor chạy tiến đúng 2 vòng rồi dừng.", True, "Xe"),
        ("sensorcar", "Dừng trước vạch đỏ", "Xe chạy đến khi cảm biến màu thấy đỏ thì dừng.", True, "Màu"),
        ("gate", "Rào chắn tự nâng", "Khi vật đến gần dưới 10 cm, rào quay lên 90 độ.", False, "Khoảng cách"),
        ("lamp", "Đèn tín hiệu", "Bấm nút hub: hiện hình đèn đỏ, chờ 3 giây, đổi sang xanh.", False, "Đèn và âm"),
        ("spinner", "Đĩa quay theo giây", "Motor quay đĩa 3 giây rồi đổi chiều.", False, "Motor"),
        ("dance", "Robot nhảy theo nhạc", "Kết hợp lặp, đèn ma trận và âm thanh.", False, "Tổng hợp"),
    ]

def lesson_card(d, w=380, h=None, big=False):
    k, t, g, done, tag = d
    star = f'<span class="starb">{STAR}</span>' if done else ""
    foot = '<span class="badge">Đã xong</span>' if done else '<span class="badge todo">Chưa làm</span>'
    return (f'<div class="lcard" style="width:{w}px"><div class="pic" style="height:{int(w*0.52)}px">{model_svg(k, int(w*0.8))}</div>{star}'
            f'<div class="tx"><span class="small">{tag}</span><h3>{t}</h3><p>{g}</p><div>{foot}</div></div></div>')

# ================================================================= PHƯƠNG ÁN A – "Xưởng ngang"
def A_prog(mode):
    pal = pal_shape("motion") if mode == "shape" else pal_text("motion")
    body = (topbar(0) +
            f'<div style="flex:1;display:flex;min-height:0;gap:16px;padding:16px">'
            f'<aside class="card" style="width:292px;padding:14px;display:flex;flex-direction:column;gap:12px">{cat_tabs("motion", True)}<div class="small" style="margin-top:4px">Chạm khối để thêm vào chương trình</div><div style="flex:1;overflow:hidden;padding-top:12px">{pal}</div></aside>'
            f'<main class="card" style="flex:1;padding:18px 20px;display:flex;flex-direction:column;overflow:hidden"><div style="display:flex;align-items:center;gap:12px;margin-bottom:18px"><h2>Chương trình của mình</h2><span class="sp1"></span>'
            f'<div class="hb">{UNDO}</div><div class="hb">{TRASH}</div>{toggle(mode)}</div>{program_canvas(mode)}</main>'
            f'<div style="width:132px;display:flex;flex-direction:column;justify-content:center">{runbtns()}</div></div>'
            f'<footer style="height:86px;background:#fff;border-top:2px solid var(--line);display:flex;align-items:center;gap:16px;padding:0 20px"><span class="small" style="width:112px">Cổng của hub</span>{status_ports()}<span class="sp1"></span><span class="note">tự nhận khối qua điện trở ID · TODO chốt giao thức</span></footer>')
    return page(body, ".card{box-shadow:0 3px 0 rgba(0,0,0,.05)}")

def A_dev():
    cards = cards_dev("A")
    hub = (f'<div class="card dev" style="width:330px"><div class="top"><span class="name">Hub A-07</span><span class="badge">Đang nối</span></div>{hub_svg(290)}'
           f'<div style="display:flex;justify-content:space-between;align-items:center"><div><div class="small">Pin</div><div class="big" style="font-size:38px">82<small>%</small></div></div>'
           f'<div><div class="small">Nghiêng (gyro)</div><div class="big" style="font-size:38px">12<small>°</small></div></div></div>'
           f'<div class="try"><span class="btn g">Hiện hình thử</span><span class="btn g">Bíp thử</span></div>{spark("#1E5A45",[50,52,55,60,58,50,45,50,56,62,58,52,50,50],"nghiêng (gyro)")}</div>')
    body = (topbar(1) + f'<div style="flex:1;display:flex;gap:16px;padding:16px;min-height:0"><div style="flex:1;display:grid;grid-template-columns:1fr 1fr;grid-template-rows:1fr 1fr;gap:16px">{"".join(cards)}</div>{hub}</div>')
    return page(body)

def A_lesson():
    ds = lesson_data()
    body = (topbar(2) + '<div style="flex:1;padding:18px 22px;display:flex;flex-direction:column;gap:16px;min-height:0">'
            '<div style="display:flex;align-items:center;gap:20px"><h2 style="font-size:30px">Thử thách</h2><div class="chips"><span class="chip on">Tất cả</span><span class="chip">Xe</span><span class="chip">Cảm biến</span><span class="chip">Đèn và âm</span></div><span class="sp1"></span><span class="small">Sao = đã làm xong, không chấm điểm</span></div>'
            f'<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:20px">{"".join(lesson_card(d, 410) for d in ds)}</div></div>')
    return page(body)

def matrix_draw(side=420, with_side=True):
    pat = {(0, 1), (0, 3), (1, 0), (1, 1), (1, 2), (1, 3), (1, 4), (2, 0), (2, 1), (2, 2), (2, 3), (2, 4), (3, 1), (3, 2), (3, 3), (4, 2)}
    dim = {(0, 0), (4, 2 + 0) if False else (0, 4)}
    cells = "".join(f'<i class="{"on" if (r,c) in pat else ("on2" if (r,c) in dim else "")}"></i>' for r in range(5) for c in range(5))
    lv = '<div class="lv"><span class="small">Độ sáng</span><i style="background:#6b5300"></i><i style="background:#B58A00"></i><i style="background:#FFD84D;border-color:#16231D"></i></div>'
    return f'<div class="grid5" style="width:{side}px">{cells}</div>', lv

def A_matrix():
    grid, lv = matrix_draw(660)
    pres = "".join(f'<div class="pr">{mini(p, 14)}</div>' for p in (HEART, {(0, 2), (1, 1), (1, 3), (2, 0), (2, 4), (3, 1), (3, 3), (4, 2)}, {(0, 0), (0, 4), (1, 1), (1, 3), (2, 2), (3, 1), (3, 3), (4, 0), (4, 4)}, {(1, 1), (1, 3), (3, 0), (3, 4), (4, 1), (4, 2), (4, 3)}))
    body = (topbar(0) + '<div style="flex:1;display:flex;gap:20px;padding:18px;min-height:0">'
            f'<div class="card" style="flex:1;padding:22px;display:flex;gap:30px;align-items:flex-start"><div><h2 style="margin-bottom:14px">Vẽ hình cho ma trận đèn</h2>{grid}</div>'
            f'<div style="display:flex;flex-direction:column;gap:20px;flex:1"><div class="small">Chạm ô để bật/tắt. Chạm lại để đổi độ sáng.</div>{lv}'
            f'<div><div class="small" style="margin-bottom:8px">Hình có sẵn</div><div class="prs">{pres}</div></div>'
            f'<div style="display:flex;gap:12px"><span class="btn g">Xóa hết</span><span class="btn g">Lật ↔</span></div><span class="sp1"></span>'
            f'<div style="display:flex;align-items:center;gap:16px">{mini(HEART, 10)}<span class="btn" style="font-size:22px;padding:14px 26px">Xong, thêm vào chương trình</span></div></div></div>'
            f'<div style="width:132px;display:flex;flex-direction:column;justify-content:center">{runbtns()}</div></div>')
    return page(body)

# ================================================================= PHƯƠNG ÁN B – "Hub ở giữa"
def B_hubstage():
    pl = ""
    for s, n, ic, cat in PORT_STATE:
        pl += (f'<div class="sp {cat}" style="width:100%">{port(s, 32, True)}<span class="spi {cat}">{ico(ic, 30)}</span><b>{n}</b></div>')
    return (f'<div class="card" style="display:flex;align-items:center;gap:26px;padding:8px 24px;margin:12px 16px 0"><div style="display:flex;flex-direction:column"><div class="small">Hub A-07 · đang nối</div>{hub_svg(250)}</div>'
            f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;flex:1">{pl}</div>'
            f'<div style="display:flex;flex-direction:column;gap:10px;align-items:flex-start"><div class="small">Pin</div><div class="big" style="font-size:40px">82<small>%</small></div><div class="small">Nghiêng 12°</div></div></div>')

def B_prog(mode):
    cap = "Nhấn vào cổng trên hub để xem hoặc thử khối đang cắm"
    pal = ""
    if mode == "shape":
        pal = (f'<div style="display:flex;gap:18px;align-items:center;flex:1">'
               f'{cat_tabs("motion", compact=True)}<span style="width:3px;height:90px;background:var(--line)"></span>{pal_shape("motion")}</div>')
    else:
        pal = (f'<div style="display:flex;gap:18px;align-items:center;flex:1">{cat_tabs("motion", compact=True)}<span style="width:3px;height:90px;background:var(--line)"></span>'
               f'<div class="pal text" style="flex-direction:row;flex-wrap:wrap;gap:8px">{"".join(f"<div class=\"pt motion\">{html.escape(t)}</div>" for t in TEXT_PAL["motion"][:3])}</div></div>')
    body = (topbar(0, toggle(mode)) + B_hubstage() +
            f'<div style="flex:1;display:flex;gap:16px;padding:14px 16px 0;min-height:0"><main class="card" style="flex:1;padding:14px 20px;overflow:hidden">{program_canvas(mode)}</main>'
            f'<div style="width:132px;display:flex;flex-direction:column;justify-content:center">{runbtns(sm=True)}</div></div>'
            f'<footer style="height:{150 if mode=='shape' else 96}px;margin:12px 16px 14px;background:#fff;border:2px solid var(--line);border-radius:28px;display:flex;align-items:center;padding:0 22px">{pal}</footer>')
    return page(body, ".rowline{margin-bottom:16px}.sb{height:150px}.lvl{display:none}.tb{height:50px;margin-bottom:7px;font-size:20px}.tb .ic{width:34px!important;height:34px!important}.tkids{margin-bottom:7px}.conn b{font-size:17px}.hb{width:48px;height:48px}" + (".pt{padding:8px 12px}" ))

def B_dev():
    cards = [c.replace("Quay thử ↻", "Thử ↻").replace("↺ Quay thử", "↺ Thử") for c in cards_dev("B")]
    stage = (f'<div style="display:flex;align-items:center;justify-content:center;gap:40px;padding:6px 0"><div>{hub_svg(520)}</div>'
             f'<div style="display:flex;flex-direction:column;gap:14px"><div class="card" style="padding:14px 24px"><div class="small">Pin</div><div class="big">82<small>%</small></div></div>'
             f'<div class="card" style="padding:14px 24px"><div class="small">Nghiêng (gyro)</div><div class="big">12<small>°</small></div></div>'
             f'<div class="try"><span class="btn g">Hiện hình thử</span><span class="btn g">Bíp thử</span></div></div></div>')
    # thẻ bên dưới nhỏ gọn: ép chiều cao
    body = (topbar(1) + f'<div style="flex:1;padding:12px 18px;display:flex;flex-direction:column;gap:12px;min-height:0">{stage}'
            f'<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:12px;flex:1;min-height:0;align-items:start">{"".join(cards)}</div></div>')
    return page(body, ".dev{padding:14px;gap:10px}.gauge{width:104px;height:104px}.big{font-size:44px}.swatch{width:64px;height:64px}.rgbs{display:none}.dev .top .name{font-size:19px}.dev .top .badge{display:none}.dev .top .pb{width:34px!important;height:34px!important}.dev .top .spi{display:none}.try .btn{padding:7px 12px;font-size:16px}.dev>div[style*='min-height:70px']{flex:none!important;height:330px}")

def B_lesson():
    ds = lesson_data()
    cur = ds[2]
    k, t, g, done, tag = cur
    steps = ["Lắp mô hình rào chắn theo hình (motor ▲ ở trục rào).", "Cắm cảm biến khoảng cách vào cổng ●.", "Ghép khối: Nếu gần &lt; 10 cm → motor ▲ quay 90 độ.", "Bấm Chạy, đưa tay lại gần. Rào có nâng lên không?"]
    sl = "".join(f'<div style="display:flex;gap:14px;align-items:flex-start;margin-bottom:12px"><span style="width:38px;height:38px;border-radius:50%;background:var(--pine);color:#fff;font-weight:700;display:flex;align-items:center;justify-content:center;flex:none">{i+1}</span><span style="font-size:21px;line-height:1.25;padding-top:4px">{s}</span></div>' for i, s in enumerate(steps))
    hint = "".join(f'<div class="pi {c}">{pbs}{ico(i,52)}<em>{l}</em></div>' for c,i,l,pbs in [('motion','turn','Motor quay','<span class=pbs>'+port('▲',22,True)+'</span>'),('event','button','Khi nhấn nút',''),('ctrl','ifdist','Nếu gần','<span class=pbs>'+port('●',22,True)+'</span>')])
    strip = "".join(f'<div class="lcard" style="width:200px;flex:none;{"outline:5px solid var(--pine);outline-offset:2px" if d is cur else ""}"><div class="pic" style="height:96px">{model_svg(d[0], 150)}</div>{"<span class=starb style=width:34px;height:34px;top:8px;right:8px>"+STAR+"</span>" if d[3] else ""}<div class="tx" style="padding:8px 12px 10px"><h3 style="font-size:17px">{d[1]}</h3></div></div>' for d in ds)
    body = (topbar(2) + '<div style="flex:1;padding:16px 20px;display:flex;flex-direction:column;gap:14px;min-height:0">'
            f'<div style="display:flex;gap:20px;flex:1;min-height:0"><div class="card" style="width:560px;padding:20px;display:flex;flex-direction:column;gap:12px"><span class="small">Thử thách 3 · {tag}</span><h2 style="font-size:32px">{t}</h2><div class="pic lcard" style="border:0;background:linear-gradient(#EFF5F2,#DDE8E2);align-items:center;padding:20px 0;flex:1;justify-content:center">{model_svg(k, 500)}</div></div>'
            f'<div class="card" style="flex:1;padding:22px 26px;display:flex;flex-direction:column"><div class="small" style="margin-bottom:6px">Mục tiêu</div><div style="font-size:26px;font-weight:700;margin-bottom:18px;line-height:1.2">{g}</div>{sl}<div class="small" style="margin:10px 0">Khối cần dùng</div><div class="pal shape">{hint}</div><span class="sp1"></span>'
            f'<div style="display:flex;gap:14px"><span class="btn" style="font-size:23px;padding:14px 28px">Mở chương trình</span><span class="btn g" style="font-size:23px;padding:14px 28px">Em làm xong rồi</span></div></div></div>'
            f'<div style="display:flex;gap:14px;overflow:hidden;padding-bottom:8px">{strip}<div class="lcard" style="width:200px;flex:none;opacity:.6"></div></div></div>')
    return page(body)

def B_matrix():
    grid, lv = matrix_draw(560)
    body = (topbar(0) +
            '<div style="flex:1;display:flex;gap:18px;padding:18px;min-height:0">'
            f'<div class="card" style="padding:22px;display:flex;flex-direction:column;gap:14px;align-items:center;width:640px"><h2>Vẽ hình cho ma trận đèn</h2>{grid}{lv}</div>'
            f'<div style="flex:1;display:flex;flex-direction:column;gap:16px"><div class="card" style="padding:20px;display:flex;align-items:center;gap:30px"><div>{hub_svg(360)}</div><div class="small" style="font-size:19px">Hình hiện cả trên ma trận của hub khi em chạm ô.</div></div>'
            f'<div class="card" style="padding:20px"><div class="small" style="margin-bottom:10px">Hình có sẵn</div><div class="prs">{"".join(f"<div class=pr>{mini(p,16)}</div>" for p in (HEART,{(0,2),(1,1),(1,3),(2,0),(2,4),(3,1),(3,3),(4,2)},{(0,0),(0,4),(1,1),(1,3),(2,2),(3,1),(3,3),(4,0),(4,4)},{(1,1),(1,3),(3,0),(3,4),(4,1),(4,2),(4,3)}))}</div></div>'
            f'<span class="sp1"></span><div style="display:flex;gap:12px;align-items:center"><span class="btn g">Xóa hết</span><span class="btn g">Lật ↔</span><span class="sp1"></span><span class="btn" style="font-size:22px;padding:14px 26px">Xong, thêm vào chương trình</span></div></div></div>')
    return page(body)

# ================================================================= PHƯƠNG ÁN C – "Kho dưới, nối tiếp cấp 1"
def C_ports_top():
    return f'<div style="display:flex;align-items:center;gap:8px"><span class="small">Cổng</span>{status_ports("s")}</div>'

def C_prog(mode):
    if mode == "shape":
        main = (f'<div style="flex:1;display:flex;gap:16px;padding:16px 16px 0;min-height:0"><main class="card" style="flex:1;padding:20px 22px;overflow:hidden">{program_canvas(mode)}</main>'
                f'<div style="width:140px;display:flex;flex-direction:column;justify-content:center">{runbtns()}</div></div>'
                f'<div class="card" style="margin:14px 16px 16px;padding:12px 18px;display:flex;flex-direction:column;gap:12px;background:#E6EAF4;border-color:#D4DBEC">'
                f'{cat_tabs("motion")}<div style="display:flex;gap:16px;align-items:flex-end;height:134px"><div style="flex:1">{pal_shape("motion")}</div></div></div>')
        css = ".pi{width:130px;height:128px}.pal.shape{flex-wrap:nowrap}.pi em{font-size:16px}"
    else:
        main = (f'<div style="flex:1;display:flex;gap:16px;padding:16px;min-height:0">'
                f'<aside class="card" style="width:316px;padding:14px;display:flex;flex-direction:column;gap:12px;background:#E6EAF4;border-color:#D4DBEC">{cat_tabs("motion", True)}<div style="flex:1;overflow:hidden">{pal_text("motion")}</div></aside>'
                f'<main class="card" style="flex:1;padding:18px 20px;overflow:hidden">{program_canvas(mode)}</main>'
                f'<div style="width:140px;display:flex;flex-direction:column;justify-content:center">{runbtns()}</div></div>')
        css = ""
    return page(topbar(0, C_ports_top() + toggle(mode)) + main, css + ".conn b{font-size:17px}header{gap:10px}.tab{padding:9px 18px}.lvl,.logo b,.wf,.hb.dim{display:none}.hb{flex:none}header .small{display:none}")

def C_dev():
    gauge_small = ('<svg width="110" height="110" viewBox="0 0 150 150"><circle cx="75" cy="75" r="62" fill="#fff" stroke="#E3EBE7" stroke-width="16"/>'
                   '<path d="M75 13A62 62 0 0 1 137 75" fill="none" stroke="#2E6FD8" stroke-width="16" stroke-linecap="round"/>'
                   '<g transform="rotate(90 75 75)"><rect x="70" y="18" width="10" height="52" rx="5" fill="#16231D"/></g><circle cx="75" cy="75" r="10" fill="#16231D"/></svg>')
    def row(sym, name, cat, ic, mid, right):
        return (f'<div class="card {cat}" style="display:flex;align-items:center;gap:20px;padding:12px 22px;flex:1">{port(sym,48,True)}<span class="spi {cat}" style="padding:6px">{ico(ic,44)}</span>'
                f'<div style="width:210px;font-size:26px;font-weight:700">{name}</div><div style="flex:1;display:flex;align-items:center;gap:20px">{mid}</div><div class="try">{right}</div></div>')
    r1 = row("▲", "Motor ▲", "motion", "turn", f'{gauge_small}<div class="big">128<small>độ</small></div><span class="small">2,4 vòng</span><div style="flex:1;max-width:380px;height:90px;display:flex;margin-left:20px">{spark("#2E6FD8",[10,10,30,55,80,90,90,70,40,20,50,80,100,100])}</div>', '<span class="btn m">↺ Thử</span><span class="btn m">Thử ↻</span><span class="btn g">Về 0°</span>')
    r2 = row("■", "Motor ■", "motion", "turn", f'<div class="big">0<small>độ</small></div><span class="small">đang đứng yên</span><div style="flex:1;max-width:380px;height:90px;display:flex;margin-left:20px">{spark("#2E6FD8",[5]*14)}</div>', '<span class="btn m">↺ Thử</span><span class="btn m">Thử ↻</span>')
    r3 = row("★", "Màu ★", "event", "waitcolor", '<div class="swatch" style="width:72px;height:72px;border-radius:18px"></div><div class="big">Đỏ</div><div class="rgbs" style="margin-left:20px"><div>R<span class="bar"><i style="width:92%;background:#E5484D"></i></span></div><div>G<span class="bar"><i style="width:18%;background:#2E9E57"></i></span></div><div>B<span class="bar"><i style="width:22%;background:#2E88E8"></i></span></div></div>', '<span class="badge">Đang nối</span>')
    r4 = row("●", "Khoảng cách ●", "event", "ifdist", '<div class="big">14<small>cm</small></div><div class="bar" style="--c:#F28C28;flex:1;max-width:340px"><i style="width:28%"></i></div><span class="small">vạch "gần" &lt; 10 cm</span>', '<span class="badge">Đang nối</span>')
    hubrow = (f'<div class="card" style="display:flex;align-items:center;gap:26px;padding:8px 22px;background:#FFF9E1"><div style="width:48px;height:48px;border-radius:14px;background:#F5C400"></div><div style="font-size:24px;font-weight:700;width:210px">Hub A-07</div>'
              f'<div class="small">Pin</div><div class="big" style="font-size:36px">82<small>%</small></div><div class="small" style="margin-left:20px">Nghiêng</div><div class="big" style="font-size:36px">12<small>°</small></div><span class="sp1"></span><div class="try"><span class="btn g">Hiện hình thử</span><span class="btn g">Bíp thử</span></div></div>')
    body = topbar(1) + f'<div style="flex:1;padding:14px 18px;display:flex;flex-direction:column;gap:12px;min-height:0">{r1}{r2}{r3}{r4}{hubrow}</div>'
    return page(body, ".rgbs .bar{height:14px}")

def C_lesson():
    ds = lesson_data()
    def row(d, i):
        k, t, g, done, tag = d
        st = f'<span class="starb" style="position:static">{STAR}</span>' if done else '<span class="starb" style="position:static;background:#E6EAF0;box-shadow:0 3px 0 #C9D0D8">' + STAR.replace("#fff", "#B5BFC8") + '</span>'
        return (f'<div class="card" style="display:flex;align-items:center;gap:22px;padding:8px 22px 8px 8px;{"border:4px solid var(--pine)" if i==2 else ""}">'
                f'<div class="pic" style="width:260px;height:116px;border-radius:20px;background:linear-gradient(#EFF5F2,#DDE8E2);display:flex;align-items:center;justify-content:center">{model_svg(k,170)}</div>'
                f'<div style="flex:1"><span class="small">{i+1} · {tag}</span><h3 style="font-size:25px">{t}</h3><p style="font-size:18px;color:#46594f">{g}</p></div>{st}'
                f'<span class="btn{"" if not done else " g"}" style="font-size:20px">{"Làm lại" if done else "Bắt đầu"}</span></div>')
    rows = "".join(row(d, i) for i, d in enumerate(ds[:5]))
    body = topbar(2) + (f'<div style="flex:1;padding:14px 22px;display:flex;flex-direction:column;gap:10px;min-height:0"><div style="display:flex;align-items:center;gap:16px"><h2 style="font-size:30px">Thử thách · bộ "Xe và cảm biến"</h2><span class="sp1"></span><span class="small">Sao = đã làm xong, không chấm điểm</span></div>{rows}</div>')
    return page(body)

def C_matrix():
    grid, lv = matrix_draw(560)
    pres = "".join(f'<div class="pr">{mini(p, 13)}</div>' for p in (HEART, {(0, 2), (1, 1), (1, 3), (2, 0), (2, 4), (3, 1), (3, 3), (4, 2)}, {(0, 0), (0, 4), (1, 1), (1, 3), (2, 2), (3, 1), (3, 3), (4, 0), (4, 4)}))
    body = (topbar(0, C_ports_top()) + '<div style="flex:1;display:flex;gap:16px;padding:16px;min-height:0">'
            f'<div class="card" style="flex:1;padding:22px;display:flex;gap:30px;justify-content:center;align-items:center">{grid}'
            f'<div style="display:flex;flex-direction:column;gap:18px;width:380px"><h2>Vẽ hình cho ma trận đèn</h2><div class="small">Chạm ô để bật/tắt.</div>{lv}<div class="prs">{pres}</div><div style="display:flex;gap:12px"><span class="btn g">Xóa hết</span><span class="btn g">Lật ↔</span></div>'
            f'<span class="btn" style="font-size:22px;padding:14px 26px;justify-content:center">Xong, thêm vào chương trình</span></div></div>'
            f'<div style="width:140px;display:flex;flex-direction:column;justify-content:center">{runbtns()}</div></div>')
    return page(body, ".lvl{display:none}.tab{padding:9px 18px}")

# ---------------------------------------------------------------- danh sách ảnh
SCREENS = {
    "A": [("1-soan-hinh", lambda: A_prog("shape")), ("2-soan-chu", lambda: A_prog("text")), ("3-thiet-bi", A_dev),
          ("4-bai-hoc", A_lesson), ("5-ma-tran", A_matrix)],
    "B": [("1-soan-hinh", lambda: B_prog("shape")), ("2-soan-chu", lambda: B_prog("text")), ("3-thiet-bi", B_dev),
          ("4-bai-hoc", B_lesson), ("5-ma-tran", B_matrix)],
    "C": [("1-soan-hinh", lambda: C_prog("shape")), ("2-soan-chu", lambda: C_prog("text")), ("3-thiet-bi", C_dev),
          ("4-bai-hoc", C_lesson), ("5-ma-tran", C_matrix)],
}

def shot(html_path, png_path):
    cmd = [BROWSER, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
           "--window-size=1366,1024", f"--screenshot={png_path}", "file:///" + html_path.replace("\\", "/")]
    subprocess.run(cmd, check=True, capture_output=True, timeout=90)

def main():
    which = sys.argv[1:] or list(SCREENS)
    for v in which:
        for name, fn in SCREENS[v]:
            hp = os.path.join(SRC, f"app-{v}-{name}.html")
            pp = os.path.join(OUT, f"app-{v}-{name}.png")
            with open(hp, "w", encoding="utf-8") as f:
                f.write(fn())
            shot(hp, pp)
            print("ok", pp)

if __name__ == "__main__":
    main()
