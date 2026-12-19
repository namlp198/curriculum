# Curriculum – mục lục

Điểm vào chung cho 5 giáo trình kỹ thuật. Mỗi giáo trình nằm trong một repo riêng, có phiên bản và nhật ký thay đổi riêng; repo này chứa mục lục và các cheatsheet kiến thức nền dùng chung.

## Giáo trình

| Giáo trình | Phạm vi | Thời lượng theo giáo trình | Môi trường chính |
|---|---|---|---|
| [AI Engineering](https://github.com/namlp198/ai-engineering-master-curriculum) | Xây dựng, đánh giá, bảo mật và vận hành hệ thống AI | 28 tuần (tự học: dự phòng ~36 tuần) | Python ≥ 3.11, `uv`; Windows, một phần cần Linux/WSL2 |
| [Computer Vision](https://github.com/namlp198/computer-vision-master-curriculum) | 2D/3D perception, ước lượng trạng thái, real-time trên edge | Core ~1.400 giờ (16–18 tháng, 18–20 giờ/tuần), chuyên sâu thêm ~290–340 giờ | Ubuntu 24.04, ROS 2 Jazzy, C++, Python, JetPack |
| [Embedded Systems – STM32](https://github.com/namlp198/embedded-systems-master-curriculum) | Từ nền tảng, register-level đến sản phẩm công nghiệp | Khoảng 28 tháng, 15 giờ/tuần | STM32 NUCLEO, CMake |
| [Network Infrastructure](https://github.com/namlp198/network-infrastructure-master-curriculum) | Mạng doanh nghiệp, công nghiệp và mạng cho robot | 40 tuần, 10–12 giờ/tuần | Linux/WSL2, Python ≥ 3.10 |
| [SLAM & Nav2](https://github.com/namlp198/slam-nav2-master-curriculum) | SLAM, định vị, sensor fusion, điều hướng tự hành | 36 tuần (tăng tốc 32), 15–18 giờ/tuần | Ubuntu 24.04, ROS 2 Jazzy, C++, Python |

Phiên bản và phần nào đã viết xong: xem `README.md` và `CHANGELOG.md` của từng repo.

## Bắt đầu từng giáo trình

| Giáo trình | Đọc trước | Lộ trình |
|---|---|---|
| AI Engineering | [README](https://github.com/namlp198/ai-engineering-master-curriculum#readme) | [LEARNING-ROADMAP.md](https://github.com/namlp198/ai-engineering-master-curriculum/blob/main/LEARNING-ROADMAP.md) |
| Computer Vision | [README](https://github.com/namlp198/computer-vision-master-curriculum#readme) | [LEARNING-ROADMAP.md](https://github.com/namlp198/computer-vision-master-curriculum/blob/main/LEARNING-ROADMAP.md) |
| Embedded Systems | [README](https://github.com/namlp198/embedded-systems-master-curriculum#readme) | [00-Dependency-Map.md](https://github.com/namlp198/embedded-systems-master-curriculum/blob/main/00-Dependency-Map.md) |
| Network Infrastructure | [README](https://github.com/namlp198/network-infrastructure-master-curriculum#readme) | [LEARNING-ROADMAP.md](https://github.com/namlp198/network-infrastructure-master-curriculum/blob/main/LEARNING-ROADMAP.md) |
| SLAM & Nav2 | [README](https://github.com/namlp198/slam-nav2-master-curriculum#readme) | [LEARNING-ROADMAP.md](https://github.com/namlp198/slam-nav2-master-curriculum/blob/main/LEARNING-ROADMAP.md) |

## Cheatsheets

[19 cheatsheet](cheatsheets/README.md) tóm tắt toán, tín hiệu, điều khiển, học máy, LLM, vi điều khiển, CAN bus, CANopen, giao thức mạng, robot, xử lý ảnh và thuật toán dùng trong cả 5 giáo trình, có bản `.md`, `.html` và `.pdf`. Trang đó cũng cho biết giáo trình nào cần môn nào.

## Liên hệ giữa các giáo trình

- Capstone của AI Engineering (M11) có các track Robotics, Embedded và Network, lấy đề bài thực hành từ SLAM & Nav2, Embedded Systems và Network Infrastructure.
- Computer Vision và SLAM & Nav2 dùng chung nền Ubuntu 24.04 + ROS 2 Jazzy, nên có thể dựng một môi trường cho cả hai.

## Lấy về máy

Clone repo này, rồi clone các giáo trình cần học vào bên trong nó. `.gitignore` bỏ qua các thư mục con nên mỗi repo vẫn độc lập.

```powershell
git clone https://github.com/namlp198/ai-engineering-master-curriculum.git
```

```powershell
git clone https://github.com/namlp198/computer-vision-master-curriculum.git
```

```powershell
git clone https://github.com/namlp198/embedded-systems-master-curriculum.git
```

```powershell
git clone https://github.com/namlp198/network-infrastructure-master-curriculum.git
```

```powershell
git clone https://github.com/namlp198/slam-nav2-master-curriculum.git
```
