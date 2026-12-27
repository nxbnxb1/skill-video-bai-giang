"""Lấy riêng lời giảng của một bài mà không chạy phần tính toán, nên không cần numpy. Dùng cho các bước soát chữ (phat_am.py, soat_mach.py)."""
import ast


def _hang(x):
    try: return ast.literal_eval(x)
    except (ValueError, TypeError, SyntaxError): return None


def lay(bai):
    """Trả về ({mã cảnh: [{loi, nghi, doc}]}, bảng cách đọc ghi trong bài, bảng đọc ký hiệu ghi trong bài)."""
    cay = ast.parse(open(bai + "/kichban.py", encoding="utf-8").read()); K, D, T = {}, {}, {}

    def cau(x):
        if isinstance(x, ast.Call) and getattr(x.func, "id", "") == "c" and x.args:
            kw = {k.arg: _hang(k.value) for k in x.keywords if k.arg != "ve"}; so = _hang(x.args[1]) if len(x.args) > 1 else kw.get("nghi")
            return dict(loi=_hang(x.args[0]), nghi=.65 if so is None else float(so), doc=kw.get("doc"))
        v = _hang(x); return dict(loi=v[0], nghi=float(v[1]), doc=None) if isinstance(v, tuple) and len(v) == 2 and isinstance(v[0], str) else None

    def bang(x):
        for k, v in zip(x.keys, x.values):
            m = _hang(k) if k is not None else None
            if isinstance(m, str) and isinstance(v, ast.List): K[m] = [q for q in map(cau, v.elts) if q and q["loi"]]
    for n in ast.walk(cay):
        if isinstance(n, ast.Assign) and isinstance(n.value, ast.Dict) and any(getattr(t, "id", "") == "K" for t in n.targets): bang(n.value)
        elif isinstance(n, ast.Assign) and isinstance(n.value, ast.List) and isinstance(n.targets[0], ast.Subscript) and getattr(n.targets[0].value, "id", "") == "K": K[_hang(n.targets[0].slice)] = [q for q in map(cau, n.value.elts) if q and q["loi"]]
        elif isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "update" and n.args and isinstance(n.args[0], ast.Dict):
            ten = getattr(n.func.value, "id", "")
            if ten == "K": bang(n.args[0])
            elif ten in ("DOC", "TU_RIENG"): (D if ten == "DOC" else T).update({_hang(k): _hang(v) for k, v in zip(n.args[0].keys, n.args[0].values) if _hang(v) is not None})
        elif isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Subscript) and getattr(n.targets[0].value, "id", "") in ("DOC", "TU_RIENG"):
            k, v = _hang(n.targets[0].slice), _hang(n.value)
            if k and v: (D if n.targets[0].value.id == "DOC" else T)[k] = v
    return K, D, T
