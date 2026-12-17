from datetime import datetime
import queue
import random
import threading
import time

THUC_DON = [
    "Phở bò Hà Nội", "Bún chả", "Chả cá Lã Vọng", "Nem rán", "Bún thang",
    "Gà nướng mật ong", "Cá lăng nướng", "Tôm hấp bia", "Bò lúc lắc", "Sườn xào chua ngọt",
    "Cơm rang dưa bò", "Mì xào hải sản", "Lẩu riêu cua", "Nộm bò khô", "Canh chua cá lăng",
    "Rau muống xào tỏi", "Đậu phụ tẩm hành", "Khoai tây chiên", "Chè sen Hồ Tây", "Kem Thủy Tạ",
]


def nhap_so_duong(thong_bao, mac_dinh):
    while True:
        s = input(f"{thong_bao} (mặc định {mac_dinh}): ").strip()
        if not s:
            return mac_dinh
        try:
            n = int(s)
            if n > 0:
                return n
        except ValueError:
            pass
        print("Lỗi: Vui lòng nhập số nguyên dương (> 0).")


def dau_bep_lam_viec(ten_db, hang_doi, lock, thong_ke, log_file):
    while True:
        try:
            mon = hang_doi.get_nowait()
        except queue.Empty:
            break

        with lock:
            print(f"{ten_db} đang nấu món {mon['ten']} trong {mon['thoi_gian']} giây...")

        bat_dau = datetime.now()
        time.sleep(mon["thoi_gian"])  # Không giữ lock khi chế biến để các luồng chạy song song
        ket_thuc = datetime.now()
        thuc_te = (ket_thuc - bat_dau).total_seconds()

        with lock:
            print(f"{ten_db} đã hoàn thành món {mon['ten']}!")
            thong_ke[ten_db]["so_mon"] += 1
            thong_ke[ten_db]["tong_tg"] += thuc_te
            thong_ke[ten_db]["danh_sach"].append(f"{mon['ma']} - {mon['ten']}")
            log_file.write(
                f"{mon['ma']} - {mon['ten']} | {ten_db} | "
                f"Bắt đầu: {bat_dau:%H:%M:%S} | Kết thúc: {ket_thuc:%H:%M:%S} | "
                f"Thực tế: {thuc_te:.2f}s\n"
            )

        hang_doi.task_done()


def main():
    print("=== MÔ PHỎNG NHÀ HÀNG THỦY TẠ (HỒ GƯƠM) ===")
    so_dau_bep = nhap_so_duong("Nhập số lượng đầu bếp", 3)
    so_mon = nhap_so_duong("Nhập số lượng món ăn (gợi ý 10-20)", 12)

    # Khởi tạo danh sách món ăn và đưa vào hàng đợi FIFO
    hang_doi = queue.Queue()
    tong_tg_mon = 0
    print("\n--- DANH SÁCH MÓN ĂN ---")
    for i in range(1, so_mon + 1):
        ten = THUC_DON[(i - 1) % len(THUC_DON)]
        if i > len(THUC_DON):
            ten = f"{ten} ({i})"
        tg = random.randint(1, 5)
        tong_tg_mon += tg
        mon = {"ma": f"M{i:02d}", "ten": ten, "thoi_gian": tg}
        hang_doi.put(mon)
        print(f"  {mon['ma']} - {mon['ten']} ({tg} giây)")

    # Khởi tạo thống kê dùng chung và khóa đồng bộ
    lock = threading.Lock()
    thong_ke = {
        f"Đầu bếp {i}": {"so_mon": 0, "tong_tg": 0.0, "danh_sach": []}
        for i in range(1, so_dau_bep + 1)
    }

    print("\n--- BẮT ĐẦU CHẾ BIẾN ---")
    tg_bat_dau = time.perf_counter()
    with open("restaurant_log.txt", "w", encoding="utf-8") as log_file:
        log_file.write("=== NHẬT KÝ HOẠT ĐỘNG NHÀ HÀNG THỦY TẠ ===\n")
        luong_dau_bep = [
            threading.Thread(
                target=dau_bep_lam_viec,
                args=(ten_db, hang_doi, lock, thong_ke, log_file),
            )
            for ten_db in thong_ke
        ]
        for t in luong_dau_bep:
            t.start()
        for t in luong_dau_bep:
            t.join()

    tong_tg_chay = time.perf_counter() - tg_bat_dau
    print("\nTất cả các món ăn đã được chế biến xong!")
    print(f"Tổng thời gian chạy thực tế: {tong_tg_chay:.2f}s (so với tuần tự ~{tong_tg_mon}s)")
    print("Đã lưu nhật ký hoạt động vào tệp: restaurant_log.txt")

    # Hiển thị bảng thống kê
    print("\n=== BẢNG THỐNG KÊ KẾT QUẢ ===")
    print(f"{'Đầu bếp':<12} | {'Số món':>6} | {'Tổng TG':>8} | Danh sách món đã hoàn thành")
    print("-" * 75)
    for ten_db, du_lieu in thong_ke.items():
        ds = ", ".join(du_lieu["danh_sach"]) if du_lieu["danh_sach"] else "Không có"
        print(f"{ten_db:<12} | {du_lieu['so_mon']:>6} | {du_lieu['tong_tg']:>7.2f}s | {ds}")


if __name__ == "__main__":
    main()
