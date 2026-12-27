# Mạch suy luận và nguồn

Làm **trước khi viết lời**, rồi chạy lại sau khi viết xong. Mục lục: 1. Vì sao · 2. Tệp mach.json · 3. Suy luận trước khi viết · 4. Nguồn chính thống · 5. Người nghe thử

## 1. Vì sao có bước này

Hai video cùng khâu làm, cùng tỉ lệ câu hỏi, cùng nhịp nghỉ, cùng độ dài câu. Một bài người học duyệt, một bài bị chê "chán quá". Khác nhau ở mạch: bài được duyệt mở bằng một câu hỏi, mọi phần đều cần cho câu trả lời, và câu trả lời đến ở gần cuối. Bài bị chê trả lời xong câu hỏi ở khoảng giữa, rồi giảng thêm một loạt chủ đề mà không ai hỏi tới; 42% thời lượng nằm ngoài đường tới câu trả lời, so với 5% ở bài kia. Đúng hết, đủ hết, nhưng là một danh mục.

Hai bài là ít, nên các ngưỡng trong bộ soát là mốc tham khảo. Ý chính thì chắc: **người xem chịu được khó, không chịu được cảnh không biết mình đang đi đâu.** Rắc thêm câu hỏi tu từ không chữa được điều đó.

## 2. Tệp `<bài>/mach.json`

```json
{
 "cau_hoi_lon": "Vì sao diện tích hình tròn bằng π nhân bình phương bán kính?",
 "nguoi_xem": {"da_biet": ["chu vi"], "lo_mo": ["số π"], "chua_biet": ["vì sao công thức đúng"]},
 "nguon": {"OS": {"loai": "giao-trinh", "ten": "Calculus Volume 1", "tac_gia": "Strang, Herman", "nha": "OpenStax", "nam": 2016, "isbn": "9781938168024", "url": "https://openstax.org/...", "da_doc": "mục 2.3"}},
 "y": [
  {"ma": "hoi", "vai": "mo", "canh": ["s01"]},
  {"ma": "cat", "vai": "y", "canh": ["s03"], "hoi": "Làm sao đưa hình tròn về hình đã biết tính?", "can": ["chu vi"], "khai_niem": ["múi"],
   "ket_luan": "...một câu không ký hiệu...", "vi_sao": "...suy từ những gì đã có...", "gia_thiet": "...", "de_nham": "...", "nguon": ["OS mục 2.3"]}
 ]
}
```

- `vai`: `mo` (mở, bản đồ), `y` (một bước suy luận), `dich` (chỗ trả lời câu hỏi lớn, đúng một ý), `vidu`, `ket`.
- `can`: khái niệm phải có trước. `khai_niem`: khái niệm ý này sinh ra, tối đa 3. `tu_y`: dựa vào kết luận của ý nào mà không qua khái niệm có tên.
- `bao_truoc`: khái niệm cố ý nhắc trước rồi mới giảng sau.

```bash
python <skill>/scripts/chung/soat_mach.py <dự án>/b01          # thứ tự, chuỗi suy luận, hạng nguồn
python <skill>/scripts/chung/soat_mach.py <dự án>/b01 --mang   # thêm: tài liệu có thật không, đường dẫn còn mở được không
```

Máy bắt được: dùng khái niệm trước khi giảng, ý đứng rời, thời lượng lạc khỏi câu hỏi lớn, khái niệm giới thiệu rồi bỏ, quá dày, nguồn sai hạng. Máy **không** biết lý lẽ có đúng không. Đó là việc của mục 3 và 5. Đừng khai cho đủ ô: khai sai sự thật thì bước này vô dụng.

## 3. Suy luận trước khi viết

Với mỗi ý, tự trả lời và ghi vào `hoi`, `vi_sao`, `gia_thiet`, `de_nham`:

1. **Vì sao tới đây lại cần nó?** Nếu bỏ ý này, câu trả lời cuối có gãy không? Không gãy thì bỏ, hoặc dời sang bài khác.
2. **Suy ra từ đâu?** Nói được "vì A đã có, B đã có, nên C". Chỉ nói được "người ta định nghĩa thế" thì kể bài toán đã buộc họ định nghĩa như vậy.
3. **Bỏ một giả thiết thì hỏng ở đâu?** Tìm một ví dụ hỏng thật.
4. **Người mới sẽ tưởng nhầm điều gì?** Rồi cho họ thấy chỗ sai của suy nghĩ đó, đừng chỉ nói kết quả đúng.
5. **Thử số cực đoan**: bằng 0, rất lớn, chỉ một phần tử. Kết luận còn đúng không?
6. **Có tự mâu thuẫn không?** So với các ý trước, nhất là khi một chữ dùng hai nghĩa.
7. **Phân biệt loại câu**: điều chứng minh được, điều đo được trong thí nghiệm, điều tác giả phỏng đoán. Nói đúng loại đó trong lời giảng.

Rồi sắp mạch:

- Câu hỏi lớn phải là điều người xem muốn biết, chứa một chỗ vướng thật. "X là gì?" thường yếu hơn "vì sao cách hiển nhiên lại hỏng?".
- Mỗi phần kết bằng một chỗ còn thiếu, và phần sau đúng là để lấp chỗ thiếu đó.
- Có một ví dụ nhỏ đi suốt bài, mỗi ý làm ví dụ đó tiến thêm một bước.
- Cho người xem đoán trước khi nói kết quả ở hai, ba chỗ có kết quả bất ngờ.
- Đáp án của câu hỏi lớn nằm ở khoảng ba phần tư bài trở đi. Sau đó chỉ còn kiểm chứng, tóm tắt, tự kiểm tra.
- Chủ đề rộng thì làm nhiều video ngắn, mỗi video một câu hỏi, thay vì một video ôm hết.

## 4. Nguồn chính thống

| Hạng | `loai` | Dùng |
|---|---|---|
| A | `giao-trinh` (có nhà xuất bản), `bai-bao` (có bình duyệt), `tieu-chuan`, `co-quan` | làm chỗ dựa cho định nghĩa, định lý, số liệu |
| B | `bai-giang` của trường đại học, `tai-lieu-chinh-thuc` của nơi làm ra sản phẩm, `tai-lieu-nguoi-dung` | cách trình bày, ví dụ, đối chiếu |
| Không nhận | bách khoa mở, blog, diễn đàn, video, trang chia sẻ tài liệu, câu trả lời của AI | chỉ để dò đường tới tài liệu gốc |

- Người dùng không đưa tài liệu thì cần ít nhất **hai nguồn hạng A độc lập**. Có đưa thì tài liệu của họ là chính, và mọi điều giảng thêm vẫn phải có nguồn hạng A.
- **Mở ra đọc rồi mới dẫn.** `da_doc` ghi chương, trang đã đọc thật. Không vào được toàn văn thì ghi đúng phần đọc được, ví dụ "tóm tắt".
- Mỗi ý ghi nguồn kèm chương, mục hoặc trang.
- Tên sách, tác giả, DOI nhớ trong đầu rất hay sai: luôn chạy `--mang`.
- Bản thảo chưa bình duyệt (arXiv): có bản đăng hội nghị, tạp chí thì dẫn bản đó. Chỉ có bản thảo thì nói rõ là chưa bình duyệt.
- Nguồn mâu thuẫn nhau: ưu tiên hạng A mới hơn, nói rõ chỗ khác nhau nếu người học sẽ gặp.
- Wikipedia, Wiktionary chỉ được dùng cho **phiên âm** (`references/phat-am.md`).
- Dùng hình của tài liệu: xem điều kiện của họ, ghi nguồn ngay trên hình. Không rõ quyền thì vẽ lại cùng ý.
- Cuối video có danh sách nguồn; lúc giao thì gửi người dùng danh sách kèm đường dẫn.

## 5. Người nghe thử

Sau khi viết lời, trước khi tạo giọng. Giao cho một tác tử con **chỉ có lời giảng** (`soat_mach.py <bài> --doc`), không có dàn ý, không có tài liệu, không biết ai viết:

> Bạn là [người xem, chép từ `nguoi_xem`]. Bạn chỉ nghe được lời dưới đây, một lần, theo thứ tự. Đừng dùng kiến thức ngoài để lấp chỗ trống. Trả lời:
> 1. Bài này trả lời câu hỏi gì? Câu trả lời là gì, bằng lời của bạn, ba câu?
> 2. Với mỗi cảnh: vì sao nó đứng ở đó? Cảnh nào bỏ đi mà bạn không thấy thiếu?
> 3. Trích đúng những câu bạn không hiểu, và thiếu điều gì thì mới hiểu.
> 4. Bước nào kết luận không theo từ những gì đã nói? Hai câu nào mâu thuẫn nhau?
> 5. Ghi mốc bạn bắt đầu chán hoặc muốn tắt, và vì sao.
> 6. Làm ba bài tập sau: [ba câu bắt vận dụng ý chính, không trùng câu tự kiểm tra trong bài].

Không có tác tử con thì tự đọc riêng một lượt trong vai đó. Đạt khi: câu 1 trùng `cau_hoi_lon` và kết luận của ý `dich`; làm đúng ít nhất hai trong ba bài tập; không còn lỗi ở câu 4. Mỗi chỗ ở câu 2, 3, 5 thì sửa, hoặc ghi lý do vì sao giữ. Sửa nhiều thì cho một người nghe mới đọc lại, vì người cũ đã biết đáp án.
