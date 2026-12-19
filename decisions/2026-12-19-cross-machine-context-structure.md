# Quyết định: Chuẩn hóa thư mục `decisions/` và `handoff/` trên toàn hệ sinh thái `curriculum`

- **Ngày:** 2026-12-19
- **Trạng thái:** Đã duyệt

## 1. Bối cảnh
Hệ sinh thái `curriculum` gồm 1 repo gốc (`curriculum`, nhánh `develop`) và 5 repo giáo trình con (`ai-engineering`, `computer-vision`, `embedded-systems`, `network-infrastructure`, `slam-nav2`, nhánh `main`). Khi làm việc luân phiên giữa nhiều máy tính và nhiều phiên làm việc AI/kỹ sư, ngữ cảnh thiết kế và trạng thái công việc dễ bị thất lạc nếu chỉ nằm trong lịch sử chat cục bộ.

## 2. Quyết định
- Thêm 2 thư mục chuẩn hóa `decisions/` (lưu ADR quyết định kiến trúc/biên soạn) và `handoff/` (lưu bàn giao trạng thái cuối phiên) vào **repo gốc `curriculum`** và **tất cả 5 repo giáo trình con**.
- Đặt tên tệp theo quy ước `YYYY-MM-DD-<ten-ngan-gon>.md` kèm `README.md` mẫu trong mỗi thư mục.

## 3. Phương án đã cân nhắc & Lý do loại
- **Chỉ lưu trong ghi chú ngoài repo (Notion/Obsidian):** Không tự đồng bộ theo nhánh/commit của Git khi chuyển máy.
- **Chỉ lưu ở repo gốc `curriculum`:** Khi làm việc độc lập trong một repo con sẽ thiếu ngữ cảnh riêng của giáo trình đó.

## 4. Hệ quả & Việc cần tuân thủ tiếp theo
- Sau mỗi phiên nâng cấp lớn, cập nhật 1 file handoff mới (và 1 file decision nếu có quyết định chuẩn hóa mới), rồi commit + push cả repo con lẫn repo gốc.
