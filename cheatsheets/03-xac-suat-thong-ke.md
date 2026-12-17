# 03. Xác suất thống kê

> **Dùng nhiều ở:** Computer Vision ([1.3](https://github.com/namlp198/computer-vision-master-curriculum/blob/main/01-math/lessons/1.3-probability-va-statistics.md)), SLAM & Nav2 ([0.3](https://github.com/namlp198/slam-nav2-master-curriculum/blob/main/00-foundations/lessons/0.3-xac-suat-va-uoc-luong.md)), AI Engineering (M01, M07), Embedded (nhiễu cảm biến), Network (đo hiệu năng).

## 1. Quy tắc xác suất

| Quy tắc | Công thức |
|---|---|
| Cộng | $P(A \cup B) = P(A) + P(B) - P(A \cap B)$ |
| Có điều kiện | $P(A \mid B) = P(A \cap B)/P(B)$ |
| Xác suất toàn phần | $P(A) = \sum_i P(A \mid B_i) P(B_i)$ |
| Độc lập | $P(A \cap B) = P(A) P(B)$ |
| Ít nhất một lần trong $n$ lần độc lập | $1 - (1-p)^n$ |

**Định lý Bayes:**

$$
P(\theta \mid z) = \frac{P(z \mid \theta) P(\theta)}{P(z)} \propto \text{khả năng} \times \text{tiên nghiệm}
$$

**Ví dụ số.** Lỗi xuất hiện ở 1% sản phẩm. Bộ phát hiện có độ nhạy 95% và báo nhầm 5%. Khi có báo động, xác suất sản phẩm thật sự lỗi là 0,0095/(0,0095 + 0,0495) ≈ 16%, không phải 95%.

## 2. Kỳ vọng, phương sai, hiệp phương sai

| Đại lượng | Công thức |
|---|---|
| Kỳ vọng | $\mathbb{E}[X] = \sum x p(x)$ hoặc $\int x p(x) dx$ |
| Phương sai | $\mathrm{Var}(X) = \mathbb{E}[X^2] - \mathbb{E}[X]^2$ |
| Biến đổi tuyến tính | $\mathrm{Var}(aX + b) = a^2 \mathrm{Var}(X)$ |
| Tổng | $\mathrm{Var}(X+Y) = \mathrm{Var}(X) + \mathrm{Var}(Y) + 2\mathrm{Cov}(X,Y)$ |
| Tương quan | $\rho = \mathrm{Cov}(X,Y)/(\sigma_X \sigma_Y)$, nằm trong $[-1, 1]$ |
| Vector, $y = Ax + b$ | $\Sigma_y = A \Sigma_x A^T$ |
| Phi tuyến, $y = f(x)$ | $\Sigma_y \approx J \Sigma_x J^T$ (xấp xỉ bậc nhất) |

![Hình dạng elip hiệp phương sai theo tương quan](images/st-covariance.svg)

*Trục elip là vector riêng của Σ; độ dài nửa trục tỉ lệ với căn bậc hai của trị riêng.*

## 3. Phân phối hay gặp

![Nhị thức, Poisson và mũ](images/st-distributions.svg)

| Phân phối | Hàm xác suất / mật độ | Kỳ vọng | Phương sai | Dùng cho |
|---|---|---|---|---|
| Bernoulli | $p^x(1-p)^{1-x}$ | $p$ | $p(1-p)$ | Đúng/sai |
| Nhị thức | $\binom{n}{k}p^k(1-p)^{n-k}$ | $np$ | $np(1-p)$ | Số gói mất trong $n$ gói |
| Poisson | $\lambda^k e^{-\lambda}/k!$ | $\lambda$ | $\lambda$ | Số sự kiện trong một khoảng, nhiễu photon |
| Hình học | $(1-p)^{k-1}p$ | $1/p$ | $(1-p)/p^2$ | Số lần thử tới khi thành công |
| Đều $[a, b]$ | $1/(b-a)$ | $(a+b)/2$ | $(b-a)^2/12$ | Sai số lượng tử hóa |
| Mũ | $\lambda e^{-\lambda x}$ | $1/\lambda$ | $1/\lambda^2$ | Thời gian giữa hai sự kiện |
| Chuẩn | xem dưới | $\mu$ | $\sigma^2$ | Tổng của nhiều nhiễu nhỏ |
| $\chi^2_k$ | | $k$ | $2k$ | Tổng bình phương $k$ biến chuẩn tắc |

$$
\mathcal{N}(x; \mu, \Sigma) = \frac{1}{\sqrt{(2\pi)^n \det\Sigma}} \exp\left(-\frac{1}{2}(x-\mu)^T \Sigma^{-1} (x-\mu)\right)
$$

![Quy tắc 68-95-99,7](images/st-normal.svg)

*Quy tắc này chỉ đúng cho một chiều. Trong 2D, vùng 1σ chỉ chứa khoảng 39,3% xác suất.*

## 4. Hợp nhất hai ước lượng chuẩn

$$
\sigma^2 = \left(\frac{1}{\sigma_1^2} + \frac{1}{\sigma_2^2}\right)^{-1}, \qquad \mu = \sigma^2\left(\frac{\mu_1}{\sigma_1^2} + \frac{\mu_2}{\sigma_2^2}\right)
$$

![Tiên nghiệm nhân khả năng cho hậu nghiệm hẹp hơn](images/st-bayes.svg)

*Hai nguồn độc lập: kết quả luôn chắc chắn hơn từng nguồn và nằm gần nguồn chính xác hơn.*

## 5. Ước lượng tham số

| Phương pháp | Định nghĩa | Ghi chú |
|---|---|---|
| MLE | $\mathrm{argmax}_\theta \sum_i \ln p(z_i \mid \theta)$ | Nhiễu chuẩn → bình phương tối thiểu |
| MAP | $\mathrm{argmax}_\theta [\ln p(z \mid \theta) + \ln p(\theta)]$ | Tiên nghiệm chuẩn → hiệu chỉnh L2 |
| Trung bình mẫu | $\bar{x} = \frac{1}{n}\sum x_i$ | Sai số chuẩn $s/\sqrt{n}$ |
| Phương sai mẫu | $s^2 = \frac{1}{n-1}\sum (x_i - \bar{x})^2$ | Chia $n-1$ để không chệch |
| Bền với outlier | Trung vị; $\hat{\sigma} = 1{,}4826 \cdot \mathrm{MAD}$ | Hệ số đúng cho phân phối chuẩn |

**Luật số lớn:** $\bar{x} \to \mu$ khi $n \to \infty$. **Định lý giới hạn trung tâm:** $\bar{x}$ gần với $\mathcal{N}(\mu, \sigma^2/n)$ khi $n$ lớn, nếu phương sai hữu hạn. Muốn giảm sai số 2 lần cần gấp 4 lần số mẫu độc lập.

## 6. Khoảng tin cậy và kiểm định

| Bài toán | Công thức |
|---|---|
| Kỳ vọng, chưa biết $\sigma$ | $\bar{x} \pm t_{n-1, 1-\alpha/2} \dfrac{s}{\sqrt{n}}$ |
| Tỉ lệ (Wilson) | $\dfrac{\hat{p} + \frac{z^2}{2n} \pm z\sqrt{\frac{\hat{p}(1-\hat{p})}{n} + \frac{z^2}{4n^2}}}{1 + z^2/n}$ |
| So hai trung bình độc lập (Welch) | $t = \dfrac{\bar{x}_1 - \bar{x}_2}{\sqrt{s_1^2/n_1 + s_2^2/n_2}}$ |
| So hai hệ trên cùng mẫu | Kiểm định t ghép cặp, hoặc bootstrap theo cặp |

- **Trung bình.** n = 25, trung bình 10,2, s = 0,5: khoảng tin cậy 95% là 10,2 ± 2,064 · 0,5/5 = 10,2 ± 0,21.
- **Tỉ lệ.** Mô hình đúng 45/50 câu: khoảng Wilson 95% là [78,6%; 95,7%]. Với 50 mẫu chưa thể kết luận mô hình 90% tốt hơn mô hình 85%.

| | $H_0$ đúng | $H_0$ sai |
|---|---|---|
| Bác bỏ $H_0$ | Sai lầm loại I, xác suất $\alpha$ | Đúng, lực kiểm định $1-\beta$ |
| Không bác bỏ $H_0$ | Đúng | Sai lầm loại II, xác suất $\beta$ |

**p-value** là xác suất thấy dữ liệu lệch ít nhất như vậy *nếu* $H_0$ đúng. Nó không phải xác suất $H_0$ đúng.

## 7. Bảng tra nhanh

| Mức tin cậy | $z$ hai phía | $\chi^2_1$ | $\chi^2_2$ | $\chi^2_3$ | $\chi^2_6$ |
|---|---|---|---|---|---|
| 90% | 1,645 | 2,71 | 4,61 | 6,25 | 10,64 |
| 95% | 1,960 | 3,84 | 5,99 | 7,81 | 12,59 |
| 99% | 2,576 | 6,63 | 9,21 | 11,34 | 16,81 |

Dùng cột $\chi^2_k$ làm ngưỡng loại phép đo (gating) theo khoảng cách Mahalanobis bình phương, $k$ là số chiều phép đo.

## 8. Lỗi hay gặp

- **Quên tỉ lệ nền** khi diễn giải độ chính xác của bộ phát hiện (xem ví dụ Bayes).
- **Coi các mẫu liên tiếp là độc lập.** Nhiễu có tương quan thời gian làm sai số thực lớn hơn $s/\sqrt{n}$.
- **Cho rằng không tương quan là độc lập.** Chỉ đúng khi các biến có phân phối chuẩn đồng thời.
- **Báo trung bình cho độ trễ.** Phân phối lệch phải; hãy báo p50, p95, p99 và giá trị lớn nhất.
- **Thử nhiều chỉ số rồi chọn p < 0,05.** Với 20 phép thử độc lập, xác suất có ít nhất một kết quả giả là khoảng 64%.

## Nguồn

1. J. Orloff, J. Bloom, *MIT 18.05 Introduction to Probability and Statistics*, MIT OpenCourseWare: <https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/>. Mục 1–6.
2. NIST/SEMATECH, *e-Handbook of Statistical Methods*: <https://www.itl.nist.gov/div898/handbook/>. Khoảng tin cậy, kiểm định, bảng tra.
3. J. K. Blitzstein, J. Hwang, *Introduction to Probability* (Harvard Stat 110): <https://projects.iq.harvard.edu/stat110>. Phân phối, Bayes.
4. L. Wasserman, *All of Statistics*, Springer, 2004. MLE, kiểm định, bootstrap.
5. T. D. Barfoot, *State Estimation for Robotics*, 2nd ed., Cambridge University Press, 2024, chương 2. Phân phối chuẩn nhiều chiều.
