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

**Vector trong 3D.** Tích có hướng $a \times b$ vuông góc với cả hai, độ dài $\lVert a\rVert\lVert b\rVert\sin\theta$ bằng diện tích hình bình hành. Viết dưới dạng ma trận phản đối xứng:

$$
a \times b = [a]_\times b, \qquad [a]_\times = \begin{bmatrix} 0 & -a_3 & a_2 \\ a_3 & 0 & -a_1 \\ -a_2 & a_1 & 0 \end{bmatrix}
$$

**Độ tương tự cosine** $\cos\theta = x^Ty/(\lVert x\rVert\lVert y\rVert)$ chỉ so hướng, dùng cho embedding. Với vector đã chuẩn hóa, $\lVert x - y\rVert^2 = 2 - 2\cos\theta$ nên xếp hạng theo cosine hay theo khoảng cách cho cùng kết quả.

| Bất đẳng thức | Công thức |
|---|---|
| Cauchy–Schwarz | $\lvert x^Ty\rvert \le \lVert x\rVert\lVert y\rVert$ |
| Tam giác | $\lVert x + y\rVert \le \lVert x\rVert + \lVert y\rVert$ |
| Chuẩn của tích | $\lVert AB\rVert \le \lVert A\rVert\lVert B\rVert$ |

**Bốn cách nhìn $AB$.** Từng phần tử: hàng nhân cột. Từng cột: cột $j$ của $AB$ là $A$ nhân cột $j$ của $B$. Từng hàng: hàng $i$ của $AB$ là tổ hợp các hàng của $B$. Tổng hạng 1: $AB = \sum_k a_k b_k^T$ với $a_k$ là cột của $A$, $b_k^T$ là hàng của $B$; đây là cách nhìn dẫn tới SVD (Singular Value Decomposition).

Ma trận 2×2 có nghịch đảo khi $ad - bc \neq 0$:

$$
A = \begin{bmatrix} a & b \\ c & d \end{bmatrix} \quad\Rightarrow\quad A^{-1} = \frac{1}{ad - bc} \begin{bmatrix} d & -b \\ -c & a \end{bmatrix}
$$

## 2. Hệ $Ax = b$, hạng và bốn không gian con

| Khái niệm | Định nghĩa |
|---|---|
| Tổ hợp tuyến tính, bao tuyến tính | $\sum c_i v_i$; tập mọi tổ hợp như vậy |
| Độc lập tuyến tính | $\sum c_i v_i = 0$ chỉ khi mọi $c_i = 0$ |
| Cơ sở | Bộ vector độc lập sinh ra cả không gian; số vector là số chiều |
| Hạng $r$ | Số cột độc lập, bằng số hàng độc lập, bằng số pivot |

**Khử Gauss.** Trừ bội của hàng trên khỏi hàng dưới để về dạng bậc thang, rồi thế ngược. **Ví dụ:** $x + 2y + z = 2$ và $2x + 4y + 3z = 5$. Lấy hàng 2 trừ 2 lần hàng 1 được $z = 1$, suy ra $x + 2y = 1$. Biến $y$ tự do, nên

$$
\begin{bmatrix} x \\ y \\ z \end{bmatrix} = \begin{bmatrix} 1 \\ 0 \\ 1 \end{bmatrix} + t\begin{bmatrix} -2 \\ 1 \\ 0 \end{bmatrix}
$$

Nghiệm tổng quát luôn là **một nghiệm riêng cộng không gian không**.

| Không gian | Nằm trong | Số chiều |
|---|---|---|
| Không gian cột $C(A)$ | $\mathbb{R}^m$ | $r$ |
| Không gian hàng $C(A^T)$ | $\mathbb{R}^n$ | $r$ |
| Không gian không $N(A)$ | $\mathbb{R}^n$ | $n - r$ |
| Không gian không trái $N(A^T)$ | $\mathbb{R}^m$ | $m - r$ |

- $Ax = b$ có nghiệm khi và chỉ khi $b \in C(A)$. Nghiệm duy nhất khi có thêm $N(A) = 0$, tức $r = n$.
- $C(A^T) \perp N(A)$ và $C(A) \perp N(A^T)$.
- Hạng–số chiều: $r + \dim N(A) = n$. Ngoài ra $\mathrm{rank}(AB) \le \min(\mathrm{rank} A, \mathrm{rank} B)$ và $\mathrm{rank}(A^TA) = \mathrm{rank}(A)$.
- Trong ước lượng, hướng thuộc $N(A)$ là hướng **không quan sát được**: thay đổi $x$ theo hướng đó không làm đổi phép đo.

| Hình dạng $A$ (đủ hạng) | Số nghiệm | Cách xử lý |
|---|---|---|
| Vuông, $m = n$ | Đúng một | LU (Lower–Upper decomposition) |
| Cao, $m > n$ | Thường không có | Bình phương tối thiểu |
| Rộng, $m < n$ | Vô số | Nghiệm chuẩn nhỏ nhất, hoặc thêm hiệu chỉnh |

**Đổi cơ sở.** Nếu cột của $P$ là cơ sở mới viết trong cơ sở cũ thì tọa độ đổi theo $x_{mới} = P^{-1}x$, còn phép biến đổi đổi theo $A_{mới} = P^{-1}AP$. Hai ma trận đồng dạng như vậy có cùng trị riêng, vết và định thức.

## 3. Trực giao, phép chiếu và QR

| Khái niệm | Công thức |
|---|---|
| Chiếu lên $C(A)$ | $P = A(A^TA)^{-1}A^T$ |
| Chiếu khi cột trực chuẩn | $P = QQ^T$ |
| Dấu hiệu của phép chiếu vuông góc | $P^2 = P$ và $P^T = P$; trị riêng chỉ là 0 hoặc 1 |
| Phần vuông góc còn lại | $(I - P)b$ |
| Phản xạ Householder | $H = I - 2uu^T$ với $\lVert u\rVert = 1$ |

**Gram–Schmidt** biến các cột độc lập $a_1, \dots, a_n$ thành cột trực chuẩn:

$$
\tilde{q}_k = a_k - \sum_{j<k} (q_j^T a_k) q_j, \qquad q_k = \tilde{q}_k / \lVert \tilde{q}_k\rVert, \qquad A = QR, \quad R_{jk} = q_j^T a_k
$$

**Ví dụ số.** $a_1 = (3; 4)$, $a_2 = (1; 2)$. Ta có $q_1 = (0{,}6; 0{,}8)$, $R_{12} = q_1^Ta_2 = 2{,}2$. Phần còn lại $a_2 - 2{,}2 q_1 = (-0{,}32; 0{,}24)$ dài 0,4, nên $q_2 = (-0{,}8; 0{,}6)$ và $R = \begin{bmatrix} 5 & 2{,}2 \\ 0 & 0{,}4 \end{bmatrix}$. Kiểm tra: $\lvert\det R\rvert = 2 = \lvert\det A\rvert$.

Trong máy tính, Gram–Schmidt cổ điển mất trực giao khi các cột gần song song; thư viện dùng Householder. Phép quay Givens chỉ động tới hai hàng mỗi lần, hợp với ma trận thưa và cập nhật dần.

## 4. Trị riêng và vector riêng

$$
A v = \lambda v, \qquad \det(A - \lambda I) = 0
$$

![Vector riêng giữ nguyên phương khi nhân với A](images/la-eigen.svg)

*Vòng tròn đơn vị biến thành elip. Hai vector riêng chỉ dài ra theo λ, còn vector x bất kỳ bị đổi hướng.*

**Ví dụ số (ứng với hình).** $A = [2, 1; 1, 2]$: $\det(A - \lambda I) = (2-\lambda)^2 - 1 = 0$ cho λ = 3 và 1, với vector riêng $(1; 1)/\sqrt{2}$ và $(1; -1)/\sqrt{2}$. Vết 4 = 3 + 1, định thức 3 = 3 · 1.

| Tính chất | Nội dung |
|---|---|
| Kiểm tra nhanh | $\sum \lambda_i = \mathrm{tr}(A)$ và $\prod \lambda_i = \det(A)$ |
| $A$ đối xứng thực | $A = Q \Lambda Q^T$: trị riêng thực, vector riêng trực giao |
| Lũy thừa | $A^k = V \Lambda^k V^{-1}$ khi $A$ chéo hóa được |
| Dịch và nghịch đảo | $A + cI$ có trị riêng $\lambda_i + c$; $A^{-1}$ có trị riêng $1/\lambda_i$ |
| Trị riêng phức | Đi theo cặp liên hợp $re^{\pm i\theta}$: mỗi bước vừa quay góc $\theta$ vừa nhân $r$ |
| Không chéo hóa được | Thiếu vector riêng độc lập, ví dụ $[1, 1; 0, 1]$ |
| Mũ ma trận | $e^{At} = V e^{\Lambda t} V^{-1}$, dùng để rời rạc hóa $\dot{x} = Ax$ |
| Thương Rayleigh, $A$ đối xứng | $\lambda_{\min} \le \dfrac{x^TAx}{x^Tx} \le \lambda_{\max}$ |
| Ổn định rời rạc $x_{k+1} = A x_k$ | Mọi $\lvert\lambda_i\rvert < 1$ |
| Ổn định liên tục $\dot{x} = A x$ | Mọi $\mathrm{Re}(\lambda_i) < 0$ |

**Lặp lũy thừa** tìm trị riêng trội: lặp $x \leftarrow Ax/\lVert Ax\rVert$. Từ $x = (1; 0)$ với ma trận trên, thương Rayleigh lần lượt là 2,8; 2,976; 2,997; 2,9997, tiến tới 3. Tốc độ hội tụ phụ thuộc $\lvert\lambda_2/\lambda_1\rvert$. Đây là ý tưởng của PageRank.

## 5. Dạng toàn phương và ma trận xác định dương

![Ba dạng toàn phương theo dấu trị riêng](images/la-quadratic.svg)

*Dấu của trị riêng quyết định hình dạng của $x^TAx$: cái bát, máng hoặc yên ngựa.*

**SPD (Symmetric Positive Definite):** $A = A^T$ và $x^TAx > 0$ với mọi $x \neq 0$. Các điều kiện tương đương:

- mọi trị riêng $\lambda_i > 0$;
- mọi định thức con chính góc trên trái dương (Sylvester);
- phân rã Cholesky $A = LL^T$ tồn tại với đường chéo dương. Đây là cách kiểm tra nhanh nhất trên máy.

Hiệp phương sai luôn nửa xác định dương. Hessian xác định dương tại điểm dừng cho biết đó là cực tiểu địa phương. Elip $x^TA^{-1}x = c$ có trục là vector riêng của $A$ và nửa trục dài $\sqrt{c\lambda_i}$.

**Ví dụ Cholesky.** $A = [4, 2; 2, 5]$: $L_{11} = 2$, $L_{21} = 2/2 = 1$, $L_{22} = \sqrt{5 - 1} = 2$, nên $L = [2, 0; 1, 2]$.

| Dùng $L$ để | Cách làm |
|---|---|
| Giải $Ax = b$ | Giải $Ly = b$, rồi $L^Tx = y$ |
| Tính $\ln\det A$ không tràn số | $2\sum \ln L_{ii}$ |
| Sinh mẫu $\mathcal{N}(\mu, \Sigma)$ | $x = \mu + Lz$ với $\Sigma = LL^T$, $z \sim \mathcal{N}(0, I)$ |
| Làm trắng phần dư | $\tilde{e} = L^{-1}e$, khi đó $\lVert\tilde{e}\rVert^2 = e^T\Sigma^{-1}e$ |

## 6. SVD và PCA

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
| PCA (Principal Component Analysis) | SVD của dữ liệu đã trừ trung bình; phương sai theo trục $i$ là $\sigma_i^2/(n-1)$ |

**Liên hệ.** $\sigma_i^2$ là trị riêng của $A^TA$ và của $AA^T$. Số $\sigma_i$ khác 0 là hạng. Các cột $u_1..u_r$ là cơ sở trực chuẩn của $C(A)$; các cột $v_{r+1}..v_n$ là cơ sở của $N(A)$.

**Xấp xỉ hạng thấp.** Bỏ các $\sigma_i$ nhỏ gây sai số $\lVert A - A_k\rVert_F = \sqrt{\sigma_{k+1}^2 + \dots + \sigma_r^2}$. Với σ = 10; 5; 1; 0,5, giữ $k = 2$ đã chứa 125/126,25 ≈ 99% năng lượng. Ma trận $m \times n$ khi đó chỉ cần $k(m + n)$ số thay vì $mn$; LoRA (Low-Rank Adaptation) dựa trên cùng ý tưởng.

**PCA từng bước:** (1) trừ trung bình từng cột; (2) chia độ lệch chuẩn nếu các cột khác đơn vị; (3) SVD $X = U\Sigma V^T$; (4) cột của $V$ là các trục chính; (5) tọa độ mới là $XV_k$; (6) tỉ lệ phương sai giữ lại là $\sum_{i \le k}\sigma_i^2/\sum_i\sigma_i^2$.

![PCA trên năm điểm](images/la-pca.svg)

**Ví dụ số (ứng với hình).** Năm điểm (1; 1), (2; 3), (3; 2), (4; 5), (5; 4) có trung bình (3; 3) và hiệp phương sai $\begin{bmatrix} 2{,}5 & 2 \\ 2 & 2{,}5 \end{bmatrix}$. Trị riêng là 4,5 và 0,5, nên trục $(1; 1)/\sqrt{2}$ giữ 4,5/5 = 90% phương sai. PCA cho độ dốc 1 vì tối thiểu khoảng cách **vuông góc**; hồi quy $y$ theo $x$ cho độ dốc 0,8 vì tối thiểu sai số **theo chiều dọc**.

## 7. Bình phương tối thiểu

$$
\hat{x} = \mathrm{argmin}_x \lVert Ax - b \rVert^2 \quad\Rightarrow\quad A^T A \hat{x} = A^T b
$$

![Nghiệm bình phương tối thiểu là hình chiếu của b](images/la-projection.svg)

*Ax̂ là điểm trong không gian cột gần b nhất, nên sai số vuông góc với không gian cột.*

| Biến thể | Nghiệm |
|---|---|
| Có trọng số $W = \Sigma^{-1}$ | $(A^T W A)\hat{x} = A^T W b$ |
| Ridge / Tikhonov | $(A^T A + \lambda I)\hat{x} = A^T b$ |
| Qua QR | $R\hat{x} = Q^Tb$, không cần lập $A^TA$ |
| Qua SVD | $\hat{x} = V\Sigma^+U^Tb$, dùng được cả khi thiếu hạng |
| Thiếu phương trình, chuẩn nhỏ nhất | $\hat{x} = A^T (A A^T)^{-1} b$ khi $A$ đủ hạng hàng |

**Ví dụ số.** Khớp $y = c + dt$ qua (0; 1), (1; 2), (2; 2). Ta có $A^TA = [3, 3; 3, 5]$, $A^Tb = [5; 6]$, suy ra c = 7/6 ≈ 1,167 và d = 0,5. Phần dư là (−1/6; 1/3; −1/6), tổng bằng 0 như mong đợi. Thêm ridge với λ = 1 cho cả hai hệ số: c = 0,8 và d = 0,6; nghiệm bị kéo về 0, đổi lại ít nhạy với nhiễu.

**Độ bất định của nghiệm.** Nếu nhiễu của $b$ độc lập với phương sai $\sigma^2$ thì $\mathrm{Cov}(\hat{x}) = \sigma^2(A^TA)^{-1}$, ước lượng $\hat{\sigma}^2 = \lVert b - A\hat{x}\rVert^2/(m - n)$. Ma trận $A^TA$ (hay $A^TWA$) chính là **ma trận thông tin**: thêm phép đo là cộng thêm thông tin.

**Bình phương tối thiểu đệ quy.** Phép đo mới $(a, b)$ cập nhật nghiệm mà không giải lại từ đầu: $K = Pa/(1 + a^TPa)$, $\hat{x} \leftarrow \hat{x} + K(b - a^T\hat{x})$, $P \leftarrow P - Ka^TP$, với $P = (A^TA)^{-1}$. Đây là lọc Kalman cho trạng thái đứng yên.

## 8. Ma trận khối và phần bù Schur

$$
M = \begin{bmatrix} A & B \\ C & D \end{bmatrix}, \qquad S = A - BD^{-1}C, \qquad \det M = \det D \cdot \det S
$$

Khử khối dưới của $M[x; y] = [f; g]$: giải $Sx = f - BD^{-1}g$ rồi $y = D^{-1}(g - Cx)$. Có lợi khi $D$ dễ nghịch đảo, ví dụ chéo khối.

| Dùng ở đâu | $D$ là gì | Kết quả |
|---|---|---|
| Bundle adjustment (bản 08) | Khối các điểm 3D, chéo khối 3 × 3 | Hệ nhỏ chỉ còn các camera |
| Loại biến khỏi factor graph | Thông tin của trạng thái cũ | Tiên nghiệm cho trạng thái còn lại |
| Phân phối chuẩn có điều kiện (bản 03) | Hiệp phương sai của biến đã biết | Hiệp phương sai có điều kiện |

**Công thức Woodbury** đổi nghịch đảo lớn thành nghịch đảo nhỏ:

$$
(A + UCV)^{-1} = A^{-1} - A^{-1}U(C^{-1} + VA^{-1}U)^{-1}VA^{-1}
$$

Nếu trạng thái có 100 chiều và phép đo có 3 chiều, dạng này chỉ cần nghịch đảo ma trận 3 × 3. Đó là lý do có hai dạng tương đương của độ lợi Kalman: $K = PH^T(HPH^T + R)^{-1} = (P^{-1} + H^TR^{-1}H)^{-1}H^TR^{-1}$.

**Kronecker và vec.** $\mathrm{vec}(AXB) = (B^T \otimes A)\mathrm{vec}(X)$ chuyển phương trình ma trận (tay–mắt $AX = XB$, Lyapunov) về hệ tuyến tính thường, với vec xếp theo cột.

## 9. Chọn phân rã nào

| Phân rã | Điều kiện | Chi phí (flop) | Dùng khi |
|---|---|---|---|
| LU, $PA = LU$ | Vuông, khả nghịch | $\frac{2}{3}n^3$ | Giải hệ vuông tổng quát |
| Cholesky, $A = LL^T$ | SPD | $\frac{1}{3}n^3$ | Hiệp phương sai, normal equations |
| QR, $A = QR$ | $m \ge n$ | $2mn^2 - \frac{2}{3}n^3$ | Bình phương tối thiểu, cân bằng tốc độ và độ chính xác |
| Trị riêng, $A = Q\Lambda Q^T$ | Đối xứng | $O(n^3)$ | PCA, phân tích elip hiệp phương sai |
| SVD | Mọi ma trận | $O(mn^2)$, hằng số lớn hơn | Gần suy biến, cần biết hạng |

**Ma trận thưa.** Hệ từ SLAM (Simultaneous Localization and Mapping) và bundle adjustment có trên 99% phần tử bằng 0. Lưu dạng CSR/CSC (Compressed Sparse Row / Compressed Sparse Column), dùng Cholesky thưa, và **sắp lại thứ tự biến** (AMD (Approximate Minimum Degree), COLAMD (Column Approximate Minimum Degree)) để giảm phần tử mới phát sinh khi phân rã. Hệ rất lớn thì dùng gradient liên hợp có tiền xử lý, chỉ cần phép nhân $Ax$.

**Trong code:**

| Việc | NumPy (Numerical Python) | Eigen (C++) |
|---|---|---|
| Giải hệ vuông | `np.linalg.solve(A, b)` | `A.partialPivLu().solve(b)` |
| Hệ SPD | `scipy.linalg.cho_solve(cho_factor(A), b)` | `A.llt().solve(b)` hoặc `A.ldlt()` |
| Bình phương tối thiểu | `np.linalg.lstsq(A, b, rcond=None)` | `A.colPivHouseholderQr().solve(b)` |
| Trị riêng, đối xứng | `np.linalg.eigh(A)`, thứ tự tăng dần | `SelfAdjointEigenSolver`, tăng dần |
| SVD | `np.linalg.svd(A, full_matrices=False)`, trả về $V^T$ | `JacobiSVD`, trả về $V$ |
| Nhân theo lô | `np.einsum("bij,bj->bi", A, x)` | vòng lặp |

## 10. Chuẩn và số điều kiện

| Chuẩn | Công thức |
|---|---|
| Vector 1, 2, ∞ | $\sum \lvert x_i\rvert$, $\sqrt{\sum x_i^2}$, $\max \lvert x_i\rvert$ |
| Frobenius | $\lVert A\rVert_F = \sqrt{\sum_{ij} A_{ij}^2} = \sqrt{\sum \sigma_i^2}$ |
| Phổ | $\lVert A\rVert_2 = \sigma_{\max}$ |
| Mahalanobis | $\lVert e\rVert_\Sigma = \sqrt{e^T \Sigma^{-1} e}$ |

$$
\kappa(A) = \frac{\sigma_{\max}}{\sigma_{\min}}, \qquad \kappa(A^T A) = \kappa(A)^2
$$

Sai số tương đối của nghiệm bị chặn bởi $\dfrac{\lVert\delta x\rVert}{\lVert x\rVert} \le \kappa(A)\dfrac{\lVert\delta b\rVert}{\lVert b\rVert}$. Giải hệ mất khoảng $\log_{10}\kappa$ chữ số có nghĩa; `double` có khoảng 16 chữ số, `float` khoảng 7.

![Hai đường thẳng gần song song: nghiệm rất nhạy](images/la-conditioning.svg)

**Ví dụ số.** Hệ $x + y = 2$ và $x + 1{,}0001y = 2{,}0001$ có nghiệm (1; 1). Đổi vế phải thứ hai thành 2,0002 thì nghiệm nhảy sang (0; 2). Số điều kiện ở đây khoảng 40 000.

| Cách giảm số điều kiện | Khi nào |
|---|---|
| Chia thang các cột về cùng cỡ | Biến khác đơn vị (mét và radian, pixel và 1) |
| Chuẩn hóa điểm (trọng tâm về 0, khoảng cách trung bình $\sqrt{2}$) | Homography, ma trận cơ bản |
| Thêm $\lambda I$ | Gần thiếu hạng; chấp nhận nghiệm hơi lệch |
| Cắt bỏ $\sigma_i$ nhỏ | Hướng không quan sát được |

## 11. Lỗi hay gặp

- **Tính `inv(A) @ b`.** Dùng `np.linalg.solve(A, b)` hoặc `np.linalg.lstsq(A, b, rcond=None)`: nhanh và chính xác hơn.
- **Dùng normal equations khi ma trận xấu.** Số điều kiện bị bình phương; chuyển sang QR hoặc SVD.
- **Coi phép nhân ma trận có tính giao hoán.** Nói chung $AB \neq BA$.
- **So sánh định thức với 0 để kiểm tra suy biến.** Định thức phụ thuộc thang đo; hãy xem $\sigma_{\min}/\sigma_{\max}$.
- **Dùng `eig` cho ma trận đối xứng.** `eigh` nhanh hơn, cho trị riêng thực và vector trực giao.
- **Quên trừ trung bình trước PCA.** Trục đầu tiên khi đó chỉ hướng về trung bình.
- **Nhầm $V$ với $V^T$.** NumPy trả về $V^T$: vector ứng với σ nhỏ nhất là `Vt[-1]`, không phải `Vt[:, -1]`.
- **Hiệp phương sai mất đối xứng do làm tròn.** Sau mỗi cập nhật đặt $P \leftarrow (P + P^T)/2$.
- **Broadcast ngoài ý muốn.** Mảng `(n,)` trừ mảng `(n, 1)` cho ra `(n, n)` mà không báo lỗi.
- **Nhầm layout bộ nhớ.** NumPy mặc định theo hàng, Eigen mặc định theo cột.

## Nguồn

1. G. Strang, *MIT 18.06 Linear Algebra*, MIT OpenCourseWare: <https://ocw.mit.edu/courses/18-06-linear-algebra-spring-2010/>. Mục 1–7.
2. M. P. Deisenroth, A. A. Faisal, C. S. Ong, *Mathematics for Machine Learning*, Cambridge University Press, 2020, chương 2–4: <https://mml-book.github.io/>.
3. S. Boyd, L. Vandenberghe, *Introduction to Applied Linear Algebra*, Cambridge University Press, 2018: <https://web.stanford.edu/~boyd/vmls/>. Mục 3, 7.
4. G. H. Golub, C. F. Van Loan, *Matrix Computations*, 4th ed., Johns Hopkins University Press, 2013. Mục 3, 9, 10.
5. K. B. Petersen, M. S. Pedersen, *The Matrix Cookbook*, 2012: <https://www.math.uwaterloo.ca/~hwolkowi/matrixcookbook.pdf>. Mục 8.
