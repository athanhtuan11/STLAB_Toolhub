"""Chi tiet dung chung giua hub (build_hub.py) va ban in thu (build_fit_test_hub.py) - 1 nguon so: hub-params.json."""


def poly_xz(m, B, pts, y0, y1):
    """Da giac (x, z) dun doc Y tu y0 toi y1, join vao than B."""
    m.A("sketch.create", plane={"origin": [0.0, y1, 0.0], "x_dir": [1.0, 0.0, 0.0], "y_dir": [0.0, 0.0, 1.0]})
    m.A("sketch.line", points=[[round(a, 4), round(b, 4)] for a, b in pts], closed=True)
    m.A("sketch.finish")
    m.A("solid.extrude", distance=y1 - y0, operation="join", targets=[B])   # phap tuyen x_dir x y_dir = -Y


def devkit_hold(m, B, D, dx0, dx1, dy0, FL, pcb_z0, k, tag, wall_x=None):
    """Giu ESP32-DevKitC V4 up (Tuan 2026-12-16): mo chan co dinh dau anten + 2 lay bam dau USB.
    dx0 = mep PCB phia USB, dx1 = dau anten, dy0 = mep PCB truoc, pcb_z0 = mat duoi PCB, wall_x = mat trong vach trai (hub)."""
    H, c = D['hold'], D['clear']
    yc = dy0 + D['w'] / 2
    # mo anten: de len mat tren anten (ngang pcb_z0), noi vao vien cuoi
    hz0 = pcb_z0 + H['ant_hook_gap']
    m.box(B, "join", (dx1 + c - H['ant_hook_reach'], dx1 + c + 0.05), (yc - H['ant_hook_w'] / 2, yc + H['ant_hook_w'] / 2),
          (hz0, hz0 + H['ant_hook_t']))
    # 2 lay bam dau USB
    xa, xb = dx0 + H['usb_latch_x'][0], dx0 + H['usb_latch_x'][1]
    tip = dx0 + H['usb_latch_tip']
    hb = pcb_z0 + D['t'] + H['usb_latch_gap']
    pts = [(xa, FL - 0.05), (xb, FL - 0.05), (xb, hb), (tip, hb), (tip, hb + 0.3), (xb, hb + H['usb_latch_ramp']), (xa, hb + H['usb_latch_ramp'])]
    for y in H['usb_latch_y']:
        poly_xz(m, B, pts, dy0 + y - H['usb_latch_w'] / 2, dy0 + y + H['usb_latch_w'] / 2)
    # kiem
    gap_usb = -H['usb_latch_x'][1]                      # khe mep PCB -> mat tay lay
    k.ge('%s: mo anten de anten (bo lech ve USB)' % tag, H['ant_hook_reach'] - c - gap_usb, 0.5)
    k.ge('%s: lay USB de PCB (bo lech ve anten)' % tag, H['usb_latch_tip'] - c, 0.3)
    flex = H['usb_latch_tip'] - c                        # nhun khi lap (bo day sat vien anten)
    t_arm, L = xb - xa, hb - FL
    k.le('%s: bien dang tay lay (PETG <= 2 %%)' % tag, 1.5 * t_arm * flex / L ** 2 * 100, 2.0)
    usb_half = D.get('usb_w', 7.5) / 2 + 0.5             # o cam USB (Type-C 8,94) giua bo + 0,5
    k.ge('%s: lay -> o cam USB (y)' % tag, min(abs(y - D['w'] / 2) for y in H['usb_latch_y']) - H['usb_latch_w'] / 2 - usb_half, 0.5)
    k.ge('%s: lay -> hang chan (y)' % tag, min(min(y, D['w'] - y) for y in H['usb_latch_y']) - H['usb_latch_w'] / 2 - (1.8 + 1.27), 0.5)
    if wall_x is not None:
        k.ge('%s: tay lay -> vach trai (cho nhun)' % tag, xa - wall_x, flex)


def charger_posts(m, B, CH, by0, floor_z, bz0, k, tag='sac'):
    """2 tru vit O5 lo O1,5 (vit nhon) duoi 2 lo oc mach sac CN3302 - dau BAT (canh ngan truoc, y nho), dinh = mat go ke.
    Lo tinh tren bo that board_w (o w rong hon) - Tuan 2026-12-16 vong 3. Tra ve [(x, y)]."""
    bf = by0 + CH['clear']                              # mep truoc (canh BAT) cua bo that
    pts = []
    for a, e, s in CH.get('holes_edge', []):
        x, y = s * (CH['board_w'] / 2 - e), bf + a
        m.cyl(B, "join", CH['post_d'], floor_z - 0.05, bz0, x, y)
        m.cyl(B, "cut", CH['post_hole_d'], floor_z - 0.3, bz0 + 0.1, x, y)
        pts.append((x, y))
    if pts:
        k.ge('%s: lo vit cach mep bo' % tag, min(CH['holes_edge'][0][0], CH['holes_edge'][0][1]) - CH['post_hole_d'] / 2, 1.0)
        k.ge('%s: tru vit trong o (x)' % tag, (CH['w'] / 2 + CH['clear']) - (abs(pts[0][0]) + CH['post_d'] / 2), -1.5)
    return pts
