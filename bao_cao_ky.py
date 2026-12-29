"""Báo cáo doanh thu theo tuần và so sánh với kỳ liền trước cho chủ khách sạn trên iVIVU: mảng cộng dồn."""


def build_prefix(revenue):
    """Mảng cộng dồn dài len(revenue) + 1: prefix[0] = 0, prefix[k] = tổng doanh thu k ngày đầu."""
    prefix = [0] * (len(revenue) + 1)
    for k, value in enumerate(revenue, start=1):
        prefix[k] = prefix[k - 1] + value
    return prefix


def period_total(prefix, first_day, last_day):
    """Tổng từ ngày first_day đến hết ngày last_day (ngày đếm từ 1); khoảng sai báo ValueError("khoảng ngày không hợp lệ")."""
    total_days = len(prefix) - 1
    if not (1 <= first_day <= last_day <= total_days):
        raise ValueError("khoảng ngày không hợp lệ")
    # Ngày trên lịch đếm từ 1 và gồm cả hai đầu: tổng đoạn [first_day, last_day] = prefix[last_day] - prefix[first_day - 1]
    return prefix[last_day] - prefix[first_day - 1]


def week_totals(prefix):
    """List tổng doanh thu từng tuần 7 ngày kể từ ngày 1; tuần cuối có thể ít hơn 7 ngày."""
    total_days = len(prefix) - 1
    totals = []
    for first_day in range(1, total_days + 1, 7):
        last_day = min(first_day + 6, total_days)
        totals.append(period_total(prefix, first_day, last_day))
    return totals


def growth(prefix, first_day, last_day):
    """Trả (tổng kỳ này, tổng kỳ liền trước cùng số ngày, chênh lệch); kỳ trước không nằm trọn trong sổ thì trả (tổng kỳ này, None, None)."""
    current_total = period_total(prefix, first_day, last_day)
    num_days = last_day - first_day + 1
    prev_last = first_day - 1
    prev_first = first_day - num_days
    # Kỳ liền trước nằm trọn trong sổ khi ngày bắt đầu của kỳ trước >= 1
    if prev_first < 1:
        return current_total, None, None
    previous_total = period_total(prefix, prev_first, prev_last)
    return current_total, previous_total, current_total - previous_total


def period_line(prefix, first_day, last_day):
    """Dòng báo cáo của một kỳ; khoảng sai thì ghi "khoảng ngày không hợp lệ" thay vì dừng chương trình."""
    try:
        current_total, previous_total, diff = growth(prefix, first_day, last_day)
    except ValueError:
        return f"Ngày {first_day} đến {last_day}: khoảng ngày không hợp lệ"
    if previous_total is None:
        return f"Ngày {first_day} đến {last_day}: {current_total} triệu, chưa đủ dữ liệu kỳ trước"
    return f"Ngày {first_day} đến {last_day}: {current_total} triệu, kỳ trước {previous_total}, chênh {diff:+d}"


def report(revenue, periods):
    """Dòng đầu là tổng từng tuần, sau đó mỗi kỳ một dòng; mảng cộng dồn chỉ dựng một lần."""
    prefix = build_prefix(revenue)
    weeks = week_totals(prefix)
    if not weeks:
        header = "Chưa có doanh thu"
    else:
        header = " | ".join(f"Tuần {idx}: {total}" for idx, total in enumerate(weeks, start=1))
    lines = [header]
    for first_day, last_day in periods:
        lines.append(period_line(prefix, first_day, last_day))
    return lines


if __name__ == "__main__":
    revenue = [42, 38, 51, 60, 75, 80, 47, 39, 55, 63, 70, 88, 91, 52, 44, 58]
    for line in report(revenue, [(8, 14), (4, 6), (15, 16), (3, 5), (1, 16), (5, 3), (10, 17), (0, 4)]):
        print(line)
    print(report([], [(1, 1)]))
