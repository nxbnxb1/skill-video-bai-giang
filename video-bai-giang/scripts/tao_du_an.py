"""Tạo dự án mới kèm bài mẫu:   python tao_du_an.py <thư mục> --khoa "Tên khóa" [--kaggle <tên người dùng>] [--tien-to vbg]
Thêm một bài trống vào dự án:   python tao_du_an.py <thư mục> --bai 2 "Tiêu đề bài" [--trang 30] [--ten ten-tep | --danh-so]
  Tệp video đặt tên theo nội dung: lấy từ tiêu đề, hoặc --ten cho gọn (bode-nyquist). --danh-so: đặt bai01, bai02... khi các bài thuộc một khóa có thứ tự."""
import argparse, glob, json, os, re, shutil, sys, unicodedata
G = os.path.dirname(os.path.abspath(__file__)); MAU = os.path.join(os.path.dirname(G), "assets", "bai-mau")
p = argparse.ArgumentParser(); p.add_argument("thu_muc"); p.add_argument("--khoa", default="Bài giảng"); p.add_argument("--kaggle", default=""); p.add_argument("--tien-to", default="vbg")
p.add_argument("--bai", nargs=2, metavar=("SỐ", "TIÊU ĐỀ")); p.add_argument("--trang", type=int, default=0, help="số trang tài liệu gốc, 0 nếu không bám theo trang")
p.add_argument("--ten", default="", help="tên tệp video"); p.add_argument("--danh-so", action="store_true", help="đặt tên bai01, bai02...")
a = p.parse_args(); D = os.path.abspath(a.thu_muc); f = D + "/cau-hinh.json"


def ten_tep(s):
    """«Đồ thị Bode và tiêu chuẩn Nyquist» -> do-thi-bode-va-tieu-chuan-nyquist"""
    s = unicodedata.normalize("NFD", s.lower().replace("đ", "d")); s = re.sub(r"[^a-z0-9]+", "-", "".join(c for c in s if not unicodedata.combining(c))).strip("-")
    return s if len(s) <= 60 else s[:61].rsplit("-", 1)[0]


if not re.fullmatch(r"[a-z0-9-]{2,20}", a.tien_to): sys.exit("tiền tố chỉ gồm chữ thường không dấu, số, gạch nối")
if not a.bai:
    if os.path.exists(f): sys.exit("đã có dự án ở " + D)
    os.makedirs(D, exist_ok=True)
    json.dump(dict(tai_khoan=a.kaggle, tien_to=a.tien_to, ten_khoa=a.khoa, giong="Thiện Minh", toc_do=.96, giao_dien="trang", nhan_goc="BÀI GỐC", mau_ky_hieu={}, cach_doc={}), open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    shutil.copytree(MAU, D + "/bmau"); open(D + "/.gitignore", "w").write(".tam/\nban-cu/\nvideo/\n__pycache__/\n"); print("đã tạo dự án ở", D, "| bài mẫu: bmau/")
else:
    if not os.path.exists(f): sys.exit("chưa có dự án ở " + D)
    so = int(a.bai[0]); b = f"{D}/b{so:02d}"
    if os.path.exists(b): sys.exit("đã có " + b)
    ten = f"bai{so:02d}" if a.danh_so else ten_tep(a.ten or a.bai[1]) or f"bai{so:02d}"
    if ten in [json.load(open(x, encoding="utf-8")).get("ten") for x in glob.glob(D + "/b*/bai.json")]: sys.exit(f"tên video «{ten}» đã dùng cho bài khác, đặt tên khác bằng --ten")
    os.makedirs(b)
    json.dump(dict(ten=ten, so=so, tieu_de=a.bai[1], tieu_de_goc="", so_trang=a.trang, phan=[dict(ten="Mở bài", canh=["s01"])], canh=dict(s01=dict(tieu="Câu hỏi mở đầu", goc="", tr="1" if a.trang else "", loai="goc"))), open(b + "/bai.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(dict(cau_hoi_lon="", nguoi_xem=dict(da_biet=[], lo_mo=[], chua_biet=[]), nguon={}, y=[dict(ma="mo", vai="mo", canh=["s01"])]), open(b + "/mach.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(b + "/kichban.py", "w", encoding="utf-8").write('from doc_kh import TU_RIENG, c\nfrom ve import *\nimport numpy as np\n\nBO_CUC = {}\nK = {\n"s01": [\n],\n}\n')
    open(b + "/hinh.py", "w", encoding="utf-8").write("from vat_the import *\n"); print("đã tạo", b, f"| video sẽ là video/{ten}.mp4")
