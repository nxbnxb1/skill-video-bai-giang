# Tra cách phát âm

Làm sau khi viết lời, trước khi tạo giọng. Máy đọc sai một thuật ngữ thì sai suốt bài, và người học mang cách đọc sai đó đi nói với người khác. Đoán theo mặt chữ rất hay hỏng: từng có bài đọc *feedback* thành "phít-bách", và 13 thuật ngữ tiếng Anh không hề có cách đọc.

## Làm thế nào

```bash
python <skill>/scripts/chung/phat_am.py <dự án>/b01          # còn từ nào chưa tra
python <skill>/scripts/chung/phat_am.py <dự án>/b01 --tra    # lấy phiên âm quốc tế, ghi gợi ý vào <dự án>/phat-am.json
```

Rồi mở `phat-am.json`, mỗi từ điền:

```json
"margin": {"doc": ["ma-dìn"], "kieu": "tieng-anh", "ipa": "ˈmɑɹ.d͡ʒɪn", "nguon": "https://en.wiktionary.org/wiki/margin"},
"Åström": {"trang": "Karl Johan Åström", "doc": [], "kieu": "", "ipa": "", "nguon": ""}
```

- `ipa`: chọn **một** phiên âm trong `goi_y`, đúng tiếng gốc và đúng nghĩa. Một từ có thể có nhiều trang, nhiều nghĩa (*Bode* là tên người, *bode* là động từ).
- `doc`: viết lại phiên âm đó bằng vần tiếng Việt, nối bằng gạch ngang. Được ghi vài cách viết, máy thử hết và giữ bản rõ nhất, nên **cách nào ghi vào cũng phải đúng**.
- `kieu`: `am-goc` (gần tiếng gốc của tên), `tieng-anh`, `quen-dung` (cách đọc đã quen trong sách giáo khoa, từ điển tiếng Việt; ghi sách nào vào `nguon`), `chu-cai` (viết tắt đọc từng chữ), `giu-nguyen` (để nguyên chữ cho máy đọc tiếng Anh), `binh-thuong` (không tra được phiên âm, để máy tự đọc).
- Không thấy phiên âm: tên người thì thêm `trang` là họ tên đầy đủ trên Wikipedia rồi `--tra` lại. Vẫn không có thì mở Cambridge, Merriam-Webster (tiếng Anh), Duden (Đức), Larousse (Pháp), Forvo hoặc trang của chính người đó. Vẫn không có nguồn thì để `"kieu": "binh-thuong"`: máy đọc như bình thường, không chặn việc tạo giọng. `--tra` tự ghi kiểu này cho từ không thấy phiên âm. Đừng bịa phiên âm hay nguồn để điền cho đủ. Lúc giao, liệt kê các từ này để người dùng biết chỗ nào chưa chắc.

Xong khi lệnh in "Phát âm đạt.". Khâu tạo giọng tự tra những từ chưa ai tra, và chỉ chặn khi có phiên âm rồi mà chưa viết cách đọc, hoặc cách đọc viết sai vần.

Tên hay gặp đã tra sẵn trong `scripts/chung/phat_am_san.json`. Bảng `doc.py` là cách viết máy đọc được, chưa phải bằng chứng là đúng, nên từ chỉ có ở đó vẫn phải tra.

## Chọn cách đọc nào

1. Có cách đọc tiếng Việt đã quen và ghi trong sách giáo khoa hay từ điển (Niu-tơn, Pi-ta-go, Ác-si-mét) thì dùng cách đó.
2. Tên người: theo tiếng gốc của người đó, viết bằng vần Việt gần nhất. Người ấy sống và được gọi ở nước khác thì theo cách người ta gọi họ.
3. Thuật ngữ tiếng Anh: đọc tiếng Anh, nhưng chỉ ở lần đầu giới thiệu. Sau đó gọi bằng tên tiếng Việt.
4. Viết tắt: đọc chữ cái theo **một** kiểu trong cả khóa (toàn kiểu Việt hoặc toàn kiểu Anh), trừ khi trong nghề ai cũng đọc liền thành một từ.
5. Một từ một cách đọc trong mọi bài.

## Đổi phiên âm sang vần Việt

| Âm | Viết | Ví dụ |
|---|---|---|
| eɪ | ây | gain → gên hoặc ghên; phase → phây |
| oʊ, əʊ | âu | pole → pâu |
| æ | e | back → béc (không phải "bách") |
| ʌ | ă, ơ | function → phăng-sần |
| ɜː, ɝ, ə | ơ | learning → lơ-ninh |
| iː / ɪ | i | feedback → phít-béc |
| θ | th hoặc t | theorem → thia-rầm |
| ð | d | |
| ʃ | s | attention → ơ-ten-sần |
| dʒ, ʒ | gi hoặc d | margin → ma-dìn |
| tʃ | ch | |
| z | d hoặc gi | |
| w | u, qu | query → quia-ri |
| cụm phụ âm đầu | tách bằng "ơ" ngắn | stride → xờ-trai |
| âm cuối s, z, l | bỏ hoặc nhập vào vần | softmax → sóp-mắc |

Thanh điệu bắt chước trọng âm: tiếng mang trọng âm để thanh ngang hoặc sắc, tiếng nhẹ để thanh huyền.

## Giới hạn

Máy nghe lại chỉ cho biết chữ có rõ không, không cho biết phát âm có đúng không. Người biết nghe là người dùng. Với bài đầu tiên của một loạt, liệt kê 5–10 thuật ngữ nhắc nhiều nhất kèm mốc thời gian và nhờ họ nghe thử.
