"""Bài mẫu ngắn: dùng đủ các lệnh vẽ thường gặp. Chép cấu trúc này khi viết bài mới."""
from doc_kh import TU_RIENG, c
from ve import *
import numpy as np

BO_CUC = {"s03": "hinh", "s05": "chia"}
N = np.arange(4, 100)
DA_GIAC = N / 2 * np.sin(2 * np.pi / N)          # diện tích đa giác đều N cạnh nội tiếp hình tròn bán kính 1

K = {
"s01": [
    c("Ai cũng thuộc công thức diện tích hình tròn, nhưng vì sao nó lại đúng?", .9, ve=[THE("hoi", "Vì sao diện tích hình tròn bằng $\\pi r^2$?"), HINH("hinh_tron")]),
    c("Hình chữ nhật thì dễ, vì ta chỉ cần lấy chiều dài nhân chiều rộng.", .7, ve=["chiều dài", CHU("Hình chữ nhật: dài nhân rộng", dau="✓")]),
    c("Còn hình tròn có mép cong, nên không có cạnh nào để nhân cả.", .8, ve=["mép cong", CHU("Hình tròn: không có cạnh thẳng nào", dau="✗")]),
    c("Ý tưởng của bài này là cắt hình tròn ra, rồi xếp lại thành một hình gần giống hình chữ nhật.", 1.1, ve=["cắt hình tròn", THE("ynghia", "Cắt ra, xếp lại thành hình đã biết cách tính")]),
],
"s02": [
    c("Trước hết ta nhắc lại số π, vì nó sẽ xuất hiện trong kết quả.", .7, ve=[THE("nhac", "Số $\\pi$ là một tỉ số, giống nhau ở mọi hình tròn"), HINH("hinh_tron", nhan_r=True)]),
    c("Gọi r là bán kính và C là chu vi, tức là độ dài đi hết một vòng.", .9, ve=["r là bán kính", CHU("$r$: bán kính, $C$: chu vi", dau="•")]),
    c("Số π được định nghĩa là chu vi chia cho đường kính.", 1., ve=[CT("p", r"\pi", "=", r"\frac{C}{2r}", co=60), "chu vi chia", NHAN("p.2", "chu vi chia đường kính")]),
    c("Nhân hai vế với đường kính, ta được chu vi bằng hai lần π nhân bán kính.", 1.1, ve=["ta được", CT("q", "C", "=", r"2\pi r", co=60, khung=True)]),
],
"s03": [
    c("Bây giờ ta cắt hình tròn thành nhiều múi bằng nhau, giống như cắt một chiếc bánh.", .8, ve=[HINH("cat_banh")]),
    c("Một nửa số múi được đặt quay lên, nửa còn lại quay xuống, xen kẽ nhau.", .9, ve=[HINH("xep_mui", giu=True)]),
    c("Hình mới gần giống hình chữ nhật, chỉ có hai mép trên và dưới còn hơi gợn.", .9, ve=["hai mép", HINH("soi_mep", giu=True)]),
    c("Cắt càng nhiều múi thì mép càng thẳng, còn diện tích thì không hề thay đổi.", 1.2, ve=[HINH("nhieu_mui")]),
],
"s04": [
    c("Khi số múi rất lớn, ta chỉ còn phải đọc hai cạnh của hình chữ nhật này.", .8, ve=[THE("nhac", "Cắt và xếp lại không làm đổi diện tích"), HINH("chu_nhat")]),
    c("Chiều cao chính là bán kính r, vì mỗi múi dài đúng một bán kính.", .9, ve=["bán kính r", CHU("Chiều cao: $r$", dau="1")]),
    c("Cạnh dài gồm một nửa số cung tròn, nên nó bằng nửa chu vi.", .9, ve=["nửa chu vi", CHU("Chiều dài: nửa chu vi", dau="2"), CT("d", r"\frac{C}{2}", "=", r"\pi r", co=54)]),
    c("Nhân hai cạnh với nhau, ta được diện tích bằng π nhân r bình phương.", 1.4, ve=["ta được", CT("s", "S", "=", r"\pi r", r"\cdot", "r", "=", r"\pi r^2", co=60, khung=True), "r bình phương", SOI("s.6")]),
    c("Lập luận này là một phép lấy giới hạn: kết quả đúng hẳn khi số múi tăng ra vô cùng.", 1., ve=["giới hạn", THE("nham", "Với số múi hữu hạn, hình xếp lại chỉ gần giống hình chữ nhật")]),
],
"s05": [
    c("Ta thử lại bằng số với hình tròn bán kính 1, nên diện tích phải bằng π.", .8, ve=[THE("vidu", r"Bán kính 1: diện tích phải ra $\pi\approx 3{,}1416$"), TRUC("a", (0, 100), (0, 4), ten_x="số cạnh", ten_y="diện tích", vach_x=[0, 50, 100], vach_y=[0, 1, 2, 3, 4], goc=True), HAM("a", lambda x: np.pi + 0 * x, r"$\pi$", "LA", x=(0, 100), dut=True)]),
    c("Đặt vào trong hình tròn một đa giác đều, rồi tăng dần số cạnh của nó.", .8, ve=["tăng dần", DL("a", N, DA_GIAC, "đa giác", "XANH")]),
    c("Sáu cạnh cho diện tích khoảng 2,6, vẫn còn thiếu khá nhiều.", .8, ve=[BANG("b", ["số cạnh", "diện tích"], [["6", "2,598"], ["24", "3,106"], ["96", "3,139"]], hien=0), "khoảng", HANG("b", 0)]),
    c("Hai mươi bốn cạnh đã cho khoảng 3,11.", .7, ve=[HANG("b", 1)]),
    c("Tới chín mươi sáu cạnh thì ta được khoảng 3,14, rất sát số π.", 1.1, ve=[HANG("b", 2), "rất sát", SOI("b.2.1")]),
],
"s06": [
    c("Câu hỏi: một bể tròn bán kính 3 mét thì mặt nước rộng bao nhiêu?", 1.8, ve=[THE("hoi", "Bể tròn bán kính 3 mét: mặt nước rộng bao nhiêu?"), HINH("hinh_tron", nhan_r=True, chu_r="3 m")]),
    c("Ta thay 3 vào công thức, được 9 lần số π, tức là khoảng 28 mét vuông.", 1.2, ve=["được 9 lần", CT("k", "S", "=", r"\pi\cdot 3^2", "=", r"9\pi", r"\approx 28{,}3\ \text{m}^2", co=50)]),
    c("Câu hỏi thứ hai: bán kính tăng gấp đôi thì diện tích tăng mấy lần?", 1.8, ve=[THE("hoi", "Bán kính gấp đôi thì diện tích gấp mấy?")]),
    c("Diện tích tăng gấp bốn, vì bán kính có mặt hai lần trong phép nhân.", 1., ve=["gấp bốn", CT("m", r"\pi(2r)^2", "=", r"4\pi r^2", co=54, khung=True)]),
],
}
