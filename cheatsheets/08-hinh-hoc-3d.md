# 08. Hình học 3D, phép quay và camera

> **Dùng nhiều ở:** SLAM & Nav2 ([0.2](https://github.com/namlp198/slam-nav2-master-curriculum/blob/main/00-foundations/lessons/0.2-hinh-hoc-3d-va-nhom-lie-gioi-thieu.md), [0.5](https://github.com/namlp198/slam-nav2-master-curriculum/blob/main/00-foundations/lessons/0.5-quy-uoc-frame.md), [1.3](https://github.com/namlp198/slam-nav2-master-curriculum/blob/main/01-estimation-slam-math/lessons/1.3-uoc-luong-tren-manifold.md)), Computer Vision ([1.4](https://github.com/namlp198/computer-vision-master-curriculum/blob/main/01-math/lessons/1.4-geometry.md), [1.5](https://github.com/namlp198/computer-vision-master-curriculum/blob/main/01-math/lessons/1.5-3d-rotation-va-pose.md), M03, M07).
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
| SE(2) | $x_A = x_B\cos\theta - y_B\sin\theta + t_x$; $y_A = x_B\sin\theta + y_B\cos\theta + t_y$ |

Quay quanh trục $z$ một góc $\theta$, dương khi ngược chiều kim đồng hồ nhìn từ đầu mút trục z:

$$
R_z(\theta) = \begin{bmatrix} \cos\theta & -\sin\theta & 0 \\ \sin\theta & \cos\theta & 0 \\ 0 & 0 & 1 \end{bmatrix}
$$

## 2. Biểu diễn phép quay

| Biểu diễn | Số tham số | Ưu điểm | Nhược điểm |
|---|---|---|---|
| Ma trận $R$ | 9 | Ghép và áp dụng trực tiếp | Cần giữ $R^TR = I$, $\det R = 1$ |
| Euler / RPY | 3 | Dễ đọc | Suy biến khi pitch = ±90°; nhiều quy ước |
| Trục–góc $\phi = \theta u$ | 3 | Tối thiểu, hợp để tối ưu | Không duy nhất tại $\theta = \pi$ |
| Quaternion đơn vị | 4 | Gọn, nội suy tốt | $q$ và $-q$ là một phép quay |

| Đổi biểu diễn | Công thức |
|---|---|
| Trục–góc → $R$ (Rodrigues) | $R = I + \sin\theta [u]_\times + (1-\cos\theta)[u]_\times^2$ |
| $R$ → góc | $\theta = \arccos\dfrac{\mathrm{tr}(R) - 1}{2}$ |
| Trục–góc → quaternion | $q_w = \cos\frac{\theta}{2}$, $q_v = u\sin\frac{\theta}{2}$ |
| RPY → $R$ (REP-103) | $R = R_z(\psi)R_y(\theta)R_x(\phi)$ |
| Yaw từ quaternion | $\psi = \mathrm{atan2}(2(wz + xy), 1 - 2(y^2 + z^2))$ |

Ma trận phản đối xứng, với $[a]_\times b = a \times b$:

$$
[a]_\times = \begin{bmatrix} 0 & -a_3 & a_2 \\ a_3 & 0 & -a_1 \\ -a_2 & a_1 & 0 \end{bmatrix}
$$

**Quaternion (Hamilton).** Ghép phép quay: $q_{AC} = q_{AB} \otimes q_{BC}$. Nghịch đảo của quaternion đơn vị là liên hợp. Yaw 90° là (x, y, z, w) = (0; 0; 0,7071; 0,7071).

| Nơi dùng | Thứ tự |
|---|---|
| ROS message, SciPy (mặc định), `coeffs()` của Eigen | x, y, z, w |
| Hàm tạo `Eigen::Quaterniond(w, x, y, z)`, Ceres | w, x, y, z |

## 3. Nhóm Lie SO(3), SE(3)

![Không gian tiếp tuyến và ánh xạ mũ](images/ge-manifold.svg)

| Khái niệm | SO(3) |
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

Frame quang học: z hướng nhìn, x sang phải, y xuống. Thân robot theo REP-103: x tiến, y trái, z lên. Trong công thức méo, $x = X/Z$, $y = Y/Z$.

## 5. Hai góc nhìn

![Hình học epipolar](images/ge-epipolar.svg)

| Đối tượng | Quan hệ | Bậc tự do | Số cặp điểm tối thiểu |
|---|---|---|---|
| Homography $H$ (cảnh phẳng hoặc quay thuần) | $x' \sim Hx$ | 8 | 4 |
| Fundamental $F$ | $x'^T F x = 0$, hạng 2 | 7 | 7 (tuyến tính: 8) |
| Essential $E = [t]_\times R$ | $E = K'^T F K$ | 5 | 5 |
| PnP | 3D–2D, biết $K$ | 6 | 3 (thêm 1 để chọn nghiệm) |
| Khớp hai đám mây điểm | 3D–3D | 6 | 3 không thẳng hàng |

Ở đây $x_2 = Rx_1 + t$. Một camera đơn chỉ khôi phục $t$ tới một hệ số tỉ lệ.

**Stereo đã nắn:**

$$
Z = \frac{f B}{d}, \qquad \sigma_Z \approx \frac{Z^2}{f B}\sigma_d
$$

**Ví dụ số.** f = 700 px, B = 0,12 m, Z = 5 m: thị sai 16,8 px, sai 1 px gây sai độ sâu khoảng 0,30 m. Ở 10 m sai số lớn gấp 4.

**Khớp điểm 3D–3D (Kabsch/Umeyama).** Trừ trọng tâm, tính $M = \sum_i q_i p_i^T$ để tìm $q \approx Rp + t$, phân rã $M = U\Sigma V^T$, rồi $R = U \cdot \mathrm{diag}(1,1,\det(UV^T)) \cdot V^T$ và $t = \bar{q} - R\bar{p}$.

## 6. Lỗi hay gặp

- **Không ghi rõ chiều của T.** Đặt tên `T_map_base`; hai chỉ số kề nhau phải khớp khi nhân.
- **Trộn thứ tự quaternion.** Thử với yaw 90° trước khi tích hợp.
- **Nội suy từng phần tử của R.** Dùng slerp, và đổi dấu một quaternion nếu tích vô hướng âm.
- **Quên frame quang học** khi nối camera vào TF.
- **Tính góc bằng `arccos` khi góc rất nhỏ.** Kẹp đối số vào [−1, 1] hoặc dùng `atan2`.
- **Nhân nhiều lần làm $R$ mất trực giao.** Chuẩn hóa quaternion, hoặc chiếu lại bằng SVD.

## Nguồn

1. J. Solà, J. Deray, D. Atchuthan, *A micro Lie theory for state estimation in robotics*, 2018: <https://arxiv.org/abs/1812.01537>. Mục 3.
2. J. Solà, *Quaternion kinematics for the error-state Kalman filter*, 2017: <https://arxiv.org/abs/1711.02508>. Mục 2, 3.
3. K. M. Lynch, F. C. Park, *Modern Robotics*, Cambridge University Press, 2017: <https://hades.mech.northwestern.edu/index.php/Modern_Robotics>. Mục 1, 2.
4. R. Hartley, A. Zisserman, *Multiple View Geometry in Computer Vision*, 2nd ed., Cambridge University Press, 2004: <https://www.robots.ox.ac.uk/~vgg/hzbook/>. Mục 4, 5.
5. OpenCV, *Camera Calibration and 3D Reconstruction*: <https://docs.opencv.org/4.x/d9/d0c/group__calib3d.html>. Mô hình méo.
6. ROS, *REP-103 Standard Units of Measure and Coordinate Conventions*: <https://www.ros.org/reps/rep-0103.html>.
7. S. Umeyama, "Least-squares estimation of transformation parameters between two point patterns", *IEEE TPAMI*, 1991: <https://doi.org/10.1109/34.88573>.
