"""Chương trình menu dòng lệnh hàng chờ tổng đài Mobifone. Chạy: python main.py"""
from tong_dai import make_queue, incoming, answer, waiting


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== MOBIFONE - TỔNG ĐÀI 9090 =====")
    print("1. Xem hàng chờ")
    print("2. Có cuộc gọi đến")
    print("3. Nhận cuộc gọi")
    print("4. Xem cuộc gọi tiếp theo")
    print("5. Thoát")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    queue = make_queue()
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
        except EOFError:
            break
        try:
            if choice == "1":
                for index, call in enumerate(waiting(queue), start=1):
                    print(f"{index}. {call[0]} | {call[1]}")
                print(f"Đang chờ: {queue.size()} cuộc gọi")
            elif choice == "2":
                phone_text = input("Số điện thoại: ")
                code, phone = incoming(queue, phone_text)
                print(f"Đã xếp {code} ({phone}), vị trí {queue.size()}.")
            elif choice == "3":
                code, phone = answer(queue)
                print(f"Đang nghe {code} ({phone}).")
            elif choice == "4":
                if queue.is_empty():
                    print("Không có cuộc gọi đang chờ.")
                else:
                    code, phone = queue.peek()
                    print(f"Tiếp theo: {code} ({phone})")
            elif choice == "5":
                print("Tổng đài kết thúc ca trực. Tạm biệt!")
                break
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
        except (ValueError, IndexError) as error:
            print(f"Lỗi: {error}")


if __name__ == "__main__":
    main()
