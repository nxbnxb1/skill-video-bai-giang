"""Hình riêng của bài mẫu. Mỗi hàm nhận cảnh `s`, ô hình `o` và tham số riêng; s.con(s.cau, "het") là số giây còn lại của câu."""
from vat_the import *


def _ban_kinh(o): return min(o.rong, o.cao) * .36


def hinh_tron(s, o, nhan_r=False, chu_r="$r$"):
    r = _ban_kinh(o); t = Circle(r, color=HONG, stroke_width=6, fill_color=pha(HONG, .12), fill_opacity=1).move_to(o.tam)
    s.play(DrawBorderThenFill(t), run_time=1.)
    if nhan_r:
        l = Line(o.tam, o.tam + RIGHT * r, color=XANH, stroke_width=7); n = chu(chu_r, co=40, mau=XANH).next_to(l, UP, buff=.14)
        s.play(Create(l), FadeIn(Dot(o.tam, .07, color=MUC)), FadeIn(n), run_time=.6)


def _mui(n, r, tam):
    """n múi của hình tròn, tô hai màu xen kẽ."""
    a = TAU / n
    return VGroup(*[Sector(radius=r, angle=a, start_angle=PI / 2 - a / 2 + k * a, fill_color=pha(XANH if k % 2 else CAM, .55), fill_opacity=1, stroke_color=GIAY, stroke_width=2).shift(tam) for k in range(n)])


def _xep(n, r, tam):
    """Cùng n múi đó, xếp xen kẽ thành dải."""
    a, w = TAU / n, 2 * r * np.sin(PI / n); ra = VGroup()
    for k in range(n):
        x = (k - (n - 1) / 2) * w / 2; len_ = k % 2 == 0          # múi chẵn: đỉnh ở dưới, cung ở trên
        q = Sector(radius=r, angle=a, start_angle=(PI / 2 if len_ else -PI / 2) - a / 2, fill_color=pha(CAM if len_ else XANH, .55), fill_opacity=1, stroke_color=GIAY, stroke_width=2)
        ra.add(q.shift(tam + np.array([x, -r / 2 if len_ else r / 2, 0])))
    return ra


def cat_banh(s, o, n=12):
    s.mui_, s.r_ = _mui(n, _ban_kinh(o) * 1.1, o.tam), _ban_kinh(o) * 1.1
    s.play(FadeIn(s.mui_), run_time=.8)
    s.play(*[q.animate.shift(.22 * (q.get_center() - o.tam) / np.linalg.norm(q.get_center() - o.tam)) for q in s.mui_], run_time=1.4)


def xep_mui(s, o):
    s.dai_ = _xep(len(s.mui_), s.r_, o.tam)
    s.play(*[Transform(a, b) for a, b in zip(s.mui_, s.dai_)], run_time=s.con(s.cau, "het", it_nhat=2.5) * .8)


def soi_mep(s, o):
    w, r = s.dai_.width, s.r_
    s.play(*[Create(Line(o.tam + [-w / 2, y, 0], o.tam + [w / 2, y, 0], color=DO, stroke_width=5).set_z_index(4)) for y in (r / 2, -r / 2)], run_time=.9)


def nhieu_mui(s, o):
    r = _ban_kinh(o) * 1.1; g = _xep(12, r, o.tam); s.play(FadeIn(g), run_time=.4); t = max(1.2, s.con(s.cau, "het", it_nhat=3.) / 3 - .3)
    for n in (24, 60):
        m = _xep(n, r, o.tam); s.play(FadeOut(g), FadeIn(m), run_time=.7); g = m; s.wait(max(.1, t - .7))


def chu_nhat(s, o):
    w = o.rong * .8; h = w / PI          # đúng tỉ lệ thật: dài pi r, cao r
    q = Rectangle(width=w, height=h, stroke_color=HONG, stroke_width=6, fill_color=pha(HONG, .12), fill_opacity=1).move_to(o.tam)
    d = VGroup(ct(r"\pi r", co=46).next_to(q, DOWN, buff=.2), ct("r", co=46).next_to(q, LEFT, buff=.16))
    s.play(DrawBorderThenFill(q), run_time=1.); s.play(FadeIn(d), run_time=.4)
