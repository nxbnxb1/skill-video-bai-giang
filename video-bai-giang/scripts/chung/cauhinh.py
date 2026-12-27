"""Đọc cau-hinh.json của dự án (thư mục chứa các bài). Tìm theo thứ tự: biến VBG_DU_AN, thư mục cha của `chung/` (khi chạy trên Kaggle), thư mục đang đứng và các thư mục cha."""
import json, os

MAC_DINH = dict(
    tai_khoan="",               # tên người dùng Kaggle (không phải khóa)
    tien_to="vbg",              # đứng đầu tên mọi notebook, để không lẫn với notebook khác
    moi_truong="",              # để trống: <tai_khoan>/<tien_to>-moi-truong
    ten_khoa="Bài giảng",       # ghi vào thông tin tệp video
    giong="Thiện Minh",         # giọng có sẵn của VieNeu-TTS
    toc_do=.96,                 # nhỏ hơn 1 là chậm lại
    giao_dien="trang",          # xem chung/giao_dien.py
    hoa_van=True,               # vân mờ trên khung ngoài
    nhan_goc="BÀI GỐC",         # nhãn góc hình của cảnh giảng theo tài liệu
    mau_ky_hieu={},             # {"x": "XANH", "\\lambda": "TIM"}: một ký hiệu một màu suốt khóa
    cach_doc={},                # {"Fourier": ["Phu-ri-ê", "Fourier"]}: tên riêng, viết tắt, từ mượn của môn này
    ban_do=None,                # bản đồ khóa học, xem chung/ban_do_khoa.py
)


def _tim():
    if os.environ.get("VBG_DU_AN"): return os.path.abspath(os.environ["VBG_DU_AN"])
    cha = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if os.path.exists(cha + "/cau-hinh.json"): return cha
    d = os.getcwd()
    while True:
        if os.path.exists(d + "/cau-hinh.json"): return d
        if os.path.dirname(d) == d: return None
        d = os.path.dirname(d)


DU_AN = _tim()
CH = dict(MAC_DINH)
if DU_AN and os.path.exists(DU_AN + "/cau-hinh.json"):
    CH.update(json.load(open(DU_AN + "/cau-hinh.json", encoding="utf-8")))
_san = os.path.join(os.path.dirname(os.path.abspath(__file__)), "phat_am_san.json")
CH["phat_am"] = {k: v["doc"] for k, v in json.load(open(_san, encoding="utf-8")).items()}              # cách đọc đã tra nguồn, xem references/phat-am.md
if DU_AN and os.path.exists(DU_AN + "/phat-am.json"):
    CH["phat_am"].update({k: v["doc"] for k, v in json.load(open(DU_AN + "/phat-am.json", encoding="utf-8")).items() if v.get("doc")})
