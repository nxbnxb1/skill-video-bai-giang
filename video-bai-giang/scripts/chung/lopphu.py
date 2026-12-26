"""Lớp phủ dùng chung cho mọi cảnh: nền, tiêu đề, nhãn BÀI GỐC / BỔ SUNG, thanh tiến độ, phụ đề.
Vẽ bằng Pillow, tách khỏi phần hoạt hình nên không bao giờ bị hình trong cảnh che mất."""
import glob, os, unicodedata
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, features

MT = os.environ.get("MT", "/tmp/mt")
from cauhinh import CH
from giao_dien import GD
MAU = dict(khung_tren=GD["khung"][0], khung_duoi=GD["khung"][1], giay=GD["giay"], kem=GD["kem"], trang=GD["tieu"], phu=GD["phu"], vang=GD["vang"], cham=GD["cham"], goc=GD["goc"], bosung=GD["bosung"])
LE = 64                         # lề trái, phải của phần chữ (px ở khung 1080p)
GX0, GX1, GY0, GY1 = 30, 1890, 122, 944          # tờ giấy
Y_PHU_DE = 962                  # mép trên của dải phụ đề


def tron_mau(a, b, t):
    return "#" + "".join("%02X" % round(x * (1 - t) + y * t) for x, y in zip(rgb(a), rgb(b)))


def do_sang(h):
    return sum(rgb(h)) / 3


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


_DUOI = dict(zip("₀₁₂₃₄₅₆₇₈₉₊₋₌ₐₑₒₓₕₖₗₘₙₚₛₜᵢⱼᵣᵤᵥ", "0123456789+−=aeoxhklmnpstijruv"))
_TREN = dict(zip("⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻ⁿᵀᵏᵗⁱʲᴺᵐ", "0123456789+−nTktijNm"))


class BoChu:
    """Vẽ chữ bằng Be Vietnam Pro, ký hiệu nào phông này không có thì lấy từ DejaVu Sans."""

    def __init__(self, ti_le=1.0):
        self.k = ti_le
        self.nho = {}
        from fontTools.ttLib import TTFont
        f = f"{MT}/fonts/BeVietnamPro-Regular.ttf"
        self.co = set(TTFont(f, lazy=True).getBestCmap()) if os.path.exists(f) else set()
        self.may = ImageFont.Layout.RAQM if features.check("raqm") else ImageFont.Layout.BASIC

    def phong(self, kieu, co, du_phong=False):
        khoa = (kieu, co, du_phong)
        if khoa not in self.nho:
            ten = ("DejaVuSans-Bold" if kieu in ("Bold", "SemiBold", "ExtraBold") else "DejaVuSans") if du_phong else f"BeVietnamPro-{kieu}"
            self.nho[khoa] = ImageFont.truetype(f"{MT}/fonts/{ten}.ttf", max(6, round(co * self.k * (0.94 if du_phong else 1))), layout_engine=self.may)
        return self.nho[khoa]

    def doan(self, s):
        """Cắt chuỗi thành từng đoạn (chữ, dùng phông dự phòng?, vị trí): 0 thường, -1 chỉ số dưới (t_f, x_{k+1}), 1 chỉ số trên (e^{-t})."""
        s = unicodedata.normalize("NFC", s)
        cap, i = [], 0
        while i < len(s):
            if s[i] in "_^" and i and i + 1 < len(s) and s[i + 1] != " " and s[i - 1] != " ":
                vt = -1 if s[i] == "_" else 1
                if s[i + 1] == "{" and "}" in s[i:]:
                    j = s.index("}", i); cap += [(ch, vt) for ch in s[i + 2:j]]; i = j + 1
                else:
                    cap.append((s[i + 1], vt)); i += 2
                continue
            if s[i] in _DUOI: cap.append((_DUOI[s[i]], -1))
            elif s[i] in _TREN: cap.append((_TREN[s[i]], 1))
            else: cap.append((s[i], 0))
            i += 1
        cum = []
        for ch, vt in cap:
            if cum and unicodedata.combining(ch): cum[-1][0] += ch
            else: cum.append([ch, vt])
        ra = []
        for c, vt in cum:
            dp = not all(ord(q) in self.co or q == " " for q in c)
            if ra and ra[-1][1] == dp and ra[-1][2] == vt: ra[-1][0] += c
            else: ra.append([c, dp, vt])
        return ra

    def rong(self, s, co, kieu="Medium"):
        return sum(self.phong(kieu, co * (.7 if vt else 1), dp).getlength(d) for d, dp, vt in self.doan(s)) / self.k

    def ve(self, d, x, y, s, co, kieu="Medium", mau="#FFFFFF", neo="ls"):
        """x, y tính theo khung 1080p; neo: 'l' trái, 'm' giữa, 'r' phải; đường chân chữ nằm ở y."""
        r = self.rong(s, co, kieu)
        x = x - (r / 2 if neo[0] == "m" else r if neo[0] == "r" else 0)
        px = x * self.k
        for doan, dp, vt in self.doan(s):
            f = self.phong(kieu, co * (.7 if vt else 1), dp)
            d.text((px, (y - vt * co * (.38 if vt > 0 else .2)) * self.k), doan, font=f, fill=mau, anchor="ls")
            px += f.getlength(doan)
        return r


PHEP_TINH = {"=", "+", "−", "-", "×", "·", "≤", "≥", "<", ">", "≈", "≠", "→", "∈", "/"}


class LopPhu:
    """Nền + tiêu đề của một cảnh, và ảnh phụ đề của từng câu."""

    def __init__(self, W, H, thong_tin):
        self.W, self.H, self.k = W, H, H / 1080
        self.tt = thong_tin
        self.chu = BoChu(self.k)
        self.nen_tron = self._nen()                       # nền không tiêu đề (dùng khi chuyển cảnh)
        self.nen = self._tieu_de(self.nen_tron.copy())    # nền có tiêu đề
        self._pd = {}
        self.y_pd = round(Y_PHU_DE * self.k)

    def _van(self, H, W):
        """Vân đường đồng mức mờ trên khung, chỉ để trang trí; tắt bằng "hoa_van": false."""
        h, w = 270, 480
        y, x = np.mgrid[0:h, 0:w] / np.array([h, w]).reshape(2, 1, 1)
        x = x * W / H
        z = np.zeros((h, w))
        for cx, cy, r, a in ((.25, .1, .42, 1.), (1.6, -.05, .5, 1.1), (1.0, 1.08, .55, .9), (.05, .95, .4, -.8), (1.75, .8, .35, .9)):
            z += a * np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / r ** 2)
        z = np.asarray(Image.fromarray(z.astype(np.float32)).resize((W, H), Image.BICUBIC), float)
        gy, gx = np.gradient(z)
        d = np.abs((z * 11) % 1 - .5) / np.maximum(np.hypot(gx, gy) * 11, 1e-6)      # khoảng cách (px) tới đường đồng mức gần nhất
        return np.clip(1.25 * self.k + .5 - d, 0, 1)[..., None]

    def _nen(self):
        H, W, k = self.H, self.W, self.k
        y = np.linspace(0, 1, H)[:, None, None]
        x = np.linspace(0, 1, W)[None, :, None]
        a, b = np.array(rgb(MAU["khung_tren"]), float), np.array(rgb(MAU["khung_duoi"]), float)
        u = np.clip(.75 * y + .25 * x, 0, 1)
        g = a * (1 - u) + b * u
        if CH["hoa_van"]: g = g + (255 - g) * .085 * self._van(H, W) if g.mean() < 150 else g - 9 * self._van(H, W)
        o = np.full((H, W, 4), 255, np.uint8)
        o[..., :3] = np.clip(g, 0, 255)
        im = Image.fromarray(o)
        hop = [q * k for q in (GX0, GY0, GX1, GY1)]
        bong = Image.new("L", (W, H), 0)                                              # bóng đổ dưới tờ giấy
        ImageDraw.Draw(bong).rounded_rectangle([hop[0], hop[1] + 9 * k, hop[2], hop[3] + 9 * k], radius=24 * k, fill=150)
        bong = bong.filter(ImageFilter.GaussianBlur(15 * k))
        im.paste(Image.new("RGBA", (W, H), (3, 16, 28, 255)), (0, 0), bong)
        phu = self.tt.get("loai", "goc") != "goc"
        to = 3                                                                         # vẽ to gấp 3 rồi thu lại cho mép mịn
        giay = Image.new("RGBA", (W, H), rgb(MAU["kem"] if phu else MAU["giay"]) + (255,))
        dg = ImageDraw.Draw(giay)
        r = 1.5 * k
        for i in range(round((GX0 + 34) * k), round(GX1 * k), round(45 * k)):        # chấm lưới rất nhạt như giấy kẻ
            for j in range(round((GY0 + 31) * k), round(GY1 * k), round(45 * k)):
                dg.ellipse([i - r, j - r, i + r, j + r], fill=MAU["cham"])
        mat = Image.new("L", (W * to, H * to), 0)
        ImageDraw.Draw(mat).rounded_rectangle([q * to for q in hop], radius=24 * k * to, fill=255)
        im.paste(giay, (0, 0), mat.resize((W, H), Image.LANCZOS))
        d = ImageDraw.Draw(im)
        P = self.tt.get("phan", [])                                                    # thanh tiến độ ở mép trên
        if P:
            i0, n = self.tt.get("phan_so", 0), len(P)
            w = (1920 - 2 * LE - 8 * (n - 1)) / n
            for i in range(n):
                x0 = LE + i * (w + 8)
                d.rounded_rectangle([x0 * k, 10 * k, (x0 + w) * k, 16 * k], radius=3 * k, fill=MAU["vang"] if i == i0 else GD["phu"] if i < i0 else ("#D0D5DD" if do_sang(MAU["khung_tren"]) > 150 else tron_mau(MAU["khung_tren"], "#FFFFFF", .22)))
        return np.array(im)

    def _tieu_de(self, o):
        im = Image.fromarray(o)
        d = ImageDraw.Draw(im)
        tt, k = self.tt, self.k
        if tt.get("tieu"):
            co = 40
            toi_da = 1920 - 2 * LE - 430
            while co > 26 and self.chu.rong(tt["tieu"], co, "Bold") > toi_da:
                co -= 1
            self.chu.ve(d, LE, 66, tt["tieu"], co, "Bold", MAU["trang"])
            x = LE
            if tt.get("phan"):
                p = tt["phan"][tt.get("phan_so", 0)]
                x += self.chu.ve(d, x, 103, f"Phần {tt.get('phan_so', 0) + 1}/{len(tt['phan'])}: {p}", 23, "SemiBold", MAU["vang"]) + 20
            if tt.get("goc"):
                if x > LE:
                    d.line([(x * k, 86 * k), (x * k, 105 * k)], fill=MAU["phu"], width=max(1, round(2 * k)))
                    x += 20
                self.chu.ve(d, x, 103, tt["goc"], 23, "Italic", MAU["phu"])
        if tt.get("nhan"):
            goc = tt.get("loai", "goc") == "goc"
            c = MAU["goc"] if goc else MAU["bosung"]
            r = self.chu.rong(tt["nhan"], 22, "Bold")
            x1 = 1920 - LE
            x0 = x1 - r - 36
            d.rounded_rectangle([x0 * k, 42 * k, x1 * k, 84 * k], radius=21 * k, fill=None if goc else c, outline=c, width=max(1, round(2.4 * k)))
            self.chu.ve(d, x0 + 18, 71, tt["nhan"], 22, "Bold", c if goc else "#2B1800")
        return np.array(im)

    def ngat(self, s, co=34, toi_da=1640):
        """Phụ đề dài thì ngắt hai dòng cân nhau, ưu tiên ngắt sau dấu câu."""
        if self.chu.rong(s, co) <= toi_da:
            return [s]
        w = s.split(" ")
        tot = None
        for i in range(1, len(w)):
            a, b = " ".join(w[:i]), " ".join(w[i:])
            ra, rb = self.chu.rong(a, co), self.chu.rong(b, co)
            diem = max(ra, rb) - (90 if w[i - 1][-1] in ".,:;?!" else 0) + (120 if len(w[i]) <= 1 else 0)
            diem += (600 if a.count("(") > a.count(")") and len(a) - a.rfind("(") + b.find(")") < 34 else 0)          # không cắt đôi một ngoặc ngắn như (6, 8)
            diem += (260 if w[i - 1] in PHEP_TINH or w[i] in PHEP_TINH else 0)                                        # không cắt giữa một phép tính như x = 5
            if tot is None or diem < tot[0]:
                tot = (diem, a, b)
        return [tot[1], tot[2]]

    def phu_de(self, s):
        """Ảnh dải phụ đề (H_dải, W, 4) của một câu."""
        if s not in self._pd:
            dai = self.nen_tron[self.y_pd:].copy()
            dai[..., :3] = (dai[..., :3] * (.42 if dai[..., :3].mean() < 150 else .03) + np.array(GD["dai"]) * (.58 if dai[..., :3].mean() < 150 else .97)).astype(np.uint8)      # sẫm lại để chữ phụ đề luôn rõ
            if s:
                im = Image.fromarray(dai)
                d = ImageDraw.Draw(im)
                co = 34
                L = self.ngat(s, co)
                while max(self.chu.rong(q, co) for q in L) > 1920 - 2 * LE and co > 22:
                    co -= 1
                    L = self.ngat(s, co)
                y0 = 1080 - Y_PHU_DE
                ys = [y0 / 2 + 11] if len(L) == 1 else [y0 / 2 - 10, y0 / 2 + 35]
                for q, y in zip(L, ys):
                    self.chu.ve(d, 960, y, q, co, "Medium", GD["pd"], "ms")
                dai = np.array(im)
            self._pd[s] = dai
        return self._pd[s]


def thong_tin_canh(bai_json, ma):
    """Gom tiêu đề, trang tài liệu, phần... của một cảnh từ bai.json."""
    c = dict(bai_json["canh"][ma]) if isinstance(bai_json["canh"], dict) else {}
    P = bai_json.get("phan", [])
    so = next((i for i, p in enumerate(P) if ma in p["canh"]), 0)
    loai = c.get("loai", "goc")
    tr = str(c.get("tr", "")).strip()
    nhan = c.get("nhan") or ((CH["nhan_goc"] + " · tr. " + tr) if loai == "goc" and tr else "BỔ SUNG" + (" · cho tr. " + tr if tr else "") if loai != "goc" else "")
    return dict(tieu=c.get("tieu", ""), goc=c.get("goc", ""), loai=loai, nhan=nhan, phan=[p["ten"] for p in P], phan_so=so)
