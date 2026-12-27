# video-bai-giang

Skill cho Claude: biến slide, PDF, giáo trình hoặc một chủ đề bất kỳ thành **video bài giảng tiếng Việt** có lời giảng, giọng đọc, hình động, phụ đề và chia chương, Full HD.

Phần nặng (tạo giọng, dựng hình) chạy miễn phí trên Kaggle, nên máy yếu vẫn dùng được.

Giao yêu cầu một lần, skill tự làm tới khi có video: hỏng thì tự sửa, đứt mạng thì tự nối lại, chỉ hỏi khi cần bạn đăng nhập hoặc quyết định.

## Skill làm gì

1. Đọc tài liệu, tìm thêm nguồn chính thống (giáo trình, bài báo bình duyệt, tiêu chuẩn), kiểm DOI, ISBN xem tài liệu có thật không.
2. Lập mạch suy luận quanh một câu hỏi lớn. Bộ soát báo khái niệm dùng trước khi giảng, phần lạc khỏi câu hỏi, bài quá dày.
3. Viết lời giảng kèm lệnh vẽ. Bộ kiểm báo câu quá dài, trang bị sót, mốc sai.
4. Dựng thử hình. Máy dò báo chữ đè, chữ nhỏ, màn hình trống, hoạt hình trễ.
5. Tra phiên âm mọi tên riêng, thuật ngữ nước ngoài (từ không tra được thì đọc như bình thường); cho một "người nghe thử" chỉ có lời giảng tìm chỗ khó hiểu, chỗ chán.
6. Tạo giọng (GPU, hoặc 5 máy CPU song song): mỗi câu đọc vài bản, máy nghe lại và giữ bản rõ nhất, canh thời điểm từng từ.
7. Ghép video, rồi cho máy nghe lại từng cảnh để chắc tiếng khớp hình.

## Cài

**Claude Code:** chép thư mục `video-bai-giang/` vào `~/.claude/skills/`.

```bash
git clone https://github.com/nxbnxb1/skill-video-bai-giang.git && cp -R skill-video-bai-giang/video-bai-giang ~/.claude/skills/
```

**Ứng dụng Claude:** nén thư mục `video-bai-giang/` rồi tải lên ở mục quản lý skill.

Sau đó chỉ cần nói, ví dụ: *"Làm video dạy tôi chương 3 trong file PDF này"* hoặc *"Làm video giải thích biến đổi Fourier cho người mới học"*.

## Cần có

- Tài khoản Kaggle đã xác minh số điện thoại, tự đăng nhập theo [hướng dẫn của Kaggle](https://github.com/Kaggle/kaggle-api).
- Python 3.11 trở lên: `pip install kaggle numpy`. Thêm `ffmpeg` nếu muốn kiểm tệp video ở máy.

Lần đầu, skill dựng một gói môi trường trên tài khoản Kaggle của bạn. Mọi notebook được tạo ở chế độ riêng tư.

## Có gì bên trong

```
video-bai-giang/
├── SKILL.md            quy trình
├── references/         mạch suy luận và nguồn, cách soạn lời, phát âm, lệnh vẽ, Kaggle, cách soát bài
├── assets/bai-mau/     bài mẫu ngắn: vì sao diện tích hình tròn bằng πr²
└── scripts/
    ├── tao_du_an.py    tạo dự án, thêm bài
    ├── kiem_video.py   kiểm tệp video thành phẩm
    ├── chung/          thư viện cảnh giảng, cách đọc tiếng Việt, bộ kiểm, bộ dựng
    └── kaggle/         gửi việc lên Kaggle và lấy kết quả
```

## Thành phần bên thứ ba

Kho này không chứa các thành phần dưới đây; chúng được tải khi chạy trên Kaggle, theo giấy phép riêng của từng dự án:
[Manim Community](https://github.com/ManimCommunity/manim) (MIT), [VieNeu-TTS](https://github.com/pnnbao97/VieNeu-TTS) (mã nguồn Apache-2.0; xem thêm điều khoản của mô hình giọng), [faster-whisper](https://github.com/SYSTRAN/faster-whisper) (MIT), phông [Be Vietnam Pro](https://github.com/google/fonts/tree/main/ofl/bevietnampro) (OFL), biểu tượng [Twemoji](https://github.com/jdecked/twemoji) (CC-BY 4.0: video có dùng biểu tượng này thì nên ghi nguồn).

Khi làm video từ tài liệu của người khác, hãy tôn trọng bản quyền của họ và ghi nguồn.

## Giấy phép

Mã và tài liệu trong kho này theo [giấy phép MIT](LICENSE). Các thành phần bên thứ ba ở trên theo giấy phép riêng của chúng.
