# Phân tích và thiết kế: thứ tự lên máy bay Vietjet

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem thứ tự | Danh sách khách đang chờ | Các dòng `1. VJ1004 \| Hỗ trợ đặc biệt \| ghế 18B` | Rỗng: `Không còn khách chờ`; không thay đổi danh sách check-in |
| 2. Check-in | Mã vé, nhóm, ghế (chuỗi) | `Đã check-in VJ1007`; thêm bản ghi chuẩn hóa vào cuối danh sách | Sai định dạng, nhóm không hợp lệ, mã vé hoặc ghế trùng: báo lỗi, không thêm khách |
| 3. Mời khách | Số khách k (chuỗi nhập) | `Mời lên máy bay: VJ1004, VJ1002`; xóa đúng k khách đầu theo thứ tự ưu tiên | k = 0, âm, lớn hơn n, không phải số nguyên: báo lỗi, không xóa khách; mời hết thì danh sách rỗng |
| 4. Thoát | Lựa chọn `4` | `Còn <n> khách chờ. Tạm biệt!` | Hoạt động cả khi n = 0 |

Các hàm nghiệp vụ trả kết quả hoặc phát sinh `ValueError`; chỉ menu gọi `input()` và `print()`:

- `parse_seat(text)` trả `(hàng, chữ)`; bỏ khoảng trắng hai đầu, đổi chữ thành hoa, kiểm tra hàng 1–40 và chữ A–F.
- `group_rank(name)` trả 0, 1, 2 tương ứng Hỗ trợ đặc biệt, SkyBoss, Thường; bỏ khoảng trắng hai đầu, so sánh không phân biệt hoa thường.
- `check_in(passengers, ticket, group, seat)` trả mã vé chuẩn hóa; ví dụ `vj1007`, `thường`, `25d` thành `["VJ1007", "Thường", "25D"]`.
- `boarding_order(passengers)` trả danh sách mới; sao chép cả từng bản ghi để kết quả độc lập với dữ liệu gốc.
- `board(passengers, k_text)` trả danh sách mã vé đã mời; giữ thứ tự check-in của các khách còn lại.

Thông báo lỗi đầy đủ (menu thêm tiền tố `Lỗi: `):

| Điều kiện | Thông báo |
|---|---|
| Vé không gồm VJ và đúng 4 chữ số 0–9 | `Mã vé phải có dạng VJ và 4 chữ số` |
| Vé đã có trong danh sách chờ | `Hành khách đã check-in: <mã>` |
| Nhóm ngoài ba nhóm quy định | `Nhóm phải là một trong: Hỗ trợ đặc biệt, SkyBoss, Thường` |
| Ghế sai cấu trúc hoặc ngoài phạm vi | `Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F` |
| Ghế trùng sau chuẩn hóa, kể cả `31f` | `Ghế 31F đã có người` |
| k không hợp lệ với n khách chờ | `Số khách phải từ 1 đến <n>` |

Nếu danh sách rỗng, mọi yêu cầu mời khách đều không hợp lệ và báo `Số khách phải từ 1 đến 0` theo mẫu lỗi. Lựa chọn menu khác 1–4 in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.`

## 2. Luồng chương trình

1. Khởi tạo sáu khách bằng `make_passengers()`.
2. In menu, đọc lựa chọn dưới dạng chuỗi.
3. Chọn 1: lấy bản sao đã xếp rồi in từng dòng hoặc thông báo rỗng.
4. Chọn 2: đọc đủ mã vé, nhóm, ghế; kiểm tra lần lượt định dạng vé → trùng vé → nhóm → ghế → trùng ghế. Chỉ thêm khi tất cả hợp lệ.
5. Chọn 3: đọc k; kiểm tra trước khi thay đổi dữ liệu; xếp trên bản sao, lấy k khách đầu, xóa các mã tương ứng trong danh sách chờ rồi in kết quả.
6. Chọn 4: in số khách còn chờ và kết thúc. Lựa chọn khác: báo menu sai.
7. Bắt `ValueError`, in thông báo và quay lại menu. Khi kết thúc luồng nhập hoặc nhấn Ctrl+C, thông báo số khách còn chờ rồi kết thúc bình thường.

Không lưu lịch sử khách đã lên máy bay: kiểm tra trùng áp dụng cho danh sách đang chờ mà các hàm nhận vào.

## 3. Khóa so sánh ba tiêu chí

Với mỗi khách, dùng khóa tuple `(group_rank(nhóm), -hàng, chữ_ghế)` và so sánh tăng dần từ trái sang phải. Số âm đảo thứ tự hàng: -31 < -12 nên hàng 31 đứng trước hàng 12. Chỉ khi hai nhóm bằng nhau mới xét hàng; chỉ khi cả nhóm và hàng bằng nhau mới xét chữ ghế.

Ví dụ: VJ1004 có khóa `(0, -18, 'B')`, VJ1002 có `(1, -2, 'A')`, VJ1005 có `(2, -31, 'A')`, VJ1003 có `(2, -31, 'F')`. Vì vậy VJ1004 trước VJ1002, còn VJ1005 trước VJ1003.

## 4. Insertion sort: giải thuật, lưu đồ, chạy tay

Mã giả:

```text
ordered ← bản sao từng bản ghi trong passengers
Với i từ 1 đến độ dài ordered - 1:
    current ← ordered[i]
    current_key ← khóa(current)
    j ← i - 1
    Trong khi j >= 0 và khóa(ordered[j]) > current_key:
        ordered[j + 1] ← ordered[j]
        j ← j - 1
    ordered[j + 1] ← current
Trả ordered
```

Trước mỗi lượt i, đoạn từ 0 đến i−1 đã có thứ tự. Dịch các khách có khóa lớn hơn sang phải tạo chỗ chèn current, khiến đoạn từ 0 đến i cũng có thứ tự. Khi kết thúc, toàn bộ danh sách có thứ tự. So sánh `>` giữ tính ổn định: các khóa bằng nhau không vượt qua nhau. Không dùng hàm sắp xếp có sẵn.

```mermaid
flowchart TD
    A([Bắt đầu]) --> B[Sao chép bản ghi; i = 1]
    B --> C{i nhỏ hơn n?}
    C -- Không --> H([Trả bản sao đã xếp])
    C -- Có --> D[Lưu current, khóa; j = i - 1]
    D --> E{j >= 0 và khóa phần tử j lớn hơn khóa current?}
    E -- Có --> F[Dịch phần tử j sang j + 1; giảm j]
    F --> E
    E -- Không --> G[Chèn current tại j + 1; tăng i]
    G --> C
```

Chạy tay với sáu khách mẫu, ký hiệu 1001 là VJ1001:

| Lượt | Khách chèn và các khách bị dịch | Danh sách sau lượt |
|---|---|---|
| Ban đầu | Chưa chèn | 1001, 1002, 1003, 1004, 1005, 1006 |
| i = 1 | 1002; dịch 1001 vì SkyBoss ưu tiên hơn Thường | 1002, 1001, 1003, 1004, 1005, 1006 |
| i = 2 | 1003; dịch 1001 vì hàng 31 trước hàng 12 | 1002, 1003, 1001, 1004, 1005, 1006 |
| i = 3 | 1004; dịch 1001, 1003, 1002 vì nhóm hỗ trợ ưu tiên nhất | 1004, 1002, 1003, 1001, 1005, 1006 |
| i = 4 | 1005; dịch 1001 và 1003 vì 31A trước 12C và 31F | 1004, 1002, 1005, 1003, 1001, 1006 |
| i = 5 | 1006; dịch 1001, 1003, 1005; dừng sau 1002 vì hàng 2 trước hàng 1 | 1004, 1002, 1006, 1005, 1003, 1001 |

Kết quả: Hỗ trợ đặc biệt 18B → SkyBoss 2A → SkyBoss 1C → Thường 31A → Thường 31F → Thường 12C.

Độ phức tạp: tốt nhất O(n) khi danh sách đã có thứ tự, trung bình và xấu nhất O(n²); bộ nhớ phụ O(n) cho bản sao. Khóa ghế có độ dài giới hạn nên mỗi lần so sánh tốn O(1). Danh sách gần có thứ tự cần ít lần dịch, phù hợp với Insertion sort; việc xem thứ tự không làm thay đổi thứ tự check-in gốc.
