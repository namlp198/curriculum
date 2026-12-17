# 09. Ước lượng trạng thái

> **Dùng nhiều ở:** SLAM & Nav2 ([1.2](https://github.com/namlp198/slam-nav2-master-curriculum/blob/main/01-estimation-slam-math/lessons/1.2-loc-bayes.md), [1.4](https://github.com/namlp198/slam-nav2-master-curriculum/blob/main/01-estimation-slam-math/lessons/1.4-factor-graph-va-binh-phuong-toi-thieu-phi-tuyen.md), [1.9](https://github.com/namlp198/slam-nav2-master-curriculum/blob/main/01-estimation-slam-math/lessons/1.9-tinh-nhat-quan-cua-bo-uoc-luong.md), M04), Computer Vision ([8.1](https://github.com/namlp198/computer-vision-master-curriculum/blob/main/08-state-estimation-fusion/lessons/8.1-bayesian-filtering.md), [8.2](https://github.com/namlp198/computer-vision-master-curriculum/blob/main/08-state-estimation-fusion/lessons/8.2-factor-graph-va-smoothing.md)).
>
> **Đọc trước:** [03. Xác suất thống kê](03-xac-suat-thong-ke.md), [04. Tối ưu](04-toi-uu-phuong-phap-so.md), [08. Hình học 3D](08-hinh-hoc-3d.md).

## 1. Lọc Bayes

Với giả định Markov, niềm tin $bel(x_k)$ được cập nhật theo hai bước:

$$
\text{Dự đoán:} \quad bel^-(x_k) = \int p(x_k \mid x_{k-1}, u_k) bel(x_{k-1}) dx_{k-1}
$$

$$
\text{Hiệu chỉnh:} \quad bel(x_k) = \eta p(z_k \mid x_k) bel^-(x_k)
$$

Dự đoán làm tăng bất định; hiệu chỉnh thường làm giảm.

## 2. Lọc Kalman tuyến tính

Mô hình: $x_k = Fx_{k-1} + Bu_k + w$, $z_k = Hx_k + v$, với $w \sim \mathcal{N}(0, Q)$, $v \sim \mathcal{N}(0, R)$ trắng và độc lập với nhau.

| Bước | Công thức |
|---|---|
| Dự đoán trạng thái | $\hat{x}^- = F\hat{x} + Bu$ |
| Dự đoán hiệp phương sai | $P^- = FPF^T + Q$ |
| Innovation | $\nu = z - H\hat{x}^-$ |
| Hiệp phương sai innovation | $S = HP^-H^T + R$ |
| Độ lợi | $K = P^-H^TS^{-1}$ |
| Cập nhật trạng thái | $\hat{x} = \hat{x}^- + K\nu$ |
| Cập nhật hiệp phương sai | $P = (I - KH)P^-$ |
| Dạng Joseph (bền số hơn) | $P = (I-KH)P^-(I-KH)^T + KRK^T$ |

![Một bước lọc Kalman một chiều](images/es-kf1d.svg)

**Ví dụ số (ứng với hình).** x̂ = 0, P = 1, u = 1, Q = 0,1, z = 1,4, R = 0,5:

- Dự đoán: x̂⁻ = 1; P⁻ = 1,1.
- S = 1,6; K = 0,6875.
- Hiệu chỉnh: x̂ = 1,275; P = 0,34375.

![Lọc Kalman theo dõi vị trí từ phép đo nhiễu](images/es-tracking.svg)

| Mô hình vận tốc không đổi, trạng thái (p, v) | Giá trị |
|---|---|
| $F$ | hàng 1: $[1, \Delta t]$; hàng 2: $[0, 1]$ |
| $Q$ (gia tốc nhiễu, hằng trong mỗi bước) | $\sigma_a^2$ nhân hàng 1: $[\Delta t^4/4, \Delta t^3/2]$; hàng 2: $[\Delta t^3/2, \Delta t^2]$ |
| $H$ khi chỉ đo vị trí | $[1, 0]$ |

Nếu F, H, Q, R không đổi, hệ quan sát được và nhiễu Q tác động tới mọi trạng thái, K hội tụ về hằng số. Khi đó chỉ **tỉ số** Q/R quyết định K; giá trị tuyệt đối của Q và R quyết định P.

## 3. Phi tuyến: chọn bộ lọc nào

| Bộ lọc | Cách xử lý phi tuyến | Chọn khi | Tránh khi |
|---|---|---|---|
| EKF | Tuyến tính hóa tại ước lượng: $F = \partial f/\partial x$, $H = \partial h/\partial x$ | Phi tuyến nhẹ, cần nhanh | Khởi tạo sai lớn |
| ESKF | Lọc sai số nhỏ quanh trạng thái danh định | Có phép quay, IMU | |
| IEKF | Lặp lại bước hiệu chỉnh | Phép đo phi tuyến mạnh (LiDAR) | |
| UKF | Truyền $2n+1$ điểm sigma | Khó viết Jacobian | Trạng thái nhiều chiều |
| Particle filter | Tập mẫu có trọng số | Đa đỉnh, định vị toàn cục | Nhiều hơn vài chiều |
| Factor graph | Tối ưu cả quỹ đạo hoặc cửa sổ trượt | SLAM, có khép vòng | Vi điều khiển yếu |

**Particle filter.** Dự đoán từng mẫu, gán trọng số $w_i \propto p(z \mid x_i)$, chuẩn hóa, lấy mẫu lại khi số mẫu hiệu dụng $N_{eff} = 1/\sum w_i^2$ nhỏ hơn $N/2$.

**ESKF với phép quay.** Sai số $\delta\theta$ chỉ có 3 chiều; sau hiệu chỉnh: $R \leftarrow R \cdot \mathrm{Exp}(\delta\theta)$, rồi đặt sai số về 0.

## 4. Factor graph và smoothing

$$
\hat{X} = \mathrm{argmin}_X \sum_i \lVert h_i(X_i) - z_i\rVert^2_{\Sigma_i}
$$

![Factor graph của một bài toán SLAM nhỏ](images/es-factor-graph.svg)

*Hình tròn là biến cần ước lượng, ô vuông là ràng buộc từ phép đo. Factor khép vòng kéo lại sai số tích lũy.*

| Khái niệm | Nội dung |
|---|---|
| Ma trận thông tin | $\Lambda = \Sigma^{-1} = \sum_i J_i^T\Sigma_i^{-1}J_i$, thưa theo cấu trúc đồ thị |
| Biên hóa (marginalization) | Phần bù Schur: $\Lambda_{aa} - \Lambda_{ab}\Lambda_{bb}^{-1}\Lambda_{ba}$ |
| Smoothing tăng dần | iSAM2 chỉ tính lại phần đồ thị bị ảnh hưởng |
| Gauge | Cần prior hoặc phép đo tuyệt đối để cố định gốc |

## 5. Mô hình hay dùng

| Mô hình | Phương trình |
|---|---|
| Robot vi sai, $v$ và $\omega$ từ hai bánh | $v = \frac{r}{2}(\omega_R + \omega_L)$, $\omega = \frac{r}{b}(\omega_R - \omega_L)$ |
| Tích phân điểm giữa | $x' = x + v\Delta t\cos(\theta + \frac{\omega\Delta t}{2})$, $y' = y + v\Delta t\sin(\theta + \frac{\omega\Delta t}{2})$ |
| Con quay | $\omega_m = \omega + b_g + n_g$ |
| Gia tốc kế (đo lực riêng) | $a_m = R^T(a - g) + b_a + n_a$ |
| Khoảng cách và góc tới mốc | $r = \sqrt{\Delta x^2 + \Delta y^2}$, $\beta = \mathrm{atan2}(\Delta y, \Delta x) - \theta$ |

Ở đây $b$ là khoảng cách hai bánh, $R$ đổi từ thân sang thế giới, $g = [0, 0, -9{,}81]^T$ với z hướng lên. IMU nằm yên trên mặt phẳng đọc khoảng +9,81 m/s² theo z.

**Trôi do IMU.** Bias gia tốc không bù gây lệch vị trí $\frac{1}{2}bt^2$: 0,01 m/s² sau 60 s là 18 m.

## 6. Kiểm tra tính nhất quán

| Chỉ số | Công thức | Nhất quán khi |
|---|---|---|
| NIS (không cần giá trị thật) | $\nu^TS^{-1}\nu$ | Trung bình ≈ số chiều phép đo |
| NEES (cần giá trị thật) | $e^TP^{-1}e$ | Trung bình ≈ số chiều trạng thái |
| Innovation | $\nu$ | Trung bình 0, không tương quan thời gian |
| Loại phép đo xấu | $\nu^TS^{-1}\nu > \chi^2_{k; 0{,}95}$ | Ngưỡng: 3,84 (k=1); 5,99 (k=2); 7,81 (k=3) |

| Triệu chứng | Nguyên nhân thường gặp |
|---|---|
| NIS trung bình quá lớn | Q hoặc R quá nhỏ, sai mô hình, sai mốc thời gian |
| NIS trung bình quá nhỏ | Q hoặc R quá lớn |
| Innovation lệch khỏi 0 | Bias chưa ước lượng, sai extrinsic |
| Innovation tương quan thời gian | Q nhỏ, hoặc nhiễu đo không trắng |

## 7. Lỗi hay gặp

- **Không chuẩn hóa góc** trong innovation: $\nu = 359°$ thay vì $-1°$.
- **Đặt hiệp phương sai cảm biến bằng 0.** Bộ lọc tin phép đo tuyệt đối.
- **Dùng cùng một nguồn hai lần**, ví dụ vận tốc bánh xe và vị trí tích phân từ chính nó. P nhỏ giả tạo.
- **Bỏ qua độ trễ và đồng bộ thời gian.** Ở 1 m/s, lệch 50 ms là 5 cm.
- **P mất đối xứng sau nhiều bước.** Dùng dạng Joseph và ép $P \leftarrow (P + P^T)/2$.

## Nguồn

1. T. D. Barfoot, *State Estimation for Robotics*, 2nd ed., Cambridge University Press, 2024: <http://asrl.utias.utoronto.ca/~tdb/bib/barfoot_ser24.pdf>. Mục 1–4, 6.
2. S. Thrun, W. Burgard, D. Fox, *Probabilistic Robotics*, MIT Press, 2005: <https://mitpress.mit.edu/9780262201629/probabilistic-robotics/>. Lọc Bayes, particle filter, mô hình robot.
3. F. Dellaert, M. Kaess, *Factor Graphs for Robot Perception*, Foundations and Trends in Robotics, 2017: <https://www.cs.cmu.edu/~kaess/pub/Dellaert17fnt.pdf>. Mục 4.
4. J. Solà, *Quaternion kinematics for the error-state Kalman filter*, 2017: <https://arxiv.org/abs/1711.02508>. ESKF, mô hình IMU.
5. Y. Bar-Shalom, X. R. Li, T. Kirubarajan, *Estimation with Applications to Tracking and Navigation*, Wiley, 2001. NIS, NEES, mô hình vận tốc không đổi.
6. GTSAM, *Factor Graphs and GTSAM: A Hands-on Introduction*: <https://gtsam.org/tutorials/intro.html>.
