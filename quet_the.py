"""Nghiệp vụ nhật ký quẹt thẻ ra vào tòa nhà văn phòng Viettel Tower.

Mỗi lượt quẹt là một list: [mã thẻ, giờ quẹt tính bằng phút từ 00:00]. Nhật ký xếp theo thời gian, cũ trước mới sau.
"""
import timeit

SAMPLE_LOGS = [
    ["VT1024", 470], ["VT2048", 475], ["VT1024", 485], ["VT3001", 490],
    ["VT2048", 520], ["VT1024", 720], ["VT3001", 725], ["VT4096", 810],
]


def make_logs():
    """Có sẵn. Trả về bản sao nhật ký mẫu."""
    return [log[:] for log in SAMPLE_LOGS]


def make_big_logs(n):
    """Có sẵn. Nhật ký giả lập n lượt (xếp theo thời gian) dùng để đo hiệu năng."""
    return [[f"VT{1000 + k % 500}", k * 1440 // n] for k in range(n)]


def to_text(minute):
    """Có sẵn. 485 -> "08:05"."""
    return f"{minute // 60:02d}:{minute % 60:02d}"


def parse_time(text):
    """Đổi "HH:MM" thành số phút từ 00:00. Sai dạng hoặc ngoài 00:00-23:59 báo
    ValueError("Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59")."""
    error_message = "Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59"
    if not isinstance(text, str):
        raise ValueError(error_message)

    # Loại bỏ khoảng trắng thừa hai đầu trước khi kiểm tra định dạng HH:MM
    cleaned_text = text.strip()
    if len(cleaned_text) != 5 or cleaned_text[2] != ":":
        raise ValueError(error_message)

    hour_text = cleaned_text[:2]
    minute_text = cleaned_text[3:]
    if not (
        hour_text.isascii()
        and hour_text.isdigit()
        and minute_text.isascii()
        and minute_text.isdigit()
    ):
        raise ValueError(error_message)

    hour = int(hour_text)
    minute = int(minute_text)
    if not (0 <= hour <= 23 and 0 <= minute <= 59):
        raise ValueError(error_message)

    return hour * 60 + minute


def latest(logs, k):
    """List k lượt gần nhất, mới nhất trước (ít hơn k thì trả tất cả); không làm đổi logs."""
    if k <= 0 or not logs:
        return []

    # Chỉ duyệt ngược đúng min(k, len(logs)) phần tử cuối và sao chép để không sửa logs
    total_items = min(k, len(logs))
    last_index = len(logs) - 1
    return [logs[i][:] for i in range(last_index, last_index - total_items, -1)]


def add_swipe(logs, card, time_text):
    """Ghi lượt quẹt vào cuối nhật ký, trả về lượt mới. Lỗi (nhật ký giữ nguyên):
    "Mã thẻ phải gồm VT và 4 chữ số", thông báo của parse_time,
    "Giờ quẹt không được sớm hơn lượt trước (<HH:MM>)"."""
    # Chuẩn hóa mã thẻ: bỏ khoảng trắng và viết hoa
    normalized_card = card.strip().upper() if isinstance(card, str) else ""
    if (
        len(normalized_card) != 6
        or not normalized_card.startswith("VT")
        or not (normalized_card[2:].isascii() and normalized_card[2:].isdigit())
    ):
        raise ValueError("Mã thẻ phải gồm VT và 4 chữ số")

    # Kiểm tra định dạng giờ quẹt
    minute = parse_time(time_text)

    # Đảm bảo thứ tự thời gian không lùi so với lượt cuối cùng
    if logs and minute < logs[-1][1]:
        last_time_text = to_text(logs[-1][1])
        raise ValueError(f"Giờ quẹt không được sớm hơn lượt trước ({last_time_text})")

    new_entry = [normalized_card, minute]
    logs.append(new_entry)
    return new_entry


def count_card(logs, card):
    """Số lượt quẹt của một thẻ (không phân biệt hoa thường)."""
    target_card = card.strip().upper()
    swipe_count = 0
    for entry in logs:
        if entry[0].upper() == target_card:
            swipe_count += 1
    return swipe_count


def busiest_hour(logs):
    """(giờ đông nhất 0-23, số lượt trong giờ đó); bằng nhau lấy giờ sớm hơn; nhật ký rỗng trả (None, 0).
    Dùng một list 24 bộ đếm: bộ nhớ phụ không tăng theo số lượt."""
    if not logs:
        return (None, 0)

    # Mảng cố định 24 phần tử tương ứng 24 khung giờ (00h - 23h) => bộ nhớ phụ O(1)
    hour_counts = [0] * 24
    for entry in logs:
        hour_index = entry[1] // 60
        hour_counts[hour_index] += 1

    # Tìm giờ có số lượt lớn nhất; dùng phép so sánh '>' để giữ giờ sớm hơn khi bằng nhau
    best_hour = 0
    best_count = hour_counts[0]
    for hour in range(1, 24):
        if hour_counts[hour] > best_count:
            best_hour = hour
            best_count = hour_counts[hour]

    return (best_hour, best_count)


def benchmark(sizes, number=10):
    """Đo bằng timeit trên make_big_logs(n) với từng n trong sizes. Trả về list bộ
    (n, ms một lần count_card(logs, "VT1000"), ms một lần busiest_hour(logs))."""
    results = []
    for size in sizes:
        big_logs = make_big_logs(size)
        # Đo tổng thời gian của number lần chạy rồi chia trung bình sang mili-giây (ms)
        count_seconds = timeit.timeit(lambda: count_card(big_logs, "VT1000"), number=number)
        busiest_seconds = timeit.timeit(lambda: busiest_hour(big_logs), number=number)
        count_ms = (count_seconds / number) * 1000
        busiest_ms = (busiest_seconds / number) * 1000
        results.append((size, count_ms, busiest_ms))
    return results
