"""Dựng một cảnh: python chay_canh.py <tệp cảnh>. Biến môi trường: MA, LAM, BAI, RA (tệp mp4), XEM=1 để chụp thử, MEDIA."""
import importlib.util, inspect, os, sys
p = os.path.abspath(sys.argv[1])
if not os.path.exists(p): p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "canh_bang.py")      # cảnh vẽ bằng lệnh trong kichban.py
sys.path[:0] = [os.path.dirname(p), os.path.dirname(os.path.abspath(__file__))]
from giang import Canh
spec = importlib.util.spec_from_file_location("canh_" + os.environ["MA"], p)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
L = [c for c in vars(mod).values() if inspect.isclass(c) and issubclass(c, Canh) and c.__module__ == mod.__name__]
assert L, "không thấy lớp cảnh nào dạng class TenCanh(Canh) trong " + p
L[-1]().render()
