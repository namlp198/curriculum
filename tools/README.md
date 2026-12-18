# Xuất lessons, labs và cheatsheets sang HTML, PDF

`export_docs.py` đọc các tệp `.md` đã được Git theo dõi của từng giáo trình và ghi ra `<module>/export/`.

Cheatsheets của repo này được xuất vào `cheatsheets/export/`; hình được nhúng sẵn trong tệp HTML. Hình SVG do `cheatsheet_figures.py` sinh ra (chỉ dùng thư viện chuẩn, vẽ bằng `svgplot.py`).

Giáo trình Embedded không có thư mục `lessons/`: tệp module lý thuyết được xuất vào `export/` của thư mục phần, còn lab vào `labs/module-XX/export/`.

## Cài đặt một lần

Chạy từ thư mục gốc của repo mục lục. Cần Python ≥ 3.11, Node.js và Microsoft Edge.

```powershell
python -m venv .venv
```

```powershell
.venv\Scripts\python -m pip install -r tools\requirements.txt
```

```powershell
npm install --prefix .venv\mermaid --ignore-scripts mermaid@11
```

## Chạy

```powershell
.venv\Scripts\python tools\export_docs.py
```

Thêm một phần tên repo để chỉ xuất repo đó (ví dụ `slam`), `cheatsheets` để chỉ xuất cheatsheets, hoặc `--no-pdf` để chỉ tạo HTML. Chạy lại sau khi sửa bài; đầu ra không tự cập nhật.

## Thuật ngữ viết tắt

`glossary_data.py` là danh sách từ viết tắt (tên tiếng Anh, nghĩa, lĩnh vực). `expand_abbreviations.py` chèn *ABC (Full Name)* ở lần dùng đầu tiên trong từng cheatsheet (bỏ qua code, công thức, liên kết, tiêu đề và mục Nguồn) và sinh `cheatsheets/thuat-ngu-viet-tat.md`. Chạy lại nhiều lần không chèn trùng; `--check` chỉ báo cáo.

```powershell
python tools\expand_abbreviations.py
```
