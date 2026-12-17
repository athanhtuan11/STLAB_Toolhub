"""Mo phong dong luc hoc straw-copter v0.3 (2026-12-17) - mo hinh tap trung, KHONG phai CFD.
Bong (ap dP, the tich V) -> 3 ong hut (ton that ma sat + cut uon, + bom ly tam 1/2 rho (wR)^2) -> 3 voi dau canh:
  momen phan luc  Q_jet = mdot * R * (v_rel - wR) * cos(nghieng)    (khi vao tam khong co momen dong luong)
  luc nang canh   BEMT: phan tu canh phang Cl=2*pi*a (stall ~8 deg), Cd tam phang Re thap, dong cam ung momentum deu
  can quay        canh (Cd) + ong hut (tru tron Cd 1,2) ; can dung bong (cau Cd 0,5)
  quan tinh dung  vat ran + khi trong bong + khoi luong kem theo 1/2 rho V  (khi trong bong KHONG nang nhung VAN co quan tinh)
So TODO (chua do): ap bong, the tich bong, khoi luong vo bong + ong hut, O voi sau khi bop det -> chay quet.
Chay: python maker/balloon-propeller/sim/balloon_copter_sim.py  -> sim/out/*.png + summary.json"""
import json, math, os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
G = json.load(open(os.path.join(HERE, '..', 'solidcraft', 'straw-copter-params.json'), encoding='utf-8'))
RHO, NU, g = 1.2, 1.5e-5, 9.81

BASE = dict(
    dP=2500.0,            # Pa ap bong luc dau  TODO do (ong chu U nuoc: 25 mm H2O = 245 Pa)
    V0=4.0e-3,            # m3 bong 9" thoi ~O20 cm  TODO
    m_print=4.9e-3,       # kg  tu build_straw_copter.py (dac 100 %; slicer 5,9 g ca thuoc thu 0,7 g)
    m_straw=3 * 0.4e-3,   # kg  TODO can
    m_latex=2.5e-3,       # kg  vo bong 9"  TODO can
    d_noz=2.5e-3,         # m   O tuong duong voi sau khi bop det dau ong  TODO
    pitch=13.0,           # deg goc canh
    tilt=15.0,            # deg voi chuc xuong
    d_straw_i=4.4e-3,     # m   long ong hut (O ngoai 5,0 - vach)  TODO
    R_tip=G['straw_r1'] * 1e-3, r_b0=G['blade_r0'] * 1e-3, L_b=G['blade_len'] * 1e-3,
    c=G['blade_chord'] * 1e-3, d_straw=G['straw_d'] * 1e-3, R_ball=0.10,
)


def cl_cd(a, Re):
    a_s = math.radians(8)
    cl = 2 * math.pi * a if abs(a) < a_s else 0.9 * math.sin(2 * a)
    cd0 = max(0.02, 2.66 / math.sqrt(max(Re, 50)))           # tam phang 2 mat, lop bien tang
    return cl, cd0 + 1.8 * math.sin(a) ** 2


def rotor(w, vz, p, vi_guess=0.3):
    """Luc nang + momen can canh (BEMT, dong cam ung deu). Tra T, Q_drag, vi."""
    rs = np.linspace(p['r_b0'], p['r_b0'] + p['L_b'], 20); dr = rs[1] - rs[0]
    A = math.pi * (p['r_b0'] + p['L_b']) ** 2
    th = math.radians(p['pitch']); vi = vi_guess
    for _ in range(30):
        T = Q = 0.0
        for r in rs:
            ut, up = w * r, vz + vi
            U2 = ut * ut + up * up; phi = math.atan2(up, max(ut, 1e-6))
            cl, cd = cl_cd(th - phi, math.sqrt(U2) * p['c'] / NU)
            q = 0.5 * RHO * U2 * p['c'] * dr * 3
            T += q * (cl * math.cos(phi) - cd * math.sin(phi))
            Q += q * (cl * math.sin(phi) + cd * math.cos(phi)) * r
        Tp = max(T, 0.0)
        vi_new = -vz / 2 + math.sqrt((vz / 2) ** 2 + Tp / (2 * RHO * A)) if vz > 0 else math.sqrt(Tp / (2 * RHO * A))
        if abs(vi_new - vi) < 1e-4: break
        vi = 0.5 * vi + 0.5 * vi_new
    # can quay ong hut (tru tron) - phan khong co canh che: tinh ca chieu dai
    Qs = 3 * 0.5 * RHO * w * w * p['d_straw'] * 1.2 * (p['R_tip'] ** 4 - 0.009 ** 4) / 4
    return T, Q + Qs, vi


def jet(w, dP, p):
    """Van toc tuong doi voi + luu luong (Bernoulli + ton that ong + bom ly tam)."""
    An, As = math.pi * p['d_noz'] ** 2 / 4, math.pi * p['d_straw_i'] ** 2 / 4
    head = dP + 0.5 * RHO * (w * p['R_tip']) ** 2
    K = 0.5 + 0.6 + 0.03 * p['R_tip'] / p['d_straw_i']        # vao ong + khop uon + ma sat (f~0,03)
    v = math.sqrt(max(head, 0) * 2 / RHO / (1 + K * (An / As) ** 2))
    return v, 3 * RHO * An * v


def simulate(p, dt=2e-3, t_max=20.0):
    m_solid = p['m_print'] + p['m_straw'] + p['m_latex']
    I = 3 * 0.72e-3 * 0.055 ** 2 + p['m_straw'] * 0.045 ** 2 + (2 / 3) * p['m_latex'] * p['R_ball'] ** 2
    V, w, z, vz, t = p['V0'], 0.0, 0.0, 0.0, 0.0
    log = []; zmax = 0.0; vi = 0.3; airborne = False
    while t < t_max and V > 0:
        dP = p['dP'] * min(1.0, V / (0.2 * p['V0']))           # ap gan khong doi, sut khi bong gan xep
        v, mdot = jet(w, dP, p)
        T, Qd, vi = rotor(w, vz, p, vi)
        tc = math.radians(p['tilt'])
        Qj = mdot * p['R_tip'] * (v - w * p['R_tip']) * math.cos(tc)
        Fz_jet = mdot * v * math.sin(tc)
        R_ball = (3 * V / (4 * math.pi)) ** (1 / 3)
        m_eff = m_solid + RHO * V * 1.5                         # khi trong bong + khoi luong kem theo
        F = T + Fz_jet - m_solid * g - 0.5 * RHO * vz * abs(vz) * 0.5 * math.pi * R_ball ** 2
        if not airborne and F <= 0: F = 0.0
        else: airborne = True
        w += (Qj - Qd) / I * dt
        vz += F / m_eff * dt; z += vz * dt
        if z < 0: z, vz = 0.0, max(vz, 0.0)
        zmax = max(zmax, z); V -= mdot / RHO * dt; t += dt
        log.append((t, w * 60 / (2 * math.pi), T / g * 1000, (T + Fz_jet) / g * 1000, m_solid * 1000, z, v))
    return np.array(log), zmax


def run():
    p = dict(BASE)
    log, zmax = simulate(p)
    i = np.argmax(log[:, 3])
    summ = {'gia_dinh': {k: v for k, v in BASE.items() if k in ('dP', 'V0', 'm_print', 'm_straw', 'm_latex', 'd_noz', 'pitch', 'tilt')},
            'base': {'thoi_gian_xa_s': round(log[-1, 0], 2), 'rpm_max': round(log[:, 1].max()),
                     'luc_nang_max_gf': round(log[i, 3], 2), 'trong_luong_gf': round(log[0, 4], 2),
                     'v_phun_m_s': round(log[0, 6], 1), 'do_cao_max_m': round(zmax, 2)}}
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.2))
    ax[0].plot(log[:, 0], log[:, 1]); ax[0].set(title='Toc do quay', xlabel='t (s)', ylabel='vong/phut')
    ax[1].plot(log[:, 0], log[:, 3], label='luc nang canh + voi'); ax[1].axhline(log[0, 4], color='r', ls='--', label='trong luong')
    ax[1].set(title='Luc nang vs trong luong', xlabel='t (s)', ylabel='gf'); ax[1].legend()
    ax[2].plot(log[:, 0], log[:, 5]); ax[2].set(title=f'Do cao (max {zmax:.2f} m)', xlabel='t (s)', ylabel='m')
    fig.suptitle(f"straw-copter v0.3 - ban goc: dP {p['dP']:.0f} Pa, voi O{p['d_noz']*1e3:.1f}, goc {p['pitch']:.0f} deg, tong {log[0,4]:.1f} g")
    fig.tight_layout(); fig.savefig(os.path.join(OUT, 'base.png'), dpi=90); plt.close(fig)

    # quet goc canh x O voi -> do cao max
    pitches = [5, 9, 13, 17, 21, 25]; dn = [1.5, 2.0, 2.5, 3.0, 3.5, 4.0]
    Z = np.zeros((len(dn), len(pitches)))
    for a, d in enumerate(dn):
        for b, pt in enumerate(pitches):
            q = dict(BASE, pitch=pt, d_noz=d * 1e-3); Z[a, b] = simulate(q, dt=4e-3)[1]
    # quet ap bong x khoi luong
    dPs = [1500, 2000, 2500, 3000, 3500]; masses = [6, 7, 8, 9, 10, 11, 12]
    Z2 = np.zeros((len(dPs), len(masses)))
    for a, dP in enumerate(dPs):
        for b, mt in enumerate(masses):
            extra = mt * 1e-3 - (BASE['m_print'] + BASE['m_straw'] + BASE['m_latex'])
            q = dict(BASE, dP=dP, m_latex=BASE['m_latex'] + extra); Z2[a, b] = simulate(q, dt=4e-3)[1]
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.8))
    for k, (M, xs, ys, xl, yl, tt) in enumerate([(Z, pitches, dn, 'goc canh (deg)', 'O voi (mm)', 'Do cao max (m): goc canh x O voi'),
                                                 (Z2, masses, dPs, 'tong khoi luong (g)', 'ap bong (Pa)', 'Do cao max (m): khoi luong x ap bong')]):
        im = ax[k].imshow(M, origin='lower', cmap='viridis', aspect='auto')
        ax[k].set_xticks(range(len(xs)), xs); ax[k].set_yticks(range(len(ys)), ys); ax[k].set(xlabel=xl, ylabel=yl, title=tt)
        for a in range(M.shape[0]):
            for b in range(M.shape[1]):
                ax[k].text(b, a, f'{M[a,b]:.1f}', ha='center', va='center', color='w' if M[a, b] < M.max() * 0.6 else 'k', fontsize=8)
        fig.colorbar(im, ax=ax[k])
    fig.tight_layout(); fig.savefig(os.path.join(OUT, 'sweep.png'), dpi=90); plt.close(fig)
    bi = np.unravel_index(Z.argmax(), Z.shape)
    summ['quet_tot_nhat'] = {'pitch': pitches[bi[1]], 'd_noz_mm': dn[bi[0]], 'do_cao_m': round(Z.max(), 2)}
    summ['khoi_luong_toi_da_bay_g_theo_ap'] = {str(dP): (max([m for b, m in enumerate(masses) if Z2[a, b] > 0.05], default=None))
                                              for a, dP in enumerate(dPs)}
    json.dump(summ, open(os.path.join(OUT, 'summary.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(summ, ensure_ascii=False))


if __name__ == '__main__':
    run()
