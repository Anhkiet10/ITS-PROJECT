# Giao diện so sánh phương án – Làn sóng xanh Xô Viết Nghệ Tĩnh

## Cài đặt (một lần)
1. Cài Python 3.10+ và SUMO (có biến môi trường `SUMO_HOME`).
2. Mở Terminal tại thư mục này (trong VS Code: **Ctrl + `**) và chạy:
   ```
   pip install -r requirements.txt
   ```
   (Tùy chọn, để "Chạy lại đánh giá" nhanh hơn nhiều: `pip install libsumo`)

## Mở giao diện
- Bấm đúp `mo_giao_dien.bat`, **hoặc** trong Terminal: `streamlit run giao_dien.py`
- Trình duyệt tự mở. Giữ cửa sổ Terminal mở trong lúc dùng; đóng nó để tắt giao diện.
- Không dùng nút ▶ Run của VS Code (sẽ không hiện giao diện).

## Cấu trúc
- `giao_dien.py` – toàn bộ giao diện (chỉ Python, không có HTML).
- `xvnt/` – mô hình SUMO, kết quả, script. Giao diện đọc thư mục này theo đường dẫn tương đối,
  nên clone repo về đâu cũng chạy được.

## Các mục
| Mục | Làm gì |
|---|---|
| Tổng quan | Sơ đồ tuyến, 4 nút, kịch bản, 5 phương án |
| So sánh phương án | Chọn kịch bản + 2 phương án trở lên; thẻ số liệu có % so với mốc; biểu đồ theo nhóm xe và qua kịch bản; xuất Excel |
| Chi tiết phương án | Cách hoạt động, ưu/nhược điểm, offset và kết quả theo kịch bản |
| Xem mô phỏng SUMO | Chọn phương án (A, B, C, S, V) + kịch bản → mở SUMO GUI có ô đếm ngược |
| Biểu đồ không gian – thời gian | Dải xanh hai chiều của A, B, C, V |
| Tự chỉnh offset | Thanh trượt offset / chu kỳ / tốc độ → băng thông cập nhật ngay |
| Chạy lại đánh giá | Chạy lại `xvnt/danh_gia_tat_ca.py` cho các phương án chọn, có thanh tiến độ |
| Thuật ngữ | Giải thích nhanh các khái niệm |

## Gợi ý cho git
Nên thêm vào `.gitignore`: `__pycache__/`, `xvnt/ketqua_*.xml`, `xvnt/_*`
(các file này sinh ra mỗi lần chạy mô phỏng).
