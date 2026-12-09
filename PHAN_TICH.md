# Phân tích và thiết kế: lịch sử "Nghe gần đây"

## 1. Input / Output

| Chức năng | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `record(code, title)` | `code: str`, `title: str` | `"Đã ghi: MÃ_BÀI - TÊN_BÀI"` (`str`) | - **Bẫy 1 (thừa khoảng trắng, mã thường):** chuẩn hóa rồi trả về `"Đã ghi: MÃ_BÀI - TÊN_BÀI"`<br>- **Bẫy 2 (nghe lại bài đã có, không ở đầu):** `"Đã đưa lên đầu: MÃ_BÀI - TÊN_BÀI"`<br>- **Bẫy 3 (nghe lại bài đang ở đầu):** `"Bài MÃ_BÀI đang ở đầu lịch sử."`<br>- **Bẫy 4 (vượt `limit`):** `"Đã ghi: MÃ_BÀI - TÊN_BÀI (bỏ bài cũ nhất: MÃ_CŨ - TÊN_CŨ)"` |
| `remove_song(code)` | `code: str` | `"Đã xóa khỏi lịch sử: MÃ_BÀI - TÊN_BÀI"` (`str`) | - **Bẫy 5 (không tìm thấy):** `"Không tìm thấy bài MÃ_BÀI trong lịch sử."`<br>- **Bẫy 5 (xóa bài đầu / cuối / duy nhất):** vẫn trả về `"Đã xóa khỏi lịch sử: MÃ_BÀI - TÊN_BÀI"`, đồng thời cập nhật đúng `head`, `tail`, `head.prev`, `tail.next`, `size` |
| `to_lines()` | Không có tham số | `list[str]` đánh số từ `1.` theo chiều từ `head` đến `tail` (`"1. MÃ_BÀI - TÊN_BÀI"`, ...) | - **Danh sách rỗng (`size == 0`):** `["Chưa có lịch sử nghe."]` |
| `to_lines_oldest_first()` | Không có tham số | `list[str]` đánh số từ `1.` theo chiều từ `tail` về `head` (`"1. MÃ_BÀI - TÊN_BÀI"`, ...) | - **Danh sách rỗng (`size == 0`):** `["Chưa có lịch sử nghe."]` |

## 2. Giải pháp

### Cách tổ chức mã để không lặp các đoạn sửa liên kết

Tách các thao tác sửa liên kết dùng chung thành phương thức phụ trong `RecentHistory`:

- `_find_node(clean_code)`: duyệt từ `head` theo `next` để tìm node có mã bài trùng khớp với `clean_code` (tránh lặp vòng lặp tìm kiếm ở `record` và `remove_song`).
- `_detach_node(node)`: gỡ một `node` bất kỳ khỏi danh sách liên kết đôi và giảm `size` đi `1` (dùng chung cho `remove_song`, thao tác nhấc bài cũ lên đầu trong `record`, và thao tác bỏ `tail` khi vượt `limit`).
- `_insert_front(node)`: chèn `node` vào vị trí `head` và tăng `size` lên `1` (dùng chung cho cả nhánh thêm bài mới và nhánh đưa bài nghe lại lên đầu trong `record`).
- `_format_lines(from_tail=False)`: gom logic duyệt và đánh số từ `1.` cho cả `to_lines()` và `to_lines_oldest_first()`.

### Hình vẽ bốn trường hợp gỡ node và các liên kết phải sửa

```text
1) Node ở đầu (node == head, head != tail):
   [head/node] <-> [B] <-> ... <-> [tail]
        │           ▲
        ▼           │
   head = B,   B.prev = None

2) Node ở giữa (node.prev = A, node.next = B):
   [head] <-> ... <-> [A] <-> [node] <-> [B] <-> ... <-> [tail]
                       │                  ▲
                       └──── next ────────┘
                       ◄──── prev ────────┘
   A.next = B,  B.prev = A

3) Node ở cuối (node == tail, head != tail):
   [head] <-> ... <-> [A] <-> [tail/node]
                       │
                       ▼
   tail = A,   A.next = None

4) Node duy nhất (node == head == tail):
   [head/tail/node]
          │
          ▼
   head = None, tail = None
```

*(Sau khi gỡ trong cả 4 trường hợp, đặt `node.prev = None`, `node.next = None` và giảm `size` đi `1`.)*

| Trường hợp | Liên kết phải sửa |
|---|---|
| Node ở đầu | `head = node.next`, `head.prev = None` (tức `node.next.prev = None`), `node.next = None`, `size -= 1` |
| Node ở giữa | `node.prev.next = node.next`, `node.next.prev = node.prev`, `node.prev = None`, `node.next = None`, `size -= 1` |
| Node ở cuối | `tail = node.prev`, `tail.next = None` (tức `node.prev.next = None`), `node.prev = None`, `size -= 1` |
| Node duy nhất | `head = None`, `tail = None`, `node.prev = None`, `node.next = None`, `size -= 1` |

## 3. Mã giả của record (đủ bốn nhánh)

```text
HÀM record(code, title):
    clean_code  <- code.strip().upper()
    clean_title <- title.strip()
    entry       <- clean_code + " - " + clean_title

    existing <- _find_node(clean_code)

    // Nhánh 1: Bài đang ở đầu lịch sử (Bẫy 3)
    NẾU existing != None VÀ existing == head:
        TRẢ VỀ "Bài " + clean_code + " đang ở đầu lịch sử."

    // Nhánh 2: Nghe lại bài đã có trong lịch sử (Bẫy 2)
    NẾU existing != None:
        _detach_node(existing)
        _insert_front(existing)
        TRẢ VỀ "Đã đưa lên đầu: " + existing.value

    // Nhánh 3 & 4: Bài mới chưa có trong lịch sử
    new_node      <- Node(entry)
    removed_value <- None

    // Nhánh 4: Vượt giới hạn -> bỏ bài cũ nhất ở tail trong O(1) (Bẫy 4)
    NẾU size >= limit VÀ tail != None:
        oldest <- tail
        _detach_node(oldest)
        removed_value <- oldest.value

    // Đưa bài mới vào đầu trong O(1)
    _insert_front(new_node)

    NẾU removed_value != None:
        TRẢ VỀ "Đã ghi: " + entry + " (bỏ bài cũ nhất: " + removed_value + ")"
    TRẢ VỀ "Đã ghi: " + entry
```

## 4. Big-O thời gian (n là số bài trong lịch sử)

| Chức năng | Big-O | Lý do |
|---|---|---|
| `record` | $O(n)$ | Phải duyệt danh sách từ `head` đến `tail` trong `_find_node` để kiểm tra bài đã tồn tại hay chưa; các thao tác gỡ/chèn node sau đó đều là $O(1)$. |
| `remove_song` | $O(n)$ | Phải duyệt danh sách trong `_find_node` để tìm node cần xóa; thao tác gỡ node `_detach_node` là $O(1)$. |
| `to_lines` | $O(n)$ | Duyệt qua toàn bộ $n$ node một lần từ `head` đến `tail` theo `next`. |
| `to_lines_oldest_first` | $O(n)$ | Duyệt qua toàn bộ $n$ node một lần từ `tail` về `head` theo `prev`. |

Trong `record`: bước $O(n)$ là tìm kiếm tuyến tính xem bài hát (`clean_code`) đã tồn tại trong danh sách hay chưa (`_find_node`), bước $O(1)$ là chuẩn hóa chuỗi, gỡ node cũ hoặc bỏ node `tail` khi đầy (`_detach_node`), và chèn node mới hoặc node vừa gỡ lên đầu `head` (`_insert_front`).
