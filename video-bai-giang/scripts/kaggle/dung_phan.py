"""Gộp giọng đã chia nhiều phần rồi dựng video, tất cả trên máy thường của Kaggle: python dung_phan.py b01 giong-b01 5 [--theo]   (5 là số phần lúc gọi giong.py --song-song 5)"""
import sys
b, goc, so = [x for x in sys.argv[1:] if x != "--theo"]; PH = [f"{goc}-p{k}" for k in range(int(so))]; theo = "--theo" in sys.argv; sys.argv = [sys.argv[0], "me-" + b, b + "=x"]
import me
GOP = '''sh("pip install -q soundfile soxr"); cu = [d for t in %r for d in glob.glob(f"/kaggle/input/**/{t}", recursive=True)]; print("phần giọng:", cu)
q = subprocess.run([sys.executable, "-u", "/tmp/ma/chung/giong_moi.py", "/tmp/ma", G + "/giong", %r] + [x for d in cu for x in ("--cu", d)], capture_output=True, text=True); print(q.stdout[-6000:], q.stderr[-2000:])
if q.returncode or ", cần đọc 0" not in q.stdout: raise RuntimeError("gộp giọng chưa đủ câu")
os.makedirs(G + "/moc", exist_ok=True)
''' % ([f"{me.TT}-{p}" for p in PH], b)
# giọng nằm ngay trong lượt này, không phải ở lượt khác
CHAY = me.CHAY.replace("ng = [f\"{G}/giong/{b}\"] if b in CAN else", "ng = [f\"{G}/giong/{b}\"] if os.path.isdir(f\"{G}/giong/{b}\") else"); assert CHAY != me.CHAY
CHAY = CHAY.replace('open(G + "/moc/bao-cao.txt", "w").write("\\n".join(BC))', 'open(G + "/moc/bao-cao.txt", "w").write(BAO_GIONG)'); GOP += "BAO_GIONG = q.stdout\n"; assert "BAO_GIONG" in CHAY
ten = f"{me.TT}-me-{b}"
ma = me.ma_cu(ten) if theo else me.day(ten, [me.O_CHUNG, me.O_MOI_TRUONG, me.o_ma([b]), GOP, CHAY], [me.MT] + [f"{me.TK}/{me.TT}-{p}" for p in PH], nho_gpu=False, cho=300)
D = f"{me.S}/ra/{ten}"; me.lay(ten, ma, D, r"^(video/.*|kiem-tra\.zip|hong\.json|moc/bao-cao\.txt)$", han=6 * 3600, nhip=20); me.nhan(D)
