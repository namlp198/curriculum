# 03. Xác suất thống kê — Hiểu sâu qua thế giới thực (Robot tự hành, SLAM & Computer Vision)

> **Tài liệu đồng hành cùng:** [03-xac-suat-thong-ke.md](../03-xac-suat-thong-ke.md) (bản tóm tắt công thức để tra cứu nhanh).
>
> **Cách đọc hiệu quả:** Trong thế giới thực, **không có cảm biến nào hoàn hảo**: bánh xe trượt trên sàn bụi, LiDAR bắn nhầm qua cửa kính, GPS bị phản xạ qua tòa nhà cao tầng, còn mô hình AI nhận diện người đi bộ lúc đúng lúc sai. **Xác suất thống kê là ngôn ngữ giúp robot sống chung với sự bất định** — biến hàng nghìn phép đo nhiễu thành niềm tin chính xác, biết khi nào nên tin cảm biến nào, và biết khi nào kết quả thử nghiệm AI thực sự có ý nghĩa chứ không phải do ăn may.

---

## 1. Quy tắc xác suất & Định lý Bayes: Cập nhật niềm tin của Robot

### 1.1. Đếm tổ hợp & Xác suất "ít nhất một lần" trong Computer Vision
- **Tổ hợp $\binom{n}{k}$ trong RANSAC:** Khi camera tìm phép biến đổi Homography (cần chọn $k = 4$ cặp điểm khớp từ $n = 10$ cặp điểm), tổng số cách chọn là $\binom{10}{4} = 210$. Nếu có 50% điểm là nhiễu (outlier), xác suất chọn 1 bộ 4 điểm đều đúng là $0{,}5^4 = 6{,}25\%$. Nhờ công thức **"ít nhất một lần"** $1 - (1-p)^N$, để đạt độ tin cậy $99\%$ tìm ra bộ 4 điểm sạch, ta chỉ cần chạy $N = \frac{\ln(0{,}01)}{\ln(1 - 0{,}0625)} \approx 72$ vòng lặp!
- **Nghịch lý trùng ngày sinh (Birthday Paradox):** Trong một phòng 23 người đã có **50,7%** khả năng có 2 người trùng sinh nhật (dù 1 năm có 365 ngày). Bài học cho kỹ sư hệ thống: nếu bạn dùng mã định danh ngẫu nhiên $M$ giá trị (ví dụ ID 16-bit có $65\,536$ giá trị cho các gói tin hoặc landmark SLAM), khả năng trùng ID bắt đầu đáng lo ngay từ khi có khoảng $\sqrt{M} \approx 256$ đối tượng!

### 1.2. Định lý Bayes & Cạm bẫy tỉ lệ nền (Base-Rate Fallacy)

$$P(\theta \mid z) = \frac{P(z \mid \theta) P(\theta)}{P(z)} \propto \text{khả năng (likelihood)} \times \text{tiên nghiệm (prior)}$$

![Định lý Bayes, bẫy tỉ lệ nền và bản đồ chiếm dụng Log-Odds](images/st-real-bayes-grid.svg)

Hãy nhìn nửa trái hình trên với bài toán kiểm tra lỗi sản phẩm bằng camera AI (hoặc phát hiện vật cản hiếm gặp trên đường):
- Giả sử chỉ có **1%** sản phẩm thật sự lỗi ($P(\text{Lỗi}) = 0{,}01$). Camera AI rất xịn: độ nhạy **95%** (bắt đúng 95% hàng lỗi) và tỉ lệ báo nhầm chỉ **5%** (báo nhầm trên 5% hàng tốt).
- **Câu hỏi:** Camera vừa hú còi báo lỗi! Xác suất sản phẩm đó thật sự lỗi là bao nhiêu? Rất nhiều người đoán ngay **95%** — và **sai hoàn toàn**!
- **Sự thật trên 1000 sản phẩm:**
  - Có 10 sản phẩm thật sự lỗi → AI bắt đúng **9,5 cái**.
  - Có 990 sản phẩm tốt → AI báo nhầm 5% = **49,5 cái**!
  - Tổng cộng có 59 tiếng còi báo, nhưng chỉ 9,5 tiếng là lỗi thật → $P(\text{Lỗi} \mid \text{Báo}) = \frac{9{,}5}{59} \approx \mathbf{16\%}$!
- **Phép màu của cập nhật tuần tự (Log-Odds):** Nếu bạn cho robot/camera kiểm tra thêm **lần thứ hai độc lập** (ví dụ đổi góc chiếu sáng hoặc dùng cảm biến thứ hai) và nó **vẫn báo lỗi**, hậu nghiệm 16% lập tức trở thành tiên nghiệm mới: mỗi lần báo động nhân tỉ lệ odds lên $\frac{0{,}95}{0{,}05} = 19$ lần ($1/99 \to 19/99 \to 361/99$), đẩy xác suất thật sự lỗi vọt lên **78%**!

### 1.3. Dạng Log-Odds trong Bản đồ chiếm dụng (Occupancy Grid SLAM)
Nhìn nửa phải hình trên: robot chia sàn nhà kho thành lưới các ô vuông $5\text{ cm} \times 5\text{ cm}$. Nếu nhân xác suất Bayes trực tiếp $p_1 \times p_2 \times \dots \times p_{1000}$, số dấu phẩy động sẽ tụt về `0.0` (underflow) ngay lập tức!
- Thay vào đó, ta lưu **Log-Odds** $l = \ln\frac{p}{1-p}$:
  - Ô chưa biết ($p = 0{,}5$): $l = 0$.
  - Tia LiDAR **xuyên qua** ô (chứng tỏ trống): **cộng** thêm $-0{,}4$.
  - Tia LiDAR **dừng lại** ở ô (chứng tỏ trúng tường): **cộng** thêm $+0{,}85$.
- Phép nhân phức tạp biến thành **một phép cộng số thực đơn giản** $l_t = l_{t-1} + l_{\text{sensor}}$, chạy cực nhanh ở 50 Hz mà không bao giờ bị tràn số!

---

## 2. Biến ngẫu nhiên, kỳ vọng, phương sai & Lan truyền sai số

![Hình dạng elip hiệp phương sai theo tương quan](../images/st-covariance.svg)

![Lan truyền sai số phi tuyến của LiDAR và cảnh báo quy tắc 3 sigma](images/st-real-error-prop.svg)

### 2.1. Kỳ vọng, Phương sai, Hiệp phương sai và Tương quan
- **PDF $p(x)$ có thể lớn hơn 1!** Rất nhiều người nhầm mật độ xác suất là xác suất. Ví dụ phân phối đều trên đoạn $[0;\; 0{,}2\text{ m}]$ có mật độ $p(x) = 5$ (lớn hơn 1!), miễn sao **diện tích (tích phân)** $\int p(x)\,dx = 1$.
- **Kỳ vọng $\mathbb{E}[X]$** là "trọng tâm" của dữ liệu; **Phương sai $\mathrm{Var}(X) = \sigma^2$** đo độ tản mát quanh trọng tâm đó.
- **Tuyến tính của kỳ vọng $\mathbb{E}[aX + bY] = a\mathbb{E}[X] + b\mathbb{E}[Y]$** luôn đúng **kể cả khi $X, Y$ phụ thuộc nhau**! Nhưng phương sai tổng $\mathrm{Var}(X + Y) = \mathrm{Var}(X) + \mathrm{Var}(Y) + 2\mathrm{Cov}(X, Y)$ **bắt buộc** phải cộng thêm hiệp phương sai nếu hai nhiễu có tương quan.
- **Nhìn elip hiệp phương sai (`st-covariance.svg`):** Khi $\rho = 0$, elip đứng thẳng song song trục tọa độ; khi $\rho > 0$ (ví dụ vị trí tiến và góc lệch cùng tăng), elip xoay nghiêng chéo lên — hai trục chính của elip chính là vector riêng của $\Sigma$!

### 2.2. Lan truyền sai số: Từ công suất động cơ đến tia LiDAR 2D
- **Ví dụ công suất động cơ $P = UI$:** Cảm biến đo điện áp $U = 24\text{ V} \pm 0{,}1\text{ V}$ và dòng điện $I = 2\text{ A} \pm 0{,}02\text{ A}$ (độc lập). Nhờ xấp xỉ bậc nhất:
  $$\sigma_P = \sqrt{\left(\frac{\partial P}{\partial U}\sigma_U\right)^2 + \left(\frac{\partial P}{\partial I}\sigma_I\right)^2} = \sqrt{(2 \times 0{,}1)^2 + (24 \times 0{,}02)^2} = \sqrt{0{,}04 + 0{,}2304} = \mathbf{0{,}52\text{ W}}$$
  Nhìn vào hai số hạng là thấy ngay: sai số dòng điện đóng góp $0{,}48\text{ W}$, lớn hơn gấp đôi sai số điện áp ($0{,}20\text{ W}$) — muốn đo công suất chính xác hơn thì phải nâng cấp cảm biến dòng trước!
- **Lan truyền phi tuyến qua Jacobian $\Sigma_y \approx J \Sigma_x J^T$ (nửa trái hình `st-real-error-prop.svg`):**
  LiDAR đo khoảng cách $r \pm \sigma_r$ và góc quay $\theta \pm \sigma_\theta$ trong tọa độ cực, rồi đổi sang bản đồ $(x, y) = (r\cos\theta,\; r\sin\theta)$.
  - Độ bất định theo chiều tia vẫn là $\sigma_r$ (ví dụ $2\text{ cm}$), nhưng độ bất định theo phương ngang bằng **$r\cdot\sigma_\theta$**!
  - Nếu $\sigma_\theta = 0{,}5^\circ \approx 0{,}0087\text{ rad}$, ở khoảng cách $r = 30\text{ m}$, sai số ngang phình ra tận **$26\text{ cm}$** (gấp 13 lần sai số dọc tia) → đám mây điểm cong như "quả chuối", và $\Sigma_{xy} \approx J\Sigma_{r\theta}J^T$ xấp xỉ nó bằng một hình elip dẹt ngang!

### 2.3. Đổi biến mật độ, Bất đẳng thức Jensen & Cạm bẫy quy tắc 3σ
- **Bất đẳng thức Jensen:** Nói chung $\mathbb{E}[g(X)] \neq g(\mathbb{E}[X])$! Ví dụ nếu khoảng cách $d$ có sai số ngẫu nhiên quanh 0, thì bình phương khoảng cách $\mathbb{E}[d^2] = (\mathbb{E}[d])^2 + \mathrm{Var}(d) > (\mathbb{E}[d])^2$ (vì $x^2$ là hàm lồi).
- **Cảnh báo quy tắc 3σ (nửa phải hình `st-real-error-prop.svg`):** Với phân phối chuẩn, 99,73% dữ liệu nằm trong $\pm 3\sigma$. Nhưng **bất đẳng thức Chebyshev** nhắc ta rằng với một phân phối bất kỳ (như nhiễu GPS bị dội tường có đuôi dày), vùng $\pm 3\sigma$ chỉ chắc chắn chứa **ít nhất $1 - 1/9 \approx 89\%$** dữ liệu — tức vẫn còn tới **11% điểm ngoại lai (outlier)** có thể phá hỏng bộ lọc nếu bạn không kiểm tra dạng phân phối!

---

## 3. Phân phối hay gặp: "Từ điển nhận diện" các loại nhiễu trong thế giới thực

![Nhị thức, Poisson và mũ](../images/st-distributions.svg)

![Quy tắc 68-95-99,7](../images/st-normal.svg)

Đừng học thuộc lòng công thức mật độ — hãy nhớ **mỗi phân phối mô tả hiện tượng vật lý nào trên Robot và hệ thống AI**:

| Phân phối | Khi nào gặp ngoài đời thực? | Con số & ghi nhớ quan trọng |
|---|---|---|
| **Bernoulli & Nhị thức** | Đếm số gói tin Wi-Fi bị mất trong $n$ gói gửi từ robot về server, hoặc số ảnh AI nhận đúng trên $n$ ảnh test. | Kỳ vọng $np$, phương sai $np(1-p)$. |
| **Poisson($\lambda$)** | Đếm số photon đập vào cảm biến camera ban đêm (shot noise), hoặc số gói tin đến router mỗi giây. | Phương sai **bằng đúng kỳ vọng** $\lambda$: ảnh càng tối, tỉ lệ tín hiệu/nhiễu $\sqrt{\lambda}$ càng kém! |
| **Mũ($\lambda$)** | Thời gian chờ giữa hai sự kiện Poisson (ví dụ: thời gian giữa 2 lần robot gặp lỗi mất kết nối). | Có tính **không nhớ**: đã chờ 10 phút chưa hỏng không làm phút thứ 11 dễ hỏng hơn. |
| **Đều $[a, b]$** | **Sai số lượng tử hóa** của bộ chuyển đổi ADC 12-bit hoặc bước rời rạc của encoder bánh xe (bước $\Delta$). | Phương sai đúng bằng $\Delta^2 / 12$ (độ lệch chuẩn $\approx 0{,}29\Delta$). |
| **Chuẩn $\mathcal{N}(\mu, \sigma^2)$** | Tổng của hàng nghìn nhiễu nhiệt nhỏ độc lập (nhiễu điện trở, nhiễu trắng IMU/LiDAR). | **Cảnh báo chiều:** 68–95–99,7% chỉ đúng cho **1D**! Trong **2D** (elip $1\sigma$), xác suất bên trong chỉ còn **39,3%**! |
| **Student $t_\nu$ & Laplace** | Dữ liệu có nhiều **outlier** (LiDAR bắn trúng kính, khớp sai đặc trưng ảnh). | Đuôi dày hơn chuẩn → dùng mất mát L1 (ứng với Laplace) hay phân phối $t$ giúp thuật toán không bị 1 điểm nhiễu kéo lệch. |
| **Log-chuẩn** | **Độ trễ mạng / thời gian chạy mạng nơ-ron (inference latency)**, kích thước file ảnh. | Lệch phải mạnh: trung vị 10 ms, trung bình 11,3 ms, nhưng **p95 = 22,8 ms** và **p99 = 32,0 ms**! (Xem hình ở Mục 7). |
| **Rayleigh($\sigma$)** | **Độ dài sai số vị trí 2D** $r = \sqrt{e_x^2 + e_y^2}$ khi $e_x, e_y \sim \mathcal{N}(0, \sigma^2)$ (ví dụ sai số GPS theo bán kính mét). | Kỳ vọng $\sigma\sqrt{\pi/2} \approx 1{,}25\sigma$. |
| **Chi-bình phương ($\chi^2_k$)** | Tổng bình phương của $k$ nhiễu chuẩn tắc → chính là bình phương **khoảng cách Mahalanobis** để lọc nhiễu (gating)! | Kỳ vọng $k$, phương sai $2k$. |
| **Beta($a, b$)** | Mô tả niềm tin về **một xác suất chưa biết $p \in [0, 1]$** (ví dụ độ chính xác thật của mô hình AI). | Cực tiện cho Bayes liên hợp (Mục 5). |

---

## 4. Phân phối chuẩn nhiều chiều và Hợp nhất cảm biến (Sensor Fusion)

Đây là chương quan trọng nhất cho **Kalman Filter** và **SLAM**.

![Tiên nghiệm nhân khả năng cho hậu nghiệm hẹp hơn](../images/st-bayes.svg)

![Hợp nhất cảm biến 1D và cập nhật chuẩn 2D có điều kiện](images/st-real-sensor-fusion.svg)

### 4.1. Hợp nhất hai cảm biến độc lập: "Hai nguồn luôn chắc chắn hơn một"
Nhìn nửa trái hình `st-real-sensor-fusion.svg`:
- **Odometry bánh xe** báo robot đang ở $\mu_1 = 10{,}0\text{ m}$ nhưng bị trượt bánh nên kém tin cậy ($\sigma_1 = 0{,}6\text{ m} \Rightarrow \sigma_1^2 = 0{,}36$).
- **Cảm biến UWB / LiDAR** báo robot ở $\mu_2 = 10{,}8\text{ m}$ với độ chính xác cao ($\sigma_2 = 0{,}2\text{ m} \Rightarrow \sigma_2^2 = 0{,}04$).
- Công thức hợp nhất lấy trọng số theo **độ chính xác (precision = $1/\sigma^2$)**:
  - UWB chính xác gấp $0{,}36 / 0{,}04 = \mathbf{9\text{ lần}}$ Odometry!
  - Phương sai mới: $\sigma^2 = \left(\frac{1}{0{,}36} + \frac{1}{0{,}04}\right)^{-1} = 0{,}036 \Rightarrow \sigma \approx \mathbf{0{,}19\text{ m}}$ (**nhỏ hơn cả hai cảm biến gốc**!).
  - Vị trí hợp nhất: $\mu = \frac{1 \times 10{,}0 + 9 \times 10{,}8}{1 + 9} = \mathbf{10{,}72\text{ m}}$ (nghiêng mạnh về phía cảm biến chính xác hơn).

### 4.2. Phân phối chuẩn nhiều chiều có điều kiện: Đo vị trí mà sửa được cả vận tốc!
Nhìn nửa phải hình `st-real-sensor-fusion.svg`:
- Giả sử robot có 2 biến trạng thái tương quan mạnh ($\rho = 0{,}8$): biến ẩn $x_1$ (ví dụ **vận tốc** hoặc **bias IMU**, $\sigma_1 = 2$) và biến đo được $x_2$ (ví dụ **vị trí**, $\sigma_2 = 1$).
- Khi GPS/LiDAR trả về đúng một con số $x_2 = 1{,}5$, ta "cắt ngang" hình elip hiệp phương sai tại lát cắt $x_2 = 1{,}5$:
  - Ước lượng của biến ẩn $x_1$ lập tức nhảy từ $0$ sang $0{,}8 \times 2 \times 1{,}5 = \mathbf{2{,}4}$.
  - Độ bất định $\sigma_1$ tự động co hẹp từ $2{,}0$ xuống $2\sqrt{1 - 0{,}8^2} = \mathbf{1{,}2}$!
- **Bí mật của Bộ lọc Kalman:** Ta không cần gắn cảm biến đo trực tiếp vận tốc hay sai lệch bias của IMU — chỉ cần chúng **có tương quan ($\Sigma_{12} \neq 0$)** với vị trí đo được, mỗi lần đo vị trí bộ lọc tự động suy ngược ra và hiệu chỉnh cả các biến ẩn!
- **Dạng thông tin ($\Lambda = \Sigma^{-1}$):** Trong Graph SLAM, phần tử $\Lambda_{ij} = 0$ nghĩa là robot ở thời điểm $i$ và $j$ độc lập có điều kiện (không có cạnh ràng buộc trực tiếp giữa chúng) → ma trận $\Lambda$ cực kỳ thưa, giải được bản đồ hàng chục nghìn nút trong vài mili-giây!

---

## 5. Ước lượng tham số: MLE, MAP, Bayes liên hợp và Định lý giới hạn trung tâm

### 5.1. Tại sao Bình phương tối thiểu và Hiệu chỉnh L2 sinh ra từ Xác suất?
- **MLE (Maximum Likelihood Estimation):** Tìm tham số $\theta$ làm cho dữ liệu quan sát được có khả năng xảy ra cao nhất. Nếu nhiễu cảm biến là **phân phối chuẩn**, tối đa hóa log-likelihood $\sum \ln \mathcal{N}(z_i; f(\theta), \sigma^2)$ tương đương chính xác với **tối thiểu hóa tổng bình phương sai số $\sum (z_i - f(\theta))^2$**! (Nếu nhiễu là Laplace → ra mất mát **L1** bền với outlier).
- **MAP (Maximum A Posteriori):** Cộng thêm niềm tin tiên nghiệm $\ln p(\theta)$ vào MLE. Nếu bạn đặt tiên nghiệm chuẩn $\theta \sim \mathcal{N}(0, \sigma_0^2)$ (tin rằng trọng số không nên quá lớn), MAP biến thành **hiệu chỉnh L2 / Ridge / Weight Decay** $\sum (z_i - f(\theta))^2 + \lambda \lVert\theta\rVert^2$!
- **Độ chệch vs. Phương sai ($\mathrm{MSE} = \text{Phương sai} + \text{Độ chệch}^2$):** Chia cho $n - 1$ trong phương sai mẫu $s^2 = \frac{1}{n-1}\sum(x_i - \bar{x})^2$ là để khử độ chệch (vì ta đã "tiêu" 1 bậc tự do để ước lượng $\bar{x}$). Khi dữ liệu có outlier, trung bình và độ lệch chuẩn dễ bị phá hỏng → hãy dùng **Trung vị** và **$\hat\sigma = 1{,}4826 \cdot \mathrm{MAD}$**!
- **Chặn Cramér–Rao:** Là "tốc độ ánh sáng" của ước lượng — không có bộ lọc không chệch nào (dù thông minh tới đâu) đạt được phương sai nhỏ hơn $1 / I(\theta)$ từ cùng một cảm biến!

### 5.2. Bayes liên hợp (Beta–Nhị thức): Cập nhật độ tin cậy chỉ bằng phép cộng

![Hậu nghiệm Beta hẹp dần khi thêm dữ liệu](../images/st-beta.svg)

- Giả sử bạn vừa huấn luyện một mô hình nhận diện biển báo mới và chưa biết gì về độ chính xác thật $p$ của nó → đặt tiên nghiệm đều $\mathrm{Beta}(1, 1)$.
- Chạy thử 50 ảnh, mô hình đoán đúng **45**, sai **5** → hậu nghiệm là **$\mathrm{Beta}(1+45,\; 1+5) = \mathrm{Beta}(46, 6)$**:
  - Kỳ vọng độ chính xác là $\frac{46}{52} = 88{,}5\%$, nhưng khoảng tin cậy 95% vẫn khá rộng: **$[78{,}6\%;\; 95{,}6\%]$**!
  - Xác suất độ chính xác thật vượt ngưỡng 85% mới chỉ khoảng **80%** → chưa đủ tự tin để thay thế mô hình cũ 85%, cần thu thập thêm dữ liệu để đỉnh Beta hẹp lại như trong hình trên.

### 5.3. Định lý giới hạn trung tâm (CLT) & Cạm bẫy mẫu có tương quan

![Định lý giới hạn trung tâm với phân phối mũ](../images/st-clt.svg)

- **CLT:** Dù dữ liệu gốc lệch hẳn sang một bên (như phân phối mũ), trung bình của $n = 30$ mẫu độc lập đã gần phân phối chuẩn với độ lệch chuẩn $\sigma/\sqrt{n}$. **Quy luật căn bậc hai:** Muốn giảm sai số trung bình đi **2 lần**, bạn phải đo gấp **4 lần** số mẫu!
- **Cạm bẫy thực chiến (Mẫu có tương quan thời gian):** Cảm biến IMU/GPS lấy mẫu ở 100 Hz trong 10 giây cho $n = 1000$ điểm dữ liệu, nhưng các mẫu liên tiếp dính chặt vào nhau với tự tương quan $\rho = 0{,}9$. Số mẫu độc lập thực chất chỉ là:
  $$n_{\text{eff}} \approx n \frac{1 - \rho}{1 + \rho} = 1000 \times \frac{0{,}1}{1{,}9} \approx \mathbf{53\text{ mẫu!}}$$
  Nếu bạn ngây thơ chia sai số cho $\sqrt{1000}$ thay vì $\sqrt{53}$, bạn đang **ảo tưởng độ chính xác gấp 4,3 lần sự thật**!

---

## 6. Mô phỏng Monte Carlo và Bootstrap: Khi công thức giải tích bó tay

$$\mathbb{E}[g(X)] \approx \frac{1}{N}\sum_{i=1}^N g(x_i), \qquad \text{sai số chuẩn} = \frac{s_g}{\sqrt{N}}$$

![Bộ lọc hạt AMCL sử dụng lấy mẫu quan trọng để định vị Robot](images/st-real-particle-filter.svg)

### 6.1. Lấy mẫu quan trọng (Importance Sampling) & Bộ lọc hạt (Particle Filter / AMCL)
Khi robot bị thả vào một nhà kho mà **chưa biết mình đứng ở đâu** (bài toán *Kidnapped Robot*), niềm tin vị trí có thể nằm ở nhiều hành lang giống nhau cùng lúc — một hình elip chuẩn (Kalman Filter) hoàn toàn bó tay!
- **Giải pháp Monte Carlo (hình trên):** Thay vì viết công thức giải tích, robot rải **$N = 1000$ hạt (particles)** khắp bản đồ. Mỗi hạt là một giả thuyết *"có thể mình đang ở $(x_i, y_i, \theta_i)$"*.
- **Bước 1 (Dự đoán):** Khi bánh xe quay, mọi hạt đều dịch chuyển theo mô hình chuyển động + thêm nhiễu sinh từ phân phối chuẩn nhiều chiều $x = \mu + Lz$ (dùng Cholesky $L$).
- **Bước 2 (Lấy mẫu quan trọng):** Robot bắn LiDAR thật và chấm điểm từng hạt bằng trọng số $w_i = p(z \mid x_i)$. Hạt nào đứng đúng chỗ thật sẽ khớp tia LiDAR → trọng số phình to; hạt đứng sai chỗ → trọng số gần bằng 0.
- **Bước 3 (Lấy mẫu lại — Resampling):** Nhân bản các hạt trọng số lớn và xóa các hạt trọng số nhỏ. Chỉ sau vài giây chạy, đám mây hạt hội tụ chặt vào đúng vị trí thật của robot!
- **Chi phí hội tụ $O(1/\sqrt{N})$:** Ưu điểm tuyệt vời của Monte Carlo là sai số **không phụ thuộc số chiều**; nhược điểm là muốn thêm 1 chữ số chính xác (giảm sai số 10 lần) phải tăng số hạt lên **100 lần**.

### 6.2. Bootstrap: Tính khoảng tin cậy cho mọi chỉ số AI (mAP, p95, F1)
Với trung bình thì có công thức $\bar{x} \pm t \frac{s}{\sqrt{n}}$, nhưng làm sao tính khoảng tin cậy 95% cho **mAP** của mô hình YOLO hay **độ trễ p95** của hệ thống? Dùng **Bootstrap**:
1. Lấy lại ngẫu nhiên $n$ mẫu **có hoàn lại** từ tập test hiện có.
2. Tính lại mAP (hoặc p95) trên tập vừa bốc.
3. Lặp 2000 lần rồi lấy phân vị 2,5% và 97,5% → có ngay khoảng tin cậy 95%!
- **Mẹo vàng khi so 2 mô hình A và B:** Luôn bốc **cùng chỉ số mẫu** (paired bootstrap) cho cả A và B để triệt tiêu độ khó/dễ của từng ảnh. Nếu dữ liệu là 1000 khung hình cắt từ chỉ 5 video, phải bốc lại **theo cả video (cluster bootstrap)** vì các khung hình cùng video tương quan rất mạnh!

---

## 7. Khoảng tin cậy, Kiểm định và Cỡ mẫu: Đánh giá mô hình AI không tự lừa mình

![Khoảng tin cậy 95% từ 40 thí nghiệm lặp lại](../images/st-ci.svg)

![Độ trễ Log-chuẩn và cỡ mẫu khi so sánh hai mô hình AI](images/st-real-latency-ab.svg)

### 7.1. Độ trễ Log-chuẩn (nửa trái hình trên): Đừng bao giờ chỉ báo trung bình!
Một pipeline nhận diện vật thể chạy trên robot có độ trễ theo phân phối Log-chuẩn: trung vị **10 ms**, trung bình **11,3 ms**, nhưng **p95 = 22,8 ms** và **p99 = 32,0 ms**.
- Robot chạy camera 30 fps chỉ có ngân sách **33,3 ms/khung**. Nếu kỹ sư chỉ báo *"trung bình 11,3 ms, dư sức chạy 30 fps!"*, thì cứ mỗi 3 giây (100 khung) sẽ có 1 khung hình chạm 32–40 ms gây **giật khung, trễ phanh**! Luôn báo **p50, p95, p99 và max**.

### 7.2. Kiểm định giả thuyết, Lực kiểm định & Cỡ mẫu (nửa phải hình trên)

![Lực kiểm định là phần diện tích vượt ngưỡng](../images/st-power.svg)

- **Hiểu đúng p-value:** `p = 0,03` **KHÔNG PHẢI** *"xác suất 97% mô hình mới tốt hơn"*. Nó là *"nếu hai mô hình thực chất bằng nhau ($H_0$ đúng), thì xác suất thấy chênh lệch lớn ít nhất như thế này do ăn may là 3%"*.
- **Bài học cỡ mẫu thực chiến (nửa phải hình `st-real-latency-ab.svg`):**
  - Bạn muốn chứng minh mô hình mới (**90%**) tốt hơn mô hình cũ (**85%**).
  - Nếu chỉ test trên **50 ảnh** (đúng 45/50 vs 42–43/50): khoảng tin cậy Wilson 95% của mô hình 90% là $[78{,}6\%;\; 95{,}7\%]$ — chồng lấn hoàn toàn lên 85%, **lực kiểm định chỉ 11%** (gần như tung đồng xu!).
  - Theo công thức cỡ mẫu với $\alpha = 5\%$ và lực $1-\beta = 80\%$: bạn cần ít nhất **$n \approx 683$ ảnh cho mỗi nhóm** để tách bạch rõ ràng 85% với 90%!
- **Chọn đúng kiểm định khi so 2 hệ AI:**
  - Nếu chạy cả mô hình A và B **trên cùng một tập test**, đừng dùng kiểm định 2 nhóm độc lập! Dùng **kiểm định McNemar** (chỉ nhìn vào các ảnh mà A và B **bất đồng**: ví dụ A đúng B sai 15 ảnh, A sai B đúng 5 ảnh → `p = 0,041`, mạnh hơn hẳn vì loại bỏ được độ khó của từng ảnh!).
  - **Không thấy lỗi nào trong $n$ lần chạy thử (Quy tắc số 3):** Robot chạy thử 100 chuyến liên tiếp không lỗi lần nào ($0/100$) không có nghĩa tỉ lệ lỗi là 0%! Cận trên tin cậy 95% của tỉ lệ lỗi thật vẫn là **$3/n = 3\%$**! Muốn chứng minh tỉ lệ lỗi $< 0{,}1\%$, cần chạy ít nhất 3000 chuyến không lỗi.
- **So nhiều lần (Multiple Testing):** Nếu bạn thử 20 cấu hình hyperparameter khác nhau rồi chọn cái nào có `p < 0,05`, xác suất gặp ít nhất 1 kết quả ăn may giả tạo lên tới $1 - 0{,}95^{20} \approx \mathbf{64\%}$! Hãy hiệu chỉnh ngưỡng bằng **Bonferroni** ($\alpha/m$) hoặc **Benjamini–Hochberg**.

---

## 8. Hồi quy và tương quan: Hiệu chỉnh cảm biến & Những cú lừa thống kê

- **Hồi quy tuyến tính $\hat{y} = \hat{a} + \hat{b}x$:** Dùng để hiệu chỉnh tuyến tính cảm biến (ví dụ khớp giá trị đọc ADC với khoảng cách thật bằng thước laser). Nhưng **đừng chỉ nhìn $R^2$**!
  - Ví dụ trong cheatsheet: 5 điểm đo cho độ dốc $\hat{b} = 0{,}8$ và $R^2 = 0{,}64$ (trông có vẻ ổn), nhưng khoảng tin cậy 95% của độ dốc là $0{,}8 \pm 1{,}10 = [-0{,}30;\; 1{,}90]$ — **chứa cả số 0**! Năm điểm chưa đủ kết luận có xu hướng thật.
- **Kiểm tra biểu đồ phần dư ($y_i - \hat{y}_i$ theo $\hat{y}_i$):**
  - Phần dư uốn cong hình chữ U → cảm biến thực chất **phi tuyến** (cần thêm số hạng $x^2$).
  - Phần dư loe ra hình cái phễu → nhiễu cảm biến tăng theo khoảng cách (như LiDAR/Stereo Camera!).
  - Phần dư đi thành từng chuỗi dương/âm liên tiếp → có **tự tương quan** theo thời gian.
- **Pearson vs. Spearman:** Pearson chỉ đo quan hệ **đường thẳng** và cực nhạy với 1 điểm outlier; Spearman tính trên **thứ hạng** nên bắt tốt quan hệ đồng biến cong (như hàm mũ/log) và miễn nhiễm với outlier.
- **Nghịch lý Simpson & Nhân quả:** Một thuật toán nhận diện mới có thể đạt tỉ lệ chính xác **thấp hơn** bản cũ khi gộp chung toàn bộ dataset, nhưng lại **cao hơn** ở cả 2 nhóm Ban ngày và Ban đêm — chỉ vì nó bị test trên quá nhiều ảnh ban đêm khó! Luôn phân tích kết quả theo từng phân nhóm (ban ngày/ban đêm, trong nhà/ngoài trời), và muốn khẳng định nhân quả phải chạy thử nghiệm phân nhóm ngẫu nhiên (A/B test).
- **Hồi quy Logistic $\ln\frac{p}{1-p} = a + bx$:** Chính là lớp cuối cùng (Sigmoid) của bộ phân loại nhị phân — tăng $x$ lên 1 đơn vị thì tỉ lệ odds nhân với $e^b$.

---

## 9. Quá trình ngẫu nhiên: Mô hình hóa trôi IMU & Mạng Wi-Fi chập chờn

![Bước ngẫu nhiên IMU, Xích Markov và ngưỡng loại nhiễu Chi-bình phương](images/st-real-markov-imu.svg)

Nhìn nửa trái hình trên để phân biệt 3 quá trình ngẫu nhiên xuất hiện hàng ngày trong Robotics:
1. **Nhiễu trắng (White Noise):** Các mẫu hoàn toàn độc lập, trung bình 0 — như nhiễu điện tử nền của cảm biến. Khi lấy trung bình $N$ mẫu, nhiễu trắng triệt tiêu theo $1/\sqrt{N}$.
2. **Bước ngẫu nhiên (Random Walk: $x_{k+1} = x_k + w_k$):** Tích phân của nhiễu trắng! Độ lệch chuẩn phình rộng dần không giới hạn theo **$\sqrt{k}$** (hình cái loa màu đỏ). Đây là mô hình chuẩn của **sai số góc hướng khi tích phân con quay hồi chuyển (Gyroscope Random Walk)** và sự trôi dần của bias IMU theo thời gian.
3. **AR(1) / Gauss–Markov ($x_{k+1} = \phi x_k + w_k$ với $|\phi| < 1$):** Có lực kéo nhẹ về 0 (hệ số $\phi < 1$) nên quá trình **dừng (stationary)** và phương sai bị chặn ở $\frac{\sigma_w^2}{1 - \phi^2}$ (đường màu xanh dương) — dùng để mô hình hóa sai số tương quan thời gian có giới hạn (như bias IMU ngắn hạn hoặc sai số GPS có tương quan vài phút).
4. **Xích Markov 2 trạng thái (kênh Wi-Fi của Robot):**
   - Kênh đang `Tốt` chuyển sang `Xấu` với xác suất $0{,}1$; đang `Xấu` hồi phục về `Tốt` với xác suất $0{,}4$.
   - Ở trạng thái dừng: $0{,}1\pi_T = 0{,}4\pi_X \Rightarrow \pi_T = 80\%,\; \pi_X = 20\%$, và mỗi đợt mạng rớt kéo dài trung bình $1/0{,}4 = \mathbf{2{,}5\text{ bước liên tiếp}}$!
   - **Ý nghĩa thực tế:** Mất 20% gói tin **theo cụm (burst)** nguy hiểm hơn rất nhiều so với mất 20% gói tin ngẫu nhiên độc lập, vì robot bị mất lệnh điều khiển nhiều chu kỳ liền dễ kích hoạt cơ chế dừng khẩn cấp!

---

## 10. Bảng tra nhanh & Ngưỡng loại nhiễu $\chi^2$ (Gating) trong SLAM / Kalman

Nhìn nửa phải hình `st-real-markov-imu.svg` ở trên:
- Khi robot dự đoán phép đo cảm biến sẽ là $\hat{z}$ (với ma trận hiệp phương sai phần dư $S$), cảm biến trả về phép đo thật $z$. Ta tính bình phương khoảng cách Mahalanobis:
  $$d^2 = (z - \hat{z})^T S^{-1} (z - \hat{z})$$
- Nếu phép đo thật sự hợp lệ (chỉ có nhiễu chuẩn), thì $d^2$ tuân theo phân phối **$\chi^2_k$** với $k$ là số chiều của phép đo!
- **Ứng dụng trực tiếp bảng tra:**
  - Phép đo **2D** (tọa độ $(x, y)$ của một điểm ảnh trên camera hoặc cọc tiêu 2D, $k = 2$): ngưỡng **95% là $5{,}99$**, ngưỡng **99% là $9{,}21$**.
    - Điểm đo có $d^2 = 2{,}1 < 5{,}99$ → **Chấp nhận** đưa vào cập nhật Kalman / SLAM.
    - Điểm đo có $d^2 = 14{,}8 > 5{,}99$ (ví dụ GPS nhảy đột biến hoặc nhận nhầm cột mốc) → **Loại bỏ ngay lập tức (Gating)** để không làm hỏng toàn bộ bản đồ!
  - Phép đo **3D** (vị trí LiDAR/GPS $(x, y, z)$, $k = 3$): ngưỡng 95% là **$7{,}81$**.
  - Phép đo **6D** (tư thế 3D vòng lặp Loop Closure trong SLAM, $k = 6$): ngưỡng 95% là **$12{,}59$**.

---

## 11. Những cái bẫy thực chiến (Và hậu quả thật khi chạy trên Robot & AI)

| Lỗi thường gặp | Chuyện gì xảy ra trên thực tế? | Cách sửa đúng |
|---|---|---|
| Quên tỉ lệ nền (Base-rate fallacy) | Thấy mô hình cảnh báo vật cản đạt độ nhạy 95% liền bật phanh khẩn cấp → 84% các lần phanh là **phanh oan (false alarm)**! | Tính Precision / dùng Bayes cập nhật qua 2–3 khung hình liên tiếp (Log-Odds). |
| Coi chuỗi đo 100 Hz là các mẫu độc lập | Tính khoảng tin cậy quá hẹp (ảo tưởng chính xác gấp 4–5 lần), khiến bộ lọc Kalman trở nên **quá tự tin (overconfident)** và phớt lờ cảm biến khác! | Tính $n_{\text{eff}}$ theo tự tương quan $\rho$ hoặc giảm tần số/tăng nhiễu $R$. |
| Báo độ trễ trung bình cho hệ thống thời gian thực | Trung bình 11 ms tưởng mượt, nhưng p99 = 32 ms làm robot giật khung, mất điều khiển ở khúc cua! | Luôn báo **p50, p95, p99 và max**; cần ít nhất ~300 mẫu độc lập để ước lượng p99 tin cậy. |
| Cộng hai phân vị: `p95(A + B) = p95(A) + p95(B)` | Sai toán học nghiêm trọng khi ước lượng tổng độ trễ của pipeline nhiều bước (Camera + AI + Planner)! | Phải cộng từng mẫu thô theo cặp (hoặc tích chập histogram) rồi mới lấy p95 của tổng. |
| Dừng A/B test ngay khi thấy `p < 0,05` ("peeking") | Nhìn đi nhìn lại mỗi ngày rồi dừng đúng lúc đẹp làm sai lầm loại I nhảy từ 5% lên 20–30%! | Chốt cỡ mẫu $n$ trước khi chạy thí nghiệm, hoặc dùng kiểm định tuần tự chuẩn. |
| Nhầm sai số chuẩn ($s/\sqrt{n}$) với độ lệch chuẩn ($s$) | Thấy biểu đồ thanh lỗi ($s/\sqrt{n}$) rất nhỏ liền tưởng từng phép đo cảm biến chính xác tới milimét! | $s$ mô tả độ tản mát của **dữ liệu thật**; $s/\sqrt{n}$ chỉ mô tả độ bất định của **giá trị trung bình**. |
| Nhân hàng trăm xác suất nhỏ $p_1 p_2 \cdots p_{500}$ | Tràn dưới (underflow) thành `0.0` → thuật toán SLAM / Naive Bayes chia cho 0 và crash! | Luôn chuyển sang **cộng log-xác suất** ($\sum \ln p_i$) hoặc Log-Odds. |

---

## Tóm lại một câu cho mỗi chương

1. **Quy tắc xác suất & Bayes:** Đừng để tỉ lệ nền đánh lừa — hậu nghiệm lần trước là tiên nghiệm lần sau, và dùng **Log-Odds** để biến phép nhân Bayes thành phép cộng trong bản đồ SLAM.
2. **Biến ngẫu nhiên & Lan truyền sai số:** Đẩy elip bất định qua mô hình phi tuyến bằng $\Sigma_y \approx J\Sigma_x J^T$, và nhớ Chebyshev cảnh báo quy tắc 3σ sẽ vỡ nếu nhiễu có đuôi dày.
3. **Phân phối hay gặp:** Nhận diện đúng hiện tượng — đều cho lượng tử hóa, Poisson cho nhiễu photon, Log-chuẩn cho độ trễ đuôi dài, và nhớ vùng $1\sigma$ trong 2D chỉ chứa 39,3%.
4. **Chuẩn nhiều chiều & Hợp nhất:** Hợp nhất cảm biến luôn cho kết quả hẹp hơn từng nguồn theo trọng số $1/\sigma^2$, và tương quan $\Sigma_{12}$ cho phép đo vị trí mà tự sửa được vận tốc/bias ẩn.
5. **Ước lượng tham số:** Nhiễu chuẩn dẫn tới bình phương tối thiểu (MLE), tiên nghiệm chuẩn dẫn tới hiệu chỉnh L2 (MAP), còn muốn giảm sai số trung bình 2 lần cần gấp 4 lần số mẫu độc lập.
6. **Monte Carlo & Bootstrap:** Bộ lọc hạt (AMCL) dùng lấy mẫu quan trọng để định vị robot khi phân phối phi chuẩn, còn Bootstrap cho khoảng tin cậy của mọi chỉ số AI như mAP hay p95.
7. **Khoảng tin cậy & Kiểm định:** Luôn tính cỡ mẫu trước (so 85% vs 90% cần ~683 mẫu/nhóm, không phải 50), dùng McNemar trên cùng tập test, và nhớ p-value không phải xác suất $H_0$ đúng.
8. **Hồi quy & Tương quan:** Luôn soi biểu đồ phần dư và tách theo phân nhóm để tránh bẫy phi tuyến và nghịch lý Simpson.
9. **Quá trình ngẫu nhiên:** Bước ngẫu nhiên làm sai số IMU phình theo $\sqrt{k}$, AR(1) mô tả bias bị chặn, còn Xích Markov giải thích vì sao mất gói theo cụm nguy hiểm hơn mất gói đều.
10. **Bảng tra & Gating $\chi^2$:** So bình phương khoảng cách Mahalanobis với ngưỡng $\chi^2_k$ (5,99 cho 2D ở mức 95%) để chặn đứng phép đo outlier trước khi nó làm hỏng bộ lọc.
