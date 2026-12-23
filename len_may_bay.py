"""Thứ tự lên máy bay của Vietjet Air: theo nhóm ưu tiên, rồi hàng ghế từ cuối máy bay lên."""

GROUPS = ["Hỗ trợ đặc biệt", "SkyBoss", "Thường"]


def make_passengers():
    """Có sẵn. Dữ liệu mẫu: list hành khách [mã vé, nhóm, ghế] theo thứ tự check-in."""
    return [["VJ1001", "Thường", "12C"], ["VJ1002", "SkyBoss", "2A"], ["VJ1003", "Thường", "31F"],
            ["VJ1004", "Hỗ trợ đặc biệt", "18B"], ["VJ1005", "Thường", "31A"], ["VJ1006", "SkyBoss", "1C"]]


def parse_seat(text):
    """Ghế dạng <hàng 1-40><chữ A-F>, ví dụ 31F; trả (hàng, chữ); sai thì ValueError."""
    seat = text.strip().upper()
    row_text = seat[:-1]
    if (not row_text or any(char not in "0123456789" for char in row_text)
            or seat[-1:] not in "ABCDEF" or not seat[-1:]
            or len(row_text) > 2 or not 1 <= int(row_text) <= 40):
        raise ValueError("Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F")
    return int(row_text), seat[-1]


def group_rank(name):
    """Hạng của nhóm (0, 1, 2), không phân biệt hoa thường; sai thì ValueError."""
    normalized_name = name.strip().casefold()
    for rank, group in enumerate(GROUPS):
        if normalized_name == group.casefold():
            return rank
    raise ValueError("Nhóm phải là một trong: Hỗ trợ đặc biệt, SkyBoss, Thường")


def check_in(passengers, ticket, group, seat):
    """Thêm hành khách; trả mã vé đã viết hoa."""
    ticket = ticket.strip().upper()
    if (len(ticket) != 6 or not ticket.startswith("VJ")
            or any(char not in "0123456789" for char in ticket[2:])):
        raise ValueError("Mã vé phải có dạng VJ và 4 chữ số")
    if any(person[0].strip().upper() == ticket for person in passengers):
        raise ValueError(f"Hành khách đã check-in: {ticket}")
    rank = group_rank(group)
    row, letter = parse_seat(seat)
    normalized_seat = f"{row}{letter}"
    if any(parse_seat(person[2]) == (row, letter) for person in passengers):
        raise ValueError(f"Ghế {normalized_seat} đã có người")
    # Chỉ thay đổi danh sách sau khi toàn bộ dữ liệu đã hợp lệ.
    passengers.append([ticket, GROUPS[rank], normalized_seat])
    return ticket


def boarding_order(passengers):
    """List MỚI theo thứ tự lên máy bay; Insertion sort, không sửa passengers."""
    ordered = [person[:] for person in passengers]

    def comparison_key(person):
        row, letter = parse_seat(person[2])
        return group_rank(person[1]), -row, letter

    # Chèn từng khách vào đoạn đầu đã có thứ tự.
    for index in range(1, len(ordered)):
        current = ordered[index]
        current_key = comparison_key(current)
        previous = index - 1
        while previous >= 0 and comparison_key(ordered[previous]) > current_key:
            ordered[previous + 1] = ordered[previous]
            previous -= 1
        ordered[previous + 1] = current
    return ordered


def board(passengers, k_text):
    """Mời k khách đầu theo thứ tự lên máy bay (k từ 1 đến số khách đang chờ); xóa họ khỏi danh sách; trả list mã vé."""
    count = len(passengers)
    try:
        k = int(k_text)
    except ValueError:
        raise ValueError(f"Số khách phải từ 1 đến {count}") from None
    if not 1 <= k <= count:
        raise ValueError(f"Số khách phải từ 1 đến {count}")
    selected = boarding_order(passengers)[:k]
    tickets = [person[0] for person in selected]
    ticket_set = set(tickets)
    # Gán lát cắt để giữ đối tượng list và thứ tự check-in của khách còn lại.
    passengers[:] = [person for person in passengers if person[0] not in ticket_set]
    return tickets
