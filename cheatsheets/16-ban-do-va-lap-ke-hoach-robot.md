# 16. Bản đồ, scan matching và lập kế hoạch chuyển động

> **Dùng nhiều ở:** SLAM & Nav2 ([1.7](https://github.com/namlp198/slam-nav2-master-curriculum/blob/main/01-estimation-slam-math/lessons/1.7-scan-matching.md), [1.8](https://github.com/namlp198/slam-nav2-master-curriculum/blob/main/01-estimation-slam-math/lessons/1.8-bieu-dien-ban-do.md), [2.6](https://github.com/namlp198/slam-nav2-master-curriculum/blob/main/02-lidar-visual-lio/lessons/2.6-phuong-phap-danh-gia-cung-t3.md), [3.2](https://github.com/namlp198/slam-nav2-master-curriculum/blob/main/03-nav2/lessons/3.2-costmap.md), [3.3](https://github.com/namlp198/slam-nav2-master-curriculum/blob/main/03-nav2/lessons/3.3-lap-ke-hoach-toan-cuc.md), [3.4](https://github.com/namlp198/slam-nav2-master-curriculum/blob/main/03-nav2/lessons/3.4-dieu-khien-cuc-bo.md)), Computer Vision ([7.3](https://github.com/namlp198/computer-vision-master-curriculum/blob/main/07-3d-vision/lessons/7.3-point-cloud-processing.md), [9.3](https://github.com/namlp198/computer-vision-master-curriculum/blob/main/09-robotics-vision/lessons/9.3-navigation-perception.md)).
>
> **Đọc trước:** [08. Hình học 3D](08-hinh-hoc-3d.md), [09. Ước lượng trạng thái](09-uoc-luong-trang-thai.md), [11. Dijkstra và A*](11-toan-roi-rac-thuat-toan.md), [07. Điều khiển](07-dieu-khien-tu-dong.md).
>
> **Quy ước:** khung robot theo REP-103 (ROS Enhancement Proposal 103) (x tiến, y trái, z lên); khoảng cách tính bằng mét.

## 1. Lưới chiếm dụng

Mỗi ô lưu log-odds $l = \log\dfrac{p}{1 - p}$. Với giả định các ô độc lập, cập nhật Bayes trở thành phép cộng:

$$
l_t = l_{t-1} + l_{inv}(z_t) - l_0, \qquad p = \frac{1}{1 + e^{-l}}
$$

![Xác suất chiếm của một ô sau các lần trúng và trượt](images/rb-logodds.svg)

*Mô hình cảm biến nghịch: trúng l_occ = log(0,7/0,3) = +0,847; trượt l_free = log(0,4/0,6) = −0,405. Kẹp l trong một khoảng để bản đồ vẫn đổi được khi môi trường thay đổi.*

| Nội dung | Ghi nhớ |
|---|---|
| Tiên nghiệm $p_0 = 0{,}5$ | $l_0 = 0$; ô chưa quan sát khác với ô trống |
| Quét tia (Bresenham) | Các ô trên tia nhận $l_{free}$, ô cuối tia nhận $l_{occ}$; tia dài hơn tầm đo tối đa chỉ xóa, không đánh dấu |
| `nav_msgs/OccupancyGrid` | 0–100 là xác suất theo phần trăm, −1 là chưa biết |
| Bộ nhớ | 100 m × 100 m ở 5 cm: 2000 × 2000 = 4 triệu ô, 4 MB (megabyte) nếu 1 byte mỗi ô |
| Biểu diễn khác | OctoMap (3D, cây bát phân), bản đồ độ cao 2,5D, TSDF/ESDF (Truncated / Euclidean Signed Distance Field) (khoảng cách tới bề mặt) |

**Ví dụ số.** Ba lần trúng: l = 2,54, p = 0,927. Sau đó hai lần trượt: l = 1,73, p = 0,85. Ô cần nhiều quan sát trái ngược mới đổi trạng thái: lọc được nhiễu nhưng phản ứng chậm với vật di động.

## 2. Scan matching

**Căn chỉnh khi đã biết cặp tương ứng (Kabsch).** Tìm $R, t$ sao cho $q_i \approx R p_i + t$:

$$
H = \sum_i (p_i - \bar p)(q_i - \bar q)^T = U\Sigma V^T, \quad R = V\,\mathrm{diag}(1, 1, \det(VU^T))\,U^T, \quad t = \bar q - R\bar p
$$

Trong 2D: $\theta = \mathrm{atan2}(H_{12} - H_{21},\ H_{11} + H_{22})$. Thêm hệ số tỉ lệ (Umeyama) khi cần Sim(3).

| Phương pháp | Hàm chi phí hoặc ý tưởng | Đặc điểm |
|---|---|---|
| ICP (Iterative Closest Point) điểm–điểm | $\sum \lVert R p_i + t - q_i\rVert^2$, $q_i$ là điểm gần nhất | Đơn giản; hội tụ chậm, cần khởi tạo tốt |
| ICP điểm–mặt | $\sum \left(n_i^T(R p_i + t - q_i)\right)^2$ | Hội tụ nhanh hơn nhiều trên bề mặt phẳng; cần pháp tuyến |
| GICP (Generalized Iterative Closest Point) | Mỗi điểm có hiệp phương sai cục bộ | Gộp hai cách trên; bền hơn |
| NDT (Normal Distributions Transform) | Mỗi ô lưới là một phân phối Gauss | Hàm chi phí trơn, không cần tìm điểm gần nhất |
| Correlative CSM (Correlative Scan Matching) | Vét cạn một cửa sổ $(x, y, \theta)$ trên lưới xác suất, đa phân giải | Bền với khởi tạo kém; dùng trong slam_toolbox, Cartographer |

- **Tìm điểm gần nhất:** KD-tree dựng mất $O(n\log n)$, mỗi truy vấn khoảng $O(\log n)$. Hạ mẫu bằng voxel grid trước.
- **Loại cặp xấu:** bỏ cặp xa hơn một ngưỡng, hoặc dùng hàm mất mát bền (Huber, Cauchy) như ở cheatsheet 04.
- **Hiệp phương sai của kết quả:** $\approx \sigma^2 (J^T J)^{-1}$; dùng làm nhiễu cho cạnh trong pose graph.
- **Suy biến:** hành lang thẳng, đường hầm, cánh đồng trống. Trị riêng nhỏ nhất của $J^T J$ gần 0 chỉ ra hướng không được ràng buộc; thuật toán vẫn báo hội tụ nhưng vị trí trôi theo hướng đó. Cách xử lý: gộp odometry/IMU (Inertial Measurement Unit), chỉ cập nhật theo các hướng đủ ràng buộc.

## 3. Costmap

| Giá trị | Ý nghĩa |
|---|---|
| 0 | Trống |
| 1–252 | Chi phí giảm dần theo khoảng cách tới vật cản |
| 253 | Tâm robot ở đây chắc chắn chạm vật cản (trong bán kính nội tiếp) |
| 254 | Ô có vật cản |
| 255 | Chưa biết |

$$
\mathrm{cost}(d) = 252\, e^{-k(d - r_{ins})}, \qquad r_{ins} < d \le r_{infl}
$$

với $k$ là tham số `cost_scaling_factor`, $r_{ins}$ là bán kính nội tiếp của footprint, $r_{infl}$ là `inflation_radius`.

![Chi phí inflation theo khoảng cách tới vật cản](images/rb-inflation.svg)

- Chọn $r_{infl} \ge r_{ins} + \ln(252)/k \approx r_{ins} + 5{,}5/k$ để chi phí giảm êm về 0, không tạo "vách" ở biên.
- **Ví dụ số.** Cửa rộng 0,9 m, $r_{ins}$ = 0,3 m: tâm cửa cách mỗi cạnh 0,45 m. Với k = 3 chi phí ở giữa là 160 (planner có thể né sang lối khác); với k = 10 chỉ còn 56.
- Robot không tròn: dùng footprint đa giác; bán kính nội tiếp quyết định 253, bán kính ngoại tiếp quyết định khi nào phải kiểm tra va chạm đầy đủ.
- Lớp (layer): static (bản đồ), obstacle/voxel (cảm biến, có đánh dấu và xóa bằng quét tia), inflation. Costmap toàn cục cho planner, costmap cục bộ cuốn theo robot cho controller.

## 4. Lập kế hoạch toàn cục

| Thuật toán | Không gian | Tính chất | Dùng khi |
|---|---|---|---|
| Dijkstra, A* (NavFn, Smac 2D) | Lưới $(x, y)$ | Tối ưu trên lưới; bỏ qua hướng và động học | Robot vi sai, tròn |
| Hybrid-A* | $(x, y, \theta)$ liên tục, cung Dubins/Reeds–Shepp | Tôn trọng bán kính quay tối thiểu | Xe kiểu Ackermann, xe kéo |
| State lattice | Tập chuyển động nguyên thủy tính trước | Mọi mô hình động học | Robot có ràng buộc phức tạp |
| RRT (Rapidly-exploring Random Tree) / RRT* | Lấy mẫu ngẫu nhiên | Đầy đủ theo xác suất; RRT* tối ưu tiệm cận | Không gian nhiều chiều (tay máy) |
| PRM (Probabilistic Roadmap) | Đồ thị mẫu dựng trước | Truy vấn nhiều lần trên cùng bản đồ | Môi trường tĩnh |

**Độ dài dư của lưới.** So với đường thẳng Euclid, đường trên lưới 4 hướng dài hơn tới √2 (41%); lưới 8 hướng dài hơn tới 8,2% (ở góc 22,5°). Cần làm mượt (smoother) hoặc dùng planner any-angle nếu muốn đường ngắn thật.

## 5. Điều khiển cục bộ

**Robot vi sai:** $v = \dfrac{v_r + v_l}{2}$, $\omega = \dfrac{v_r - v_l}{b}$, với $b$ là khoảng cách hai bánh.

**Pure Pursuit.** Chọn điểm mục tiêu cách robot một khoảng lookahead $L$, có độ lệch ngang $y_L$ trong khung robot:

$$
\kappa = \frac{2 y_L}{L^2} = \frac{2\sin\alpha}{L}, \qquad \omega = v\kappa
$$

![Hình học của Pure Pursuit](images/rb-purepursuit.svg)

*Robot đi theo cung tròn tiếp xúc với hướng hiện tại và đi qua điểm mục tiêu. L nhỏ bám sát nhưng dễ dao động; L lớn êm nhưng cắt góc.*

**Ví dụ số.** L = 0,6 m, $y_L$ = 0,1 m: κ = 0,56 m⁻¹ (bán kính 1,8 m). Ở v = 0,5 m/s cần ω = 0,28 rad/s.

| Controller (Nav2) | Ý tưởng | Hợp với |
|---|---|---|
| DWB DWA (Dynamic Window Approach) | Lấy mẫu $(v, \omega)$ trong cửa sổ động $[v_c \pm a\Delta t]$, mô phỏng ngắn, chấm điểm bằng các critic | Robot vi sai, holonomic; dễ chỉnh từng tiêu chí |
| Regulated Pure Pursuit | Pure Pursuit + giảm tốc khi cong gắt hoặc gần vật cản; $L$ tỉ lệ với $v$ | Đường đã mượt, kho bãi, Ackermann |
| MPPI (Model Predictive Path Integral) | Lấy mẫu hàng nghìn chuỗi điều khiển, trọng số $w_k \propto e^{-(S_k - S_{min})/\lambda}$ | Chi phí phức tạp, cần né vật cản động |
| Rotation Shim | Quay tại chỗ về hướng đường trước khi giao cho controller khác | Robot vi sai xuất phát lệch hướng nhiều |

**Quãng đường dừng:** $d = v\,t_{phản\ ứng} + \dfrac{v^2}{2a}$. v = 1 m/s, 0,2 s, a = 0,5 m/s²: 1,2 m. Vùng an toàn và tầm nhìn của cảm biến phải lớn hơn con số này.

## 6. Đánh giá quỹ đạo

| Chỉ số | Định nghĩa | Đo gì |
|---|---|---|
| ATE (Absolute Trajectory Error) | RMSE (Root Mean Square Error) của sai số vị trí sau khi căn chỉnh toàn quỹ đạo: $\sqrt{\frac{1}{N}\sum \lVert \mathrm{trans}(Q_i^{-1} S P_i)\rVert^2}$ | Độ chính xác tổng thể; phụ thuộc cách căn chỉnh |
| RPE (Relative Pose Error) | Sai số chuyển động tương đối trên khoảng $\Delta$: $(Q_i^{-1}Q_{i+\Delta})^{-1}(P_i^{-1}P_{i+\Delta})$ | Độ trôi cục bộ, không phụ thuộc căn chỉnh |
| Trôi | Sai số tịnh tiến / quãng đường, theo % | So sánh odometry |

| Căn chỉnh | Bậc tự do | Dùng khi |
|---|---|---|
| SE(3) (Special Euclidean group in 3D) | 6 | LiDAR (Light Detection and Ranging), stereo, có tỉ lệ thật |
| 4-DoF (yaw + tịnh tiến) | 4 | VIO (Visual-Inertial Odometry), LIO (LiDAR-Inertial Odometry): trọng lực đã cố định roll và pitch |
| Sim(3) | 7 | Chỉ camera đơn, khi tỉ lệ không quan sát được |

Báo cáo nhiều lần chạy, ghi rõ cách ghép thời gian và căn chỉnh; công cụ thường dùng là `evo`.

## 7. Lỗi hay gặp

- **TF (Transform) hoặc dấu thời gian sai.** Bản đồ nhòe, scan matching thất bại; kiểm tra TF và đồng bộ đồng hồ trước khi chỉnh tham số.
- **Coi ô chưa biết là trống.** Planner lao vào vùng chưa quét.
- **Inflation quá lớn.** Cửa hẹp bị chặn; inflation quá nhỏ thì đường đi ôm sát tường.
- **Lookahead quá ngắn.** Robot dao động quanh đường; quá dài thì cắt góc và đâm vào cạnh.
- **Tin scan matching trong hành lang dài.** Kiểm tra trị riêng của $J^TJ$ và gộp odometry.
- **Căn chỉnh Sim(3) cho quỹ đạo LiDAR.** Giấu sai số tỉ lệ, làm ATE trông tốt hơn thật.
- **Vật trong suốt hoặc phản xạ (kính, inox).** LiDAR không thấy hoặc thấy sai; cần cảm biến khác hoặc vùng cấm (keepout).

## Nguồn

1. S. Thrun, W. Burgard, D. Fox, *Probabilistic Robotics*, MIT Press, 2005, chương 9 (lưới chiếm dụng). Mục 1.
2. P. J. Besl, N. D. McKay, "A Method for Registration of 3-D Shapes", *IEEE TPAMI*, 1992: <https://doi.org/10.1109/34.121791>; Y. Chen, G. Medioni, "Object Modelling by Registration of Multiple Range Images", *Image and Vision Computing*, 1992. ICP.
3. S. Umeyama, "Least-Squares Estimation of Transformation Parameters Between Two Point Patterns", *IEEE TPAMI*, 1991: <https://doi.org/10.1109/34.88573>.
4. A. Segal, D. Haehnel, S. Thrun, "Generalized-ICP", *RSS*, 2009; P. Biber, W. Straßer, "The Normal Distributions Transform", *IROS*, 2003; E. Olson, "Real-Time Correlative Scan Matching", *ICRA*, 2009.
5. J. Zhang, M. Kaess, S. Singh, "On Degeneracy of Optimization-based State Estimation Problems", *ICRA*, 2016: <https://doi.org/10.1109/ICRA.2016.7487211>.
6. S. M. LaValle, *Planning Algorithms*, Cambridge University Press, 2006: <https://lavalle.pl/planning/>; S. Karaman, E. Frazzoli, "Sampling-based Algorithms for Optimal Motion Planning", *IJRR*, 2011. RRT, RRT*, PRM.
7. D. Dolgov và cộng sự, "Path Planning for Autonomous Vehicles in Unknown Semi-structured Environments", *IJRR*, 2010. Hybrid-A*.
8. R. C. Coulter, *Implementation of the Pure Pursuit Path Tracking Algorithm*, CMU-RI-TR-92-01, 1992; S. Macenski và cộng sự, "Regulated Pure Pursuit for Robot Path Tracking", *Autonomous Robots*, 2023: <https://arxiv.org/abs/2305.20026>.
9. D. Fox, W. Burgard, S. Thrun, "The Dynamic Window Approach to Collision Avoidance", *IEEE RAM*, 1997; G. Williams và cộng sự, "Information Theoretic MPC for Model-Based Reinforcement Learning", *ICRA*, 2017. MPPI.
10. Nav2 documentation (costmap, planner, controller): <https://docs.nav2.org/>.
11. J. Sturm và cộng sự, "A Benchmark for the Evaluation of RGB-D SLAM Systems", *IROS*, 2012; M. Grupp, *evo*: <https://github.com/MichaelGrupp/evo>. ATE, RPE.
