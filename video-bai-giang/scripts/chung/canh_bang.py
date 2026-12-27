"""Cảnh tự động: đọc lệnh vẽ (ve.py) trong kichban.py rồi dựng. Dùng cho mọi cảnh không có tệp sNN.py riêng."""
import os, sys
sys.path.insert(0, os.environ["BAI"])
from vat_the import *
import kichban
try: import hinh
except ModuleNotFoundError: hinh = None
M = dict(MUC=MUC, XANH=XANH, CAM=CAM, TIM=TIM, HONG=HONG, NGOC=NGOC, LA=LA, DO=DO, VANG=VANG, XAM=XAM, VET=VET)
CUA_HINH = {"truc", "ham", "dl", "diem", "to", "sodo", "them", "sang", "icon", "hinh"}


class S(Canh):
    def construct(self):
        L = kichban.K[self.ma]; co = {a[0] for q in L for a in q.get("ve", ()) if not isinstance(a, str)}
        kieu = getattr(kichban, "BO_CUC", {}).get(self.ma) or ("chia" if co & CUA_HINH else "bang")
        self.t, self.o = {"chia": lambda: TOAN.ngang(.53, .47, ho=.5), "rong": lambda: TOAN.ngang(.4, .6, ho=.45), "hep": lambda: TOAN.ngang(.64, .36, ho=.45), "tren": lambda: TOAN.doc(.4, .6, ho=.2),
                          "duoi": lambda: TOAN.doc(.6, .4, ho=.2)[::-1]}.get(kieu, lambda: (TOAN, TOAN))()
        self.bv = self.bang(self.t, gian=.34); self.vat, self.dong, self.hinh_, self.nut_, self.noi_, self.net_, self.nhan_ = {}, {}, [], {}, {}, {}, {}
        for i, q in enumerate(L):
            self.cau = i; ve = list(q.get("ve", ()))
            if ve or self._soi: self.den(i)
            if self._soi: self.soi()
            for a in ve:
                if isinstance(a, str): self.den(i, a); continue
                try: getattr(self, "l_" + a[0])(*a[1], **a[2])
                except Exception as e: raise RuntimeError(f"{self.ma} câu {i}, lệnh {a[0].upper()}{a[1][:2]}: {type(e).__name__}: {e}") from e

    # ===== tham chiếu "mã.phần" =====
    def lay_(self, r):
        m, *k = str(r).split(".")
        if m not in self.vat: raise KeyError(f"chưa có vật mã «{m}» (đang có: {', '.join(self.vat)})")
        v = self.vat[m]
        if not k: return self.dong.get(m, v)
        if m in self.nut_: return self.nut_[m][k[0]]
        if hasattr(v, "o") and isinstance(v.o, list): return v.dong[int(k[0])] if len(k) == 1 else v.dau[int(k[1])] if k[0] == "dau" else v.o[int(k[0])][int(k[1])]
        return v[int(k[0])]

    # ===== bảng viết =====
    def cho_dong(self, m, thut=0.):
        """Hết chỗ thì cuốn bảng: bỏ các dòng trên cùng, dồn những dòng còn lại lên."""
        if m.width > self.t.rong - thut: m.scale_to_fit_width(self.t.rong - thut)
        b = self.bv; thieu = m.height - (b.y - self.t.y0)
        if thieu <= .02 or not b.dong_: return
        giu = list(b.dong_)
        while giu and (giu[0].get_top()[1] - b.y) + m.height > self.t.cao: giu.pop(0)
        if giu and len(giu) == len(b.dong_): giu.pop(0)
        bo = [q for q in b.dong_ if q not in giu]; len_ = self.t.y1 - giu[0].get_top()[1] if giu else 0.; moc = giu[0].get_top()[1] + .1 if giu else -99
        trong = [g for g in self._phu if self.t.x0 - .3 < g.get_center()[0] < self.t.x1 + .3 and self.t.y0 - .4 < g.get_center()[1] < self.t.y1 + .3]
        theo = [g for g in trong if g.get_center()[1] < moc and giu]; mat = self.co_mat(*bo, *[g for g in trong if g not in theo])
        self.play(*[FadeOut(q, shift=UP * .3) for q in mat], *([FadeOut(self._soi)] if self._soi else []), *[q.animate.shift(UP * len_) for q in giu + theo], run_time=.45)
        self._soi = None; self._phu = [g for g in self._phu if g not in trong or g in theo]; b.dong_ = giu; b.y = (b.y + len_) if giu else self.t.y1

    def viet_(self, ma, v, dong=None, thut=0., can="trai", hoat=None):
        d = dong if dong is not None else v; self.cho_dong(d, thut); self.bv.dat(d, thut, None, can)
        if ma: self.vat[ma] = v; self.dong[ma] = d
        self.play(*(hoat() if hoat else [self.hien_ra(d)]), run_time=.8 if isinstance(v, MathTex) and not isinstance(v, Tex) else .5)

    def l_ct(self, ma, *p, co=54, khung=False, giua=False, thut=.3, mau=None):
        f = ct(*p, co=co, **({"mau": M[mau]} if mau else {})); w = self.t.rong - (thut if not giua else 0) - (.5 if khung else 0)
        if f.width > w: f.scale_to_fit_width(w)
        if khung:
            k = globals()["khung"](f, mau=LA if khung == "LA" else VANG); self.viet_(ma, f, VGroup(k, f), thut, "giua" if giua else "trai", lambda: [FadeIn(k), Write(f)])
        else: self.viet_(ma, f, None, thut, "giua" if giua else "trai")

    def l_chu(self, s, ma=None, dau=None, co=38, mau=None, dam=False, thut=0.):
        c = M.get(mau, MUC)
        if dau:
            k = {"✓": LA, "✗": DO}.get(dau, VANG); a = icon("dung" if dau == "✓" else "sai", .34) if dau in "✓✗" else chu(dau, co=co, mau=k, dam=True); b = chu(s, co=co, mau=c, dam=dam, rong=self.t.rong - thut - .62)
            v = VGroup(a, b).arrange(RIGHT, buff=.28, aligned_edge=UP)
            if dau == "•": a.shift(DOWN * .13)
        else: v = chu(s, co=co, mau=c, dam=dam, rong=self.t.rong - thut)
        self.viet_(ma, v, None, thut)

    def l_the(self, loai, s, tieu=None, ma=None, co=36, mau=None):
        self.viet_(ma, the(loai, s, rong=min(self.t.rong, 9.2), co=co, tieu=tieu, mau=M.get(mau)))

    def l_soi(self, *r): self.soi(*[self.lay_(q) for q in r])

    def l_nhan(self, r, s, mau="VANG", tren=False, co=31):
        p = self.lay_(r); h = UP if tren else DOWN; c = M[mau]; t = chu(s, co=co, mau=c, can="giua", rong=max(p.width + 1.6, 3.4)); hep = p.width < .75
        n = Line(p.get_edge_center(h) + h * .08, p.get_edge_center(h) + h * .32, color=c, stroke_width=4) if hep else Brace(p, h, buff=.07, color=c, sharpness=1.2); t.next_to(n, h, buff=.1)
        cu = [g[-1] for g in self._phu if len(g) > 1]; de = lambda: any(abs(t.get_center()[0] - q.get_center()[0]) < (t.width + q.width) / 2 + .12 and abs(t.get_center()[1] - q.get_center()[1]) < (t.height + q.height) / 2 + .04 for q in cu)
        d = 0
        while de() and d < 4: t.shift(h * .36); d += 1
        if t.get_left()[0] < TOAN.x0: t.align_to([TOAN.x0, 0, 0], LEFT)
        if t.get_right()[0] > TOAN.x1: t.align_to([TOAN.x1, 0, 0], RIGHT)
        g = VGroup(n, *([Line(n.get_edge_center(h), [n.get_edge_center(h)[0], t.get_edge_center(-h)[1], 0] - h * .06, color=c, stroke_width=2.5)] if d else []), t)
        if h[1] < 0 and any(p in q.get_family() for q in self.bv.dong_):
            thieu = self.t.y0 - g.get_bottom()[1]
            if thieu > .05:                                          # nhãn thò xuống dưới bảng: đẩy cả bảng lên
                dich = [q for q in self.bv.dong_] + [q for q in self._phu]; self.play(*[q.animate.shift(UP * thieu) for q in self.co_mat(*dich)], run_time=.35); g.shift(UP * thieu); self.bv.y += thieu
            self.bv.y = min(self.bv.y, g.get_bottom()[1] - self.bv.gian * .7)
        self._phu.append(g); self.play(GrowFromCenter(n), *[FadeIn(q) for q in g[1:]], run_time=.45)

    def l_gach(self, r, s=None):
        g = self.gach(self.lay_(r), nhan=s)
        if s and self.t.x0 < g.get_center()[0] < self.t.x1: self.bv.y = min(self.bv.y, g.get_bottom()[1] - self.bv.gian * .7)

    def l_bang(self, ma, cot, hang, hien=0, co=34, cao=.66, o=None, can="giua"):
        vung = self.o if o == "hinh" else self.t; b = bang_so(cot, hang, co=co, rong=vung.rong, cao_dong=cao, can=can); hien = len(hang) if hien in ("het", True) and hien != 0 else int(hien)
        b.da = set(range(hien)); m = [b.dau, *[b.dong[i] for i in range(hien)]]
        if o == "hinh": self.don_hinh(); self.o.dat(b); self.vat[ma] = b; self.hinh_.append(b); self.play(*[FadeIn(q) for q in m], run_time=.5)
        else: self.viet_(ma, b, None, 0., "trai", lambda: [FadeIn(q) for q in m])

    def l_hang(self, ma, *i): b = self.vat[ma]; self.play(*[FadeIn(b.dong[j], shift=RIGHT * .12) for j in i], run_time=.45)

    def l_trang(self, *giu): self.bv.trang_moi(giu=[self.dong[g] for g in giu]); self._soi = None

    def l_xoa(self, *ma):
        ma = [*ma, *[q + "_nhan" for q in ma if q + "_nhan" in self.vat and q + "_nhan" not in ma]]          # xóa nét thì xóa luôn nhãn của nó
        m = [self.dong.pop(q, None) or self.vat.get(q) for q in ma]; self.xoa(*[q for q in m if q is not None])
        for q in ma: self.vat.pop(q, None)
        self.bv.dong_ = [d for d in self.bv.dong_ if d not in m]; self.hinh_ = [d for d in self.hinh_ if d not in m]

    # ===== ô hình =====
    def don_hinh(self):
        m = self.co_mat(*self.hinh_)
        for q in m: q.clear_updaters()
        self.hinh_ = []; self.net_, self.nhan_ = {}, {}
        if m: self.play(*[FadeOut(q) for q in m], run_time=.35)

    def l_xoahinh(self): self.don_hinh()

    def o_(self, o):
        if o is None: self.don_hinh(); return self.o
        if o[0] == 0: self.don_hinh()
        return self.o.doc(*[1] * o[1], ho=.4)[o[0]]

    def l_truc(self, ma, x=(0, 1), y=(0, 1), o=None, cao=None, rong=None, **k):
        v = self.o_(o); ax = Truc(x, y, rong=rong or v.rong - 1.15, cao=cao or max(1.1, v.cao - (1.25 if o is None else 1.05)), **k); v.dat(ax)
        self.vat[ma] = ax; self.hinh_.append(ax); self.net_[ma] = [ax.p(a, y[0]) for a in np.linspace(*x, 40)] + [ax.p(x[0], b) for b in np.linspace(*y, 24)]; self.nhan_[ma] = [ax.so] if len(ax.so) else []; self.play(FadeIn(ax), run_time=.45)

    def hien_net(self, tr, m, ma, s, mau, diem, hoat=None):
        """Hiện một nét trên trục rồi tự tìm chỗ trống cho nhãn, tránh mọi đường và nhãn đã có."""
        self.hinh_.append(m); a = [hoat or Create(m)]; self.net_[tr] += [m.point_from_proportion(q) for q in np.linspace(0, 1, 60)] if hoat is None else [d for d, _ in diem]
        if ma: self.vat[ma] = m
        for q in self.nhan_[tr]:                                      # nét mới đè lên nhãn cũ thì dời nhãn cũ đi
            if hasattr(q, "diem_") and self.phat(q, q.get_center(), tr, q) >= 3: q.dich_ = self.cho_trong(q, q.diem_, tr); a.append(q.animate.move_to(q.dich_))          # ghi chỗ sắp tới để nhãn khác tránh
        if s:
            t = chu(s, co=34, mau=sam(mau)); t.diem_ = diem; t.move_to(self.cho_trong(t, diem, tr)); self.nhan_[tr].append(t); self.hinh_.append(t); a.append(FadeIn(t))
            if ma: self.vat[ma + "_nhan"] = t
        self.play(*a, run_time=.8 if hoat is None else .45)
        for q in self.nhan_[tr]: q.dich_ = None

    def phat(self, t, c, tr, tru=None):
        """Điểm phạt khi đặt nhãn t ở tâm c: số điểm đường nét nằm trong khung chữ, đè nhãn khác, tràn ô hình."""
        o = lambda q: q.get_center() if getattr(q, "dich_", None) is None else q.dich_
        N = np.array([q[:2] for q in self.net_[tr]]); w2, h2 = t.width / 2 + .08, t.height / 2 + .07
        f = 3 * int(((abs(N[:, 0] - c[0]) < w2) & (abs(N[:, 1] - c[1]) < h2)).sum()) + 40 * sum(abs(c[0] - o(q)[0]) < w2 + q.width / 2 and abs(c[1] - o(q)[1]) < h2 + q.height / 2 for q in self.nhan_[tr] if q is not tru)
        return f + 200 * bool(c[0] - w2 < self.o.x0 - .1 or c[0] + w2 > TOAN.x1 + .15 or c[1] + h2 > TOAN.y1 + .1 or c[1] - h2 < TOAN.y0 - .05)

    def cho_trong(self, t, diem, tr):
        """Chỗ đặt nhãn t tốt nhất quanh các điểm ứng viên; ưu tiên nơi gần nét của mình hơn nét khác."""
        N = np.array([q[:2] for q in self.net_[tr]]); C = np.array([d[:2] for d, _ in diem]); tot = None; u = t.copy()
        for d, uu, xa in [(d, uu + 2.5 * (xa - .16), xa) for xa in (.16, .36, .62) for d, uu in diem]:
            for h in (UP, UL, UR, RIGHT, LEFT, DOWN, DR, DL_):
                u.next_to(d, h, buff=xa); c = u.get_center().copy(); la = N[np.abs(N[:, None] - C[None]).sum(-1).min(1) > .12] if len(C) else N
                gan = np.hypot(*(la - c[:2]).T).min() if len(la) else 9.; cua = np.hypot(*(np.array(d[:2]) - c[:2])); f = uu + self.phat(t, c, tr, t) + 1.2 * max(0, cua + .1 - gan)
                if tot is None or f < tot[0]: tot = (f, c)
        return tot[1]

    def l_ham(self, tr, f, nhan=None, mau="XANH", ma=None, x=None, dut=False, day=6):
        ax = self.vat[tr]; a, b = x or (ax.x0, ax.x1); m = ax.ham(f, a, b, mau=M[mau], day=day, dut=False); X = [a + (b - a) * q for q in (.5, .36, .64, .78, .22, .97, .08)]
        D = [(ax.p(q, float(f(q))), .25 * j) for j, q in enumerate(X) if ax.y0 <= float(f(q)) <= ax.y1]
        if dut: n = m; m = DashedVMobject(m, num_dashes=max(8, int(m.get_arc_length() / .17)), dashed_ratio=.6); m.point_from_proportion = n.point_from_proportion
        self.hien_net(tr, m, ma, nhan, M[mau], D or [(ax.p((a + b) / 2, (ax.y0 + ax.y1) / 2), 0)])

    def l_dl(self, tr, xs, ys, nhan=None, mau="XANH", cham=False, ma=None, dut=False, day=6):
        ax = self.vat[tr]; xs, ys = np.asarray(xs, float), np.asarray(ys, float); D = [(ax.p(xs[j], ys[j]), .3 * k) for k, j in enumerate([len(xs) - 1, len(xs) * 3 // 4, len(xs) // 2, len(xs) // 4, 0])]
        if cham: m = VGroup(*[ax.cham(a, b, mau=M[mau], r=.085) for a, b in zip(xs, ys)]); self.net_[tr] += [ax.p(a, b) for a, b in zip(xs, ys)]; self.hien_net(tr, m, ma, nhan, M[mau], D, FadeIn(m))
        else: self.hien_net(tr, ax.duong(xs, ys, mau=M[mau], day=day, dut=dut), ma, nhan, M[mau], D)

    def l_diem(self, tr, x, y, nhan=None, mau="DO", ma=None, giong=False):
        ax = self.vat[tr]; m = ax.cham(x, y, mau=M[mau], r=.12); m = VGroup(ax.dong(x, y), m) if giong else m
        if giong: self.net_[tr] += [ax.p(x, b) for b in np.linspace(ax.y0, y, 24)] + [ax.p(a, y) for a in np.linspace(ax.x0, x, 40)]          # nhãn phải tránh cả đường gióng
        self.hien_net(tr, m, ma, nhan, M[mau], [(ax.p(x, y), 0)], FadeIn(m, scale=1.4))

    def l_to(self, tr, f1, f2=None, x=None, mau="VET", mo=.45, ma=None):
        ax = self.vat[tr]; a, b = x or (ax.x0, ax.x1); m = ax.to(f1, f2, a, b, mau=M[mau], mo=mo); self.hinh_.append(m); self.play(FadeIn(m), run_time=.5)
        if ma: self.vat[ma] = m

    def l_sodo(self, ma, nut, noi_=(), hien=None, co=32, o=None):
        v = self.o_(o) if ma not in self.nut_ else self.o; nc, nr = max(q[1] for q in nut.values()) + 1, max(q[2] for q in nut.values()) + 1; w, h = v.rong / nc, min(v.cao / nr, 2.3); y1 = v.tam[1] + h * nr / 2
        N = {}
        for k, q in nut.items():
            b = hop(q[0], rong=min(w - (.75 if nc > 1 else .3), 4.4), cao=min(h - .5, 1.25), mau=M[q[3] if len(q) > 3 else "XANH"], co=co); N[k] = b.move_to([v.x0 + w * (q[1] + .5), y1 - h * (q[2] + .5), 0])
        self.nut_[ma] = N; self.vat[ma] = VGroup(*N.values()); self.noi_[ma] = (list(noi_), {}, set()); self.l_them(ma, *(hien if hien is not None else N))

    def l_them(self, ma, *k):
        N = self.nut_[ma]; ds, co, da = self.noi_[ma]; da |= set(k); a = [FadeIn(N[q], shift=UP * .08) for q in k]; self.hinh_ += [N[q] for q in k]
        for j, e in enumerate(ds):
            p, q, s, kieu = (*e, None, None)[:4]
            if j in co or p not in da or q not in da: continue
            A, B = N[p], N[q]; ca, cb = A.get_center(), B.get_center()
            if kieu in ("duoi", "tren"):                              # vòng về phía dưới hoặc phía trên
                d = DOWN if kieu == "duoi" else UP; y = (min if kieu == "duoi" else max)(A.get_edge_center(d)[1], B.get_edge_center(d)[1]) + d[1] * .42
                m = mui_ten(A.get_edge_center(d) + d * .05, [ca[0], y, 0], [cb[0], y, 0], B.get_edge_center(d) + d * .07); g = np.array([(ca[0] + cb[0]) / 2, y, 0]); hn = d
            else:
                cheo = abs(ca[0] - cb[0]) > .1 and abs(ca[1] - cb[1]) > .1; m = noi(A, B, gay="ngang" if cheo else None, dut=kieu == "dut"); g = m[0].get_center(); hn = UP if abs(ca[1] - cb[1]) < .1 or cheo else RIGHT
            co[j] = m; self.hinh_.append(m); a.append(FadeIn(m))
            if s: t = chu(s, co=29, mau=XAM).next_to(g, hn, buff=.1); self.hinh_.append(t); a.append(FadeIn(t))
        self.play(*a, run_time=.6)

    def l_sang(self, ma, *k):
        self.play(*[b.o.animate.set_stroke(VANG if q in k else getattr(b, "mau0", b.o.get_stroke_color()), 6 if q in k else 3.4).set_fill(pha(VET, .6) if q in k else getattr(b, "nen0", b.o.get_fill_color()), 1) for q, b in self._nho_mau(ma).items()], run_time=.35)

    def _nho_mau(self, ma):
        for b in self.nut_[ma].values():
            if not hasattr(b, "mau0"): b.mau0, b.nen0 = b.o.get_stroke_color(), b.o.get_fill_color()
        return {q: b for q, b in self.nut_[ma].items() if q in self.noi_[ma][2]}

    def l_icon(self, ten, s=None, ma=None, cao=2., o=None):
        v = self.o_(o); m = icon(ten, cao); m = VGroup(m, chu(s, co=36, dam=True, can="giua", rong=v.rong)).arrange(DOWN, buff=.3) if s else m; v.dat(m); self.hinh_.append(m); self.play(FadeIn(m, scale=1.1), run_time=.45)
        if ma: self.vat[ma] = m

    def l_hinh(self, ten, ma=None, giu=False, o=None, **k):
        if hinh is None: raise RuntimeError("bài chưa có tệp hinh.py")
        v = self.o if giu else self.o_(o); truoc = set(map(id, self.mobjects)); r = getattr(hinh, ten)(self, v, **k); self.hinh_ += [m for m in self.mobjects if id(m) not in truoc and m not in self.hinh_ and not getattr(m, "cho_de", False)]
        if ma: self.vat[ma] = r


DL_ = np.array([-1., -1., 0.])
