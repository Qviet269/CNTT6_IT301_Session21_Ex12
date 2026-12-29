# Phân tích và thiết kế: báo cáo doanh thu theo tuần và so với kỳ trước

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `build_prefix` | `revenue: list[int]` | `list[int]` dài `n + 1`, `prefix[0] = 0` | Sổ rỗng `[]` → `[0]` (Bẫy 3) |
| `period_total` | `prefix: list[int]`, `first_day: int`, `last_day: int` | `int` (tổng doanh thu từ `first_day` đến hết `last_day`) | Bẫy 1 (`first_day == last_day`): trả đúng doanh thu ngày đó.<br>Bẫy 2 (`first_day > last_day`, `< 1`, `> n`, hoặc sổ rỗng): ném `ValueError("khoảng ngày không hợp lệ")` |
| `week_totals` | `prefix: list[int]` | `list[int]` tổng từng tuần 7 ngày | Bẫy 3: sổ rỗng `[]` → `[]`; 16 ngày → 3 tuần (tuần cuối gồm 2 ngày 15 và 16) |
| `growth` | `prefix: list[int]`, `first_day: int`, `last_day: int` | `tuple[int, int, int]` gồm `(current_total, previous_total, diff)` | Bẫy 2: ném `ValueError("khoảng ngày không hợp lệ")`.<br>Bẫy 4 (kỳ trước có `prev_first < 1`): `(current_total, None, None)` |
| `period_line` | `prefix: list[int]`, `first_day: int`, `last_day: int` | `str` dạng `Ngày a đến b: X triệu, kỳ trước Y, chênh ±Z` | Bẫy 2: `Ngày a đến b: khoảng ngày không hợp lệ`.<br>Bẫy 4: `Ngày a đến b: X triệu, chưa đủ dữ liệu kỳ trước` |
| `report` | `revenue: list[int]`, `periods: list[tuple[int, int]]` | `list[str]` (dòng đầu là tổng tuần, sau đó mỗi kỳ một dòng) | Bẫy 3: sổ rỗng → dòng đầu `"Chưa có doanh thu"`.<br>Bẫy 2: kỳ lỗi chỉ ghi thông báo ở dòng đó, không làm hỏng cả báo cáo.<br>Bẫy 5: dựng `prefix` 1 lần, xong trong 2 giây |

## 2. Đổi ngày trên lịch sang phép trừ trên prefix

Với `n = len(revenue) = len(prefix) - 1`:

| Cần tính | Đoạn `revenue[lo:hi]` | Phép trừ | Điều kiện |
|---|---|---|---|
| Kỳ `first_day` đến `last_day` | `revenue[first_day - 1 : last_day]` | `prefix[last_day] - prefix[first_day - 1]` | `1 <= first_day <= last_day <= n` |
| Tuần thứ `w` (`w >= 1`) | `revenue[7*(w - 1) : min(7*w, n)]` | `prefix[min(7*w, n)] - prefix[7*(w - 1)]` | `7*(w - 1) < n` |
| Kỳ liền trước (độ dài `d = last_day - first_day + 1`) | `revenue[first_day - d - 1 : first_day - 1]` | `prefix[first_day - 1] - prefix[first_day - d - 1]` | `prev_first = first_day - d >= 1` (tương đương `2 * first_day - last_day - 1 >= 1`) |

## 3. Mảng cộng dồn của 16 ngày và ba kỳ chạy tay

Dữ liệu mẫu 16 ngày:
`revenue = [42, 38, 51, 60, 75, 80, 47, 39, 55, 63, 70, 88, 91, 52, 44, 58]`

Mảng cộng dồn `prefix` (dài 17):
`[0, 42, 80, 131, 191, 266, 346, 393, 432, 487, 550, 620, 708, 799, 851, 895, 953]`

* **Kỳ ngày 8 đến 14** (`first_day = 8, last_day = 14`, `d = 7`):
  * Kỳ này: `prefix[14] - prefix[7] = 851 - 393 = 458`.
  * Kỳ trước: ngày 1 đến 7 (`prev_first = 8 - 7 = 1 >= 1`, hợp lệ) → `prefix[7] - prefix[0] = 393 - 0 = 393`.
  * Chênh lệch: `458 - 393 = +65`.
  * Kết quả: `Ngày 8 đến 14: 458 triệu, kỳ trước 393, chênh +65`.

* **Kỳ ngày 15 đến 16** (`first_day = 15, last_day = 16`, `d = 2`):
  * Kỳ này: `prefix[16] - prefix[14] = 953 - 851 = 102`.
  * Kỳ trước: ngày 13 đến 14 (`prev_first = 15 - 2 = 13 >= 1`, hợp lệ) → `prefix[14] - prefix[12] = 851 - 708 = 143`.
  * Chênh lệch: `102 - 143 = -41`.
  * Kết quả: `Ngày 15 đến 16: 102 triệu, kỳ trước 143, chênh -41`.

* **Kỳ ngày 3 đến 5** (`first_day = 3, last_day = 5`, `d = 3`):
  * Kỳ này: `prefix[5] - prefix[2] = 266 - 80 = 186`.
  * Kỳ trước: `prev_first = 3 - 3 = 0 < 1` → không nằm trọn trong sổ.
  * Kết quả: `Ngày 3 đến 5: 186 triệu, chưa đủ dữ liệu kỳ trước`.

## 4. Bộ dữ liệu thử

| Đầu vào | Kết quả mong đợi (cộng tay) | Kết quả chạy thật |
|---|---|---|
| Bẫy 1 — `growth(prefix, 2, 2)` | `(38, 42, -4)` | `(38, 42, -4)` |
| Bẫy 2 — `period_line(prefix, 5, 3)` | `"Ngày 5 đến 3: khoảng ngày không hợp lệ"` | `"Ngày 5 đến 3: khoảng ngày không hợp lệ"` |
| Bẫy 2 — `period_line(prefix, 0, 4)` | `"Ngày 0 đến 4: khoảng ngày không hợp lệ"` | `"Ngày 0 đến 4: khoảng ngày không hợp lệ"` |
| Bẫy 2 — `period_line(prefix, 10, 17)` | `"Ngày 10 đến 17: khoảng ngày không hợp lệ"` | `"Ngày 10 đến 17: khoảng ngày không hợp lệ"` |
| Bẫy 3 — `report([], [(1, 1)])` | `["Chưa có doanh thu", "Ngày 1 đến 1: khoảng ngày không hợp lệ"]` | `["Chưa có doanh thu", "Ngày 1 đến 1: khoảng ngày không hợp lệ"]` |
| Bẫy 3 — `week_totals(build_prefix(REVENUE))` | `[393, 458, 102]` | `[393, 458, 102]` |
| Bẫy 4 — `growth(prefix, 9, 16)` | `(521, 432, 89)` | `(521, 432, 89)` |
| Bẫy 4 — `growth(prefix, 3, 5)` | `(186, None, None)` | `(186, None, None)` |
| Bẫy 5 — `report(100_000 ngày, 100_000 kỳ)` | 100.001 dòng, chạy `< 2` giây | 100.001 dòng, hoàn thành dưới 2 giây |

## 5. Độ phức tạp

* **Cách dùng mảng cộng dồn:**
  * Dựng `build_prefix(revenue)`: $O(n)$ thời gian, $O(n)$ bộ nhớ phụ.
  * Tính `week_totals(prefix)`: $\lceil n / 7 \rceil$ lần gọi `period_total` → $O(n)$.
  * Xử lý `q` kỳ trong `periods`: mỗi kỳ gọi `growth` (tối đa 2 phép trừ) → $O(1)$ mỗi kỳ, tổng $O(q)$.
  * **Tổng cho `report`:** thời gian **$O(n + q)$**, bộ nhớ phụ **$O(n)$** (không tính danh sách chuỗi đầu ra $O(q)$).
* **So với cách cộng lại từ đầu cho từng kỳ:**
  * Mỗi kỳ phải duyệt lại tối đa `n` phần tử, tổng thời gian là **$O(n \cdot q)$**.
  * Với `n = 100.000`, `q = 100.000`: cách cũ tốn tới $\sim 10^{10}$ phép cộng (quá thời gian 2 giây), trong khi mảng cộng dồn chỉ tốn $\sim 10^5 + 10^5 = 2 \times 10^5$ thao tác (xong trong tích tắc).
```[cite: 5]

---

### 3. Đối chiếu với `test_bao_cao_ky.py`

Cả 6 bài kiểm tra trong `test_bao_cao_ky.py` đều thỏa mãn:
* `test_kich_ban_cua_de`: khớp chính xác toàn bộ dòng tuần và 6 dòng kỳ.
* `test_khoang_ngay_khong_hop_le`: `period_total` báo `ValueError("khoảng ngày không hợp lệ")` và `period_line` trả đúng chuỗi lỗi cho cả 5 khoảng sai.
* `test_tuan_cuoi_thieu_ngay_va_so_rong`: đúng với 16 ngày, 14 ngày, 3 ngày và sổ rỗng.
* `test_ky_truoc_vua_khit_dau_so`: khớp biên ngày `(2, 2)`, `(1, 1)`, `(9, 16)`, `(8, 16)` và định dạng `chênh +0`.
* `test_doi_chieu_cong_truc_tiep`: khớp hoàn toàn với `sum()` trên 200 bộ ngẫu nhiên.
* `test_100000_ngay_100000_ky_trong_2_giay`: chạy trong $O(n + q)$, trả về đủ `100001` dòng dưới 2 giây[cite: 6].