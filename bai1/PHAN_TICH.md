# Phân tích và thiết kế: tổng đài Mobifone

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem hàng chờ | Không có (chỉ nhập lựa chọn `"1"`, str) | `1. CG001 \| 0901234567` ... mỗi cuộc gọi một dòng, rồi `Đang chờ: <n> cuộc gọi` | Hàng trống: không có dòng cuộc gọi, in `Đang chờ: 0 cuộc gọi` |
| 2. Có cuộc gọi đến | Số điện thoại (str), bỏ khoảng trắng hai đầu | `Đã xếp CG004 (0977555888), vị trí 3.` | Sai định dạng (thiếu/thừa chữ số, không bắt đầu bằng 0, có chữ, rỗng): `Lỗi: Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0`. Số đang chờ: `Lỗi: Số 0912000111 đang trong hàng chờ`. Số đã được nghe xong thì xếp lại bình thường, mã mới (CG005...) |
| 3. Nhận cuộc gọi | Không có | `Đang nghe CG001 (0901234567).` | Hàng trống: `Lỗi: Không có cuộc gọi đang chờ` |
| 4. Xem cuộc gọi tiếp theo | Không có | `Tiếp theo: CG002 (0912000111)`; xem hai lần vẫn như nhau, số đang chờ không đổi | Hàng trống: `Không có cuộc gọi đang chờ.` |
| 5. Thoát | Không có | `Tổng đài kết thúc ca trực. Tạm biệt!` | Lựa chọn khác 1-5 (kể cả `x`, rỗng): `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

```
queue = make_queue()
lặp mãi:
    in menu
    đọc lựa chọn (bỏ khoảng trắng); hết dữ liệu nhập thì dừng
    thử:
        "1": in từng cuộc gọi trong waiting(queue) kèm số thứ tự; in "Đang chờ: size"
        "2": đọc số điện thoại; incoming(queue, số) -> in mã, số, vị trí = queue.size()
        "3": answer(queue) -> in "Đang nghe ..."
        "4": nếu rỗng in "Không có cuộc gọi đang chờ."; ngược lại queue.peek() rồi in
        "5": in lời chào, thoát vòng lặp
        khác: in thông báo lựa chọn không hợp lệ
    bắt ValueError, IndexError: in "Lỗi: <thông báo>"  (chương trình không dừng)
```

`incoming(queue, phone_text)`:
1. `phone = phone_text.strip()`.
2. Không đủ 10 ký tự, không toàn chữ số, hoặc không bắt đầu bằng `0`: báo `ValueError` định dạng.
3. Số đã có trong `waiting(queue)`: báo `ValueError("Số <số> đang trong hàng chờ")`.
4. Tăng `queue.issued`, tạo mã `CG` + 3 chữ số, `enqueue((mã, số))`, trả về cuộc gọi.
   `issued` chỉ tăng khi xếp thành công và không bao giờ giảm, nên mã không dùng lại.

`answer(queue)`: hàng rỗng báo `ValueError("Không có cuộc gọi đang chờ")`; ngược lại trả về `queue.dequeue()`.

## 3. Sơ đồ head, tail

Hàng mẫu ban đầu (`make_queue()`), `_size = 3`:

```
head                    tail
 |                       |
 v                       v
[CG001] -> [CG002] -> [CG003] -> None
```

Nhận cuộc gọi lần 1 (`dequeue` trả CG001), `_size = 2`:

```
head           tail
 |              |
 v              v
[CG002] -> [CG003] -> None
```

Nhận lần 2 (trả CG002), `_size = 1`: `head` và `tail` cùng trỏ CG003.

```
head = tail
 |
 v
[CG003] -> None
```

Nhận lần 3 (trả CG003), `_size = 0`: lấy phần tử cuối cùng nên `head` trở thành `None`, và phải đặt thêm `tail = None`.

```
head = None
tail = None
```

Có cuộc gọi mới (CG004) khi hàng rỗng, `_size = 1`: `tail is None` nên `head` và `tail` cùng trỏ nút mới.

```
head = tail
 |
 v
[CG004] -> None
```

Nếu quên đặt `tail = None` ở bước trước, `tail` vẫn trỏ nút CG003 đã bị lấy ra; `enqueue` sẽ nối CG004 vào nút cũ đó, `head` vẫn là `None`, hàng trông như rỗng và mất cuộc gọi (đây là lỗi của bản cũ ở Bẫy 1).

## 4. Big-O và so với list

**Vì sao cần cả `head` và `tail`:** lấy ở đầu hàng nên cần `head` để lấy ngay; thêm ở cuối hàng nên cần `tail` để nối ngay. Nếu chỉ có `head`, mỗi lần thêm phải đi từ `head` đến nút cuối, mất O(n). Nếu chỉ có `tail`, không lấy được phần tử đầu hàng vì danh sách liên kết đơn chỉ đi một chiều từ đầu đến cuối.

| Phương thức | Độ phức tạp | Lý do |
|---|---|---|
| `enqueue` | O(1) | nối sau `tail`, cập nhật `tail` |
| `dequeue` | O(1) | bỏ `head`, cập nhật `head` |
| `peek` | O(1) | đọc `head.value` |
| `is_empty` | O(1) | kiểm tra `head is None` |
| `size` | O(1) | trả `_size`, không duyệt |
| `incoming` (cả hàm nghiệp vụ) | O(n) | thêm vào hàng vẫn O(1), nhưng kiểm tra số đang chờ phải duyệt hàng chờ |

**Vì sao `list.pop(0)` không phù hợp khi hàng chờ dài:** lấy phần tử đầu của list làm mọi phần tử phía sau phải dịch lên một vị trí, tốn O(n). Hàng chờ có n cuộc gọi thì mỗi lần nhận mất thời gian tỉ lệ với n, giờ cao điểm hàng càng dài càng chậm. `LinkedQueue.dequeue` chỉ đổi con trỏ `head`, luôn O(1) dù hàng dài bao nhiêu.
