# Phân tích và thiết kế: hệ thống công thức khuyến mãi Haravan

## 1. Input, output và luồng chương trình

### Input / output theo chức năng

| Chức năng | Input | Output khi thành công | Khi dữ liệu không hợp lệ |
|---|---|---|---|
| 1. Xem giá khuyến mãi | Không cần nhập; dùng công thức hiện tại của `Shop`. | In công thức và từng dòng `mã | tên | giá gốc -> giá khuyến mãi`, tiền được định dạng có dấu chấm và `đ`. | Công thức hiện tại chỉ được đổi qua chức năng 2 nên luôn hợp lệ. |
| 2. Đổi công thức | Một công thức hậu tố; `gia` đại diện cho giá của từng sản phẩm. | Chuẩn hóa khoảng trắng, kiểm tra trên cả ba sản phẩm, sau đó in `Đã áp dụng: <công thức>`. | In `Lỗi: <thông báo>`; công thức cũ được giữ nguyên nếu biểu thức sai, chia 0 hoặc làm bất kỳ sản phẩm nào bị âm. |
| 3. Thử công thức | Chọn giải pháp 1 hoặc 2, nhập công thức và giá gốc nguyên không âm. | In `Kết quả: <số tiền>`. | Công thức sai báo lỗi của bộ tính; giá sai báo `Lỗi: Giá gốc phải là số nguyên không âm.`; lựa chọn giải pháp sai báo `Lựa chọn không hợp lệ.` |
| 4. Đo hai giải pháp | Không cần nhập; chạy với `n = 1.000, 2.000, 4.000`. | In bảng `n | giải pháp 1 (ms) | giải pháp 2 (ms)`. | Không có input người dùng cần xác thực. |
| 5. Thoát | Chọn `5`. | In `Đã lưu công thức. Tạm biệt!` rồi kết thúc. | Nếu luồng nhập đóng giữa chừng, chương trình cũng thoát an toàn. |

### Các bẫy dữ liệu bắt buộc

1. **Thứ tự toán hạng:** toán tử luôn tính `a op b`, trong đó `a` được lấy trước `b`. Vì vậy `5 3 -` cho `2`, `10 3 /` cho `3`.
2. **Thiếu/thừa toán hạng:** `gia +`, `1 2`, `+` và chuỗi rỗng đều báo `Biểu thức không hợp lệ`. Khi duyệt, toán tử không có đủ hai giá trị bên trái báo lỗi ngay; kết thúc mà stack còn nhiều hơn một giá trị cũng báo lỗi.
3. **Phần lạ:** `%`, `-5` và tên không phải `gia` đều báo `Biểu thức không hợp lệ`. Các hằng số hợp lệ là số nguyên không âm viết liền.
4. **Thứ tự lỗi:** toán tử được thực thi từ trái sang phải. `1 0 / +` thực hiện phép chia trước nên báo `Không chia được cho 0`; `1 + 0 /` thiếu toán hạng tại `+` trước khi đến phép chia nên báo `Biểu thức không hợp lệ`.
5. **Nhập sai:** công thức làm giá một sản phẩm âm bị từ chối, công thức cũ không đổi; chuỗi giá nhập ở chức năng 3 phải là số nguyên không âm; lựa chọn chính không phải số báo `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`, còn số ngoài 1-5 hoặc lựa chọn phụ sai báo `Lựa chọn không hợp lệ.`. Các lỗi này không làm dừng vòng lặp CLI.

### Luồng chương trình

```text
Tạo Shop với ba sản phẩm và công thức "gia"
Lặp:
    In menu chính, đọc lựa chọn
    Nếu lựa chọn 1: tính công thức hiện tại cho từng sản phẩm, in giá
    Nếu lựa chọn 2:
        Đọc công thức; chuẩn hóa khoảng trắng
        Tính thử trên từng sản phẩm bằng eval_v2
        Nếu có lỗi hoặc có giá âm: báo lỗi, không thay đổi công thức
        Nếu tất cả hợp lệ: lưu công thức mới và xác nhận
    Nếu lựa chọn 3:
        Đọc lựa chọn giải pháp, công thức, giá gốc
        Xác thực giá; gọi eval_v1 hoặc eval_v2; in kết quả hoặc lỗi
    Nếu lựa chọn 4: đo hai hàm với các kích thước yêu cầu, in bảng
    Nếu lựa chọn 5: in lời chào và kết thúc
    Nếu lựa chọn sai: báo lỗi, tiếp tục lặp
```

Hai hàm đánh giá dùng chung `to_tokens` để nhận diện phần tử và `apply` để thực hiện phép toán. Vì vậy đầu vào lạ và chia cho 0 có cùng loại/thông báo lỗi ở cả hai cách.

## 2. Hai giải pháp

### Giải pháp 1: tìm toán tử đầu tiên và rút gọn danh sách

Sau khi tách công thức thành danh sách token, lặp khi còn nhiều hơn một phần tử:

1. Tìm toán tử đầu tiên từ trái sang phải.
2. Nếu không có toán tử hoặc không có đủ hai toán hạng đứng ngay trước nó, báo `Biểu thức không hợp lệ`.
3. Tính toán hạng trái với toán hạng phải bằng `apply`.
4. Tạo danh sách mới bằng cách thay ba phần tử vừa tính bằng kết quả.
5. Khi còn đúng một số nguyên, trả số đó; nếu không thì biểu thức không hợp lệ.

Mã giả:

```text
tokens = tách công thức (gia được thay bằng giá gốc)
trong khi số token > 1:
    i = vị trí toán tử đầu tiên
    nếu i không tồn tại hoặc i < 2: báo biểu thức không hợp lệ
    value = apply(tokens[i], tokens[i - 2], tokens[i - 1])
    tokens = tokens trước i-2 + [value] + tokens sau i
nếu không còn đúng một số: báo biểu thức không hợp lệ
trả token duy nhất
```

### Giải pháp 2: stack (ngăn xếp), duyệt một lượt

Đọc token từ trái sang phải. Gặp số thì đẩy vào stack. Gặp toán tử thì cần ít nhất hai số; lấy `b` ra trước, rồi lấy `a`, tính `a op b` và đẩy kết quả trở lại. Cuối công thức, stack phải có đúng một giá trị.

Mã giả:

```text
stack = rỗng
với mỗi token:
    nếu token là số: đẩy token vào stack
    nếu token là toán tử:
        nếu stack có ít hơn hai giá trị: báo biểu thức không hợp lệ
        b = lấy giá trị trên cùng
        a = lấy giá trị trên cùng tiếp theo
        đẩy apply(token, a, b) vào stack
nếu stack không có đúng một giá trị: báo biểu thức không hợp lệ
trả giá trị duy nhất
```

### Chạy tay `gia 3 + 2 * 1 - 4 /` với `gia = 1.000`

Giá trị trung gian theo thứ tự toán tử:

| Token được xử lý | Giải pháp 1: danh sách sau rút gọn | Giải pháp 2: stack sau xử lý |
|---|---|---|
| Khởi đầu / `gia` | `[1000, 3, +, 2, *, 1, -, 4, /]` | `[1000]` |
| `3 +` | `[1003, 2, *, 1, -, 4, /]` | `[1003]` |
| `2 *` | `[2006, 1, -, 4, /]` | `[2006]` |
| `1 -` | `[2005, 4, /]` | `[2005]` |
| `4 /` | `[501]` | `[501]` |

Kết quả là `501`, bởi `/` là chia lấy phần nguyên: `2005 // 4`.

### Số phần tử được duyệt và chép

Gọi `m` là tổng số token (với biểu thức hậu tố nhị phân hợp lệ có `n` toán tử thì `m = 2n + 1`).

- **Giải pháp 1:** tách token tốn `O(m)`. Mỗi vòng tìm toán tử đầu tiên và tạo danh sách rút gọn; riêng phép tạo danh sách phải chép một phần lớn phần còn lại. Có `n` lần tạo danh sách, tổng số token bị chép trong trường hợp xấu là `O(n²)` (với `n` toán tử thì tổng kích thước danh sách ở các lượt giảm xấp xỉ `2n + (2n-2) + ... + 2`). Việc tìm toán tử cũng có thể tốn tổng `O(n²)` ở biểu thức có nhiều toán hạng đầu trước các toán tử. Độ phức tạp thời gian tổng quát là `O(m²)`. Bộ nhớ phụ cực đại là `O(m)`, dù tổng lượng danh sách tạm được cấp phát qua các lượt có thể là `O(m²)`.
- **Giải pháp 2:** tách token `O(m)`, sau đó đọc mỗi token một lần; mỗi toán tử lấy hai phần tử và đẩy một kết quả. Tổng thời gian `O(m)`; stack cần tối đa `O(m)` phần tử trong trường hợp xấu. Không tạo lại toàn bộ danh sách sau mỗi toán tử.

## 3. So sánh và kết luận

Số đo dưới đây được lấy bằng `benchmark` trên Python **3.14.6**, môi trường `.venv` của máy chạy bài. Mỗi kích thước đo một lượt, thời gian được làm tròn đến một chữ số thập phân; số đo thực tế có thể khác theo máy và tải hệ thống.

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---:|---:|---:|
| 1.000 | 2.7 | 0.3 |
| 2.000 | 8.2 | 0.5 |
| 4.000 | 24.4 | 1.1 |

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ | `O(m²)` tổng quát; số đo tăng khi công thức dài hơn. | `O(m)`; nhanh hơn rõ rệt trong các số đo trên. |
| Bộ nhớ phụ | `O(m)` phần đang tồn tại, nhưng phải tạo nhiều danh sách tạm trong quá trình rút gọn. | `O(m)` cho stack; không phải chép lại danh sách theo từng toán tử. |
| Độ dễ đọc | Ý tưởng rút gọn trực tiếp, dễ hình dung với công thức ngắn. | Cần hiểu quy tắc LIFO và thứ tự lấy toán hạng. |
| Dễ bảo trì | Cấu trúc đơn giản nhưng thao tác cắt/ghép danh sách dễ làm giảm hiệu năng nếu mở rộng. | Quy tắc duyệt token và xử lý toán tử tập trung; độ phức tạp dự đoán được. |
| Phù hợp bối cảnh | Tốt để minh họa cách làm ban đầu và đối chiếu. | Phù hợp công thức dài; đạt yêu cầu công thức 200.001 phần trong dưới 1 giây ở kiểm thử. |

**Lựa chọn:** dùng `eval_v2` cho nghiệp vụ của Shop, vì công thức có thể dài và giải pháp stack chạy tuyến tính, không phải sao chép lại danh sách ở mỗi toán tử. Giữ `eval_v1` làm bản đơn giản để học và đo so sánh. Dù dùng hai cách cài đặt khác nhau, cả hai đều dùng chung quy tắc token hóa và hàm thực hiện phép toán để thống nhất kết quả và thông báo lỗi.
