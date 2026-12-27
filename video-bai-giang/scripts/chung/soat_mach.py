"""Soát mạch suy luận và nguồn của một bài, từ tệp <bài>/mach.json (cách ghi: references/mach-va-nguon.md).
  python soat_mach.py <dự án>/b01          soát thứ tự khái niệm, chuỗi suy luận tới câu hỏi lớn, hạng của nguồn (ở máy, không cần mạng, không cần numpy)
  python soat_mach.py <dự án>/b01 --mang   thêm: hỏi doi.org, Open Library và từng đường dẫn xem tài liệu có thật và đúng tên không
  python soat_mach.py <dự án>/b01 --doc    in riêng lời giảng, để đưa cho người nghe thử
Chưa có kichban.py vẫn chạy được: soát dàn ý trước khi viết lời. Mã thoát 1 khi còn lỗi."""
import json, os, re, sys, unicodedata, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

HANG_A = {"giao-trinh": "sách, giáo trình có nhà xuất bản", "bai-bao": "bài báo có bình duyệt", "tieu-chuan": "tiêu chuẩn, văn bản pháp quy", "co-quan": "số liệu, hướng dẫn của cơ quan nhà nước hoặc tổ chức quốc tế"}
HANG_B = {"bai-giang": "bài giảng, học liệu của trường đại học", "tai-lieu-chinh-thuc": "tài liệu do chính nơi làm ra sản phẩm viết", "tai-lieu-nguoi-dung": "tài liệu người dùng đưa"}
CAM = r"(^|\.)(wikipedia\.org|wiktionary\.org|medium\.com|towardsdatascience\.com|quora\.com|reddit\.com|stackexchange\.com|stackoverflow\.com|youtube\.com|youtu\.be|facebook\.com|tiktok\.com|scribd\.com|slideshare\.net|studocu\.com|coursehero\.com|chegg\.com|brainly\.\w+|geeksforgeeks\.org|baeldung\.com|blogspot\.com|wordpress\.com|substack\.com|123docz?\.\w+|tailieu\.vn|chatgpt\.com|openai\.com/chat|perplexity\.ai)$"
VAI = ("mo", "y", "dich", "vidu", "ket")
chuan = lambda s: re.sub(r"\s+", " ", unicodedata.normalize("NFC", str(s)).lower()).strip()
tieng = lambda s: len(str(s).split())


def co_tu(tu, s): return re.search(r"(?<!\w)" + re.escape(chuan(tu)) + r"(?!\w)", s) is not None


def soat_y(M, bj, K):
    """Chuỗi suy luận: mỗi ý dùng những gì đã có, và mọi ý đều dẫn tới câu hỏi lớn."""
    loi, goi = [], []; Y = M.get("y", []); N = M.get("nguoi_xem", {}); canh = list(bj["canh"]); nen = {chuan(x): "nền" for x in N.get("da_biet", []) + N.get("lo_mo", [])}
    if not N.get("da_biet"): loi.append("nguoi_xem.da_biet còn trống: chưa biết giảng cho ai thì không soát được chỗ nào khó hiểu")
    if not str(M.get("cau_hoi_lon", "")).strip().endswith("?"): loi.append("cau_hoi_lon phải là một câu hỏi, và cả bài đi trả lời đúng câu đó")
    ma = [y.get("ma") for y in Y]
    if len(set(ma)) != len(ma) or not all(ma): loi.append("mỗi ý cần một \"ma\" riêng")
    cua = [m for y in Y for m in y.get("canh", [])]
    for m in canh:
        if m not in cua: loi.append(f"{m} ({bj['canh'][m].get('tieu', '')}): không thuộc ý nào")
    for m in cua:
        if m not in canh: loi.append(f"mach.json nhắc cảnh {m} không có trong bai.json")
    dau = lambda y: min([canh.index(m) for m in y.get("canh", []) if m in canh] or [0]); thu = [dau(y) for y in Y]
    if thu != sorted(thu): loi.append("các ý không cùng thứ tự với cảnh trong bai.json")
    sinh, lay = {}, {}                                   # khái niệm -> ý sinh ra nó; ý -> các ý nó dựa vào
    for i, y in enumerate(Y):
        t, v = y.get("ma", f"ý {i}"), y.get("vai", "y")
        if v not in VAI: loi.append(f"{t}: \"vai\" phải là một trong {', '.join(VAI)}")
        lay[t] = set()
        for c in y.get("can", []):
            k = chuan(c); sau = [z.get("ma") for z in Y[i:] if k in map(chuan, z.get("khai_niem", []))]
            if k in sinh: lay[t].add(sinh[k])
            elif k in nen: pass
            elif sau: loi.append(f"{t}: dùng «{c}» nhưng tới ý {sau[0]} mới giảng. Đổi thứ tự, hoặc giảng ngay tại đây")
            else: loi.append(f"{t}: dùng «{c}» mà không ý nào giảng, cũng không nằm trong da_biet, lo_mo")
        lay[t] |= {z for z in y.get("tu_y", []) if z in ma[:i]}
        for z in y.get("tu_y", []):
            if z not in ma[:i]: loi.append(f"{t}: dựa vào ý «{z}» chưa có trước nó")
        for c in y.get("khai_niem", []):
            if chuan(c) in sinh: loi.append(f"{t}: khái niệm «{c}» đã giảng ở ý {sinh[chuan(c)]}")
            sinh.setdefault(chuan(c), t)
        if v in ("y", "dich"):
            for o, n, ten in (("hoi", 4, "câu hỏi mà ý này trả lời"), ("ket_luan", 5, "kết luận bằng một câu không ký hiệu"), ("vi_sao", 8, "vì sao kết luận đúng, suy từ những gì đã có")):
                if tieng(y.get(o, "")) < n: loi.append(f"{t}: thiếu \"{o}\" ({ten})")
            if y.get("vi_sao") and chuan(y["vi_sao"]) == chuan(y.get("ket_luan")): loi.append(f"{t}: \"vi_sao\" chỉ nhắc lại kết luận")
            if not y.get("can") and not y.get("tu_y"): loi.append(f"{t}: không dựa vào gì trước đó (\"can\", \"tu_y\" đều trống)")
        if len(y.get("khai_niem", [])) > 3: loi.append(f"{t}: {len(y['khai_niem'])} khái niệm mới trong một ý, tối đa 3")
    dich = [y["ma"] for y in Y if y.get("vai") == "dich" and y.get("ma")]
    if len(dich) != 1: loi.append(f"phải có đúng một ý \"vai\": \"dich\", là chỗ trả lời câu hỏi lớn (đang có {len(dich)})")
    else:
        can, hang = set(), [dich[0]]
        while hang:
            t = hang.pop()
            if t not in can: can.add(t); hang += lay.get(t, ())
        tl = lambda L: sum(tieng(q["loi"]) / 4.4 + q["nghi"] for y in L for m in y.get("canh", []) for q in K.get(m, [])) or sum(len(y.get("canh", [])) for y in L)
        chinh = [y for y in Y if y.get("vai", "y") in ("y", "dich")]; lac = [y for y in chinh if y.get("ma") not in can]; tong = tl(Y) or 1; p = tl(lac) / tong
        i_d = ma.index(dich[0]); sau = tl([y for y in Y[i_d + 1:] if y.get("vai", "y") == "y"]) / tong
        print(f"mạch: {len(Y)} ý, {len(sinh)} khái niệm mới, câu hỏi lớn được trả lời ở ý {i_d + 1}; {p:.0%} thời lượng nằm ngoài đường tới câu trả lời")
        if p > .25: loi.append(f"{p:.0%} thời lượng là những ý không cần cho câu trả lời ({', '.join(y['ma'] for y in lac)}): bài thành danh mục chủ đề, người xem không biết đang đi đâu. Bỏ bớt, tách sang bài khác, hoặc đổi câu hỏi lớn cho đúng với bài")
        elif lac: goi.append(f"ý không cần cho câu trả lời: {', '.join(y['ma'] for y in lac)}")
        if sau > .2: loi.append(f"sau khi câu hỏi lớn đã được trả lời, bài còn giảng ý mới thêm {sau:.0%} thời lượng: chuyển sang bài sau, hoặc dời chỗ trả lời về cuối")
    phut = sum(tieng(q["loi"]) / 4.4 + q["nghi"] for L in K.values() for q in L) / 60
    if phut > 1:
        print(f"mật độ: {len(sinh) / phut:.2f} khái niệm mới mỗi phút")
        if len(sinh) / phut > 1: loi.append(f"{len(sinh)} khái niệm mới trong {phut:.0f} phút: quá dày, người nghe không kịp dùng cái nào")
    for i, y in enumerate(Y):                             # lời giảng có dùng từ trước khi giảng không
        for c in y.get("khai_niem", []):
            for z in Y[:i]:
                if z.get("vai") == "mo" or c in y.get("bao_truoc", []): continue
                q = next(((m, q["loi"]) for m in z.get("canh", []) for q in K.get(m, []) if co_tu(c, chuan(q["loi"]))), None)
                if q: loi.append(f"{q[0]}: đã nói «{c}» trước khi giảng ở ý {y['ma']}: {q[1][:70]}"); break
        if K and y.get("khai_niem") and not any(co_tu(c, chuan(q["loi"])) for c in y["khai_niem"] for m in y.get("canh", []) for q in K.get(m, [])): loi.append(f"{y['ma']}: lời giảng không hề nhắc tới {', '.join(y['khai_niem'])}")
    dung = [chuan(c) for y in Y for c in y.get("can", [])]
    bo = [c for c in sinh if c not in dung and not any(c in map(chuan, y.get("khai_niem", [])) and y.get("vai") == "dich" for y in Y)]
    if len(bo) > 2: goi.append(f"{len(bo)}/{len(sinh)} khái niệm được giới thiệu rồi không dùng lại: {', '.join(bo)}. Nói bằng lời thường là đủ, khỏi đặt tên")
    return loi, goi


def soat_nguon(M, bj):
    loi, goi = [], []; S = M.get("nguon", {}); theo = [k for k, q in S.items() if q.get("loai") == "tai-lieu-nguoi-dung"]
    for k, q in S.items():
        l, u = q.get("loai", ""), q.get("url", "")
        if l not in HANG_A and l not in HANG_B: loi.append(f"nguồn {k}: \"loai\" phải là một trong {', '.join([*HANG_A, *HANG_B])}. Trang bách khoa mở, blog, diễn đàn, video, câu trả lời của AI chỉ để dò đường, không được ghi làm nguồn"); continue
        if re.search(CAM, urllib.parse.urlparse(u).netloc.lower().split(":")[0]): loi.append(f"nguồn {k}: {u} không phải nguồn chính thống. Tìm tới tài liệu gốc mà trang đó dẫn")
        thieu = [o for o in ("ten", "tac_gia") if not q.get(o)] + ([] if l == "tai-lieu-nguoi-dung" else [o for o in ("nam",) if not q.get(o)])
        if l == "giao-trinh" and not q.get("nha"): thieu.append("nha (nhà xuất bản)")
        if l == "giao-trinh" and not (q.get("isbn") or q.get("doi") or int(q.get("nam") or 9999) < 1970 and u): thieu.append("isbn hoặc doi (sách trước 1970 thì url bản quét)")
        if l == "bai-bao" and not (q.get("doi") or q.get("tap_chi") and u): thieu.append("doi (bài quá cũ không có thì ghi tap_chi và url)")
        if l in ("bai-giang", "tieu-chuan", "co-quan", "tai-lieu-chinh-thuc") and not u: thieu.append("url")
        if thieu: loi.append(f"nguồn {k}: thiếu {', '.join(thieu)}")
        if l != "tai-lieu-nguoi-dung" and not q.get("da_doc"): loi.append(f"nguồn {k}: \"da_doc\" còn trống. Ghi chương, trang đã mở ra đọc thật; chưa đọc thì đừng dẫn")
    if not theo and sum(q.get("loai") in HANG_A for q in S.values()) < 2: loi.append("không có tài liệu người dùng đưa thì cần ít nhất hai nguồn hạng A độc lập (giáo trình, bài báo bình duyệt, tiêu chuẩn, cơ quan)")
    dung = set()
    for y in M.get("y", []):
        D = y.get("nguon", []); D = [D] if isinstance(D, str) else D
        for d in D:
            k = d.split(" ")[0]; dung.add(k)
            if k not in S: loi.append(f"{y.get('ma')}: nguồn «{k}» chưa khai báo trong \"nguon\"")
            elif d.strip() == k: loi.append(f"{y.get('ma')}: «{d}» phải kèm chương, mục hoặc trang")
        if y.get("vai", "y") in ("y", "dich") and not D: loi.append(f"{y.get('ma')}: chưa ghi nguồn")
    if set(S) - dung: goi.append(f"nguồn khai báo mà không ý nào dùng: {', '.join(sorted(set(S) - dung))}")
    return loi, goi


def _tai(u, h=None):
    return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (video-bai-giang-skill/1.1)", **(h or {})}), timeout=20)


def _khop(a, b):
    f = lambda s: {w for w in re.findall(r"\w+", unicodedata.normalize("NFKD", re.sub("<[^>]+>", " ", s)).encode("ascii", "ignore").decode().lower()) if len(w) > 2}
    x, y = f(a), f(b); return len(x & y) / max(1, min(len(x), len(y)))


def soat_mang(M):
    """Tài liệu có thật không: tên tra được theo DOI, ISBN phải khớp tên đã ghi; đường dẫn phải mở được."""
    def mot(kq):
        k, q = kq; ra = []
        def goi(cach, u, h, lay):
            try: t = lay(json.load(_tai(u, h)))
            except urllib.error.HTTPError as e: ra.append(("loi" if e.code == 404 else "goi", f"nguồn {k}: {cach} " + ("không tồn tại" if e.code == 404 else f"chưa kiểm được ({e.code})"))); return
            except Exception as e: ra.append(("goi", f"nguồn {k}: {cach} chưa kiểm được ({type(e).__name__})")); return
            ra.append(("ok", f"nguồn {k}: {cach} đúng là «{t[:90]}»") if _khop(t, q.get("ten", "")) >= .6 else ("loi", f"nguồn {k}: {cach} là «{t[:90]}», không phải «{q.get('ten')}»"))
        if q.get("doi"): goi("DOI " + q["doi"], "https://doi.org/" + urllib.parse.quote(q["doi"]), {"Accept": "application/vnd.citationstyles.csl+json"}, lambda d: (d["title"][0] if isinstance(d["title"], list) else d["title"]))
        if q.get("isbn"): goi("ISBN " + str(q["isbn"]), "https://openlibrary.org/isbn/" + re.sub(r"\D(?!$)", "", str(q["isbn"])) + ".json", None, lambda d: d.get("full_title") or d["title"])
        if q.get("url"):
            try: _tai(q["url"]).close(); ra.append(("ok", f"nguồn {k}: mở được {q['url']}"))
            except urllib.error.HTTPError as e: ra.append(("loi" if e.code in (404, 410) else "goi", f"nguồn {k}: {q['url']} trả về {e.code}" + ("" if e.code in (404, 410) else ", tự mở bằng trình duyệt để kiểm")))
            except Exception as e: ra.append(("goi", f"nguồn {k}: {q['url']} chưa mở được ({type(e).__name__})"))
        return ra
    with ThreadPoolExecutor(4) as P: R = [x for L in P.map(mot, M.get("nguon", {}).items()) for x in L]
    print("\n".join("  ✓ " + t for l, t in R if l == "ok")); return [t for l, t in R if l == "loi"], [t for l, t in R if l == "goi"]


def soat(bai):
    from loi_giang import lay
    f = bai + "/mach.json"
    if not os.path.exists(f): return None, None, ["chưa có mach.json: chưa ghi mạch suy luận và nguồn (references/mach-va-nguon.md)"], []
    M = json.load(open(f, encoding="utf-8")); bj = json.load(open(bai + "/bai.json", encoding="utf-8")); K = lay(bai)[0] if os.path.exists(bai + "/kichban.py") else {}
    a, b = soat_y(M, bj, {m: L for m, L in K.items() if L}); c, d = soat_nguon(M, bj); return M, K, a + c, b + d


if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); bai = os.path.abspath(sys.argv[1])
    if "--doc" in sys.argv:
        from loi_giang import lay
        print("\n\n".join(f"[{m}]\n" + "\n".join(q["loi"] for q in L) for m, L in lay(bai)[0].items())); sys.exit()
    M, K, loi, goi = soat(bai)
    if M and "--mang" in sys.argv: a, b = soat_mang(M); loi += a; goi += b
    print("\n".join("  - " + x for x in loi) or "Mạch và nguồn đạt.")
    if goi: print("Gợi ý:\n" + "\n".join("  · " + x for x in goi))
    sys.exit(bool(loi))
