# Phân tích và thiết kế: tra cứu giao dịch theo mã

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `find_transaction` | `codes`: list[str]; `target`: str; `index`: int (mặc định 0, không âm). | int: vị trí đầu tiên tính từ 0, xét từ `index`; không tìm thấy trả về `-1`. | Chuẩn hóa cả hai mã; mã trùng lấy vị trí đầu tiên; list rỗng trả `-1`; mã trống vẫn so sánh theo quy tắc chuẩn hóa; tìm mã cuối trong 600 giao dịch trả `599`. |
| `count_matches` | `codes`: list[str]; `target`: str; `index`: int (mặc định 0, không âm). | int: số lần mã xuất hiện từ `index` trở đi. | Chuẩn hóa cả hai mã; đếm đủ mã trùng; list rỗng trả `0`; mã trống vẫn so sánh theo quy tắc chuẩn hóa; 600 giao dịch vẫn đếm được. |
| `search_message` | `codes`: list[str]; `target`: str. | str: thông báo tìm thấy ở dòng tính từ 1 hoặc không tìm thấy. | In mã đã chuẩn hóa; mã trùng in dòng đầu và số lần; list rỗng báo không tìm thấy; mã trống báo `Mã giao dịch trống, vui lòng nhập lại.`; mã cuối trong 600 giao dịch in dòng 600. |

Không thay đổi `codes`. Hàm thông báo kiểm tra mã trống trước khi tìm; hai hàm đệ quy bên dưới vẫn thực hiện đúng hợp đồng so sánh mã sau chuẩn hóa, kể cả nếu dữ liệu có mã rỗng. Với danh sách mẫu không có mã rỗng, chúng trả `-1` và `0` tương ứng khi target chỉ có khoảng trắng.

## 2. Ba câu hỏi kiểm tra

| Câu hỏi | find_transaction | count_matches |
|---|---|---|
| Cơ sở | Nếu `index >= len(codes)`, trả `-1`. Nếu mã tại `index` khớp, trả `index`. | Nếu `index >= len(codes)`, trả `0`. |
| Phần ghép | Nếu chưa khớp, trả nguyên kết quả của lời gọi với `index + 1`. Không cộng thêm vào vị trí vì index đã là vị trí tuyệt đối. | Cộng 1 nếu mã hiện tại khớp (ngược lại cộng 0) vào số lần khớp của phần còn lại. |
| Tiến về cơ sở | Mỗi lần đệ quy tăng `index` lên 1, giảm số phần tử chưa xét đi 1. | Mỗi lần đệ quy tăng `index` lên 1 đến khi hết danh sách. |

## 3. Cắt list và truyền vị trí

| Cách | Số phần tử bị sao chép với n giao dịch |
|---|---|
| `codes[1:]` | Xấu nhất: `(n-1) + (n-2) + ... + 1 + 0 = n(n-1)/2`, tức O(n²) lượt sao chép tham chiếu. |
| `index` | 0 phần tử; mọi lời gọi dùng chung danh sách gốc và chỉ tăng chỉ số. |

Với 600 giao dịch, cắt list sao chép tổng cộng 179.700 tham chiếu trong trường hợp duyệt hết. Với cách truyền vị trí, không sao chép phần tử nào. Trong đệ quy cắt list thông thường, các bản sao còn được giữ trên stack nên bộ nhớ phụ xấu nhất O(n²); truyền index chỉ cần O(n) cho stack. Chọn truyền index để không sửa list và không tạo list mới ở mỗi lời gọi.

## 4. Chạy tay find_transaction(["A", "B", "C"], "C")

| Lời gọi | index | Mã đang xét | Hành động | Giá trị trả về khi quay lên |
|---|---:|---|---|---:|
| 1 | 0 | A | Không khớp, gọi với index 1 | 2 |
| 2 | 1 | B | Không khớp, gọi với index 2 | 2 |
| 3 | 2 | C | Khớp, trả về index 2 | 2 |

Thứ tự đi xuống: `0 → 1 → 2`. Thứ tự quay lên: `2 → 2 → 2`. Kết quả cuối là `2`, tức dòng thứ 3.

## 5. Call stack khi tìm ở dòng 600; trường hợp 5.000 giao dịch

Giả sử mã chỉ xuất hiện ở dòng 600, stack của `find_transaction` tại thời điểm tìm thấy:

```text
Đỉnh stack
┌───────────────────────────────────┐
│ index = 599: tìm thấy, trả 599     │
├───────────────────────────────────┤
│ index = 598: chờ kết quả           │
├───────────────────────────────────┤
│ index = 597: chờ kết quả           │
├───────────────────────────────────┤
│ ...                               │
├───────────────────────────────────┤
│ index = 1: chờ kết quả             │
├───────────────────────────────────┤
│ index = 0: chờ kết quả             │
└───────────────────────────────────┘
Đáy stack
```

Có 600 frame của hàm tìm kiếm, chưa tính các frame bên ngoài và lời gọi chuẩn hóa tạm thời. Khi trả về, mọi frame nhận và trả lại `599`. Hàm đếm duyệt đủ 600 phần tử và có thêm trường hợp cơ sở `index = 600`, nên tối đa 601 frame của chính hàm đếm. Hai hàm chạy lần lượt, không cộng dồn độ sâu stack.

Python trên môi trường kiểm thử có giới hạn đệ quy 1.000 (`sys.getrecursionlimit()`). Dữ liệu 600 phần tử chạy thành công; nếu có 5.000 giao dịch và phải duyệt hết, hai hàm đệ quy tuyến tính có thể phát sinh `RecursionError` trước khi đến cuối. Không nên chỉ tăng giới hạn đệ quy tùy tiện. Trong hệ thống thực tế có thể dùng vòng lặp (O(n) thời gian, O(1) bộ nhớ phụ), hoặc nếu vẫn phải dùng đệ quy thì chia khoảng chỉ số làm đôi để giảm độ sâu xuống O(log n), không cắt list. Bài hiện tại giữ đúng đệ quy theo vị trí như đề yêu cầu.

## 6. Độ phức tạp

| Hàm | Thời gian | Bộ nhớ phụ |
|---|---|---|
| `find_transaction` | O(n) xấu nhất, O(1) nếu khớp ngay vị trí đầu | O(n) xấu nhất do call stack |
| `count_matches` | O(n) | O(n) do call stack |
| `search_message` | O(n) xấu nhất; O(1) nếu mã trống | O(n) xấu nhất do call stack; hai hàm thực hiện lần lượt |

Giả sử độ dài mã giao dịch được giới hạn, việc chuẩn hóa và so sánh một cặp mã được coi là O(1). Nếu độ dài mã tối đa là L và không cố định, thời gian xấu nhất là O(nL); các chuỗi chuẩn hóa cũng cần được tính đến khi phân tích bộ nhớ theo L.

Số lời gọi (tính cả lần gọi đầu tiên của từng hàm đệ quy, bắt đầu tại index 0):

- Nếu tìm thấy lần đầu tại vị trí p (0 ≤ p < n): `find_transaction` có p + 1 lời gọi, `count_matches` có n + 1 lời gọi (kể cả cơ sở). Tổng là n + p + 2.
- Xấu nhất khi khớp ở vị trí n - 1: tổng 2n + 1 lời gọi; với n = 600 là 1.201. Nếu tính cả `search_message` thì là 1.202.
- Không tìm thấy: chỉ gọi `find_transaction`, tổng n + 1 lời gọi; không cần gọi hàm đếm.
- Mã trống: không gọi hai hàm đệ quy, trả thông báo ngay.

## 7. Bộ dữ liệu thử

Quy ước `C = ["MM2401", " mm2402", "MM2403 ", "MM2402", "MM2405"]`; `D = [f"MM{k:05d}" for k in range(600)]`. Hai cột kết quả ghi lần lượt `(find_transaction, count_matches, search_message)` với index mặc định 0.

| Trường hợp | Đầu vào (codes, target) | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|---|
| Bình thường | C, `"MM2403"` | (2, 1, Tìm thấy MM2403 ở dòng 3.) | (2, 1, Tìm thấy MM2403 ở dòng 3.) |
| Bẫy 1 | C, `"mm2405 "` | (4, 1, Tìm thấy MM2405 ở dòng 5.) | (4, 1, Tìm thấy MM2405 ở dòng 5.) |
| Bẫy 2 | C, `"MM2402"` | (1, 2, Tìm thấy MM2402 ở dòng 2 (mã xuất hiện 2 lần, cần kiểm tra trùng).) | (1, 2, Tìm thấy MM2402 ở dòng 2 (mã xuất hiện 2 lần, cần kiểm tra trùng).) |
| Không tồn tại | C, `"MM9999"` | (-1, 0, Không tìm thấy giao dịch MM9999.) | (-1, 0, Không tìm thấy giao dịch MM9999.) |
| Bẫy 3 | [], `"MM2401"` | (-1, 0, Không tìm thấy giao dịch MM2401.) | (-1, 0, Không tìm thấy giao dịch MM2401.) |
| Bẫy 4 | C, `"   "` | (-1, 0, Mã giao dịch trống, vui lòng nhập lại.) | (-1, 0, Mã giao dịch trống, vui lòng nhập lại.) |
| Bẫy 5 | D, `"MM00599"` | (599, 1, Tìm thấy MM00599 ở dòng 600.) | (599, 1, Tìm thấy MM00599 ở dòng 600.) |

Kiểm tra bổ sung: với C, target `MM2402` và index = 2, kết quả tìm là 3 và số lần là 1; với index = 5, kết quả là -1 và 0. Kiểm tra danh sách không thay đổi sau các thao tác và không dùng vòng lặp, cắt list, `.index()`, `.count()` hoặc `in` trên list trong hai hàm đệ quy: đều đạt.

Môi trường chạy thực tế: Python 3.13.5. Các ca trên đã được chạy kiểm thử độc lập; kịch bản chạy thử in đúng sáu dòng. Chưa chạy trực tiếp `kiem_tra.py` gốc vì môi trường không tải được tệp; cần chạy lại tệp gốc trên máy cá nhân.
