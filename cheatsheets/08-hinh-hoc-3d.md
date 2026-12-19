# 08. Hình học 3D, phép quay và camera

> **Dùng nhiều ở:** SLAM & Nav2 ([0.2](https://github.com/namlp198/slam-nav2-master-curriculum/blob/main/00-foundations/lessons/0.2-hinh-hoc-3d-va-nhom-lie-gioi-thieu.md), [0.5](https://github.com/namlp198/slam-nav2-master-curriculum/blob/main/00-foundations/lessons/0.5-quy-uoc-frame.md), [1.3](https://github.com/namlp198/slam-nav2-master-curriculum/blob/main/01-estimation-slam-math/lessons/1.3-uoc-luong-tren-manifold.md)), Computer Vision ([1.4](https://github.com/namlp198/computer-vision-master-curriculum/blob/main/01-math/lessons/1.4-geometry.md), [1.5](https://github.com/namlp198/computer-vision-master-curriculum/blob/main/01-math/lessons/1.5-3d-rotation-va-pose.md), [3.4](https://github.com/namlp198/computer-vision-master-curriculum/blob/main/03-camera-imaging/lessons/3.4-camera-calibration.md), [7.1](https://github.com/namlp198/computer-vision-master-curriculum/blob/main/07-3d-vision/lessons/7.1-depth-sensing.md), [7.2](https://github.com/namlp198/computer-vision-master-curriculum/blob/main/07-3d-vision/lessons/7.2-stereo-vision.md), [7.6](https://github.com/namlp198/computer-vision-master-curriculum/blob/main/07-3d-vision/lessons/7.6-3d-reconstruction.md)), SLAM & Nav2 ([2.3](https://github.com/namlp198/slam-nav2-master-curriculum/blob/main/02-lidar-visual-lio/lessons/2.3-visual-slam.md)).
>
> **Quy ước:** $T_{AB}$ đổi tọa độ từ frame B sang A, giống hai giáo trình trên.

## 1. Biến đổi vật rắn

$$
T_{AB} = \begin{bmatrix} R_{AB} & t_{AB} \\ 0 & 1 \end{bmatrix}, \qquad p_A = R_{AB}p_B + t_{AB}
$$

![Biến đổi tọa độ giữa hai frame](images/ge-frames.svg)

| Phép toán | Công thức |
|---|---|
| Ghép | $T_{AC} = T_{AB}T_{BC}$ |
| Nghịch đảo | $R_{BA} = R_{AB}^T$, $t_{BA} = -R_{AB}^T t_{AB}$ |
| Pose tương đối | $T_{12} = T_{W1}^{-1}T_{W2}$ |
| Điểm / hướng | Điểm chịu $R$ và $t$; vector hướng chỉ chịu $R$ |
| SE(2) (Special Euclidean group in 2D) | $x_A = x_B\cos\theta - y_B\sin\theta + t_x$; $y_A = x_B\sin\theta + y_B\cos\theta + t_y$ |

Quay quanh trục $z$ một góc $\theta$, dương khi ngược chiều kim đồng hồ nhìn từ đầu mút trục z:

$$
R_z(\theta) = \begin{bmatrix} \cos\theta & -\sin\theta & 0 \\ \sin\theta & \cos\theta & 0 \\ 0 & 0 & 1 \end{bmatrix}
$$

## 2. Biểu diễn phép quay

| Biểu diễn | Số tham số | Ưu điểm | Nhược điểm |
|---|---|---|---|
| Ma trận $R$ | 9 | Ghép và áp dụng trực tiếp | Cần giữ $R^TR = I$, $\det R = 1$ |
| Euler / RPY (Roll–Pitch–Yaw) | 3 | Dễ đọc | Suy biến khi pitch = ±90°; nhiều quy ước |
| Trục–góc $\phi = \theta u$ | 3 | Tối thiểu, hợp để tối ưu | Không duy nhất tại $\theta = \pi$ |
| Quaternion đơn vị | 4 | Gọn, nội suy tốt | $q$ và $-q$ là một phép quay |

| Đổi biểu diễn | Công thức |
|---|---|
| Trục–góc → $R$ (Rodrigues) | $R = I + \sin\theta [u]_\times + (1-\cos\theta)[u]_\times^2$ |
| $R$ → góc | $\theta = \arccos\dfrac{\mathrm{tr}(R) - 1}{2}$ |
| Trục–góc → quaternion | $q_w = \cos\frac{\theta}{2}$, $q_v = u\sin\frac{\theta}{2}$ |
| RPY → $R$ REP-103 (ROS Enhancement Proposal 103) | $R = R_z(\psi)R_y(\theta)R_x(\phi)$ |
| Yaw từ quaternion | $\psi = \mathrm{atan2}(2(wz + xy), 1 - 2(y^2 + z^2))$ |

Ma trận phản đối xứng, với $[a]_\times b = a \times b$:

$$
[a]_\times = \begin{bmatrix} 0 & -a_3 & a_2 \\ a_3 & 0 & -a_1 \\ -a_2 & a_1 & 0 \end{bmatrix}
$$

**Quaternion (Hamilton).** Ghép phép quay: $q_{AC} = q_{AB} \otimes q_{BC}$. Nghịch đảo của quaternion đơn vị là liên hợp. Yaw 90° là (x, y, z, w) = (0; 0; 0,7071; 0,7071).

| Nơi dùng | Thứ tự |
|---|---|
| ROS (Robot Operating System) message, SciPy (Scientific Python) (mặc định), `coeffs()` của Eigen | x, y, z, w |
| Hàm tạo `Eigen::Quaterniond(w, x, y, z)`, Ceres | w, x, y, z |

## 3. Nhóm Lie SO(3), SE(3)

![Không gian tiếp tuyến và ánh xạ mũ](images/ge-manifold.svg)

| Khái niệm | SO(3) (Special Orthogonal group in 3D) |
|---|---|
| Exp | $\mathrm{Exp}(\phi) = I + \dfrac{\sin\theta}{\theta}[\phi]_\times + \dfrac{1-\cos\theta}{\theta^2}[\phi]_\times^2$, $\theta = \lVert\phi\rVert$ |
| Góc nhỏ | $\mathrm{Exp}(\phi) \approx I + [\phi]_\times$ |
| Cộng (nhiễu phải) | $R \boxplus \delta = R \cdot \mathrm{Exp}(\delta)$ |
| Trừ | $R_1 \boxminus R_2 = \mathrm{Log}(R_2^T R_1)$ |
| Adjoint | $R \cdot \mathrm{Exp}(\delta) = \mathrm{Exp}(R\delta) \cdot R$ |
| Động học (vận tốc góc trong thân) | $\dot{R} = R[\omega]_\times$ |

| Jacobian theo $\delta$ | Nhiễu phải | Nhiễu trái |
|---|---|---|
| $Rp$ | $-R[p]_\times$ | $-[Rp]_\times$ |
| $R^Tp$ | $[R^Tp]_\times$ | $R^T[p]_\times$ |

Không trộn nhiễu trái và phải trong cùng một hệ. Thứ tự (tịnh tiến, quay) hay (quay, tịnh tiến) cũng khác nhau giữa các thư viện; luôn kiểm tra tài liệu.

## 4. Camera lỗ kim

![Mô hình camera lỗ kim](images/ge-pinhole.svg)

$$
u = f_x\frac{X}{Z} + c_x, \qquad v = f_y\frac{Y}{Z} + c_y, \qquad K = \begin{bmatrix} f_x & 0 & c_x \\ 0 & f_y & c_y \\ 0 & 0 & 1 \end{bmatrix}
$$

| Nội dung | Công thức |
|---|---|
| Tiêu cự theo pixel | $f_x = f_{mm} / \text{kích thước pixel}_{mm}$ |
| Góc nhìn ngang | $\mathrm{HFOV} = 2\arctan\dfrac{W}{2f_x}$ |
| Chiếu ngược | $X = (u - c_x)Z/f_x$, $Y = (v - c_y)Z/f_y$ |
| Méo xuyên tâm, $r^2 = x^2 + y^2$ | $x_d = x(1 + k_1r^2 + k_2r^4 + k_3r^6)$ |
| Méo tiếp tuyến (cộng thêm) | $2p_1xy + p_2(r^2 + 2x^2)$ cho $x_d$ |
| Fisheye đẳng cự (Kannala–Brandt) | $\theta = \arctan(r)$, $\theta_d = \theta(1 + k_1\theta^2 + k_2\theta^4 + k_3\theta^6 + k_4\theta^8)$, ảnh cách tâm $f\theta_d$ |

Frame quang học: z hướng nhìn, x sang phải, y xuống. Thân robot theo REP-103: x tiến, y trái, z lên. Trong công thức méo, $x = X/Z$, $y = Y/Z$.

## 5. Hai góc nhìn

![Hình học epipolar](images/ge-epipolar.svg)

| Đối tượng | Quan hệ | Bậc tự do | Số cặp điểm tối thiểu |
|---|---|---|---|
| Homography $H$ (cảnh phẳng hoặc quay thuần) | $x' \sim Hx$ | 8 | 4 |
| Fundamental $F$ | $x'^T F x = 0$, hạng 2 | 7 | 7 (tuyến tính: 8) |
| Essential $E = [t]_\times R$ | $E = K'^T F K$ | 5 | 5 |
| PnP (Perspective-n-Point) | 3D–2D, biết $K$ | 6 | 3 (thêm 1 để chọn nghiệm) |
| Khớp hai đám mây điểm | 3D–3D | 6 | 3 không thẳng hàng |

Ở đây $x_2 = Rx_1 + t$. Một camera đơn chỉ khôi phục $t$ tới một hệ số tỉ lệ.

- **Phân rã E** cho 4 cặp $(R, t)$: $R \in \{UWV^T, UW^TV^T\}$, $t = \pm u_3$. Chọn cặp mà điểm tam giác hóa nằm **trước cả hai camera** (Z > 0), gọi là kiểm tra cheirality.
- **Homography của một mặt phẳng** $n^TX = d$ (trong frame camera 1): $H = K'\left(R - \dfrac{t\,n^T}{d}\right)K^{-1}$. Quay thuần ($t = 0$): $H = K'RK^{-1}$, không phụ thuộc cảnh.
- **Chọn mô hình:** cảnh gần phẳng hoặc chuyển động gần như chỉ quay thì F và E suy biến; ORB-SLAM chấm cả H và F rồi chọn mô hình tốt hơn.

**Khớp điểm 3D–3D (Kabsch/Umeyama).** Trừ trọng tâm, tính $M = \sum_i q_i p_i^T$ để tìm $q \approx Rp + t$, phân rã $M = U\Sigma V^T$, rồi $R = U \cdot \mathrm{diag}(1,1,\det(UV^T)) \cdot V^T$ và $t = \bar{q} - R\bar{p}$. ICP (Iterative Closest Point), NDT (Normal Distributions Transform) khi chưa biết cặp tương ứng: xem [16. Scan matching](16-ban-do-va-lap-ke-hoach-robot.md).

## 6. Độ sâu và tam giác hóa

**Tam giác hóa tuyến tính DLT (Direct Linear Transform).** Với ma trận chiếu $P = K[R \mid t]$ có các hàng $p_1^T, p_2^T, p_3^T$, mỗi quan sát $(u, v)$ cho hai phương trình tuyến tính theo $X$ (thuần nhất, 4 chiều):

$$
\begin{bmatrix} u\,p_3^T - p_1^T \\ v\,p_3^T - p_2^T \\ u'\,p_3'^T - p_1'^T \\ v'\,p_3'^T - p_2'^T \end{bmatrix} X = 0
$$

Nghiệm là cột cuối của $V$ trong SVD (Singular Value Decomposition) (như homography ở [cheatsheet 01](01-dai-so-tuyen-tinh.md)). Chuẩn hóa tọa độ điểm trước khi giải; tinh chỉnh tiếp bằng cực tiểu sai số chiếu lại.

![Góc thị sai quyết định độ chính xác của tam giác hóa](images/ge-triangulation.svg)

*Cùng sai số góc của hai tia: thị sai nhỏ cho vùng bất định dài theo chiều sâu. Nhiều hệ VO (Visual Odometry) bỏ điểm có thị sai dưới khoảng 1–2°.*

**Stereo đã nắn** (hai ảnh đã được biến đổi để đường epipolar nằm ngang, cùng hàng):

$$
Z = \frac{f B}{d}, \qquad \sigma_Z \approx \frac{Z^2}{f B}\sigma_d
$$

![Sai số độ sâu stereo theo khoảng cách và baseline](images/ge-stereo.svg)

| Nội dung | Công thức hoặc giá trị |
|---|---|
| Dải thị sai cần tìm | $d_{max} = fB/Z_{min}$: f = 700 px, B = 0,12 m, $Z_{min}$ = 0,5 m → 168 px |
| Sai số tương đối | $\sigma_Z/Z = Z\,\sigma_d/(fB)$: tăng tuyến tính theo khoảng cách |
| Chọn baseline | Gấp đôi B thì sai số giảm một nửa, nhưng vùng mù gần tăng và khó khớp hơn |
| Thị sai dưới pixel | Khớp tốt đạt khoảng 0,1–0,25 px; tạo vân theo bậc ở mặt phẳng nghiêng |
| Kiểm tra trái–phải | Bỏ pixel có thị sai hai chiều lệch quá 1 px (che khuất, vùng không có vân) |

**Ví dụ số.** f = 700 px, B = 0,12 m, Z = 5 m: thị sai 16,8 px, sai 1 px gây sai độ sâu khoảng 0,30 m. Ở 10 m sai số lớn gấp 4.

| Cảm biến độ sâu | Nguyên lý | Điểm yếu |
|---|---|---|
| Stereo thụ động | Khớp vân giữa hai ảnh | Bề mặt trơn, thiếu sáng |
| Stereo chủ động | Chiếu thêm mẫu chấm IR (Infrared) | Mẫu bị nắng mặt trời át |
| Ánh sáng cấu trúc | Một camera + mẫu chiếu đã biết | Tầm ngắn, nhiễu giữa nhiều thiết bị |
| ToF (Time of Flight) | Đo pha hoặc thời gian bay của ánh sáng | Đa đường, "điểm bay" ở mép vật, nhập nhằng pha |
| LiDAR (Light Detection and Ranging) | Thời gian bay của tia laser quét | Thưa theo chiều dọc; kính, bề mặt đen hấp thụ |

## 7. Hiệu chuẩn và bundle adjustment

**Sai số chiếu lại** của điểm $X_j$ trong camera $i$:

$$
e_{ij} = x_{ij} - \pi\left(K_i,\ T_{C_iW} X_j\right), \qquad \min_{\{T_i\}, \{X_j\}} \sum_{i,j} \rho\left(e_{ij}^T\Sigma_{ij}^{-1}e_{ij}\right)
$$

$\rho$ là hàm mất mát bền (Huber, Cauchy) để giảm ảnh hưởng của cặp khớp sai. Giải bằng Gauss–Newton hoặc LM (Levenberg–Marquardt) ([cheatsheet 04](04-toi-uu-phuong-phap-so.md)).

![Cấu trúc thưa của hệ phương trình chuẩn trong bundle adjustment](images/ge-ba-sparsity.svg)

| Nội dung | Ghi nhớ |
|---|---|
| Số biến | 6 mỗi camera (+ nội tham số nếu tự hiệu chuẩn), 3 mỗi điểm |
| Phần bù Schur | Khử khối điểm (chéo khối 3×3, nghịch đảo rẻ) → hệ thu gọn chỉ có biến camera |
| Ví dụ quy mô | 100 camera, 10000 điểm: 30600 biến, nhưng hệ thu gọn chỉ 600 × 600 |
| Gauge | Cố định 6 bậc tự do (thêm tỉ lệ = 7 với camera đơn) bằng prior hoặc giữ cố định pose đầu |
| Khởi tạo | BA (Bundle Adjustment) chỉ hội tụ cục bộ: cần pose và điểm ban đầu từ PnP, tam giác hóa |

**Hiệu chuẩn nội tham số (Zhang).** Bàn cờ hoặc ChArUco (Chessboard + ArUco markers) phẳng, 15–30 ảnh, nghiêng nhiều góc và phủ cả các góc ảnh. Sai số chiếu lại RMS (Root Mean Square) dưới khoảng 0,3–0,5 px là tốt, nhưng RMS thấp chưa đủ: nếu không có ảnh nào phủ mép, hệ số méo ở mép vẫn sai. Kiểm tra bằng cách nắn một ảnh mới có đường thẳng dài.

**Hiệu chuẩn ngoại tham số** (camera–IMU (Inertial Measurement Unit), camera–LiDAR) cũng là một bài toán bình phương tối thiểu; cần chuyển động kích thích đủ mọi trục quay và ước lượng cả độ lệch thời gian giữa các cảm biến.

## 8. Lỗi hay gặp

- **Không ghi rõ chiều của T.** Đặt tên `T_map_base`; hai chỉ số kề nhau phải khớp khi nhân.
- **Trộn thứ tự quaternion.** Thử với yaw 90° trước khi tích hợp.
- **Nội suy từng phần tử của R.** Dùng slerp, và đổi dấu một quaternion nếu tích vô hướng âm.
- **Quên frame quang học** khi nối camera vào TF (Transform).
- **Tính góc bằng `arccos` khi góc rất nhỏ.** Kẹp đối số vào [−1, 1] hoặc dùng `atan2`.
- **Nhân nhiều lần làm $R$ mất trực giao.** Chuẩn hóa quaternion, hoặc chiếu lại bằng SVD.
- **Tam giác hóa điểm có thị sai rất nhỏ.** Độ sâu gần như ngẫu nhiên; lọc theo góc thị sai, không theo số lần quan sát.
- **Dùng sai mô hình méo cho ống kính fisheye.** Mô hình đa thức thường không theo kịp ở mép ảnh có góc nhìn trên khoảng 120°.
- **Đổi độ phân giải hoặc crop ảnh mà giữ nguyên K.** Phải nhân $f_x, f_y, c_x, c_y$ theo tỉ lệ và trừ phần crop.

## Nguồn

1. J. Solà, J. Deray, D. Atchuthan, *A micro Lie theory for state estimation in robotics*, 2018: <https://arxiv.org/abs/1812.01537>. Mục 3.
2. J. Solà, *Quaternion kinematics for the error-state Kalman filter*, 2017: <https://arxiv.org/abs/1711.02508>. Mục 2, 3.
3. K. M. Lynch, F. C. Park, *Modern Robotics*, Cambridge University Press, 2017: <https://hades.mech.northwestern.edu/index.php/Modern_Robotics>. Mục 1, 2.
4. R. Hartley, A. Zisserman, *Multiple View Geometry in Computer Vision*, 2nd ed., Cambridge University Press, 2004: <https://www.robots.ox.ac.uk/~vgg/hzbook/>. Mục 4, 5.
5. OpenCV, *Camera Calibration and 3D Reconstruction*: <https://docs.opencv.org/4.x/d9/d0c/group__calib3d.html>. Mô hình méo.
6. ROS, *REP-103 Standard Units of Measure and Coordinate Conventions*: <https://www.ros.org/reps/rep-0103.html>.
7. S. Umeyama, "Least-squares estimation of transformation parameters between two point patterns", *IEEE TPAMI*, 1991: <https://doi.org/10.1109/34.88573>.
8. Z. Zhang, "A Flexible New Technique for Camera Calibration", *IEEE TPAMI*, 2000: <https://doi.org/10.1109/34.888718>.
9. J. Kannala, S. S. Brandt, "A Generic Camera Model and Calibration Method for Conventional, Wide-Angle, and Fish-Eye Lenses", *IEEE TPAMI*, 2006: <https://doi.org/10.1109/TPAMI.2006.153>.
10. B. Triggs và cộng sự, "Bundle Adjustment: A Modern Synthesis", *Vision Algorithms: Theory and Practice*, Springer, 2000: <https://doi.org/10.1007/3-540-44480-7_21>. Phần bù Schur, gauge.
11. D. Scharstein, R. Szeliski, "A Taxonomy and Evaluation of Dense Two-Frame Stereo Correspondence Algorithms", *IJCV*, 2002: <https://doi.org/10.1023/A:1014573219977>.
