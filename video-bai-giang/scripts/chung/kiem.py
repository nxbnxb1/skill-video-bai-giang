"""Kiểm kịch bản và cấu trúc một bài: python kiem.py b01"""
import json, os, re, sys
if len(sys.argv) < 2: sys.exit(__doc__)
_cha = os.path.dirname(os.path.abspath(sys.argv[1]))
if os.path.exists(_cha + "/cau-hinh.json"): os.environ.setdefault("VBG_DU_AN", _cha)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kb import nap
from doc import DOC
from doc_kh import SEP, doc_tu, tu_hien
from uoc_moi import tieng
from kiem_ve import BO_CUC, soat
bai = os.path.abspath(sys.argv[1]); sys.path.insert(0, bai); import kichban as KB; K = nap(bai); bj = json.load(open(bai + "/bai.json", encoding="utf-8")); loi = []
canh = list(bj["canh"]); phan = [m for p in bj["phan"] for m in p["canh"]]
if canh != phan: loi.append(f"thứ tự cảnh trong 'canh' và 'phan' khác nhau: {set(canh) ^ set(phan) or 'cùng cảnh nhưng khác thứ tự'}")
for m in canh:
    if m not in K: loi.append(f"{m}: có trong bai.json nhưng không có lời giảng")
for m in K:
    if m not in canh: loi.append(f"{m}: có lời giảng nhưng không có trong bai.json")
goi, ns, trang = [], 0, set()
la_kh = lambda w: doc_tu(w) != w and not re.fullmatch(r"[\d.,;:?!%−()\-]+", w) and bool(re.search(r"[α-ωΑ-Ωẋẍ₀-₉ₐ-ₜ⁰-⁹*∂∇‖|=+^_′∈≤≥]|^[\W\d]*[A-Za-z][\W\d]*$", w)) and w.strip(".,;:?!").lower() not in ("a", "y", "ô", "ơ")
for m, q in bj["canh"].items():
    if q.get("loai", "goc") != "goc": continue
    for a, b in re.findall(r"(\d+)(?:\s*[–-]\s*(\d+))?", str(q.get("tr", ""))): trang |= set(range(int(a), int(b or a) + 1))
sot = [i for i in range(1, bj["so_trang"] + 1) if i not in trang]
if sot: loi.append(f"trang tài liệu chưa có cảnh gốc nào giảng: {sot} (ghi vào trang gần nhất nếu là trang trống, trang chuyển mục)")
tong = n = tt = 0; bosung = 0.
for m in canh:
    L = K.get(m, []); t = .35
    if not 3 <= len(L) <= 13: loi.append(f"{m}: {len(L)} câu (cần 3–13, tốt nhất 4–11)")
    for i, q in enumerate(L):
        v = q["V"][0].replace(SEP, " "); s = tieng(v); t += s / 4.4 + .2 + q["nghi"]; tt += s; n += 1
        if len(q["loi"]) > 150: loi.append(f"{m} câu {i}: {len(q['loi'])} ký tự: {q['loi'][:60]}...")
        if s > 42: loi.append(f"{m} câu {i}: {s} tiếng, quá dài: {q['loi'][:60]}...")
        if 34 < s <= 42: goi.append(f"{m} câu {i}: {s} tiếng, nên tách (tốt nhất 8–32)")
        for w in re.findall(r"(?<![\w-])[A-ZĐ]{2,}(?![\w-])", q["loi"]):
            if w not in DOC and not q["rieng"] and not doc_tu(w) != w: goi.append(f"{m} câu {i}: chưa có cách đọc cho «{w}», thêm vào cach_doc trong cau-hinh.json")
        for w in re.findall(r"(?<![\w,.])\d[\d.,]*(?:k|kg|km|cm|mm|m|g|đ|s|h|tr|ml|l|W|V|A|Hz)(?!\w)(?:/\S+)?", q["loi"]):
            if not q["rieng"]: goi.append(f"{m} câu {i}: «{w}» nên viết thành chữ («30 nghìn đồng», «5 ki-lô-gam») để máy đọc đúng")
        if s < 4 and i: loi.append(f"{m} câu {i}: chỉ {s} tiếng, cụt: {q['loi']}")
        if re.search(r",\s*(là|được gọi là|bằng|gồm|có nghĩa là)\s", q["loi"]) and not re.search(r"tức là|nghĩa là|đó là|tiếng Anh là", q["loi"]): loi.append(f"{m} câu {i}: ngắt phẩy trước động từ? {q['loi'][:80]}")
        if re.search(r"hiển nhiên|dễ thấy|tuyệt vời|kỳ diệu|rất đẹp|đơn giản thôi", q["loi"]): loi.append(f"{m} câu {i}: chữ sáo rỗng: {q['loi'][:80]}")
        if re.search(r"\d\.\d", q["loi"]): loi.append(f"{m} câu {i}: số thập phân phải dùng dấu phẩy: {q['loi'][:60]}")
        kh = [w for w in tu_hien(q["loi"]) if la_kh(w)]; ns += bool(re.search(r"\bslide\b|tài liệu gốc", q["loi"], re.I))
        if len(kh) > 4: goi.append(f"{m} câu {i}: {len(kh)} ký hiệu trong một câu, nghe không kịp ({' '.join(kh)})")
        if re.search(r"t₀|t_f|x₀(?!\s*=)", q["loi"]) and "=" not in q["loi"]: goi.append(f"{m} câu {i}: nên nói 'lúc đầu', 'lúc cuối', 'giá trị đầu' thay cho t₀, t_f, x₀: {q['loi'][:60]}")
        if re.search(r"[\\$]", q["loi"]): loi.append(f"{m} câu {i}: phụ đề không được có LaTeX: {q['loi'][:60]}")
    tong += t; bosung += t if bj["canh"][m].get("loai", "goc") != "goc" else 0
    if not os.path.exists(f"{bai}/{m}.py"):
        if any(q.get("ve") for q in KB.K.get(m, [])): e, g = soat(m, KB.K[m], bai); loi += e; goi += g
        else: loi.append(f"{m}: chưa có lệnh vẽ (ve=[...]) và cũng không có tệp {m}.py")
for m, v in getattr(KB, "BO_CUC", {}).items():
    if v not in BO_CUC: loi.append(f"BO_CUC {m}: «{v}» không có, chọn trong {' '.join(BO_CUC)}")
    if m not in canh: loi.append(f"BO_CUC có cảnh {m} không có trong bai.json")
print(f"{bj['ten']}: {len(canh)} cảnh, {n} câu, {tt} tiếng, ước {tong / 60:.1f} phút (bổ sung {bosung / 60:.1f} phút), {bj['so_trang']} trang tài liệu")
if ns > 3: goi.append(f"nhắc tới slide, tài liệu gốc {ns} lần (nên tối đa 3, vì góc hình đã có nhãn trang)")
if canh and not any("?" in q["loi"] for q in K.get(canh[0], [])[:4]): goi.append(f"{canh[0]}: nên mở bài bằng một câu hỏi cụ thể trước khi giới thiệu các phần")
if canh and not any(bj["canh"][m].get("loai") == "bosung" and any("?" in q["loi"] for q in K.get(m, [])) for m in canh[-3:]): goi.append("chưa thấy cảnh tự kiểm tra (bosung) ở cuối bài")
if not os.path.exists(bai + "/mach.json"): goi.append("chưa có mach.json: chạy soat_mach.py và phat_am.py trước khi tạo giọng")
print("\n".join("  - " + q for q in loi) or "Kịch bản đạt.")
if goi: print("Gợi ý (xem lại, không bắt buộc):\n" + "\n".join("  · " + q for q in goi))
