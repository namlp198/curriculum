# 03. Xác suất thống kê

> **Dùng nhiều ở:** Computer Vision ([1.3](https://github.com/namlp198/computer-vision-master-curriculum/blob/main/01-math/lessons/1.3-probability-va-statistics.md)), SLAM & Nav2 ([0.3](https://github.com/namlp198/slam-nav2-master-curriculum/blob/main/00-foundations/lessons/0.3-xac-suat-va-uoc-luong.md)), AI Engineering (M01, M07), Embedded (nhiễu cảm biến), Network (đo hiệu năng).

## 1. Quy tắc xác suất

| Đếm | Công thức | Ví dụ |
|---|---|---|
| Hoán vị $n$ phần tử | $n!$ | Thứ tự 5 gói tin: 120 |
| Chọn $k$ từ $n$, có thứ tự | $n!/(n-k)!$ | |
| Chọn $k$ từ $n$, không thứ tự | $\binom{n}{k} = \dfrac{n!}{k!(n-k)!}$ | 4 điểm từ 10 cho RANSAC (RANdom SAmple Consensus): 210 |
| Có hoàn lại, có thứ tự | $n^k$ | ID (Identifier) 11 bit: $2^{11}$ = 2048 |

| Quy tắc | Công thức |
|---|---|
| Cộng | $P(A \cup B) = P(A) + P(B) - P(A \cap B)$ |
| Có điều kiện | $P(A \mid B) = P(A \cap B)/P(B)$ |
| Xác suất toàn phần | $P(A) = \sum_i P(A \mid B_i) P(B_i)$ |
| Quy tắc nhân | $P(A, B, C) = P(A)P(B \mid A)P(C \mid A, B)$ |
| Độc lập | $P(A \cap B) = P(A) P(B)$ |
| Độc lập có điều kiện | $P(A, B \mid C) = P(A \mid C)P(B \mid C)$ |
| Ít nhất một lần trong $n$ lần độc lập | $1 - (1-p)^n$ |

**Định lý Bayes:**

$$
P(\theta \mid z) = \frac{P(z \mid \theta) P(\theta)}{P(z)} \propto \text{khả năng} \times \text{tiên nghiệm}
$$

**Ví dụ số.** Lỗi xuất hiện ở 1% sản phẩm. Bộ phát hiện có độ nhạy 95% và báo nhầm 5%. Khi có báo động, xác suất sản phẩm thật sự lỗi là 0,0095/(0,0095 + 0,0495) ≈ 16%, không phải 95%. Nếu kiểm tra lần hai, độc lập, vẫn báo động thì xác suất tăng lên 78%: hậu nghiệm lần trước là tiên nghiệm lần sau.

**Dạng odds** biến phép nhân thành phép cộng, là nền của bản đồ chiếm dụng (bản 16):

$$
\ln\frac{P(\theta \mid z)}{P(\bar\theta \mid z)} = \ln\frac{P(z \mid \theta)}{P(z \mid \bar\theta)} + \ln\frac{P(\theta)}{P(\bar\theta)}
$$

Trong ví dụ, mỗi báo động nhân odds với 0,95/0,05 = 19: 1/99 → 19/99 → 361/99.

**Trùng ngày sinh.** Với 23 người, xác suất có hai người trùng ngày sinh đã là 50,7%. Tổng quát, trùng ID ngẫu nhiên bắt đầu đáng lo khi số ID cỡ căn bậc hai của không gian ID.

## 2. Biến ngẫu nhiên, kỳ vọng, phương sai

| Khái niệm | Công thức |
|---|---|
| Hàm phân phối CDF (Cumulative Distribution Function) | $F(x) = P(X \le x)$, $P(a < X \le b) = F(b) - F(a)$ |
| Mật độ PDF (Probability Density Function) | $p(x) = F'(x)$; có thể lớn hơn 1, chỉ tích phân bằng 1 |
| Phân vị mức $q$ | $x_q = F^{-1}(q)$; p95 là $q = 0{,}95$ |
| Biên | $p(x) = \int p(x, y) dy$ |
| Có điều kiện | $p(x \mid y) = p(x, y)/p(y)$ |

| Đại lượng | Công thức |
|---|---|
| Kỳ vọng | $\mathbb{E}[X] = \sum x p(x)$ hoặc $\int x p(x) dx$ |
| Phương sai | $\mathrm{Var}(X) = \mathbb{E}[X^2] - \mathbb{E}[X]^2$ |
| Tuyến tính của kỳ vọng | $\mathbb{E}[aX + bY] = a\mathbb{E}[X] + b\mathbb{E}[Y]$, không cần độc lập |
| Kỳ vọng lặp | $\mathbb{E}[X] = \mathbb{E}[\mathbb{E}[X \mid Y]]$ |
| Phương sai toàn phần | $\mathrm{Var}(X) = \mathbb{E}[\mathrm{Var}(X \mid Y)] + \mathrm{Var}(\mathbb{E}[X \mid Y])$ |
| Hiệp phương sai | $\mathrm{Cov}(X, Y) = \mathbb{E}[XY] - \mathbb{E}[X]\mathbb{E}[Y]$ |
| Biến đổi tuyến tính | $\mathrm{Var}(aX + b) = a^2 \mathrm{Var}(X)$ |
| Tổng | $\mathrm{Var}(X+Y) = \mathrm{Var}(X) + \mathrm{Var}(Y) + 2\mathrm{Cov}(X,Y)$ |
| Tương quan | $\rho = \mathrm{Cov}(X,Y)/(\sigma_X \sigma_Y)$, nằm trong $[-1, 1]$ |
| Vector, $y = Ax + b$ | $\Sigma_y = A \Sigma_x A^T$ |
| Phi tuyến, $y = f(x)$ | $\Sigma_y \approx J \Sigma_x J^T$ (xấp xỉ bậc nhất) |

![Hình dạng elip hiệp phương sai theo tương quan](images/st-covariance.svg)

*Trục elip là vector riêng của Σ; độ dài nửa trục tỉ lệ với căn bậc hai của trị riêng.*

**Ví dụ lan truyền sai số.** Công suất $P = UI$ với U = 24 V ± 0,1 và I = 2 A ± 0,02, độc lập: $\sigma_P = \sqrt{(I\sigma_U)^2 + (U\sigma_I)^2} = \sqrt{0{,}2^2 + 0{,}48^2}$ = 0,52 W. Với tích và thương, bình phương **sai số tương đối** cộng lại.

**Đổi biến mật độ.** Với $y = g(x)$ đơn điệu: $p_Y(y) = p_X(g^{-1}(y)) \left\lvert\dfrac{d g^{-1}}{dy}\right\rvert$. Nói chung $\mathbb{E}[g(X)] \ne g(\mathbb{E}[X])$; với $g$ lồi, $\mathbb{E}[g(X)] \ge g(\mathbb{E}[X])$ (Jensen).

| Bất đẳng thức | Nội dung | Cần biết |
|---|---|---|
| Markov | $P(X \ge a) \le \mathbb{E}[X]/a$ | $X \ge 0$ |
| Chebyshev | $P(\lvert X - \mu\rvert \ge k\sigma) \le 1/k^2$ | Phương sai hữu hạn |
| Hoeffding | $P(\lvert\bar{x} - \mu\rvert \ge \epsilon) \le 2e^{-2n\epsilon^2}$ | $X_i \in [0, 1]$, độc lập |

Chebyshev chỉ bảo đảm ít nhất 89% trong 3σ, trong khi phân phối chuẩn cho 99,73%: đừng dùng quy tắc 3σ khi chưa kiểm tra dạng phân phối.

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
| Student $t_\nu$ | đuôi dày hơn chuẩn | 0 ($\nu > 1$) | $\nu/(\nu-2)$ ($\nu > 2$) | Trung bình mẫu nhỏ, nhiễu có outlier |
| Laplace | $\frac{1}{2b}e^{-\lvert x-\mu\rvert/b}$ | $\mu$ | $2b^2$ | Ứng với mất mát L1 |
| Log-chuẩn | $\ln X \sim \mathcal{N}(\mu, \sigma^2)$ | $e^{\mu + \sigma^2/2}$ | $(e^{\sigma^2}-1)e^{2\mu+\sigma^2}$ | Độ trễ, kích thước tệp |
| Gamma$(k, \theta)$ | $\propto x^{k-1}e^{-x/\theta}$ | $k\theta$ | $k\theta^2$ | Tổng $k$ thời gian chờ mũ |
| Beta$(a, b)$ | $\propto x^{a-1}(1-x)^{b-1}$ | $\dfrac{a}{a+b}$ | $\dfrac{ab}{(a+b)^2(a+b+1)}$ | Xác suất chưa biết |
| Rayleigh$(\sigma)$ | $\frac{x}{\sigma^2}e^{-x^2/(2\sigma^2)}$ | $\sigma\sqrt{\pi/2}$ | $\frac{4-\pi}{2}\sigma^2$ | Độ dài sai số 2D, fading |
| Weibull$(k, \lambda)$ | CDF $1 - e^{-(x/\lambda)^k}$ | | | Tuổi thọ: $k<1$ hỏng sớm, $k>1$ mòn |

**Quan hệ giữa các phân phối.** Nhị thức với $n$ lớn, $p$ nhỏ gần Poisson$(np)$: n = 1000, p = 0,002 cho $P(0)$ = 0,1351 so với $e^{-2}$ = 0,1353. Thời gian giữa các sự kiện Poisson có phân phối mũ, và phân phối mũ **không nhớ**: $P(X > s + t \mid X > s) = P(X > t)$.

**Ví dụ log-chuẩn.** Độ trễ có trung vị 10 ms và σ = 0,5 (trên thang log): trung bình 11,3 ms, p95 22,8 ms, p99 32,0 ms. Trung bình không nói gì về đuôi.

$$
\mathcal{N}(x; \mu, \Sigma) = \frac{1}{\sqrt{(2\pi)^n \det\Sigma}} \exp\left(-\frac{1}{2}(x-\mu)^T \Sigma^{-1} (x-\mu)\right)
$$

![Quy tắc 68-95-99,7](images/st-normal.svg)

*Quy tắc này chỉ đúng cho một chiều. Trong 2D, vùng 1σ chỉ chứa khoảng 39,3% xác suất.*

## 4. Phân phối chuẩn nhiều chiều và hợp nhất

Chia $x = (x_1, x_2)$ với $\mu = (\mu_1, \mu_2)$ và $\Sigma = [\Sigma_{11}, \Sigma_{12}; \Sigma_{21}, \Sigma_{22}]$:

| Phép toán | Kết quả (vẫn là phân phối chuẩn) |
|---|---|
| Biến đổi $y = Ax + b$ | $\mathcal{N}(A\mu + b, A\Sigma A^T)$ |
| Biên | $x_1 \sim \mathcal{N}(\mu_1, \Sigma_{11})$: chỉ việc bỏ hàng, cột |
| Có điều kiện | kỳ vọng $\mu_1 + \Sigma_{12}\Sigma_{22}^{-1}(x_2 - \mu_2)$, hiệp phương sai $\Sigma_{11} - \Sigma_{12}\Sigma_{22}^{-1}\Sigma_{21}$ |
| Dạng thông tin | $\Lambda = \Sigma^{-1}$, $\eta = \Lambda\mu$; $\Lambda_{ij} = 0$ nghĩa là $i, j$ độc lập có điều kiện |

**Ví dụ số.** Kỳ vọng 0, σ₁ = 2, σ₂ = 1, ρ = 0,8, quan sát x₂ = 1,5: kỳ vọng của x₁ là 0,8 · 2 · 1,5 = 2,4 và độ lệch chuẩn giảm từ 2 xuống $2\sqrt{1 - 0{,}64}$ = 1,2. Bước cập nhật Kalman (bản 09) chính là công thức này.

**Hợp nhất hai ước lượng độc lập của cùng một đại lượng:**

$$
\sigma^2 = \left(\frac{1}{\sigma_1^2} + \frac{1}{\sigma_2^2}\right)^{-1}, \qquad \mu = \sigma^2\left(\frac{\mu_1}{\sigma_1^2} + \frac{\mu_2}{\sigma_2^2}\right)
$$

![Tiên nghiệm nhân khả năng cho hậu nghiệm hẹp hơn](images/st-bayes.svg)

*Hai nguồn độc lập: kết quả luôn chắc chắn hơn từng nguồn và nằm gần nguồn chính xác hơn.*

## 5. Ước lượng tham số

| Tính chất của ước lượng | Định nghĩa |
|---|---|
| Độ chệch | $\mathbb{E}[\hat\theta] - \theta$ |
| Sai số bình phương trung bình | $\mathrm{MSE} = \text{phương sai} + \text{độ chệch}^2$ |
| Vững | $\hat\theta \to \theta$ khi $n \to \infty$ |
| Chặn Cramér–Rao | $\mathrm{Var}(\hat\theta) \ge 1/I(\theta)$ với $\hat\theta$ không chệch; $I(\theta) = -\mathbb{E}[\partial^2_\theta \ln p]$ |

| Phương pháp | Định nghĩa | Ghi chú |
|---|---|---|
| MLE (Maximum Likelihood Estimation) | $\mathrm{argmax}_\theta \sum_i \ln p(z_i \mid \theta)$ | Nhiễu chuẩn → bình phương tối thiểu |
| MAP (Maximum A Posteriori) | $\mathrm{argmax}_\theta [\ln p(z \mid \theta) + \ln p(\theta)]$ | Tiên nghiệm chuẩn → hiệu chỉnh L2 |
| Trung bình mẫu | $\bar{x} = \frac{1}{n}\sum x_i$ | Sai số chuẩn $s/\sqrt{n}$ |
| Phương sai mẫu | $s^2 = \frac{1}{n-1}\sum (x_i - \bar{x})^2$ | Chia $n-1$ để không chệch |
| Bền với outlier | Trung vị; $\hat{\sigma} = 1{,}4826 \cdot \mathrm{MAD}$ | Hệ số đúng cho phân phối chuẩn |

**Ví dụ MLE.** Bernoulli với $k$ thành công trong $n$: đạo hàm $k\ln p + (n-k)\ln(1-p)$ theo $p$ và cho bằng 0 được $\hat{p} = k/n$. Với phân phối mũ, $\hat\lambda = 1/\bar{x}$. Với phân phối chuẩn, MLE của phương sai chia cho $n$ nên hơi chệch.

**Bayes với tiên nghiệm liên hợp.** Tiên nghiệm Beta$(a, b)$ và $k$ thành công, $n - k$ thất bại cho hậu nghiệm Beta$(a + k, b + n - k)$: chỉ cần cộng số đếm.

![Hậu nghiệm Beta hẹp dần khi thêm dữ liệu](images/st-beta.svg)

**Ví dụ số.** Tiên nghiệm đều Beta(1, 1), mô hình đúng 45/50: hậu nghiệm Beta(46, 6) có kỳ vọng 0,885, khoảng tin 95% là [0,786; 0,956], và xác suất độ chính xác thật vượt 85% là khoảng 80%.

**Luật số lớn:** $\bar{x} \to \mu$ khi $n \to \infty$. **Định lý giới hạn trung tâm:** $\bar{x}$ gần với $\mathcal{N}(\mu, \sigma^2/n)$ khi $n$ lớn, nếu phương sai hữu hạn. Muốn giảm sai số 2 lần cần gấp 4 lần số mẫu độc lập.

![Định lý giới hạn trung tâm với phân phối mũ](images/st-clt.svg)

*Phân phối gốc lệch mạnh, nhưng trung bình của 30 mẫu đã gần chuẩn. Đuôi càng dày thì càng cần nhiều mẫu.*

**Mẫu có tương quan.** Nếu các mẫu liên tiếp có tự tương quan $\rho$ (mô hình AR(1) (first-order Autoregressive model)), số mẫu hiệu dụng là $n_{eff} \approx n\dfrac{1-\rho}{1+\rho}$. Với n = 1000 và ρ = 0,9 chỉ còn khoảng 53 mẫu.

## 6. Mô phỏng Monte Carlo và bootstrap

$$
\mathbb{E}[g(X)] \approx \frac{1}{N}\sum_{i=1}^N g(x_i), \qquad \text{sai số chuẩn} = \frac{s_g}{\sqrt{N}}
$$

| Kỹ thuật | Cách làm |
|---|---|
| Nghịch đảo CDF | $x = F^{-1}(u)$, $u$ đều trên (0, 1). Phân phối mũ: $x = -\ln(u)/\lambda$ |
| Box–Muller | $z = \sqrt{-2\ln u_1}\cos(2\pi u_2)$ là chuẩn tắc |
| Chuẩn nhiều chiều | $x = \mu + Lz$ với $\Sigma = LL^T$ |
| Chấp nhận–loại bỏ | Lấy mẫu từ $q$, giữ với xác suất $p(x)/(Mq(x))$ |
| Lấy mẫu quan trọng | Trọng số $w_i = p(x_i)/q(x_i)$; nền của particle filter |
| MCMC (Markov Chain Monte Carlo) | Xích Markov có phân phối dừng là $p$; mẫu có tương quan |

**Ví dụ số.** Ước lượng π bằng cách ném 10 000 điểm vào hình vuông: sai số chuẩn khoảng 0,016. Muốn thêm một chữ số đúng cần gấp 100 lần số điểm.

**Bootstrap** cho khoảng tin cậy của đại lượng bất kỳ (trung vị, p95, mAP): (1) lấy lại $n$ mẫu **có hoàn lại** từ dữ liệu; (2) tính đại lượng; (3) lặp 1 000–10 000 lần; (4) lấy phân vị 2,5% và 97,5%. Khi so hai hệ, lấy lại **cùng chỉ số mẫu** cho cả hai. Nếu dữ liệu theo cụm (nhiều khung từ một video), lấy lại cả cụm. Bootstrap kém với giá trị cực đại và phân vị rất sát đuôi.

## 7. Khoảng tin cậy và kiểm định

![Khoảng tin cậy 95% từ 40 thí nghiệm lặp lại](images/st-ci.svg)

*"95%" nói về phương pháp: lặp thí nghiệm nhiều lần thì khoảng 95% số khoảng chứa giá trị thật. Một khoảng cụ thể thì hoặc chứa, hoặc không.*

| Bài toán | Công thức |
|---|---|
| Kỳ vọng, chưa biết $\sigma$ | $\bar{x} \pm t_{n-1, 1-\alpha/2} \dfrac{s}{\sqrt{n}}$ |
| Tỉ lệ (Wilson) | $\dfrac{\hat{p} + \frac{z^2}{2n} \pm z\sqrt{\frac{\hat{p}(1-\hat{p})}{n} + \frac{z^2}{4n^2}}}{1 + z^2/n}$ |
| So hai trung bình độc lập (Welch) | $t = \dfrac{\bar{x}_1 - \bar{x}_2}{\sqrt{s_1^2/n_1 + s_2^2/n_2}}$ |
| So hai hệ trên cùng mẫu | Kiểm định t ghép cặp, hoặc bootstrap theo cặp |
| Không thấy lỗi nào trong $n$ lần thử | Cận trên 95% của tỉ lệ lỗi khoảng $3/n$ |

- **Trung bình.** n = 25, trung bình 10,2, s = 0,5: khoảng tin cậy 95% là 10,2 ± 2,064 · 0,5/5 = 10,2 ± 0,21.
- **Tỉ lệ.** Mô hình đúng 45/50 câu: khoảng Wilson 95% là [78,6%; 95,7%]. Với 50 mẫu chưa thể kết luận mô hình 90% tốt hơn mô hình 85%.

| | $H_0$ đúng | $H_0$ sai |
|---|---|---|
| Bác bỏ $H_0$ | Sai lầm loại I, xác suất $\alpha$ | Đúng, lực kiểm định $1-\beta$ |
| Không bác bỏ $H_0$ | Đúng | Sai lầm loại II, xác suất $\beta$ |

**Chọn kiểm định:**

| Câu hỏi | Kiểm định | Khi không chuẩn hoặc mẫu nhỏ |
|---|---|---|
| Hai nhóm độc lập, trung bình | Welch t | Mann–Whitney |
| Cùng mẫu, trước và sau | t ghép cặp | Wilcoxon dấu–hạng |
| Từ ba nhóm trở lên | ANOVA (Analysis of Variance) | Kruskal–Wallis |
| Hai biến phân loại có liên quan không | $\chi^2$, $\sum (O-E)^2/E$ | Fisher chính xác |
| Hai bộ phân loại trên cùng tập thử | McNemar | McNemar chính xác |
| Dữ liệu có theo phân phối cho trước | Kolmogorov–Smirnov | Xem thêm đồ thị Q–Q |

**Ví dụ McNemar.** Trên cùng tập thử, A đúng B sai 15 mẫu, A sai B đúng 5 mẫu. Chỉ 20 mẫu bất đồng này có thông tin: p chính xác ≈ 0,041.

**Cỡ mẫu** để phát hiện chênh lệch $\Delta$ với mức $\alpha$ và lực $1-\beta$ (mỗi nhóm, hai nhóm độc lập):

$$
n \approx \frac{2(z_{1-\alpha/2} + z_{1-\beta})^2\sigma^2}{\Delta^2}, \qquad n_{tỉ lệ} \approx \frac{(z_{1-\alpha/2} + z_{1-\beta})^2[p_1(1-p_1) + p_2(1-p_2)]}{(p_1 - p_2)^2}
$$

![Lực kiểm định là phần diện tích vượt ngưỡng](images/st-power.svg)

**Ví dụ số.** α = 5%, lực 80% nên $(1{,}96 + 0{,}84)^2 \approx 7{,}85$. Phân biệt 85% với 90% cần khoảng 683 mẫu mỗi nhóm; với 50 mẫu, lực chỉ khoảng 11%. Chênh lệch bằng 0,5σ cần 63 mẫu mỗi nhóm, bằng 0,2σ cần 393.

**So nhiều lần.** Với $m$ phép thử: Bonferroni dùng ngưỡng $\alpha/m$ (chặt); Benjamini–Hochberg sắp p tăng dần và bác bỏ tới $k$ lớn nhất có $p_{(k)} \le \frac{k}{m}q$ (giữ tỉ lệ phát hiện giả ở mức $q$). Luôn báo **độ lớn hiệu ứng** kèm khoảng tin cậy: với mẫu rất lớn, chênh lệch vô nghĩa về thực tế vẫn có p nhỏ.

**p-value** là xác suất thấy dữ liệu lệch ít nhất như vậy *nếu* $H_0$ đúng. Nó không phải xác suất $H_0$ đúng.

## 8. Hồi quy và tương quan

$$
\hat{b} = \frac{\sum (x_i-\bar{x})(y_i-\bar{y})}{\sum (x_i-\bar{x})^2} = r\frac{s_y}{s_x}, \qquad \hat{a} = \bar{y} - \hat{b}\bar{x}, \qquad R^2 = 1 - \frac{\sum (y_i - \hat{y}_i)^2}{\sum (y_i-\bar{y})^2}
$$

**Ví dụ số.** Năm điểm (1; 1), (2; 3), (3; 2), (4; 5), (5; 4): độ dốc 0,8, hệ số chặn 0,6, R² = 0,64. Sai số chuẩn của độ dốc là 0,346; với $t_{3}$ = 3,182, khoảng tin cậy 95% là 0,8 ± 1,10, vẫn chứa 0. Năm điểm chưa đủ để kết luận có xu hướng.

| Hệ số | Đo gì |
|---|---|
| Pearson $r$ | Quan hệ **tuyến tính**; nhạy với outlier |
| Spearman | Quan hệ đơn điệu, tính trên thứ hạng |
| Tự tương quan $\rho_k$ | Tương quan của chuỗi với chính nó trễ $k$ bước |

- **Kiểm tra phần dư:** vẽ phần dư theo $\hat{y}$. Hình cong là thiếu số hạng; hình phễu là phương sai không đều; chuỗi cùng dấu là có tự tương quan.
- **Tương quan không phải nhân quả.** Một biến thứ ba có thể gây ra cả hai. Muốn kết luận nhân quả cần phân nhóm ngẫu nhiên (A/B test).
- **Nghịch lý Simpson:** xu hướng trong từng nhóm có thể đảo chiều khi gộp. Luôn xem kết quả theo nhóm.
- **Hồi quy logistic** cho biến đúng/sai: $\ln\frac{p}{1-p} = a + bx$; tăng $x$ một đơn vị thì odds nhân $e^b$.

## 9. Quá trình ngẫu nhiên

| Quá trình | Định nghĩa | Tính chất |
|---|---|---|
| Xích Markov | $P(x_{k+1} \mid x_{0:k}) = P(x_{k+1} \mid x_k)$ | $\pi_{k+1} = \pi_k P$; phân phối dừng $\pi = \pi P$ |
| Nhiễu trắng | Các mẫu không tương quan, kỳ vọng 0 | Phổ phẳng |
| Bước ngẫu nhiên | $x_{k+1} = x_k + w_k$ | Phương sai $k\sigma^2$, độ lệch chuẩn tăng theo $\sqrt{k}$ |
| AR(1) / Gauss–Markov | $x_{k+1} = \phi x_k + w_k$ | Dừng khi $\lvert\phi\rvert < 1$, phương sai $\sigma_w^2/(1-\phi^2)$ |
| Poisson | Sự kiện độc lập, tốc độ $\lambda$ | Số sự kiện trong $t$ là Poisson$(\lambda t)$ |

**Ví dụ xích Markov.** Kênh Tốt → Xấu với xác suất 0,1, Xấu → Tốt 0,4. Phân phối dừng: $0{,}1\pi_T = 0{,}4\pi_X$ nên $\pi$ = (0,8; 0,2): kênh xấu 20% thời gian, mỗi đợt kéo dài trung bình 1/0,4 = 2,5 bước. Mất gói theo cụm như vậy gây hại hơn mất gói độc lập cùng tỉ lệ.

Bias của IMU (Inertial Measurement Unit) thường mô hình bằng bước ngẫu nhiên hoặc Gauss–Markov (bản 09). **Dừng** nghĩa là kỳ vọng và tự tương quan không đổi theo thời gian; nhiều công thức ở trên chỉ đúng khi dừng.

## 10. Bảng tra nhanh

| Mức tin cậy | $z$ hai phía | $\chi^2_1$ | $\chi^2_2$ | $\chi^2_3$ | $\chi^2_6$ |
|---|---|---|---|---|---|
| 90% | 1,645 | 2,71 | 4,61 | 6,25 | 10,64 |
| 95% | 1,960 | 3,84 | 5,99 | 7,81 | 12,59 |
| 99% | 2,576 | 6,63 | 9,21 | 11,34 | 16,81 |

Dùng cột $\chi^2_k$ làm ngưỡng loại phép đo (gating) theo khoảng cách Mahalanobis bình phương, $k$ là số chiều phép đo.

| Bậc tự do | 3 | 4 | 9 | 24 | 29 | ∞ |
|---|---|---|---|---|---|---|
| $t$ hai phía 95% | 3,182 | 2,776 | 2,262 | 2,064 | 2,045 | 1,960 |

## 11. Lỗi hay gặp

- **Quên tỉ lệ nền** khi diễn giải độ chính xác của bộ phát hiện (xem ví dụ Bayes).
- **Coi các mẫu liên tiếp là độc lập.** Nhiễu có tương quan thời gian làm sai số thực lớn hơn $s/\sqrt{n}$.
- **Cho rằng không tương quan là độc lập.** Chỉ đúng khi các biến có phân phối chuẩn đồng thời.
- **Báo trung bình cho độ trễ.** Phân phối lệch phải; hãy báo p50, p95, p99 và giá trị lớn nhất.
- **Cộng hoặc lấy trung bình các phân vị.** p95 của tổng không bằng tổng các p95; phải gộp dữ liệu thô hoặc histogram.
- **Ước lượng p99 từ quá ít mẫu.** Cần khoảng 300 mẫu độc lập mới có 95% khả năng thấy ít nhất một giá trị vượt p99 thật.
- **Dừng thí nghiệm ngay khi p < 0,05.** Xem đi xem lại làm tăng sai lầm loại I; chốt cỡ mẫu trước.
- **Coi "không có ý nghĩa thống kê" là "không khác nhau".** Có thể chỉ do thiếu mẫu; xem khoảng tin cậy.
- **Nhầm sai số chuẩn với độ lệch chuẩn.** $s$ mô tả độ phân tán của dữ liệu, $s/\sqrt{n}$ mô tả độ bất định của trung bình.
- **Nhân nhiều xác suất nhỏ.** Kết quả về 0; cộng log-xác suất.
- **Thử nhiều chỉ số rồi chọn p < 0,05.** Với 20 phép thử độc lập, xác suất có ít nhất một kết quả giả là khoảng 64%.

## Nguồn

1. J. Orloff, J. Bloom, *MIT 18.05 Introduction to Probability and Statistics*, MIT OpenCourseWare: <https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/>. Mục 1–8.
2. NIST/SEMATECH, *e-Handbook of Statistical Methods*: <https://www.itl.nist.gov/div898/handbook/>. Khoảng tin cậy, kiểm định, bảng tra.
3. J. K. Blitzstein, J. Hwang, *Introduction to Probability* (Harvard Stat 110): <https://projects.iq.harvard.edu/stat110>. Mục 1–4, 9.
4. L. Wasserman, *All of Statistics*, Springer, 2004. Mục 5–8.
5. T. D. Barfoot, *State Estimation for Robotics*, 2nd ed., Cambridge University Press, 2024, chương 2. Mục 4.
6. B. Efron, R. J. Tibshirani, *An Introduction to the Bootstrap*, Chapman & Hall, 1993. Mục 6.
