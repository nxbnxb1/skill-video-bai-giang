"""ve.py: lệnh vẽ viết ngay trong kichban.py, cạnh câu nói. Đây chỉ là dữ liệu, không cần Manim.
    c("Số gia là chi phí của đường mới trừ đi chi phí của đường cũ.", .9, ve=[CT("f", r"\\Delta J", "=", r"J(x+\\delta x)", "-", "J(x)"), "đường mới", SOI("f.2"), "đường cũ", SOI("f.4")])
Chuỗi trong ve là mốc: lệnh đứng sau chạy khi lời đọc tới đúng cụm từ đó. Lệnh đứng trước mọi mốc chạy ngay đầu câu. Xem references/lenh-ve.md mục 3."""
MAU = "MUC XANH CAM TIM HONG NGOC LA DO VANG XAM VET".split()


def _l(ten):
    return lambda *a, **k: (ten, a, k)


# --- trên bảng ---
CT = _l("ct")            # CT(mã, *phần LaTeX, co=54, khung=False, giua=False, thut=.3)            công thức, chia phần để tô sáng, gắn nhãn
CHU = _l("chu")          # CHU("câu chữ, được có $...$ và \\textbf{}", ma=None, dau=None, co=38, mau=None)   dau: "1", "•", "✓", "✗"
THE = _l("the")          # THE("nhac"|"chot"|"nham"|"vidu"|"ynghia"|"hoi"|"slide", "nội dung", tieu=None, ma=None)
SOI = _l("soi")          # SOI("f.2", "f.4")  tô sáng; SOI() để tắt; sang câu mới tự tắt
NHAN = _l("nhan")        # NHAN("f.2", "chi phí của đường mới", mau="VANG", tren=False)
GACH = _l("gach")        # GACH("f.3", "bằng 0")
BANG = _l("bang")        # BANG(mã, [tiêu đề cột], [[hàng], ...], hien=0)   hien: số hàng hiện ngay; ô là "b.hàng.cột"
HANG = _l("hang")        # HANG(mã, i, ...)  hiện hàng thứ i (từ 0)
TRANG = _l("trang")      # TRANG("f")  sang trang mới, giữ lại dòng mã f
XOA = _l("xoa")          # XOA("f", ...)  xóa vật theo mã
# --- ở ô hình ---
TRUC = _l("truc")        # TRUC(mã, x=(0, 1), y=(0, 1), ten_x="$t$", ten_y="$x$", vach_x=[..], so_x=[..], goc=False, o=(0, 2))   o: ô thứ mấy trong mấy ô xếp dọc
HAM = _l("ham")          # HAM(trục, lambda t: t**2, nhan="$t^2$", mau="XANH", ma=None, x=(0, 1), dut=False)
DL = _l("dl")            # DL(trục, xs, ys, nhan=None, mau="XANH", cham=False, ma=None)   đường (hoặc các chấm) qua dữ liệu
DIEM = _l("diem")        # DIEM(trục, x, y, nhan=None, mau="DO", ma=None, giong=False)
TO = _l("to")            # TO(trục, f1, f2=None, x=None, mau="VET", mo=.45, ma=None)   tô vùng giữa hai đường
SODO = _l("sodo")        # SODO(mã, {"a": ("chữ", cột, hàng, "XANH"), ...}, [("a", "b", "nhãn", "dut"|"duoi"|"tren")], hien=None)
THEM = _l("them")        # THEM(mã sơ đồ, "nút", ...)  hiện thêm nút và các mũi tên nối với nút đã hiện
SANG = _l("sang")        # SANG(mã sơ đồ, "nút", ...)  làm sáng vài nút; SANG(mã) để tắt
ICON = _l("icon")        # ICON("robot", "chữ dưới biểu tượng", ma=None, cao=2)
HINH = _l("hinh")        # HINH("tên_hàm", ma=None, giu=False, **tham số)   gọi hàm tự viết trong hinh.py của bài: def ten_ham(s, o, **k)
XOAHINH = _l("xoahinh")  # XOAHINH()  dọn ô hình
