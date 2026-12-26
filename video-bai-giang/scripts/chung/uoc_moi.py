"""Ước thời lượng lời đọc khi chưa có giọng (để xem thử hình): python uoc_moi.py <thư mục bài> <thư mục lam>"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kb import nap
from doc_kh import SEP, tu_hien
TIENG = 4.4          # số tiếng mỗi giây


def tieng(s):
    return len(re.sub(r"[^\w\s]", " ", s.replace("-", " ").replace(SEP, " ")).split())


def moc_tu(chunk, loi, dau, cuoi):
    """Thời điểm bắt đầu của từng từ hiển thị, chia theo số tiếng và chỗ ngắt câu."""
    n = len(tu_hien(loi))
    if len(chunk) != n:
        chunk = tu_hien(loi)
    nang = [tieng(q) + (1.3 if q[-1:] in ".:?!;" else .7 if q[-1:] == "," else 0) + (.15 if not q else 0) for q in chunk]
    tong, t, ra = sum(nang) or 1, 0., []
    for w in nang:
        ra.append(round(dau + (cuoi - dau) * t / tong, 3)); t += w
    return ra


if __name__ == "__main__":
    bai, lam = sys.argv[1:3]
    tong = 0
    for ma, L in nap(bai).items():
        t, M = .35, []
        for q in L:
            v = q["V"][0]
            d = tieng(v) / TIENG + .12 * len(re.findall(r"[,:;]", v)) + .22 * len(re.findall(r"[.?!](?=.)", v)) + .1
            M.append(dict(loi=q["loi"], dau=round(t, 3), cuoi=round(t + d, 3), tu=moc_tu(v.split(SEP), q["loi"], t, t + d)))
            t += d + q["nghi"]
        os.makedirs(f"{lam}/{ma}", exist_ok=True)
        json.dump(dict(cau=M, tong=round(t, 3)), open(f"{lam}/{ma}/moc.json", "w"), ensure_ascii=False)
        tong += t
    print("ước tổng %.1f phút" % (tong / 60))
