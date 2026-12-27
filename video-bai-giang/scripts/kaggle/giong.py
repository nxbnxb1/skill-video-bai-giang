"""Tạo giọng đọc trên Kaggle: python giong.py <tên lượt> b03 [b04 ...] [--cu <tên lượt cũ> ...]
  mặc định dùng GPU; --cpu dùng máy thường (không phải xếp hàng, chậm hơn); --cpu --song-song 5 chia câu cho 5 máy thường chạy cùng lúc, lượt thứ k tên <tên lượt>-p<k>, rồi gộp bằng dung_phan.py.
Kết quả nằm lại trên Kaggle (notebook <tiền tố>-<tên lượt>) để khâu dựng dùng; ở máy chỉ tải mốc thời gian (moc.json) và báo cáo."""
from day_len import *
a = sys.argv[1:]; cu = []; theo, may_thuong = "--theo" in a, "--cpu" in a
if "--song-song" in a:
    i = a.index("--song-song"); n = int(a[i + 1]); b = [x for x in a[:i] + a[i + 2:] if x != "--cpu"]; soat_truoc([x for j, x in enumerate(b[1:]) if not x.startswith("--") and b[j] != "--cu"]); P = []; os.makedirs(S, exist_ok=True)
    for k in range(n): P.append(subprocess.Popen([sys.executable, "-B", "-u", __file__, f"{b[0]}-p{k}", *b[1:], "--cpu", "--phan", f"{k}/{n}", "--da-soat"], stdout=open(f"{S}/{b[0]}-p{k}.txt", "w"), stderr=subprocess.STDOUT)); time.sleep(3)
    H = [k for k, p in enumerate(P) if p.wait()]
    for k in range(n): print(f"== phần {k}:", "HỎNG" if k in H else "xong", open(f"{S}/{b[0]}-p{k}.txt").read()[-400:])
    sys.exit(f"hỏng phần {H}: chạy lại riêng phần đó với --cpu --phan k/{n}" if H else 0)
phan = a.pop(a.index("--phan") + 1) if "--phan" in a else ""; da_soat = "--da-soat" in a; a = [x for x in a if x not in ("--theo", "--cpu", "--phan", "--da-soat")]          # --theo: lượt này đã đẩy rồi, chỉ đợi lấy kết quả
while "--cu" in a: i = a.index("--cu"); cu.append(f"{TT}-{a[i + 1]}"); del a[i:i + 2]
ten, bai = f"{TT}-{a[0]}", [x for x in a[1:] if x != "--bo-qua-soat"]
if not (theo or da_soat): soat_truoc(bai)
cai = '''print(sh("nvidia-smi --query-gpu=name,memory.total --format=csv,noheader", False).stdout)
R = "/tmp/gi"; os.makedirs(R, exist_ok=True); os.environ["UV_PYTHON_INSTALL_DIR"] = R + "/py"; os.environ["HF_HOME"] = R + "/hf"; sh("pip install -q uv"); sh(f"uv venv -q --clear --python 3.11 {R}/ve")
q = sh(f"uv pip install -q --python {R}/ve/bin/python 'vieneu[cuda]==3.9.1' faster-whisper soundfile soxr"); PG = R + "/ve/bin/python"; print("cài xong %.0fs" % (time.time() - t0), flush=True)
os.environ["LD_LIBRARY_PATH"] = ":".join(sh(f"find {R}/ve/lib -path '*nvidia*' -name lib -type d", False).stdout.split() + [os.environ.get("LD_LIBRARY_PATH", "")]); os.environ["FFMPEG"] = shutil.which("ffmpeg") or "ffmpeg"
print("rubberband:", "rubberband" in sh("ffmpeg -hide_banner -filters", False).stdout)'''
chay = '''cu = [d for t in %r for d in glob.glob(f"/kaggle/input/**/{t}", recursive=True)]; print("giọng cũ:", cu)
c = [PG, "-u", "/tmp/ma/chung/giong_moi.py", "/tmp/ma", G + "/giong", *%r] + [x for d in cu for x in ("--cu", d)]
q = subprocess.Popen(c, stdout=subprocess.PIPE, stderr=open("/tmp/loi.log", "w"), text=True); L = []
for d in q.stdout: print(d, end="", flush=True); L.append(d)
if q.wait(): raise RuntimeError("tạo giọng lỗi:\\n" + open("/tmp/loi.log").read()[-3500:])
os.makedirs(G + "/moc", exist_ok=True); open(G + "/moc/bao-cao.txt", "w").write("".join(L))
for b in %r:
    for f in glob.glob(f"{G}/giong/{b}/*/moc.json"): d = f"{G}/moc/{b}/" + f.split("/")[-2]; os.makedirs(d, exist_ok=True); shutil.copy(f, d)''' % (cu, bai, bai)
if phan: chay = f'os.environ.update(PHAN="{phan}", LAN="1", VONG="5", LO="20")\n' + chay
ma = ma_cu(ten) if theo else day(ten, [O_CHUNG, o_ma(bai), cai, chay], [f"{TK}/{t}" for t in cu], gpu=not may_thuong, nho_gpu=False, cho=300)
D = f"{S}/moc/{a[0]}"; lay(ten, ma, D, r"^moc/.*", han=36000 if may_thuong else 5400, nhip=20); print(open(D + "/moc/bao-cao.txt").read()[-6000:])
