"""Tạo dự án mới kèm bài mẫu:   python tao_du_an.py <thư mục> --khoa "Tên khóa" [--kaggle <tên người dùng>] [--tien-to vbg]
Thêm một bài trống vào dự án:   python tao_du_an.py <thư mục> --bai 2 "Tiêu đề bài" [--trang 30]"""
import argparse, json, os, re, shutil, sys
G = os.path.dirname(os.path.abspath(__file__)); MAU = os.path.join(os.path.dirname(G), "assets", "bai-mau")
p = argparse.ArgumentParser(); p.add_argument("thu_muc"); p.add_argument("--khoa", default="Bài giảng"); p.add_argument("--kaggle", default=""); p.add_argument("--tien-to", default="vbg")
p.add_argument("--bai", nargs=2, metavar=("SỐ", "TIÊU ĐỀ")); p.add_argument("--trang", type=int, default=0, help="số trang tài liệu gốc, 0 nếu không bám theo trang")
a = p.parse_args(); D = os.path.abspath(a.thu_muc); f = D + "/cau-hinh.json"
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
    os.makedirs(b)
    json.dump(dict(ten=f"bai{so:02d}", so=so, tieu_de=a.bai[1], tieu_de_goc="", so_trang=a.trang, phan=[dict(ten="Mở bài", canh=["s01"])], canh=dict(s01=dict(tieu="Câu hỏi mở đầu", goc="", tr="1" if a.trang else "", loai="goc"))), open(b + "/bai.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(b + "/kichban.py", "w", encoding="utf-8").write('from doc_kh import TU_RIENG, c\nfrom ve import *\nimport numpy as np\n\nBO_CUC = {}\nK = {\n"s01": [\n],\n}\n')
    open(b + "/hinh.py", "w", encoding="utf-8").write("from vat_the import *\n"); print("đã tạo", b)
