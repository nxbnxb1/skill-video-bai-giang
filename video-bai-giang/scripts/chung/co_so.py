"""Cơ sở của thư viện cảnh giảng: cấu hình Manim, bảng màu, chữ Việt, công thức tô màu theo ký hiệu, vùng bố cục.
Cỡ chữ `co` luôn tính bằng px ở khung 1080p (chữ thường 38, công thức 54, nhãn 30, nhỏ nhất 26)."""
from __future__ import annotations
import glob, json, math, os, re, sys
import numpy as np

MT = os.environ.get("MT", "/tmp/mt")
XEM = os.environ.get("XEM") == "1"          # chế độ xem thử: ảnh nhỏ, ít khung hình
W_PX, H_PX, FPS = (960, 540, 6) if XEM else (1920, 1080, 30)

from manim import *                          # noqa: F401,F403
from manim import config
config.pixel_width, config.pixel_height, config.frame_rate = W_PX, H_PX, FPS
config.disable_caching = True
config.progress_bar = "none"
config.verbosity = "ERROR"
config.media_dir = os.environ.get("MEDIA", "/tmp/media")
import manimpango
for _f in sorted(glob.glob(f"{MT}/fonts/*.ttf")):
    manimpango.register_font(_f)
FONT = "Be Vietnam Pro"

# ---------- màu: một ký hiệu một màu suốt khóa. Mọi màu chữ đạt tương phản >= 4,5:1 trên giấy (WCAG AA) ----------
MUC, TRANG, GIAY = "#14212E", "#FFFFFF", "#FBFCFE"      # mực (chữ thường), trắng, nền giấy
XAM, XAM_NHAT, O_PHU = "#4B6072", "#B7CBDA", "#EAF2F9"  # chữ phụ, nét rất nhạt, nền ô hình phụ
XANH = "#1D4ED8"      # đại lượng chính
CAM = "#BE3D08"       # thứ ta chọn, tác động vào
TIM = "#7E22CE"       # đại lượng phụ, khái niệm trừu tượng
HONG = "#BE185D"      # giá trị, kết quả cần tính
NGOC = "#0B6B63"      # mô hình, quy luật
LA = "#13703A"        # đúng, tối ưu, kết quả tốt
DO = "#C81E1E"        # sai, cấm, nguy hiểm
VANG = "#9A5B00"      # đang nói tới, kết luận (chữ và nét)
VET = "#FDE047"       # vệt bút dạ quang vàng (chỉ để tô nền, không dùng cho chữ và nét)
TEN_MAU = dict(Xam=XAM, Xanh=XANH, Cam=CAM, Tim=TIM, Hong=HONG, Ngoc=NGOC, La=LA, Do=DO, Vang=VANG)
from giao_dien import GD
if GD["toi"]:          # giao diện tối: chữ sáng trên nền tối
    MUC, GIAY, XAM, XAM_NHAT, O_PHU = "#F5F7FA", GD["giay"], "#B4BAC6", "#3A404C", "#1E222A"
    XANH, CAM, TIM, HONG, NGOC, LA, DO, VANG, VET = "#6CC5FF", "#FFA94D", "#CDA8FF", "#FF93B8", "#5EE6CF", "#86EFA0", "#FF7B72", "#FFD866", "#6B5710"
    TEN_MAU = dict(Xam=XAM, Xanh=XANH, Cam=CAM, Tim=TIM, Hong=HONG, Ngoc=NGOC, La=LA, Do=DO, Vang=VANG)
from cauhinh import CH
_MAU = dict(XANH=XANH, CAM=CAM, TIM=TIM, HONG=HONG, NGOC=NGOC, LA=LA, DO=DO, VANG=VANG, XAM=XAM, MUC=MUC)
_BAI = json.load(open(os.environ["BAI"] + "/bai.json", encoding="utf-8")) if os.environ.get("BAI") else {}
KY_HIEU = {k: _MAU[v] for k, v in {**CH["mau_ky_hieu"], **_BAI.get("mau_ky_hieu", {})}.items()}          # của khóa, rồi của riêng bài


def do_choi(c):
    """Độ sáng tương đối theo WCAG của mã màu hoặc bộ ba 0..255."""
    v = np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)] if isinstance(c, str) else c[:3], float) / 255
    v = np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4)
    return float(v @ [.2126, .7152, .0722])


def tuong_phan(a, b):
    x, y = do_choi(a), do_choi(b)
    return (max(x, y) + .05) / (min(x, y) + .05)


def pha(c, o=.12, nen=GIAY):
    """Màu c pha loãng trên nền giấy (thay cho độ mờ, để nền luôn đặc)."""
    return "#" + "".join("%02X" % round(int(c[i:i + 2], 16) * o + int(nen[i:i + 2], 16) * (1 - o)) for i in (1, 3, 5))


def sam(c, k=.78):
    """Bản sẫm hơn của màu c, dùng cho chữ đặt trên nền cùng màu."""
    if GD["toi"]: return c
    return "#" + "".join("%02X" % round(int(c[i:i + 2], 16) * k) for i in (1, 3, 5))


def dat_mau(**doi):
    """Đổi màu ký hiệu cho riêng một cảnh: dat_mau(Q=None, p=None, theta=CAM). None là bỏ tô màu."""
    for k, v in doi.items():
        k = k if len(k) == 1 else "\\" + k
        if v is None:
            KY_HIEU.pop(k, None)
        else:
            KY_HIEU[k] = v


# ---------- LaTeX ----------
_LENH = "".join(r"\newcommand{\m%s}[1]{{\color[HTML]{%s}#1}}" % (k, v[1:]) for k, v in TEN_MAU.items())
_DAU = r"""\usepackage{amsmath,amssymb,mathtools,bm,cancel}
\usepackage{xcolor}
\usepackage[no-math]{fontspec}
\setmainfont{BeVietnamPro-Regular.ttf}[Path=%s/fonts/,BoldFont=BeVietnamPro-Bold.ttf,ItalicFont=BeVietnamPro-Italic.ttf,BoldItalicFont=BeVietnamPro-SemiBoldItalic.ttf]
\newcommand{\R}{\mathbb{R}}\newcommand{\E}{\mathbb{E}}\newcommand{\T}{^{\top}}
\DeclareMathOperator*{\argmin}{arg\,min}\DeclareMathOperator*{\argmax}{arg\,max}
""" % MT + _LENH
_LOP = r"\documentclass[preview]{standalone}"
MAU_CT = TexTemplate(tex_compiler="xelatex", output_format=".xdv", documentclass=_LOP, preamble=_DAU)
MAU_CHU = TexTemplate(tex_compiler="xelatex", output_format=".xdv", documentclass=_LOP,
                      preamble=_DAU + r"\DeclareMathSizes{10}{11.4}{8}{6}\linespread{1.18}\setlength{\parindent}{0pt}")
config.tex_template = MAU_CT
PT = 1.40625          # px (1080p) của một em cho mỗi đơn vị font_size của Tex
PG = float(os.environ.get("HE_SO_PANGO", "1.7778"))   # tương tự cho Text (Pango)

_BO_QUA = {r"\text", r"\mathrm", r"\operatorname", r"\textbf", r"\mbox", r"\color", r"\textcolor", r"\begin", r"\end", r"\hspace",
           r"\vspace", r"\mathcal", r"\mathbb", r"\mathfrak", r"\phantom", r"\textit", r"\argmin", r"\argmax"} | {r"\m" + k for k in TEN_MAU}
_DAU_TREN = {r"\dot", r"\ddot", r"\bar", r"\hat", r"\tilde", r"\mathbf", r"\vec", r"\boldsymbol", r"\bm", r"\widehat", r"\overline", r"\widetilde"}


def _cum(s, i):
    """Lấy một cụm LaTeX bắt đầu ở i: một nhóm {...}, một lệnh, hoặc một ký tự. Trả về (cụm, vị trí sau cụm)."""
    while i < len(s) and s[i] == " ":
        i += 1
    if i >= len(s):
        return "", i
    if s[i] == "{":
        d, j = 0, i
        while j < len(s):
            if s[j] == "\\":
                j += 2
                continue
            d += (s[j] == "{") - (s[j] == "}")
            j += 1
            if d == 0:
                return s[i:j], j
        return s[i:], len(s)
    if s[i] == "\\":
        m = re.match(r"\\([a-zA-Z]+|.)", s[i:])
        return m.group(0), i + len(m.group(0))
    return s[i], i + 1


def to_mau(s, bang=None):
    """Tô màu các ký hiệu trong công thức theo KY_HIEU; không đụng tới chữ trong \\text{...} hay tên lệnh."""
    bang = KY_HIEU if bang is None else bang
    if not bang:
        return s
    ra, i = [], 0
    boc = lambda c, t: r"{\color[HTML]{%s}%s}" % (c[1:], t)
    while i < len(s):
        if s[i] == "\\":
            m = re.match(r"\\([a-zA-Z]+|.)", s[i:])
            lenh = m.group(0)
            i += len(lenh)
            q = re.match(r"\[[^\]]*(?:pt|em|ex|mm|cm)\]", s[i:]) if lenh == "\\\\" else None       # khoảng cách dòng \\[3pt]
            if q: ra.append(lenh + q.group(0)); i += len(q.group(0)); continue
            if lenh in _BO_QUA:
                ra.append(lenh)
                so = 2 if lenh == r"\textcolor" else 1
                while i < len(s) and s[i] == "*":
                    ra.append("*"); i += 1
                if i < len(s) and s[i] == "[":
                    j = s.index("]", i) + 1; ra.append(s[i:j]); i = j
                for _ in range(so):
                    if i < len(s) and s[i] == "{":
                        g, i = _cum(s, i); ra.append(g)
            elif lenh in _DAU_TREN:
                g, j = _cum(s, i)
                loi = g.strip("{}").strip()
                if loi in bang:
                    ra.append(boc(bang[loi], lenh + "{" + loi + "}")); i = j
                else:
                    ra.append(lenh)
                    if i < len(s) and s[i].isalpha():
                        ra.append(" ")
            elif lenh in bang:
                ra.append(boc(bang[lenh], lenh))
            else:
                ra.append(lenh)
                if i < len(s) and s[i].isalpha():
                    ra.append(" ")
        elif s[i] == "f" and i and s[i - 1] == "_":           # t_f, X_f: chỉ số "cuối", không phải hàm f
            ra.append("f"); i += 1
        elif s[i] in bang and s[i].isalpha():
            ra.append(boc(bang[s[i]], s[i])); i += 1
        else:
            ra.append(s[i]); i += 1
    # "{{" ở đầu chuỗi hoặc sau dấu cách bị Manim hiểu là ký hiệu tách phần: chèn \\relax để tránh
    return re.sub(r"(^|\s)\{\{", r"\1{\\relax{", "".join(ra))


def _to_mau_trong_chu(s):
    return re.sub(r"\$([^$]+)\$", lambda m: "$" + to_mau(m.group(1)) + "$", s)


def _thoat(s):
    """Thoát ký tự đặc biệt của LaTeX ở phần chữ (ngoài $...$)."""
    p = re.split(r"(\$[^$]+\$)", s)
    return "".join(q if q.startswith("$") else re.sub(r"(?<!\\)([%&#])", r"\\\1", q) for q in p)


class Net(VMobject):
    """Đường nét: không bao giờ bị tô kín dù đổi màu hay đổi độ mờ."""

    def set_fill(self, color=None, opacity=None, family=True):
        return super().set_fill(color, 0, family)


# ---------- chữ ----------
_do = {}


def do_rong(s, co=38, dam=False):
    """Bề ngang (đơn vị khung) của một dòng chữ thường, đo nhanh bằng Pillow."""
    from PIL import ImageFont
    k = ("Bold" if dam else "Regular")
    if k not in _do:
        _do[k] = ImageFont.truetype(f"{MT}/fonts/BeVietnamPro-{k}.ttf", 100)
    return _do[k].getlength(s) * co / 100 / 135


def xuong_dong(s, rong, co=38, dam=False):
    ra = []
    for doan in s.split("\n"):
        d = ""
        for w in doan.split(" "):
            t = (d + " " + w).strip()
            if d and do_rong(t, co, dam) > rong:
                ra.append(d); d = w
            else:
                d = t
        ra.append(d)
    return "\n".join(ra)


def chu(*s, co=38, mau=MUC, dam=False, nghieng=False, rong=None, can="trai"):
    """Chữ Việt. Lẫn được công thức trong $...$, \\textbf{...} và màu \\mVang{...} \\mXanh{...} \\mCam{...} ...
    Truyền nhiều chuỗi thì mỗi chuỗi là một phần: chu("với ", r"$\\delta x$", " bất kỳ")[1]. `rong` (đơn vị khung) để tự xuống dòng."""
    lien = "".join(s)
    if len(s) == 1 and not any(c in lien for c in "$\\"):
        t = xuong_dong(lien, rong, co, dam) if rong else lien
        m = Text(t, font=FONT, font_size=co / PG, color=mau, weight=BOLD if dam else NORMAL, slant=ITALIC if nghieng else NORMAL,
                 line_spacing=.62, disable_ligatures=True)
        if can != "trai" and "\n" in t:
            _can_giua(m, t)
    else:
        p = [_to_mau_trong_chu(_thoat(q)) for q in s]
        if dam:
            p = [r"\textbf{" + q + "}" for q in p]
        if nghieng:
            p = [r"\textit{" + q + "}" for q in p]
        if rong:
            w = rong * 135 / co * 10
            p[0] = r"\parbox{%.1fpt}{%s " % (w, r"\centering" if can == "giua" else r"\raggedright") + p[0]
            p[-1] += "}"
        m = Tex(*p, tex_template=MAU_CHU, font_size=co / PT, color=mau, tex_environment=None)
    m.la_chu, m.co_chu, m.noi_dung = True, co, lien
    return m


def _can_giua(m, t):
    i, dong = 0, []
    for d in t.split("\n"):              # mỗi ký tự, kể cả dấu cách và dấu xuống dòng, là một phần tử
        dong.append(VGroup(*[q for q, c in zip(m.submobjects[i:i + len(d)], d) if c != " "])); i += len(d) + 1
    x = VGroup(*dong).get_center()[0]
    for g in dong:
        g.set_x(x)


def ct(*s, co=54, mau=MUC, to=True, **k):
    """Công thức. Mỗi chuỗi là một phần, dùng lại bằng chỉ số: f = ct(r"\\Delta J", "=", r"J(x+\\delta x)"); f[2]. Ký hiệu tự tô màu."""
    p = [to_mau(q) if to else q for q in s]
    m = MathTex(*p, tex_template=MAU_CT, font_size=co / PT, color=mau, **k)
    m.la_chu, m.co_chu, m.noi_dung = True, co, " ".join(s)
    return m


def vn(v, le=2, dau=False):
    """Viết số kiểu Việt Nam: 0.53 -> 0,53."""
    s = f"{abs(v):.{le}f}".replace(".", ",")
    am = v < 0 and float(f"{v:.{le}f}") != 0
    return ("−" if am else "+" if dau else "") + s


# ---------- vùng bố cục (đơn vị khung: cao 8, ngang 14,22) ----------
class Vung:
    """Một ô chữ nhật để đặt hình: Vung(trái, phải, dưới, trên)."""

    def __init__(self, x0, x1, y0, y1):
        self.x0, self.x1, self.y0, self.y1 = x0, x1, y0, y1

    rong = property(lambda s: s.x1 - s.x0)
    cao = property(lambda s: s.y1 - s.y0)
    tam = property(lambda s: np.array([(s.x0 + s.x1) / 2, (s.y0 + s.y1) / 2, 0.]))
    goc_tren = property(lambda s: np.array([s.x0, s.y1, 0.]))

    def ngang(self, *ti_le, ho=.45):
        """Chia theo chiều ngang: TOAN.ngang(.55, .45) -> hai cột."""
        w = (self.rong - ho * (len(ti_le) - 1)) / sum(ti_le)
        ra, x = [], self.x0
        for t in ti_le:
            ra.append(Vung(x, x + t * w, self.y0, self.y1)); x += t * w + ho
        return ra

    def doc(self, *ti_le, ho=.35):
        """Chia từ trên xuống dưới."""
        h = (self.cao - ho * (len(ti_le) - 1)) / sum(ti_le)
        ra, y = [], self.y1
        for t in ti_le:
            ra.append(Vung(self.x0, self.x1, y - t * h, y)); y -= t * h + ho
        return ra

    def thu(self, d=.2):
        return Vung(self.x0 + d, self.x1 - d, self.y0 + d, self.y1 - d)

    def dat(self, m, can="giua", vua=True):
        """Đặt vật vào vùng; to quá thì thu nhỏ cho vừa. can: giua, tren, duoi, trai, phai hoặc ghép 'tren trai'."""
        if vua:
            k = min(1., self.rong / max(m.width, 1e-6), self.cao / max(m.height, 1e-6))
            if k < 1:
                m.scale(k)
        m.move_to(self.tam)
        for c in can.split():
            if c == "tren": m.align_to([0, self.y1, 0], UP)
            if c == "duoi": m.align_to([0, self.y0, 0], DOWN)
            if c == "trai": m.align_to([self.x0, 0, 0], LEFT)
            if c == "phai": m.align_to([self.x1, 0, 0], RIGHT)
        return m

    def khung(self, mau=XAM_NHAT, nen=O_PHU, mo=1., bo=.16):
        """Ô nền để đặt hình phụ vào trong."""
        r = RoundedRectangle(width=self.rong, height=self.cao, corner_radius=bo, stroke_color=mau, stroke_width=2, fill_color=nen, fill_opacity=mo)
        r.move_to(self.tam).set_z_index(-3)
        r.la_khung = True
        return r


TOAN = Vung(-6.5, 6.5, -2.74, 2.86)          # toàn bộ phần giữa tiêu đề và phụ đề
TRAI, PHAI = TOAN.ngang(.54, .46, ho=.5)
