"""Chương trình menu dòng lệnh hợp nhất đơn flash sale Shopee. Chạy: python main.py"""
from flash_sale import make_servers, choose, allocate, benchmark


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== SHOPEE - FLASH SALE 10:00 =====")
    print("1. Xem đơn của hai máy chủ")
    print("2. Chọn giải pháp hợp nhất")
    print("3. Xem danh sách đơn hợp nhất")
    print("4. Phân bổ hàng")
    print("5. Đo so sánh hai giải pháp")
    print("6. Thoát")


def show_orders(rows):
    """Có sẵn. In từng dòng "1. 10:00:01 | SP10001 | 2 sp"."""
    for k, (time, code, quantity) in enumerate(rows, 1):
        print("%d. %s | %s | %d sp" % (k, time, code, quantity))


def main():
    """Vòng lặp menu; bắt đầu với giải pháp 2; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    server_a, server_b = make_servers()
    current_algo = "2"
    merged_cache = None

    while True:
        show_menu()
        choice = input("Chọn chức năng (1-6): ").strip()

        if choice == "1":
            print("Máy chủ A:")
            show_orders(server_a)
            print("Máy chủ B:")
            show_orders(server_b)

        elif choice == "2":
            print("1. Nối rồi Merge sort")
            print("2. Trộn hai danh sách đã xếp")
            sub_choice = input("Chọn giải pháp (1-2): ").strip()
            try:
                choose(sub_choice)
            except ValueError as error:
                print(f"Lỗi: {error}")
            else:
                current_algo = sub_choice
                merged_cache = None
                print(f"Đang dùng giải pháp {current_algo}")

        elif choice == "3":
            merge_fn = choose(current_algo)
            merged_rows, comparisons = merge_fn(server_a, server_b)
            merged_cache = merged_rows
            show_orders(merged_rows)
            print(f"Giải pháp {current_algo}: {len(merged_rows)} đơn, {comparisons} phép so sánh")

        elif choice == "4":
            if merged_cache is None:
                merge_fn = choose(current_algo)
                merged_cache, _ = merge_fn(server_a, server_b)

            stock_text = input("Nhập số hàng trong kho: ")
            try:
                allocated = allocate(merged_cache, stock_text)
            except ValueError as error:
                print(f"Lỗi: {error}")
            else:
                for code, qty in allocated:
                    print(f"{code} nhận {qty} sp")
                print(f"Giao cho {len(allocated)} đơn")

        elif choice == "5":
            print("n | giải pháp 1 (ms) | giải pháp 2 (ms) | so sánh 1 | so sánh 2")
            for n, ms1, ms2, cmp1, cmp2 in benchmark():
                print(f"{n} | {ms1:.1f} | {ms2:.1f} | {cmp1} | {cmp2}")

        elif choice == "6":
            print("Tạm biệt!")
            break

        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")


if __name__ == "__main__":
    main() 