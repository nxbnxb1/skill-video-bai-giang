"""Phần dùng chung để đẩy việc lên Kaggle và lấy kết quả về (notebook riêng tư)."""
import base64, io, json, os, re, subprocess, sys, textwrap, time, uuid, zipfile
G = os.path.dirname(os.path.abspath(__file__)); GOC = os.path.dirname(G); sys.path.insert(0, GOC + "/chung")
from cauhinh import CH, DU_AN
if not DU_AN: sys.exit("Không thấy cau-hinh.json. Đứng trong thư mục dự án rồi chạy, hoặc đặt biến VBG_DU_AN.")
TK, TT = os.environ.get("VBG_TAI_KHOAN") or CH["tai_khoan"], CH["tien_to"]
if not TK: sys.exit('Chưa có tên người dùng Kaggle: ghi vào "tai_khoan" trong cau-hinh.json.')
S = os.environ.get("VBG_TAM") or DU_AN + "/.tam"          # đồ tạm: notebook đã đẩy, ảnh xem thử, tệp đang tải
KG = [sys.executable, "-m", "kaggle.cli"]; MT = CH["moi_truong"] or f"{TK}/{TT}-moi-truong"
O_CHUNG = '''import os, subprocess, time, glob, shutil, sys, json, base64, io, zipfile
from concurrent.futures import ThreadPoolExecutor
t0 = time.time(); G = "/kaggle/working"
def sh(c, bat=True, im=True):
    q = subprocess.run(c, shell=True, capture_output=True, text=True)
    if q.returncode and bat: raise RuntimeError(c + "\\n" + (q.stdout + q.stderr)[-3000:])
    if not im: print("[%4.0fs] %s -> %d" % (time.time() - t0, c[:120], q.returncode), flush=True)
    return q
os.environ.update(MPLBACKEND="Agg", PYTHONWARNINGS="ignore", PYTHONUTF8="1", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
'''
O_MOI_TRUONG = '''goi = sorted(glob.glob("/kaggle/input/**/mt.tar.*", recursive=True)); assert goi, "không thấy gói môi trường"
if not os.path.exists("/tmp/mt/ve"): sh(("tar -I pigz" if goi[-1].endswith("gz") else "tar -I zstd") + " -xf %s -C /tmp" % goi[-1])
os.environ["PATH"] = "/tmp/mt/tl/bin/x86_64-linux:" + os.environ["PATH"]; PV = "/tmp/mt/ve/bin/python"
thieu = sh("ldd /tmp/mt/ve/lib/python3.12/site-packages/cairo/*.so /tmp/mt/ve/lib/python3.12/site-packages/manimpango/*.so | grep 'not found' | sort -u", False).stdout
if thieu: print("cài thêm:", thieu.split()[0]); sh("apt-get update -qq; apt-get install -y -qq libcairo2 libpango-1.0-0 libpangocairo-1.0-0 libpangoft2-1.0-0 fontconfig", False)
print("môi trường sẵn sàng sau %.0fs" % (time.time() - t0), flush=True)
'''


def soat_truoc(bai):
    """Chặn lượt tạo giọng khi bài chưa qua bước tra phát âm, soát mạch và nguồn: sửa lời sau khi có giọng thì phải đọc lại. Bỏ qua bằng --bo-qua-soat."""
    if "--bo-qua-soat" in sys.argv: return
    hong = []
    for b in bai:
        for t in ("kiem.py", "phat_am.py", "soat_mach.py"):
            chay = lambda *a: subprocess.run([sys.executable, "-B", f"{GOC}/chung/{t}", f"{DU_AN}/{b}", *a], capture_output=True, text=True)
            r = chay()
            if t == "phat_am.py" and r.returncode and "chưa tra" in r.stdout: r = chay("--tra")          # tự tra; từ nào không có phiên âm thì đọc như bình thường
            ra = r.stdout + r.stderr[-800:]
            if r.returncode or t == "kiem.py" and "Kịch bản đạt." not in ra: hong.append(f"== {b}, {t}:\n{ra[-2500:]}")
    if hong: sys.exit("Chưa tạo giọng vì bài chưa qua các bước soát:\n" + "\n".join(hong))


def goi_ma(bai, them=()):
    """Nén mã chung và mã các bài thành chuỗi để nhúng vào notebook."""
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.write(DU_AN + "/cau-hinh.json", "cau-hinh.json")
        if os.path.exists(DU_AN + "/phat-am.json"): z.write(DU_AN + "/phat-am.json", "phat-am.json")
        for g, d in [(GOC, "chung")] + [(DU_AN, b) for b in bai]:
            if not os.path.isdir(f"{g}/{d}"): sys.exit(f"không thấy thư mục {g}/{d}")
            for r, _, fs in os.walk(f"{g}/{d}"):
                for f in sorted(fs):
                    if f.endswith((".py", ".json", ".svg", ".npz", ".png", ".txt")) and "__pycache__" not in r:
                        p = os.path.join(r, f); z.write(p, os.path.relpath(p, g))
        for p, ten in them:
            z.write(p, ten)
    return "\n".join(textwrap.wrap(base64.b64encode(b.getvalue()).decode(), 160))


def o_ma(bai, them=()):
    return 'GOI = """\n' + goi_ma(bai, them) + '\n"""\nzipfile.ZipFile(io.BytesIO(base64.b64decode(GOI))).extractall("/tmp/ma"); print(sorted(os.listdir("/tmp/ma")))'


def kg(*a, gio=150):
    """Gọi công cụ Kaggle, mạng treo quá `gio` giây thì bỏ để vòng sau hỏi lại."""
    try: return subprocess.run([*KG, *a], capture_output=True, text=True, timeout=gio)
    except subprocess.TimeoutExpired: return subprocess.CompletedProcess(a, 1, "", "timed out")


def day(ten, *a, **k):
    """Đẩy một lượt và ghi lại là đã đẩy, để đứt giữa chừng thì biết nên nối lại hay gửi mới."""
    m = _day(ten, *a, **k); open(f"{S}/day/{ten}/da-day.txt", "w").write(m); return m


def da_day(ten):
    f = f"{S}/day/{ten}/da-day.txt"; return os.path.exists(f) and open(f).read() == ma_cu(ten)


def _day(ten, o, nguon=(), gpu=False, cho=40, im=False, nho_gpu=True):
    """Đẩy notebook gồm các ô mã `o`. Hết chỗ chạy thì đợi rồi thử lại (tối đa `cho` lần, mỗi lần 45 giây). Trả về mã lần chạy."""
    ma_chay = uuid.uuid4().hex[:12]
    o = list(o) + [f'open("/kaggle/working/lan_chay.txt", "w").write("{ma_chay}"); print("HET", "%.0fs" % (time.time() - t0))']
    for q in o: compile(q, ten, "exec")
    nb = dict(cells=[dict(cell_type="code", metadata={"trusted": True}, execution_count=None, outputs=[], source=q.strip().splitlines(keepends=True), id=f"o{i}") for i, q in enumerate(o)],
              nbformat=4, nbformat_minor=5, metadata=dict(kernelspec=dict(display_name="Python 3", language="python", name="python3"), language_info=dict(name="python")))
    D = f"{S}/day/{ten}"; os.makedirs(D, exist_ok=True); json.dump(nb, open(D + "/nb.ipynb", "w"), ensure_ascii=False)
    nang = os.path.getsize(D + "/nb.ipynb") / 1e6
    if nang > .98: sys.exit(f"notebook nặng {nang:.2f} MB, Kaggle chỉ nhận khoảng 1 MB: thu nhỏ ảnh trong thư mục bài (giảm số màu, giảm cỡ)")
    json.dump(dict(id=f"{TK}/{ten}", title=ten.replace("-", " "), code_file="nb.ipynb", language="python", kernel_type="notebook", is_private=True, enable_gpu=gpu, enable_internet=True,
                   dataset_sources=[], competition_sources=[], kernel_sources=list(nguon), model_sources=[]), open(D + "/kernel-metadata.json", "w"))
    for lan in range(cho):
        r = subprocess.run([*KG, "kernels", "push", "-p", D] + (["--accelerator", "NvidiaTeslaT4"] if gpu else []), capture_output=True, text=True); s = r.stdout + r.stderr
        if "successfully" in s:
            if not im: print(f"đã đẩy {ten}", flush=True)
            return ma_chay
        if "Maximum" in s and not gpu and nho_gpu:          # hết chỗ CPU thì mượn máy GPU đang rảnh
            meta = json.load(open(D + "/kernel-metadata.json")); meta["enable_gpu"] = True; json.dump(meta, open(D + "/kernel-metadata.json", "w"))
            r = subprocess.run([*KG, "kernels", "push", "-p", D, "--accelerator", "NvidiaTeslaT4"], capture_output=True, text=True); s = r.stdout + r.stderr
            if "successfully" in s:
                if not im: print(f"đã đẩy {ten} (máy GPU)", flush=True)
                return ma_chay
            meta["enable_gpu"] = False; json.dump(meta, open(D + "/kernel-metadata.json", "w"))
        if re.search(r"\b40[0134]\b|too large|must be|not valid|invalid", s) and "Maximum" not in s: raise RuntimeError("Kaggle từ chối: " + s[-600:])
        if "Maximum" not in s and "429" not in s and "rate limited" not in s:          # trả lời lạ (mạng chập chờn): có khi vẫn đã nhận, hỏi lại trước khi gửi lần nữa
            time.sleep(12); q = kg("kernels", "status", f"{TK}/{ten}").stdout
            if "RUNNING" in q or "QUEUED" in q:
                if not im: print(f"đã đẩy {ten} (Kaggle trả lời lỗi nhưng đã nhận)", flush=True)
                return ma_chay
        if lan == 0 and not im: print("Kaggle đang kín chỗ, đợi tới lượt...", flush=True)
        time.sleep(45)
    raise RuntimeError("đợi mãi không có chỗ trống trên Kaggle")


def ma_cu(ten):
    """Mã của lượt đã đẩy gần nhất, để nối lại việc theo dõi."""
    return re.search(r'write\("(\w+)"\)', "".join(json.load(open(f"{S}/day/{ten}/nb.ipynb"))["cells"][-1]["source"])).group(1)


def nhat_ky(ten, duoi=3500):
    s = kg("kernels", "logs", f"{TK}/{ten}").stdout
    if "Ã" in s or "áº" in s: s = s.encode("latin1", errors="ignore").decode("utf-8", errors="ignore")
    return s[-duoi:]


def lay(ten, ma_chay, dich, mau, han=3600, nhip=12):
    """Đợi lần chạy `ma_chay` xong rồi tải các tệp khớp biểu thức `mau` về `dich`."""
    os.makedirs(dich, exist_ok=True); da, moc = 0., time.time()
    while da < han:
        time.sleep(nhip); da += min(time.time() - moc, 300); moc = time.time()          # máy ngủ thì không tính vào hạn đợi
        q = kg("kernels", "status", f"{TK}/{ten}"); s = q.stdout
        if "ModuleNotFoundError" in s + q.stderr: raise RuntimeError("công cụ Kaggle trên máy bị hỏng, cần cài lại:\n" + (s + q.stderr)[-300:])          # đừng đợi mù
        if "ERROR" in s or "CANCEL" in s:
            time.sleep(6)
            s = kg("kernels", "status", f"{TK}/{ten}").stdout
            if "ERROR" in s or "CANCEL" in s: raise RuntimeError(f"{ten} lỗi trên Kaggle:\n" + nhat_ky(ten))
        if "COMPLETE" in s:
            f = dich + "/lan_chay.txt"
            if os.path.exists(f): os.remove(f)
            kg("kernels", "output", f"{TK}/{ten}", "-p", dich, "-o", "--file-pattern", r"^(lan_chay\.txt)$")
            if os.path.exists(f) and open(f).read().strip() == ma_chay:
                if not mau or not subprocess.run([sys.executable, "-B", G + "/tai.py", f"{TK}/{ten}", dich, mau]).returncode: return dich          # tải tiếp được khi mạng chậm, máy ngủ; hỏng thì vòng sau tải lại
    raise RuntimeError(f"quá hạn đợi {ten}")
