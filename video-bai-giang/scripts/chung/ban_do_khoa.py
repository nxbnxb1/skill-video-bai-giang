"""Bản đồ khóa học: sơ đồ các chủ đề, mỗi bài làm sáng phần của mình.
Khai báo một lần trong cau-hinh.json, "ban_do": {"nut": {"dh": ["Đạo hàm", "Derivative", -4, 2, 2.6], ...}, "noi": [["dh", "tp", 0], ...]}
  nút: tên, tên gốc (hoặc ""), tọa độ tâm x (-6..6), y (-2.6..2.7), bề rộng
  nối: 0 đi từ trên xuống; 1 ngang rồi vòng xuống; 2 từ dưới lên; 3 sang phải; 4 nét đứt
Trong hinh.py:  bd = BanDo(); s.play(bd.hien_dan(), run_time=2); s.play(*bd.sang("dh", "tp"))"""
from giang import *
from cauhinh import CH
_BD = CH["ban_do"] or {}
NUT, CANH_NOI = _BD.get("nut", {}), _BD.get("noi", [])


class BanDo(VGroup):
    def __init__(self, them=None):
        super().__init__()
        if not NUT and not them: raise ValueError("chưa khai báo ban_do trong cau-hinh.json")
        self.nut, self.canh = {}, {}
        for k, (a, b, x, y, w) in {**NUT, **(them or {})}.items():
            t = VGroup(chu(a, co=29, dam=True), chu(b, co=25, mau=XAM, nghieng=True)).arrange(DOWN, buff=.05) if b else chu(a, co=28, dam=True)
            h = hop(t, rong=w, cao=.84 if b else .56, mau="#7D97AD", nen=.06)
            self.nut[k] = h.move_to([x, y, 0])
        for a, b, kieu in CANH_NOI:
            p, q = self.nut[a], self.nut[b]
            k = dict(mau="#7D97AD", day=3, mui=.15, ho=.03)
            if kieu == 0: e = noi(p, q, tu=DOWN, toi=UP, gay="doc", **k)
            elif kieu == 1:
                u, v = p.get_right(), q.get_left(); e = mui_ten(u, [v[0] - .22, u[1], 0], [v[0] - .22, v[1], 0], v, mau=k["mau"], day=3, mui=.15)
            elif kieu == 2: e = noi(p, q, tu=UP, toi=DOWN, gay="doc", **k)
            elif kieu == 3: e = noi(p, q, tu=RIGHT, toi=LEFT, gay="ngang", **k)
            else: e = noi(p, q, dut=True, **k)
            self.canh[a, b] = e
        self.add(*self.canh.values(), *self.nut.values())

    def hien_dan(self):
        """Hoạt hình vẽ dần từ gốc xuống lá."""
        return LaggedStart(*[FadeIn(self.nut[k], shift=DOWN * .1) for k in self.nut], *[FadeIn(e) for e in self.canh.values()], lag_ratio=.06)

    def sang(self, *ma, mau=VANG, mo=.32):
        """Danh sách hoạt hình: làm sáng các nút `ma` và đường nối giữa chúng, làm mờ phần còn lại."""
        a = []
        for k, h in self.nut.items():
            s = k in ma
            a.append(h.o.animate.set_stroke(mau if s else "#7D97AD", 5.5 if s else 3, 1 if s else mo).set_fill(pha(VET, .55) if s else O_PHU, 1))
            a.append(h.chu.animate.set_opacity(1 if s else mo))
        for (p, q), e in self.canh.items():
            s = p in ma and q in ma
            a.append(e.animate.set_color(mau if s else "#7D97AD").set_opacity(1 if s else mo))
        return a
