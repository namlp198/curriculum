# Handoff: Nâng cấp toàn diện bài học `slam-nav2-master-curriculum` & Thiết lập `decisions/` + `handoff/`

- **Ngày:** 2026-12-19
- **Nhánh Git:** `develop` (repo gốc `curriculum`), `main` (5 repo con)
- **Trạng thái:** Hoàn tất

## 1. Đã hoàn thành
- Rà soát toàn bộ 55 bài học của `slam-nav2-master-curriculum` và nâng cấp qua 3 đợt (P0, P1, P2):
  - **P0:** Sửa `templates/lesson-template.md`, sửa lỗi nhất quán bài 4.5 & 5.6, viết hoàn chỉnh 10 bài khung trống M06 (6.1–6.6) & M07 (7.1–7.4) kèm 10 hình SVG trực quan.
  - **P1:** Nâng chiều sâu M04 (4.1–4.8) & M05 (5.1–5.7) kèm 10 hình SVG, sơ đồ Mermaid, YAML/C++ thực chiến và nội dung v1.2 (bảng sẵn sàng gói 3D/2.5D, semantic traversability ☆).
  - **P2:** Tạo thêm 12 hình SVG cho M01–M03, đồng bộ `Mode H`/`Mode S` + mạch `T1–T4` cho 55/55 bài, liên kết chéo tới `cheatsheets/truc-quan/`.
- Xuất lại toàn bộ bản HTML và PDF cho `slam-nav2-master-curriculum` bằng `tools/export_docs.py slam`.
- Khởi tạo thư mục `decisions/` và `handoff/` (kèm `README.md` mẫu) tại repo gốc `curriculum` và cả 5 repo giáo trình con.
- Commit, push `origin` và đồng bộ local/origin cho cả 6 repo.

## 2. Đang dang dở / Chưa làm
- Chưa rà soát sâu tương tự cho phần `lessons` của 4 repo giáo trình còn lại (`ai-engineering`, `computer-vision`, `embedded-systems`, `network-infrastructure`).

## 3. Bước tiếp theo ưu tiên
- Nếu muốn áp dụng cùng chuẩn trực quan (SVG + Mermaid + liên hệ thực tế + `cheatsheets/truc-quan`), có thể chọn 1 trong 4 repo còn lại để rà soát và nâng cấp ở phiên tiếp theo.

## 4. Lệnh kiểm chứng / tái lập nhanh
- Xuất lại HTML + PDF cho một giáo trình: `.venv\Scripts\python.exe tools\export_docs.py slam`
- Sinh lại hình SVG của từng module SLAM: `python slam-nav2-master-curriculum/<module>/assets/make_figures.py`
