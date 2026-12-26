"""Xem thử hình của một bài trên Kaggle, không tốn máy mình:
  python xem.py b03              -> mọi cảnh
  python xem.py b03 s04 s05      -> vài cảnh (thêm -2, -3... để chạy nhiều lượt song song: python xem.py b03 -2 s10 s11)
Kết quả: <dự án>/.tam/xem/b03/<cảnh>.jpg (mỗi câu một ô, đọc từ trái sang phải) và báo cáo lỗi đè, trễ, đứng yên in ra màn hình."""
import os, sys, shutil
from day_len import *

bai, chon = sys.argv[1], [a for a in sys.argv[2:] if a[0] != "-"]
ten = TT + "-xem-" + bai + "".join(a for a in sys.argv[2:] if a[0] == "-")
chay = '''BAI, CHON = %r, %r
bai, lam = "/tmp/ma/" + BAI, "/tmp/lam"; os.makedirs(G + "/xem", exist_ok=True)
print(sh(f"{PV} -B /tmp/ma/chung/uoc_moi.py {bai} {lam}").stdout.strip())
bj = json.load(open(bai + "/bai.json")); L = [m for m in bj["canh"] if not CHON or m in CHON]; LOI = {}
def mot(m):
    f = f"{bai}/{m}.py"
    s = time.time(); q = subprocess.run([PV, "-B", "/tmp/ma/chung/chay_canh.py", f], capture_output=True, text=True, cwd=bai, env=dict(os.environ, MA=m, LAM=lam, BAI=bai, XEM="1", MEDIA="/tmp/media/" + m))
    LOI[m] = q.stdout.strip() + ("" if q.returncode == 0 else "\\n  ! " + m + " HỎNG:\\n" + "\\n".join(l for l in q.stderr.strip().splitlines() if "Warning" not in l)[-2600:]); print("%%s %%.0fs %%s" %% (m, time.time() - s, "ok" if q.returncode == 0 else "HỎNG"), flush=True)
with ThreadPoolExecutor(4) as P: list(P.map(mot, L))
open("/tmp/ghep.py", "w").write("""
import sys, glob, os
from PIL import Image
lam, ra = sys.argv[1:3]
for m in sys.argv[3:]:
    F = sorted(glob.glob(f"{lam}/{m}/a_*.jpg"))
    if not F: continue
    n = len(F); c = 3; h = (n + c - 1) // c; o = Image.new("RGB", (c * 640, h * 362), "#444")
    for k, f in enumerate(F): o.paste(Image.open(f).resize((638, 359), Image.LANCZOS), ((k %% c) * 640, (k // c) * 362))
    o.save(f"{ra}/{m}.jpg", quality=86)
""")
sh(f"{PV} /tmp/ghep.py {lam} {G}/xem " + " ".join(L))
open("/tmp/trang.py", "w").write("""
import sys, glob, os
from PIL import Image, ImageDraw, ImageFont
lam, ra = sys.argv[1:3]; F = [(m, f) for m in sys.argv[3:] for f in sorted(glob.glob(f"{lam}/{m}/a_*.jpg"))]; ft = ImageFont.truetype(glob.glob("/tmp/mt/fonts/**/BeVietnamPro-Bold.ttf", recursive=True)[0], 15)
os.makedirs(ra, exist_ok=True)
for i in range(0, len(F), 12):
    o = Image.new("RGB", (3 * 520, 4 * 310), "#333"); d = ImageDraw.Draw(o)
    for k, (m, f) in enumerate(F[i:i + 12]):
        x, y = (k %% 3) * 520, (k // 3) * 310; o.paste(Image.open(f).resize((517, 291), Image.LANCZOS), (x, y + 17)); d.text((x + 4, y - 1), f"{m} câu {int(os.path.basename(f)[2:-4])}", fill="#FFD866", font=ft)
    o.save(f"{ra}/{i // 12 + 1:02d}.jpg", quality=88)
""")
sh(f"{PV} /tmp/trang.py {lam} {G}/xem/trang " + " ".join(L))
if CHON:
    os.makedirs(G + "/xem/to", exist_ok=True)
    for m in L:
        for f in glob.glob(f"{lam}/{m}/a_*.jpg"): shutil.copy(f, f"{G}/xem/to/{m}_{os.path.basename(f)[2:]}")
open(G + "/xem/loi.txt", "w").write("\\n".join(LOI[m] for m in L if LOI.get(m, "").strip())); print(open(G + "/xem/loi.txt").read())
shutil.make_archive(G + "/goi", "zip", G + "/xem"); shutil.rmtree(G + "/xem")''' % (bai, chon)
ma = day(ten, [O_CHUNG, O_MOI_TRUONG, o_ma([bai]), chay], [MT], nho_gpu=False)
D = f"{S}/xem/{bai}" + "".join(a for a in sys.argv[2:] if a[0] == "-")
if not chon and os.path.isdir(D): shutil.rmtree(D)
lay(ten, ma, D, r"^goi\.zip$"); shutil.unpack_archive(D + "/goi.zip", D); os.remove(D + "/goi.zip")
T = sorted(os.listdir(D + "/trang")); print("Ảnh gộp, mỗi trang 12 câu:", D + "/trang/", "|", " ".join(T), "| ảnh từng cảnh:", D + "/sNN.jpg")
print(open(D + "/loi.txt").read() or "Không có lỗi nào được báo.")
