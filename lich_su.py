"""Lịch sử nghe gần đây: danh sách liên kết đôi, bài vừa nghe nằm ở đầu. Mỗi node giữ chuỗi "MÃ_BÀI - TÊN_BÀI"."""


class Node:
    def __init__(self, value):
        self.value = value
        self.prev = None
        self.next = None


class RecentHistory:
    def __init__(self, limit=4):
        self.head = None      # bài vừa nghe gần nhất
        self.tail = None      # bài nghe lâu nhất
        self.size = 0         # số bài trong lịch sử
        self.limit = limit    # số bài tối đa được giữ

    def _find_node(self, clean_code):
        """Tìm node theo mã bài đã chuẩn hóa; trả về None nếu không có."""
        prefix = f"{clean_code} - "
        current = self.head
        while current is not None:
            if current.value.startswith(prefix):
                return current
            current = current.next
        return None

    def _detach_node(self, node):
        """Gỡ một node bất kỳ khỏi danh sách liên kết đôi và giảm size."""
        if node.prev is not None:
            # Nối node đứng trước với node đứng sau
            node.prev.next = node.next
        else:
            # Gỡ ở đầu: dời head sang node kế tiếp
            self.head = node.next

        if node.next is not None:
            # Nối node đứng sau ngược về node đứng trước
            node.next.prev = node.prev
        else:
            # Gỡ ở cuối: lùi tail về node đứng trước
            self.tail = node.prev

        # Ngắt liên kết của node đã gỡ để tránh tham chiếu thừa
        node.prev = None
        node.next = None
        self.size -= 1

    def _insert_front(self, node):
        """Đưa node vào đầu danh sách (head) trong O(1) và tăng size."""
        node.prev = None
        node.next = self.head
        if self.head is not None:
            # Cập nhật liên kết ngược của head cũ về node mới
            self.head.prev = node
        else:
            # Danh sách đang rỗng nên tail cũng trỏ vào node này
            self.tail = node
        self.head = node
        self.size += 1

    def _format_lines(self, from_tail=False):
        """Duyệt danh sách theo chiều thuận hoặc ngược để tạo danh sách dòng."""
        if self.size == 0:
            return ["Chưa có lịch sử nghe."]
        lines = []
        index = 1
        current = self.tail if from_tail else self.head
        while current is not None:
            lines.append(f"{index}. {current.value}")
            current = current.prev if from_tail else current.next
            index += 1
        return lines

    def record(self, code, title):
        """Ghi nhận một lượt nghe. Trả về thông báo (xem đề, mục 2.1)."""
        clean_code = code.strip().upper()
        clean_title = title.strip()
        entry = f"{clean_code} - {clean_title}"

        existing = self._find_node(clean_code)
        if existing is not None:
            if existing is self.head:
                return f"Bài {clean_code} đang ở đầu lịch sử."
            # Gỡ node cũ khỏi vị trí hiện tại rồi đưa chính node đó lên đầu
            self._detach_node(existing)
            self._insert_front(existing)
            return f"Đã đưa lên đầu: {existing.value}"

        removed_value = None
        if self.size >= self.limit and self.tail is not None:
            # Lịch sử đầy: bỏ bài cũ nhất ở tail trong O(1)
            oldest = self.tail
            self._detach_node(oldest)
            removed_value = oldest.value

        self._insert_front(Node(entry))
        if removed_value is not None:
            return f"Đã ghi: {entry} (bỏ bài cũ nhất: {removed_value})"
        return f"Đã ghi: {entry}"

    def remove_song(self, code):
        """Xóa một bài khỏi lịch sử. Trả về thông báo (xem đề, mục 2.2)."""
        clean_code = code.strip().upper()
        target = self._find_node(clean_code)
        if target is None:
            return f"Không tìm thấy bài {clean_code} trong lịch sử."
        self._detach_node(target)
        return f"Đã xóa khỏi lịch sử: {target.value}"

    def to_lines(self):
        """Trả về list các dòng, bài vừa nghe gần nhất đứng trước (xem đề, mục 2.3)."""
        return self._format_lines(from_tail=False)

    def to_lines_oldest_first(self):
        """Trả về list các dòng, bài nghe lâu nhất đứng trước, đi từ tail theo prev (xem đề, mục 2.4)."""
        return self._format_lines(from_tail=True)


if __name__ == "__main__":
    history = RecentHistory(limit=4)
    print(history.record("ZM001", "Bình minh trên phố"))
    print(history.record("  zm002 ", " Mưa đêm "))
    print(history.record("ZM003", "Đường về nhà"))
    print(history.record("zm001", "Bình minh trên phố"))
    print(history.record("ZM001", "Bình minh trên phố"))
    print(history.record("ZM004", "Phố cũ"))
    print(history.record("ZM005", "Gió qua thềm"))
    for line in history.to_lines():
        print(line)
    print("Từ cũ đến mới:")
    for line in history.to_lines_oldest_first():
        print(line)
    print("Số bài trong lịch sử:", history.size)
    print(history.remove_song("ZM999"))
    print(history.remove_song("zm003"))
    print(history.remove_song("ZM005"))
    for line in history.to_lines():
        print(line)
    print("Bài cũ nhất:", history.tail.value)
