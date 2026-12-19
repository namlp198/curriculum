# 09. Ước lượng trạng thái

> **Dùng nhiều ở:** SLAM & Nav2 ([1.2](https://github.com/namlp198/slam-nav2-master-curriculum/blob/main/01-estimation-slam-math/lessons/1.2-loc-bayes.md), [1.4](https://github.com/namlp198/slam-nav2-master-curriculum/blob/main/01-estimation-slam-math/lessons/1.4-factor-graph-va-binh-phuong-toi-thieu-phi-tuyen.md), [1.5](https://github.com/namlp198/slam-nav2-master-curriculum/blob/main/01-estimation-slam-math/lessons/1.5-mo-hinh-imu-va-preintegration.md), [1.9](https://github.com/namlp198/slam-nav2-master-curriculum/blob/main/01-estimation-slam-math/lessons/1.9-tinh-nhat-quan-cua-bo-uoc-luong.md), M04), Computer Vision ([8.1](https://github.com/namlp198/computer-vision-master-curriculum/blob/main/08-state-estimation-fusion/lessons/8.1-bayesian-filtering.md), [8.2](https://github.com/namlp198/computer-vision-master-curriculum/blob/main/08-state-estimation-fusion/lessons/8.2-factor-graph-va-smoothing.md), [8.3](https://github.com/namlp198/computer-vision-master-curriculum/blob/main/08-state-estimation-fusion/lessons/8.3-visual-odometry-vio-va-visual-slam.md), [5.4](https://github.com/namlp198/computer-vision-master-curriculum/blob/main/05-2d-perception/lessons/5.4-object-tracking.md)).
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
| EKF (Extended Kalman Filter) | Tuyến tính hóa tại ước lượng: $F = \partial f/\partial x$, $H = \partial h/\partial x$ | Phi tuyến nhẹ, cần nhanh | Khởi tạo sai lớn |
| ESKF (Error-State Kalman Filter) | Lọc sai số nhỏ quanh trạng thái danh định | Có phép quay, IMU (Inertial Measurement Unit) | |
| IEKF (Iterated Extended Kalman Filter) | Lặp lại bước hiệu chỉnh | Phép đo phi tuyến mạnh LiDAR (Light Detection and Ranging) | |
| UKF (Unscented Kalman Filter) | Truyền $2n+1$ điểm sigma | Khó viết Jacobian | Trạng thái nhiều chiều |
| Particle filter | Tập mẫu có trọng số | Đa đỉnh, định vị toàn cục | Nhiều hơn vài chiều |
| Factor graph | Tối ưu cả quỹ đạo hoặc cửa sổ trượt | SLAM (Simultaneous Localization and Mapping), có khép vòng | Vi điều khiển yếu |

**Particle filter.** Dự đoán từng mẫu, gán trọng số $w_i \propto p(z \mid x_i)$, chuẩn hóa, lấy mẫu lại khi số mẫu hiệu dụng $N_{eff} = 1/\sum w_i^2$ nhỏ hơn $N/2$.

**ESKF.** Tách trạng thái thành phần danh định $x$ (tích phân IMU, không nhiễu) và sai số nhỏ $\delta x \sim \mathcal{N}(0, P)$:

| Bước | Nội dung |
|---|---|
| Lan truyền | $x$ theo động học đầy đủ; $P \leftarrow F_{\delta}PF_{\delta}^T + F_iQF_i^T$, với $F_\delta$ là Jacobian của sai số |
| Hiệu chỉnh | $H = \dfrac{\partial h}{\partial \delta x}$ tại $\delta x = 0$; tính $\delta\hat{x} = K\nu$ như Kalman thường |
| Đưa vào danh định | $p \leftarrow p + \delta p$, $v \leftarrow v + \delta v$, $R \leftarrow R\,\mathrm{Exp}(\delta\theta)$, bias cộng thẳng |
| Đặt lại | $\delta x \leftarrow 0$; $P \leftarrow GPG^T$ với $G \approx I$ (khối quay $I - [\tfrac{1}{2}\delta\theta]_\times$) |

Ưu điểm: sai số quay chỉ 3 chiều và luôn nhỏ, nên tuyến tính hóa chính xác và không gặp ràng buộc chuẩn của quaternion.

**UKF.** Với trạng thái $n$ chiều, $\lambda = \alpha^2(n + \kappa) - n$:

| Đại lượng | Công thức |
|---|---|
| Điểm sigma | $\chi_0 = \hat{x}$, $\chi_{\pm i} = \hat{x} \pm \left(\sqrt{(n + \lambda)P}\right)_i$, tổng $2n + 1$ điểm |
| Trọng số trung bình | $W_0^m = \lambda/(n + \lambda)$, $W_i = 1/(2(n + \lambda))$ |
| Trọng số hiệp phương sai | $W_0^c = W_0^m + (1 - \alpha^2 + \beta)$ |
| Tham số | $\beta = 2$ cho phân phối Gauss; $\alpha$ từ 10⁻³ tới 1; $\kappa = 0$ hoặc $3 - n$ |
| Căn bậc hai ma trận | Phân rã Cholesky của $(n + \lambda)P$ |

![Biến đổi phi tuyến: tuyến tính hóa so với unscented](images/es-unscented.svg)

*Đổi phép đo cực (r, β) sang (x, y). Tuyến tính hóa đặt trung bình sai và cho elip quá hẹp; unscented bám sát trung bình và hiệp phương sai của Monte Carlo hơn.*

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

## 6. IMU: nhiễu và preintegration

| Tham số | Ký hiệu, đơn vị | Rời rạc hóa với bước $\Delta t$ |
|---|---|---|
| Mật độ nhiễu trắng gyro ARW (Angle Random Walk) | $\sigma_g$, rad/s/√Hz | $\sigma_{gd} = \sigma_g/\sqrt{\Delta t}$ |
| Mật độ nhiễu trắng gia tốc VRW (Velocity Random Walk) | $\sigma_a$, m/s²/√Hz | $\sigma_{ad} = \sigma_a/\sqrt{\Delta t}$ |
| Bước ngẫu nhiên của bias | $\sigma_{bg}$, $\sigma_{ba}$ | $\sigma_{bd} = \sigma_b\sqrt{\Delta t}$ |
| Đổi ARW datasheet | °/√h → rad/s/√Hz | Nhân $\dfrac{\pi}{180} \cdot \dfrac{1}{60}$ |

**Ví dụ số.** ARW 0,3 °/√h = 0,005 °/s/√Hz. Ở 200 Hz, mỗi mẫu có σ ≈ 0,071 °/s. Sai số góc tích lũy chỉ do nhiễu trắng là $\sigma_g\sqrt{t}$: 0,3° sau 1 giờ. Bias không bù mới là nguồn trôi chính.

![Đường lệch Allan của một con quay](images/es-allan.svg)

*Ghi dữ liệu tĩnh 2–3 giờ ở nhiệt độ ổn định. Đoạn dốc −½ cho N tại τ = 1 s, đáy phẳng cho bias instability B ≈ σ/0,664, đoạn dốc +½ cho K tại τ = 3 s. IMU lắp trên robot thường ồn hơn datasheet 2–10 lần.*

**Preintegration** gộp các mẫu giữa hai keyframe $i$ và $j$ thành một phép đo tương đối, không phụ thuộc pose ở $i$:

$$
\Delta R_{ij} = \prod_{k=i}^{j-1}\mathrm{Exp}\left((\omega_k - b_g)\Delta t\right), \qquad \Delta v_{ij} = \sum_{k=i}^{j-1}\Delta R_{ik}(a_k - b_a)\Delta t
$$

$$
\Delta p_{ij} = \sum_{k=i}^{j-1}\left[\Delta v_{ik}\Delta t + \tfrac{1}{2}\Delta R_{ik}(a_k - b_a)\Delta t^2\right]
$$

| Dự đoán ở keyframe $j$ | Công thức |
|---|---|
| Hướng | $R_j = R_i\,\Delta R_{ij}$ |
| Vận tốc | $v_j = v_i + g\,\Delta t_{ij} + R_i\,\Delta v_{ij}$ |
| Vị trí | $p_j = p_i + v_i\Delta t_{ij} + \tfrac{1}{2}g\,\Delta t_{ij}^2 + R_i\,\Delta p_{ij}$ |
| Bias thay đổi $\delta b$ | Hiệu chỉnh bậc nhất, ví dụ $\Delta R_{ij}(\bar b_g + \delta b_g) \approx \Delta R_{ij}(\bar b_g)\,\mathrm{Exp}\left(\frac{\partial \Delta R_{ij}}{\partial b_g}\delta b_g\right)$; không tích phân lại |

**Tính quan sát được.** VIO (Visual-Inertial Odometry) có 4 bậc tự do không quan sát được: vị trí toàn cục (3) và yaw. Roll và pitch quan sát được nhờ trọng lực; tỉ lệ của camera đơn chỉ quan sát được khi có gia tốc. EKF tuyến tính hóa tại các điểm khác nhau có thể "giả vờ" quan sát được yaw, làm P quá lạc quan; cách sửa là First-Estimates Jacobian (FEJ) hoặc bộ lọc bất biến (invariant EKF).

| Gộp hai ước lượng | Khi nào |
|---|---|
| Cập nhật Kalman | Sai số hai nguồn độc lập |
| Covariance intersection: $P^{-1} = \omega P_a^{-1} + (1 - \omega)P_b^{-1}$ | Không biết tương quan (ví dụ hai robot chia sẻ bản đồ) |

## 7. Kiểm tra tính nhất quán

| Chỉ số | Công thức | Nhất quán khi |
|---|---|---|
| NIS (Normalized Innovation Squared) (không cần giá trị thật) | $\nu^TS^{-1}\nu$ | Trung bình ≈ số chiều phép đo |
| NEES (Normalized Estimation Error Squared) (cần giá trị thật) | $e^TP^{-1}e$ | Trung bình ≈ số chiều trạng thái |
| Innovation | $\nu$ | Trung bình 0, không tương quan thời gian |
| Loại phép đo xấu | $\nu^TS^{-1}\nu > \chi^2_{k; 0{,}95}$ | Ngưỡng: 3,84 (k=1); 5,99 (k=2); 7,81 (k=3) |

| Triệu chứng | Nguyên nhân thường gặp |
|---|---|
| NIS trung bình quá lớn | Q hoặc R quá nhỏ, sai mô hình, sai mốc thời gian |
| NIS trung bình quá nhỏ | Q hoặc R quá lớn |
| Innovation lệch khỏi 0 | Bias chưa ước lượng, sai extrinsic |
| Innovation tương quan thời gian | Q nhỏ, hoặc nhiễu đo không trắng |

## 8. Lỗi hay gặp

- **Không chuẩn hóa góc** trong innovation: $\nu = 359°$ thay vì $-1°$.
- **Đặt hiệp phương sai cảm biến bằng 0.** Bộ lọc tin phép đo tuyệt đối.
- **Dùng cùng một nguồn hai lần**, ví dụ vận tốc bánh xe và vị trí tích phân từ chính nó. P nhỏ giả tạo.
- **Bỏ qua độ trễ và đồng bộ thời gian.** Ở 1 m/s, lệch 50 ms là 5 cm.
- **P mất đối xứng sau nhiều bước.** Dùng dạng Joseph và ép $P \leftarrow (P + P^T)/2$.
- **Nhầm mật độ nhiễu với độ lệch chuẩn của mẫu.** Q sai theo hệ số $\sqrt{\text{tần số}}$, ví dụ 14 lần ở 200 Hz.
- **Đưa sai số quay vào bằng phép cộng quaternion.** Dùng $\mathrm{Exp}$ rồi nhân; chuẩn hóa lại quaternion.
- **Khởi tạo VIO khi robot đứng yên.** Tỉ lệ và bias gia tốc không quan sát được; cần chuyển động có gia tốc.

## Nguồn

1. T. D. Barfoot, *State Estimation for Robotics*, 2nd ed., Cambridge University Press, 2024: <http://asrl.utias.utoronto.ca/~tdb/bib/barfoot_ser24.pdf>. Mục 1–4, 6.
2. S. Thrun, W. Burgard, D. Fox, *Probabilistic Robotics*, MIT Press, 2005: <https://mitpress.mit.edu/9780262201629/probabilistic-robotics/>. Lọc Bayes, particle filter, mô hình robot.
3. F. Dellaert, M. Kaess, *Factor Graphs for Robot Perception*, Foundations and Trends in Robotics, 2017: <https://www.cs.cmu.edu/~kaess/pub/Dellaert17fnt.pdf>. Mục 4.
4. J. Solà, *Quaternion kinematics for the error-state Kalman filter*, 2017: <https://arxiv.org/abs/1711.02508>. ESKF, mô hình IMU.
5. Y. Bar-Shalom, X. R. Li, T. Kirubarajan, *Estimation with Applications to Tracking and Navigation*, Wiley, 2001. NIS, NEES, mô hình vận tốc không đổi.
6. GTSAM, *Factor Graphs and GTSAM: A Hands-on Introduction*: <https://gtsam.org/tutorials/intro.html>.
7. S. J. Julier, J. K. Uhlmann, "Unscented Filtering and Nonlinear Estimation", *Proceedings of the IEEE*, 2004: <https://doi.org/10.1109/JPROC.2003.823141>; E. A. Wan, R. van der Merwe, "The Unscented Kalman Filter for Nonlinear Estimation", 2000. Mục 3.
8. C. Forster và cộng sự, "On-Manifold Preintegration for Real-Time Visual-Inertial Odometry", *IEEE T-RO*, 2017: <https://arxiv.org/abs/1512.02363>. Mục 6.
9. IEEE Std 952-1997, *Specification Format Guide and Test Procedure for Single-Axis Interferometric Fiber Optic Gyros* (phụ lục Allan variance); N. El-Sheimy, H. Hou, X. Niu, "Analysis and Modeling of Inertial Sensors Using Allan Variance", *IEEE TIM*, 2008: <https://doi.org/10.1109/TIM.2007.908635>.
10. G. P. Huang, A. I. Mourikis, S. I. Roumeliotis, "Observability-based Rules for Designing Consistent EKF SLAM Estimators", *IJRR*, 2010: <https://doi.org/10.1177/0278364909353640>. FEJ.
11. S. J. Julier, J. K. Uhlmann, "A Non-divergent Estimation Algorithm in the Presence of Unknown Correlations", *American Control Conference*, 1997. Covariance intersection.
