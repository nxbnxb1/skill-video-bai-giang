"""Dựng trọn một bài từ giọng có sẵn: python dung_bai_moi.py <thư mục bài> <thư mục lam có moc.json, loi.wav> <tệp mp4 ra> [--luong 4]
Tiếng và hình cùng lấy thứ tự cảnh từ bai.json nên không thể lệch nhau."""
import json, os, re, subprocess, sys, time, wave
from concurrent.futures import ThreadPoolExecutor
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cauhinh import CH
bai, lam, ra = map(os.path.abspath, sys.argv[1:4]); luong = int(sys.argv[sys.argv.index("--luong") + 1]) if "--luong" in sys.argv else 4
G = os.path.dirname(os.path.abspath(__file__)); FF = os.environ.get("FFP", "ffmpeg"); FPS, SR = 30, 48000
bj = json.load(open(bai + "/bai.json", encoding="utf-8")); CANH = list(bj["canh"]); t0 = time.time()
moc = {m: json.load(open(f"{lam}/{m}/moc.json", encoding="utf-8")) for m in CANH}


def mot(a):
    m, xem = a; s = time.time()
    e = dict(os.environ, MA=m, LAM=lam, BAI=bai, RA=f"{lam}/{m}.mp4", MEDIA=f"/tmp/media/{os.path.basename(bai)}/{m}{xem}", FFP=FF)
    if xem: e["XEM"] = "1"
    q = subprocess.run([sys.executable, "-B", G + "/chay_canh.py", f"{bai}/{m}.py"], capture_output=True, text=True, cwd=bai, env=e)
    if q.returncode: return m, "HỎNG " + m + (" (xem thử)" if xem else "") + ":\n" + q.stderr[-2500:]
    print("[%4.0fs] %s%s xong sau %.0fs" % (time.time() - t0, m, " (kiểm tra)" if xem else "", time.time() - s), flush=True)
    return m, q.stdout.strip() if xem else ""


with ThreadPoolExecutor(luong) as P:
    KQ = list(P.map(mot, sorted([(m, x) for m in CANH for x in ("", "x")], key=lambda a: (a[1], -moc[a[0]]["tong"]))))
hong = [s for _, s in KQ if s.startswith("HỎNG")]
if hong: print("\n".join(hong)); sys.exit("có cảnh dựng hỏng")
bao = "\n".join(s for _, s in KQ if s); open(f"{lam}/bao-cao.txt", "w", encoding="utf-8").write(bao); print("BÁO CÁO HÌNH:\n" + (bao or "không có lỗi"), flush=True)
# mỗi cảnh phải dài đúng số khung hình đã định, nếu không tiếng sẽ trôi dần
def so_khung(m):
    q = subprocess.run([FF, "-loglevel", "error", "-i", f"{lam}/{m}.mp4", "-map", "0:v", "-c", "copy", "-f", "framecrc", "-"], capture_output=True, text=True)
    return m, sum(1 for d in q.stdout.splitlines() if d and d[0] != "#")
lech_ = [(m, n, round(moc[m]["tong"] * FPS)) for m, n in map(so_khung, CANH) if n != round(moc[m]["tong"] * FPS)]
assert not lech_, f"số khung hình không khớp tiếng: {lech_}"
# tiếng: ghép theo đúng thứ tự cảnh, mỗi cảnh dài đúng bằng số khung hình của nó
A, t, muc = [], 0., []
for m in CANH:
    w = wave.open(f"{lam}/{m}/loi.wav"); assert w.getframerate() == SR and w.getnchannels() == 1
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768; n = round(moc[m]["tong"] * FPS); k = round(n / FPS * SR)
    A.append(np.r_[x, np.zeros(max(0, k - len(x)), np.float32)][:k]); muc.append((t, m, n / FPS)); t += n / FPS
y = np.concatenate(A); w = wave.open(lam + "/tieng.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
q = subprocess.run([FF, "-hide_banner", "-i", lam + "/tieng.wav", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
d = json.loads(q[q.rindex("{"):q.rindex("}") + 1]); loc = "loudnorm=I=-16:TP=-1.5:LRA=11:linear=true:measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:measured_thresh={input_thresh}:offset={target_offset}".format(**d)
open(lam + "/ds.txt", "w").write("".join(f"file '{lam}/{m}.mp4'\n" for m in CANH))
ten = f"Bài {bj['so']}: {bj['tieu_de']}"
open(lam + "/chuong.txt", "w", encoding="utf-8").write(";FFMETADATA1\ntitle=%s\nartist=%s\n" % (ten, CH["ten_khoa"]) + "".join("[CHAPTER]\nTIMEBASE=1/1000\nSTART=%d\nEND=%d\ntitle=%s\n" % (b * 1000, (b + n) * 1000, re.sub(r"([=;#\\])", r"\\\1", bj["canh"][m]["tieu"])) for b, m, n in muc))
r = subprocess.run([FF, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lam + "/ds.txt", "-i", lam + "/tieng.wav", "-i", lam + "/chuong.txt", "-map", "0:v", "-map", "1:a", "-map_metadata", "2", "-map_chapters", "2", "-c:v", "copy", "-af", loc + ",aresample=48000", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", ra], capture_output=True, text=True)
if r.returncode: sys.exit("ghép lỗi: " + r.stderr[-1500:])
i = subprocess.run([FF, "-hide_banner", "-i", ra], capture_output=True, text=True).stderr; dai = re.search(r"Duration: (\d+):(\d+):([\d.]+)", i); dai = int(dai[1]) * 3600 + int(dai[2]) * 60 + float(dai[3])
assert abs(dai - t) < .3, f"độ dài lệch: {dai} so với {t}"
dong, truoc = [f"{ten} {'(' + bj['tieu_de_goc'] + ')' if bj.get('tieu_de_goc') else ''}  {int(t // 60)}:{int(t % 60):02d}"], None
for b, m, n in muc:
    p = next((q["ten"] for q in bj["phan"] if m in q["canh"]), "")
    if p != truoc: dong.append(f"\n{p}"); truoc = p
    dong.append("  %d:%02d  %s%s" % (b // 60, b % 60, bj["canh"][m]["tieu"], "" if bj["canh"][m].get("loai", "goc") == "goc" else "  (bổ sung)"))
open(ra[:-4] + ".txt", "w", encoding="utf-8").write("\n".join(dong) + "\n")
print("XONG %s: dài %d:%02d, %.0f MB, dựng mất %.1f phút" % (os.path.basename(ra), t // 60, t % 60, os.path.getsize(ra) / 1e6, (time.time() - t0) / 60))
