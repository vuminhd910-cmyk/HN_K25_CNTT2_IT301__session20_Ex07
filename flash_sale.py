"""Hợp nhất đơn flash sale từ hai máy chủ của Shopee: hai giải pháp cùng kết quả, đổi giải pháp, đo so sánh."""
import random
import timeit


def make_servers():
    """Có sẵn. Dữ liệu mẫu: hai máy chủ, mỗi máy chủ là list (thời điểm, mã đơn, số lượng) đã xếp theo thời điểm."""
    server_a = [("10:00:01", "SP10001", 2), ("10:00:03", "SP10004", 1), ("10:00:03", "SP10005", 3), ("10:00:07", "SP10008", 1)]
    server_b = [("10:00:02", "SP10002", 1), ("10:00:03", "SP10003", 2), ("10:00:05", "SP10006", 2), ("10:00:06", "SP10007", 1)]
    return server_a, server_b


def _merge_sort_count(items):
    """Merge sort ổn định tự viết; trả (list mới đã xếp, số phép so sánh thời điểm)."""
    n = len(items)
    if n <= 1:
        return list(items), 0

    mid = n // 2
    left, cmp_left = _merge_sort_count(items[:mid])
    right, cmp_right = _merge_sort_count(items[mid:])

    merged = []
    comparisons = cmp_left + cmp_right
    i = j = 0

    # Dùng <= để giữ thứ tự gốc (tính ổn định) khi hai đơn cùng thời điểm.
    while i < len(left) and j < len(right):
        comparisons += 1
        if left[i][0] <= right[j][0]:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1

    if i < len(left):
        merged.extend(left[i:])
    if j < len(right):
        merged.extend(right[j:])

    return merged, comparisons


def merge_v1(server_a, server_b):
    """Giải pháp 1: nối hai máy chủ (A trước) rồi Merge sort tự viết theo thời điểm; trả (list MỚI, số phép so sánh).

    Cùng thời điểm thì đơn của máy chủ A trước; không sửa hai máy chủ.
    """
    combined = list(server_a) + list(server_b)
    return _merge_sort_count(combined)


def merge_v2(server_a, server_b):
    """Giải pháp 2: cùng kết quả với merge_v1 nhưng chỉ đi qua hai máy chủ một lần (không xếp lại); trả (list MỚI, số phép so sánh)."""
    merged = []
    comparisons = 0
    i = j = 0
    len_a = len(server_a)
    len_b = len(server_b)

    # Trộn hai danh sách đã xếp; dùng <= để ưu tiên máy chủ A khi cùng thời điểm.
    while i < len_a and j < len_b:
        comparisons += 1
        if server_a[i][0] <= server_b[j][0]:
            merged.append(server_a[i])
            i += 1
        else:
            merged.append(server_b[j])
            j += 1

    if i < len_a:
        merged.extend(server_a[i:])
    if j < len_b:
        merged.extend(server_b[j:])

    return merged, comparisons


def choose(which):
    """Trả hàm hợp nhất của giải pháp which ("1" hoặc "2")."""
    normalized = str(which).strip()
    if normalized == "1":
        return merge_v1
    if normalized == "2":
        return merge_v2
    raise ValueError("Giải pháp phải là 1 hoặc 2")


def allocate(merged, stock_text):
    """Phân bổ stock sản phẩm theo thứ tự đơn: mỗi đơn nhận min(số lượng, hàng còn lại); trả list (mã đơn, số nhận) của các đơn được giao."""
    raw = str(stock_text).strip()
    try:
        stock = int(raw)
    except ValueError as exc:
        raise ValueError("Số hàng phải là số nguyên từ 1 đến 100000") from exc

    if stock < 1 or stock > 100000:
        raise ValueError("Số hàng phải là số nguyên từ 1 đến 100000")

    remaining = stock
    result = []
    for _, code, quantity in merged:
        if remaining <= 0:
            break
        taken = quantity if quantity < remaining else remaining
        result.append((code, taken))
        remaining -= taken

    return result


def benchmark(sizes=(2000, 4000, 8000)):
    """Mỗi n một dòng (n, ms giải pháp 1, ms giải pháp 2, so sánh giải pháp 1, so sánh giải pháp 2); hai máy chủ n/2 đơn, hạt giống 18."""
    rows = []
    for n in sizes:
        rng = random.Random(18)
        half = n // 2
        server_a = make_fake_server(rng, half, "A")
        server_b = make_fake_server(rng, n - half, "B")

        t0 = timeit.default_timer()
        _, cmp_1 = merge_v1(server_a, server_b)
        ms_1 = (timeit.default_timer() - t0) * 1000.0

        t0 = timeit.default_timer()
        _, cmp_2 = merge_v2(server_a, server_b)
        ms_2 = (timeit.default_timer() - t0) * 1000.0

        rows.append((n, ms_1, ms_2, cmp_1, cmp_2))
    return rows


def make_fake_server(rng, count, prefix):
    """Có sẵn. Máy chủ giả: count đơn, thời điểm tăng dần (mỗi đơn cách đơn trước 0 đến 2 giây)."""
    second, out = 36000, []
    for k in range(count):
        second += rng.randint(0, 2)
        out.append(("%02d:%02d:%02d" % (second // 3600, second // 60 % 60, second % 60), prefix + "%06d" % k, rng.randint(1, 3)))
    return out 