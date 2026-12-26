"""Đọc kịch bản một bài ra JSON: python kb.py <thư mục bài>. Mỗi câu có: loi (phụ đề), nghi, hinh, V (các cách đọc, từng từ ngăn bằng ký tự SEP)."""
import itertools, json, os, re, subprocess, sys

G = os.path.dirname(os.path.abspath(__file__))


def nap(bai):
    """Gọi trong tiến trình riêng vì mỗi bài được phép sửa bảng cách đọc."""
    r = subprocess.run([sys.executable, "-B", G + "/kb.py", bai], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError("Kịch bản lỗi: " + bai + "\n" + r.stderr[-1500:])
    return json.loads(r.stdout)


def cach_doc(s, doc, toi_da=6):
    from doc_kh import SEP
    khoa = [k for k in sorted(doc, key=len, reverse=True)]
    co = []
    for k in khoa:
        pt = re.compile(r"(?<![\w-])" + "([ %s]+)".join(map(re.escape, k.split(" "))).replace("%s", SEP) + r"(?![\w-])")
        if pt.search(s) and not any(k in q for q, _ in co):
            co.append((k, pt))
    L = [[doc[k]] if isinstance(doc[k], str) else list(doc[k]) for k, _ in co]
    ra = []
    for c in itertools.islice(itertools.product(*L), toi_da):
        q = s
        for (k, pt), r in zip(co, c):
            q = pt.sub(lambda m: r + "".join(ch for g in m.groups() for ch in g if ch == SEP), q)
        if q not in ra:
            ra.append(q)
    return ra or [s]


if __name__ == "__main__":
    bai = os.path.abspath(sys.argv[1])
    sys.path[:0] = [bai, G]
    import kichban as k
    from doc import DOC
    from doc_kh import cau, loi_doc
    ra = {}
    for ma, L in k.K.items():
        ra[ma] = []
        for q in L:
            q = cau(q)
            ra[ma].append(dict(loi=q["loi"], nghi=q["nghi"], hinh=q["hinh"], rieng=bool(q["doc"]), V=cach_doc(loi_doc(q), DOC)))
    json.dump(ra, sys.stdout, ensure_ascii=False)
