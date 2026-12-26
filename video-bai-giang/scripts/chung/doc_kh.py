"""Đổi phụ đề có ký hiệu toán ("Tại x₁ = −1 ta có λ = 0,5") thành lời đọc ("Tại ích một bằng trừ một ta có lam-đa bằng không phẩy năm").
Mỗi câu trong kịch bản là c("phụ đề", nghỉ) hoặc c("phụ đề", nghỉ, doc="lời đọc riêng", hinh="gợi ý hình")."""
import re, unicodedata
from doc import CHU, DOC

SEP = "\u241f"
TU_RIENG = {}        # đọc riêng cho một ký hiệu trong một bài, ví dụ TU_RIENG["δJ"] = "biến phân của gi"
S1 = "không một hai ba bốn năm sáu bảy tám chín".split()


def c(loi, nghi=.65, doc=None, hinh="", ve=()):
    return dict(loi=unicodedata.normalize("NFC", loi).strip(), nghi=float(nghi), doc=doc, hinh=hinh, ve=list(ve))


def cau(q):
    """Chấp nhận cả dạng cũ (chuỗi, nghỉ) lẫn dạng mới c(...)."""
    return q if isinstance(q, dict) else c(*q)


def _ba(n, day_du=False):
    t, ch, d = n // 100, n // 10 % 10, n % 10
    ra = [S1[t], "trăm"] if t or day_du else []
    if ch == 0:
        if d: ra += (["lẻ"] if ra else []) + [S1[d]]
    elif ch == 1:
        ra += ["mười"] + ([] if d == 0 else ["lăm" if d == 5 else S1[d]])
    else:
        ra += [S1[ch], "mươi"] + ([] if d == 0 else [{1: "mốt", 5: "lăm"}.get(d, S1[d])])
    return ra


def doc_nguyen(n):
    if n == 0:
        return "không"
    nhom = []
    while n:
        nhom.append(n % 1000); n //= 1000
    ten, ra = ["", "nghìn", "triệu", "tỉ", "nghìn tỉ"], []
    for i in range(len(nhom) - 1, -1, -1):
        if nhom[i]:
            ra += _ba(nhom[i], i < len(nhom) - 1) + ([ten[i]] if i else [])
    return " ".join(ra)


def doc_so(s):
    s = s.replace(".", "") if re.fullmatch(r"\d{1,3}(\.\d{3})+(,\d+)?", s) else s.replace(".", ",")
    if "," in s:
        a, b = s.split(",")
        le = " ".join(S1[int(q)] for q in b) if b[0] == "0" or len(b) > 2 else doc_nguyen(int(b))
        return doc_nguyen(int(a)) + " phẩy " + le
    return doc_nguyen(int(s))


HI = dict(zip("αβγδεϵζηθϑικλμνξπρστφϕχψωΓΔΘΛΞΠΣΦΨΩ", "an-pha|bê-ta|ga-ma|đen-ta|ép-xi-lon|ép-xi-lon|dê-ta|ê-ta|thê-ta|thê-ta|i-ô-ta|cáp-pa|lam-đa|muy|nuy|cờ-xi|pi|rô|xích-ma|tao|phi|phi|khi|pờ-xi|ô-mê-ga|ga-ma|đen-ta|thê-ta|lam-đa|cờ-xi|pi|xích-ma|phi|pờ-xi|ô-mê-ga".split("|")))
DUOI = dict(zip("₀₁₂₃₄₅₆₇₈₉", "0123456789")) | dict(zip("ₐₑₒₓₕₖₗₘₙₚₛₜᵢⱼᵣᵤᵥ", "aeoxhklmnpstijruv")) | {"₊": "+", "₋": "−", "₌": "=", "₍": "", "₎": ""}
TREN = dict(zip("⁰¹²³⁴⁵⁶⁷⁸⁹", "0123456789")) | {"⁺": "+", "⁻": "−", "ⁿ": "n", "ᵀ": "T", "ᵏ": "k", "ᵗ": "t", "ⁱ": "i", "ʲ": "j", "ᴺ": "N", "ᵐ": "m", "⁽": "", "⁾": ""}
PHAN_SO = {"½": "một phần hai", "⅓": "một phần ba", "¼": "một phần tư", "¾": "ba phần tư", "⅔": "hai phần ba", "⅛": "một phần tám"}
TICH = re.compile(r"[A-Z][xuwdzyv]|(?:Ax|Bu|Px|Qx|Ru|Fx|Kx|Cx|Hx|Gx)")
TOAN = {"=": "bằng", "+": "cộng", "−": "trừ", "–": "trừ", "·": "nhân", "×": "nhân", "≤": "nhỏ hơn hoặc bằng", "≥": "lớn hơn hoặc bằng", "<": "nhỏ hơn", ">": "lớn hơn",
        "≈": "xấp xỉ", "≠": "khác", "→": "tiến tới", "⇒": "suy ra", "⇔": "tương đương", "∈": "thuộc", "∉": "không thuộc", "∞": "vô cùng", "%": "phần trăm", "±": "cộng trừ",
        "∑": "tổng", "∏": "tích", "∫": "tích phân", "√": "căn bậc hai của", "∇": "gradient của", "∂": "đạo hàm riêng", "∀": "với mọi", "∃": "tồn tại", "⊆": "nằm trong", "⊂": "nằm trong",
        "∩": "giao", "∪": "hợp", "∅": "tập rỗng", "≻": "xác định dương hơn", "°": "độ", "∼": "phân phối theo", "~": "phân phối theo", "∘": "hợp với", "≡": "đồng nhất bằng", "/": "chia", "|": "", "‖": "", "←": "nhận"}
DAU_KH = {"\u0307": "chấm", "\u0308": "hai chấm", "\u0302": "mũ", "\u0304": "ngang", "\u0303": "ngã", "\u0305": "ngang"}
VIET = set("aăâbcdđeêghiklmnoôơpqrstuưvxyfjwz")
_LA_TOAN = re.compile("[" + re.escape("".join(HI) + "".join(DUOI) + "".join(TREN) + "=+−–·×≤≥<>≈≠→⇒⇔∈∉∞%±∑∏∫√∇∂∀∃⊆⊂∩∪∅≻°∼~∘≡←|‖*′") + r"½⅓¼¾⅔⅛_\^\u0302\u0303\u0304\u0305\u0307\u0308\d]")


def _chu_cai(ch):
    return CHU.get(ch) or CHU.get(ch.lower()) or HI.get(ch) or ch


def _la_ky_hieu(ch):
    """Chữ cái có dấu toán học dựng sẵn như ẋ, ẍ, ū (không phải chữ Việt)."""
    if ch in "ỹỸ": return False                    # chữ Việt: quỹ, kỹ, mỹ
    d = unicodedata.normalize("NFD", ch)
    return len(d) > 1 and d[0].lower() in "xyzpqwfghmnrstdvcbkl" and d[1] in DAU_KH or ch in "ūûüṻȳŷẑŝĝĥĵẑ"


UON = re.compile("[\u2102-\u2138\U0001D400-\U0001D7FF]")     # chữ uốn, chữ rỗng: 𝒟 ℒ 𝔼 ℝ ℓ


def _doc_toan(w):
    """Đọc một cụm ký hiệu không có dấu cách."""
    m = re.fullmatch(r"(?:𝔼|E)(?:_\{?[^\[]*\}?|[ₐ-ₜπᵣ])*\[(.*)\]", w)
    if m: return "kỳ vọng của " + _doc_toan(m[1])
    w = UON.sub(lambda m: "tập số thực" if m[0] == "ℝ" else unicodedata.normalize("NFKC", m[0]), w)
    w = re.sub(r"\|([^|]+)\|", r"⟨\1⟩", w)
    m = re.fullmatch(r"∂(.+?)/∂(.+)", w)
    if m: return "đạo hàm riêng của " + _doc_toan(m[1]) + " theo " + _doc_toan(m[2])
    m = re.fullmatch(r"d/d(\w)", w)
    if m: return "đạo hàm theo " + _chu_cai(m[1])
    m = re.fullmatch(r"d(\w+)/d(\w)", w)
    if m: return "đạo hàm của " + _doc_toan(m[1]) + " theo " + _chu_cai(m[2])
    m = re.fullmatch(r"(\d+)/(\d+)", w)
    if m: return doc_nguyen(int(m[1])) + " phần " + doc_nguyen(int(m[2]))
    d = unicodedata.normalize("NFC", w)
    ra, i, ngoac = [], 0, 0
    while i < len(d):
        ch = d[i]
        m = re.match(r"\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:,\d+)?", d[i:])
        if m:
            ra.append(doc_so(m[0])); i += len(m[0]); continue
        if ch == "⟨": ra.append("trị tuyệt đối của"); i += 1; continue
        if ch == "⟩": i += 1; continue
        if ch == "‖": ra += ["chuẩn của"] if d[:i].count("‖") % 2 == 0 else []; i += 1; continue
        if ch in TREN:
            j = i
            while j < len(d) and d[j] in TREN: j += 1
            q = "".join(TREN[k] for k in d[i:j])
            ra.append({"2": "bình phương", "3": "lập phương", "T": "chuyển vị", "−1": "nghịch đảo", "+": "kế tiếp"}.get(q) or "mũ " + _doc_toan(q)); i = j; continue
        if ch in DUOI:
            j = i
            while j < len(d) and d[j] in DUOI: j += 1
            q = "".join(DUOI[k] for k in d[i:j])
            ra.append(" ".join(S1[int(k)] if k.isdigit() and len(q) > 1 and not q.isdigit() else doc_nguyen(int(q)) if q.isdigit() and k == q[0] and q else "" if q.isdigit() else {"+": "cộng", "−": "trừ", "=": "bằng"}.get(k) or _chu_cai(k) for k in (q if not q.isdigit() else q[:1])))
            i = j; continue
        if ch == "_":
            i += 1; continue
        if ch == "^":
            trong = d[i + 2:d.index("}", i)] if d[i + 1:i + 2] == "{" and "}" in d[i:] else d[i + 1:i + 2]
            ra.append(_doc_toan(trong.strip("()")) if trong[:1] in ("(", "π", "μ") else {"T": "chuyển vị", "−1": "nghịch đảo", "2": "bình phương", "3": "lập phương", "*": "sao"}.get(trong) or "mũ " + _doc_toan(trong))
            i += (len(trong) + 3) if d[i + 1:i + 2] == "{" else 2; continue
        if ch == "*" or ch == "∗": ra.append("sao"); i += 1; continue
        if ch in "|∣" and ngoac: ra.append("khi biết"); i += 1; continue
        if ch in "′'": ra.append("phẩy"); i += 1; continue
        if ch == "(":
            truoc = d[i - 1] if i else ""
            if truoc and (truoc.isalpha() or truoc in DUOI or truoc in TREN or truoc in "*′'" or unicodedata.combining(truoc)): ra.append("của")
            ngoac += 1; i += 1; continue
        if ch == ")": ngoac -= 1; i += 1; continue
        if ch == ",":
            ra.append("và" if ngoac and "," not in d[i + 1:].split(")")[0] else ","); i += 1; continue
        if ch in "[]{}": i += 1; continue
        if ch in TOAN: ra.append(TOAN[ch]); i += 1; continue
        if ch in HI: ra.append(HI[ch]); i += 1; continue
        if ch in PHAN_SO: ra.append(PHAN_SO[ch]); i += 1; continue
        n = unicodedata.normalize("NFD", ch)
        if _la_ky_hieu(ch):
            ra += [_chu_cai(n[0])] + [DAU_KH[k] for k in n[1:] if k in DAU_KH]; i += 1; continue
        if unicodedata.combining(ch):
            ra.append(DAU_KH.get(ch, "")); i += 1; continue
        if ch.isalpha():
            j = i
            while j < len(d) and d[j].isalpha() and d[j] not in HI and d[j] not in DUOI and d[j] not in TREN and not _la_ky_hieu(d[j]): j += 1
            t = d[i:j]
            if len(t) == 1: ra.append(_chu_cai(t))
            elif re.fullmatch(r"d[a-zA-Z]", t): ra += ["đê", _chu_cai(t[1])]
            elif len(t) <= 3 and t.isascii() and (TICH.fullmatch(t) or t[0].isupper() or t.lower() not in ("max", "min", "log", "exp", "sin", "cos", "tan", "det")): ra += [_chu_cai(k) for k in t]
            else: ra.append(t)
            i = j; continue
        ra.append(ch); i += 1
    return re.sub(r"\s+,", ",", re.sub(r"\s+", " ", " ".join(q for q in ra if q)).strip())


def doc_tu(w):
    """Lời đọc của một từ trong phụ đề (giữ dấu câu ở hai đầu)."""
    m = re.fullmatch(r"([\"“”(\[]*)(.*?)([.,;:?!\"”…)\]]*)", w, flags=re.S)
    dau, loi, cuoi = m.groups()
    if loi.count("(") > loi.count(")") and ")" in cuoi:       # trả lại ngoặc đóng của f(x)
        k = cuoi.index(")") + 1; loi, cuoi = loi + cuoi[:k], cuoi[k:]
    if loi.count("[") > loi.count("]") and "]" in cuoi:       # trả lại ngoặc vuông đóng của E[x]
        k = cuoi.index("]") + 1; loi, cuoi = loi + cuoi[:k], cuoi[k:]
    cuoi = re.sub(r"[)\]”\"]", "", cuoi)
    if not loi:
        return re.sub(r"[(\[“”\"]", "", dau) + cuoi
    if loi in TU_RIENG:
        return TU_RIENG[loi] + cuoi
    m = re.fullmatch(r"(\d+)[–-](\d+)", loi)                        # trang 11–12
    if m: return doc_nguyen(int(m[1])) + " đến " + doc_nguyen(int(m[2])) + cuoi
    if "–" in loi and all(re.fullmatch(r"[^\W\d_]{2,}", q) for q in loi.split("–")):      # Gauss–Markov, trạng thái–hành động
        return " ".join(doc_tu(q) for q in loi.split("–")) + cuoi
    m = re.fullmatch(r"([α-ωϵ])-([^\W\d_]{2,})", loi)               # ε-tham lam
    if m: return HI[m[1]] + " " + m[2] + cuoi
    toan = bool(_LA_TOAN.search(unicodedata.normalize("NFC", loi))) or bool(UON.search(loi)) or bool(re.fullmatch(r"E\[.*\]", loi)) or len(loi) == 1 and loi.isalpha() and loi.lower() not in "aàáảãạyýỳỷỹỵoôơốồổỗộớờởỡợòóỏõọèéẻẽẹêếềểễệ" or any(_la_ky_hieu(q) for q in loi) \
        or loi in ("Ax", "Bu", "Px", "Qx", "Ru", "Fx", "Kx", "Cx", "Hx", "Gx", "Ax+Bu") or re.fullmatch(r"[A-Za-z][(\[].*[)\]]", loi) or re.fullmatch(r"d[txyzwsτ](/d[txyzws])?|d[a-zA-Z]/d[a-z]|d/d[a-z]", loi)
    if toan and re.search(r"[A-Za-zÀ-ỹ]{2,}-[A-Za-zÀ-ỹ]", loi):
        toan = False
    return (_doc_toan(loi) if toan else loi.strip("()[]")) + cuoi


def tu_hien(loi):
    """Các từ hiển thị của phụ đề; f(x, u) tính là một từ dù bên trong có dấu cách."""
    s = re.sub(r"(?<=[\w*′₀-₉ₐ-ₜ)])\(([^()]*)\)", lambda m: "(" + m[1].replace(" ", "") + ")", loi)
    return [w for w in s.split(" ") if w]


def tach(loi):
    """Danh sách (từ hiển thị, lời đọc của từ đó)."""
    return [(w, doc_tu(w)) for w in tu_hien(loi)]


def loi_doc(q):
    """Lời đọc đầy đủ (chưa thay tên riêng), các từ ngăn bằng SEP để sau này dò ngược thời điểm từng từ."""
    q = cau(q)
    if q["doc"]:
        return SEP.join(doc_tu(w) for w in tu_hien(unicodedata.normalize("NFC", q["doc"])))
    s = SEP.join(b for _, b in tach(q["loi"]))
    s = re.sub(r"(?i)(đạo)([ %s])(hàm)([ %s]+)đạo hàm" % (SEP, SEP), r"\1\2\3\4", s)
    lap = "kỳ vọng của|kỳ vọng|chuẩn|đạo hàm|gradient|tích phân|tổng|hàm|trị tuyệt đối của|căn bậc hai của|biến phân|số gia"
    for k in lap.split("|"):                                   # "chuẩn ‖x‖" đừng đọc thành "chuẩn chuẩn của"
        a = "([ %s])" % SEP
        t = a.join(map(re.escape, k.split(" ")))
        n = k.count(" ")
        s = re.sub(r"(?i)\b(" + t + ")([ %s]+)" % SEP + re.escape(k) + r"\b", lambda m: m[1] + m[2 + n], s)
    return s
