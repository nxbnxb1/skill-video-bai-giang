"""Tra và soát cách phát âm tên riêng, thuật ngữ nước ngoài trong lời giảng, TRƯỚC khi tạo giọng.
  python phat_am.py <dự án>/b01          liệt kê từ cần tra và tình trạng (chạy ở máy, không cần mạng, không cần numpy)
  python phat_am.py <dự án>/b01 --tra    lấy phiên âm quốc tế từ Wiktionary, Wikipedia, ghi gợi ý vào <dự án>/phat-am.json; từ nào không tra được thì để máy đọc như bình thường
  python phat_am.py <dự án>/b01 --binh-thuong    mọi từ còn trống cách đọc đều để máy đọc như bình thường
Sau đó điền "doc" và "kieu" theo references/phat-am.md. Mã thoát 1 khi còn từ chưa xong."""
import json, os, re, sys, time, unicodedata, urllib.error, urllib.parse, urllib.request

VAN = set("""a ac ach ai am an ang anh ao ap at au ay ăc ăm ăn ăng ăp ăt âc âm ân âng âp ât âu ây e ec em en eng eo ep et ê êch êm ên ênh êp êt êu
i ia ich im in inh ip it iu iêc iêm iên iêng iêp iêt iêu o oa oac oach oai oam oan oang oanh oao oap oat oay oăc oăm oăn oăng oăt oc oe oen oeo oet oi om on ong oong ooc op ot
ô ôc ôi ôm ôn ông ôp ôt ơ ơc ơi ơm ơn ơp ơt u ua uc ui um un ung up ut uân uâng uât uây uê uêch uênh uơ uôc uôi uôm uôn uông uôt uy uya uych uyên uyêt uynh uyt uyu
ư ưa ưc ưi ưng ưt ưu ươc ươi ươm ươn ương ươp ươt ươu y ych yêm yên yêng yêt yêu ynh yt yu""".split())
PHU_AM = "ngh ng nh gh gi kh ph qu th tr ch b c d đ g h k l m n p r s t v x".split()
KIEU = {"am-goc": "gần âm gốc", "quen-dung": "cách đọc đã quen trong sách giáo khoa tiếng Việt", "tieng-anh": "đọc theo tiếng Anh", "chu-cai": "đọc từng chữ cái", "giu-nguyen": "để nguyên chữ, máy đọc tiếng Anh", "binh-thuong": "không tra được phiên âm, để máy đọc như bình thường"}
NGU = "en de fr it ru sv nl hu pl es no nb da cs fi pt el la ja zh ko de-CH đọc".split()          # bỏ tiếng cổ, tiếng ít liên quan
THONG_DUNG = set("video robot micro camera slide lôgarit logarit radian laser internet email web online drone parabol hyperbolic zic zac max min log sin cos tan tanh argmax argmin".split())        # từ mượn ai cũng đọc được: có trong bảng DOC là đủ


def la_viet(w):
    """Một tiếng có đúng chính tả tiếng Việt không (chỉ xét hình dạng: «sin», «log» phải nhờ bảng cách đọc)."""
    s = unicodedata.normalize("NFC", re.sub("[\u0300\u0301\u0303\u0309\u0323]", "", unicodedata.normalize("NFD", w.lower())))
    if s in VAN or s == "gi": return True
    return any(s.startswith(p) and s[len(p):] in VAN for p in PHU_AM)


def cum_la(loi):
    """Các cụm từ không phải tiếng Việt trong một câu: «gain margin», «Nyquist»."""
    from doc_kh import TU_RIENG, doc_tu, tu_hien
    ra, cum = [], []

    def dong():
        if cum: ra.append(" ".join(cum)); cum.clear()
    for w in tu_hien(loi):
        t = w.strip(".,;:?!\"'“”()[]…"); la = False
        if len(t) > 1 and t not in TU_RIENG and re.fullmatch(r"[^\W\d_]+(?:[-–'’][^\W\d_]+)*", t) and doc_tu(t) in (t, t.replace("–", " ")):
            la = any(len(p) > 1 and not la_viet(p) for p in re.split("[-–'’]", t))
        if la: cum.append(t)
        else: dong()
        if la and re.search(r"[.,;:?!)\]]$", w): dong()
    dong(); return ra


def viet_tat(t): return bool(re.fullmatch(r"[A-ZĐ0-9]{2,6}|i\.i\.d\.?", t))


def gom(bai):
    """{từ hoặc cụm: [cảnh, câu đầu tiên có nó, số lần]}, nạp cả bảng cách đọc riêng của bài."""
    from doc import DOC
    from doc_kh import TU_RIENG
    from loi_giang import lay
    K, D, T = lay(bai); DOC.update(D); TU_RIENG.update(T); ra = {}
    for m, L in K.items():
        for q in L:
            for t in cum_la(q["loi"]):
                k = next((x for x in ra if x.lower() == t.lower()), t)
                ra.setdefault(k, [m, q["loi"], 0])[2] += 1
    return ra


def binh_thuong(t, B):
    """Mọi từ của cụm t đều đã có cách đọc hoặc được để đọc như bình thường."""
    con = " " + t.lower() + " "; X = {k.lower(): (B[k].get("kieu") == "binh-thuong") for k in B if B[k].get("doc") or B[k].get("kieu") == "binh-thuong"}; co = False
    for k in sorted(X, key=len, reverse=True):
        if f" {k} " in con: con = con.replace(f" {k} ", "  "); co |= X[k]
    return co and not con.strip()


def phu(t, bang):
    """Bảng cách đọc có phủ hết các từ của cụm t không; trả về các khóa đã dùng, hoặc None."""
    con, dung = " " + t.lower() + " ", []
    for k in sorted(bang, key=len, reverse=True):
        if f" {k.lower()} " in con: con = con.replace(f" {k.lower()} ", "  "); dung.append(k)
    return None if con.strip() else dung


def loi_muc(t, q):
    """Lỗi của một mục trong phat-am.json, chuỗi rỗng là đạt."""
    d = q.get("doc") or []; d = [d] if isinstance(d, str) else d; k = q.get("kieu", "")
    if k == "binh-thuong": return ""
    if not d: return "chưa điền \"doc\""
    if k not in KIEU: return "\"kieu\" phải là một trong: " + ", ".join(KIEU)
    if k in ("chu-cai", "quen-dung"): return "" if k == "chu-cai" or q.get("nguon") else "thiếu \"nguon\" (sách giáo khoa hay từ điển nào ghi cách đọc này)"
    if not q.get("ipa"): return "thiếu \"ipa\""
    if not re.match(r"https?://", str(q.get("nguon", ""))): return "\"nguon\" phải là đường dẫn tới từ điển hoặc trang có phiên âm"
    la = [p for x in d for p in re.split(r"[\s-]+", x) if p and not la_viet(p) and not (re.match("xt|[bcdgp]r|phr", p.lower()) and la_viet(re.sub("^(?:ph|.)", "", p.lower())))]          # máy đọc được «xten», «grăng»
    if k != "giu-nguyen" and la: return f"cách đọc còn âm không phải tiếng Việt: {', '.join(la)} (muốn để nguyên chữ thì chọn kiểu giu-nguyen)"
    return ""


def hoi(site, ten):
    u = f"https://{site}/w/api.php?action=query&prop=revisions&rvprop=content&rvslots=main&redirects=1&format=json&formatversion=2&titles=" + urllib.parse.quote("|".join(ten[:50]))
    for lan in range(3):
        try: d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "video-bai-giang-skill/1.1"}), timeout=20))["query"]; break
        except urllib.error.HTTPError as e:
            if e.code != 429 or lan == 2: print(f"  {site}: {e}"); return None          # khác với {}: chưa hỏi được, không phải là không có
            time.sleep(8 * (lan + 1))
        except Exception as e: print(f"  {site}: {e}"); return None
    ve = {q["to"]: q["from"] for k in ("redirects", "normalized") for q in d.get(k, [])}; ra = {}
    for p in d["pages"]:
        if p.get("missing"): continue
        w = (p.get("revisions") or [{}])[0].get("slots", {}).get("main", {}).get("content", ""); g = []
        g += ["ru " + x.strip() for x in re.findall(r"\{\{lang-rus[^{}]*\|p=([^|{}]*)", w)]
        for x in re.findall(r"\{\{(IPA[^{}|]*|respell)\|([^{}]*)\}\}", w):
            o = [q for q in x[1].split("|") if "=" not in q and q not in ("lang", "local")]
            if x[0].startswith("IPAc"): g.append("en /" + "".join(q.replace("_", " ") for q in o).replace("en", "", 1 if o and o[0] == "en" else 0) + "/")
            elif x[0] == "respell": g.append("đọc kiểu Anh: " + "".join(o).replace("_", " "))
            elif o: g.append(" ".join(o))
        t = p["title"]; goc = ve.get(t, t); goc = ve.get(goc, goc)
        if goc.lower() not in t.lower() and not (goc.split()[-1] in t and " " in goc): continue           # bị chuyển sang trang khác: «gain margin» -> «Bode plot»
        if goc[0].islower(): g = [x for x in g if x.startswith(("en ", "đọc kiểu"))]
        g = [re.sub(r"<.*$|\s+\S+\.ogg", "", x).strip() for x in g if x.split(" ")[0] in NGU]
        if g: ra[goc] = (list(dict.fromkeys(g))[:5], f"https://{site}/wiki/" + urllib.parse.quote(t.replace(" ", "_")))
    return ra


def tra(can, B):
    """Hỏi mỗi trang đúng một lần cho mọi từ, để không bị chặn vì hỏi dồn. Cụm nhiều từ thì ghi từng từ, để các cụm sau dùng lại."""
    tu = list(dict.fromkeys(p for t in can for p in ([t] if t in B else t.split()) if not (B.get(p) or {}).get("ipa")))
    trang = {p: (B.get(p) or {}).get("trang") or p for p in tu}; KQ = [hoi(s, list(dict.fromkeys(trang.values()))) for s in ("en.wiktionary.org", "en.wikipedia.org")]; hoi_duoc = None not in KQ; KQ = [K or {} for K in KQ]
    for p in tu:
        q = B.setdefault(p, {}); q.setdefault("doc", []); q.setdefault("kieu", "chu-cai" if viet_tat(p) else "")
        if viet_tat(p): continue
        g = {K[trang[p]][1]: K[trang[p]][0] for K in KQ if trang[p] in K}; q.setdefault("ipa", ""); q.setdefault("nguon", ""); q["nguon"] = q["nguon"] or next(iter(g), ""); q["goi_y"] = g
        if g and q["kieu"] == "binh-thuong": q["kieu"] = ""          # lần này đã tìm ra
        if not g and hoi_duoc and not q["doc"]: q["kieu"] = "binh-thuong"
        if not g: print(f"  {p}: " + ("không thấy phiên âm, máy sẽ đọc như bình thường" if hoi_duoc else "chưa hỏi được, thử lại khi có mạng") + ". Muốn chắc hơn: tên người thì thêm \"trang\": \"họ tên đầy đủ trên Wikipedia\" rồi chạy lại; hoặc tra Cambridge, Merriam-Webster, Duden, Larousse")


def soat(bai, B):
    """[(từ, tình trạng, cách đọc đang dùng, chú thích)]"""
    from doc import DOC
    ra = []
    for t, (m, loi, n) in gom(bai).items():
        k = phu(t, [x for x in B if B[x].get("doc")]); dang = [f"{x}: {' / '.join([DOC[x]] if isinstance(DOC[x], str) else DOC[x])}" for x in (phu(t, DOC) or [])]
        if k is not None:
            hong = [f"{x}: {loi_muc(x, B[x])}" for x in k if loi_muc(x, B[x])]
            for x in k:
                a, b = B[x]["doc"], DOC.get(x, B[x]["doc"]); f = lambda v: [v] if isinstance(v, str) else list(v)
                if f(a) != f(b): hong.append(f"{x}: nơi khác (kichban.py hoặc cach_doc) đang đè cách đọc này ({' / '.join(f(b))}), xóa một nơi")
            ra.append((t, "hỏng" if hong else "xong", dang, "; ".join(hong)))
        elif binh_thuong(t, B): ra.append((t, "bình thường", dang, ""))
        elif t in B and any(B[t].values()): ra.append((t, "hỏng", dang, loi_muc(t, B[t])))
        elif (viet_tat(t) or t.lower() in THONG_DUNG) and dang: ra.append((t, "xong", dang, ""))
        else: ra.append((t, "chưa tra", dang, f"{m}, {n} lần: {loi[:70]}"))
    return ra


if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    bai = os.path.abspath(sys.argv[1]); cha = os.path.dirname(bai); f = cha + "/phat-am.json"
    if os.path.exists(cha + "/cau-hinh.json"): os.environ.setdefault("VBG_DU_AN", cha)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    san = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "phat_am_san.json"), encoding="utf-8")); B = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {}; R = soat(bai, {**san, **B})
    if "--tra" in sys.argv:
        can = [t for t, k, _, _ in R if k == "chưa tra" or t in B and not B[t].get("ipa")]
        if can: tra(can, B); json.dump(B, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(f"đã ghi gợi ý cho {len(can)} từ vào {f}"); R = soat(bai, {**san, **B})
    if "--binh-thuong" in sys.argv:
        for t in [t for t, k, _, _ in R if k in ("chưa tra", "hỏng")]:
            for p in ([t] if t in B else t.split()):
                q = B.setdefault(p, {})
                if not q.get("doc") and not (san.get(p) or {}).get("doc"): q["kieu"] = "binh-thuong"; q.setdefault("doc", [])
        json.dump(B, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1); R = soat(bai, {**san, **B})
    if any(r[1] == "bình thường" for r in R): print("  · đọc như bình thường vì không tra được phiên âm: " + ", ".join(r[0] for r in R if r[1] == "bình thường"))
    for k in ("chưa tra", "hỏng"):
        for t, _, d, g in [r for r in R if r[1] == k]: print(f"  - {k}: «{t}»" + (f" đang đọc [{' | '.join(d)}]" if d else " chưa có cách đọc") + (f" ({g})" if g else ""))
    con = sum(r[1] not in ("xong", "bình thường") for r in R); print(f"{len(R)} từ nước ngoài, {len(R) - con} đã xong" + (f", còn {con} từ. Xem references/phat-am.md." if con else ". Phát âm đạt.")); sys.exit(bool(con))
