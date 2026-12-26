"""giang.py: mọi thứ một cảnh giảng cần. Trong tệp cảnh chỉ cần:  from giang import *
Xem hướng dẫn và ví dụ trong references/lenh-ve.md."""
from canh import *                                       # noqa: F401,F403
import canh as _c


# ===================== các khối dựng sẵn =====================
def khung(m, mau=VANG, dem=.2, mo=.1, net=3.2, bo=.14):
    """Khung bo góc quanh một vật (công thức quan trọng)."""
    r = RoundedRectangle(width=m.width + 2 * dem, height=m.height + 2 * dem, corner_radius=bo, stroke_color=mau, stroke_width=net, fill_color=pha(mau, mo), fill_opacity=1)
    r.move_to(m).set_z_index(-1)
    return r


NHAN_THE = dict(nhac=("NHẮC LẠI", XANH), chot=("CHỐT LẠI", LA), nham=("DỄ NHẦM", DO), vidu=("VÍ DỤ", CAM), ynghia=("Ý NGHĨA", VANG),
                hoi=("CÂU HỎI", TIM), bosung=("BỔ SUNG", CAM), slide=("LỖI IN TRONG TÀI LIỆU", DO))


def the(loai, than, rong=6.2, co=36, tieu=None, mau=None):
    """Thẻ có nhãn: the("nhac", "Tập bất biến: đã vào thì luôn có cách ở lại"). loai: nhac, chot, nham, vidu, ynghia, hoi, bosung, slide."""
    t, c = NHAN_THE.get(loai, (loai, VANG))
    t, c = tieu or t, mau or c
    dau = chu(t, co=26, mau=sam(c), dam=True)
    b = chu(than, co=co, rong=rong - .62) if isinstance(than, str) else than
    if b.width > rong - .6:
        b.scale_to_fit_width(rong - .6)
    b.next_to(dau, DOWN, buff=.16, aligned_edge=LEFT)
    nd = VGroup(dau, b)
    nen = RoundedRectangle(width=rong, height=nd.height + .42, corner_radius=.13, stroke_width=0, fill_color=pha(c, .11), fill_opacity=1)
    vach = RoundedRectangle(width=.09, height=nd.height + .42, corner_radius=.045, stroke_width=0, fill_color=c, fill_opacity=1)
    nd.move_to(nen).align_to(nen.get_left() + RIGHT * .36, LEFT)
    vach.align_to(nen, LEFT).align_to(nen, UP)
    g = VGroup(nen, vach, nd)
    g.khoi, g.ten, g.than = True, f"thẻ {t}", b
    nen.set_z_index(-2); vach.set_z_index(-2)
    return g


def hop(s, rong=None, cao=None, mau=XANH, co=34, dam=True, nen=.1, dem=.28):
    """Hộp sơ đồ khối có chữ ở giữa (chuỗi hoặc vật có sẵn)."""
    t = s if isinstance(s, Mobject) else chu(s, co=co, dam=dam, rong=(rong - .3) if rong else None, can="giua")
    w, h = rong or t.width + 2 * dem, cao or t.height + 2 * dem * .8
    if t.width > w - .2: t.scale_to_fit_width(w - .2)
    if t.height > h - .12: t.scale_to_fit_height(h - .12)
    r = RoundedRectangle(width=w, height=h, corner_radius=.13, stroke_color=mau, stroke_width=3.4, fill_color=pha(mau, nen), fill_opacity=1)
    r.set_z_index(-1)
    t.move_to(r)
    g = VGroup(r, t)
    g.khoi, g.ten, g.o, g.chu = True, "hộp " + str(getattr(t, "noi_dung", "")), r, t
    return g


def noi(a, b, mau=XAM, day=4, tu=None, toi=None, gay=None, dut=False, ho=.08, mui=.2):
    """Mũi tên nối mép hai khối. tu, toi: hướng thoát ra và đi vào (RIGHT, DOWN...). gay='ngang' hoặc 'doc' để đi đường gấp khúc vuông."""
    ca, cb = a.get_center(), b.get_center()
    v = cb - ca
    if tu is None:
        tu = (RIGHT if v[0] > 0 else LEFT) if abs(v[0]) * (a.height + b.height) >= abs(v[1]) * (a.width + b.width) else (UP if v[1] > 0 else DOWN)
    toi = -tu if toi is None else toi
    p, q = a.get_edge_center(tu) + tu * ho, b.get_edge_center(toi) + toi * ho
    if gay is None and (abs(p[0] - q[0]) < .03 or abs(p[1] - q[1]) < .03 or not gay):
        diem = [p, q]
    elif gay == "ngang":
        diem = [p, [(p[0] + q[0]) / 2, p[1], 0], [(p[0] + q[0]) / 2, q[1], 0], q]
    elif gay == "doc":
        diem = [p, [p[0], (p[1] + q[1]) / 2, 0], [q[0], (p[1] + q[1]) / 2, 0], q]
    elif gay == "goc":
        diem = [p, [q[0], p[1], 0] if abs(tu[0]) > .5 else [p[0], q[1], 0], q]
    else:
        diem = [p, q]
    return mui_ten(*diem, mau=mau, day=day, dut=dut, mui=mui)


def mui_ten(*diem, mau=XAM, day=4, dut=False, mui=.2, hai_dau=False):
    """Mũi tên qua nhiều điểm (gấp khúc)."""
    P = [np.array([*d[:2], 0.]) for d in diem]
    v = P[-1] - P[-2]
    v = v / max(np.linalg.norm(v), 1e-6)
    than = Net(stroke_color=mau, stroke_width=day).set_points_as_corners([*P[:-1], P[-1] - v * mui * .8])
    if dut:
        than = DashedVMobject(than, num_dashes=max(4, int(sum(np.linalg.norm(b - a) for a, b in zip(P, P[1:])) / .16)), dashed_ratio=.58)
    def dau(dich, huong):
        n = np.array([-huong[1], huong[0], 0])
        return Polygon(dich, dich - huong * mui + n * mui * .48, dich - huong * mui - n * mui * .48, stroke_width=0, fill_color=mau, fill_opacity=1)
    g = VGroup(than, dau(P[-1], v))
    if hai_dau:
        w = P[0] - P[1]; w = w / max(np.linalg.norm(w), 1e-6)
        g.add(dau(P[0], w))
    return g


def icon(ten, cao=.8, mau=None):
    """Biểu tượng phẳng: xe, xe_do, ten_lua, robot, nha, ve_tinh, tau, co_dich, bia, cho, la_ban, may_bay, truc_thang, bong_ro, nguoi, thay,
    hoc_tro, dong_ho, canh_bao, dung, sai, bong_den, ghim, sach, kinh_lup, xuc_xac, nui, cay, gio, lua, tuyet, hop, xe_tai, thuyen, pin, bieu_do,
    banh_rang, mat_troi, trai_dat, trang, cua, tay, mat, may_tinh, tau_vu_tru, dau_hoi, vuot, thuoc, khoa, buoc_chan, cau_thu, tau_hoa..."""
    m = SVGMobject(f"{MT}/icon/{ten}.svg", height=cao)
    if mau:
        m.set_color(mau)
    m.khoi, m.ten = True, ten
    return m


def bang_so(cot, hang, co=32, rong=None, cao_dong=.62, mau_cot=None, can="giua", nen_dau=None):
    """Bảng số: .dau là hàng tiêu đề, .dong[i] là một hàng, .o[i][j] là ô chữ. Ô là chuỗi (được có $...$) hoặc vật có sẵn."""
    tao = lambda s, **k: s if isinstance(s, Mobject) else chu(str(s), co=co, **k)
    dau = [tao(s, dam=True) for s in cot]
    o = [[tao(s) for s in h] for h in hang]
    w = [max([dau[j].width] + [h[j].width for h in o]) + .5 for j in range(len(cot))]
    if rong and sum(w) < rong:
        w = [q * rong / sum(w) for q in w]
    x = np.cumsum([0] + w)
    cd = lambda ds: max(cao_dong, max(q.height for q in ds) + .22)
    g, y, dong = VGroup(), 0., []

    def hang_(ds, nen, mo):
        nonlocal y
        h = cd(ds)
        r = Rectangle(width=x[-1], height=h, stroke_width=0, fill_color=nen, fill_opacity=mo).move_to([x[-1] / 2, y - h / 2, 0]).set_z_index(-2)
        for j, q in enumerate(ds):
            q.move_to([(x[j] + x[j + 1]) / 2, y - h / 2, 0])
            if can == "trai": q.align_to([x[j] + .22, 0, 0], LEFT)
            if mau_cot and mau_cot[j]: q.set_color(mau_cot[j])
        y -= h
        return VGroup(r, *ds)
    g.dau = hang_(dau, nen_dau or pha(XANH, .12), 1)
    for i, ds in enumerate(o):
        dong.append(hang_(ds, O_PHU if i % 2 else GIAY, 1))
    g.add(g.dau, *dong)
    g.dong, g.o, g.khoi, g.ten = dong, o, True, "bảng"
    g.center()
    if rong and g.width > rong:
        g.scale_to_fit_width(rong)
    return g


class Truc(VGroup):
    """Hệ trục gọn, số to, tên trục đặt ngoài. Truc((0,5),(0,3), rong=5, cao=3, ten_x="t", ten_y="x(t)", vach_x=[0,5], so_x=["$t_0$","$t_f$"]).
    .p(x,y) đổi toạ độ; .ham(f) vẽ hàm; .duong(xs,ys) vẽ dữ liệu; .to(f1,f2) tô vùng; .nhan((x,y), "chữ", UP); .cham(x,y); .dong(x,y) đường gióng."""

    def __init__(self, x, y, rong=5., cao=3.2, ten_x=None, ten_y=None, vach_x=(), vach_y=(), so_x=None, so_y=None, co=28, co_ten=34, goc=False, luoi=False, mau=XAM):
        super().__init__()
        (self.x0, self.x1), (self.y0, self.y1) = x[:2], y[:2]
        self._o, self._X, self._Y = [Dot(p, radius=.001, fill_opacity=0) for p in (ORIGIN, RIGHT * rong, UP * cao)]
        self.add(self._o, self._X, self._Y)
        hy = 0 if goc and self.y0 < 0 < self.y1 else self.y0
        hx = 0 if goc and self.x0 < 0 < self.x1 else self.x0
        kw = dict(stroke_color=mau, stroke_width=3)
        self.tx = Line(self.p(self.x0, hy), self.p(self.x1, hy), **kw)
        self.ty = Line(self.p(hx, self.y0), self.p(hx, self.y1), **kw)
        self.add(self.tx, self.ty)
        self.so = VGroup()
        for v, s in zip(vach_x, so_x or [_so_vach(q) for q in vach_x]):
            self.add(Line(ORIGIN, DOWN * .09, **kw).next_to(self.p(v, hy), DOWN, buff=0))
            if luoi: self.add(Line(self.p(v, self.y0), self.p(v, self.y1), stroke_color=XAM_NHAT, stroke_width=1.4).set_z_index(-1))
            if s != "": self.so.add(chu(str(s), co=co, mau=XAM).next_to(self.p(v, hy), DOWN, buff=.15))
        for v, s in zip(vach_y, so_y or [_so_vach(q) for q in vach_y]):
            self.add(Line(ORIGIN, LEFT * .09, **kw).next_to(self.p(hx, v), LEFT, buff=0))
            if luoi: self.add(Line(self.p(self.x0, v), self.p(self.x1, v), stroke_color=XAM_NHAT, stroke_width=1.4).set_z_index(-1))
            if s != "": self.so.add(chu(str(s), co=co, mau=XAM).next_to(self.p(hx, v), LEFT, buff=.15))
        self.add(self.so)
        if ten_x:
            self.ten_x = chu(ten_x, co=co_ten) if isinstance(ten_x, str) else ten_x
            if self.ten_x.width < 1.1: self.ten_x.next_to(self.tx.get_end(), RIGHT, buff=.16)
            else: self.ten_x.next_to(self.so if len(vach_x) else self.tx, DOWN, buff=.12).align_to(self.tx, RIGHT)
            self.add(self.ten_x)
        if ten_y:
            self.ten_y = chu(ten_y, co=co_ten) if isinstance(ten_y, str) else ten_y
            self.ten_y.next_to(self.ty.get_end(), UP, buff=.14)
            if not goc: self.ten_y.align_to(self.ty, LEFT)
            self.add(self.ten_y)

    def p(self, x, y):
        o, X, Y = [q.get_center() for q in (self._o, self._X, self._Y)]
        return o + (X - o) * (x - self.x0) / (self.x1 - self.x0) + (Y - o) * (y - self.y0) / (self.y1 - self.y0)

    def duong(self, xs, ys, mau=XANH, day=5.5, muot=False, dut=False, **k):
        m = Net(stroke_color=mau, stroke_width=day, **k)
        doan, d = [], []
        for a, b in zip(xs, ys):                         # NaN là chỗ đứt nét
            if np.isfinite(b): d.append(self.p(a, b))
            elif d: doan.append(d); d = []
        doan = [q for q in [*doan, d] if len(q) > 1]
        for i, q in enumerate(doan):
            if muot and len(doan) == 1: m.set_points_smoothly(q)
            else: m.start_new_path(q[0]); m.add_points_as_corners(q[1:])
        return DashedVMobject(m, num_dashes=max(8, int(m.get_arc_length() / .17)), dashed_ratio=.6) if dut else m

    def ham(self, f, x0=None, x1=None, mau=XANH, day=5.5, n=140, dut=False, cat=True):
        xs = np.linspace(self.x0 if x0 is None else x0, self.x1 if x1 is None else x1, n)
        ys = np.array([float(f(v)) for v in xs])
        if cat:
            ys = np.where((ys >= self.y0 - 1e-9) & (ys <= self.y1 + 1e-9), ys, np.nan)
        return self.duong(xs, ys, mau, day, dut=dut)

    def to(self, f1, f2=None, x0=None, x1=None, mau=VET, mo=.55, n=90):
        f2 = f2 or (lambda v: 0.)
        xs = np.linspace(self.x0 if x0 is None else x0, self.x1 if x1 is None else x1, n)
        P = [self.p(v, f1(v)) for v in xs] + [self.p(v, f2(v)) for v in xs[::-1]]
        return Polygon(*P, stroke_width=0, fill_color=mau, fill_opacity=mo).set_z_index(-1)

    def cham(self, x, y, mau=MUC, r=.1, vien=TRANG):
        return Dot(self.p(x, y), radius=r, color=mau, stroke_width=3, stroke_color=vien)

    def nhan(self, diem, s, huong=UP, mau=MUC, co=32, xa=.14, **k):
        t = chu(s, co=co, mau=mau, **k) if isinstance(s, str) else s
        return t.next_to(self.p(*diem), huong, buff=xa)

    def dong(self, x, y, mau=XAM, ngang=True, doc=True, day=2.5):
        g = VGroup()
        if doc: g.add(DashedLine(self.p(x, self.y0), self.p(x, y), color=mau, stroke_width=day, dash_length=.09))
        if ngang: g.add(DashedLine(self.p(self.x0, y), self.p(x, y), color=mau, stroke_width=day, dash_length=.09))
        return g


def _so_vach(v):
    return vn(v, 0) if abs(v - round(v)) < 1e-9 else vn(v, 1 if abs(v * 10 - round(v * 10)) < 1e-9 else 2)


class So(VGroup):
    """Con số chạy theo thời gian, không biên dịch lại: So(3.2, le=1, don_vi=" m").theo(lambda: tracker.get_value())."""
    _nho = {}

    def __init__(self, v=0., le=1, co=40, mau=MUC, dam=True, don_vi="", dau=False):
        super().__init__()
        self.le, self.co, self.mau, self.dam, self.dau = le, co, mau, dam, dau
        self.dv = chu(don_vi.strip(), co=co, mau=mau, dam=dam) if don_vi.strip() else None
        self.neo = ORIGIN
        self.dat(v)

    def _net(self, c):
        k = (c, self.co, self.mau, self.dam)
        if k not in So._nho:
            So._nho[k] = Text(c, font=FONT, font_size=self.co / PG, color=self.mau, weight=BOLD if self.dam else NORMAL)
        return So._nho[k].copy()

    def dat(self, v):
        goc = self.get_corner(DL) if self.submobjects else self.neo
        cu = self.get_family()[1:]
        w = do_rong("0", self.co, self.dam)
        ra, x = [], 0.
        chan = self._net("0")
        for c in vn(v, self.le, self.dau):
            q = self._net(c)
            r = w if c.isdigit() else do_rong(c, self.co, self.dam)
            q.set_x(x + r / 2)
            if c == ",": q.align_to(chan, DOWN).shift(DOWN * .05 * self.co / 40)
            ra.append(q); x += r
        if self.dv:
            d = self.dv.copy(); d.next_to(ra[-1], RIGHT, buff=.12 * self.co / 40).align_to(chan, DOWN); ra.append(d)
        ra += [VGroup(VMobject()) for _ in range(12 - len(ra))]          # số ô chữ luôn bằng nhau để FadeIn, FadeOut không vỡ khi số chữ số đổi
        self.submobjects = ra
        for m in cu:                      # nét của số cũ vẫn nằm trong danh sách đang vẽ của Manim: phải làm rỗng
            m.points = np.zeros((0, 3))
        self.move_to(goc, aligned_edge=DL)
        return self

    def theo(self, f):
        self.add_updater(lambda m: m.dat(f()))
        return self


# ===================== thao tác trong cảnh =====================
class BangViet:
    """Viết từ trên xuống trong một vùng, tự giữ khoảng cách. bv = self.bang(TRAI); d = bv.viet(ct(...), luc=2)"""

    def __init__(self, canh, vung=TOAN, gian=.34):
        self.c, self.v, self.gian = canh, vung, gian
        self.y, self.dong_ = vung.y1, []
        canh._bang.append(self)

    def dat(self, m, thut=0., gian=None, can="trai"):
        """Chỉ xếp chỗ, chưa hiện."""
        if m.width > self.v.rong - thut:
            m.scale_to_fit_width(self.v.rong - thut)
        m.align_to([0, self.y, 0], UP)
        if can == "giua": m.set_x(self.v.tam[0])
        else: m.align_to([self.v.x0 + thut, 0, 0], LEFT)
        self.y = m.get_bottom()[1] - (self.gian if gian is None else gian)
        if m.get_bottom()[1] < self.v.y0 - .03:
            self.c.bao(f"BẢNG HẾT CHỖ, dòng tràn xuống {self.v.y0 - m.get_bottom()[1]:.2f} đơn vị: «{str(getattr(m, 'noi_dung', ''))[:40]}». Sang trang mới hoặc bớt dòng", None)
        self.dong_.append(m)
        return m

    def cach(self, d=.3):
        self.y -= d

    def viet(self, m, luc=None, thut=0., gian=None, can="trai", tg=None, mo_cu=None, kem=()):
        """Đợi tới lúc `luc` rồi viết dòng m xuống dưới dòng trước. mo_cu=.5 thì các dòng cũ mờ bớt. kem: hoạt hình chạy cùng lúc."""
        self.dat(m, thut, gian, can)
        if luc is not None:
            self.c.cho(self.c._moc(luc) - .12)
        a = [self.c.hien_ra(m)]
        if mo_cu is not None:
            a += [q.animate.set_opacity(mo_cu) for q in self.dong_[:-1] if q in self.c.mobjects and not getattr(q, "khoi", False)]
        self.c.play(*a, *kem, run_time=tg or (.9 if isinstance(m, MathTex) and not isinstance(m, Tex) else .55))
        return m

    def trang_moi(self, giu=(), tg=.5, kem=()):
        """Xóa bảng để viết tiếp từ trên; `giu`: các dòng giữ lại, tự dồn lên đầu."""
        bo = [q for q in self.dong_ if q not in giu]
        self.y, self.dong_ = self.v.y1, []
        phu = [g for g in self.c._phu if self.v.x0 - .3 < g.get_center()[0] < self.v.x1 + .3 and self.v.y0 - .3 < g.get_center()[1] < self.v.y1 + .3]
        a = [FadeOut(m) for m in self.c.co_mat(*bo, *phu)] + ([FadeOut(self.c._soi)] if self.c._soi else [])
        self.c._soi = None
        for q in giu:
            dich = q.copy()
            self.dat(dich)
            self.dong_[-1] = q
            a.append(q.animate.move_to(dich))
        if a or kem:
            self.c.play(*a, *kem, run_time=tg)


def hien_ra(self, m):
    """Cách hiện hợp với từng loại vật."""
    if isinstance(m, MathTex) and not isinstance(m, Tex):
        return Write(m)
    if isinstance(m, (Text, Tex)) or getattr(m, "la_chu", False):
        return FadeIn(m, shift=RIGHT * .14)
    if getattr(m, "khoi", False):
        return FadeIn(m, shift=UP * .12)
    return FadeIn(m)


def co_mat(self, *ds):
    """Những vật của `ds` (hoặc bộ phận của chúng) đang thật sự nằm trên màn hình."""
    nha = {id(x) for m in self.mobjects for x in m.get_family()}
    tim = lambda q: [q] if id(q) in nha else [y for c in q.submobjects for y in tim(c)]
    return list(dict.fromkeys(y for q in ds for y in tim(q)))


def bang(self, vung=TOAN, gian=.34):
    return BangViet(self, vung, gian)


def soi(self, *phan, luc=None, mau=VET, dem=.08, tg=.3, kem=()):
    """Làm sáng (đệm nền vàng) các phần đang được nói tới; lần gọi sau tự tắt lần trước. self.soi() không tham số thì chỉ tắt."""
    if luc is not None:
        self.cho(self._moc(luc) - .12)
    moi = VGroup(*[RoundedRectangle(width=p.width + 2 * dem, height=p.height + 2 * dem, corner_radius=.09, stroke_width=0, fill_color=mau, fill_opacity=.62).move_to(p) for p in phan])
    moi.set_z_index(-1); moi.cho_de = True
    a = [FadeOut(self._soi)] if self._soi else []
    self._soi = moi if phan else None
    if phan: a.append(FadeIn(moi))
    if a or kem: self.play(*a, *kem, run_time=tg)
    return moi


def nhan(self, phan, s, luc=None, huong=DOWN, mau=VANG, co=32, rong=None, ngoac=True, xa=.1, tg=.5, kem=()):
    """Gắn lời giải thích vào một phần công thức bằng dấu ngoặc nhọn: self.nhan(f[2], "chi phí của đường mới", luc=(2, "đường mới"))."""
    t = chu(s, co=co, mau=mau, rong=rong, can="giua") if isinstance(s, str) else s
    if ngoac and phan.width < .75 and abs(huong[1]) > .5:          # phần quá hẹp: thay ngoặc nhọn bằng một vạch ngắn
        a = phan.get_edge_center(huong) + huong * .08
        n = Line(a, a + huong * .24, color=mau, stroke_width=4); t.next_to(n, huong, buff=xa)
    elif ngoac:
        n = Brace(phan, huong, buff=.07, color=mau, sharpness=1.2); t.next_to(n, huong, buff=xa)
    else:
        t.next_to(phan, huong, buff=.55); n = mui_ten(t.get_edge_center(-huong) - huong * .08, phan.get_edge_center(huong) + huong * .08, mau=mau, day=3, mui=.16)
    g = VGroup(n, t)
    self._phu.append(g)
    for b in self._bang:                 # nhãn nằm dưới một dòng của bảng thì dòng viết sau phải né xuống
        if any(phan in d.get_family() for d in b.dong_) and g.get_bottom()[1] - b.gian < b.y:
            b.y = g.get_bottom()[1] - b.gian * .8
    if luc is not None:
        self.cho(self._moc(luc) - .12)
    self.play(GrowFromCenter(n) if ngoac else FadeIn(n), FadeIn(t), *kem, run_time=tg)
    return g


def gach(self, phan, luc=None, mau=DO, tg=.45, mo=.5, nhan=None):
    """Gạch bỏ một phần công thức (số hạng triệt tiêu); nhan: chữ nhỏ ghi lý do ở dưới."""
    v = Line(phan.get_corner(DL) + DL * .06, phan.get_corner(UR) + UR * .06, color=mau, stroke_width=6 if phan.width > .9 else 4)
    v.cho_de = True; phan.cho_de = True
    g = VGroup(v); g.cho_de = True
    if luc is not None:
        self.cho(self._moc(luc) - .12)
    a = [Create(v), phan.animate.set_opacity(mo)]
    if nhan:
        t = chu(nhan, co=28, mau=mau).next_to(phan, DOWN, buff=.18); a.append(FadeIn(t)); g.add(t)
    self._phu.append(g)
    self.play(*a, run_time=tg)
    return g


def hien(self, *m, luc=None, tg=.5, tre=0.):
    """Đợi tới lúc rồi hiện các vật."""
    if luc is not None:
        self.cho(self._moc(luc) - .12)
    a = [self.hien_ra(q) for q in m]
    self.play(LaggedStart(*a, lag_ratio=tre) if tre else AnimationGroup(*a), run_time=tg)


def xoa(self, *m, luc=None, tg=.4, kem=()):
    """Làm mất các vật; không tham số thì xóa sạch màn hình."""
    if luc is not None:
        self.cho(self._moc(luc) - .12)
    ds = self.co_mat(*m) if m else list(self.mobjects)
    for q in ds: q.clear_updaters()
    if not m: self._soi = None
    if ds or kem:
        self.play(*[FadeOut(q) for q in ds], *kem, run_time=tg)


for _f in (hien_ra, bang, soi, nhan, gach, hien, xoa, co_mat):
    setattr(_c.Canh, _f.__name__, _f)
del hien_ra, bang, soi, nhan, gach, hien, xoa, co_mat
