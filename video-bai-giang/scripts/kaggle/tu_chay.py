"""Chạy một mạch từ kịch bản tới video, không cần ai trông:
  python tu_chay.py b01 [b02 ...]            (đứng trong thư mục dự án, chạy nền)
Tự làm lần lượt: soát lời -> tạo giọng (5 máy thường song song) -> dựng, ghép -> kiểm thành phẩm -> đưa vào video/.
Hỏng vì mạng, vì Kaggle trục trặc thì tự làm lại; đứt giữa chừng (tắt máy, mất mạng, bị dừng) thì gọi lại đúng lệnh này, phần đã xong không làm lại. Lời đổi sau khi có giọng thì chỉ đọc mới những câu đã đổi.
Mã thoát: 0 xong hết; 2 có lỗi trong bài cần sửa rồi gọi lại; 3 cần người dùng (đăng nhập Kaggle, hoặc lượt đã bị hủy tay).
Báo cáo cuối: .tam/tu-chay/bao-cao.txt"""
import hashlib, threading
from day_len import *

SO, LAI = 5, 4          # số phần giọng, số lần thử cho mỗi lượt
NHA = S + "/tu-chay"; os.makedirs(NHA, exist_ok=True); KHOA = threading.Lock()


class CanSua(Exception): pass


class CanNguoi(Exception): pass


def noi(*a): print(time.strftime("%H:%M"), *a, flush=True)


def tt(b, xong_them=None, **k):
    """Đọc hoặc ghi tình trạng của một bài. xong_them: ghi thêm một phần giọng đã xong (năm luồng cùng ghi nên phải đọc và ghi trong một lần khóa)."""
    with KHOA:
        f = f"{NHA}/{b}.json"; d = json.load(open(f)) if os.path.exists(f) else {}
        if xong_them is not None: k["xong"] = sorted({*d.get("xong", []), xong_them})
        if k: d.update(k); json.dump(d, open(f + ".moi", "w"), ensure_ascii=False); os.replace(f + ".moi", f)
        return d


def dau_loi(b):
    """Dấu vân tay của lời đọc: đổi hình thì không đổi, đổi lời hoặc cách phát âm thì đổi."""
    q = subprocess.run([sys.executable, "-B", "-c", "import sys, json; sys.path.insert(0, sys.argv[1]); from cauhinh import CH; from kb import nap; print('@@' + json.dumps([CH['giong'], CH['toc_do'], [q['V'] for L in nap(sys.argv[2]).values() for q in L]], ensure_ascii=False))", GOC + "/chung", f"{DU_AN}/{b}"], capture_output=True, text=True, env=dict(os.environ, VBG_DU_AN=DU_AN))
    if "@@" not in q.stdout: raise CanSua(f"{b}: không đọc được kichban.py\n{q.stderr[-1500:]}")
    return hashlib.sha1(q.stdout.split("@@")[1].encode()).hexdigest()[:16]


def dau_bai(b):
    h = hashlib.sha1()
    for g in (f"{DU_AN}/{b}", GOC + "/chung"):
        for r, _, F in sorted(os.walk(g)):
            for f in sorted(F):
                if "__pycache__" not in r and not f.startswith("."): h.update(f.encode()); h.update(open(os.path.join(r, f), "rb").read())
    for f in ("cau-hinh.json", "phat-am.json"):
        if os.path.exists(f"{DU_AN}/{f}"): h.update(open(f"{DU_AN}/{f}", "rb").read())
    return h.hexdigest()[:16]


def goi(lenh, log):
    with open(log, "w") as f: return subprocess.run([sys.executable, "-B", "-u", *lenh], stdout=f, stderr=subprocess.STDOUT, cwd=DU_AN, env=dict(os.environ, VBG_DU_AN=DU_AN)).returncode


def hoi(ten):
    """Tình trạng của lượt trên Kaggle; mất mạng thì đợi có mạng rồi hỏi lại."""
    for lan in range(200):
        q = kg("kernels", "status", f"{TK}/{ten}"); s = q.stdout + q.stderr
        for k in ("RUNNING", "QUEUED", "COMPLETE", "CANCEL", "ERROR"):
            if k in q.stdout: return k
        if re.search(r"\b40[34]\b|not found", s, re.I): return "KHÔNG CÓ"
        if re.search(r"\b401\b|authenticat|credential|kaggle\.json", s, re.I): raise CanNguoi("Kaggle đòi đăng nhập lại")
        time.sleep(min(30 * (lan + 1), 300))
    raise CanNguoi("mất mạng quá lâu")


def mot_luot(ten, lenh, log, da=False, hong=None):
    """Chạy một lượt tới khi xong. Đứt ở phía máy mình thì nối lại việc theo dõi, hỏng ở phía Kaggle thì gửi lại, hỏng hai lần cùng một kiểu thì là lỗi của bài."""
    cu = ""
    for lan in range(LAI):
        ma = goi(lenh + (["--theo"] if da else []), log); s = open(log, errors="replace").read()
        if not ma and not (hong and re.search(hong, s)): return s
        if not ma: loi = s[re.search(hong, s).start():][:1800]          # lượt chạy trọn nhưng bài không dựng được
        else:
            da = da_day(ten); k = hoi(ten) if da else "KHÔNG CÓ"
            if k == "CANCEL": raise CanNguoi(f"lượt {ten} đã bị hủy trên Kaggle, nên không tự gửi lại")
            if k in ("RUNNING", "QUEUED", "COMPLETE"): noi(f"{ten}: đứt liên lạc, nối lại"); continue
            loi = s[-1800:]
        g = re.sub(r"[\d\s.]+", "", loi)[-500:]
        if g == cu: raise CanSua(f"{ten} hỏng hai lần cùng một lỗi:\n{loi}")
        cu, da = g, False; noi(f"{ten}: hỏng lần {lan + 1}, gửi lại"); time.sleep(30)
    raise CanSua(f"{ten} vẫn hỏng sau {LAI} lần:\n{s[-1800:]}")


def giong(b):
    d, q = dau_loi(b), tt(b)
    if q.get("loi") != d:
        n = q.get("lan", 0) + 1; cu = [x for x in q.get("xong", [])]; q = tt(b, loi=d, lan=n, ten=f"giong-{b}" + (f"-{n}" if n > 1 else ""), cu=[f"{q['ten']}-p{k}" for k in cu] if cu else [], xong=[], dung="")
    con = [k for k in range(SO) if k not in q["xong"]]
    if not con: noi(f"{b}: giọng đã có"); return
    noi(f"{b}: tạo giọng, {len(con)} phần chạy song song"); H = []

    def phan(k):
        ten = f"{q['ten']}-p{k}"
        try:
            mot_luot(f"{TT}-{ten}", [G + "/giong.py", ten, b, "--cpu", "--phan", f"{k}/{SO}", "--da-soat"] + [x for c in q["cu"] for x in ("--cu", c)], f"{NHA}/{ten}.txt", da_day(f"{TT}-{ten}"))
            tt(b, xong_them=k); noi(f"{b}: xong phần giọng {k + 1}/{SO}")
        except Exception as e: H.append(e)
    T = [threading.Thread(target=phan, args=(k,)) for k in con]
    for t in T: t.start(); time.sleep(3)
    [t.join() for t in T]
    if H: raise next((e for e in H if isinstance(e, CanNguoi)), H[0])


def dung(b):
    d = dau_bai(b); q = tt(b); ten = json.load(open(f"{DU_AN}/{b}/bai.json"))["ten"]; f = f"{DU_AN}/video/{ten}.mp4"
    if q.get("dung") == d and os.path.exists(f): noi(f"{b}: video đã dựng từ trước"); return ten
    noi(f"{b}: dựng và ghép video"); da = q.get("dang_dung") == d; tt(b, dang_dung=d)
    mot_luot(f"{TT}-me-{b}", [G + "/dung_phan.py", b, q["ten"], str(SO)], f"{NHA}/dung-{b}.txt", da and da_day(f"{TT}-me-{b}"), rf"HỎNG {b}:")
    if not os.path.exists(f): raise CanSua(f"{b}: dựng xong mà không thấy video")
    tt(b, dung=d, dang_dung=""); return ten


def kiem(b, ten):
    doc = lambda p: open(p, encoding="utf-8", errors="replace").read().strip() if os.path.exists(p) else ""
    q = subprocess.run([sys.executable, "-B", GOC + "/kiem_video.py", ten], capture_output=True, text=True, cwd=DU_AN, env=dict(os.environ, VBG_DU_AN=DU_AN)); s = doc(f"{NHA}/dung-{b}.txt")
    nl = [x.strip() for x in s.splitlines() if x.startswith(("===", "  nghe lại"))]
    return "\n".join([f"## {b}: video/{ten}.mp4", "tệp: " + (q.stdout + q.stderr[-300:]).strip(), "tiếng so với hình: " + (doc(f"{S}/kt3/{b}/tieng.txt") or "chưa nghe kiểm"), "hình: " + (doc(f"{S}/kt3/{b}/bao-cao.txt") or "máy dò không báo lỗi"), *nl, f"ảnh từng câu: {S}/kt3/{b}/"])


def san_sang():
    """Đăng nhập được chưa, gói môi trường có chưa (chưa thì tự tạo, chỉ một lần cho mỗi tài khoản)."""
    q = kg("kernels", "list", "-m", "--page-size", "1"); s = q.stdout + q.stderr
    if q.returncode and re.search(r"\b401\b|authenticat|credential|kaggle\.json", s, re.I): raise CanNguoi("chưa đăng nhập Kaggle: xem references/kaggle.md, phần thiết lập một lần")
    if "No module named" in s: raise CanSua("máy chưa có công cụ Kaggle: pip install kaggle")
    k = hoi(MT.split("/")[1]) if MT.startswith(TK + "/") else "COMPLETE"
    if k in ("KHÔNG CÓ", "ERROR"):
        noi("tạo gói môi trường, chỉ làm lần đầu")
        if goi([G + "/moi_truong.py"], NHA + "/moi-truong.txt"): raise CanSua("không tạo được gói môi trường:\n" + open(NHA + "/moi-truong.txt").read()[-1500:])


if __name__ == "__main__":
    B = [x for x in sys.argv[1:] if x[0] != "-"]
    if not B: sys.exit(__doc__)
    if sys.platform == "darwin": subprocess.Popen(["caffeinate", "-s", "-w", str(os.getpid())])          # đang cắm sạc thì máy không tự ngủ; gập máy vẫn ngủ, mở ra thì chạy tiếp
    BC, ma = [], 0
    try:
        for b in B: tt(b).get("xong") and dau_loi(b) == tt(b)["loi"] or soat_truoc([b])          # lời hỏng thì báo ngay, đừng để hỏng giữa đêm
        san_sang()
    except (CanSua, CanNguoi, SystemExit) as e: noi("DỪNG:", e); sys.exit(3 if isinstance(e, CanNguoi) else 2)
    for b in B:
        try: giong(b); BC.append(kiem(b, dung(b))); noi(f"{b}: XONG")
        except CanNguoi as e: ma = 3; BC.append(f"## {b}: CẦN NGƯỜI DÙNG: {e}"); break
        except Exception as e: ma = max(ma, 2); BC.append(f"## {b}: CẦN SỬA: {e}"); noi(f"{b}: cần sửa, làm tiếp bài khác")
    open(NHA + "/bao-cao.txt", "w", encoding="utf-8").write("\n\n".join(BC)); print("\n" + "\n\n".join(BC)); sys.exit(ma)
