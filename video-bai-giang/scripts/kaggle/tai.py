"""Tải kết quả một notebook Kaggle, đứt mạng hay máy ngủ thì tải tiếp từ chỗ dở (chạy bằng Python có gói kaggle):
python tai.py <chủ>/<notebook> <thư mục> <biểu thức tên tệp>"""
import os, re, signal, subprocess, sys, time
from kaggle.api.kaggle_api_extended import KaggleApi, ApiListKernelSessionOutputRequest

ker, D, mau = sys.argv[1], os.path.realpath(sys.argv[2]), re.compile(sys.argv[3]); chu, ten = ker.split("/"); os.makedirs(D, exist_ok=True)


def het_gio(*a): raise TimeoutError("Kaggle không trả lời")


signal.signal(signal.SIGALRM, het_gio)


def liet_ke():
    api = KaggleApi(); api.authenticate(); ra, tok = [], None
    with api.build_kaggle_client() as k:
        while True:
            q = ApiListKernelSessionOutputRequest(); q.user_name, q.kernel_slug = chu, ten; api._set_paging(q, 200, tok); r = k.kernels.kernels_api_client.list_kernel_session_output(q)
            ra += [(f.file_name, f.url) for f in r.files or []]; tok = r.next_page_token
            if not tok: return ra


def do_dai(url):
    """Cỡ tệp thật: xin đúng một byte đầu rồi đọc tổng cỡ trong phần đầu trả lời (địa chỉ này không cho hỏi kiểu HEAD)."""
    r = subprocess.run(["curl", "-sL", "-m", "40", "-r", "0-0", "-D", "-", "-o", "/dev/null", url], capture_output=True, text=True).stdout
    L = re.findall(r"(?im)^content-range:\s*bytes \d+-\d+/(\d+)", r); return int(L[-1]) if L else None


t0 = time.time(); xong = set()
while time.time() - t0 < 6 * 3600:
    try: signal.alarm(90); F = [(n, u) for n, u in liet_ke() if mau.search(n)]; signal.alarm(0)          # địa chỉ tải có hạn dùng nên mỗi vòng xin lại
    except Exception as e: signal.alarm(0); print("chưa hỏi được danh sách:", repr(e)[:120], flush=True); time.sleep(20); continue
    con = [x for x in F if x[0] not in xong]
    if F and not con: break
    for n, u in sorted(con, key=lambda x: (x[0].endswith(".mp4"), con.index(x))):          # tệp nhỏ trước, video sau
        f = os.path.realpath(f"{D}/{n}")
        if not f.startswith(D + os.sep): raise ValueError("tên tệp lạ: " + n)
        os.makedirs(os.path.dirname(f), exist_ok=True); tam = f + ".dang-tai"; can = do_dai(u)
        if can and os.path.exists(f) and os.path.getsize(f) == can: xong.add(n); continue
        if os.path.exists(f) and not os.path.exists(tam) and can and os.path.getsize(f) < can and n.endswith(".mp4"): os.replace(f, tam)     # tệp dở của công cụ cũ
        if can and os.path.exists(tam) and os.path.getsize(tam) > can: os.remove(tam)
        if not can and os.path.exists(tam): os.remove(tam)          # không biết cỡ thì không dám nối
        q = subprocess.run(["curl", "-sSL", "-C", "-", "-o", tam, "--connect-timeout", "20", "--speed-limit", "800", "--speed-time", "45", "--retry", "4", "--retry-delay", "3", u], capture_output=True, text=True)
        co = os.path.getsize(tam) if os.path.exists(tam) else 0
        if (can and co == can) or (not can and q.returncode == 0): os.replace(tam, f); xong.add(n); print("%s %.1f MB" % (n, co / 1e6), flush=True) if co > 3e6 else None
        elif co > 3e6: print("  %s mới được %.0f/%.0f MB, tải tiếp" % (n, co / 1e6, (can or 0) / 1e6), flush=True)
    time.sleep(2)
else: sys.exit("quá hạn tải " + ker)
