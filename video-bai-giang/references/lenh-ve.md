# Viết kịch bản và lệnh vẽ

Đọc tệp này khi bắt tay viết `kichban.py`, `bai.json`, `hinh.py`. Cách soạn lời nằm ở `soan-loi.md`.

Mục lục: 1. kichban.py · 2. bai.json · 3. Lệnh vẽ trong lời (`ve=[...]`) · 3b. Cảnh viết tay · 4. Quy tắc hình · 5. Báo cáo của máy dò

Một bài là thư mục `<dự án>/bNN/` gồm `kichban.py` (lời giảng kèm lệnh vẽ), `bai.json` (tên bài, các phần, tiêu đề từng cảnh), `hinh.py` (hình riêng của bài) và, khi thật cần, `sNN.py` (cảnh viết tay).

## 1. kichban.py

```python
from doc_kh import TU_RIENG, c
from doc import DOC, CHU
TU_RIENG.update({"ΔT": "độ tăng nhiệt độ"})     # chỉ khi một ký hiệu cần cách đọc riêng trong bài này
K = {
"s01": [
    c("Phụ đề hiện trên màn hình, viết ký hiệu thật: v = s/t.", .8),
    c("Câu khó đọc tự động thì ghi lời đọc riêng: đi từ (0, 0) tới (1, 1).", .7, doc="Câu khó đọc tự động thì ghi lời đọc riêng: đi từ gốc tọa độ tới điểm một một."),
]}
```

- Máy tự đổi ký hiệu thành tiếng: `x₁ = −1` → "ích một bằng trừ một"; `ẋ` → "ích chấm"; `x*` → "ích sao"; `J(x)` → "gi của ích"; `δx` → "đen-ta ích"; `0,5` → "không phẩy năm"; `t_f`, `x_{k+1}`, `e^{−t}` hiện thành chỉ số dưới, trên. Số thập phân viết dấu phẩy. Dấu trừ dùng `−` (không dùng gạch nối).
- Chỉ dùng ký hiệu ngắn trong phụ đề. Công thức dài thì **nói bằng lời**, còn công thức nằm trên bảng. Người nghe không theo nổi một chuỗi ký hiệu đọc liền: "quãng đường lúc sau trừ quãng đường lúc đầu" tốt hơn đọc s(t + Δt) − s(t).
- Đơn vị viết thành chữ: "5 mét", "2 giây", "30 nghìn đồng"; đừng viết "5m", "30k", "30.000đ". Bảng có sẵn ở `scripts/chung/doc.py` thiên về toán, điều khiển, học máy; môn khác thì tự thêm, và ghi đè khi một viết tắt mang nghĩa khác (MC, PD, GP...). Tên mới thì ghi vào `cach_doc` trong `cau-hinh.json` (dùng cho cả khóa), hoặc `from doc import DOC` rồi `DOC["Tên"] = ("phiên âm", "Tên")` ở đầu `kichban.py` (chỉ bài đó). Nhiều cách viết thì máy đọc thử hết và giữ bản nghe rõ nhất.
- Tránh "x₀ không..." vì nghe thành phủ định; viết "vị trí lúc đầu".
- Mỗi câu ≤ 150 ký tự. Nghỉ sau câu: thường .6–.8; công thức, định nghĩa mới .9–1.2; câu hỏi cho người xem tự nghĩ 1.8; câu cuối cảnh 1.0–1.2.
- Kiểm: `python <skill>/scripts/chung/kiem.py <dự án>/bNN` (báo câu dài, trang tài liệu bị sót, cảnh thiếu, mốc sai chữ, tổng thời lượng).

## 2. bai.json

Khuôn có sẵn ở `assets/bai-mau/bai.json`. `ten`: tên tệp video, theo nội dung (`bode-nyquist` thành `video/bode-nyquist.mp4`). `phan`: 4–7 phần (video dưới 5 phút: 2–3 phần), mỗi phần liệt kê cảnh. Mỗi cảnh 4–11 câu. `canh`: đúng thứ tự chiếu, mỗi cảnh có `tieu` (tiếng Việt, ngắn), `goc` (tiêu đề nguyên gốc trong tài liệu, để trống nếu không có), `tr` (trang, dạng "9" hoặc "9–10"; để trống nếu không bám theo trang), `nhan` (nhãn góc hình tự đặt, không bắt buộc), `loai`: `goc` hoặc `bosung`. Bài không có tài liệu gốc thì mạch chính vẫn là `goc`, `tr` để trống và tự đặt `nhan` ("MỞ BÀI", "LẬP LUẬN"...); chỉ ví dụ thêm và phần tự kiểm tra là `bosung`. **Mọi trang có nội dung phải thuộc ít nhất một cảnh `goc`.** Cảnh `bosung` đứng sau cảnh gốc mà nó bổ sung, và nền tự đổi màu kem. `so_trang`: số trang tài liệu gốc, đặt 0 nếu bài không giảng theo trang (khi đó bộ kiểm bỏ qua phần sót trang). `mau_ky_hieu`: màu ký hiệu riêng của bài.

## 3. Vẽ hình ngay trong lời: `ve=[...]`

Phần lớn các cảnh **không cần tệp hình riêng**. Người viết lời ghi luôn lệnh vẽ cạnh câu nói; bộ dựng (`chung/canh_bang.py`) lo xếp dòng, cuốn bảng khi đầy, tìm chỗ trống cho nhãn, tô màu ký hiệu, canh thời gian.

```python
from doc_kh import TU_RIENG, c
from ve import *
import numpy as np
BO_CUC = {"s07": "rong", "s12": "tren"}     # không ghi thì tự chọn: có hình -> bảng trái 53% + hình phải 47%; không hình -> bảng cả trang
S = lambda t: 5 * t ** 2                    # quãng đường rơi tự do (g = 10), dùng chung cho mọi cảnh
K = {"s04": [
    c("Một hòn đá rơi càng lúc càng nhanh, vậy vận tốc trung bình của nó tính thế nào?", .7, ve=[
        THE("hoi", "Vận tốc trung bình trong một đoạn thời gian?"),
        TRUC("a", (0, 2), (0, 20), ten_x="$t$ (giây)", ten_y="$s$ (mét)", vach_x=[0, 1, 2], vach_y=[0, 10, 20])]),
    c("Đường cong này là quãng đường hòn đá đã rơi được theo thời gian.", .8, ve=[
        "Đường cong", HAM("a", S, "$s(t)$", "XANH", ma="s")]),
    c("Ta lấy quãng đường tăng thêm rồi chia cho thời gian đã trôi qua.", 1., ve=[
        CT("v", r"\bar v", "=", r"\frac{\Delta s}{\Delta t}"),
        "quãng đường", DL("a", [1, 2], [S(1), S(2)], None, "VANG"),
        "chia cho", NHAN("v.2", "tăng thêm chia thời gian")]),
]}
```

**Mốc.** Chuỗi trong `ve` là cụm từ **có nguyên văn trong câu**; các lệnh đứng sau nó chạy khi lời đọc tới đó. Lệnh đứng trước mọi mốc chạy ngay đầu câu. Các mốc phải xếp theo đúng thứ tự lời đọc; cụm lặp lại trong câu thì máy lấy lần đầu. Câu đầu tiên của cảnh phải có lệnh vẽ ngay, và nên mở luôn hình ở ô phải để không có nửa màn hình trống.

**Mã.** `CT`, `BANG`, `TRUC`, `SODO` có mã ở vị trí đầu. `CHU`, `THE`, `HAM`, `DL`, `DIEM`, `TO`, `ICON`, `HINH` thì đặt mã bằng `ma="..."`, chỉ cần khi sau đó muốn `SOI` hay `XOA`. Nhãn của nét mã `d` có mã `d_nhan`; `XOA("d")` xóa cả hai. Không cần nhãn thì truyền `None`. Chuỗi có `\\` luôn viết `r"..."`.

**Trên bảng** (mã đặt tùy ý, ngắn; `"f.2"` là phần thứ 2 của công thức f, đếm từ 0)

| Lệnh | Ghi chú |
|---|---|
| `CT("f", r"\bar v", "=", r"...", co=54, khung=False, giua=False)` | Công thức, chia phần theo chỗ sẽ tô sáng hoặc gắn nhãn. `khung=True` cho kết quả chính. Chữ Việt trong `\text{...}`. Ngoặc to dùng `\big \Big`, không dùng `\left \right` vắt qua hai phần. |
| `CHU(r"câu ngắn có $công thức$ và \textbf{đậm}", dau="1")` | Một ý trên bảng, dưới 70 ký tự. `dau`: `"1"`, `"•"`, `"✓"`, `"✗"`. |
| `THE("nhac" \| "chot" \| "nham" \| "vidu" \| "ynghia" \| "hoi" \| "slide", "nội dung", tieu=None)` | Thẻ nhắc lại, chốt lại, dễ nhầm, ví dụ, ý nghĩa, câu hỏi, lỗi in. |
| `SOI("f.2", "g.0")` | Tô sáng thứ đang nói tới; tự tắt khi sang câu khác. |
| `NHAN("f.2", "quãng đường tăng thêm", "XANH", tren=False)` | Ngoặc nhọn và lời giải thích dưới 40 ký tự. |
| `GACH("f.3", "bằng 0")` | Gạch bỏ số hạng triệt tiêu. |
| `BANG("b", ["cột 1", "cột 2"], [["0,1", "0,2"], [...]], hien=0)`, `HANG("b", 0)` | Bảng số; hiện dần từng hàng đúng lúc nói. Ô là `"b.0.1"` (hàng, cột). `o="hinh"` để đặt ở ô hình. |
| `TRANG("f")` | Sang trang mới, giữ lại dòng f. Đầy bảng thì tự cuốn, nhưng chuyển ý thì nên tự sang trang. |
| `XOA("f")` | Xóa vật. |

**Ở ô hình** (hình mới tự thay hình cũ)

| Lệnh | Ghi chú |
|---|---|
| `TRUC("a", (x0, x1), (y0, y1), ten_x="$t$", ten_y="$v(t)$", vach_x=[...], so_x=["$t_1$", ...], vach_y=[...], so_y=[...], goc=False, o=(0, 2))` | Hệ trục. Đại lượng có số âm thì `goc=True`. `o=(0, 2)`, `o=(1, 2)`: hai đồ thị xếp dọc. |
| `HAM("a", lambda t: ..., "$v(t)$", "XANH", x=(0, 1), dut=False)` | Đường cong; nhãn tự tìm chỗ trống. |
| `DL("a", xs, ys, "nhãn", "CAM", cham=False)` | Đường hoặc các chấm từ dữ liệu numpy tính sẵn ở đầu tệp (mô phỏng, số đo, lời giải số...). |
| `DIEM("a", x, y, "nhãn", "DO", giong=True)`, `TO("a", f1, f2, (x0, x1), "VET")` | Chấm (có đường gióng), tô vùng. |
| `SODO("s", {"a": ("Người mua", 0, 0, "CAM"), "b": ("Cửa hàng", 1, 0, "NGOC")}, [("a", "b", "tiền"), ("b", "a", "hàng", "duoi")], hien=["a"])` | Sơ đồ khối trên lưới (chữ, cột, hàng, màu). Mũi tên: `"duoi"`, `"tren"` đi vòng; `"dut"` nét đứt. `THEM("s", "b")` hiện thêm nút, `SANG("s", "a")` làm sáng. |
| `ICON("nha", "chữ dưới")` | Biểu tượng lớn, tên trong danh sách bên dưới. |
| `XOAHINH()` | Dọn trống ô hình. |
| `HINH("ten_ham", giu=False, **ts)` | Hình riêng của bài: hàm `def ten_ham(s, o, **ts)` trong `hinh.py`. `s` là cảnh (mọi hàm ở mục 3b), `o` là ô hình; `s.cau` là số câu, `s.con(s.cau, "het", it_nhat=2.)` là số giây còn lại. `giu=True` để vẽ thêm lên hình đang có. |

**Bố cục** `BO_CUC`: `"chia"` (53/47), `"rong"` (hình 60%), `"hep"` (hình 36%), `"tren"` (bảng trên, hình dưới), `"duoi"` (hình trên, bảng dưới), `"bang"` (chỉ bảng), `"hinh"` (cả trang là hình).

**Biểu tượng có sẵn** (`ICON`, và `icon("tên", cao)` trong `hinh.py`): xe, xe_do, ten_lua, robot, nha, ve_tinh, tau, co_dich, bia, cho, la_ban, may_bay, truc_thang, bong_ro, rubik, nao, nguoi, thay, hoc_tro, tien, dong_ho, canh_bao, dung, sai, bong_den, ghim, sach, kinh_lup, xuc_xac, nui, cay, gio, lua, tuyet, hop, xe_tai, xe_dap, thuyen, pin, bieu_do, banh_rang, mat_troi, trai_dat, trang, khoi_dong, cua, ghe, tay, mat, dien_thoai, may_tinh, tau_vu_tru, dau_hoi, vuot, ca_phe, ma_tran, thuoc, khoa, buoc_chan, cau_thu, tau_hoa, duong_ray.

**`hinh.py`: các hình đinh của bài** (bài 25 phút: 6–10 hình; video 2 phút: 1–3 hình). Mỗi hàm 10–40 dòng, số liệu tính thật. Ô hình `o` có `x0, x1, y0, y1, rong, cao, tam`; vẽ gọn trong đó. Vật vẽ xong tự được dọn khi hình khác thay vào.

```python
from vat_the import *
from kichban import S                          # dùng chung số liệu với lời giảng (chiều ngược lại thì không được: máy người dùng không có Manim)


def bong_roi(s, o):
    """Quả bóng rơi đúng theo S(t), để lại vệt."""
    k = ValueTracker(0.); y = lambda: o.y1 - .5 - S(k.get_value()) / S(2) * (o.cao - 1.)
    b = Circle(.22, color=CAM, fill_color=pha(CAM, .5), fill_opacity=1).add_updater(lambda m: m.move_to([o.tam[0], y(), 0]))
    s.play(FadeIn(b), run_time=.3); s.play(k.animate.set_value(2.), run_time=s.con(s.cau, "het", it_nhat=2.), rate_func=linear)


def doan_tang(s, o, ma="a"):
    """Vẽ thêm lên hệ trục đang có: gọi HINH("doan_tang", giu=True, ma="d"). Trục lấy bằng s.vat[mã]; trả về vật đã vẽ thì sau đó XOA("d") được."""
    ax = s.vat[ma]; v = VGroup(Line(ax.p(2, S(1)), ax.p(2, S(2)), color=DO, stroke_width=7)); s.play(Create(v), run_time=.6); return v
```

Ví dụ chạy được: `assets/bai-mau/kichban.py`, `assets/bai-mau/hinh.py`. Soát ngay ở máy, không cần dựng: `kiem.py` báo mốc sai chữ, mã chưa có, ngoặc LaTeX thiếu, câu không có gì chuyển động.

## 3b. Cảnh viết tay (chỉ khi `ve` và `HINH` không đủ)

Tệp `sNN.py` với `class S(Canh)`; có tệp này thì lệnh `ve` của cảnh bị bỏ qua.

```python
from giang import *

class S(Canh):
    def construct(self):
        t, p = TOAN.ngang(.55, .45, ho=.5)         # chia hai cột: bảng viết bên trái, hình bên phải
        bv = self.bang(t, gian=.36)
        self.den(0)                                 # đợi câu 0 (câu đánh số từ 0)
        f = ct(r"\bar v", "=", r"\frac{\Delta s}{\Delta t}", co=58)       # công thức chia phần: f[0], f[2]...
        bv.viet(f, luc=(1, "chia cho"))             # viết khi lời đọc tới cụm "chia cho" trong câu 1
        self.soi(f[2], luc=(1, "thời gian"))        # tô sáng phần đang nói tới; lần soi sau tự tắt lần trước; self.soi() để tắt
        self.nhan(f[0], "vận tốc trung bình", luc=2, mau=XANH)           # ngoặc nhọn + lời giải thích
```

**Thời gian.** `self.den(i)`, `self.den(i, "cụm từ")` (cụm phải có nguyên văn trong phụ đề câu i), `self.den(i, .5)` (giữa câu), `self.het(i)`, `self.con(i, "het")` (số giây còn lại, dùng làm run_time). Tham số `luc=` của mọi hàm nhận cùng kiểu: `2` hoặc `(2, "cụm từ")`. Viết hoạt hình theo đúng thứ tự thời gian; nếu hoạt hình dài hơn lời, báo cáo sẽ ghi TRỄ.

**Chữ.** `chu("...", co=38, mau=MUC, dam=False, rong=t.rong)`: lẫn được `$công thức$`, `\textbf{đậm}`, màu `\mVang{..} \mXanh{..} \mCam{..} \mTim{..} \mHong{..} \mNgoc{..} \mLa{..} \mDo{..} \mXam{..}`. `ct(*phần, co=54)`: công thức LaTeX, chữ Việt bên trong dùng `\text{...}`. Cỡ tính bằng px ở 1080p: chữ thường 36–40, công thức 46–62, nhãn 30–34, nhỏ nhất 26.

**Bảng viết.** `bv.viet(vật, luc, thut=.3, can="giua", kem=[...])` viết và tự xuống dòng; `bv.dat(vật)` chỉ giữ chỗ rồi tự `self.play(...)`; `bv.cach(.3)`; `bv.trang_moi(giu=[f])` xóa bảng, giữ lại vài dòng. Bảng hết chỗ thì báo cáo ghi rõ.

**Khối dựng sẵn.** `khung(f)` khung quanh công thức chính (đặt `self.play(FadeIn(khung(f)), Write(f))`). `the("nhac" | "chot" | "nham" | "vidu" | "ynghia" | "hoi" | "bosung" | "slide", nội dung, rong, co, tieu, mau)`: thẻ NHẮC LẠI, CHỐT LẠI, DỄ NHẦM, VÍ DỤ, Ý NGHĨA... `bang_so(cột, hàng, co, rong, cao_dong)`: `.dau`, `.dong[i]`, `.o[i][j]`. `hop("chữ", rong, cao, mau)` và `noi(a, b, tu=RIGHT, toi=LEFT, gay="ngang"|"doc"|"goc", dut=True)`: sơ đồ khối. `mui_ten(p, q, ...)`. `icon("xe", cao)`. `So(giá trị, le=2, co, mau).theo(lambda: ...)`: con số chạy. `self.hien(a, b, luc=...)`, `self.xoa(a, b)` hoặc `self.xoa()`, `self.gach(f[2], nhan="bằng 0")`.

**Đồ thị.** `ax = Truc((x0, x1), (y0, y1), rong, cao, ten_x="$t$", ten_y="$x(t)$", vach_x=[...], so_x=["$t_0$", "$t_f$"], goc=True nếu muốn trục cắt nhau ở 0)`; `ax.ham(f, x0, x1, mau, day, dut)`; `ax.duong(xs, ys)`; `ax.to(f1, f2, x0, x1, mau, mo)` tô vùng; `ax.cham(x, y)`; `ax.nhan((x, y), "chữ", UP, mau, xa=.15)`; `ax.p(x, y)` đổi tọa độ. Đặt vào ô: `p.dat(ax)`.

**Kho vật thể chi tiết** (`from vat_the import *`, đã gồm cả `giang`). Người học thích hình chi tiết: đừng vẽ hộp chữ nhật thay cho cái xe. Kho này thiên về cơ học, robot và toán; môn khác thì tự ghép từ hình cơ bản của Manim (`Circle`, `Polygon`, `RoundedRectangle`...) và `icon(...)` như bài mẫu.
- Vật có `.dat(điểm, góc)` gọi được trong updater: `OTo(dai, mau)` xe nhìn ngang (`.toi(p, góc)` tự lăn bánh), `XeTren` xe nhìn từ trên (`.lai(góc)`), `MayBay` nhìn từ trên, `Drone`, `TenLua(cao, mau, chan=True)` (`.phut(lửa 0..1, lệch)`), `Robot(cao, mau, "vui"|"binh"|"buon")` (`.cam_xuc(...)`), `CanhTay(l1, l2)` (`.khop(q1, q2)`, `.dau`), `ConLac(ray, can)` (`.trang_thai(x, theta)`).
- Cảnh vật: `mat_dat(f hoặc số, x0, x1, co=True)`, `gio(vùng)`, `bong(r, mau)`, `lo_xo(a, b)`, `giam_chan(a, b)`, `den_giao_thong("do")`, `vet_chay(lambda: xe.get_center(), mau)` để lại vệt đường đi.
- Toán: `LuoiO(hàng, cột, cỡ ô)` (`.to(i, j, màu)`, `.chu(i, j, "0,9", mau=sam(LA))`, `.tuong(i, j)`, `.mui(i, j, "phai")`, `.p(i, j)`), `Mang([3, 5, 5, 2])` mạng nơ-ron (`self.play(m.chay())`), `Cot([..], ten=[..], toi_da=1)` biểu đồ cột (`.dat(i, v)`), `chuong(ax, mu, sg, mau)` quả chuông, `nhiet(ax, f)` bản đồ nhiệt (f nhận mảng numpy), `duong_muc(ax, f, [mức])`, `MatCong(f, (-2, 2), (-2, 2), rong, cao_z)` mặt cong nổi (`.p(x, y)`, `.duong(xs, ys)`), `DongTG(["$t_0$", ...], rong)` dòng thời gian (`.p(i)`).
- Tham số đầy đủ của từng vật: đọc phần chú thích trong `scripts/chung/vat_the.py`.

**Chuyển động.** `k = ValueTracker(0)`, `always_redraw(lambda: ax.ham(...))`, `self.play(k.animate.set_value(1), run_time=2)`. Không tạo `chu`, `ct` bên trong `always_redraw` (biên dịch lại mỗi khung hình); số chạy dùng `So`. Mô phỏng thì tính sẵn quỹ đạo bằng numpy/scipy trước khi vẽ.

**Màu.** MUC (chữ thường), XANH, CAM, TIM, HONG, NGOC (năm màu để gán cho đại lượng), LA = đúng, tốt; DO = sai, cấm; VANG = đang nhấn mạnh; XAM = phụ; VET = vệt bút dạ, chỉ để tô nền. Gán ký hiệu cho màu một lần trong `mau_ky_hieu` của `cau-hinh.json` (cả khóa) hoặc `bai.json` (một bài), ví dụ `{"v": "XANH", "F": "CAM", "\\lambda": "TIM"}`; ký hiệu trong công thức sẽ tự tô màu. Đổi cho một cảnh viết tay bằng `dat_mau(Q=None, theta=CAM)`. Mọi màu đều đạt tương phản từ 4,5:1 trên nền giấy; đừng tự thêm màu nhạt.

**Bố cục.** `TOAN` là cả tờ giấy; `TOAN.ngang(a, b)`, `TOAN.doc(a, b)` chia ô; `ô.dat(vật, "tren trai")`. Nhóm nhiều vật bằng `VGroup(...).arrange(DOWN, buff=.3)` rồi `ô.dat(nhóm)`; đừng gõ tọa độ tuyệt đối nếu tránh được.

**Bản đồ khóa học** (cho loạt nhiều bài): khai báo `ban_do` trong `cau-hinh.json`, rồi `from ban_do_khoa import *` trong `hinh.py`; khuôn dữ liệu ghi ở đầu `scripts/chung/ban_do_khoa.py`.

## 4. Quy tắc hình

1. Cảnh bắt đầu là có hình ngay trong giây đầu; không để nửa màn hình trống lâu nếu có thể đặt hình minh họa ở đó.
2. Câu nào cũng phải có một thay đổi trên màn hình: viết thêm, tô sáng, chuyển động.
3. Nhãn không nằm trên đường nét. Đặt nhãn ở phía trống, cách ít nhất .12.
4. Tối đa khoảng 7 dòng một trang; nhiều hơn thì `bv.trang_moi`.
5. Mỗi cảnh chỉ một ý hình chính, vẽ cho to, nét dày (`day=6–8`), ít vạch chia.
6. Hình của tài liệu gốc thì vẽ lại cùng ý và cùng số liệu. Được phép dùng nguyên hình thì để ảnh PNG trong `bNN/anh/`, mở bằng `ImageMobject`, ghi nguồn dưới hình; chữ trong ảnh nhỏ thì cắt phóng to từng phần. Tổng dung lượng ảnh nên dưới 500 KB: ảnh gửi kèm trong notebook, mà Kaggle từ chối notebook quá khoảng 1 MB (giảm còn 24–64 màu là gọn hẳn).
7. Mỗi bài dài có ít nhất 5 cảnh hình lớn, chi tiết, có vật thật chuyển động hoặc mô phỏng, để người mới "thấy" được khái niệm chứ không chỉ đọc công thức và trục số.
8. Vật chuyển động và đồ thị phải lấy từ tính toán thật (numpy/scipy), không vẽ áng chừng. Đồ thị sai là dạy sai.

## 5. Báo cáo của máy dò (khi chạy `xem.py`)

| Báo cáo | Thường do | Cách sửa |
|---|---|---|
| CHỮ ĐÈ CHỮ, HÌNH ĐÈ CHỮ, HAI KHỐI HÌNH ĐÈ NHAU | nhãn đặt sát nét, hình cũ còn sót khi vẽ hình mới | dời nhãn ra chỗ trống có đường dẫn mảnh; bỏ `giu=True` hoặc tự xóa vật cũ |
| BẢNG HẾT CHỖ, CHỮ QUÁ NHỎ | dồn quá nhiều dòng vào một trang | thêm `TRANG(...)`, chia đôi cảnh |
| MÀN HÌNH TRỐNG, HÌNH ĐỨNG YÊN | câu không có lệnh vẽ | thêm một thay đổi đúng ý câu đó, tối thiểu là `SOI` |
| TRỄ | hoạt hình dài hơn lời | giảm `run_time`, dùng `s.con(s.cau, "het")` |
| KHÔNG THẤY CỤM | mốc không có nguyên văn trong câu | chép lại đúng cụm từ |

Máy chỉ thấy lỗi hình học, không thấy hình xấu, sai ý hay khó hiểu, và có lúc báo nhầm khi vật đang chuyển động. Vì vậy vẫn phải mở ảnh ra xem.

Lỗi hay gặp khi viết hình:
- Mã trục trùng mã công thức (cùng đặt `"a"`): cảnh hỏng, bộ kiểm có báo. Mỗi mã chỉ dùng cho một vật trong một cảnh.
- Hình vẽ lại nhiều lần bằng `giu=True`: phải tự dọn nét tạm của lần trước, và giữ lại những thứ cần giữ.
- Bất kỳ hàm vẽ nào tính trước giá trị vô hạn hoặc NaN: lọc dữ liệu trước khi đưa vào `DL`.
- Chỉ số dưới viết liền `t_f` được hiểu là "cuối" nên không tô màu theo ký hiệu `f`; muốn tô thì viết `t_{f}`.
