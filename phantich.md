# Phân tích và thiết kế: hợp nhất đơn flash sale Shopee

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem đơn hai máy chủ | Không (dữ liệu từ `make_servers()`) | Danh sách đơn của Máy chủ A và Máy chủ B | Không sửa hai máy chủ; nếu rỗng thì không in dòng đơn |
| 2. Chọn giải pháp | `str` (`"1"` hoặc `"2"`) | `Đang dùng giải pháp <1/2>` | `Lỗi: Giải pháp phải là 1 hoặc 2` |
| 3. Xem danh sách hợp nhất | Không (dùng giải pháp hiện tại) | Các dòng đơn đã xếp + `Giải pháp <g>: <n> đơn, <c> phép so sánh` | Cùng thời điểm: A trước B; danh sách rỗng vẫn trả list mới |
| 4. Phân bổ hàng | `str` (số nguyên `1..100000`) | `<mã> nhận <k> sp` và `Giao cho <n> đơn` | `Lỗi: Số hàng phải là số nguyên từ 1 đến 100000`; hết hàng giữa đơn chỉ giao phần còn lại |
| 5. Đo so sánh | Không (mặc định `n = 2000, 4000, 8000`) | Bảng `n \| giải pháp 1 (ms) \| giải pháp 2 (ms) \| so sánh 1 \| so sánh 2` | Không dùng `sort()`, `sorted()`; `merge_v2` 200.000 đơn < 2s |
| 6. Thoát | Không | `Tạm biệt!` | Thoát vòng lặp sạch, không crash |

## 2. Luồng chương trình

1. Khởi tạo `server_a, server_b = make_servers()`, `current_algo = "2"`, `merged_cache = None`.
2. In menu chính và đọc lựa chọn `1-6`.
3. Xử lý nhánh tương ứng; mọi `ValueError` từ `choose()` / `allocate()` được bắt và in `Lỗi: <thông báo>`, không làm dừng chương trình.
4. Khi chọn `6`, in `Tạm biệt!` và kết thúc.

## 3. Hai giải pháp: ý tưởng, hình, mã giả

- **Giải pháp 1 (`merge_v1`)**: Nối `combined = server_a + server_b` rồi chạy Merge sort tự viết (đệ quy chia đôi, trộn dùng `<=`).
  - Mã giả:
    ```text
    merge_v1(A, B):
        return merge_sort_count(A + B)
    ```
- **Giải pháp 2 (`merge_v2`)**: Kỹ thuật hai con trỏ `i = 0, j = 0` đi qua `A` và `B` một lần; mỗi bước so `A[i].time <= B[j].time` (tăng `cmp`), cuối cùng nối phần dư.
- **Hình hợp nhất 8 đơn mẫu** (thời điểm):
  - `A`: `[01, 03(A4), 03(A5), 07]`
  - `B`: `[02, 03(B3), 05, 06]`
  - Kết quả: `[01, 02, 03(A4), 03(A5), 03(B3), 05, 06, 07]`

## 4. Số phép so sánh; tính ổn định của giải pháp 1

- Trên dữ liệu mẫu: `merge_v1` tốn **15** phép so sánh, `merge_v2` tốn **7** phép so sánh.
- Độ phức tạp số phép so sánh:
  - `merge_v1`: $O(n \log n)$ (với $n = |A| + |B|$).
  - `merge_v2`: $\Theta(n)$ (tối đa $|A| + |B| - 1$, bằng `0` nếu một bên rỗng).
- **Tính ổn định của giải pháp 1**: Do nối `A` trước `B` và dùng điều kiện `<=` khi trộn trong Merge sort, các phần tử có cùng khóa thời điểm giữ nguyên thứ tự tương đối ban đầu (đơn của A đứng trước đơn của B, và trong A thì `SP10004` trước `SP10005`).

## 5. So sánh 5 tiêu chí và số đo

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ | Chậm hơn do chia/trộn nhiều tầng | Rất nhanh, một lượt quét tuyến tính |
| Bộ nhớ | Tốn thêm bộ nhớ tạm qua các tầng đệ quy | Chỉ tạo một mảng kết quả đầu ra |
| Độ dễ đọc | Dài hơn (cần hàm Merge sort) | Ngắn gọn, trực quan (2 con trỏ) |
| Dễ bảo trì | Nhiều nhánh hơn | Ít nhánh, dễ kiểm soát bất biến |
| Phù hợp bối cảnh | Dự phòng khi đầu vào chưa xếp | Tối ưu nhất cho 2 máy chủ đã xếp |

Phiên bản Python, máy đo: chạy thực tế trên môi trường của bạn bằng `python kiem_tra.py` (mẫu tham chiếu đề bài trên Python 3.13.18: `2000: 2.1 / 0.2 ms`, `4000: 4.2 / 0.4 ms`, `8000: 9.8 / 0.9 ms`).

## 6. Lựa chọn

- **Chọn mặc định**: **Giải pháp 2 (`merge_v2`)** vì đúng kết quả, ít phép so sánh hơn, đáp ứng 200.000 đơn < 2 giây.
- **Khi nào vẫn cần Giải pháp 1 (`merge_v1`)**: Khi máy chủ gửi dữ liệu **chưa được sắp xếp** theo thời điểm hoặc cần đối chiếu kết quả/số liệu trong quá trình kiểm thử. 