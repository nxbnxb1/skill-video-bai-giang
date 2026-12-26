"""Lớp Canh: khớp hình với lời đọc, ghi video kèm lớp phủ, chụp ảnh xem thử và tự dò lỗi đè hình."""
from __future__ import annotations
import subprocess, unicodedata
from co_so import *                                      # noqa: F401,F403
from lopphu import LopPhu, thong_tin_canh
from doc_kh import tu_hien
from PIL import Image
from manim.camera.camera import Camera
from manim.mobject.text.tex_mobject import MathTexPart, SingleStringMathTex
from manim.renderer.cairo_renderer import CairoRenderer
from manim.scene.scene_file_writer import SceneFileWriter
from manim.scene.section import DefaultSectionType, Section

FF = os.environ.get("FFP", "ffmpeg")
T_VAO, T_RA = .3, .45          # thời gian tiêu đề hiện ra và cảnh mờ đi
_em = lambda a: float(np.clip(a, 0, 1) ** 2 * (3 - 2 * np.clip(a, 0, 1)))


def _chuan(w):
    w = unicodedata.normalize("NFC", w).lower()
    return "".join(c for c in w if c.isalnum() or c in "*'′+-−=<>≤≥∇∂∫∑√∞₀₁₂₃₄₅₆₇₈₉ₖₜₙ" or unicodedata.combining(c))


def la_chu(m):
    return isinstance(m, (Text, MarkupText, SingleStringMathTex, MathTexPart)) or getattr(m, "la_chu", False)


class BoGhi(SceneFileWriter):
    """Thay bộ ghi của Manim: nhận từng khung hình rồi giao cho Canh xử lý."""

    def __init__(self, settings):
        self.settings, self.output_plan = settings, settings.plan
        self.output_spec, self.video_encoder = settings.plan.output, settings.video_encoder
        self.sections = [Section(DefaultSectionType.NORMAL, None, "canh", False)]
        self.partial_movie_files, self.subcaptions, self.frame_count, self.nhan = [], [], 0, None

    def add_partial_movie_file(self, h): pass
    def is_already_cached(self, h): return False
    def begin_animation(self, *a, **k): pass
    def end_animation(self, *a, **k): pass
    def join_all_encode_jobs(self): pass
    def abort_encode_jobs(self, *a, **k): pass
    def save_image(self, *a, **k): pass
    def finish(self): pass

    def write_frame(self, pixels, *, repeat=1):
        self.nhan(pixels, repeat)


class Canh(Scene):
    """Cảnh có lời đọc. Câu đánh số từ 0. Dùng self.den(i), self.den(i, "cụm từ") để đợi tới lúc lời đọc nói tới đó."""

    def __init__(self, **k):
        e = os.environ
        self.ma, self.lam = e["MA"], e["LAM"]
        m = json.load(open(f"{self.lam}/{self.ma}/moc.json", encoding="utf-8"))
        self.C, self.TT = m["cau"], m["tong"]
        self.B, self.K = [c["dau"] for c in self.C], [c["cuoi"] for c in self.C]
        self.lop = LopPhu(W_PX, H_PX, thong_tin_canh(json.load(open(e["BAI"] + "/bai.json", encoding="utf-8")), self.ma))
        self._n, self._dong, self._loi, self._soi, self._ong, self._phu, self._bang = 0, [], {}, None, None, [], []
        self._hang = sorted([(max(.1, b + .45 * (c - b)), i, False) for i, (b, c) in enumerate(zip(self.B, self.K))] +
                            [(c - .12, i, True) for i, c in enumerate(self.K)])
        super().__init__(renderer=CairoRenderer(file_writer_class=BoGhi), **k)
        self.renderer.file_writer.nhan = self._nhan_khung
        self.camera.background = self.lop.nen.copy()
        self.camera.reset()

    # ===== thời gian =====
    def luc(self, i, cum=None, lan=1):
        """Thời điểm câu i bắt đầu; hoặc lúc đọc tới cụm từ `cum`; hoặc theo tỉ lệ nếu cum là số 0..1."""
        i = i + len(self.C) if i < 0 else i
        if i >= len(self.C):
            self.bao(f"KHÔNG CÓ CÂU {i} (cảnh chỉ có {len(self.C)} câu, đánh số từ 0)", i)
            return self.TT - .5
        c = self.C[i]
        if cum is None:
            return c["dau"]
        if isinstance(cum, (int, float)):
            return c["dau"] + cum * (c["cuoi"] - c["dau"])
        tu, q = [_chuan(w) for w in tu_hien(c["loi"])], [_chuan(w) for w in tu_hien(cum)]
        giu = [j for j in range(len(tu)) if tu[j]]
        tu = [tu[j] for j in giu]
        q = [w for w in q if w]
        for j in range(len(tu) - len(q) + 1):
            if tu[j:j + len(q)] == q:
                lan -= 1
                if lan == 0:
                    return c["tu"][giu[j]]
        self.bao(f"KHÔNG THẤY CỤM «{cum}» trong câu {i}: {c['loi']}", i)
        return (c["dau"] + c["cuoi"]) / 2

    def _moc(self, luc):
        return self.luc(*luc) if isinstance(luc, (tuple, list)) else self.luc(luc)

    def cho(self, t):
        """Đợi tới giây t của cảnh."""
        d = t - self.renderer.time
        if d >= .9 / FPS:
            self.wait(d)
        elif d < -.45:
            self.bao(f"TRỄ {-d:.1f} giây so với lời đọc", None)

    def den(self, i, cum=None, som=.12, lan=1):
        """Đợi tới lúc lời đọc nói tới câu i (hoặc tới cụm từ trong câu i), đón sớm một chút."""
        self.cho(self.luc(i, cum, lan) - som)

    def het(self, i, them=0.):
        """Đợi tới khi đọc xong câu i."""
        self.cho(self.K[i] + them)

    def con(self, i, cum=None, it_nhat=.3):
        """Còn bao nhiêu giây từ bây giờ tới mốc đó (để đặt run_time)."""
        t = self.K[i] if cum == "het" else self.luc(i, cum)
        return max(it_nhat, t - self.renderer.time)

    def bao(self, s, cau):
        khoa = re.sub(r"[0-9,.]+ giây", "", s)
        if khoa not in self._loi:
            t = self.renderer.time if hasattr(self, "renderer") else 0
            self._loi[khoa] = f"  ! {self.ma} {t:5.1f}s" + (f" câu {cau}" if cau is not None else "") + f" | {s}"

    # ===== chạy =====
    def get_moving_mobjects(self, *a):
        """Có vật chuyển động thì vẽ lại tất cả, nếu không nền thẻ (z âm) nằm trong nhóm chuyển động sẽ che các vật đứng yên."""
        return self.get_mobject_family_members() if super().get_moving_mobjects(*a) else []

    def play(self, *a, **k):
        t0 = self.renderer.time
        super().play(*a, **k)
        tinh = len(a) == 1 and isinstance(a[0], Wait) and a[0].is_static_wait
        if not tinh:
            self._dong.append((t0, self.renderer.time))

    def tear_down(self):
        self.cho(self.TT)
        if self._n < round(self.TT * FPS):
            self.wait((round(self.TT * FPS) - self._n + .5) / FPS)
        for i, (b, c) in enumerate(zip(self.B, self.K)):
            if c - b > 3.2 and not any(t1 > b - .5 and t0 < c for t0, t1 in self._dong):
                self.bao(f"CÂU {i} HÌNH ĐỨNG YÊN suốt {c - b:.0f} giây: {self.C[i]['loi'][:60]}", i)
        if self._ong:
            self._ong.stdin.close()
            if self._ong.wait():
                raise RuntimeError("ffmpeg lỗi")
        L = list(self._loi.values())
        open(f"{self.lam}/{self.ma}/loi.txt", "w", encoding="utf-8").write("\n".join(L))
        for q in L:
            print(q, flush=True)

    # ===== ghi khung hình =====
    def _phu_de_luc(self, t):
        """(câu đang hiện phụ đề hoặc '', thời điểm phụ đề đổi tiếp theo)"""
        for i, c in enumerate(self.C):
            b = c["dau"] - .06
            e = min(self.C[i + 1]["dau"] - .06 if i + 1 < len(self.C) else self.TT, c["cuoi"] + 1.0)
            if t < b - 1e-9:
                return "", b
            if t < e - 1e-9:
                return c["loi"], e
        return "", 1e9

    def _ghep(self, px, s, k=1.):
        f = px
        f[self.lop.y_pd:] = self.lop.phu_de(s)
        if k < 1:
            f = (self.lop.nen_tron * (1 - k) + f * k).astype(np.uint8)
        return f

    def _nhan_khung(self, px, rep):
        i, self._n = self._n, self._n + rep
        if XEM:
            return self._xem(px, i, rep)
        if self._ong is None:
            mau = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]
            self._ong = subprocess.Popen([FF, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W_PX}x{H_PX}", "-r", str(FPS), "-i", "-",
                                          "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                                          "-threads", "2", "-g", str(FPS * 2), *mau, "-video_track_timescale", "15360", os.environ["RA"]], stdin=subprocess.PIPE)
        rep = min(rep, round(self.TT * FPS) - i)
        while rep > 0:
            t = i / FPS
            s, doi = self._phu_de_luc(t)
            if t < T_VAO:
                k, m = _em((t + 1 / FPS) / T_VAO), 1
            elif t >= self.TT - T_RA:
                k, m = _em((self.TT - t) / T_RA), 1
            else:
                k, m = 1., min(rep, max(1, math.ceil((min(doi, self.TT - T_RA) - t) * FPS - 1e-6)))
            b = memoryview(np.ascontiguousarray(self._ghep(px if k == 1 else px.copy(), s, k))).cast("B")
            for _ in range(m):
                self._ong.stdin.write(b)
            i, rep = i + m, rep - m

    def _xem(self, px, i, rep):
        t1 = (i + rep) / FPS
        while self._hang and self._hang[0][0] < t1 - 1e-9:
            t, c, chup = self._hang.pop(0)
            self.kiem_de(t, c)
            if chup:
                Image.fromarray(self._ghep(px.copy(), self.C[c]["loi"])).convert("RGB").save(f"{self.lam}/{self.ma}/a_{c:02d}.jpg", quality=90)

    # ===== dò lỗi đè =====
    def _gom(self):
        """Mọi khối chữ đang hiện: [(vật, các nét chữ, được phép đè)], và mọi khối hình (biểu tượng, thẻ, bảng)."""
        chu_, khoi, da = [], [], set()

        def di(m, an):
            if id(m) in da:
                return
            an = an or getattr(m, "cho_de", False)
            if la_chu(m):
                g = [s for s in m.family_members_with_points() if s.get_fill_opacity() > .25 and id(s) not in da and np.ptp(s.points[:, :2], axis=0).max() > .012]      # bỏ dấu cách
                da.update(id(s) for s in m.get_family())
                if g:
                    chu_.append((m, g, an))
                return
            da.add(id(m))
            if (isinstance(m, SVGMobject) or getattr(m, "khoi", False)) and not an and m.family_members_with_points():
                if max(max(s.get_fill_opacity(), s.get_stroke_opacity()) for s in m.family_members_with_points()) > .25:
                    khoi.append(m)
            for s in m.submobjects:
                di(s, an)
        for m in [*self.mobjects, *self.foreground_mobjects]:
            di(m, False)
        return chu_, khoi

    @staticmethod
    def _hop(ds):
        """Hộp bao từng nét: mảng (n, 4) = trái, dưới, phải, trên."""
        return np.array([[*s.points[:, :2].min(0), *s.points[:, :2].max(0)] for s in ds])

    def kiem_de(self, t, c):
        chu_, khoi = self._gom()
        if not chu_ and not khoi and not [m for m in self.mobjects if m.family_members_with_points() or isinstance(m, ImageMobject)]:
            self.bao("MÀN HÌNH TRỐNG", c)
            return
        ten = lambda m: "«" + str(getattr(m, "noi_dung", getattr(m, "tex_string", getattr(m, "text", type(m).__name__))))[:42] + "»"
        H = [self._hop(g) for _, g, _ in chu_]
        for (m, g, an), h in zip(chu_, H):
            if h[:, 1].min() < -3.04: self.bao(f"CHỮ LẤN XUỐNG PHỤ ĐỀ {ten(m)}", c)
            if h[:, 3].max() > 3.07: self.bao(f"CHỮ LẤN LÊN TIÊU ĐỀ {ten(m)}", c)
            if h[:, 0].min() < -7.02 or h[:, 2].max() > 7.02: self.bao(f"CHỮ RA NGOÀI KHUNG {ten(m)}", c)
            co = getattr(m, "co_chu", None)
            if co and getattr(m, "initial_height", 0) and not an:
                thuc = m.font_size * (PG if isinstance(m, Text) else PT)
                if thuc < 24.5: self.bao(f"CHỮ QUÁ NHỎ ({thuc:.0f} px) {ten(m)}", c)
        for a in range(len(chu_)):
            for b in range(a + 1, len(chu_)):
                if chu_[a][2] or chu_[b][2]:
                    continue
                A, B = H[a], H[b]
                if A[:, 0].min() > B[:, 2].max() or B[:, 0].min() > A[:, 2].max() or A[:, 1].min() > B[:, 3].max() or B[:, 1].min() > A[:, 3].max():
                    continue
                w = np.minimum(A[:, None, 2], B[None, :, 2]) - np.maximum(A[:, None, 0], B[None, :, 0])
                h = np.minimum(A[:, None, 3], B[None, :, 3]) - np.maximum(A[:, None, 1], B[None, :, 1])
                s = np.clip(w, 0, None) * np.clip(h, 0, None)
                dt = lambda X: np.maximum((X[:, 2] - X[:, 0]) * (X[:, 3] - X[:, 1]), 1e-4)
                if (s / np.minimum(dt(A)[:, None], dt(B)[None])).max() > .15:
                    self.bao(f"CHỮ ĐÈ CHỮ {ten(chu_[a][0])} >< {ten(chu_[b][0])}", c)
        # nền dưới chữ phải phẳng: vẽ lại khung hình không có chữ rồi xem dưới từng chữ có đường nét nào không
        if chu_:
            if getattr(self, "_cam2", None) is None:
                self._cam2 = Camera(pixel_width=960, pixel_height=540)
                self._nen2 = np.zeros_like(self._cam2.pixel_array); self._nen2[...] = (*[int(GIAY[i:i + 2], 16) for i in (1, 3, 5)], 255)
            cam = self._cam2
            cam.background = self._nen2
            cam.reset()
            bo = [m for m, _, _ in chu_] + ([self._soi] if self._soi else [])
            cam.capture_mobjects([*self.mobjects, *self.foreground_mobjects], excluded_mobjects=bo)
            X = cam.pixel_array[..., :3].astype(float) @ np.array([.3, .59, .11])
            for (m, g, an), h in zip(chu_, H):
                if an:
                    continue
                n, mo_nhat = 0, 0
                nho = getattr(m, "co_chu", 30) < 44
                for (x0, y0, x1, y1), net in zip(h, g):
                    a0, a1 = int((x0 + 7.1111) * 67.5), int(np.ceil((x1 + 7.1111) * 67.5)) + 1
                    b0, b1 = int((4 - y1) * 67.5), int(np.ceil((4 - y0) * 67.5)) + 1
                    o = X[max(b0, 0):max(b1, 0), max(a0, 0):max(a1, 0)]
                    if o.size > 3 and np.percentile(o, 97) - np.percentile(o, 3) > 24:
                        n += 1
                    elif o.size > 3 and net.get_fill_opacity() > .75:
                        nen = np.median(cam.pixel_array[max(b0, 0):max(b1, 0), max(a0, 0):max(a1, 0), :3].reshape(-1, 3), axis=0)
                        mo_nhat += tuong_phan(tuple(net.get_fill_color().to_rgb() * 255), tuple(nen)) < (4.4 if nho else 3.)
                if mo_nhat >= max(1, .12 * len(h)):
                    self.bao(f"CHỮ KHÔNG ĐỦ TƯƠNG PHẢN với nền ({mo_nhat}/{len(h)} nét) {ten(m)}", c)
                if n >= max(1, .06 * len(h)):
                    self.bao(f"HÌNH ĐÈ CHỮ ({n}/{len(h)} nét chữ có đường nét chạy qua) {ten(m)}", c)
        hop = [(m, self._hop(m.family_members_with_points())) for m in khoi]
        hop = [(m, np.array([h[:, 0].min(), h[:, 1].min(), h[:, 2].max(), h[:, 3].max()])) for m, h in hop]
        for a in range(len(hop)):
            for b in range(a + 1, len(hop)):
                (m, p), (n, q) = hop[a], hop[b]
                if n in m.get_family() or m in n.get_family():
                    continue
                w, h = min(p[2], q[2]) - max(p[0], q[0]), min(p[3], q[3]) - max(p[1], q[1])
                nho = min((p[2] - p[0]) * (p[3] - p[1]), (q[2] - q[0]) * (q[3] - q[1]))
                if w > 0 and h > 0 and .06 < w * h / max(nho, 1e-6) < .97:
                    self.bao(f"HAI KHỐI HÌNH ĐÈ NHAU {getattr(m, 'ten', type(m).__name__)} >< {getattr(n, 'ten', type(n).__name__)}", c)
