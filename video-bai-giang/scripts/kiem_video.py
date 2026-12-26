"""Kiểm mọi tệp trong video/ của dự án: Full HD, có tiếng, độ dài khớp mục lục, chia chương, âm lượng, đoạn lặng dài.
python kiem_video.py [tên video ...]     (cần ffmpeg, hoặc gói imageio-ffmpeg)"""
import glob, os, re, shutil, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "chung"))
from cauhinh import DU_AN
W = DU_AN or os.getcwd(); FF = shutil.which("ffmpeg")
if not FF:
    try: import imageio_ffmpeg; FF = imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError: sys.exit("cần ffmpeg (hoặc: pip install imageio-ffmpeg)")
for ten in sys.argv[1:] or sorted(os.path.basename(f)[:-4] for f in glob.glob(W + "/video/*.mp4")):
    f = f"{W}/video/{ten}.mp4"
    if not os.path.exists(f): print(ten, "THIẾU TỆP"); continue
    t = subprocess.run([FF, "-hide_banner", "-i", f], capture_output=True, text=True).stderr
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", t); d = int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3]); ch = len(re.findall(r"Chapter #", t))
    q = subprocess.run([FF, "-hide_banner", "-nostats", "-i", f, "-vn", "-af", "silencedetect=n=-50dB:d=3.2,volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr
    tb = re.search(r"mean_volume: (\S+)", q); im = re.findall(r"silence_duration: ([\d.]+)", q)
    p = f"{W}/muc-luc/{ten}-muc-luc.txt"; dm = re.search(r"(\d+):(\d+)\s*$", open(p, encoding="utf-8").readline()) if os.path.exists(p) else None
    lech = abs(int(dm[1]) * 60 + int(dm[2]) - d) if dm else None
    loi = [x for x, k in (("không Full HD", "1920x1080" not in t), ("không có tiếng", "Audio:" not in t), ("thiếu mục lục", lech is None), ("mục lục lệch %.0f giây" % (lech or 0), (lech or 0) > 2), ("không chia chương", ch < 2), ("lặng %s giây" % im, bool(im))) if k]
    print("%s  %d:%02d  %.0f MB  %d chương  %s dB  %s" % (ten, d // 60, d % 60, os.path.getsize(f) / 1e6, ch, tb[1] if tb else "?", "; ".join(loi) or "đạt"), flush=True)
