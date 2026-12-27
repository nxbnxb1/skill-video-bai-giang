# Chạy trên Kaggle

Đọc tệp này ở lần thiết lập đầu tiên, và khi một lượt chạy bị lỗi hoặc chờ lâu.

Vì sao dùng Kaggle: dựng một bài 25 phút cần nhiều giờ xử lý và giọng đọc cần GPU. Kaggle cho dùng miễn phí cả hai (có hạn mức giờ GPU theo tuần), nên máy người dùng chỉ soạn chữ và tải kết quả.

## Thiết lập một lần

1. Tài khoản Kaggle **đã xác minh số điện thoại** (không có thì notebook không vào được Internet và GPU).
2. Python 3.11 trở lên có gói `kaggle` và `numpy`: `pip install kaggle numpy`. Hỏi người dùng trước khi cài. Chạy mọi lệnh trong skill bằng chính Python đó.
3. Đăng nhập: người dùng **tự làm** theo hướng dẫn chính thức của Kaggle (<https://github.com/Kaggle/kaggle-api>). Đừng xin, đọc hay in khóa của họ. Thử bằng `python -m kaggle.cli kernels list --mine`.
4. Ghi tên người dùng Kaggle vào `tai_khoan` trong `cau-hinh.json`.
5. Dựng gói môi trường, một lần cho mỗi tài khoản: `python <skill>/scripts/kaggle/moi_truong.py` (đứng trong thư mục dự án). Lượt này cài Manim, XeLaTeX, phông Be Vietnam Pro và biểu tượng Twemoji, rồi đóng gói để các lượt sau dùng lại, khỏi cài lại.

Mọi notebook tạo ra đều **riêng tư**, tên bắt đầu bằng `tien_to`. Nội dung bài giảng được gửi lên tài khoản Kaggle của người dùng; nói cho họ biết điều này trước lượt đầu.

## Các lệnh (đứng trong thư mục dự án)

| Việc | Lệnh | Máy Kaggle |
|---|---|---|
| Xem thử hình | `python <skill>/scripts/kaggle/xem.py b01` hoặc thêm `s04 s05` | CPU |
| Tạo giọng | `python <skill>/scripts/kaggle/giong.py giong-b01 b01` | GPU |
| **Cả bài, một mạch tới video** | `python <skill>/scripts/kaggle/tu_chay.py b01` | 5 máy CPU |
| Tạo giọng không cần GPU, 5 phần song song | `python <skill>/scripts/kaggle/giong.py giong-b01 b01 --cpu --song-song 5` | 5 máy CPU |
| Gộp 5 phần giọng và dựng video | `python <skill>/scripts/kaggle/dung_phan.py b01 giong-b01 5` | CPU |
| Dựng video từ giọng có sẵn | `python <skill>/scripts/kaggle/me.py me-b01 b01=giong-b01` | CPU |
| Làm giọng và dựng trong một lượt, nhiều bài | `python <skill>/scripts/kaggle/me.py me-1 b01 b02 b03` | GPU |
| Sửa vài câu, giữ giọng các câu cũ | `python <skill>/scripts/kaggle/me.py va-b01 b01+me-1` | GPU |

- Trước khi tạo giọng, lệnh tự chạy `kiem.py`, `phat_am.py`, `soat_mach.py` và dừng nếu chưa đạt. `--bo-qua-soat` để bỏ qua, chỉ dùng khi thử kỹ thuật.
- `--theo` nối lại một lượt đã đẩy (mất mạng, tắt máy giữa chừng) mà không đẩy lại.
- Tên lượt đặt mới cho mỗi lần làm: trùng tên thì ghi đè notebook cũ, mất giọng đang nằm trong đó.
- Giọng nằm lại trên Kaggle, trong notebook của lượt đó. Còn muốn sửa bài thì đừng xóa notebook. Nên giữ một bảng "bài nào, lượt giọng nào" trong dự án.
- Các lệnh chờ tới khi xong, có thể hàng chục phút: chạy nền, đừng hỏi dồn dập.

## Trong một lượt

- Giọng: mỗi câu đọc vài bản, một bộ nhận dạng tiếng nói nghe lại và chấm, giữ bản rõ nhất, rồi canh thời điểm từng từ để hình khớp lời. Câu lệch trên 16% được liệt kê ở mục "nghe lại". Phần lớn là tên riêng hoặc ký hiệu mà máy nghe viết khác đi; so bằng mắt, câu nào sai thật thì thêm `cach_doc` hoặc `doc="..."`.
- Dựng: tiếng và hình cùng lấy thứ tự cảnh từ `bai.json`. Cuối lượt máy nghe đoạn đầu từng cảnh trong tệp video thành phẩm và so với lời của đúng cảnh đó.

## Khi trục trặc

| Hiện tượng | Nguyên nhân | Xử lý |
|---|---|---|
| "Maximum ... session" | hết chỗ chạy cùng lúc | lệnh tự đợi; gộp nhiều bài vào một lượt `me.py` |
| 429, "rate limited" | đẩy quá nhiều lần trong một giờ | đẩy thưa ra, gộp nhiều cảnh vào một lượt `xem.py`; đừng thử lại liên tục |
| QUEUED rất lâu | Kaggle đang thiếu GPU | chờ (lượt vẫn giữ chỗ dù tắt máy), hoặc chuyển sang `--cpu --song-song 5` |
| "không thấy gói môi trường" | chưa chạy `moi_truong.py`, hoặc sai `moi_truong` | dựng gói rồi chạy lại |
| Tải về đứng im | mạng yếu hoặc máy ngủ | chạy lại với `--theo`, phần đã tải được giữ |
| Có cảnh HỎNG | lỗi trong `ve` hoặc `hinh.py` | sửa theo thông báo, `xem.py` riêng cảnh đó, rồi dựng lại |
