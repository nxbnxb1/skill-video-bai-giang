"""Tạo giọng đọc trên GPU cho nhiều bài một lượt: python giong_moi.py <thư mục mã> <thư mục ra> b03 b04 ... [--cu <thư mục giọng cũ>]
Mỗi câu đọc vài lần theo lô, một bộ nhận dạng tiếng nói chấm điểm, giữ bản rõ nhất, rồi ghi thời điểm từng từ để hình khớp lời."""
import glob, hashlib, json, os, re, shutil, subprocess, sys, threading, time, unicodedata
from concurrent.futures import ThreadPoolExecutor
import numpy as np, soundfile as sf, soxr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cauhinh import CH
from doc_kh import SEP, doc_so, tu_hien
from doc import CHU
from kb import nap
from uoc_moi import moc_tu, tieng

SR, GIONG, TOC_DO, PHIEN = 48000, os.environ.get("GIONG") or CH["giong"], float(os.environ.get("TOC_DO") or CH["toc_do"]), "g3"
VONG = int(os.environ.get("VONG", 3)); LAN_DAU = int(os.environ.get("LAN", 2)); LO = int(os.environ.get("LO", 0)); NGUONG = .07
FF = os.environ.get("FFMPEG", "ffmpeg")


NGHE = {"delta": "đen ta", "omega": "ô mê ga", "alpha": "an pha", "alfa": "an pha", "beta": "bê ta", "gamma": "ga ma", "lambda": "lam đa", "theta": "thê ta", "epsilon": "ép xi lon", "sigma": "xích ma", "vector": "véc tơ", "tau": "tao", "mu": "muy",
        "euler": "ơ le", "taylor": "tay lơ", "newton": "niu tơn", "hamilton": "ha min tơn", "lagrange": "la grăng", "bellman": "ben man", "riccati": "ri ca ti", "gradient": "gra đi ần", "gradien": "gra đi ần", "dt": "đê tê", "tf": "tê ép", "prime": "chấm"}
CAI = {k: v for k, v in CHU.items() if len(k) == 1 and k.islower() and k not in "aeiou"}


def chuan(s):
    """Đưa lời viết và lời máy nghe được về cùng một dạng để so (x' -> ích chấm, T0 -> tê không, 0.4 -> không phẩy bốn)."""
    s = unicodedata.normalize("NFC", s).replace(SEP, " ").lower()
    s = re.sub(r"(?<=[a-z])['’]", " chấm ", s); s = re.sub(r"\b0\.(\d+)", r"0,\1", s); s = re.sub(r"(\d)\.(\d{1,2}|\d{4,})(?!\d)", r"\1,\2", s)
    s = re.sub(r"(?<![^\W\d_])([a-z]{1,2})(\d+)\b", r"\1 \2", s); s = re.sub(r"\b(\d+)([a-z])\b", r"\1 \2", s)
    s = re.sub(r"\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:[,.]\d+)?", lambda m: " " + doc_so(m[0]) + " ", s)
    s = s.replace("+", " cộng ").replace("=", " bằng ").replace("%", " phần trăm ").replace("²", " bình phương ")
    ra = []
    for w in re.sub(r"[^\w\s]", " ", s).split():
        if w in NGHE: w = NGHE[w]
        elif w in CAI: w = CAI[w].lower().replace("-", " ")
        elif len(w) == 2 and w[0] in CAI and w[1] in CAI and w not in ("ch", "th", "tr", "ph", "nh", "ng", "kh"): w = (CAI[w[0]] + " " + CAI[w[1]]).lower()
        ra += w.split()
    return ra


def lech(a, b):
    d = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        p, d[0] = d[0], i
        for j, y in enumerate(b, 1):
            p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (x != y))
    return d[-1] / max(len(a), 1)


def khop(a, b):
    """Căn hai dãy từ (Levenshtein), trả về cặp chỉ số trùng nhau."""
    n, m = len(a), len(b)
    D = np.zeros((n + 1, m + 1), int); D[:, 0] = range(n + 1); D[0] = range(m + 1)
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            D[i, j] = min(D[i - 1, j] + 1, D[i, j - 1] + 1, D[i - 1, j - 1] + (a[i - 1] != b[j - 1]))
    i, j, ra = n, m, []
    while i and j:
        if D[i, j] == D[i - 1, j - 1] + (a[i - 1] != b[j - 1]):
            if a[i - 1] == b[j - 1]: ra.append((i - 1, j - 1))
            i, j = i - 1, j - 1
        elif D[i, j] == D[i - 1, j] + 1: i -= 1
        else: j -= 1
    return ra[::-1]


def got(x):
    """Cắt khoảng lặng hai đầu, làm mượt mép, đưa về cùng độ to."""
    e = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, "same")); k = np.flatnonzero(e > .004)
    if len(k) < SR // 5: return None, 0.
    a, b = max(k[0] - int(.1 * SR), 0), min(k[-1] + int(.13 * SR), len(x)); y = x[a:b].copy()
    y[:240] *= np.linspace(0, 1, 240); y[-1400:] *= np.linspace(1, 0, 1400)
    to = y[np.abs(y) > .02]
    return y * (.085 / max(np.sqrt((to ** 2).mean()), 1e-4) if len(to) else 1.), k[0] / SR


def cham_lai(x):
    if abs(TOC_DO - 1) < .005: return x
    r = subprocess.run([FF, "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"rubberband=tempo={TOC_DO}:pitchq=quality", "-f", "f32le", "-"], input=x.astype(np.float32).tobytes(), capture_output=True)
    if r.returncode or len(r.stdout) < 1000:
        r = subprocess.run([FF, "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"atempo={TOC_DO}", "-f", "f32le", "-"], input=x.astype(np.float32).tobytes(), capture_output=True)
    return np.frombuffer(r.stdout, np.float32).copy() if len(r.stdout) > 1000 else x


def doc_lo(can, kho):
    """Đọc, chấm, canh từng từ cho một phần số câu, trên đúng một GPU (tiến trình con)."""
    t0 = time.time(); from faster_whisper import WhisperModel; from vieneu import Vieneu
    try: import torch; co = torch.cuda.is_available()
    except ImportError: co = False                               # máy thường không cần torch
    may = Vieneu(device="cuda" if co else "cpu", max_batch_size=24); print("bộ đọc sẵn sàng %.0fs, backend %s" % (time.time() - t0, may.backend), flush=True)
    tai = WhisperModel("large-v3", device="cuda", compute_type="float16") if co else WhisperModel("large-v3-turbo", device="cpu", compute_type="int8"); print("bộ nghe sẵn sàng %.0fs" % (time.time() - t0), flush=True)
    for c in can: c["tot"] = None

    def nghe(x, tu=False):
        y = soxr.resample(x, SR, 16000).astype(np.float32); y = np.r_[np.zeros(4800, np.float32), y, np.zeros(8000, np.float32)]
        s = list(tai.transcribe(y, language="vi", beam_size=3 if tu else 2, word_timestamps=tu, condition_on_previous_text=False)[0])
        return [(w.word.strip(), w.start - .3, w.end - .3) for q in s for w in (q.words or [])] if tu else " ".join(q.text.strip() for q in s)

    def cham(a):
        c, v, x = a; y, d = got(np.asarray(x, np.float32).ravel())
        if y is None: return c, 9., None, None, ""
        h = nghe(y); dich = [chuan(c["loi"])] + [chuan(w) for w in c["V"]]; loi = min(lech(q, chuan(h)) for q in dich)
        mong = max(tieng(v) / 4.1, .6); nhip = abs(np.log(max(len(y) / SR, .2) / mong))
        return c, loi + .4 * (d < .03) + .12 * max(0, nhip - .28), y, loi, h

    def hoan_tat(c):
        q = c["tot"]; x = cham_lai(q.pop("x")); W = nghe(x, True)
        manh = q["v"].split(SEP); S_, chu = [], []               # từng tiếng của lời đọc và từ hiển thị chứa nó
        for j, m in enumerate(manh):
            for w in chuan(m): S_.append(w); chu.append(j)
        N, T = [], []
        for w, b, e in W:
            p = chuan(w)
            for k, u in enumerate(p): N.append(u); T.append(b + (e - b) * k / len(p))
        het = len(x) / SR; neo = [(-1, 0.)] + [(i_, max(0., T[j])) for i_, j in khop(S_, N)] + [(len(S_), het)]
        neo = [neo[0]] + [n for n, p in zip(neo[1:], neo) if n[1] >= p[1] - .02]
        g = np.interp(range(len(S_)), [n[0] for n in neo], [n[1] for n in neo]) if S_ else []
        tu, cuoi = [], 0.
        for j in range(len(manh)):
            k = next((k for k, u in enumerate(chu) if u == j), None); cuoi = float(g[k]) if k is not None else cuoi; tu.append(round(cuoi, 3))
        q.update(tu=tu, dai=het); sf.write(f"{kho}/{c['ma']}.flac", x, SR); json.dump(q, open(f"{kho}/{c['ma']}.json", "w"), ensure_ascii=False)

    tat_ca = can
    for a_ in range(0, len(tat_ca), LO or len(tat_ca)):                # máy yếu: làm từng lô LO câu, xong lô nào lưu lô đó
        can = tat_ca[a_:a_ + (LO or len(tat_ca))]
        for vong in range(VONG):
            con = [c for c in can if c["tot"] is None or c["tot"]["diem"] > NGUONG]
            if not con: break
            viec = [(c, c["V"][(vong * LAN_DAU + k) % len(c["V"])]) for c in con for k in range(LAN_DAU if len(c["V"]) < 3 or LAN_DAU < 2 else 3)]
            X = may.infer_batch([v.replace(SEP, " ") for _, v in viec], voice=GIONG, batch_size=24, apply_watermark=False) if hasattr(may, "infer_batch") else [may.infer(v.replace(SEP, " "), voice=GIONG) for _, v in viec]
            if co: torch.cuda.empty_cache()
            with ThreadPoolExecutor(2) as P: KQ = list(P.map(cham, [(c, v, x) for (c, v), x in zip(viec, X)]))
            for (c, diem, y, loi, h), (_, v) in zip(KQ, viec):
                if y is not None and (c["tot"] is None or diem < c["tot"]["diem"]): c["tot"] = dict(diem=float(diem), loi_=float(loi), nghe=h, v=v, x=y)
            print("vòng %d: đọc %d bản, còn %d câu chưa đạt, %.0fs" % (vong + 1, len(viec), sum(c["tot"] is None or c["tot"]["diem"] > NGUONG for c in can), time.time() - t0), flush=True)
        with ThreadPoolExecutor(2) as P: list(P.map(hoan_tat, can))
        print("đã lưu %d/%d câu, %.0fs" % (a_ + len(can), len(tat_ca), time.time() - t0), flush=True)
    print("đã canh từng từ, %.0fs" % (time.time() - t0), flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "--phan":                                  # tiến trình con: --phan <tệp câu> <kho>
        doc_lo(json.load(open(sys.argv[2])), sys.argv[3]); sys.exit()
    MA, RA = sys.argv[1:3]; a = sys.argv[3:]; cu = []
    while "--cu" in a: i = a.index("--cu"); cu.append(a[i + 1]); del a[i:i + 2]
    BAI = {b: nap(f"{MA}/{b}") for b in a}
    dau_van = lambda v: hashlib.sha1((PHIEN + GIONG + str(TOC_DO) + v).encode()).hexdigest()[:16]
    CAU = {}                                                     # lời đọc -> thông tin; câu trùng nhau chỉ đọc một lần
    for b, K in BAI.items():
        for m, L in K.items():
            for q in L: CAU.setdefault(q["V"][0], dict(V=list(q["V"]), loi=q["loi"], ma=dau_van(q["V"][0])))
    kho = f"{RA}/kho"; os.makedirs(kho, exist_ok=True); co = lambda c: os.path.exists(f"{kho}/{c['ma']}.json") and os.path.exists(f"{kho}/{c['ma']}.flac")
    CU = {os.path.basename(f)[:-5]: f[:-5] for d in cu for f in glob.glob(d + "/**/kho/*.json", recursive=True)}
    for c in CAU.values():
        if not co(c) and c["ma"] in CU:
            for e in (".flac", ".json"): shutil.copy(CU[c["ma"]] + e, kho)
    can = sorted([c for c in CAU.values() if not co(c)], key=lambda c: len(c["loi"]))
    if os.environ.get("PHAN"): k_, n_ = map(int, os.environ["PHAN"].split("/")); can = can[k_::n_]          # PHAN=0/5: chỉ đọc phần thứ nhất trong năm phần, lượt dựng sẽ gộp lại
    print(f"{sum(len(L) for K in BAI.values() for L in K.values())} câu, {len(CAU)} câu khác nhau, dùng lại {len(CAU) - len(can)}, cần đọc {len(can)}", flush=True)
    if can:
        n = max(1, subprocess.run("nvidia-smi -L", shell=True, capture_output=True, text=True).stdout.count("GPU ")); n = min(n, len(can)); P = []
        for i in range(n):
            f = f"{RA}/phan{i}.json"; json.dump(can[i::n], open(f, "w"), ensure_ascii=False)
            P.append(subprocess.Popen([sys.executable, "-u", os.path.abspath(__file__), "--phan", f, kho], stdout=subprocess.PIPE, stderr=open(f"{RA}/loi{i}.log", "w"), text=True, env=dict(os.environ, CUDA_VISIBLE_DEVICES=str(i))))

        def doi(i, p):
            for d in p.stdout: print(f"[GPU {i}] {d}", end="", flush=True)
        T = [threading.Thread(target=doi, args=q) for q in enumerate(P)]; [t.start() for t in T]; [t.join() for t in T]
        hong = [i for i, p in enumerate(P) if p.wait()]
        if hong: sys.exit("tiến trình đọc hỏng:\n" + "\n".join(open(f"{RA}/loi{i}.log").read()[-3000:] for i in hong))
        for i in range(n): os.remove(f"{RA}/phan{i}.json"); os.remove(f"{RA}/loi{i}.log")
    if os.environ.get("PHAN"): print("xong phần", os.environ["PHAN"], len(glob.glob(kho + "/*.json")), "câu", flush=True); sys.exit()
    for c in CAU.values(): c["tot"] = dict(json.load(open(f"{kho}/{c['ma']}.json")), x=sf.read(f"{kho}/{c['ma']}.flac", dtype="float32")[0])
    for b, K in BAI.items():
        tong, sai, bao = 0., [], []
        for m, L in K.items():
            t, A, M = .35, [np.zeros(int(.35 * SR), np.float32)], []
            for q in L:
                c = CAU[q["V"][0]]["tot"]; d = len(c["x"]) / SR; n = len(tu_hien(q["loi"]))
                tu = [round(t + u, 3) for u in c["tu"]] if len(c["tu"]) == n else moc_tu(q["V"][0].split(SEP), q["loi"], t, t + d)
                M.append(dict(loi=q["loi"], dau=round(t, 3), cuoi=round(t + d, 3), tu=tu, sai=round(c["loi_"], 3))); sai.append(c["loi_"])
                if c["loi_"] > .16: bao.append(f"  nghe lại {b} {m} câu {len(M) - 1} ({c['loi_']:.0%}): {q['loi']} | máy nghe: {c['nghe']}")
                ng = int(q["nghi"] * SR); A += [c["x"], np.zeros(ng, np.float32)]; t += d + ng / SR
            os.makedirs(f"{RA}/{b}/{m}", exist_ok=True); sf.write(f"{RA}/{b}/{m}/loi.wav", np.concatenate(A), SR); json.dump(dict(cau=M, tong=round(t, 3)), open(f"{RA}/{b}/{m}/moc.json", "w"), ensure_ascii=False); tong += t
        print("=== %s: %.1f phút, %d câu, lệch trung bình %.1f%%, %d câu nên nghe lại" % (b, tong / 60, len(sai), 100 * np.mean(sai), len(bao)), flush=True); print("\n".join(bao[:40]), flush=True)
