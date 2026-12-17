# 01. Đại số tuyến tính

> **Dùng nhiều ở:** Computer Vision ([1.1](https://github.com/namlp198/computer-vision-master-curriculum/blob/main/01-math/lessons/1.1-linear-algebra.md)), SLAM & Nav2 ([0.1](https://github.com/namlp198/slam-nav2-master-curriculum/blob/main/00-foundations/lessons/0.1-dai-so-tuyen-tinh.md)), AI Engineering (M01, M02).
>
> **Ký hiệu:** $A \in \mathbb{R}^{m \times n}$ có $m$ hàng, $n$ cột; $x$ là vector cột; $A^T$ là chuyển vị.

## 1. Phép toán cơ bản

| Khái niệm | Công thức | Ý nghĩa |
|---|---|---|
| Tích vô hướng | $x^T y = \lVert x\rVert \lVert y\rVert \cos\theta$ | Bằng 0 khi vuông góc |
| Chiếu $b$ lên $a$ | $\dfrac{a^T b}{a^T a} a$ | Phần của $b$ theo hướng $a$ |
| Nhân ma trận | $(AB)_{ij} = \sum_k A_{ik} B_{kj}$ | Ghép hai phép biến đổi: $B$ trước, $A$ sau |
| Chuyển vị của tích | $(AB)^T = B^T A^T$ | Đảo thứ tự |
| Nghịch đảo của tích | $(AB)^{-1} = B^{-1} A^{-1}$ | Đảo thứ tự |
| Vết | $\mathrm{tr}(AB) = \mathrm{tr}(BA)$ | Bằng tổng các trị riêng |
| Định thức | $\det(AB) = \det A \det B$ | Hệ số thay đổi thể tích; bằng 0 khi suy biến |
| Ma trận trực giao | $Q^T Q = I$ | Giữ nguyên độ dài và góc; $Q^{-1} = Q^T$ |

Ma trận 2×2 có nghịch đảo khi $ad - bc \neq 0$:

$$
A = \begin{bmatrix} a & b \\ c & d \end{bmatrix} \quad\Rightarrow\quad A^{-1} = \frac{1}{ad - bc} \begin{bmatrix} d & -b \\ -c & a \end{bmatrix}
$$

## 2. Hệ $Ax = b$, hạng và bốn không gian con

| Không gian | Nằm trong | Số chiều |
|---|---|---|
| Không gian cột $C(A)$ | $\mathbb{R}^m$ | $r$ |
| Không gian hàng $C(A^T)$ | $\mathbb{R}^n$ | $r$ |
| Không gian không $N(A)$ | $\mathbb{R}^n$ | $n - r$ |
| Không gian không trái $N(A^T)$ | $\mathbb{R}^m$ | $m - r$ |

- $Ax = b$ có nghiệm khi và chỉ khi $b \in C(A)$. Nghiệm duy nhất khi có thêm $N(A) = 0$, tức $r = n$.
- $C(A^T) \perp N(A)$ và $C(A) \perp N(A^T)$.
- Trong ước lượng, hướng thuộc $N(A)$ là hướng **không quan sát được**: thay đổi $x$ theo hướng đó không làm đổi phép đo.

## 3. Trị riêng và vector riêng

$$
A v = \lambda v, \qquad \det(A - \lambda I) = 0
$$

![Vector riêng giữ nguyên phương khi nhân với A](images/la-eigen.svg)

*Vòng tròn đơn vị biến thành elip. Hai vector riêng chỉ dài ra theo λ, còn vector x bất kỳ bị đổi hướng.*

| Tính chất | Nội dung |
|---|---|
| Kiểm tra nhanh | $\sum \lambda_i = \mathrm{tr}(A)$ và $\prod \lambda_i = \det(A)$ |
| $A$ đối xứng thực | $A = Q \Lambda Q^T$: trị riêng thực, vector riêng trực giao |
| Lũy thừa | $A^k = V \Lambda^k V^{-1}$ khi $A$ chéo hóa được |
| Ổn định rời rạc $x_{k+1} = A x_k$ | Mọi $\lvert\lambda_i\rvert < 1$ |
| Ổn định liên tục $\dot{x} = A x$ | Mọi $\mathrm{Re}(\lambda_i) < 0$ |

**Ma trận xác định dương (SPD).** $A = A^T$ và $x^T A x > 0$ với mọi $x \neq 0$. Tương đương: mọi $\lambda_i > 0$, hoặc phân rã Cholesky $A = LL^T$ tồn tại với đường chéo dương. Hiệp phương sai luôn nửa xác định dương; Hessian xác định dương tại điểm dừng cho biết đó là cực tiểu địa phương.

## 4. SVD

$$
A = U \Sigma V^T = \sum_{i=1}^{r} \sigma_i u_i v_i^T, \qquad \sigma_1 \ge \sigma_2 \ge \dots \ge \sigma_r > 0
$$

![SVD gồm ba bước xoay, co giãn, xoay](images/la-svd.svg)

*Mọi ma trận đều là: xoay (hoặc phản xạ), co giãn theo trục, rồi xoay (hoặc phản xạ).*

| Ứng dụng | Cách dùng |
|---|---|
| Xấp xỉ hạng $k$ tốt nhất (Eckart–Young) | Giữ $k$ giá trị kỳ dị lớn nhất |
| Nghịch đảo giả | $A^+ = V \Sigma^+ U^T$, chỉ nghịch đảo các $\sigma_i$ đủ lớn |
| Nghiệm của $Ah = 0$ với $\lVert h\rVert = 1$ | Cột cuối của $V$ (homography, ma trận cơ bản) |
| Ma trận quay gần $M$ nhất | $R = U \cdot \mathrm{diag}(1, 1, \det(UV^T)) \cdot V^T$ |
| PCA | SVD của dữ liệu đã trừ trung bình; phương sai theo trục $i$ là $\sigma_i^2/(n-1)$ |

Quan hệ với trị riêng: $\sigma_i^2$ là trị riêng của $A^T A$.

## 5. Bình phương tối thiểu

$$
\hat{x} = \mathrm{argmin}_x \lVert Ax - b \rVert^2 \quad\Rightarrow\quad A^T A \hat{x} = A^T b
$$

![Nghiệm bình phương tối thiểu là hình chiếu của b](images/la-projection.svg)

*Ax̂ là điểm trong không gian cột gần b nhất, nên sai số vuông góc với không gian cột.*

| Biến thể | Nghiệm |
|---|---|
| Có trọng số $W = \Sigma^{-1}$ | $(A^T W A)\hat{x} = A^T W b$ |
| Ridge / Tikhonov | $(A^T A + \lambda I)\hat{x} = A^T b$ |
| Thiếu phương trình, chuẩn nhỏ nhất | $\hat{x} = A^T (A A^T)^{-1} b$ khi $A$ đủ hạng hàng |

**Ví dụ số.** Khớp $y = c + dt$ qua (0; 1), (1; 2), (2; 2). Ta có $A^TA = [3, 3; 3, 5]$, $A^Tb = [5; 6]$, suy ra c = 7/6 ≈ 1,167 và d = 0,5. Phần dư là (−1/6; 1/3; −1/6), tổng bằng 0 như mong đợi.

## 6. Chọn phân rã nào

| Phân rã | Điều kiện | Chi phí (flop) | Dùng khi |
|---|---|---|---|
| LU, $PA = LU$ | Vuông, khả nghịch | $\frac{2}{3}n^3$ | Giải hệ vuông tổng quát |
| Cholesky, $A = LL^T$ | SPD | $\frac{1}{3}n^3$ | Hiệp phương sai, normal equations |
| QR, $A = QR$ | $m \ge n$ | $2mn^2 - \frac{2}{3}n^3$ | Bình phương tối thiểu, cân bằng tốc độ và độ chính xác |
| Trị riêng, $A = Q\Lambda Q^T$ | Đối xứng | $O(n^3)$ | PCA, phân tích elip hiệp phương sai |
| SVD | Mọi ma trận | $O(mn^2)$, hằng số lớn hơn | Gần suy biến, cần biết hạng |

## 7. Chuẩn và số điều kiện

| Chuẩn | Công thức |
|---|---|
| Vector 1, 2, ∞ | $\sum \lvert x_i\rvert$, $\sqrt{\sum x_i^2}$, $\max \lvert x_i\rvert$ |
| Frobenius | $\lVert A\rVert_F = \sqrt{\sum_{ij} A_{ij}^2} = \sqrt{\sum \sigma_i^2}$ |
| Phổ | $\lVert A\rVert_2 = \sigma_{\max}$ |
| Mahalanobis | $\lVert e\rVert_\Sigma = \sqrt{e^T \Sigma^{-1} e}$ |

$$
\kappa(A) = \frac{\sigma_{\max}}{\sigma_{\min}}, \qquad \kappa(A^T A) = \kappa(A)^2
$$

Quy tắc ước lượng: giải hệ mất khoảng $\log_{10}\kappa$ chữ số có nghĩa. Kiểu `double` có khoảng 16 chữ số, `float` khoảng 7.

## 8. Lỗi hay gặp

- **Tính `inv(A) @ b`.** Dùng `np.linalg.solve(A, b)` hoặc `np.linalg.lstsq(A, b, rcond=None)`: nhanh và chính xác hơn.
- **Dùng normal equations khi ma trận xấu.** Số điều kiện bị bình phương; chuyển sang QR hoặc SVD.
- **Coi phép nhân ma trận có tính giao hoán.** Nói chung $AB \neq BA$.
- **So sánh định thức với 0 để kiểm tra suy biến.** Định thức phụ thuộc thang đo; hãy xem $\sigma_{\min}/\sigma_{\max}$.
- **Nhầm layout bộ nhớ.** NumPy mặc định theo hàng, Eigen mặc định theo cột.

## Nguồn

1. G. Strang, *MIT 18.06 Linear Algebra*, MIT OpenCourseWare: <https://ocw.mit.edu/courses/18-06-linear-algebra-spring-2010/>. Mục 1–5.
2. M. P. Deisenroth, A. A. Faisal, C. S. Ong, *Mathematics for Machine Learning*, Cambridge University Press, 2020, chương 2–4: <https://mml-book.github.io/>.
3. S. Boyd, L. Vandenberghe, *Introduction to Applied Linear Algebra*, Cambridge University Press, 2018: <https://web.stanford.edu/~boyd/vmls/>. Bình phương tối thiểu.
4. G. H. Golub, C. F. Van Loan, *Matrix Computations*, 4th ed., Johns Hopkins University Press, 2013. Chi phí phân rã, số điều kiện.
5. K. B. Petersen, M. S. Pedersen, *The Matrix Cookbook*, 2012: <https://www.math.uwaterloo.ca/~hwolkowi/matrixcookbook.pdf>.
