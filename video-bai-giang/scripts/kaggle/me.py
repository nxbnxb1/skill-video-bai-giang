"""Làm trọn một mẻ nhiều bài trong MỘT lần gửi lên Kaggle: python me.py me-b10-b12 b14=giong-b14 b10 b12 [--theo]
Bài ghi kèm "=lượt giọng" thì dùng giọng có sẵn; "b05+lượt giọng" thì lấy lại câu cũ của lượt đó, chỉ đọc mới câu đã đổi lời; bài khác được tạo giọng trên GPU ngay trong lượt này. Vừa tạo giọng bài sau vừa dựng bài trước.
Kết quả trong thư mục dự án: video/, muc-luc/, và .tam/kt3/<bài>/ (ảnh từng câu, báo cáo hình, báo cáo tiếng). Bài nào hỏng thì in dòng "HỎNG bNN: ...", các bài khác vẫn lấy về."""
from day_len import *
import shutil
theo = "--theo" in sys.argv; a = [x for x in sys.argv[1:] if x not in ("--theo", "--bo-qua-soat")]; ten = f"{TT}-{a[0]}"; V = dict((x.split("+")[0].split("=") + [""])[:2] for x in a[1:]); CU = dict(x.split("+") for x in a[1:] if "+" in x); bai = list(V); W = DU_AN
CHAY = r'''import threading, queue, re, traceback
CO, CAN, CU = @CO@, @CAN@, @CU@; HANG, HONG, BC = queue.Queue(), {}, []; [HANG.put(b) for b in CO]
for d in ("video", "kt", "moc", "giong"): os.makedirs(G + "/" + d, exist_ok=True)
FFP = sh(f"{PV} -c 'import imageio_ffmpeg as f; print(f.get_ffmpeg_exe())'").stdout.strip(); os.environ["FFP"] = FFP


def lam_giong():
    """Tạo giọng lần lượt từng bài trên GPU, xong bài nào thì chuyển ngay sang khâu dựng."""
    xong = set()
    try:
        R = "/tmp/gi"; os.makedirs(R, exist_ok=True); E = dict(os.environ, UV_PYTHON_INSTALL_DIR=R + "/py", HF_HOME=R + "/hf")
        def shg(c, bat=True):
            q = subprocess.run(c, shell=True, capture_output=True, text=True, env=E)
            if q.returncode and bat: raise RuntimeError(c + "\n" + (q.stdout + q.stderr)[-2500:])
            return q
        print(shg("nvidia-smi --query-gpu=name,memory.total --format=csv,noheader", False).stdout)
        shg("pip install -q uv"); shg(f"uv venv -q --clear --python 3.11 {R}/ve"); shg(f"uv pip install -q --python {R}/ve/bin/python 'vieneu[cuda]==3.9.1' faster-whisper soundfile soxr"); PG = R + "/ve/bin/python"
        E["LD_LIBRARY_PATH"] = ":".join(shg(f"find {R}/ve/lib -path '*nvidia*' -name lib -type d", False).stdout.split() + [E.get("LD_LIBRARY_PATH", "")]); E["FFMPEG"] = shutil.which("ffmpeg") or "ffmpeg"
        print("[%4.0fs] cài xong bộ đọc" % (time.time() - t0), flush=True)
        for b in CAN:
            q = subprocess.run([PG, "-u", "/tmp/ma/chung/giong_moi.py", "/tmp/ma", G + "/giong", b] + [x for d in (glob.glob(f"/kaggle/input/**/@TT@-{CU[b]}", recursive=True) if b in CU else []) for x in ("--cu", d)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=E); BC.append(q.stdout)
            if q.returncode or not glob.glob(f"{G}/giong/{b}/*/moc.json"): HONG[b] = "giọng: " + q.stdout[-1800:]; xong.add(b); continue
            for f in glob.glob(f"{G}/giong/{b}/*/moc.json"): d = f"{G}/moc/{b}/" + f.split("/")[-2]; os.makedirs(d, exist_ok=True); shutil.copy(f, d)
            print("[%4.0fs] %s có giọng" % (time.time() - t0, b), flush=True); xong.add(b); HANG.put(b)
    except Exception:
        for b in CAN:
            if b not in xong: HONG[b] = "giọng: " + traceback.format_exc()[-1800:]
    finally: HANG.put(None)


open("/tmp/ghep.py", "w").write("""
import sys, glob, json, os
from PIL import Image
lam, bai, ra = sys.argv[1:4]; F = [f for m in json.load(open(bai + "/bai.json"))["canh"] for f in sorted(glob.glob(f"{lam}/{m}/a_*.jpg"))]
for i in range(0, len(F), 12):
    o = Image.new("RGB", (1920, 4 * 362), "#444")
    for k, f in enumerate(F[i:i + 12]): o.paste(Image.open(f).resize((638, 359), Image.LANCZOS), ((k % 3) * 640, (k // 3) * 362))
    o.save("%s/%02d.jpg" % (ra, i // 12 + 1), quality=84)
""")


def dung(b):
    ng = [f"{G}/giong/{b}"] if b in CAN else glob.glob(f"/kaggle/input/**/giong/{b}", recursive=True); assert ng, "chưa có giọng"
    lam = "/tmp/lam/" + b; shutil.copytree(ng[-1], lam, dirs_exist_ok=True); so = json.load(open(f"/tmp/ma/{b}/bai.json"))["ten"]
    q = subprocess.run([PV, "-u", "-B", "/tmp/ma/chung/dung_bai_moi.py", "/tmp/ma/" + b, lam, f"{G}/video/{so}.mp4"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True); print(q.stdout[-1500:], flush=True)
    if q.returncode: raise RuntimeError(q.stdout[-1800:])
    d = f"{G}/kt/{b}"; os.makedirs(d, exist_ok=True); sh(f"{PV} /tmp/ghep.py {lam} /tmp/ma/{b} {d}"); shutil.copy(lam + "/bao-cao.txt", d); print("[%4.0fs] %s dựng xong" % (time.time() - t0, b), flush=True)


T = threading.Thread(target=lam_giong) if CAN else None
T.start() if T else HANG.put(None)
XONG = []
while True:
    b = HANG.get()
    if b is None: break
    try: dung(b); XONG.append(b)
    except Exception: HONG[b] = "dựng: " + traceback.format_exc()[-1800:]
# cho máy nghe đoạn đầu của từng cảnh trong tệp video cuối cùng, so với lời giảng của đúng cảnh đó
try:
    sh("pip install -q faster-whisper"); import unicodedata, numpy as np; from faster_whisper import WhisperModel; tai = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4)
    chu_ = lambda s: re.sub(r"[^\w\s]", " ", unicodedata.normalize("NFC", s).lower()).split()
    for b in XONG:
        bj = json.load(open(f"/tmp/ma/{b}/bai.json")); f = f"{G}/video/{bj['ten']}.mp4"; t = 0.; xau = []
        for m in bj["canh"]:
            q = json.load(open(f"/tmp/lam/{b}/{m}/moc.json")); a = q["cau"][0]["dau"]; x = subprocess.run([FFP, "-loglevel", "error", "-ss", str(t + a), "-t", "7", "-i", f, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
            h = chu_(" ".join(s.text for s in tai.transcribe(np.frombuffer(x, np.float32), language="vi", beam_size=1)[0])); c = set(chu_(" ".join(k["loi"] for k in q["cau"][:3]))); d = sum(w in c for w in h) / max(len(h), 1)
            if d < .5: xau.append((m, round(d, 2), " ".join(h)[:80]))
            t += round(q["tong"] * 30) / 30
        print("TIẾNG KHỚP HÌNH", b, ":", "cả", len(bj["canh"]), "cảnh đều khớp" if not xau else f"cảnh, cần nghe lại {xau}", flush=True); open(f"{G}/kt/{b}/tieng.txt", "w").write(str(xau) if xau else "khớp")
except Exception as e: print("không nghe kiểm được:", repr(e)[:300])
open(G + "/moc/bao-cao.txt", "w").write("\n".join(BC)); json.dump(HONG, open(G + "/hong.json", "w"), ensure_ascii=False); print("HỎNG:", HONG)
shutil.make_archive(G + "/kiem-tra", "zip", G + "/kt"); shutil.rmtree(G + "/kt")'''.replace("@CO@", repr([b for b in bai if V[b]])).replace("@CAN@", repr([b for b in bai if not V[b]])).replace("@CU@", repr(CU)).replace("@TT@", TT)


def nhan(D):
    """Đưa kết quả của mẻ về đúng chỗ, bản cũ chuyển sang ban-cu/."""
    hong = json.load(open(D + "/hong.json")); rac = W + "/ban-cu"; [os.makedirs(d, exist_ok=True) for d in (rac, W + "/video", W + "/muc-luc", S + "/kt3")]
    bc = open(D + "/moc/bao-cao.txt").read() if os.path.exists(D + "/moc/bao-cao.txt") else ""; print("\n".join(d for d in bc.splitlines() if d.startswith(("===", "  nghe lại"))))
    if os.path.exists(D + "/kiem-tra.zip"): shutil.unpack_archive(D + "/kiem-tra.zip", S + "/kt3"); os.remove(D + "/kiem-tra.zip")
    for b in bai:
        so = json.load(open(f"{DU_AN}/{b}/bai.json"))["ten"]; f = f"{D}/video/{so}.mp4"
        if b in hong or not os.path.exists(f): print(f"HỎNG {b}:", hong.get(b, "không thấy video")[-900:].replace("\n", " / ")); continue
        cu = f"{W}/video/{so}.mp4"
        if os.path.exists(cu) and not os.path.exists(f"{rac}/{so}.mp4"): shutil.move(cu, f"{rac}/{so}.mp4")
        shutil.move(f, cu); shutil.move(f[:-4] + ".txt", f"{W}/muc-luc/{so}-muc-luc.txt"); k = f"{S}/kt3/{b}/"; doc = lambda t: open(k + t).read() if os.path.exists(k + t) else ""
        print(f"VIDEO {b}: video/{so}.mp4", "%.0f MB" % (os.path.getsize(cu) / 1e6), "| báo cáo:", doc("bao-cao.txt").replace("\n", " ; ") or "không có lỗi", "| tiếng:", doc("tieng.txt") or "chưa nghe")


if __name__ == "__main__":
    if not theo: soat_truoc([b for b in bai if not V[b]])
    ma = ma_cu(ten) if theo else day(ten, [O_CHUNG, O_MOI_TRUONG, o_ma(bai), CHAY], [MT] + sorted({f"{TK}/{TT}-{v}" for v in list(V.values()) + list(CU.values()) if v}), gpu=not all(V.values()), nho_gpu=False, cho=300)
    D = f"{S}/ra/{ten}"; lay(ten, ma, D, r"^(video/.*|kiem-tra\.zip|hong\.json|moc/bao-cao\.txt)$", han=6 * 3600, nhip=20); nhan(D)
