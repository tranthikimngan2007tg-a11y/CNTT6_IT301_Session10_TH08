"""Chương trình menu dòng lệnh công thức khuyến mãi Haravan. Chạy: python main.py"""
from cong_thuc import Shop, money, eval_v1, eval_v2, set_formula, promo_prices, benchmark

SIZES = (1000, 2000, 4000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== HARAVAN - CÔNG THỨC KHUYẾN MÃI =====")
    print("1. Xem giá khuyến mãi")
    print("2. Đổi công thức")
    print("3. Thử công thức với một giá")
    print("4. Đo so sánh hai giải pháp")
    print("5. Thoát")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    shop = Shop()

    try:
        while True:
            show_menu()
            choice = input("Chọn chức năng (1-5): ").strip()

            if not choice.isascii() or not choice.isdigit():
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
                continue

            if choice == "1":
                print(f"Công thức: {shop.formula}")
                for code, name, original_price, promo_price in promo_prices(shop):
                    print(
                        f"{code} | {name} | {money(original_price)} -> "
                        f"{money(promo_price)}"
                    )
            elif choice == "2":
                formula_text = input("Nhập công thức mới: ")
                try:
                    formula = set_formula(shop, formula_text)
                    print(f"Đã áp dụng: {formula}")
                except ValueError as error:
                    print(f"Lỗi: {error}")
            elif choice == "3":
                print("1. Giải pháp 1")
                print("2. Giải pháp 2")
                solution = input("Chọn giải pháp (1/2): ").strip()
                if solution not in ("1", "2"):
                    print("Lựa chọn không hợp lệ.")
                    continue

                formula_text = input("Nhập công thức: ")
                price_text = input("Nhập giá gốc: ").strip()
                if not price_text.isascii() or not price_text.isdigit():
                    print("Lỗi: Giá gốc phải là số nguyên không âm.")
                    continue

                evaluator = eval_v1 if solution == "1" else eval_v2
                try:
                    result = evaluator(formula_text, int(price_text))
                    print(f"Kết quả: {money(result)}")
                except ValueError as error:
                    print(f"Lỗi: {error}")
            elif choice == "4":
                print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
                for size, v1_ms, v2_ms in benchmark(SIZES):
                    print(f"{size} | {v1_ms:.1f} | {v2_ms:.1f}")
            elif choice == "5":
                print("Đã lưu công thức. Tạm biệt!")
                return
            else:
                print("Lựa chọn không hợp lệ.")
    except EOFError:
        # Kết thúc an toàn nếu luồng nhập bị đóng giữa một thao tác.
        print("Đã lưu công thức. Tạm biệt!")


if __name__ == "__main__":
    main()
