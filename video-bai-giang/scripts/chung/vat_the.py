"""vat_the.py: kho vật thể vẽ sẵn, chi tiết, dùng chung cho cảnh mô phỏng. Trong tệp cảnh:  from vat_the import *   (đã gồm cả giang).
Vật nào cũng có .dat(điểm, góc): đặt điểm tựa vào `điểm` rồi xoay tới `góc` (radian, 0 là nhìn sang phải). Gọi được trong updater mỗi khung hình."""
from giang import *                                      # noqa: F401,F403

KINH, DEN, THEP, THEP2, DEN_XE = "#CFE4F7", "#232A35", "#CBD3DD", "#8792A2", "#FFD968"
DAT, DAT2, CO_XANH = "#E4D9C6", "#B49E7E", "#5F9E57"


def _P(d): return [np.array([x, y, 0.]) for x, y in d]


def _da(d, mau, bo=0., vien=None, net=0., mo=1.):
    m = Polygon(*_P(d), fill_color=mau, fill_opacity=mo, stroke_color=vien or mau, stroke_width=net)
    return m.round_corners(bo) if bo else m


def _cn(x, y, w, h, mau, bo=0., vien=None, net=0., mo=1.):
    m = RoundedRectangle(width=w, height=h, corner_radius=min(bo, w / 2.01, h / 2.01)) if bo else Rectangle(width=w, height=h)
    return m.set_fill(mau, mo).set_stroke(vien or mau, net).move_to([x, y, 0])


def _tr(x, y, r, mau, vien=None, net=0., mo=1.):
    return Circle(radius=r, fill_color=mau, fill_opacity=mo, stroke_color=vien or mau, stroke_width=net).move_to([x, y, 0])


def _el(x, y, w, h, mau, mo=1.):
    return Ellipse(width=w, height=h, fill_color=mau, fill_opacity=mo, stroke_width=0).move_to([x, y, 0])


def _gach(a, b, mau, day=3.): return Line(_P([a])[0], _P([b])[0], stroke_color=mau, stroke_width=day)


class Vat(VGroup):
    """Vẽ trong hệ riêng có đơn vị là chiều dài của vật, rồi phóng lên `dai`."""

    def __init__(self, *m, dai=1.):
        super().__init__()
        self._neo, self._huong = Dot(ORIGIN, radius=.0005, fill_opacity=0, stroke_width=0), Dot(RIGHT * .05, radius=.0005, fill_opacity=0, stroke_width=0)
        self.add(self._neo, self._huong, *m).scale(dai, about_point=ORIGIN)

    def _he(self):
        o = self._neo.get_center(); h = (self._huong.get_center() - o) / .05
        return o, h, np.array([-h[1], h[0], 0.])

    def ra(self, x, y):
        """Tọa độ trong hệ của vật (đơn vị: chiều dài vật) đổi ra màn hình."""
        o, h, n = self._he(); return o + x * h + y * n

    @property
    def goc(self):
        h = self._he()[1]; return float(np.arctan2(h[1], h[0]))

    def dat(self, p=None, goc=None):
        o = self._neo.get_center()
        if goc is not None: self.rotate(goc - self.goc, about_point=o)
        if p is not None: self.shift(np.array([p[0], p[1], 0.]) - o)
        return self


class OTo(Vat):
    """Ô tô nhìn ngang, đầu quay sang phải, điểm tựa ở giữa đáy (mặt đường). .toi(p) đi tới p và bánh tự lăn."""

    def __init__(self, dai=2.2, mau=XANH):
        r = .069; toi_ = sam(mau, .72)
        than = _da([(-.495, .08), (-.5, .165), (-.475, .205), (-.33, .216), (-.205, .312), (.065, .318), (.2, .222), (.42, .192), (.488, .155), (.5, .085), (.47, .058), (-.47, .058)], mau, .016)
        kinh = VGroup(_da([(-.285, .218), (-.19, .294), (-.062, .297), (-.062, .218)], KINH, .008), _da([(-.034, .218), (-.034, .297), (.058, .298), (.156, .222)], KINH, .008),
                      _da([(-.24, .24), (-.186, .284), (-.16, .284), (-.215, .24)], TRANG, 0, mo=.55), _da([(.03, .232), (.006, .288), (.03, .288), (.056, .232)], TRANG, 0, mo=.55))
        vien = VGroup(_cn(0, .068, .93, .022, toi_, .01), _gach((-.048, .214), (-.048, .092), toi_, 2), _gach((-.125, .182), (-.08, .182), toi_, 3), _gach((-.45, .168), (.45, .152), pha(mau, .62, TRANG), 2.2),
                      _el(.466, .15, .05, .03, DEN_XE), _cn(-.487, .176, .02, .036, "#D7263D", .006))
        self.banh = VGroup()
        for x in (-.29, .285):
            lop = _tr(x, r, r, DEN); vanh = _tr(x, r, r * .62, THEP); tam = _tr(x, r, r * .16, THEP2)
            nan = VGroup(*[_gach((x + r * .16 * np.cos(a), r + r * .16 * np.sin(a)), (x + r * .56 * np.cos(a), r + r * .56 * np.sin(a)), THEP2, 2.6) for a in np.arange(5) * TAU / 5])
            self.banh.add(VGroup(lop, vanh, nan, tam))
        vom = VGroup(*[_tr(x, r + .004, r * 1.16, toi_) for x in (-.29, .285)])
        super().__init__(_el(0, .002, 1.02, .034, "#000000", .13), than, kinh, vien, vom, self.banh, dai=dai)
        self.r = r

    def lan(self, d):
        for b in self.banh: b.rotate(-d / (self.r * np.linalg.norm(self._he()[1])), about_point=b[0].get_center())
        return self

    def toi(self, p, goc=None):
        o, h, _ = self._he(); d = float(np.dot(np.array([p[0], p[1], 0.]) - o, h / np.linalg.norm(h)))
        return self.dat(p, goc).lan(d)


class XeTren(Vat):
    """Ô tô nhìn từ trên, đầu quay sang phải, điểm tựa ở giữa xe. .lai(góc) bẻ bánh trước."""

    def __init__(self, dai=1., mau=XANH):
        toi_ = sam(mau, .72); self.banh_truoc = VGroup(*[_cn(.29, y, .17, .062, DEN, .02) for y in (.205, -.205)])
        super().__init__(_cn(.02, -.03, 1.0, .44, "#000000", .13, mo=.12), VGroup(*[_cn(-.29, y, .17, .062, DEN, .02) for y in (.205, -.205)]), self.banh_truoc,
                         _cn(0, 0, 1., .42, mau, .12), _da([(.2, .165), (.42, .13), (.42, -.13), (.2, -.165)], pha(mau, .8, TRANG), .03), _cn(-.085, 0, .33, .32, toi_, .05),
                         _da([(.07, .135), (.2, .165), (.2, -.165), (.07, -.135)], KINH, .012), _da([(-.25, .13), (-.34, .155), (-.34, -.155), (-.25, -.13)], KINH, .012),
                         *[_el(.468, y, .035, .075, DEN_XE) for y in (.13, -.13)], *[_cn(-.486, y, .02, .08, "#D7263D", .008) for y in (.13, -.13)], dai=dai)
        self._lai = 0.

    def lai(self, d):
        for b in self.banh_truoc: b.rotate(d - self._lai, about_point=b.get_center())
        self._lai = d; return self


class MayBay(Vat):
    """Máy bay nhìn từ trên, mũi quay sang phải."""

    def __init__(self, dai=1.2, mau=XANH):
        toi_ = sam(mau, .74); G = []
        for k in (1, -1):
            G += [_da([(.13, .03 * k), (-.1, .47 * k), (-.19, .47 * k), (-.1, .03 * k)], mau, .012), _da([(-.085, .47 * k), (-.105, .43 * k), (-.19, .43 * k), (-.19, .47 * k)], toi_, 0),
                  _da([(-.35, .03 * k), (-.455, .185 * k), (-.51, .185 * k), (-.465, .03 * k)], mau, .01), _cn(.03, .19 * k, .15, .05, THEP2, .02), _cn(.096, .19 * k, .02, .054, DEN, .008)]
        super().__init__(*G, _cn(-.01, 0, .98, .115, TRANG, .056, vien=toi_, net=2.2), _cn(-.05, 0, .72, .02, mau, .008), _da([(.36, .043), (.435, .03), (.435, -.03), (.36, -.043)], KINH, .008, vien=toi_, net=1.2),
                         _da([(-.36, .012), (-.5, .012), (-.5, -.012), (-.36, -.012)], toi_, .004), dai=dai)


class Drone(Vat):
    """Drone nhìn ngang, điểm tựa ở tâm thân."""

    def __init__(self, dai=1.6, mau=XANH):
        toi_ = sam(mau, .72); G = []
        for k in (1, -1):
            G += [_da([(.1 * k, .035), (.4 * k, .07), (.4 * k, .035), (.1 * k, -.01)], toi_, .006), _cn(.405 * k, .085, .055, .075, DEN, .012), _el(.405 * k, .14, .33, .03, THEP2, .55), _el(.405 * k, .14, .05, .032, DEN),
                  _gach((.07 * k, -.05), (.15 * k, -.155), DEN, 4), _gach((.08 * k, -.158), (.22 * k, -.158), DEN, 5), _tr(.375 * k, .04, .011, "#31C46B" if k > 0 else "#E5384F")]
        super().__init__(*G, _da([(-.17, -.02), (-.13, .075), (.13, .075), (.17, -.02), (.12, -.07), (-.12, -.07)], mau, .025), _da([(-.105, .03), (-.08, .066), (.08, .066), (.105, .03)], KINH, .008),
                         _tr(0, -.075, .036, DEN), _tr(0, -.078, .017, KINH), dai=dai)


class TenLua(Vat):
    """Tên lửa đứng thẳng, điểm tựa ở đáy vòi phun. .phut(l, lệch): lửa dài l (0 tới 1), vòi lệch góc `lệch`. Góc 0 là thân đứng thẳng."""

    def __init__(self, cao=2.4, mau=XANH, chan=True):
        mui = VMobject(fill_color=mau, fill_opacity=1, stroke_width=0); P = _P([(-.075, .8), (-.075, .9), (-.03, .985), (0, 1.0), (.03, .985), (.075, .9), (.075, .8), (-.075, .8)])
        mui.start_new_path(P[0]); mui.add_cubic_bezier_curve_to(P[1], P[2], P[3]); mui.add_cubic_bezier_curve_to(P[4], P[5], P[6]); mui.add_line_to(P[7])
        G = []
        for k in (1, -1):
            if chan: G += [_gach((.065 * k, .27), (.185 * k, .012), THEP2, 5), _gach((.06 * k, .13), (.15 * k, .085), THEP2, 3.5), _cn(.19 * k, .006, .075, .016, DEN, .007)]
            G += [_cn(.092 * k, .74, .035, .05, THEP2, .006)]
        self.lua = VGroup(*[VMobject(fill_color=c, fill_opacity=1, stroke_width=0) for c in ("#FF8A3D", "#FFC93C", "#FFF3C4")])
        super().__init__(self.lua, *G, _da([(-.038, .1), (.038, .1), (.056, .03), (-.056, .03)], THEP2, .004), _cn(0, .45, .15, .72, TRANG, .012, vien=THEP2, net=2.4), _cn(.05, .45, .034, .7, THEP, .008, mo=.55),
                         _cn(0, .71, .15, .045, mau), _cn(0, .19, .15, .06, mau), mui, _tr(0, .585, .036, KINH, vien=THEP2, net=3), dai=cao)
        self.phut(0)

    def phut(self, l, lech=0.):
        for m, a, w in zip(self.lua, (1., .66, .36), (.055, .036, .018)):
            d = max(l, 1e-3) * a * .55; c, s = np.cos(lech), np.sin(lech); w = w * min(1., .3 + 2.5 * l)
            q = [self.ra(x * c - y * s, .035 + y * c + x * s) for x, y in ((-w, 0), (-w * 1.5, -d * .35), (-w * .3, -d * .75), (0, -d), (w * .3, -d * .75), (w * 1.5, -d * .35), (w, 0))]
            m.clear_points(); m.start_new_path(q[0]); m.add_cubic_bezier_curve_to(q[1], q[2], q[3]); m.add_cubic_bezier_curve_to(q[4], q[5], q[6]); m.add_line_to(q[0])
            m.set_fill(opacity=0. if l < .01 else 1.)
        return self


class Robot(Vat):
    """Robot nhỏ nhìn thẳng, điểm tựa giữa hai bánh xích. .cam_xuc("vui" | "buon" | "binh")."""

    def __init__(self, cao=1.7, mau=NGOC, xuc="binh"):
        toi_ = sam(mau, .74); G = []
        for k in (1, -1): G += [_cn(.285 * k, .375, .085, .24, toi_, .04), _tr(.285 * k, .235, .048, THEP2), _cn(.13 * k, .055, .2, .11, DEN, .05), _tr(.075 * k, .055, .026, THEP2), _tr(.185 * k, .055, .026, THEP2)]
        self.mat = VGroup()
        super().__init__(_el(0, .004, .62, .03, "#000000", .13), *G, _cn(0, .33, .46, .36, mau, .06), _cn(0, .345, .26, .17, pha(mau, .45, TRANG), .03), _tr(-.06, .345, .025, DEN_XE), _tr(.02, .345, .025, "#7FD6A2"), _cn(.09, .345, .03, .05, THEP2, .008),
                         _cn(0, .53, .12, .05, THEP2, .01), _gach((0, .9), (0, .965), THEP2, 4), _tr(0, .975, .025, "#E5384F"), _cn(0, .725, .54, .36, mau, .09), _cn(0, .72, .43, .24, DEN, .06), self.mat, dai=cao)
        self.cam_xuc(xuc)

    def cam_xuc(self, x):
        sang = "#8CE8FF"; k = np.linalg.norm(self._he()[1]); self.mat.submobjects = []
        for s in (-1, 1): self.mat.add(Ellipse(width=.062 * k, height=(.085 if x != "buon" else .06) * k, fill_color=sang, fill_opacity=1, stroke_width=0).move_to(self.ra(.095 * s, .745)))
        y = {"vui": (-.028, 1), "buon": (.022, -1), "binh": (0, 0)}[x]
        c = [self.ra(-.055, .665), self.ra(-.03, .665 + y[0]), self.ra(.03, .665 + y[0]), self.ra(.055, .665)]
        self.mat.add(CubicBezier(*c, stroke_color=sang, stroke_width=4)); return self


class ConLac(Vat):
    """Con lắc ngược trên xe. .trang_thai(x, theta): xe ở x (đơn vị màn hình, tính từ tâm ray), theta là góc lệch so với phương thẳng đứng, dương là ngả sang phải."""

    def __init__(self, ray=5., can=1.9, mau=XANH, mau_can=CAM):
        self.can_, self.r = can, .13; G = [_gach((-ray / 2, 0), (ray / 2, 0), THEP2, 6)] + [_gach((x, 0), (x - .11, -.13), THEP2, 2.4) for x in np.arange(-ray / 2 + .15, ray / 2 + .01, .3)]
        self.xe = VGroup(_cn(0, .37, .95, .4, mau, .08), _cn(0, .3, .95, .07, sam(mau, .72)), *[VGroup(_tr(x, .13, .13, DEN), _tr(x, .13, .06, THEP)) for x in (-.28, .28)])
        self.thanh = VGroup(_cn(0, .57 + can / 2, .1, can, mau_can, .05), _tr(0, .57 + can, .19, sam(mau_can, .85)), _tr(-.055, .57 + can + .055, .05, TRANG, mo=.6)); self.chot = _tr(0, .57, .075, DEN, vien=TRANG, net=2)
        self._dinh = Dot([0, .57 + can, 0], radius=.0005, fill_opacity=0, stroke_width=0); self.thanh.add(self._dinh)
        super().__init__(*G, self.xe, self.thanh, self.chot)

    def trang_thai(self, x, theta):
        o, h, n = self._he(); g = self.chot.get_center(); v = self._dinh.get_center() - g
        self.thanh.rotate((np.arctan2(n[1], n[0]) - theta) - np.arctan2(v[1], v[0]), about_point=g)
        VGroup(self.xe, self.thanh, self.chot).shift(o + x * h / np.linalg.norm(h) + .37 * n - self.xe[0].get_center())
        return self


class CanhTay(Vat):
    """Cánh tay robot hai khớp, điểm tựa ở đế. .khop(q1, q2): góc khớp vai so với phương ngang và góc khuỷu so với cánh tay trên. .dau là vị trí tay kẹp."""

    def __init__(self, l1=1.5, l2=1.2, mau=CAM, q=(1.2, -.9)):
        t = sam(mau, .75); vai = .42; self._g = [np.array([0, vai, 0.]), np.array([l1, vai, 0.]), np.array([l1 + l2, vai, 0.])]
        de = VGroup(_da([(-.42, 0), (.42, 0), (.26, .3), (-.26, .3)], DEN, .04), _cn(0, .02, 1.05, .09, THEP2, .03))
        duoi = VGroup(_cn(l1 / 2, vai, l1, .24, mau, .11), _cn(l1 / 2, vai, l1 * .55, .07, pha(mau, .55, TRANG), .03))
        tren = VGroup(_cn(l1 + l2 / 2 - .06, vai, l2 - .1, .18, t, .08), _gach((l1 + l2 - .14, vai + .02), (l1 + l2, vai + .13), DEN, 7), _gach((l1 + l2 - .14, vai - .02), (l1 + l2, vai - .13), DEN, 7))
        self._d = VGroup(*[Dot(p, radius=.0005, fill_opacity=0, stroke_width=0) for p in self._g]); kv = VGroup(_tr(0, vai, .19, DEN), _tr(0, vai, .09, THEP)); kk = VGroup(_tr(l1, vai, .15, DEN), _tr(l1, vai, .07, THEP))
        self.tren = VGroup(tren, self._d[2]); self.duoi = VGroup(duoi, kk, self._d[1]); super().__init__(de, self.duoi, self.tren, kv, self._d[0]); self.khop(*q)

    def khop(self, q1, q2):
        a, b, c = [d.get_center() for d in self._d]; goc = lambda v: np.arctan2(v[1], v[0])
        d1 = q1 + self.goc - goc(b - a); VGroup(self.duoi, self.tren).rotate(d1, about_point=a)
        b, c = self._d[1].get_center(), self._d[2].get_center(); self.tren.rotate(q1 + q2 + self.goc - goc(c - b), about_point=b); return self

    @property
    def dau(self): return self._d[2].get_center()


def bong(r=.2, mau=CAM):
    """Quả bóng có vệt sáng."""
    return VGroup(_tr(0, 0, r, mau, vien=sam(mau, .7), net=2), _el(-r * .32, r * .36, r * .5, r * .32, TRANG, .65).rotate(.6))


def lo_xo(a, b, vong=7, rong=.24, mau=XAM, day=4.5):
    """Lò xo nối a với b (dùng trong always_redraw khi hai đầu chạy)."""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); h = (b - a) / max(L, 1e-6); n = np.array([-h[1], h[0], 0.]); m = Net(stroke_color=mau, stroke_width=day)
    q = [a, a + h * L * .1] + [a + h * L * (.1 + .8 * (k + .5) / (2 * vong)) + n * rong * (1 if k % 2 else -1) for k in range(2 * vong)] + [a + h * L * .9, b]
    return m.set_points_as_corners(q)


def giam_chan(a, b, rong=.17, mau=XAM, day=4.5):
    """Bộ giảm chấn (pít tông trong xi lanh) nối a với b."""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); h = (b - a) / max(L, 1e-6); n = np.array([-h[1], h[0], 0.]); m = Net(stroke_color=mau, stroke_width=day); c, d, e = a + h * L * .3, a + h * L * .72, a + h * L * .52
    for q in ([a, c], [d + n * rong, c + n * rong, c - n * rong, d - n * rong], [e + n * rong * .8, e - n * rong * .8], [e, b]): m.start_new_path(q[0]); m.add_points_as_corners(q[1:])
    return m


def mat_dat(f, x0, x1, day=.55, mau=DAT, vien=DAT2, n=160, co=False):
    """Mặt đất dưới đường y = f(x) (tọa độ màn hình). f có thể là một số (đường phẳng)."""
    g = f if callable(f) else (lambda x: f); X = np.linspace(x0, x1, n); T = _P([(x, g(x)) for x in X]); y = min(p[1] for p in T) - day
    m = VGroup(Polygon(*T, *_P([(x1, y), (x0, y)]), fill_color=mau, fill_opacity=1, stroke_width=0), Net(stroke_color=CO_XANH if co else vien, stroke_width=7).set_points_as_corners(T))
    rng = np.random.default_rng(3)
    for x in np.arange(x0 + .25, x1 - .1, .55): h = rng.uniform(min(.14, day * .4), max(day * .75, day * .41)); m.add(_el(x + rng.uniform(-.1, .1), g(x) - h, .12, .035, vien, .6))
    return m.set_z_index(-1)


def gio(vung, n=9, mau=XAM, huong=1, hat=1):
    """Các vệt gió trong một Vung, dùng với ShowPassingFlash hoặc FadeIn."""
    r = np.random.default_rng(hat); g = VGroup()
    for k in range(n):
        y = vung.y0 + (k + r.uniform(.2, .8)) * vung.cao / n; x = r.uniform(vung.x0, vung.x0 + vung.rong * .5); d = r.uniform(.3, .5) * vung.rong; m = Net(stroke_color=mau, stroke_width=3)
        m.set_points_smoothly(_P([(x + d * s, y + .07 * np.sin(5 * s + k)) for s in np.linspace(0, 1, 6)][::huong])); g.add(m)
    return g


class LuoiO(VGroup):
    """Lưới ô (thế giới ô vuông). Hàng 0 ở trên cùng. .p(i, j) tâm ô; .to(i, j, màu), .chu(i, j, "..."), .tuong(i, j), .mui(i, j, "len|xuong|trai|phai") trả về vật để tự hiện."""

    def __init__(self, hang, cot, o=.9, mau=THEP2, nen=TRANG, net=2.6):
        super().__init__(); self.h, self.c, self.canh_o = hang, cot, o
        self.o = [[Square(o, stroke_color=mau, stroke_width=net, fill_color=nen, fill_opacity=1).move_to([(j - (cot - 1) / 2) * o, ((hang - 1) / 2 - i) * o, 0]).set_z_index(-2) for j in range(cot)] for i in range(hang)]
        for d in self.o: self.add(*d)

    def p(self, i, j): a, b, c = self.o[0][0].get_center(), self.o[0][min(1, self.c - 1)].get_center(), self.o[min(1, self.h - 1)][0].get_center(); return a + (b - a) * j + (c - a) * i

    def to(self, i, j, mau=VET, mo=.2): return Square(self.o[0][0].width * .96, stroke_width=0, fill_color=pha(mau, mo, TRANG), fill_opacity=1).move_to(self.p(i, j)).set_z_index(-1)

    def tuong(self, i, j):
        w = self.o[0][0].width * .97; g = VGroup(Square(w, stroke_width=0, fill_color=THEP2, fill_opacity=1)); d = w / 4
        for k in range(1, 4): g.add(_gach((-w / 2, -w / 2 + k * d), (w / 2, -w / 2 + k * d), THEP, 2))
        for k in range(4):
            for x in ((-.17, .3) if k % 2 else (-.36, .08, .4)): g.add(_gach((x * w, -w / 2 + k * d), (x * w, -w / 2 + (k + 1) * d), THEP, 2))
        return g.move_to(self.p(i, j)).set_z_index(-1)

    def chu(self, i, j, s, co=30, mau=MUC, **k): t = chu(str(s), co=co, mau=mau, **k); return t.move_to(self.p(i, j))

    def mui(self, i, j, huong, mau=CAM, dai=.52, day=6, lech=ORIGIN):
        v = dict(len=UP, xuong=DOWN, trai=LEFT, phai=RIGHT)[huong] * self.o[0][0].width * dai / 2; q = self.p(i, j) + lech
        return mui_ten(q - v, q + v, mau=mau, day=day, mui=.2)


class Mang(VGroup):
    """Mạng nơ-ron: Mang([3, 5, 5, 2], rong=4, cao=2.8). .nut[l][i], .canh[l]; .chay() trả về hoạt hình tín hiệu chạy từ trái sang phải."""

    def __init__(self, lop=(3, 5, 5, 2), rong=4., cao=2.8, mau=(XANH, NGOC, NGOC, CAM), r=.15):
        super().__init__(); L = len(lop); mau = list(mau) + [mau[-1]] * L; d = min(cao / max(lop), 2.9 * r + .2)
        self.nut = [VGroup(*[_tr(-rong / 2 + rong * l / (L - 1), (i - (n - 1) / 2) * d * -1, r, pha(mau[l], .28, TRANG), vien=mau[l], net=3.4) for i in range(n)]) for l, n in enumerate(lop)]
        self.canh = [VGroup(*[Line(a.get_center(), b.get_center(), stroke_color=THEP2, stroke_width=1.6, stroke_opacity=.6) for a in self.nut[l] for b in self.nut[l + 1]]) for l in range(L - 1)]
        self.add(*self.canh, *self.nut)

    def chay(self, mau=VANG, tg=1.6):
        L = [AnimationGroup(*[ShowPassingFlash(e.copy().set_stroke(mau, 3.4, 1), time_width=.7) for e in c], AnimationGroup(*[Indicate(q, color=mau, scale_factor=1.12) for q in self.nut[l + 1]])) for l, c in enumerate(self.canh)]
        return LaggedStart(*L, lag_ratio=.6, run_time=tg)


class Cot(VGroup):
    """Biểu đồ cột: Cot([.2, .5, .3], ten=["trái", "đứng", "phải"], rong=5, cao=2.6, toi_da=1). .dat(i, v) đổi chiều cao và số ngay (gọi trong updater được). .cot[i], .so[i], .ten[i]"""

    def __init__(self, gt, ten=None, rong=5., cao=2.8, mau=XANH, toi_da=None, le=2, co=32, be=.62, don_vi=""):
        super().__init__(); n = len(gt); self.gt, self.cao_, self.td = list(gt), cao, toi_da or max(max(gt), 1e-9) * 1.08; mau = list(mau) if isinstance(mau, (list, tuple)) else [mau] * n; w = rong / n
        self.day = Line(LEFT * rong / 2, RIGHT * rong / 2, stroke_color=XAM, stroke_width=3.4); self.add(self.day); self.cot, self.so, self.ten, self.b = [], [], [], w * be
        for i, v in enumerate(gt):
            x = -rong / 2 + w * (i + .5); c = Rectangle(width=self.b, height=1., stroke_width=0, fill_color=mau[i], fill_opacity=1).move_to([x, .5, 0]); s = So(v, le=le, co=co, mau=sam(mau[i])); self.cot.append(c); self.so.append(s); self.add(c, s)
            if ten: t = chu(ten[i], co=co, rong=w - .1, can="giua"); t.next_to([x, 0, 0], DOWN, buff=.16); self.ten.append(t); self.add(t)
        for i, v in enumerate(gt): self.dat(i, v)

    def dat(self, i, v):
        self.gt[i] = v; a, c, tl = self.day.get_center(), self.cot[i], self.cao_ / self.td; h = max(abs(v) * tl, .012); x = c.get_center()[0]
        c.stretch_to_fit_height(h).move_to([x, a[1] + (h if v >= 0 else -h) / 2, 0]); self.so[i].dat(v); self.so[i].next_to(c, UP if v >= 0 else DOWN, buff=.1); return self


def chuong(ax, mu=0., sg=1., mau=XANH, cao=None, mo=.22, day=5.5, n=160):
    """Quả chuông Gauss trên trục ax: VGroup(vùng tô, đường). cao: chiều cao đỉnh theo đơn vị trục y (mặc định là mật độ thật)."""
    f = lambda x: (cao if cao is not None else 1 / (sg * np.sqrt(TAU))) * np.exp(-.5 * ((x - mu) / sg) ** 2)
    return VGroup(ax.to(f, mau=mau, mo=mo, n=n), ax.ham(f, mau=mau, day=day, n=n))


def duong_muc(ax, f, muc, mau=THEP2, day=2.4, n=140):
    """Đường đồng mức f(x, y) = c trên trục ax. mau là một màu hoặc danh sách màu theo từng mức."""
    from contourpy import contour_generator
    X, Y = np.linspace(ax.x0, ax.x1, n), np.linspace(ax.y0, ax.y1, n); Z = np.array([[float(f(x, y)) for x in X] for y in Y]); C = contour_generator(X, Y, Z); g = VGroup()
    for i, c in enumerate(muc):
        for d in C.lines(c):
            if len(d) > 2: g.add(Net(stroke_color=mau[i % len(mau)] if isinstance(mau, (list, tuple)) else mau, stroke_width=day).set_points_as_corners([ax.p(*q) for q in d[::max(1, len(d) // 160)]] + [ax.p(*d[-1])]))
    return g


def nhiet(ax, f, mau=("#FFFFFF", "#F6B7CB", "#B3124F"), v0=None, v1=None, n=170, mo=1.):
    """Bản đồ nhiệt f(x, y) nằm vừa khung trục ax (ảnh, đặt dưới các nét). mau: dãy màu từ thấp tới cao. f nhận mảng numpy."""
    X, Y = np.meshgrid(np.linspace(ax.x0, ax.x1, n), np.linspace(ax.y1, ax.y0, n)); Z = np.asarray(f(X, Y), float) * np.ones_like(X); v0 = np.nanmin(Z) if v0 is None else v0; v1 = np.nanmax(Z) if v1 is None else v1
    T = np.clip((Z - v0) / (v1 - v0 + 1e-12), 0, 1); M = np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in mau], float); k = np.linspace(0, 1, len(mau))
    A = np.dstack([np.interp(T, k, M[:, i]) for i in range(3)] + [np.full_like(T, 255 * mo)]).astype(np.uint8); m = ImageMobject(A); m.set_resampling_algorithm(RESAMPLING_ALGORITHMS["cubic"])
    a, b = ax.p(ax.x0, ax.y0), ax.p(ax.x1, ax.y1); m.stretch_to_fit_width(b[0] - a[0]).stretch_to_fit_height(b[1] - a[1]).move_to((a + b) / 2); return m.set_z_index(-3)


class MatCong(VGroup):
    """Mặt cong z = f(x, y) vẽ nổi. MatCong(f, (-2,2), (-2,2), rong=5.2, cao_z=1.8). .p(x, y, z=None) điểm trên mặt; .duong(xs, ys) đường nằm trên mặt."""

    def __init__(self, f, x=(-2, 2), y=(-2, 2), rong=5.2, cao_z=1.7, xoay=-38, nghieng=27, n=26, mau=("#DCE9FB", "#8DB4EE", "#1D4FC4"), z=None, luoi=True):
        super().__init__(); self.f, self.x, self.y = f, x, y; X, Y = np.linspace(*x, n + 1), np.linspace(*y, n + 1); Z = np.array([[float(f(a, b)) for a in X] for b in Y]); self.z0, self.z1 = z or (Z.min(), Z.max()); self.cz = cao_z
        a, b = np.radians(xoay), np.radians(nghieng); self._m = (np.cos(a), np.sin(a), np.sin(b), np.cos(b)); self._k = 1.; self._o = Dot(ORIGIN, radius=.0005, fill_opacity=0, stroke_width=0); self._u = Dot(RIGHT, radius=.0005, fill_opacity=0, stroke_width=0)
        M = np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in mau], float); O = []
        for i in range(n):
            for j in range(n):
                q = [(X[j], Y[i]), (X[j + 1], Y[i]), (X[j + 1], Y[i + 1]), (X[j], Y[i + 1])]; z_ = [Z[i, j], Z[i, j + 1], Z[i + 1, j + 1], Z[i + 1, j]]; t = np.clip((np.mean(z_) - self.z0) / (self.z1 - self.z0 + 1e-12), 0, 1)
                gx, gy = (z_[1] - z_[0]) * cao_z / (self.z1 - self.z0 + 1e-12) * n, (z_[3] - z_[0]) * cao_z / (self.z1 - self.z0 + 1e-12) * n; s = 1 + .14 * np.tanh(.35 * (gx - gy)); c = np.clip([np.interp(t, np.linspace(0, 1, len(mau)), M[:, k]) * s for k in range(3)], 0, 255)
                O.append((self._sau(*q[0]), Polygon(*[self._chieu(*p_, v) for p_, v in zip(q, z_)], fill_color="#%02X%02X%02X" % tuple(int(v) for v in c), fill_opacity=1, stroke_color="#FFFFFF" if luoi else "#%02X%02X%02X" % tuple(int(v) for v in c), stroke_width=.9, stroke_opacity=.75)))
        self.mat = VGroup(*[p_ for _, p_ in sorted(O, key=lambda q: -q[0])]); self.add(self._o, self._u, self.mat); k = rong / self.mat.width; self.scale(k, about_point=ORIGIN); self.shift(-self.mat.get_center())

    def _uv(self, x, y): return (x - self.x[0]) / (self.x[1] - self.x[0]) - .5, (y - self.y[0]) / (self.y[1] - self.y[0]) - .5

    def _sau(self, x, y): u, v = self._uv(x, y); c, s, *_ = self._m; return u * s + v * c

    def _chieu(self, x, y, z):
        u, v = self._uv(x, y); c, s, sn, cn = self._m; X, D = u * c - v * s, u * s + v * c; h = (z - self.z0) / (self.z1 - self.z0 + 1e-12) - .5
        return np.array([X * 3.4, D * 3.4 * sn + h * self.cz * cn, 0.])

    def p(self, x, y, z=None, len_=0.):
        o, k = self._o.get_center(), np.linalg.norm(self._u.get_center() - self._o.get_center()); return o + k * self._chieu(x, y, self.f(x, y) if z is None else z) + UP * len_

    def duong(self, xs, ys, mau=CAM, day=6, len_=.03): return Net(stroke_color=mau, stroke_width=day).set_points_as_corners([self.p(a, b, len_=len_) for a, b in zip(xs, ys)])


class DongTG(VGroup):
    """Dòng thời gian có các mốc: DongTG(["0", "1", "2", "..."], rong=10). .p(i) vị trí mốc (i có thể lẻ)."""

    def __init__(self, nhan, rong=10., mau=XAM, co=32, r=.1, duoi=True):
        super().__init__(); self.n = len(nhan); self.truc_ = mui_ten(LEFT * rong / 2, RIGHT * (rong / 2 + .55), mau=mau, day=4); self.truc_l = Line(LEFT * rong / 2, RIGHT * rong / 2, stroke_opacity=0); self.add(self.truc_l, self.truc_)
        self.moc = VGroup(*[_tr(*self.p(i)[:2], r, TRANG, vien=mau, net=4) for i in range(self.n)]); self.so = VGroup(*[chu(s, co=co).next_to(self.p(i), DOWN if duoi else UP, buff=.24) for i, s in enumerate(nhan)]); self.add(self.moc, self.so)

    def p(self, i): a, b = self.truc_l.get_start(), self.truc_l.get_end(); return a + (b - a) * i / max(self.n - 1, 1)


def den_giao_thong(sang="do", cao=1.7):
    """Đèn giao thông: sang = do | vang | xanh."""
    M = dict(do=("#F0394D", 2), vang=("#FFC22E", 1), xanh=("#2FC46E", 0)); g = VGroup(_cn(0, 0, .52, 1.3, DEN, .12), _cn(0, -.85, .1, .5, THEP2, .02))
    for k, (c, i) in M.items(): g.add(_tr(0, (i - 1) * .39, .155, c if k == sang else "#4A5260")); g.add(_tr(0, (i - 1) * .39, .23, c, mo=.25 if k == sang else 0))
    return g.scale_to_fit_height(cao)


def vet_chay(diem, mau=XANH, day=4.5, mo=.9, giu=None):
    """Vệt để lại phía sau một điểm đang chạy: self.add(vet_chay(lambda: xe.get_center()))."""
    return TracedPath(diem, stroke_color=mau, stroke_width=day, stroke_opacity=mo, dissipating_time=giu)
