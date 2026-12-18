# Thuật ngữ viết tắt trong các cheatsheet

Tra nhanh các từ viết tắt dùng trong [19 cheatsheet](README.md), nhóm theo lĩnh vực. Cột cuối cho biết cheatsheet nào có dùng. Trong từng cheatsheet, mỗi từ viết tắt được viết đầy đủ một lần ở lần dùng đầu tiên theo dạng *ABC (Full English Name)*.

Một số từ viết tắt có nhiều nghĩa tùy lĩnh vực (ví dụ MAC, ID, DC): các nghĩa nằm ở các hàng riêng và cột cheatsheet cho biết nghĩa nào đang dùng. Tên riêng của sản phẩm hoặc thư viện (STM32, FreeRTOS, PyTorch, ...) không phải viết tắt nên không có trong bảng.

Bảng này và phần chèn tên đầy đủ được sinh từ `tools/glossary_data.py` bằng `tools/expand_abbreviations.py`; thêm cheatsheet hoặc từ viết tắt mới thì sửa tệp dữ liệu rồi chạy lại.

## Lĩnh vực

1. [Toán, đại số tuyến tính, giải tích](#1-toán-đại-số-tuyến-tính-giải-tích) (9)
2. [Xác suất và thống kê](#2-xác-suất-và-thống-kê) (10)
3. [Tối ưu, phương pháp số, số học máy tính](#3-tối-ưu-phương-pháp-số-số-học-máy-tính) (17)
4. [Mạch điện và tín hiệu tương tự](#4-mạch-điện-và-tín-hiệu-tương-tự) (11)
5. [Xử lý tín hiệu số](#5-xử-lý-tín-hiệu-số) (9)
6. [Điều khiển tự động](#6-điều-khiển-tự-động) (8)
7. [Hình học 3D, cảm biến và thị giác](#7-hình-học-3d-cảm-biến-và-thị-giác) (13)
8. [Ước lượng trạng thái](#8-ước-lượng-trạng-thái) (11)
9. [Học máy, thị giác máy tính, LLM và RAG](#9-học-máy-thị-giác-máy-tính-llm-và-rag) (66)
10. [Toán rời rạc, thuật toán, mật mã](#10-toán-rời-rạc-thuật-toán-mật-mã) (12)
11. [Thông tin, truyền thông và mạng](#11-thông-tin-truyền-thông-và-mạng) (16)
12. [Giao thức mạng](#12-giao-thức-mạng) (57)
13. [Vi điều khiển, ngoại vi và RTOS](#13-vi-điều-khiển-ngoại-vi-và-rtos) (50)
14. [Robot: bản đồ, định vị, lập kế hoạch](#14-robot-bản-đồ-định-vị-lập-kế-hoạch) (15)
15. [Xử lý ảnh](#15-xử-lý-ảnh) (18)
16. [CAN bus](#16-can-bus) (60)
17. [CANopen](#17-canopen) (27)
18. [Đơn vị và ký hiệu chung](#18-đơn-vị-và-ký-hiệu-chung) (8)

## 1. Toán, đại số tuyến tính, giải tích

| Viết tắt | Tên tiếng Anh | Nghĩa | Cheatsheet |
|---|---|---|---|
| **AMD** | Approximate Minimum Degree | thuật toán sắp lại thứ tự biến cho ma trận thưa | [01](01-dai-so-tuyen-tinh.md) |
| **COLAMD** | Column Approximate Minimum Degree | biến thể AMD theo cột | [01](01-dai-so-tuyen-tinh.md) |
| **CSR/CSC** | Compressed Sparse Row / Compressed Sparse Column | định dạng lưu ma trận thưa theo hàng / cột | [01](01-dai-so-tuyen-tinh.md) |
| **KKT** | Karush–Kuhn–Tucker conditions | điều kiện tối ưu có ràng buộc | [02](02-giai-tich.md), [04](04-toi-uu-phuong-phap-so.md) |
| **LU** | Lower–Upper decomposition | phân rã thành ma trận tam giác dưới và trên | [01](01-dai-so-tuyen-tinh.md) |
| **PCA** | Principal Component Analysis | phân tích thành phần chính | [01](01-dai-so-tuyen-tinh.md) |
| **QR** | QR decomposition | phân rã thành Q trực giao và R tam giác trên | [01](01-dai-so-tuyen-tinh.md), [04](04-toi-uu-phuong-phap-so.md) |
| **SPD** | Symmetric Positive Definite | đối xứng xác định dương | [01](01-dai-so-tuyen-tinh.md) |
| **SVD** | Singular Value Decomposition | phân rã giá trị suy biến | [01](01-dai-so-tuyen-tinh.md), [08](08-hinh-hoc-3d.md) |

## 2. Xác suất và thống kê

| Viết tắt | Tên tiếng Anh | Nghĩa | Cheatsheet |
|---|---|---|---|
| **ANOVA** | Analysis of Variance | phân tích phương sai | [03](03-xac-suat-thong-ke.md) |
| **AR(1)** | first-order Autoregressive model | mô hình tự hồi quy bậc 1 | [03](03-xac-suat-thong-ke.md) |
| **CDF** | Cumulative Distribution Function | hàm phân phối tích lũy | [03](03-xac-suat-thong-ke.md) |
| **MAP** | Maximum A Posteriori | cực đại hậu nghiệm | [03](03-xac-suat-thong-ke.md) |
| **MCMC** | Markov Chain Monte Carlo | Monte Carlo chuỗi Markov | [03](03-xac-suat-thong-ke.md) |
| **MLE** | Maximum Likelihood Estimation | ước lượng hợp lý cực đại | [03](03-xac-suat-thong-ke.md) |
| **PDF** | Probability Density Function | hàm mật độ xác suất | [03](03-xac-suat-thong-ke.md) |
| **RMS** | Root Mean Square | giá trị căn quân phương | [08](08-hinh-hoc-3d.md) |
| **RMSE** | Root Mean Square Error | sai số căn quân phương | [10](10-hoc-may.md), [16](16-ban-do-va-lap-ke-hoach-robot.md), [17](17-xu-ly-anh.md) |
| **SNR** | Signal-to-Noise Ratio | tỉ số tín hiệu trên nhiễu | [05](05-mach-dien-tin-hieu-tuong-tu.md), [12](12-thong-tin-truyen-thong-mang.md), [17](17-xu-ly-anh.md) |

## 3. Tối ưu, phương pháp số, số học máy tính

| Viết tắt | Tên tiếng Anh | Nghĩa | Cheatsheet |
|---|---|---|---|
| **BDF** | Backward Differentiation Formula | công thức vi phân lùi | [02](02-giai-tich.md) |
| **BFGS** | Broyden–Fletcher–Goldfarb–Shanno | thuật toán tựa Newton | [04](04-toi-uu-phuong-phap-so.md) |
| **FP16/BF16** | 16-bit Floating Point / Brain Floating Point | số thực 16 bit / bfloat16 | [10](10-hoc-may.md) |
| **GD** | Gradient Descent | hạ gradient | [04](04-toi-uu-phuong-phap-so.md) |
| **IEEE** | Institute of Electrical and Electronics Engineers | tổ chức kỹ sư điện và điện tử | [04](04-toi-uu-phuong-phap-so.md), [15](15-giao-thuc-mang.md) |
| **LM** | Levenberg–Marquardt | thuật toán bình phương tối thiểu phi tuyến | [08](08-hinh-hoc-3d.md) |
| **LSB** | Least Significant Bit | bit có trọng số thấp nhất | [05](05-mach-dien-tin-hieu-tuong-tu.md), [18](18-can-bus.md) |
| **MSB** | Most Significant Bit | bit có trọng số cao nhất | [18](18-can-bus.md) |
| **NaN** | Not a Number | không phải số | [10](10-hoc-may.md) |
| **NumPy** | Numerical Python | thư viện số cho Python | [01](01-dai-so-tuyen-tinh.md), [17](17-xu-ly-anh.md) |
| **Q15** | Q-format fixed-point with 15 fractional bits | số cố định 15 bit phần thập phân | [06](06-xu-ly-tin-hieu-so.md) |
| **Q30** | Q-format fixed-point with 30 fractional bits | số cố định 30 bit phần thập phân | [06](06-xu-ly-tin-hieu-so.md) |
| **Q31** | Q-format fixed-point with 31 fractional bits | số cố định 31 bit phần thập phân | [06](06-xu-ly-tin-hieu-so.md) |
| **RANSAC** | RANdom SAmple Consensus | ước lượng bền vững bằng lấy mẫu ngẫu nhiên | [03](03-xac-suat-thong-ke.md), [04](04-toi-uu-phuong-phap-so.md), [17](17-xu-ly-anh.md) |
| **RK2** | 2nd-order Runge–Kutta | Runge–Kutta bậc 2 | [02](02-giai-tich.md) |
| **RK4** | 4th-order Runge–Kutta | Runge–Kutta bậc 4 | [02](02-giai-tich.md) |
| **SciPy** | Scientific Python | thư viện khoa học cho Python | [06](06-xu-ly-tin-hieu-so.md), [08](08-hinh-hoc-3d.md) |

## 4. Mạch điện và tín hiệu tương tự

| Viết tắt | Tên tiếng Anh | Nghĩa | Cheatsheet |
|---|---|---|---|
| **ADC** | Analog-to-Digital Converter | bộ chuyển đổi tương tự–số | [05](05-mach-dien-tin-hieu-tuong-tu.md), [06](06-xu-ly-tin-hieu-so.md) |
| **CMOS** | Complementary Metal–Oxide–Semiconductor | công nghệ bán dẫn bù | [14](14-vi-dieu-khien-rtos.md) |
| **DC** | Direct Current | dòng một chiều (hoặc thành phần một chiều) | [06](06-xu-ly-tin-hieu-so.md) |
| **GBW** | Gain–Bandwidth product | tích độ lợi–băng thông | [05](05-mach-dien-tin-hieu-tuong-tu.md) |
| **GND** | Ground | đất, điểm nối đất tham chiếu | [14](14-vi-dieu-khien-rtos.md), [18](18-can-bus.md) |
| **KCL** | Kirchhoff's Current Law | định luật dòng Kirchhoff | [05](05-mach-dien-tin-hieu-tuong-tu.md) |
| **KVL** | Kirchhoff's Voltage Law | định luật áp Kirchhoff | [05](05-mach-dien-tin-hieu-tuong-tu.md) |
| **MOSFET** | Metal–Oxide–Semiconductor Field-Effect Transistor | transistor hiệu ứng trường | [05](05-mach-dien-tin-hieu-tuong-tu.md) |
| **RC** | Resistor–Capacitor | mạch điện trở–tụ điện | [05](05-mach-dien-tin-hieu-tuong-tu.md), [18](18-can-bus.md) |
| **SR** | Slew Rate | tốc độ thay đổi điện áp đầu ra tối đa | [05](05-mach-dien-tin-hieu-tuong-tu.md) |
| **VCC** | Voltage at the Common Collector | điện áp nguồn cấp dương | [18](18-can-bus.md) |

## 5. Xử lý tín hiệu số

| Viết tắt | Tên tiếng Anh | Nghĩa | Cheatsheet |
|---|---|---|---|
| **BIBO** | Bounded-Input Bounded-Output | đầu vào bị chặn cho đầu ra bị chặn | [06](06-xu-ly-tin-hieu-so.md) |
| **CMSIS-DSP** | Cortex Microcontroller Software Interface Standard – Digital Signal Processing | thư viện DSP của Arm cho Cortex-M | [06](06-xu-ly-tin-hieu-so.md) |
| **DFT** | Discrete Fourier Transform | biến đổi Fourier rời rạc | [06](06-xu-ly-tin-hieu-so.md) |
| **DTFT** | Discrete-Time Fourier Transform | biến đổi Fourier thời gian rời rạc | [06](06-xu-ly-tin-hieu-so.md) |
| **EMA** | Exponential Moving Average | trung bình trượt mũ | [06](06-xu-ly-tin-hieu-so.md) |
| **FFT** | Fast Fourier Transform | biến đổi Fourier nhanh | [06](06-xu-ly-tin-hieu-so.md), [11](11-toan-roi-rac-thuat-toan.md) |
| **FIR** | Finite Impulse Response | đáp ứng xung hữu hạn | [06](06-xu-ly-tin-hieu-so.md) |
| **IIR** | Infinite Impulse Response | đáp ứng xung vô hạn | [06](06-xu-ly-tin-hieu-so.md) |
| **LTI** | Linear Time-Invariant | tuyến tính bất biến theo thời gian | [06](06-xu-ly-tin-hieu-so.md) |

## 6. Điều khiển tự động

| Viết tắt | Tên tiếng Anh | Nghĩa | Cheatsheet |
|---|---|---|---|
| **GM** | Gain Margin | biên độ dự trữ | [07](07-dieu-khien-tu-dong.md) |
| **LQR** | Linear–Quadratic Regulator | bộ điều chỉnh tuyến tính–toàn phương | [07](07-dieu-khien-tu-dong.md) |
| **MPC** | Model Predictive Control | điều khiển dự báo theo mô hình | [07](07-dieu-khien-tu-dong.md) |
| **PI** | Proportional–Integral | bộ điều khiển tỉ lệ–tích phân | [07](07-dieu-khien-tu-dong.md) |
| **PID** | Proportional–Integral–Derivative | bộ điều khiển tỉ lệ–tích phân–vi phân | [07](07-dieu-khien-tu-dong.md) |
| **PM** | Phase Margin | pha dự trữ | [07](07-dieu-khien-tu-dong.md) |
| **SIMC** | Simple Internal Model Control | quy tắc chỉnh PID theo mô hình nội | [07](07-dieu-khien-tu-dong.md) |
| **ZOH** | Zero-Order Hold | giữ bậc không | [07](07-dieu-khien-tu-dong.md) |

## 7. Hình học 3D, cảm biến và thị giác

| Viết tắt | Tên tiếng Anh | Nghĩa | Cheatsheet |
|---|---|---|---|
| **BA** | Bundle Adjustment | hiệu chỉnh khối | [08](08-hinh-hoc-3d.md) |
| **ChArUco** | Chessboard + ArUco markers | bảng cờ vua kết hợp mã ArUco | [08](08-hinh-hoc-3d.md) |
| **DLT** | Direct Linear Transform | biến đổi tuyến tính trực tiếp | [08](08-hinh-hoc-3d.md) |
| **IMU** | Inertial Measurement Unit | cảm biến quán tính | [03](03-xac-suat-thong-ke.md), [08](08-hinh-hoc-3d.md), [09](09-uoc-luong-trang-thai.md), [16](16-ban-do-va-lap-ke-hoach-robot.md) |
| **IR** | Infrared | hồng ngoại | [08](08-hinh-hoc-3d.md) |
| **LiDAR** | Light Detection and Ranging | đo khoảng cách bằng laser | [08](08-hinh-hoc-3d.md), [09](09-uoc-luong-trang-thai.md), [16](16-ban-do-va-lap-ke-hoach-robot.md) |
| **PnP** | Perspective-n-Point | bài toán tìm tư thế camera từ n điểm | [08](08-hinh-hoc-3d.md) |
| **RPY** | Roll–Pitch–Yaw | góc lăn–chúc–hướng | [08](08-hinh-hoc-3d.md) |
| **SE(2)** | Special Euclidean group in 2D | nhóm các phép biến đổi cứng trong mặt phẳng | [08](08-hinh-hoc-3d.md) |
| **SE(3)** | Special Euclidean group in 3D | nhóm các phép biến đổi cứng trong không gian | [08](08-hinh-hoc-3d.md), [16](16-ban-do-va-lap-ke-hoach-robot.md) |
| **SO(3)** | Special Orthogonal group in 3D | nhóm các phép quay trong không gian | [08](08-hinh-hoc-3d.md) |
| **ToF** | Time of Flight | thời gian bay | [08](08-hinh-hoc-3d.md) |
| **VO** | Visual Odometry | đo quãng đường bằng ảnh | [08](08-hinh-hoc-3d.md) |

## 8. Ước lượng trạng thái

| Viết tắt | Tên tiếng Anh | Nghĩa | Cheatsheet |
|---|---|---|---|
| **ARW** | Angle Random Walk | bước ngẫu nhiên góc (nhiễu con quay) | [09](09-uoc-luong-trang-thai.md) |
| **EKF** | Extended Kalman Filter | bộ lọc Kalman mở rộng | [02](02-giai-tich.md), [09](09-uoc-luong-trang-thai.md) |
| **ESKF** | Error-State Kalman Filter | bộ lọc Kalman trạng thái sai số | [09](09-uoc-luong-trang-thai.md) |
| **FEJ** | First-Estimates Jacobian | Jacobian tại ước lượng đầu tiên | [09](09-uoc-luong-trang-thai.md) |
| **IEKF** | Iterated Extended Kalman Filter | EKF lặp bước hiệu chỉnh | [09](09-uoc-luong-trang-thai.md) |
| **NEES** | Normalized Estimation Error Squared | bình phương sai số ước lượng chuẩn hóa | [09](09-uoc-luong-trang-thai.md) |
| **NIS** | Normalized Innovation Squared | bình phương đổi mới chuẩn hóa | [09](09-uoc-luong-trang-thai.md) |
| **SLAM** | Simultaneous Localization and Mapping | định vị và dựng bản đồ đồng thời | [01](01-dai-so-tuyen-tinh.md), [04](04-toi-uu-phuong-phap-so.md), [09](09-uoc-luong-trang-thai.md) |
| **UKF** | Unscented Kalman Filter | bộ lọc Kalman không mùi | [09](09-uoc-luong-trang-thai.md) |
| **VIO** | Visual-Inertial Odometry | đo quãng đường bằng ảnh và quán tính | [09](09-uoc-luong-trang-thai.md), [16](16-ban-do-va-lap-ke-hoach-robot.md) |
| **VRW** | Velocity Random Walk | bước ngẫu nhiên vận tốc (nhiễu gia tốc kế) | [09](09-uoc-luong-trang-thai.md) |

## 9. Học máy, thị giác máy tính, LLM và RAG

| Viết tắt | Tên tiếng Anh | Nghĩa | Cheatsheet |
|---|---|---|---|
| **AdamW** | Adam with decoupled Weight decay | bộ tối ưu Adam tách phân rã trọng số | [10](10-hoc-may.md) |
| **AP** | Average Precision | độ chính xác trung bình | [10](10-hoc-may.md) |
| **API** | Application Programming Interface | giao diện lập trình ứng dụng | [14](14-vi-dieu-khien-rtos.md) |
| **AUC** | Area Under the Curve | diện tích dưới đường cong | [10](10-hoc-may.md) |
| **BatchNorm** | Batch Normalization | chuẩn hóa theo lô | [10](10-hoc-may.md) |
| **BM25** | Best Matching 25 | hàm xếp hạng văn bản BM25 | [13](13-llm-va-rag.md) |
| **BPE** | Byte-Pair Encoding | mã hóa cặp byte | [13](13-llm-va-rag.md) |
| **CIoU** | Complete Intersection over Union | IoU đầy đủ | [10](10-hoc-may.md) |
| **CNN** | Convolutional Neural Network | mạng nơ-ron tích chập | [10](10-hoc-may.md) |
| **COCO** | Common Objects in Context | bộ dữ liệu đối tượng thông dụng COCO | [10](10-hoc-may.md) |
| **DETR** | DEtection TRansformer | mô hình phát hiện đối tượng dùng transformer | [10](10-hoc-may.md) |
| **DIoU** | Distance Intersection over Union | IoU có khoảng cách tâm | [10](10-hoc-may.md) |
| **ECE** | Expected Calibration Error | sai số hiệu chuẩn kỳ vọng | [10](10-hoc-may.md) |
| **FFN** | Feed-Forward Network | mạng truyền thẳng | [13](13-llm-va-rag.md) |
| **FLOP** | Floating-Point Operation | phép tính dấu phẩy động | [13](13-llm-va-rag.md) |
| **FPN** | Feature Pyramid Network | mạng kim tự tháp đặc trưng | [10](10-hoc-may.md) |
| **FPR** | False Positive Rate | tỉ lệ dương giả | [10](10-hoc-may.md) |
| **GELU** | Gaussian Error Linear Unit | hàm kích hoạt GELU | [10](10-hoc-may.md) |
| **GIoU** | Generalized Intersection over Union | IoU tổng quát | [10](10-hoc-may.md) |
| **GPU** | Graphics Processing Unit | bộ xử lý đồ họa | [13](13-llm-va-rag.md) |
| **GroupNorm** | Group Normalization | chuẩn hóa theo nhóm | [10](10-hoc-may.md) |
| **HNSW** | Hierarchical Navigable Small World | đồ thị tìm kiếm láng giềng gần đúng | [13](13-llm-va-rag.md) |
| **HOTA** | Higher Order Tracking Accuracy | độ chính xác bám bậc cao | [10](10-hoc-may.md) |
| **IDF1** | Identification F1 score | điểm F1 định danh | [10](10-hoc-may.md) |
| **InfoNCE** | Information Noise-Contrastive Estimation | hàm mất mát tương phản | [10](10-hoc-may.md) |
| **IoU** | Intersection over Union | tỉ lệ giao trên hợp | [10](10-hoc-may.md) |
| **IVF** | Inverted File index | chỉ mục tệp đảo | [13](13-llm-va-rag.md) |
| **KL** | Kullback–Leibler divergence | phân kỳ Kullback–Leibler | [12](12-thong-tin-truyen-thong-mang.md) |
| **KV** | Key–Value | khóa–giá trị (bộ nhớ đệm attention) | [13](13-llm-va-rag.md) |
| **LayerNorm** | Layer Normalization | chuẩn hóa theo lớp | [10](10-hoc-may.md) |
| **LLM** | Large Language Model | mô hình ngôn ngữ lớn | [10](10-hoc-may.md), [13](13-llm-va-rag.md) |
| **LoRA** | Low-Rank Adaptation | tinh chỉnh bằng ma trận hạng thấp | [01](01-dai-so-tuyen-tinh.md), [10](10-hoc-may.md) |
| **LR** | Learning Rate | tốc độ học | [10](10-hoc-may.md) |
| **MAC** | Multiply–Accumulate | phép nhân–cộng | [10](10-hoc-may.md) |
| **MAE** | Masked Autoencoder / Mean Absolute Error | tự mã hóa có che / sai số tuyệt đối trung bình | [10](10-hoc-may.md) |
| **mAP** | mean Average Precision | độ chính xác trung bình qua các lớp | [10](10-hoc-may.md) |
| **MCC** | Matthews Correlation Coefficient | hệ số tương quan Matthews | [10](10-hoc-may.md) |
| **mIoU** | mean Intersection over Union | IoU trung bình theo lớp | [10](10-hoc-may.md) |
| **MLP** | Multi-Layer Perceptron | perceptron nhiều lớp | [10](10-hoc-may.md) |
| **MOTA** | Multiple Object Tracking Accuracy | độ chính xác bám nhiều đối tượng | [10](10-hoc-may.md) |
| **MRR** | Mean Reciprocal Rank | hạng nghịch đảo trung bình | [13](13-llm-va-rag.md) |
| **NLL** | Negative Log-Likelihood | âm log hợp lý | [13](13-llm-va-rag.md) |
| **NMS** | Non-Maximum Suppression | loại bỏ hộp chồng lấn không cực đại | [10](10-hoc-may.md), [17](17-xu-ly-anh.md) |
| **ONNX** | Open Neural Network Exchange | định dạng trao đổi mô hình mạng nơ-ron | [10](10-hoc-may.md) |
| **PPL** | Perplexity | độ rối | [13](13-llm-va-rag.md) |
| **PQ** | Product Quantization | lượng tử hóa tích | [13](13-llm-va-rag.md) |
| **PR** | Precision–Recall | độ chính xác–độ phủ | [10](10-hoc-may.md) |
| **PTQ** | Post-Training Quantization | lượng tử hóa sau huấn luyện | [10](10-hoc-may.md) |
| **QAT** | Quantization-Aware Training | huấn luyện có nhận biết lượng tử hóa | [10](10-hoc-may.md) |
| **RAG** | Retrieval-Augmented Generation | sinh văn bản có truy xuất bổ trợ | [10](10-hoc-may.md), [13](13-llm-va-rag.md) |
| **ReLU** | Rectified Linear Unit | hàm kích hoạt tuyến tính có chỉnh lưu | [02](02-giai-tich.md), [10](10-hoc-may.md) |
| **ResNet** | Residual Network | mạng phần dư | [10](10-hoc-may.md) |
| **RNN** | Recurrent Neural Network | mạng nơ-ron hồi quy | [10](10-hoc-may.md) |
| **ROC** | Receiver Operating Characteristic | đường đặc trưng hoạt động của bộ thu | [10](10-hoc-may.md) |
| **RoPE** | Rotary Position Embedding | mã hóa vị trí xoay | [10](10-hoc-may.md) |
| **RRF** | Reciprocal Rank Fusion | hợp nhất theo hạng nghịch đảo | [13](13-llm-va-rag.md) |
| **RT-DETR** | Real-Time DEtection TRansformer | DETR thời gian thực | [10](10-hoc-may.md) |
| **SGD** | Stochastic Gradient Descent | hạ gradient ngẫu nhiên | [10](10-hoc-may.md) |
| **SiLU** | Sigmoid Linear Unit | hàm kích hoạt SiLU (swish) | [10](10-hoc-may.md) |
| **SORT** | Simple Online and Realtime Tracking | bám đối tượng đơn giản trực tuyến | [10](10-hoc-may.md) |
| **TPOT** | Time Per Output Token | thời gian cho mỗi token đầu ra | [13](13-llm-va-rag.md) |
| **TPR** | True Positive Rate | tỉ lệ dương thật | [10](10-hoc-may.md) |
| **TTFT** | Time To First Token | thời gian tới token đầu tiên | [13](13-llm-va-rag.md) |
| **ViT** | Vision Transformer | transformer cho ảnh | [10](10-hoc-may.md) |
| **VOC** | Visual Object Classes | bộ dữ liệu nhận dạng đối tượng PASCAL VOC | [10](10-hoc-may.md) |
| **YOLO** | You Only Look Once | họ mô hình phát hiện đối tượng một giai đoạn | [10](10-hoc-may.md) |

## 10. Toán rời rạc, thuật toán, mật mã

| Viết tắt | Tên tiếng Anh | Nghĩa | Cheatsheet |
|---|---|---|---|
| **BFS** | Breadth-First Search | tìm kiếm theo chiều rộng | [11](11-toan-roi-rac-thuat-toan.md) |
| **CRC** | Cyclic Redundancy Check | kiểm tra dư thừa vòng | [11](11-toan-roi-rac-thuat-toan.md), [14](14-vi-dieu-khien-rtos.md), [18](18-can-bus.md), [19](19-canopen.md) |
| **CRC-15** | 15-bit Cyclic Redundancy Check | CRC 15 bit (CAN) | [18](18-can-bus.md) |
| **CRC-16** | 16-bit Cyclic Redundancy Check | CRC 16 bit | [19](19-canopen.md) |
| **CRC-8** | 8-bit Cyclic Redundancy Check | CRC 8 bit | [18](18-can-bus.md) |
| **CRC32** | 32-bit Cyclic Redundancy Check | CRC 32 bit | [19](19-canopen.md) |
| **DFS** | Depth-First Search | tìm kiếm theo chiều sâu | [11](11-toan-roi-rac-thuat-toan.md) |
| **HMAC** | Hash-based Message Authentication Code | mã xác thực thông điệp dựa trên băm | [11](11-toan-roi-rac-thuat-toan.md) |
| **MAC** | Message Authentication Code | mã xác thực thông điệp | [18](18-can-bus.md) |
| **OAEP** | Optimal Asymmetric Encryption Padding | đệm mã hóa bất đối xứng tối ưu | [11](11-toan-roi-rac-thuat-toan.md) |
| **RSA** | Rivest–Shamir–Adleman | thuật toán mật mã khóa công khai | [11](11-toan-roi-rac-thuat-toan.md) |
| **XOR** | eXclusive OR | phép hoặc loại trừ | [11](11-toan-roi-rac-thuat-toan.md) |

## 11. Thông tin, truyền thông và mạng

| Viết tắt | Tên tiếng Anh | Nghĩa | Cheatsheet |
|---|---|---|---|
| **BDP** | Bandwidth–Delay Product | tích băng thông–độ trễ | [12](12-thong-tin-truyen-thong-mang.md), [15](15-giao-thuc-mang.md) |
| **BER** | Bit Error Rate | tỉ lệ lỗi bit | [12](12-thong-tin-truyen-thong-mang.md) |
| **IoT** | Internet of Things | Internet vạn vật | [15](15-giao-thuc-mang.md) |
| **IP** | Internet Protocol | giao thức liên mạng | [12](12-thong-tin-truyen-thong-mang.md), [15](15-giao-thuc-mang.md) |
| **ITU-T** | International Telecommunication Union – Telecommunication Standardization Sector | Liên minh Viễn thông Quốc tế, khối tiêu chuẩn hóa | [15](15-giao-thuc-mang.md) |
| **LAN** | Local Area Network | mạng cục bộ | [12](12-thong-tin-truyen-thong-mang.md), [15](15-giao-thuc-mang.md) |
| **MSS** | Maximum Segment Size | kích thước đoạn TCP tối đa | [12](12-thong-tin-truyen-thong-mang.md), [15](15-giao-thuc-mang.md) |
| **MTU** | Maximum Transmission Unit | kích thước gói tối đa trên một liên kết | [12](12-thong-tin-truyen-thong-mang.md), [15](15-giao-thuc-mang.md) |
| **NF** | Noise Figure | hệ số nhiễu | [12](12-thong-tin-truyen-thong-mang.md) |
| **QoS** | Quality of Service | chất lượng dịch vụ | [15](15-giao-thuc-mang.md) |
| **RFC** | Request for Comments | tài liệu chuẩn của IETF | [12](12-thong-tin-truyen-thong-mang.md), [15](15-giao-thuc-mang.md) |
| **RTT** | Round-Trip Time | thời gian khứ hồi | [12](12-thong-tin-truyen-thong-mang.md), [15](15-giao-thuc-mang.md) |
| **TTL** | Time To Live | thời gian sống của gói | [15](15-giao-thuc-mang.md) |
| **ULA** | Unique Local Address | địa chỉ cục bộ duy nhất (IPv6) | [12](12-thong-tin-truyen-thong-mang.md) |
| **VLSM** | Variable-Length Subnet Mask | mặt nạ mạng con độ dài thay đổi | [12](12-thong-tin-truyen-thong-mang.md) |
| **WAN** | Wide Area Network | mạng diện rộng | [15](15-giao-thuc-mang.md) |

## 12. Giao thức mạng

| Viết tắt | Tên tiếng Anh | Nghĩa | Cheatsheet |
|---|---|---|---|
| **AD** | Administrative Distance | khoảng cách quản trị | [15](15-giao-thuc-mang.md) |
| **AIMD** | Additive Increase, Multiplicative Decrease | tăng cộng, giảm nhân | [15](15-giao-thuc-mang.md) |
| **ARP** | Address Resolution Protocol | giao thức phân giải địa chỉ | [15](15-giao-thuc-mang.md) |
| **AS** | Autonomous System | hệ tự trị | [15](15-giao-thuc-mang.md) |
| **BBR** | Bottleneck Bandwidth and Round-trip propagation time | thuật toán điều khiển nghẽn BBR | [15](15-giao-thuc-mang.md) |
| **BE** | Best Effort | cố gắng tối đa | [15](15-giao-thuc-mang.md) |
| **BFD** | Bidirectional Forwarding Detection | phát hiện đứt liên kết hai chiều | [15](15-giao-thuc-mang.md) |
| **BGP** | Border Gateway Protocol | giao thức cổng biên | [15](15-giao-thuc-mang.md) |
| **CSMA/CD** | Carrier Sense Multiple Access / Collision Detection | đa truy cập cảm nhận sóng mang, phát hiện xung đột | [18](18-can-bus.md) |
| **DDS** | Data Distribution Service | dịch vụ phân phối dữ liệu | [15](15-giao-thuc-mang.md) |
| **DF** | Don't Fragment | cờ cấm phân mảnh IPv4 | [15](15-giao-thuc-mang.md) |
| **DHCP** | Dynamic Host Configuration Protocol | giao thức cấu hình máy chủ động | [15](15-giao-thuc-mang.md) |
| **DNS** | Domain Name System | hệ thống tên miền | [15](15-giao-thuc-mang.md) |
| **DORA** | Discover, Offer, Request, Acknowledge | bốn bước cấp phát DHCP | [15](15-giao-thuc-mang.md) |
| **DSCP** | Differentiated Services Code Point | điểm mã dịch vụ phân biệt | [15](15-giao-thuc-mang.md) |
| **eBGP** | external Border Gateway Protocol | BGP giữa các hệ tự trị | [15](15-giao-thuc-mang.md) |
| **ECMP** | Equal-Cost Multi-Path | đa đường chi phí bằng nhau | [15](15-giao-thuc-mang.md) |
| **EF** | Expedited Forwarding | chuyển tiếp ưu tiên | [15](15-giao-thuc-mang.md) |
| **EGP** | Exterior Gateway Protocol | giao thức cổng ngoài | [15](15-giao-thuc-mang.md) |
| **FCS** | Frame Check Sequence | chuỗi kiểm tra khung | [15](15-giao-thuc-mang.md) |
| **GRE** | Generic Routing Encapsulation | đóng gói định tuyến chung | [15](15-giao-thuc-mang.md) |
| **HTTP/3** | Hypertext Transfer Protocol version 3 | HTTP phiên bản 3 | [15](15-giao-thuc-mang.md) |
| **HTTPS** | Hypertext Transfer Protocol Secure | HTTP bảo mật | [15](15-giao-thuc-mang.md) |
| **iBGP** | internal Border Gateway Protocol | BGP trong một hệ tự trị | [15](15-giao-thuc-mang.md) |
| **ICMP** | Internet Control Message Protocol | giao thức thông điệp điều khiển Internet | [15](15-giao-thuc-mang.md) |
| **IFG** | Inter-Frame Gap | khoảng nghỉ giữa hai khung | [15](15-giao-thuc-mang.md) |
| **IGP** | Interior Gateway Protocol | giao thức cổng nội bộ | [15](15-giao-thuc-mang.md) |
| **IS-IS** | Intermediate System to Intermediate System | giao thức định tuyến trạng thái liên kết | [15](15-giao-thuc-mang.md) |
| **IW** | Initial Window | cửa sổ nghẽn ban đầu | [15](15-giao-thuc-mang.md) |
| **LACP** | Link Aggregation Control Protocol | giao thức gộp liên kết | [15](15-giao-thuc-mang.md) |
| **LSA** | Link-State Advertisement | thông báo trạng thái liên kết | [15](15-giao-thuc-mang.md) |
| **MAC** | Media Access Control | điều khiển truy cập môi trường (địa chỉ MAC) | [15](15-giao-thuc-mang.md) |
| **MED** | Multi-Exit Discriminator | bộ phân biệt đa lối ra (BGP) | [15](15-giao-thuc-mang.md) |
| **MQTT** | Message Queuing Telemetry Transport | giao thức nhắn tin đo xa cho IoT | [15](15-giao-thuc-mang.md) |
| **MSL** | Maximum Segment Lifetime | thời gian sống tối đa của đoạn | [15](15-giao-thuc-mang.md) |
| **NTP** | Network Time Protocol | giao thức thời gian mạng | [15](15-giao-thuc-mang.md) |
| **OPC UA** | Open Platform Communications Unified Architecture | kiến trúc thống nhất truyền thông mở | [15](15-giao-thuc-mang.md) |
| **OSPF** | Open Shortest Path First | giao thức đường ngắn nhất trước | [11](11-toan-roi-rac-thuat-toan.md), [15](15-giao-thuc-mang.md) |
| **PCP** | Priority Code Point | điểm mã ưu tiên (802.1p) | [15](15-giao-thuc-mang.md) |
| **PMTUD** | Path MTU Discovery | dò MTU trên đường đi | [15](15-giao-thuc-mang.md) |
| **PTP** | Precision Time Protocol | giao thức thời gian chính xác | [15](15-giao-thuc-mang.md) |
| **QUIC** | QUIC (name, originally Quick UDP Internet Connections) | giao thức truyền tải trên UDP | [15](15-giao-thuc-mang.md) |
| **RIP** | Routing Information Protocol | giao thức thông tin định tuyến | [15](15-giao-thuc-mang.md) |
| **RSTP** | Rapid Spanning Tree Protocol | giao thức cây bao trùm nhanh | [15](15-giao-thuc-mang.md) |
| **RTO** | Retransmission Timeout | thời gian chờ truyền lại | [15](15-giao-thuc-mang.md) |
| **RTP** | Real-time Transport Protocol | giao thức truyền tải thời gian thực | [15](15-giao-thuc-mang.md) |
| **RTPS** | Real-Time Publish-Subscribe | giao thức xuất bản–đăng ký thời gian thực | [15](15-giao-thuc-mang.md) |
| **SFD** | Start Frame Delimiter | byte đánh dấu bắt đầu khung Ethernet | [15](15-giao-thuc-mang.md) |
| **SNMP** | Simple Network Management Protocol | giao thức quản lý mạng đơn giản | [15](15-giao-thuc-mang.md) |
| **SSH** | Secure Shell | vỏ bảo mật | [15](15-giao-thuc-mang.md) |
| **STP** | Spanning Tree Protocol | giao thức cây bao trùm | [15](15-giao-thuc-mang.md) |
| **TCP** | Transmission Control Protocol | giao thức điều khiển truyền | [12](12-thong-tin-truyen-thong-mang.md), [15](15-giao-thuc-mang.md) |
| **TLS** | Transport Layer Security | bảo mật tầng giao vận | [15](15-giao-thuc-mang.md) |
| **UDP** | User Datagram Protocol | giao thức gói dữ liệu người dùng | [15](15-giao-thuc-mang.md) |
| **VID** | VLAN Identifier | mã định danh VLAN | [15](15-giao-thuc-mang.md) |
| **VLAN** | Virtual Local Area Network | mạng LAN ảo | [15](15-giao-thuc-mang.md) |
| **VXLAN** | Virtual eXtensible Local Area Network | mạng LAN ảo mở rộng | [15](15-giao-thuc-mang.md) |

## 13. Vi điều khiển, ngoại vi và RTOS

| Viết tắt | Tên tiếng Anh | Nghĩa | Cheatsheet |
|---|---|---|---|
| **ACK** | Acknowledge | xác nhận | [14](14-vi-dieu-khien-rtos.md), [15](15-giao-thuc-mang.md), [18](18-can-bus.md), [19](19-canopen.md) |
| **ACK/NACK** | Acknowledge / Negative Acknowledge | xác nhận / từ chối xác nhận | [18](18-can-bus.md) |
| **APB1** | Advanced Peripheral Bus 1 | bus ngoại vi 1 của STM32 | [18](18-can-bus.md) |
| **ARPE** | Auto-Reload Preload Enable | bit cho phép đệm ARR | [14](14-vi-dieu-khien-rtos.md) |
| **ARR** | Auto-Reload Register | thanh ghi nạp lại tự động | [14](14-vi-dieu-khien-rtos.md) |
| **BASEPRI** | Base Priority register | thanh ghi ngưỡng ưu tiên ngắt | [14](14-vi-dieu-khien-rtos.md) |
| **BLDC** | Brushless DC | động cơ DC không chổi than | [14](14-vi-dieu-khien-rtos.md) |
| **BSP** | Board Support Package | phần firmware phụ thuộc bảng mạch: bảng chân, clock, trạng thái an toàn | [14](14-vi-dieu-khien-rtos.md) |
| **CCR** | Capture/Compare Register | thanh ghi bắt/so sánh của timer | [14](14-vi-dieu-khien-rtos.md) |
| **CNT** | Counter register | thanh ghi đếm của timer | [14](14-vi-dieu-khien-rtos.md) |
| **CPHA** | Clock Phase | pha xung nhịp SPI | [14](14-vi-dieu-khien-rtos.md) |
| **CPOL** | Clock Polarity | cực tính xung nhịp SPI | [14](14-vi-dieu-khien-rtos.md) |
| **CPU** | Central Processing Unit | bộ xử lý trung tâm | [11](11-toan-roi-rac-thuat-toan.md), [14](14-vi-dieu-khien-rtos.md), [19](19-canopen.md) |
| **CS** | Chip Select | chọn chip | [14](14-vi-dieu-khien-rtos.md) |
| **DMA** | Direct Memory Access | truy cập bộ nhớ trực tiếp | [14](14-vi-dieu-khien-rtos.md) |
| **EDF** | Earliest Deadline First | lập lịch hạn chót sớm nhất trước | [11](11-toan-roi-rac-thuat-toan.md), [14](14-vi-dieu-khien-rtos.md) |
| **FIFO** | First In, First Out | vào trước ra trước | [18](18-can-bus.md) |
| **FPU** | Floating-Point Unit | đơn vị số thực dấu phẩy động | [14](14-vi-dieu-khien-rtos.md) |
| **HAL** | Hardware Abstraction Layer | lớp trừu tượng phần cứng (thư viện của hãng cho chip) | [14](14-vi-dieu-khien-rtos.md) |
| **HSI** | High-Speed Internal oscillator | dao động nội tốc độ cao | [14](14-vi-dieu-khien-rtos.md), [18](18-can-bus.md) |
| **ISR** | Interrupt Service Routine | chương trình phục vụ ngắt | [11](11-toan-roi-rac-thuat-toan.md), [14](14-vi-dieu-khien-rtos.md), [19](19-canopen.md) |
| **IWDG** | Independent Watchdog | watchdog độc lập | [14](14-vi-dieu-khien-rtos.md) |
| **I²C** | Inter-Integrated Circuit | bus hai dây giữa các IC | [14](14-vi-dieu-khien-rtos.md), [18](18-can-bus.md) |
| **LDREX/STREX** | Load-Exclusive / Store-Exclusive | cặp lệnh truy cập độc quyền | [14](14-vi-dieu-khien-rtos.md) |
| **LL** | Low-Layer | thư viện truy cập thanh ghi mức thấp của ST | [14](14-vi-dieu-khien-rtos.md) |
| **LSI** | Low-Speed Internal oscillator | dao động nội tốc độ thấp | [14](14-vi-dieu-khien-rtos.md) |
| **MCU** | Microcontroller Unit | vi điều khiển | [18](18-can-bus.md), [19](19-canopen.md) |
| **MISO** | Master In, Slave Out | dữ liệu từ slave sang master (SPI) | [14](14-vi-dieu-khien-rtos.md) |
| **MOSI** | Master Out, Slave In | dữ liệu từ master sang slave (SPI) | [14](14-vi-dieu-khien-rtos.md) |
| **MSP** | Main Stack Pointer | con trỏ ngăn xếp chính | [14](14-vi-dieu-khien-rtos.md) |
| **NVIC** | Nested Vectored Interrupt Controller | bộ điều khiển ngắt lồng nhau | [14](14-vi-dieu-khien-rtos.md) |
| **PPR** | Pulses Per Revolution | số xung mỗi vòng quay | [14](14-vi-dieu-khien-rtos.md) |
| **PRIMASK** | Priority Mask register | thanh ghi che ngắt | [14](14-vi-dieu-khien-rtos.md) |
| **PSC** | Prescaler register | thanh ghi chia trước | [14](14-vi-dieu-khien-rtos.md) |
| **PSP** | Process Stack Pointer | con trỏ ngăn xếp tiến trình | [14](14-vi-dieu-khien-rtos.md) |
| **PWM** | Pulse-Width Modulation | điều chế độ rộng xung | [14](14-vi-dieu-khien-rtos.md) |
| **RAM** | Random-Access Memory | bộ nhớ truy cập ngẫu nhiên | [13](13-llm-va-rag.md), [14](14-vi-dieu-khien-rtos.md), [18](18-can-bus.md), [19](19-canopen.md) |
| **RM** | Rate Monotonic | lập lịch tần suất đơn điệu | [14](14-vi-dieu-khien-rtos.md) |
| **RS-485** | Recommended Standard 485 | chuẩn truyền vi sai đa điểm | [14](14-vi-dieu-khien-rtos.md) |
| **RTOS** | Real-Time Operating System | hệ điều hành thời gian thực | [14](14-vi-dieu-khien-rtos.md) |
| **RX** | Receive | nhận | [14](14-vi-dieu-khien-rtos.md), [18](18-can-bus.md) |
| **SCK** | Serial Clock | xung nhịp SPI | [14](14-vi-dieu-khien-rtos.md) |
| **SCL** | Serial Clock Line | đường xung nhịp I²C | [14](14-vi-dieu-khien-rtos.md) |
| **SDA** | Serial Data | đường dữ liệu I²C | [14](14-vi-dieu-khien-rtos.md) |
| **SPI** | Serial Peripheral Interface | giao tiếp ngoại vi nối tiếp | [14](14-vi-dieu-khien-rtos.md), [18](18-can-bus.md) |
| **ST** | STMicroelectronics | hãng sản xuất dòng STM32 | [14](14-vi-dieu-khien-rtos.md) |
| **TI** | Texas Instruments | hãng sản xuất linh kiện | [18](18-can-bus.md) |
| **TX** | Transmit | phát | [14](14-vi-dieu-khien-rtos.md), [18](18-can-bus.md) |
| **TX/RX** | Transmit / Receive | phát / nhận | [18](18-can-bus.md) |
| **UART** | Universal Asynchronous Receiver-Transmitter | truyền nhận nối tiếp không đồng bộ | [14](14-vi-dieu-khien-rtos.md), [18](18-can-bus.md) |

## 14. Robot: bản đồ, định vị, lập kế hoạch

| Viết tắt | Tên tiếng Anh | Nghĩa | Cheatsheet |
|---|---|---|---|
| **ATE** | Absolute Trajectory Error | sai số quỹ đạo tuyệt đối | [16](16-ban-do-va-lap-ke-hoach-robot.md) |
| **CSM** | Correlative Scan Matching | so khớp quét tương quan | [16](16-ban-do-va-lap-ke-hoach-robot.md) |
| **DWA** | Dynamic Window Approach | phương pháp cửa sổ động | [16](16-ban-do-va-lap-ke-hoach-robot.md) |
| **GICP** | Generalized Iterative Closest Point | ICP tổng quát hóa | [16](16-ban-do-va-lap-ke-hoach-robot.md) |
| **ICP** | Iterative Closest Point | điểm gần nhất lặp | [08](08-hinh-hoc-3d.md), [16](16-ban-do-va-lap-ke-hoach-robot.md) |
| **LIO** | LiDAR-Inertial Odometry | đo quãng đường bằng LiDAR và quán tính | [16](16-ban-do-va-lap-ke-hoach-robot.md) |
| **MPPI** | Model Predictive Path Integral | tích phân đường dự báo theo mô hình | [16](16-ban-do-va-lap-ke-hoach-robot.md) |
| **NDT** | Normal Distributions Transform | biến đổi phân phối chuẩn | [08](08-hinh-hoc-3d.md), [16](16-ban-do-va-lap-ke-hoach-robot.md) |
| **PRM** | Probabilistic Roadmap | lộ trình xác suất | [16](16-ban-do-va-lap-ke-hoach-robot.md) |
| **REP-103** | ROS Enhancement Proposal 103 | quy ước đơn vị và hệ tọa độ của ROS | [08](08-hinh-hoc-3d.md), [16](16-ban-do-va-lap-ke-hoach-robot.md) |
| **ROS** | Robot Operating System | hệ điều hành robot | [08](08-hinh-hoc-3d.md), [15](15-giao-thuc-mang.md) |
| **RPE** | Relative Pose Error | sai số tư thế tương đối | [16](16-ban-do-va-lap-ke-hoach-robot.md) |
| **RRT** | Rapidly-exploring Random Tree | cây ngẫu nhiên khám phá nhanh | [16](16-ban-do-va-lap-ke-hoach-robot.md) |
| **TF** | Transform | thư viện quản lý hệ tọa độ của ROS | [08](08-hinh-hoc-3d.md), [16](16-ban-do-va-lap-ke-hoach-robot.md) |
| **TSDF/ESDF** | Truncated / Euclidean Signed Distance Field | trường khoảng cách có dấu cắt cụt / Euclid | [16](16-ban-do-va-lap-ke-hoach-robot.md) |

## 15. Xử lý ảnh

| Viết tắt | Tên tiếng Anh | Nghĩa | Cheatsheet |
|---|---|---|---|
| **AKAZE** | Accelerated-KAZE | đặc trưng KAZE tăng tốc | [17](17-xu-ly-anh.md) |
| **BGR** | Blue-Green-Red | lam–lục–đỏ (thứ tự của OpenCV) | [17](17-xu-ly-anh.md) |
| **BGR/RGB** | Blue-Green-Red / Red-Green-Blue | thứ tự kênh màu | [10](10-hoc-may.md) |
| **BRIEF** | Binary Robust Independent Elementary Features | bộ mô tả nhị phân | [17](17-xu-ly-anh.md) |
| **CLAHE** | Contrast Limited Adaptive Histogram Equalization | cân bằng histogram thích nghi giới hạn tương phản | [17](17-xu-ly-anh.md) |
| **DoG** | Difference of Gaussians | hiệu hai Gauss | [17](17-xu-ly-anh.md) |
| **FAST** | Features from Accelerated Segment Test | bộ phát hiện góc nhanh | [17](17-xu-ly-anh.md) |
| **HDTV** | High-Definition Television | truyền hình độ nét cao | [17](17-xu-ly-anh.md) |
| **HSV** | Hue–Saturation–Value | sắc độ–độ bão hòa–giá trị | [17](17-xu-ly-anh.md) |
| **JPEG** | Joint Photographic Experts Group | định dạng ảnh nén JPEG | [17](17-xu-ly-anh.md) |
| **LoG** | Laplacian of Gaussian | Laplace của Gauss | [17](17-xu-ly-anh.md) |
| **OpenCV** | Open Source Computer Vision Library | thư viện thị giác máy tính mã nguồn mở | [17](17-xu-ly-anh.md) |
| **ORB** | Oriented FAST and Rotated BRIEF | đặc trưng nhị phân có hướng | [17](17-xu-ly-anh.md) |
| **PIL** | Python Imaging Library | thư viện ảnh của Python | [17](17-xu-ly-anh.md) |
| **PSNR** | Peak Signal-to-Noise Ratio | tỉ số tín hiệu cực đại trên nhiễu | [17](17-xu-ly-anh.md) |
| **RGB** | Red-Green-Blue | đỏ–lục–lam | [17](17-xu-ly-anh.md) |
| **SIFT** | Scale-Invariant Feature Transform | đặc trưng bất biến tỉ lệ | [17](17-xu-ly-anh.md) |
| **SSIM** | Structural Similarity Index Measure | chỉ số tương đồng cấu trúc | [17](17-xu-ly-anh.md) |

## 16. CAN bus

| Viết tắt | Tên tiếng Anh | Nghĩa | Cheatsheet |
|---|---|---|---|
| **ABOM** | Automatic Bus-Off Management | tự quản lý phục hồi bus-off | [18](18-can-bus.md) |
| **AUTOSAR** | AUTomotive Open System ARchitecture | kiến trúc phần mềm mở cho ô tô | [18](18-can-bus.md) |
| **BAM/CMDT** | Broadcast Announce Message / Connection Mode Data Transfer | hai giao thức truyền tải của J1939 | [18](18-can-bus.md) |
| **BRP** | Baud Rate Prescaler | bộ chia tốc độ baud | [18](18-can-bus.md) |
| **BRS** | Bit Rate Switch | bit chuyển tốc độ bit | [18](18-can-bus.md) |
| **BS** | Block Size | số khung kế tiếp mỗi khối (ISO-TP) | [18](18-can-bus.md) |
| **BS1** | Bit Segment 1 | đoạn bit 1 (trước điểm lấy mẫu) | [18](18-can-bus.md) |
| **BS2** | Bit Segment 2 | đoạn bit 2 (sau điểm lấy mẫu) | [18](18-can-bus.md) |
| **bxCAN** | basic extended CAN | ngoại vi CAN cổ điển của STM32 | [18](18-can-bus.md) |
| **CAN** | Controller Area Network | mạng vùng điều khiển | [14](14-vi-dieu-khien-rtos.md), [18](18-can-bus.md), [19](19-canopen.md) |
| **CAN FD** | CAN with Flexible Data-rate | CAN có tốc độ dữ liệu linh hoạt | [14](14-vi-dieu-khien-rtos.md), [18](18-can-bus.md), [19](19-canopen.md) |
| **CAN XL** | CAN XL (name of the standard, extended payload) | CAN tải lớn (tới 2048 byte) | [18](18-can-bus.md) |
| **CCCR** | CC Control Register | thanh ghi điều khiển lõi FDCAN | [18](18-can-bus.md) |
| **CF** | Consecutive Frame | khung kế tiếp (ISO-TP) | [18](18-can-bus.md) |
| **DAR** | Disable Automatic Retransmission | tắt tự phát lại | [18](18-can-bus.md) |
| **DBC** | CAN Database | tệp cơ sở dữ liệu CAN | [18](18-can-bus.md) |
| **DCU** | Distributed Control Unit | bộ điều khiển phân tán | [18](18-can-bus.md) |
| **DID** | Data Identifier | mã dữ liệu chẩn đoán | [18](18-can-bus.md), [19](19-canopen.md) |
| **DLC** | Data Length Code | mã độ dài dữ liệu | [18](18-can-bus.md) |
| **DP** | Data Page | trang dữ liệu (J1939) | [18](18-can-bus.md) |
| **E2E** | End-to-End | bảo vệ đầu cuối của AUTOSAR | [18](18-can-bus.md) |
| **ECU** | Electronic Control Unit | bộ điều khiển điện tử | [18](18-can-bus.md) |
| **EDL** | Extended Data Length | bit độ dài dữ liệu mở rộng | [18](18-can-bus.md) |
| **EDP** | Extended Data Page | trang dữ liệu mở rộng (J1939) | [18](18-can-bus.md) |
| **EEC1** | Electronic Engine Controller 1 | thông điệp điều khiển động cơ 1 (J1939) | [18](18-can-bus.md) |
| **EOF** | End of Frame | kết thúc khung | [18](18-can-bus.md) |
| **ESI** | Error State Indicator | bit báo trạng thái lỗi | [18](18-can-bus.md) |
| **FDCAN** | Flexible Data-rate CAN | ngoại vi CAN FD của STM32 | [18](18-can-bus.md) |
| **FDF** | FD Format | bit báo khung FD | [18](18-can-bus.md) |
| **FF** | First Frame | khung đầu (ISO-TP) | [18](18-can-bus.md) |
| **IDE** | Identifier Extension | bit mở rộng ID | [18](18-can-bus.md) |
| **IFS** | Inter-Frame Space | khoảng cách giữa các khung | [18](18-can-bus.md) |
| **ISO-TP** | ISO Transport Protocol | giao thức vận chuyển trên CAN | [18](18-can-bus.md), [19](19-canopen.md) |
| **NBT** | Nominal Bit Time | thời gian bit danh định | [18](18-can-bus.md) |
| **NRC** | Negative Response Code | mã phản hồi âm | [18](18-can-bus.md) |
| **OBD-II** | On-Board Diagnostics, 2nd generation | chẩn đoán trên xe thế hệ 2 | [18](18-can-bus.md) |
| **PCI** | Protocol Control Information | thông tin điều khiển giao thức (ISO-TP) | [18](18-can-bus.md) |
| **PF** | PDU Format | định dạng PDU (J1939) | [18](18-can-bus.md) |
| **PGN** | Parameter Group Number | số nhóm tham số (J1939) | [18](18-can-bus.md), [19](19-canopen.md) |
| **PS** | PDU Specific | trường riêng của PDU (J1939) | [18](18-can-bus.md) |
| **PS1** | Phase Segment 1 | đoạn pha 1 | [18](18-can-bus.md) |
| **PS2** | Phase Segment 2 | đoạn pha 2 | [18](18-can-bus.md) |
| **REC** | Receive Error Counter | bộ đếm lỗi nhận | [18](18-can-bus.md) |
| **RRS** | Remote Request Substitution | bit thay thế RTR trong khung FD | [18](18-can-bus.md) |
| **RTR** | Remote Transmission Request | bit yêu cầu truyền từ xa | [18](18-can-bus.md), [19](19-canopen.md) |
| **SAE** | Society of Automotive Engineers | hiệp hội kỹ sư ô tô | [18](18-can-bus.md) |
| **SecOC** | Secure Onboard Communication | truyền thông an toàn trên xe | [18](18-can-bus.md) |
| **SIC** | Signal Improvement Capability | khả năng cải thiện tín hiệu (transceiver) | [18](18-can-bus.md) |
| **SID** | Service Identifier | mã dịch vụ UDS | [18](18-can-bus.md) |
| **SJW** | Synchronization Jump Width | độ rộng bước nhảy đồng bộ | [18](18-can-bus.md) |
| **SOF** | Start of Frame | bit bắt đầu khung | [18](18-can-bus.md) |
| **SRR** | Substitute Remote Request | bit thay thế yêu cầu từ xa | [18](18-can-bus.md) |
| **STmin** | Separation Time minimum | khoảng cách thời gian tối thiểu giữa các CF | [18](18-can-bus.md) |
| **TDC** | Transmitter Delay Compensation | bù trễ bộ phát | [18](18-can-bus.md) |
| **TDCO** | Transmitter Delay Compensation Offset | độ lệch bù trễ bộ phát | [18](18-can-bus.md) |
| **TEC** | Transmit Error Counter | bộ đếm lỗi phát | [18](18-can-bus.md) |
| **TEC/REC** | Transmit / Receive Error Counter | bộ đếm lỗi phát / nhận | [18](18-can-bus.md) |
| **TXFP** | Transmit FIFO Priority | chọn thứ tự phát theo thứ tự yêu cầu của bxCAN | [18](18-can-bus.md) |
| **UDS** | Unified Diagnostic Services | dịch vụ chẩn đoán thống nhất | [18](18-can-bus.md), [19](19-canopen.md) |
| **VIO** | I/O supply voltage pin | chân điện áp mức logic của transceiver | [18](18-can-bus.md) |

## 17. CANopen

| Viết tắt | Tên tiếng Anh | Nghĩa | Cheatsheet |
|---|---|---|---|
| **CiA** | CAN in Automation | hiệp hội CAN trong tự động hóa | [18](18-can-bus.md), [19](19-canopen.md) |
| **COB-ID** | Communication Object Identifier | mã định danh đối tượng truyền thông | [18](18-can-bus.md), [19](19-canopen.md) |
| **CSP** | Cyclic Synchronous Position | chế độ vị trí đồng bộ chu kỳ (CiA 402) | [19](19-canopen.md) |
| **CST** | Cyclic Synchronous Torque | chế độ mô-men đồng bộ chu kỳ (CiA 402) | [19](19-canopen.md) |
| **CSV** | Cyclic Synchronous Velocity | chế độ vận tốc đồng bộ chu kỳ (CiA 402) | [19](19-canopen.md) |
| **DCF** | Device Configuration File | tệp cấu hình thiết bị | [19](19-canopen.md) |
| **DIP** | Dual In-line Package | công tắc gạt DIP | [19](19-canopen.md) |
| **EDS** | Electronic Data Sheet | bảng dữ liệu điện tử mô tả thiết bị | [19](19-canopen.md) |
| **EMCY** | Emergency | bản tin khẩn cấp (báo lỗi) | [18](18-can-bus.md), [19](19-canopen.md) |
| **LSS** | Layer Setting Services | dịch vụ cài đặt lớp (gán node-ID, bit rate) | [19](19-canopen.md) |
| **NMT** | Network Management | quản lý mạng | [18](18-can-bus.md), [19](19-canopen.md) |
| **OD** | Object Dictionary | từ điển đối tượng | [19](19-canopen.md) |
| **PDO** | Process Data Object | đối tượng dữ liệu tiến trình | [18](18-can-bus.md), [19](19-canopen.md) |
| **RO** | Read-Only | chỉ đọc | [19](19-canopen.md) |
| **RPDO** | Receive Process Data Object | PDO nhận | [18](18-can-bus.md), [19](19-canopen.md) |
| **RPDO1** | Receive Process Data Object 1 | PDO nhận số 1 | [18](18-can-bus.md), [19](19-canopen.md) |
| **RPDO2** | Receive Process Data Object 2 | PDO nhận số 2 | [18](18-can-bus.md), [19](19-canopen.md) |
| **RPDO3** | Receive Process Data Object 3 | PDO nhận số 3 | [18](18-can-bus.md), [19](19-canopen.md) |
| **RPDO4** | Receive Process Data Object 4 | PDO nhận số 4 | [19](19-canopen.md) |
| **SDO** | Service Data Object | đối tượng dữ liệu dịch vụ | [18](18-can-bus.md), [19](19-canopen.md) |
| **SYNC** | Synchronization object | đối tượng đồng bộ | [18](18-can-bus.md), [19](19-canopen.md) |
| **TPDO** | Transmit Process Data Object | PDO phát | [18](18-can-bus.md), [19](19-canopen.md) |
| **TPDO1** | Transmit Process Data Object 1 | PDO phát số 1 | [18](18-can-bus.md), [19](19-canopen.md) |
| **TPDO2** | Transmit Process Data Object 2 | PDO phát số 2 | [18](18-can-bus.md), [19](19-canopen.md) |
| **TPDO3** | Transmit Process Data Object 3 | PDO phát số 3 | [18](18-can-bus.md), [19](19-canopen.md) |
| **TPDO4** | Transmit Process Data Object 4 | PDO phát số 4 | [19](19-canopen.md) |
| **WO** | Write-Only | chỉ ghi | [19](19-canopen.md) |

## 18. Đơn vị và ký hiệu chung

| Viết tắt | Tên tiếng Anh | Nghĩa | Cheatsheet |
|---|---|---|---|
| **GB** | gigabyte | giga byte | [13](13-llm-va-rag.md) |
| **GiB** | gibibyte | gibi byte | [13](13-llm-va-rag.md), [15](15-giao-thuc-mang.md) |
| **ID** | Identifier | mã định danh | [03](03-xac-suat-thong-ke.md), [14](14-vi-dieu-khien-rtos.md), [15](15-giao-thuc-mang.md), [18](18-can-bus.md), [19](19-canopen.md) |
| **ISO** | International Organization for Standardization | Tổ chức Tiêu chuẩn hóa Quốc tế | [18](18-can-bus.md) |
| **KiB** | kibibyte | kibi byte (1024 byte) | [13](13-llm-va-rag.md), [19](19-canopen.md) |
| **MB** | megabyte | mêga byte | [12](12-thong-tin-truyen-thong-mang.md), [16](16-ban-do-va-lap-ke-hoach-robot.md), [17](17-xu-ly-anh.md) |
| **PC** | Personal Computer | máy tính cá nhân | [19](19-canopen.md) |
| **TB** | terabyte | tera byte | [13](13-llm-va-rag.md) |

## Tra theo bảng chữ cái

Mỗi mục ghi số lĩnh vực ở trên.

**A:** ABOM (16) · ACK (13) · ACK/NACK (13) · AD (12) · AdamW (9) · ADC (4) · AIMD (12) · AKAZE (15) · AMD (1) · ANOVA (2) · AP (9) · APB1 (13) · API (9) · AR(1) (2) · ARP (12) · ARPE (13) · ARR (13) · ARW (8) · AS (12) · ATE (14) · AUC (9) · AUTOSAR (16)  
**B:** BA (7) · BAM/CMDT (16) · BASEPRI (13) · BatchNorm (9) · BBR (12) · BDF (3) · BDP (11) · BE (12) · BER (11) · BFD (12) · BFGS (3) · BFS (10) · BGP (12) · BGR (15) · BGR/RGB (15) · BIBO (5) · BLDC (13) · BM25 (9) · BPE (9) · BRIEF (15) · BRP (16) · BRS (16) · BS (16) · BS1 (16) · BS2 (16) · BSP (13) · bxCAN (16)  
**C:** CAN (16) · CAN FD (16) · CAN XL (16) · CCCR (16) · CCR (13) · CDF (2) · CF (16) · ChArUco (7) · CiA (17) · CIoU (9) · CLAHE (15) · CMOS (4) · CMSIS-DSP (5) · CNN (9) · CNT (13) · COB-ID (17) · COCO (9) · COLAMD (1) · CPHA (13) · CPOL (13) · CPU (13) · CRC (10) · CRC-15 (10) · CRC-16 (10) · CRC-8 (10) · CRC32 (10) · CS (13) · CSM (14) · CSMA/CD (12) · CSP (17) · CSR/CSC (1) · CST (17) · CSV (17)  
**D:** DAR (16) · DBC (16) · DC (4) · DCF (17) · DCU (16) · DDS (12) · DETR (9) · DF (12) · DFS (10) · DFT (5) · DHCP (12) · DID (16) · DIoU (9) · DIP (17) · DLC (16) · DLT (7) · DMA (13) · DNS (12) · DoG (15) · DORA (12) · DP (16) · DSCP (12) · DTFT (5) · DWA (14)  
**E:** E2E (16) · eBGP (12) · ECE (9) · ECMP (12) · ECU (16) · EDF (13) · EDL (16) · EDP (16) · EDS (17) · EEC1 (16) · EF (12) · EGP (12) · EKF (8) · EMA (5) · EMCY (17) · EOF (16) · ESI (16) · ESKF (8)  
**F:** FAST (15) · FCS (12) · FDCAN (16) · FDF (16) · FEJ (8) · FF (16) · FFN (9) · FFT (5) · FIFO (13) · FIR (5) · FLOP (9) · FP16/BF16 (3) · FPN (9) · FPR (9) · FPU (13)  
**G:** GB (18) · GBW (4) · GD (3) · GELU (9) · GiB (18) · GICP (14) · GIoU (9) · GM (6) · GND (4) · GPU (9) · GRE (12) · GroupNorm (9)  
**H:** HAL (13) · HDTV (15) · HMAC (10) · HNSW (9) · HOTA (9) · HSI (13) · HSV (15) · HTTP/3 (12) · HTTPS (12)  
**I:** iBGP (12) · ICMP (12) · ICP (14) · ID (18) · IDE (16) · IDF1 (9) · IEEE (3) · IEKF (8) · IFG (12) · IFS (16) · IGP (12) · IIR (5) · IMU (7) · InfoNCE (9) · IoT (11) · IoU (9) · IP (11) · IR (7) · IS-IS (12) · ISO (18) · ISO-TP (16) · ISR (13) · ITU-T (11) · IVF (9) · IW (12) · IWDG (13) · I²C (13)  
**J:** JPEG (15)  
**K:** KCL (4) · KiB (18) · KKT (1) · KL (9) · KV (9) · KVL (4)  
**L:** LACP (12) · LAN (11) · LayerNorm (9) · LDREX/STREX (13) · LiDAR (7) · LIO (14) · LL (13) · LLM (9) · LM (3) · LoG (15) · LoRA (9) · LQR (6) · LR (9) · LSA (12) · LSB (3) · LSI (13) · LSS (17) · LTI (5) · LU (1)  
**M:** MAC (9) · MAC (10) · MAC (12) · MAE (9) · MAP (2) · mAP (9) · MB (18) · MCC (9) · MCMC (2) · MCU (13) · MED (12) · mIoU (9) · MISO (13) · MLE (2) · MLP (9) · MOSFET (4) · MOSI (13) · MOTA (9) · MPC (6) · MPPI (14) · MQTT (12) · MRR (9) · MSB (3) · MSL (12) · MSP (13) · MSS (11) · MTU (11)  
**N:** NaN (3) · NBT (16) · NDT (14) · NEES (8) · NF (11) · NIS (8) · NLL (9) · NMS (9) · NMT (17) · NRC (16) · NTP (12) · NumPy (3) · NVIC (13)  
**O:** OAEP (10) · OBD-II (16) · OD (17) · ONNX (9) · OPC UA (12) · OpenCV (15) · ORB (15) · OSPF (12)  
**P:** PC (18) · PCA (1) · PCI (16) · PCP (12) · PDF (2) · PDO (17) · PF (16) · PGN (16) · PI (6) · PID (6) · PIL (15) · PM (6) · PMTUD (12) · PnP (7) · PPL (9) · PPR (13) · PQ (9) · PR (9) · PRIMASK (13) · PRM (14) · PS (16) · PS1 (16) · PS2 (16) · PSC (13) · PSNR (15) · PSP (13) · PTP (12) · PTQ (9) · PWM (13)  
**Q:** Q15 (3) · Q30 (3) · Q31 (3) · QAT (9) · QoS (11) · QR (1) · QUIC (12)  
**R:** RAG (9) · RAM (13) · RANSAC (3) · RC (4) · REC (16) · ReLU (9) · REP-103 (14) · ResNet (9) · RFC (11) · RGB (15) · RIP (12) · RK2 (3) · RK4 (3) · RM (13) · RMS (2) · RMSE (2) · RNN (9) · RO (17) · ROC (9) · RoPE (9) · ROS (14) · RPDO (17) · RPDO1 (17) · RPDO2 (17) · RPDO3 (17) · RPDO4 (17) · RPE (14) · RPY (7) · RRF (9) · RRS (16) · RRT (14) · RS-485 (13) · RSA (10) · RSTP (12) · RT-DETR (9) · RTO (12) · RTOS (13) · RTP (12) · RTPS (12) · RTR (16) · RTT (11) · RX (13)  
**S:** SAE (16) · SciPy (3) · SCK (13) · SCL (13) · SDA (13) · SDO (17) · SE(2) (7) · SE(3) (7) · SecOC (16) · SFD (12) · SGD (9) · SIC (16) · SID (16) · SIFT (15) · SiLU (9) · SIMC (6) · SJW (16) · SLAM (8) · SNMP (12) · SNR (2) · SO(3) (7) · SOF (16) · SORT (9) · SPD (1) · SPI (13) · SR (4) · SRR (16) · SSH (12) · SSIM (15) · ST (13) · STmin (16) · STP (12) · SVD (1) · SYNC (17)  
**T:** TB (18) · TCP (12) · TDC (16) · TDCO (16) · TEC (16) · TEC/REC (16) · TF (14) · TI (13) · TLS (12) · ToF (7) · TPDO (17) · TPDO1 (17) · TPDO2 (17) · TPDO3 (17) · TPDO4 (17) · TPOT (9) · TPR (9) · TSDF/ESDF (14) · TTFT (9) · TTL (11) · TX (13) · TX/RX (13) · TXFP (16)  
**U:** UART (13) · UDP (12) · UDS (16) · UKF (8) · ULA (11)  
**V:** VCC (4) · VID (12) · VIO (8) · VIO (16) · ViT (9) · VLAN (12) · VLSM (11) · VO (7) · VOC (9) · VRW (8) · VXLAN (12)  
**W:** WAN (11) · WO (17)  
**X:** XOR (10)  
**Y:** YOLO (9)  
**Z:** ZOH (6)  

## Cheatsheet

- [01](01-dai-so-tuyen-tinh.md): Đại số tuyến tính
- [02](02-giai-tich.md): Giải tích
- [03](03-xac-suat-thong-ke.md): Xác suất thống kê
- [04](04-toi-uu-phuong-phap-so.md): Tối ưu và phương pháp số
- [05](05-mach-dien-tin-hieu-tuong-tu.md): Mạch điện và xử lý tín hiệu tương tự
- [06](06-xu-ly-tin-hieu-so.md): Xử lý tín hiệu số
- [07](07-dieu-khien-tu-dong.md): Điều khiển tự động
- [08](08-hinh-hoc-3d.md): Hình học 3D, phép quay và camera
- [09](09-uoc-luong-trang-thai.md): Ước lượng trạng thái
- [10](10-hoc-may.md): Học máy và mạng nơ-ron
- [11](11-toan-roi-rac-thuat-toan.md): Toán rời rạc và thuật toán
- [12](12-thong-tin-truyen-thong-mang.md): Lý thuyết thông tin, truyền thông và tính toán mạng
- [13](13-llm-va-rag.md): Mô hình ngôn ngữ lớn và RAG
- [14](14-vi-dieu-khien-rtos.md): Vi điều khiển, ngoại vi và RTOS
- [15](15-giao-thuc-mang.md): Giao thức mạng: chuyển mạch, định tuyến, truyền tải
- [16](16-ban-do-va-lap-ke-hoach-robot.md): Bản đồ, scan matching và lập kế hoạch chuyển động
- [17](17-xu-ly-anh.md): Xử lý ảnh cổ điển
- [18](18-can-bus.md): CAN bus chuyên sâu: Classical CAN, CAN FD và các giao thức tầng trên
- [19](19-canopen.md): CANopen: lớp ứng dụng trên CAN cho hệ thống nhúng
