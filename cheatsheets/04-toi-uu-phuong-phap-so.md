# 04. Tối ưu và phương pháp số

> **Dùng nhiều ở:** Computer Vision ([1.2](https://github.com/namlp198/computer-vision-master-curriculum/blob/main/01-math/lessons/1.2-calculus-optimization-va-robust-estimation.md), hiệu chuẩn camera), SLAM & Nav2 ([1.4](https://github.com/namlp198/slam-nav2-master-curriculum/blob/main/01-estimation-slam-math/lessons/1.4-factor-graph-va-binh-phuong-toi-thieu-phi-tuyen.md)), AI Engineering (huấn luyện mô hình).
>
> **Đọc trước:** [01. Đại số tuyến tính](01-dai-so-tuyen-tinh.md), [02. Giải tích](02-giai-tich.md).

## 1. Điều kiện tối ưu

| Bài toán | Điều kiện cần |
|---|---|
| $\min f(x)$ | $\nabla f(x^\ast) = 0$ và $H(x^\ast)$ nửa xác định dương |
| $\min f(x)$ với $h(x) = 0$ | $\nabla f + \sum_j \nu_j \nabla h_j = 0$ và $h = 0$ (Lagrange) |
| Thêm $g(x) \le 0$ | KKT (Karush–Kuhn–Tucker conditions): điều kiện trên cộng $\sum_i \mu_i \nabla g_i$, với $\mu_i \ge 0$, $g_i \le 0$, $\mu_i g_i = 0$ |

**Hàm lồi:** $f(\theta x + (1-\theta)y) \le \theta f(x) + (1-\theta) f(y)$ với $0 \le \theta \le 1$; nếu khả vi hai lần thì tương đương $H \succeq 0$ ở mọi nơi. Với hàm lồi, mọi cực tiểu địa phương đều là cực tiểu toàn cục. Với bài toán lồi có điểm khả thi chặt (Slater), KKT là điều kiện cần và đủ.

## 2. Phương pháp lặp

| Phương pháp | Bước cập nhật | Tốc độ gần nghiệm | Khi nào dùng |
|---|---|---|---|
| Gradient descent | $x - \eta\nabla f$ | Tuyến tính | Rất nhiều biến, gradient rẻ |
| Momentum | $v \leftarrow \beta v - \eta\nabla f$; $x \leftarrow x + v$ | Tuyến tính, nhanh hơn GD (Gradient Descent) | Hàm méo (κ lớn) |
| Adam | Chia cho căn của moment bậc hai | | Mạng nơ-ron |
| Newton | $x - H^{-1}\nabla f$ | Bậc hai | Ít biến, có Hessian |
| BFGS (Broyden–Fletcher–Goldfarb–Shanno) / L-BFGS | Xấp xỉ $H^{-1}$ từ các gradient | Siêu tuyến tính (BFGS) | Trơn, cỡ vừa tới lớn |
| Gauss–Newton | $(J^TWJ)\delta = -J^TWr$ | Gần bậc hai nếu phần dư nhỏ | Bình phương tối thiểu phi tuyến |
| Levenberg–Marquardt | $(J^TWJ + \lambda D)\delta = -J^TWr$ | Như Gauss–Newton gần nghiệm | Khởi tạo chưa tốt |

![So sánh gradient descent, momentum và Newton](images/op-descent.svg)

*Trên hàm bậc hai, Newton tới đích sau một bước; gradient descent chậm dần khi số điều kiện κ tăng.*

## 3. Chọn bước

![Ba tốc độ học: chậm, dao động, phân kỳ](images/op-stepsize.svg)

- Nếu $\nabla f$ có hằng số Lipschitz $L$, gradient descent giảm hàm khi $0 < \eta < 2/L$. Bước an toàn là $\eta = 1/L$.
- Điều kiện Armijo cho line search: $f(x + \alpha p) \le f(x) + c_1 \alpha \nabla f^T p$, thường lấy $c_1 = 10^{-4}$ và giảm $\alpha$ một nửa mỗi lần không đạt.
- Trong Levenberg–Marquardt: giảm $\lambda$ khi bước thành công, tăng khi thất bại. $D$ là $I$ hoặc đường chéo của $J^TWJ$.

## 4. Bình phương tối thiểu phi tuyến

$$
\min_x \sum_i \rho\left(\lVert r_i(x)\rVert_{\Sigma_i}\right)
$$

Hàm $\rho$ lấy ở mục 5; không có outlier thì $\rho(r) = r^2/2$. Một vòng lặp:

1. Tính phần dư $r$ và Jacobian $J$ tại $x$ hiện tại.
2. Tính trọng số bền vững $w_i$, đưa vào $W$.
3. Giải $(J^TWJ + \lambda D)\delta = -J^TWr$ bằng Cholesky (thưa nếu bài toán lớn) hoặc QR.
4. Chấp nhận $x \leftarrow x \oplus \delta$ nếu hàm mục tiêu giảm. Với phép quay, cập nhật trên đa tạp ([08](08-hinh-hoc-3d.md)).
5. Dừng khi $\lVert\nabla f\rVert$, $\lVert\delta\rVert$ hoặc mức giảm tương đối đủ nhỏ.

Hiệp phương sai của nghiệm, khi mô hình đúng và $W = \Sigma^{-1}$: $\Sigma_{\hat{x}} \approx (J^TWJ)^{-1}$.

## 5. Chống outlier

![Hàm mất mát bền vững và trọng số](images/op-robust.svg)

*Hàm bình phương để một outlier kéo lệch nghiệm; Huber và Cauchy giảm trọng số của nó.*

| Hàm | $\rho(r)$ | Trọng số $w(r)$ |
|---|---|---|
| Bình phương | $r^2/2$ | $1$ |
| Huber, $\lvert r\rvert \le \delta$ | $r^2/2$ | $1$ |
| Huber, $\lvert r\rvert > \delta$ | $\delta(\lvert r\rvert - \delta/2)$ | $\delta/\lvert r\rvert$ |
| Cauchy | $\frac{c^2}{2}\ln(1 + r^2/c^2)$ | $\dfrac{1}{1 + r^2/c^2}$ |

Hằng số δ = 1,345 và c = 2,385 cho hiệu suất 95% khi nhiễu thật sự là chuẩn; $r$ phải được chia cho σ trước.

**RANSAC (RANdom SAmple Consensus).** Số lần lặp để có ít nhất một mẫu toàn inlier với xác suất $p$, tỉ lệ inlier $w$, cỡ mẫu $s$:

$$
N = \frac{\ln(1-p)}{\ln(1-w^s)}
$$

| $p = 0{,}99$ | s = 2 | s = 4 (homography) | s = 5 (essential) | s = 8 (fundamental) |
|---|---|---|---|---|
| w = 0,8 | 5 | 9 | 12 | 26 |
| w = 0,5 | 17 | 72 | 146 | 1177 |

## 6. Giải phương trình

| Phương pháp | Ý tưởng | Hội tụ |
|---|---|---|
| Chia đôi | Giữ khoảng đổi dấu, chia hai | Tuyến tính, luôn chắc chắn nếu hàm liên tục |
| Newton | $x - f(x)/f'(x)$ | Bậc hai khi gần nghiệm đơn |
| Cát tuyến | Thay $f'$ bằng sai phân | Bậc khoảng 1,618 |
| Brent | Kết hợp chia đôi và nội suy | Lựa chọn mặc định cho một biến |

**Ví dụ số.** Tính √2 bằng Newton từ 1: 1 → 1,5 → 1,416667 → 1,414216 → 1,41421356. Số chữ số đúng tăng gấp đôi sau mỗi bước.

## 7. Số dấu phẩy động

| Kiểu (IEEE (Institute of Electrical and Electronics Engineers) 754) | Bit | Epsilon máy | Số lớn nhất |
|---|---|---|---|
| binary16 | 16 | 9,77 · 10⁻⁴ | 65504 |
| bfloat16 (không thuộc IEEE 754) | 16 | 7,81 · 10⁻³ | 3,39 · 10³⁸ |
| binary32 (`float`) | 32 | 1,19 · 10⁻⁷ | 3,40 · 10³⁸ |
| binary64 (`double`) | 64 | 2,22 · 10⁻¹⁶ | 1,80 · 10³⁰⁸ |

- So sánh bằng ngưỡng tuyệt đối và tương đối: $\lvert a-b\rvert \le \max(\epsilon_{rel}\max(\lvert a\rvert, \lvert b\rvert), \epsilon_{abs})$.
- Tránh trừ hai số gần bằng nhau: dùng `log1p`, `expm1`, `hypot`, và log-sum-exp.
- Cộng dồn nhiều số: dùng tổng Kahan hoặc `math.fsum`.

## 8. Lỗi hay gặp

- **Không chuẩn hóa biến.** Trộn mét, radian và pixel làm κ rất lớn. Chia phần dư cho σ và đưa biến về cùng thang.
- **Sai dấu Jacobian.** Kiểm tra bằng sai phân trung tâm trước khi nghi thuật toán.
- **Áp dụng hàm bền vững lên phần dư chưa chia σ.** Ngưỡng mất ý nghĩa.
- **Gauge freedom.** SLAM (Simultaneous Localization and Mapping) không có ràng buộc gốc khiến $J^TJ$ suy biến; cố định pose đầu hoặc thêm prior.
- **Dừng vì hết số vòng lặp mà vẫn coi là hội tụ.** Luôn đọc trạng thái kết thúc của solver.

## Nguồn

1. S. Boyd, L. Vandenberghe, *Convex Optimization*, Cambridge University Press, 2004: <https://web.stanford.edu/~boyd/cvxbook/>. Mục 1–3.
2. J. Nocedal, S. J. Wright, *Numerical Optimization*, 2nd ed., Springer, 2006. Line search, BFGS, Gauss–Newton, LM.
3. Ceres Solver, *Solving Non-linear Least Squares*: <http://ceres-solver.org/nnls_solving.html>. Mục 4, 5.
4. R. Hartley, A. Zisserman, *Multiple View Geometry in Computer Vision*, 2nd ed., Cambridge University Press, 2004, chương 4. RANSAC.
5. P. J. Huber, E. M. Ronchetti, *Robust Statistics*, 2nd ed., Wiley, 2009. Huber, hiệu suất 95%.
6. D. Goldberg, "What Every Computer Scientist Should Know About Floating-Point Arithmetic", *ACM Computing Surveys*, 1991: <https://docs.oracle.com/cd/E19957-01/806-3568/ncg_goldberg.html>. Mục 7.
