"""Soát lệnh vẽ trong kichban.py ngay ở máy (không cần Manim): mốc có trong câu không, mã có tồn tại không, LaTeX có đủ ngoặc không."""
import ast, inspect, math, os, re, unicodedata
from doc_kh import tu_hien
from ve import MAU

LOAI_THE = "nhac chot nham vidu ynghia hoi bosung slide".split()


G = os.path.dirname(os.path.abspath(__file__))
BO_CUC = "chia rong hep tren duoi bang hinh".split()
BIEU_TUONG = set(re.findall(r'(\w+)="[0-9a-f-]+"', re.search(r"IC=dict\((.*?)\)", open(G + "/../kaggle/moi_truong.py", encoding="utf-8").read(), re.S)[1])) if os.path.exists(G + "/../kaggle/moi_truong.py") else set()


def _chu_ky(f, bo):
    """Chữ ký của một hàm lấy từ mã nguồn (không cần nạp Manim), bỏ `bo` tham số đầu."""
    a, P = f.args, inspect.Parameter; T = [*a.posonlyargs, *a.args]; n = len(T) - len(a.defaults)
    p = [P(q.arg, P.POSITIONAL_OR_KEYWORD, default=0 if i >= n else P.empty) for i, q in enumerate(T)][bo:]
    if a.vararg: p.append(P(a.vararg.arg, P.VAR_POSITIONAL))
    p += [P(q.arg, P.KEYWORD_ONLY, default=P.empty if d is None else 0) for q, d in zip(a.kwonlyargs, a.kw_defaults)]
    if a.kwarg: p.append(P(a.kwarg.arg, P.VAR_KEYWORD))
    return inspect.Signature(p)


def _ham(tep): return [f for f in ast.walk(ast.parse(open(tep, encoding="utf-8").read())) if isinstance(f, ast.FunctionDef)]


KY = {f.name[2:]: _chu_ky(f, 1) for f in _ham(G + "/canh_bang.py") if f.name.startswith("l_")}
_truc = next(c for c in ast.walk(ast.parse(open(G + "/giang.py", encoding="utf-8").read())) if isinstance(c, ast.ClassDef) and c.name == "Truc")
KY_TRUC = set(_chu_ky(next(f for f in _truc.body if isinstance(f, ast.FunctionDef) and f.name == "__init__"), 1).parameters)


def _chuoi(x):
    if isinstance(x, str): yield x
    elif isinstance(x, dict):
        for v in x.values(): yield from _chuoi(v)
    elif isinstance(x, (list, tuple)):
        for v in x: yield from _chuoi(v)


def tham_so(t, A, KW, hinh):
    """Gắn tham số vào tên như khi dựng thật. Trả về (từ điển, lỗi)."""
    if t not in KY: return {}, f"lệnh {t.upper()} không có trong bộ dựng"
    try: d = KY[t].bind(*A, **KW).arguments
    except TypeError as e: return {}, f"{t.upper()}: tham số sai ({e})"
    if t == "truc":
        la = set(d.get("k", {})) - KY_TRUC
        if la: return d, f"TRUC: không có tham số {', '.join(sorted(la))}"
    if t == "hinh" and d["ten"] in hinh:
        try: hinh[d["ten"]].bind(None, None, **d.get("k", {}))
        except TypeError as e: return d, f"HINH «{d['ten']}»: tham số không khớp hàm trong hinh.py ({e})"
    return d, None


def vi_tri(loi, cum):
    """Các vị trí (theo từ) mà cụm xuất hiện trong câu."""
    tu, q = [w for w in map(chuan, tu_hien(loi)) if w], [w for w in map(chuan, tu_hien(cum)) if w]
    return [j for j in range(len(tu) - len(q) + 1) if tu[j:j + len(q)] == q] if q else []


def chuan(w):
    w = unicodedata.normalize("NFC", w).lower()
    return "".join(c for c in w if c.isalnum() or c in "*'′+-−=<>≤≥∇∂∫∑√∞₀₁₂₃₄₅₆₇₈₉ₖₜₙ" or unicodedata.combining(c))


def co_cum(loi, cum):
    tu, q = [w for w in map(chuan, tu_hien(loi)) if w], [w for w in map(chuan, tu_hien(cum)) if w]
    return any(tu[j:j + len(q)] == q for j in range(len(tu) - len(q) + 1)) if q else False


def latex(s, manh=False):
    """Lỗi LaTeX dễ gặp trong một phần công thức."""
    ra, d = [], 0
    for i, ch in enumerate(s):
        if ch in "{}" and (i == 0 or s[i - 1] != "\\"): d += 1 if ch == "{" else -1
        if d < 0: break
    if d: ra.append("ngoặc { } không cân")
    if s.count("\\left") - s.count("\\leftarrow") - s.count("\\leftrightarrow") != s.count("\\right") - s.count("\\rightarrow"): ra.append("\\left và \\right phải nằm trong cùng một phần (dùng \\big, \\Big để chia phần)")
    if s.count("$") % 2: ra.append("dấu $ lẻ")
    if manh and re.search(r"[À-ỹ]", s) and "\\text" not in s: ra.append("chữ Việt trong công thức phải nằm trong \\text{...}")
    if re.search(r"\\(cases|begin)\b", s) and s.count("\\begin") != s.count("\\end"): ra.append("\\begin và \\end không cân")
    return ra


def soat(m, L, bai):
    loi, goi, vat, truc, sodo = [], [], {}, set(), {}
    try: hinh = {f.name: _chu_ky(f, 0) for f in _ham(bai + "/hinh.py")} if os.path.exists(bai + "/hinh.py") else {}
    except SyntaxError as e: return [f"hinh.py sai cú pháp ở dòng {e.lineno}: {e.msg}"], []
    khung_ = {}
    co_hinh = False
    for i, q in enumerate(L):
        ve = q.get("ve", ()); b = lambda s: loi.append(f"{m} câu {i}: {s}")
        if not ve and len(q["loi"].split()) > 11: goi.append(f"{m} câu {i}: không có lệnh vẽ nào, hình sẽ đứng yên")
        if i == 0 and not any(not isinstance(a, str) for a in ve): b("câu đầu cảnh phải có lệnh vẽ, nếu không màn hình trống")
        if i == 0 and ve and isinstance(ve[0], str) and not co_cum(" ".join(q["loi"].split()[:5]), ve[0]): goi.append(f"{m} câu 0: lệnh đầu tiên phải đợi mốc «{ve[0]}», màn hình trống lúc mở cảnh")

        def thay(r):
            p = str(r).split(".")
            if p[0] not in vat: return b(f"chưa có vật mã «{p[0]}» (đang có: {', '.join(vat) or 'chưa có gì'})")
            k = vat[p[0]]
            if len(p) > 1 and isinstance(k, int) and not (p[1].isdigit() and int(p[1]) < k): b(f"«{r}»: công thức {p[0]} chỉ có {k} phần, đánh số từ 0")
            if len(p) > 1 and isinstance(k, set) and p[1] not in k: b(f"«{r}»: sơ đồ {p[0]} không có nút {p[1]}")
            if len(p) > 1 and isinstance(k, tuple) and k[0] == "bang" and p[1] != "dau" and not (p[1].isdigit() and int(p[1]) < k[1]): b(f"«{r}»: bảng {p[0]} chỉ có {k[1]} hàng, đánh số từ 0")
            elif len(p) > 2 and isinstance(k, tuple) and not (p[2].isdigit() and int(p[2]) < k[2]): b(f"«{r}»: bảng {p[0]} chỉ có {k[2]} cột, đánh số từ 0")
        truoc_ = -1
        for a in ve:
            if isinstance(a, str):
                p = vi_tri(q["loi"], a)
                if p and p[0] < truoc_: b(f"mốc «{a}» đứng trước mốc ngay trước nó trong lời đọc (cụm lặp lại thì máy lấy lần đầu): xếp lại lệnh hoặc chọn cụm dài hơn")
                truoc_ = p[0] if p else truoc_
                if not co_cum(q["loi"], a): b(f"mốc «{a}» không có nguyên văn trong câu: {q['loi'][:70]}")
                continue
            t, A, KW = a
            d, sai = tham_so(t, A, KW, hinh)
            if sai: b(sai)
            if not d: continue
            for c in [d.get("mau")] + ([v[3] for v in d.get("nut", {}).values() if len(v) > 3] if t == "sodo" else []):
                if c and c not in MAU: b(f"màu «{c}» không có, chọn trong {' '.join(MAU)}")
            if any(re.search(r"[\t\b\f\r\a\v]", s) for s in _chuoi([A, KW])): b(f"{t.upper()}: có ký tự lạ, thường do quên chữ r trước chuỗi LaTeX: viết r\"\\textbf{{...}}\"")
            ma_ = d.get("ma") if t in ("ct", "bang", "truc", "sodo") else KW.get("ma")
            if t in ("ct", "bang", "truc", "sodo") and vat.get(ma_, ma_) != ma_ and (vat[ma_] in ("truc", "net", "hinh") or isinstance(vat[ma_], set)) != (t in ("truc", "sodo")): b(f"mã «{ma_}» đang dùng cho vật khác loại; đặt mã khác")
            if t == "ct":
                if len(A) < 2: b("CT cần mã rồi mới tới công thức: CT(\"f\", r\"...\")"); continue
                vat[A[0]] = len(A) - 1
                for s in A[1:]:
                    for e in latex(s, True): b(f"CT {A[0]}, phần «{s[:40]}»: {e}")
                if len(" ".join(A[1:])) > 170: goi.append(f"{m} câu {i}: công thức {A[0]} rất dài, chữ sẽ bị thu nhỏ; nên tách hai dòng")
            elif t == "chu":
                for e in latex(A[0]): b(f"CHU «{A[0][:40]}»: {e}")
                if len(re.sub(r"\$[^$]*\$|\\\w+", "x", A[0])) > 105: goi.append(f"{m} câu {i}: dòng chữ dài {len(A[0])} ký tự, nên rút gọn (trên bảng chỉ ghi ý)")
                if KW.get("ma"): vat[KW["ma"]] = None
            elif t == "the":
                if A[0] not in LOAI_THE: b(f"THE loại «{A[0]}» không có, chọn trong {' '.join(LOAI_THE)}")
                for e in latex(A[1]): b(f"THE «{A[1][:40]}»: {e}")
                if KW.get("ma"): vat[KW["ma"]] = None
            elif t == "soi": [thay(r) for r in A]
            elif t in ("nhan", "gach"):
                thay(A[0])
                for e in latex(A[1] if len(A) > 1 else ""): b(f"NHAN «{A[1][:40]}»: {e}")
                if t == "nhan" and len(A[1]) > 60: goi.append(f"{m} câu {i}: nhãn dài {len(A[1])} ký tự, nên dưới 40")
            elif t == "bang":
                vat[A[0]] = ("bang", len(A[2]), len(A[1]))
                if any(len(h) != len(A[1]) for h in A[2]): b(f"BANG {A[0]}: có hàng không đủ {len(A[1])} cột")
                for s in [*A[1], *[o for h in A[2] for o in h]]:
                    for e in latex(str(s)): b(f"BANG {A[0]}, ô «{str(s)[:30]}»: {e}")
                co_hinh |= KW.get("o") == "hinh"
            elif t == "hang":
                thay(A[0]); k = vat.get(A[0])
                if isinstance(k, tuple) and any(j >= k[1] for j in A[1:]): b(f"HANG {A[0]}: chỉ có {k[1]} hàng, đánh số từ 0")
            elif t in ("trang", "xoa"):
                [thay(r) for r in A]
                if t == "trang": vat = {k: v for k, v in vat.items() if k in A or k in truc or k in sodo}
                else: [(vat.pop(r, None), vat.pop(f"{r}_nhan", None)) for r in A]
            elif t == "truc":
                if not KW.get("o") or KW["o"][0] == 0: truc.clear(); sodo.clear()
                truc.add(A[0]); vat[A[0]] = "truc"; co_hinh = True; khung_[A[0]] = (*d.get("x", (0, 1)), *d.get("y", (0, 1)))
            elif t in ("ham", "dl", "diem", "to"):
                if A[0] not in truc: b(f"{t.upper()} dùng trục «{A[0]}» chưa vẽ hoặc đã bị hình khác thay")
                if d.get("ma"): vat[d["ma"]] = "net"; vat[f"{d['ma']}_nhan"] = "net"
                if A[0] in khung_ and t != "to":
                    x0, x1, y0, y1 = khung_[A[0]]
                    try:
                        if t == "ham": u, v = d.get("x") or (x0, x1); P = [(u + (v - u) * k / 24, float(d["f"](u + (v - u) * k / 24))) for k in range(25)]
                        elif t == "dl": P = [(float(u), float(v)) for u, v in zip(d["xs"], d["ys"])]
                        else: P = [(float(d["x"]), float(d["y"]))]
                    except Exception as e: b(f"{t.upper()}: tính giá trị bị lỗi ({type(e).__name__}: {e})"); P = []
                    if any(not math.isfinite(v) for p_ in P for v in p_): b(f"{t.upper()} trên trục {A[0]}: có giá trị vô hạn hoặc NaN")
                    elif P:
                        ngoai = sum(not (min(x0, x1) - 1e-6 <= u <= max(x0, x1) + 1e-6 and min(y0, y1) - 1e-6 <= v <= max(y0, y1) + 1e-6) for u, v in P)
                        if ngoai == len(P): b(f"{t.upper()} nằm hoàn toàn ngoài khung trục {A[0]}")
                        elif ngoai > len(P) * .2: goi.append(f"{m} câu {i}: {t.upper()} có {ngoai}/{len(P)} điểm ngoài khung trục {A[0]}, đường sẽ bị cắt")
                s = KW.get("nhan") or (A[2] if t == "ham" and len(A) > 2 else A[3] if t in ("dl", "diem") and len(A) > 3 else "")
                if isinstance(s, str) and s:
                    for e in latex(s): b(f"nhãn «{s[:30]}»: {e}")
                    if len(re.sub(r"\$[^$]*\$", "xx", s)) > 30: goi.append(f"{m} câu {i}: nhãn trên đồ thị dài, nên dưới 25 ký tự")
            elif t == "sodo":
                truc.clear(); sodo.clear(); sodo[A[0]] = set(A[1]); vat[A[0]] = set(A[1]); co_hinh = True
                for e in (A[2] if len(A) > 2 else KW.get("noi_", ())):
                    if e[0] not in A[1] or e[1] not in A[1]: b(f"SODO {A[0]}: mũi tên {e[:2]} nối nút không có")
                o = [tuple(v[1:3]) for v in A[1].values()]
                if len(set(o)) < len(o): b(f"SODO {A[0]}: hai nút nằm cùng một ô (cột, hàng)")
            elif t in ("them", "sang"):
                if A[0] not in sodo: b(f"{t.upper()} dùng sơ đồ «{A[0]}» chưa vẽ hoặc đã bị hình khác thay")
                elif not set(A[1:]) <= sodo[A[0]]: b(f"{t.upper()} {A[0]}: không có nút {set(A[1:]) - sodo[A[0]]}")
            elif t == "hinh":
                if A[0] not in hinh: b(f"HINH «{A[0]}»: chưa có hàm này trong hinh.py")
                if not KW.get("giu"): truc.clear(); sodo.clear()
                if KW.get("ma"): vat[KW["ma"]] = "hinh"
                co_hinh = True
            elif t == "icon":
                if BIEU_TUONG and A[0] not in BIEU_TUONG: b(f"ICON «{A[0]}» không có; danh sách ở references/lenh-ve.md")
                if d.get("ma"): vat[d["ma"]] = "hinh"
                truc.clear(); sodo.clear(); co_hinh = True
            elif t == "xoahinh": truc.clear(); sodo.clear()
    if not co_hinh and len(L) > 4: goi.append(f"{m}: cả cảnh không có hình nào, chỉ có chữ và công thức")
    return loi, goi
