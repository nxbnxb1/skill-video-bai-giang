---
name: video-bai-giang
description: Làm video bài giảng tiếng Việt hoàn chỉnh (lời giảng, giọng đọc AI, hình động Manim, phụ đề, chia chương, Full HD) cho bất kỳ môn học hay chủ đề nào, từ slide, PDF, giáo trình, trang khóa học hoặc chỉ một tên chủ đề; phần nặng chạy miễn phí trên Kaggle nên máy yếu vẫn làm được. Hãy dùng skill này mỗi khi người dùng muốn "làm video dạy", "làm video bài giảng", "video giải thích", "biến slide/PDF/khóa học này thành video", "làm video cho tôi tự học", hay muốn sửa, làm tiếp, thêm bài vào một loạt video như vậy, kể cả khi họ không nhắc tới Manim, giọng đọc hay Kaggle. Also use for requests in English to turn lectures, slides or a topic into a narrated Vietnamese explainer video. Không dùng cho việc cắt ghép video quay sẵn, quảng cáo, hay làm slide.
---

# Làm video bài giảng tiếng Việt

Giao yêu cầu một lần, nhận video khi xong. Đầu vào là tài liệu hoặc một chủ đề. Đầu ra là `video/<tên>.mp4` (tên theo nội dung, lấy từ `ten` trong `bai.json`, ví dụ `bode-nyquist`; 1080p, có phụ đề và chương) kèm `muc-luc/<tên>-muc-luc.txt` để tua.

Phân công: ở máy người dùng chỉ soạn chữ, kiểm kịch bản và xem ảnh. Tạo giọng và dựng hình chạy trên Kaggle. Đừng dựng Manim hay chạy mô hình giọng ở máy người dùng.

`<skill>` bên dưới là thư mục chứa tệp này.

## Làm một mạch, không cần ai trông

Người dùng giao việc rồi đi làm việc khác. Đi hết tám bước dưới đây trong một mạch, đừng dừng để xin duyệt từng bước hay báo cáo giữa chừng rồi đợi.

- **Tự quyết** những gì có mặc định hợp lý: độ dài, dàn ý, giọng, màu, ví dụ, nguồn thêm. Ghi lại lựa chọn đáng nói để báo một lần lúc giao.
- **Chỉ hỏi khi không tự làm được**: đăng nhập Kaggle, tài liệu không mở được, đề bài hiểu được theo hai nghĩa khác hẳn nhau, hoặc sắp công khai hay xóa thứ của người dùng. Hỏi gộp một lần, ngay từ đầu; phần không phụ thuộc câu trả lời thì cứ làm trước.
- **Hỏng thì tự sửa**: đọc báo cáo, sửa nguyên nhân, chạy lại. Cùng một lỗi hai lần thì đổi cách làm, đừng chạy lại y hệt. Cảnh nào vẫn không dựng được thì thay bằng hình đơn giản hơn chứ không bỏ cả video, và nói rõ lúc giao.
- **Không hạ chuẩn để cho xong**: các bước soát vẫn phải đạt. Không dùng `--bo-qua-soat`.
- **Phần chờ lâu** (tạo giọng, dựng) giao cho `tu_chay.py` chạy nền; được báo là xong thì làm tiếp bước 8 ngay.
- Lượt trên Kaggle mà người dùng đã hủy tay thì không tự gửi lại, hỏi họ.

Máy người dùng cần mở nắp và có mạng thì các bước mới nối nhau được. Gập máy thì lượt trên Kaggle vẫn chạy, mở ra là tiếp tục. Nói điều này một lần lúc bắt đầu.

## Đọc gì, lúc nào

| Tệp | Đọc khi |
|---|---|
| `references/kaggle.md` | lần thiết lập đầu tiên, trước khi đẩy lượt đầu, khi có lỗi |
| `references/mach-va-nguon.md` | trước khi lập dàn ý: suy luận từng ý, chọn nguồn chính thống; và trước khi tạo giọng: người nghe thử |
| `references/soan-loi.md` | trước khi viết lời giảng |
| `references/phat-am.md` | sau khi viết lời: tra cách phát âm tên riêng, thuật ngữ |
| `references/lenh-ve.md` | khi viết `kichban.py`, `bai.json`, `hinh.py`, và khi sửa báo cáo của máy dò |
| `references/soat-bai.md` | trước khi tạo giọng, và trước khi báo xong |
| `assets/bai-mau/` | xem một bài ngắn chạy được, dùng đủ các lệnh thường gặp |

## Quy trình

### 1. Chốt đề bài
Lấy từ lời người dùng: tài liệu nào, cho ai xem, một bài hay cả loạt, muốn dài hay ngắn. Thiếu thì chọn mặc định hợp lý và nói ra, chỉ hỏi khi câu trả lời làm đổi hẳn việc phải làm. Với cả loạt, làm trọn **một bài mẫu**, gửi ngay cho người dùng, rồi soạn tiếp các bài sau mà không ngồi đợi. Góp ý về giọng, màu, nhịp tới lúc nào thì áp dụng cho các bài chưa tạo giọng lúc đó.

### 2. Tạo dự án
```bash
python <skill>/scripts/tao_du_an.py <thư mục> --khoa "Tên khóa" --kaggle <tên người dùng Kaggle>
python <skill>/scripts/tao_du_an.py <thư mục> --bai 1 "Tiêu đề bài" --trang 30 --ten ten-ngan-gon
```
Tệp video đặt tên theo nội dung để người dùng nhìn là biết bài gì. Chỉ dùng `--danh-so` (`bai01`, `bai02`...) khi các bài thuộc một khóa có thứ tự.

Chưa có tài khoản Kaggle thì bỏ `--kaggle`, điền sau; bước 3 và 4 chưa cần tới. Trước bước 5, lần đầu trên một tài khoản thì làm phần "Thiết lập một lần" trong `references/kaggle.md`. Việc đăng nhập Kaggle để người dùng tự làm.

Điền `cau-hinh.json`: `mau_ky_hieu` (một ký hiệu một màu suốt khóa), `cach_doc` (viết tắt, chữ thường của môn; tên riêng và thuật ngữ nước ngoài thì để bước 6 lo), `giao_dien` (6 kiểu, mặc định `trang`: nền sáng, tương phản cao), `giong`, `toc_do`, `hoa_van`.

### 3. Đọc nguồn, suy luận, lập dàn ý
Đọc hết tài liệu, xem cả hình chứ không chỉ chữ trích ra. Tìm thêm nguồn **chính thống** (giáo trình có nhà xuất bản, bài báo bình duyệt, tiêu chuẩn, cơ quan), mở ra đọc thật rồi mới dẫn.

Trước khi viết câu nào, ghi `b01/mach.json` theo `references/mach-va-nguon.md`: bài trả lời **một** câu hỏi lớn nào, mỗi ý suy ra từ đâu, dựa vào nguồn nào. Rồi soát:
```bash
python <skill>/scripts/chung/soat_mach.py <dự án>/b01 --mang
```
Bài đúng và đủ mà không có mạch thì vẫn là một danh mục, và người học chê chán.

Lập dàn ý từng cảnh: trang nào, trả lời câu hỏi gì, hình gì. Cảnh theo tài liệu là `goc`, cảnh mình thêm là `bosung`. Không có tài liệu thì mạch chính là `goc`, chỉ ví dụ thêm và phần tự kiểm tra là `bosung`.

Tính trước mọi con số sẽ xuất hiện bằng numpy/scipy. Sai một con số trong video tốn cả một lượt dựng lại, và người học thì tin là đúng.

### 4. Viết kịch bản kèm lệnh vẽ
Mỗi câu là một `c("phụ đề", nghỉ, ve=[...])`; lệnh vẽ nằm ngay cạnh câu nói nên hình tự khớp lời. Kiểm ngay ở máy, mất vài giây:
```bash
python <skill>/scripts/chung/kiem.py <dự án>/b01
```
Sửa tới khi báo "Kịch bản đạt.", rồi xem các gợi ý.

### 5. Xem thử hình
```bash
cd <dự án> && python <skill>/scripts/kaggle/xem.py b01
```
Đọc báo cáo, rồi **mở xem ảnh của mọi cảnh** trong `.tam/xem/b01/trang/`. Máy dò bắt được chữ đè, chữ nhỏ, màn hình trống, nhưng không biết hình xấu hay sai ý. Sửa xong chỉ dựng lại cảnh đã sửa.

### 6. Soát trước khi tạo giọng
Đổi lời sau khi có giọng thì phải đọc lại, nên làm hết ba việc này trước:
1. **Phát âm**: `python <skill>/scripts/chung/phat_am.py <dự án>/b01 --tra`, điền `phat-am.json` theo `references/phat-am.md` tới khi báo "Phát âm đạt.". Từ nào không tra được phiên âm thì máy đọc như bình thường, không chặn.
2. **Logic, dễ hiểu**: chạy lại `soat_mach.py`, rồi cho **người nghe thử** chỉ có lời giảng (mục 5 của `references/mach-va-nguon.md`).
3. **Nội dung, hình**: `references/soat-bai.md`, phần A.

Khâu tạo giọng tự chặn khi `kiem.py`, `phat_am.py`, `soat_mach.py` chưa đạt.

### 7. Tạo giọng và dựng
Một lệnh, chạy nền, đứng trong thư mục dự án:
```bash
python <skill>/scripts/kaggle/tu_chay.py b01
```
Lệnh này soát lại lời, tạo giọng trên 5 máy thường song song, dựng, ghép, kiểm, rồi đưa video về `video/` (bản cũ cùng tên sang `ban-cu/`). Bài 30 phút mất khoảng 3 tiếng rưỡi. Mạng đứt hay Kaggle trục trặc thì nó tự làm lại. Bị dừng giữa chừng thì gọi lại đúng lệnh đó, phần đã xong không làm lại; lời đổi thì chỉ đọc mới câu đã đổi.

Mã thoát: 0 là xong; 2 là bài có lỗi, đọc `.tam/tu-chay/bao-cao.txt`, sửa rồi gọi lại; 3 là cần người dùng.

Muốn dùng GPU (nhanh hơn, nhưng có khi xếp hàng cả ngày): `python <skill>/scripts/kaggle/me.py me-b01 b01`.

### 8. Kiểm thành phẩm và giao
```bash
python <skill>/scripts/kiem_video.py
```
Xem báo cáo hình, báo cáo tiếng, ảnh ở `.tam/kt3/b01/`. Có lỗi thật thì sửa và gọi lại `tu_chay.py` trước khi giao, đừng giao rồi mới kể lỗi. Giao cho người dùng: đường dẫn video, thời lượng, vài mốc nên xem trước, nguồn đã dùng, và nói thật phần nào chưa kiểm được (chẳng hạn không tự nghe được giọng có tự nhiên không).

## Những điều dễ làm hỏng

- **Danh mục chủ đề.** Bài ôm hết mọi thứ liên quan thì người xem không biết đang đi đâu. Một video, một câu hỏi lớn.
- **Đọc sai thuật ngữ.** Đoán cách đọc theo mặt chữ là sai suốt bài. Tra phiên âm, ghi nguồn.
- **Nguồn nhớ trong đầu.** Tên sách, DOI, số liệu phải kiểm lại bằng `--mang` và bằng cách mở ra đọc.
- **Viết ngắn dần.** Bài sau hay sơ sài hơn bài trước. So số câu trên mỗi trang giữa các bài.
- **Hình đè nhau.** Đây là lời chê thường gặp nhất. Nhãn đặt ngoài nét, có đường dẫn mảnh; hình mới thì dọn hình cũ.
- **Chỉ nhìn ảnh mà báo xong.** Tiếng có thể lệch cảnh dù hình đúng. Đọc dòng "TIẾNG KHỚP HÌNH".
- **Đẩy lắt nhắt lên Kaggle.** Kaggle giới hạn số lượt mỗi giờ. Gộp nhiều cảnh, nhiều bài vào một lượt.
- **Thư mục lộn xộn.** `video/` chỉ giữ một bản cuối cho mỗi bài; đồ tạm ở `.tam/`.

## Làm nhiều bài song song

Có thể giao mỗi bài cho một tác tử con soạn lời và hình, với điều kiện: bài mẫu đã được duyệt, mỗi tác tử chỉ sửa thư mục bài của mình, thuật ngữ và ký hiệu dùng chung đã ghi vào `cau-hinh.json` và một tệp từ điển trong dự án. Người soát không phải là người viết. Chỉ một nơi đẩy việc lên Kaggle.
