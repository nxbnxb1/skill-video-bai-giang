# Soát bài

Hai lượt: trước khi tạo giọng (nội dung, hình), và trước khi báo xong (thành phẩm).

## A. Trước khi tạo giọng

**Đúng.** Người soát nên là một tác tử con hoặc một lượt đọc riêng, chưa thấy lập luận của người viết, có tài liệu gốc trong tay.
- Từng câu và công thức so với tài liệu: dấu, chỉ số, cận, điều kiện của định lý.
- Tính lại bằng máy mọi con số, kể cả số trong hình và trong câu tự kiểm tra.
- Mọi chữ "luôn", "chỉ khi", "tối ưu", "duy nhất": có đúng không, hay chỉ đúng trong trường hợp đang xét?
- Điều gì không kiểm được thì ghi lại để báo người dùng.

**Logic, dễ hiểu, không chán.** `soat_mach.py` đạt, rồi cho người nghe thử theo mục 5 của `mach-va-nguon.md`. Ghi lại họ hiểu câu hỏi lớn là gì, chán ở đâu, làm đúng mấy bài tập, và mình đã sửa gì.

**Nguồn.** `soat_mach.py --mang` không còn lỗi. Mọi câu nêu số liệu, định lý, "nghiên cứu cho thấy" đều chỉ được tới chương, trang của một nguồn đã mở ra đọc.

**Phát âm.** `phat_am.py` báo đạt. Đọc lướt `phat-am.json`: phiên âm chọn đúng nghĩa của từ trong bài chưa, vần Việt có khớp phiên âm không?

**Hình.** Mở ảnh từng cảnh:
- Có chữ nào chạm nét, nằm trên hình, tràn khung?
- Thứ đang được nói tới có sáng lên không? Lời nói "đường màu vàng" thì có đường màu vàng không?
- Lời nói có thứ gì thay đổi thì hình có đổi thật không?
- Đồ thị có đúng số liệu, trục có tên, mức 0 đúng chỗ không?

## B. Trước khi báo xong

- Dòng "TIẾNG KHỚP HÌNH": mọi cảnh khớp. Cảnh bị nghi thì so chữ máy nghe được với lời giảng.
- `bao-cao.txt`: hết lỗi, hoặc lỗi còn lại có lý do cụ thể.
- `kiem_video.py`: Full HD, có tiếng, có chương, mục lục khớp, không có đoạn câm dài ngoài ý muốn.
- Thuật ngữ nhắc nhiều nhất: liệt kê kèm mốc thời gian, nhờ người dùng nghe thử, vì máy không biết phát âm có đúng không.
- Mục "nghe lại" của giọng: câu nào sai thật thì sửa cách đọc rồi dựng lại phần đó.
- Bài trong một loạt: tên phần, ký hiệu, lời hẹn "bài sau sẽ nói" khớp với các bài khác.

Báo người dùng đúng những gì đã kiểm. Xem ảnh chụp không phải là đã xem trọn video; máy nghe được chữ không có nghĩa là giọng tự nhiên.
