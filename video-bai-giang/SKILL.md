---
name: video-bai-giang
description: Làm video bài giảng tiếng Việt hoàn chỉnh (lời giảng, giọng đọc AI, hình động Manim, phụ đề, chia chương, Full HD) cho bất kỳ môn học hay chủ đề nào, từ slide, PDF, giáo trình, trang khóa học hoặc chỉ một tên chủ đề; phần nặng chạy miễn phí trên Kaggle nên máy yếu vẫn làm được. Hãy dùng skill này mỗi khi người dùng muốn "làm video dạy", "làm video bài giảng", "video giải thích", "biến slide/PDF/khóa học này thành video", "làm video cho tôi tự học", hay muốn sửa, làm tiếp, thêm bài vào một loạt video như vậy, kể cả khi họ không nhắc tới Manim, giọng đọc hay Kaggle. Also use for requests in English to turn lectures, slides or a topic into a narrated Vietnamese explainer video. Không dùng cho việc cắt ghép video quay sẵn, quảng cáo, hay làm slide.
---

# Làm video bài giảng tiếng Việt

Đầu vào là tài liệu hoặc một chủ đề. Đầu ra là `video/<tên>.mp4` (tên lấy từ `ten` trong `bai.json`, ví dụ `bai01`; 1080p, có phụ đề và chương) kèm `muc-luc/<tên>-muc-luc.txt` để tua.

Phân công: ở máy người dùng chỉ soạn chữ, kiểm kịch bản và xem ảnh. Tạo giọng và dựng hình chạy trên Kaggle. Đừng dựng Manim hay chạy mô hình giọng ở máy người dùng.

`<skill>` bên dưới là thư mục chứa tệp này.

## Đọc gì, lúc nào

| Tệp | Đọc khi |
|---|---|
| `references/kaggle.md` | lần thiết lập đầu tiên, trước khi đẩy lượt đầu, khi có lỗi |
| `references/soan-loi.md` | trước khi viết lời giảng |
| `references/lenh-ve.md` | khi viết `kichban.py`, `bai.json`, `hinh.py`, và khi sửa báo cáo của máy dò |
| `references/soat-bai.md` | trước khi tạo giọng, và trước khi báo xong |
| `assets/bai-mau/` | xem một bài ngắn chạy được, dùng đủ các lệnh thường gặp |

## Quy trình

### 1. Chốt đề bài
Lấy từ lời người dùng: tài liệu nào, cho ai xem, một bài hay cả loạt, muốn dài hay ngắn. Thiếu thì chọn mặc định hợp lý và nói ra, chỉ hỏi khi câu trả lời làm đổi hẳn việc phải làm. Với cả loạt, làm trọn **một bài mẫu** cho người dùng xem rồi mới làm tiếp: góp ý về giọng, màu, nhịp ở bài đầu rẻ hơn nhiều so với sửa cả loạt.

### 2. Tạo dự án
```bash
python <skill>/scripts/tao_du_an.py <thư mục> --khoa "Tên khóa" --kaggle <tên người dùng Kaggle>
python <skill>/scripts/tao_du_an.py <thư mục> --bai 1 "Tiêu đề bài" --trang 30
```
Chưa có tài khoản Kaggle thì bỏ `--kaggle`, điền sau; bước 3 và 4 chưa cần tới. Trước bước 5, lần đầu trên một tài khoản thì làm phần "Thiết lập một lần" trong `references/kaggle.md`. Việc đăng nhập Kaggle để người dùng tự làm.

Điền `cau-hinh.json`: `mau_ky_hieu` (một ký hiệu một màu suốt khóa), `cach_doc` (tên riêng, viết tắt của môn), `giao_dien` (6 kiểu, mặc định `trang`: nền sáng, tương phản cao), `giong`, `toc_do`, `hoa_van`.

### 3. Đọc nguồn và lập dàn ý
Đọc hết tài liệu, xem cả hình chứ không chỉ chữ trích ra. Lập dàn ý từng cảnh: trang nào, trả lời câu hỏi gì, hình gì. Cảnh theo tài liệu là `goc`, cảnh mình thêm là `bosung`. Không có tài liệu thì mạch chính là `goc`, chỉ ví dụ thêm và phần tự kiểm tra là `bosung`.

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

### 6. Soát nội dung
Làm theo `references/soat-bai.md` **trước** khi tạo giọng, vì đổi lời sau đó phải tạo giọng lại.

### 7. Tạo giọng và dựng
```bash
python <skill>/scripts/kaggle/me.py me-b01 b01
```
Chạy nền. Xong thì video tự về `video/`, bản cũ cùng tên chuyển sang `ban-cu/`.

### 8. Kiểm thành phẩm và giao
```bash
python <skill>/scripts/kiem_video.py
```
Xem báo cáo hình, báo cáo tiếng, ảnh ở `.tam/kt3/b01/`. Giao cho người dùng: đường dẫn video, thời lượng, vài mốc nên xem trước, nguồn đã dùng, và nói thật phần nào chưa kiểm được (chẳng hạn không tự nghe được giọng có tự nhiên không).

## Những điều dễ làm hỏng

- **Viết ngắn dần.** Bài sau hay sơ sài hơn bài trước. So số câu trên mỗi trang giữa các bài.
- **Hình đè nhau.** Đây là lời chê thường gặp nhất. Nhãn đặt ngoài nét, có đường dẫn mảnh; hình mới thì dọn hình cũ.
- **Chỉ nhìn ảnh mà báo xong.** Tiếng có thể lệch cảnh dù hình đúng. Đọc dòng "TIẾNG KHỚP HÌNH".
- **Đẩy lắt nhắt lên Kaggle.** Kaggle giới hạn số lượt mỗi giờ. Gộp nhiều cảnh, nhiều bài vào một lượt.
- **Thư mục lộn xộn.** `video/` chỉ giữ một bản cuối cho mỗi bài; đồ tạm ở `.tam/`.

## Làm nhiều bài song song

Có thể giao mỗi bài cho một tác tử con soạn lời và hình, với điều kiện: bài mẫu đã được duyệt, mỗi tác tử chỉ sửa thư mục bài của mình, thuật ngữ và ký hiệu dùng chung đã ghi vào `cau-hinh.json` và một tệp từ điển trong dự án. Người soát không phải là người viết. Chỉ một nơi đẩy việc lên Kaggle.
