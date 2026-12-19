# 09. Ước lượng trạng thái — Hiểu sâu qua thế giới thực (Robot tự hành, Drone, SLAM & VIO)

> **Tài liệu đồng hành cùng:** [09-uoc-luong-trang-thai.md](../09-uoc-luong-trang-thai.md) (bản tóm tắt công thức để tra cứu nhanh).
>
> **Cách đọc hiệu quả:** Hãy tưởng tượng xuyên suốt tài liệu này có **một robot tự hành trong nhà kho** và **một chiếc drone VIO** mang theo **encoder bánh xe**, **IMU 200 Hz**, **Camera 10–30 Hz** và **LiDAR/UWB**. Không có cảm biến nào hoàn hảo: bánh xe bị trượt, IMU trôi nhanh sau vài giây, camera mờ khi thiếu sáng, GPS nhiễu hàng mét. **Ước lượng trạng thái** chính là nghệ thuật toán học kết hợp những mảnh thông tin đầy nhiễu đó thành một vị trí và vận tốc mượt mà, đáng tin cậy.

---

## 1. Lọc Bayes: Vòng lặp "Đoán trước — Sửa sau"

Trong thế giới thực, robot **không bao giờ biết chính xác tuyệt đối** vị trí $x_k$ của mình; nó chỉ duy trì một **phân phối niềm tin (belief)** $bel(x_k)$ — giống như một đám mây xác suất phủ quanh vị trí có thể của robot. Nhờ giả định Markov (tương lai chỉ phụ thuộc trạng thái hiện tại, không cần nhớ toàn bộ lịch sử), mọi bộ lọc đều xoay quanh đúng 2 nhịp thở:

$$
\text{Dự đoán:} \quad bel^-(x_k) = \int p(x_k \mid x_{k-1}, u_k)\, bel(x_{k-1})\, dx_{k-1}
$$

$$
\text{Hiệu chỉnh:} \quad bel(x_k) = \eta\, p(z_k \mid x_k)\, bel^-(x_k)
$$

![Vòng lặp dự đoán - hiệu chỉnh và thanh trượt độ lợi Kalman K](images/se-real-bayes-loop.svg)

- **Bước 1 — Dự đoán (Predict):** Robot nhận lệnh chạy tới $u_k = 1\text{ m}$ (từ encoder bánh xe hoặc IMU). Vì bánh xe có thể trượt trên sàn bóng, đám mây niềm tin dịch về phía trước $1\text{ m}$ nhưng **bị phình to và mờ đi** (bất định tăng lên).
- **Bước 2 — Hiệu chỉnh (Update):** LiDAR hoặc camera nhìn thấy một bức tường / mã QR cố định ở khoảng cách $z_k$. Ta nhân phân phối dự đoán với mức độ hợp lý của phép đo $p(z_k \mid x_k)$ rồi chuẩn hóa bằng $\eta$. Kết quả là đám mây niềm tin **thu hẹp và sắc nét hẳn lại** (bất định giảm mạnh)!

---

## 2. Lọc Kalman tuyến tính: Kết hợp tối ưu khi mọi thứ là hình chuông Gauss

Khi mô hình chuyển động $x_k = F x_{k-1} + B u_k + w$ ($w \sim \mathcal{N}(0, Q)$) và mô hình đo $z_k = H x_k + v$ ($v \sim \mathcal{N}(0, R)$) đều tuyến tính với nhiễu trắng Gauss, tích phân Bayes ở Mục 1 rút gọn thành 7 phép tính ma trận siêu nhanh — đó là **Bộ lọc Kalman (KF)**.

![Một bước lọc Kalman một chiều](../images/es-kf1d.svg)

### 2.1. Theo dõi từng con số trong ví dụ 1 chiều (ứng với hình trên)
Giả sử robot đang đứng gần mốc $0\text{ m}$ ($\hat{x} = 0$, độ bất định $P = 1{,}0\text{ m}^2$). Nó chạy tới $u = 1{,}0\text{ m}$ (nhiễu trượt bánh $Q = 0{,}1\text{ m}^2$), rồi cảm biến UWB đo được vị trí $z = 1{,}4\text{ m}$ (nhiễu cảm biến $R = 0{,}5\text{ m}^2$):

1. **Dự đoán:** Robot đoán mình đang ở $\hat{x}^- = 0 + 1{,}0 = 1{,}0\text{ m}$, với phương sai phình lên $P^- = 1{,}0 + 0{,}1 = 1{,}1\text{ m}^2$.
2. **Độ bất ngờ (Innovation):** $\nu = z - H\hat{x}^- = 1{,}4 - 1{,}0 = +0{,}4\text{ m}$ (cảm biến thấy robot đi xa hơn dự đoán $40\text{ cm}$).
3. **Hiệp phương sai của $\nu$:** $S = P^- + R = 1{,}1 + 0{,}5 = 1{,}6\text{ m}^2$.
4. **Độ lợi Kalman:** $K = P^- S^{-1} = 1{,}1 / 1{,}6 = \mathbf{0{,}6875}$.
   - Hãy xem $K \in [0, 1]$ như một **thanh trượt tin cậy**: vì cảm biến ($R = 0{,}5$) đáng tin hơn dự đoán ($P^- = 1{,}1$), bộ lọc đặt $K = 0{,}6875$ (tin cảm biến ~69%, tin dự đoán ~31%).
5. **Hiệu chỉnh:**
   - Vị trí mới: $\hat{x} = 1{,}0 + 0{,}6875 \times 0{,}4 = \mathbf{1{,}275\text{ m}}$ (nằm giữa $1{,}0$ và $1{,}4$, nghiêng về phía cảm biến).
   - Bất định mới: $P = (1 - 0{,}6875) \times 1{,}1 = \mathbf{0{,}34375\text{ m}^2}$ — **nhỏ hơn cả dự đoán ($1{,}1$) lẫn cảm biến ($0{,}5$)!** Kết hợp hai nguồn nhiễu luôn cho ra kết quả chính xác hơn từng nguồn riêng lẻ.

> **Mẹo thực chiến về số học:** Trong code sản phẩm (C++/Python), đừng viết `P = (I - K @ H) @ P_pred` vì phép trừ hai ma trận dễ làm $P$ mất tính xác định dương do làm tròn dấu phẩy động. Luôn dùng **dạng Joseph**:
> $$P = (I - KH)P^-(I - KH)^T + KRK^T$$
> Đây là tổng của hai ma trận đối xứng bán xác định dương nên cực kỳ bền vững!

### 2.2. Mô hình vận tốc không đổi (Constant Velocity) và tỉ số $Q/R$
![Lọc Kalman theo dõi vị trí từ phép đo nhiễu](../images/es-tracking.svg)

Khi theo dõi một người đi bộ hoặc xe phía trước chỉ từ vị trí đo $(p)$ của camera/radar ($H = [1, 0]$), ta dùng trạng thái $(p, v)$ với $F = \begin{bmatrix} 1 & \Delta t \\ 0 & 1 \end{bmatrix}$ và nhiễu gia tốc $Q = \sigma_a^2 \begin{bmatrix} \Delta t^4/4 & \Delta t^3/2 \\ \Delta t^3/2 & \Delta t^2 \end{bmatrix}$.
- **Điều kỳ diệu:** Dù cảm biến **không hề đo vận tốc**, chỉ từ chuỗi vị trí nhiễu, Kalman Filter vẫn suy ra được cả vận tốc mượt mà $v$!
- **Tinh chỉnh $Q$ và $R$:** Ở trạng thái ổn định, chỉ **tỉ số $Q/R$** quyết định độ lợi $K$ (bộ lọc phản ứng nhanh hay mượt), còn giá trị tuyệt đối của $Q$ và $R$ quyết định độ lớn của ma trận hiệp phương sai $P$.

---

## 3. Phi tuyến: Chọn bộ lọc nào cho bài toán của bạn?

Thế giới thực của robot hầu hết đều **phi tuyến**: robot quay góc $\theta$ có $\cos\theta, \sin\theta$; LiDAR đo khoảng cách $r = \sqrt{\Delta x^2 + \Delta y^2}$; camera chiếu chia cho $Z$. Mỗi bộ lọc phi tuyến giải quyết vấn đề này theo một cách riêng:

![So sánh ESKF, UKF và Particle Filter trong thực tế](images/se-real-filters-compare.svg)

### 3.1. EKF (Extended Kalman Filter) — "Nhanh nhưng cận thị"
- **Cách làm:** Tại ước lượng hiện tại, lấy đạo hàm bậc nhất (Jacobian $F = \partial f/\partial x$, $H = \partial h/\partial x$) để biến hàm cong thành đường thẳng tiếp tuyến.
- **Chọn khi:** Hệ phi tuyến nhẹ, chạy ở tần số cao trên vi điều khiển yếu.
- **Tránh khi:** Khởi tạo sai góc lớn (tiếp tuyến vẽ sai chỗ làm bộ lọc phân kỳ). Nếu phép đo phi tuyến mạnh như quét điểm LiDAR (FAST-LIO), dùng **IEKF (Iterated EKF)** lặp lại bước hiệu chỉnh 3–5 lần tại cùng một thời điểm.

### 3.2. ESKF (Error-State Kalman Filter) — "Vũ khí chuẩn của Drone & VIO/LIO"
Thay vì lọc trực tiếp trạng thái đầy đủ $x = (p, v, q, b_g, b_a)$ (dễ hỏng ràng buộc chuẩn quaternion $\lVert q\rVert = 1$), ESKF tách làm hai phần:
1. **Trạng thái danh định $x$:** Tích phân động học IMU đầy đủ ở $200\text{ Hz}$ (không cộng nhiễu).
2. **Trạng thái sai số nhỏ $\delta x = (\delta p, \delta v, \delta\theta, \delta b_g, \delta b_a) \sim \mathcal{N}(0, P)$:** Luôn bám sát quanh số $0$, với sai số góc $\delta\theta \in \mathbb{R}^3$ chỉ có **3 chiều** (không thừa tham số, không Gimbal Lock!).
3. **Khi có phép đo mới (GPS, Camera, LiDAR):** Tính hiệu chỉnh $\delta\hat{x} = K\nu$, **bơm vào trạng thái danh định** ($R \leftarrow R\,\mathrm{Exp}(\delta\theta)$, $p \leftarrow p + \delta p$), rồi **đặt lại $\delta x \leftarrow 0$** (và cập nhật $P \leftarrow GPG^T$).
- Vì $\delta x$ luôn rất nhỏ (vài cm, dưới $1^\circ$), tuyến tính hóa trong ESKF **chính xác vượt trội** so với EKF thường!

### 3.3. UKF (Unscented Kalman Filter) — "Không cần viết Jacobian"
![Biến đổi phi tuyến: tuyến tính hóa so với unscented](../images/es-unscented.svg)

- **Bản chất:** Hãy nhìn hình trên khi đổi phép đo cực $(r, \beta)$ sang Đề-các $(x, y)$: đám mây thật có hình **quả chuối cong**. EKF chỉ nhìn độ dốc tại tâm nên đặt trung bình bị lệch và vẽ elip quá hẹp (tự tin ảo).
- **Cách UKF giải quyết:** Chọn một nhóm gọn **$2n + 1$ điểm đại diện (điểm sigma)** bằng phân rã Cholesky của $(n + \lambda)P$, đẩy thẳng từng điểm qua hàm phi tuyến thật $h(\chi_i)$, rồi tính lại trung bình và hiệp phương sai có trọng số. Kết quả bám sát trung bình và độ rộng của quả chuối mà **không cần tính bất kỳ ma trận Jacobian nào**!
- **Giới hạn:** Chi phí tăng nhanh khi số chiều $n$ lớn (không hợp làm SLAM với hàng nghìn mốc).

### 3.4. Particle Filter (Bộ lọc hạt / AMCL trong Nav2) — "Định vị toàn cục đa đỉnh"
- **Tình huống:** Bật nguồn robot giữa một hành lang đối xứng có hai khúc giống hệt nhau. Bộ lọc Kalman chỉ có 1 đỉnh Gauss nên bó tay; còn Particle Filter rải **500–2000 hạt giả thuyết** phủ khắp bản đồ.
- **Vòng lặp:** Mỗi hạt di chuyển theo odometry, nhận trọng số $w_i \propto p(z \mid x_i)$ theo mức độ khớp tia LiDAR với bản đồ. Khi số mẫu hiệu dụng $N_{\text{eff}} = 1 / \sum w_i^2 < N/2$ (chỉ còn ít hạt tốt sống sót), ta **lấy mẫu lại (resampling)** để nhân bản các hạt khớp đúng và xóa các hạt sai.
- **Giới hạn:** "Lời nguyền số chiều" — cực mạnh cho định vị 2D $(x, y, \theta)$ (3 chiều), nhưng gần như vô dụng ở không gian $> 6\text{–}8$ chiều vì cần hàng triệu hạt.

---

## 4. Factor Graph và Smoothing: Sức mạnh sửa lại quá khứ của SLAM

Các bộ lọc Kalman chỉ giữ **trạng thái hiện tại** và quên hết quá khứ. Nếu robot chạy một vòng $100\text{ m}$ quanh nhà kho bị trôi lệch $2\text{ m}$ rồi quay lại đúng cửa xuất phát, bộ lọc khó kéo thẳng lại cả quỹ đạo đã đi. **Factor Graph** giải quyết triệt để bài toán này bằng cách tối ưu **đồng thời toàn bộ quỹ đạo và bản đồ**:

$$
\hat{X} = \mathrm{argmin}_X \sum_i \lVert h_i(X_i) - z_i\rVert^2_{\Sigma_i}
$$

![Factor graph của một bài toán SLAM nhỏ](../images/es-factor-graph.svg)

![Factor Graph khép vòng (Loop Closure) và Biên hóa cửa sổ trượt](images/se-real-factor-graph-slam.svg)

- **Hình ảnh trực quan (Mạng lưới lò xo):**
  - Mỗi **nút tròn** là một biến cần tìm (pose robot $x_0, x_1, \dots$ hoặc tọa độ mốc $l_0, l_1$).
  - Mỗi **ô vuông (factor)** là một **sợi lò xo** biểu diễn phép đo (odometry, IMU, đo mốc, khép vòng), có độ cứng bằng nghịch đảo hiệp phương sai $\Sigma_i^{-1}$.
  - Khi robot quay về gặp lại điểm cũ, một **factor khép vòng (Loop Closure)** được nối vào như sợi dây chun kéo mạnh hai đầu quỹ đạo khớp lại, đồng thời phân bổ đều sai số trôi lên toàn bộ các nút dọc đường đi!
- **Ma trận thông tin thưa $\Lambda = \sum J_i^T \Sigma_i^{-1} J_i$:** Vì mỗi pose chỉ nối với vài pose kế cận và vài mốc nhìn thấy, hơn $99\%$ phần tử của $\Lambda$ bằng $0$ → giải được hàng chục nghìn pose trong vài mili-giây bằng Cholesky thưa hoặc **iSAM2** (chỉ tính lại nhánh đồ thị thực sự thay đổi).
- **Biên hóa (Marginalization) cho cửa sổ trượt:** Trong VIO chạy suốt nhiều giờ, ta không thể giữ mãi hàng triệu pose cũ. Ta dùng **phần bù Schur** $\Lambda_{\text{mới}} = \Lambda_{aa} - \Lambda_{ab}\Lambda_{bb}^{-1}\Lambda_{ba}$ để nén toàn bộ thông tin của các pose cũ sắp bỏ đi thành một **Prior Factor** gắn lên các pose còn lại trong cửa sổ trượt.
- **Khóa Gauge:** Phải có ít nhất một Prior Factor (hoặc đo GPS) để neo chặt gốc tọa độ, nếu không cả mạng lưới lò xo sẽ trôi tự do trong không gian!

---

## 5. Mô hình động học & cảm biến hay dùng trên Robot

![Mô hình robot vi sai, lực riêng gia tốc kế và trôi bậc hai IMU](images/se-real-motion-imu.svg)

### 5.1. Robot vi sai (Differential Drive) và Tích phân điểm giữa
Với hai bánh xe bán kính $r$ cách nhau một khoảng $b$ (ví dụ $r = 0{,}08\text{ m}$, $b = 0{,}40\text{ m}$), tốc độ góc đo từ encoder là $\omega_L, \omega_R$:
$$v = \frac{r}{2}(\omega_R + \omega_L), \qquad \omega = \frac{r}{b}(\omega_R - \omega_L)$$
- **Tại sao dùng tích phân điểm giữa** $x' = x + v\Delta t\cos(\theta + \frac{\omega\Delta t}{2})$ thay vì $\cos(\theta)$? Khi robot đang rẽ vòng cung, góc hướng trung bình trong bước $\Delta t$ là $\theta + \frac{\omega\Delta t}{2}$; dùng góc đầu $\theta$ (Euler) sẽ luôn cắt góc và gây sai số tích lũy hệ thống mỗi khi robot vào cua!
- **Mô hình đo khoảng cách – góc tới mốc:** $r = \sqrt{\Delta x^2 + \Delta y^2}$, $\beta = \mathrm{atan2}(\Delta y, \Delta x) - \theta$.

### 5.2. Mô hình Con quay, Gia tốc kế và Cú sốc "Lực riêng +9,81 m/s²"
- **Con quay (Gyroscope):** $\omega_m = \omega + b_g + n_g$ (vận tốc góc thật + bias trôi chậm + nhiễu trắng).
- **Gia tốc kế (Accelerometer):**
  $$a_m = R^T(a - g) + b_a + n_a$$
  Với quy ước $Z$ hướng lên, $g = [0,\ 0,\ -9{,}81]^T\text{ m/s}^2$.
  - **Sự thật vật lý hay gây nhầm lẫn:** Khi đặt IMU **nằm yên trên bàn** ($a = 0$, $R = I$), gia tốc kế **KHÔNG đọc 0**, mà đọc **$a_m = -g = +9{,}81\text{ m/s}^2$** hướng lên trời! Nó đo **lực riêng (phản lực của mặt bàn đẩy ngược trọng lực)**. Ngược lại, khi ném IMU rơi tự do trong không trung ($a = g$), gia tốc kế mới đọc gần $0$!
- **Vì sao KHÔNG BAO GIỜ chạy định vị chỉ bằng IMU thuần túy?**
  Gia tốc phải tích phân **2 lần** mới ra vị trí ($\iint b_a\, dt^2 = \frac{1}{2} b_a t^2$). Chỉ một sai lệch bias nhỏ xíu $b_a = 0{,}01\text{ m/s}^2$ (bằng $0{,}1\%$ trọng lực, rất bình thường với IMU MEMS giá rẻ) sau đúng **$60\text{ giây}$** sẽ gây trôi vị trí:
  $$\Delta p = \frac{1}{2} \times 0{,}01 \times 60^2 = \mathbf{18\text{ mét!}}$$
  Vì vậy IMU luôn phải kết hợp với Camera (VIO), LiDAR (LIO), hoặc Encoder/GPS để liên tục hiệu chỉnh bias!

---

## 6. IMU: Nhiễu, Biểu đồ Allan, Preintegration & Tính quan sát được

### 6.1. Đọc Datasheet IMU & Rời rạc hóa nhiễu (Cái bẫy $\sqrt{f}$!)
Trên datasheet của IMU (như BMI088, ICM-42688), nhà sản xuất ghi **mật độ nhiễu liên tục**, KHÔNG phải độ lệch chuẩn từng mẫu! Khi đưa vào ma trận $Q$ ở tần số lấy mẫu $f = 1/\Delta t$:
- **Nhiễu trắng gyro (ARW $\sigma_g$, rad/s/$\sqrt{\text{Hz}}$):** Độ lệch chuẩn mỗi mẫu **tăng lên** theo $\sqrt{f}$: $\sigma_{gd} = \sigma_g / \sqrt{\Delta t}$.
  - *Ví dụ số:* Datasheet ghi ARW $= 0{,}3^\circ/\sqrt{\text{h}} = 0{,}005^\circ/\text{s}/\sqrt{\text{Hz}}$. Chạy ở $200\text{ Hz}$ ($\Delta t = 0{,}005\text{ s}$, $\sqrt{200} \approx 14{,}14$), mỗi mẫu có độ lệch chuẩn $\sigma_{gd} \approx \mathbf{0{,}071^\circ/\text{s}}$ (lớn gấp 14 lần con số mật độ!). Nếu lấy nhầm con số liên tục nhét vào $Q$, bộ lọc sẽ bị **quá tin IMU 14 lần**!
  - Tuy nhiên sai số góc tích lũy chỉ do nhiễu trắng tăng chậm theo $\sigma_g \sqrt{t}$ (chỉ $0{,}3^\circ$ sau 1 giờ) — **bias không bù mới là thủ phạm chính gây trôi**.
- **Bước ngẫu nhiên của bias ($\sigma_{bg}, \sigma_{ba}$):** Ngược lại, rời rạc hóa bằng cách nhân $\sqrt{\Delta t}$: $\sigma_{bd} = \sigma_b \sqrt{\Delta t}$.

![Đường lệch Allan của một con quay](../images/es-allan.svg)

- **Cách đo nhiễu IMU thật bằng Đường lệch Allan (Allan Deviation):** Đặt robot đứng yên hoàn toàn trong $2\text{–}3\text{ giờ}$ ở nhiệt độ phòng ổn định rồi vẽ đồ thị log-log:
  - Đoạn dốc $-1/2$ tại $\tau = 1\text{ s}$ cho mật độ nhiễu trắng $N$ ($\sigma_g$).
  - Đáy phẳng cho độ bất ổn định bias $B \approx \sigma / 0{,}664$.
  - Đoạn dốc $+1/2$ tại $\tau = 3\text{ s}$ cho bước ngẫu nhiên bias $K$ ($\sigma_{bg}$).
  - **Kinh nghiệm xương máu:** Khi lắp IMU lên khung robot có động cơ rung, nhiễu thật luôn **ồn hơn datasheet từ 2 đến 10 lần** — hãy nhân thêm hệ số an toàn vào $Q$!

### 6.2. IMU Preintegration — "Gom 20 mẫu IMU 200 Hz thành 1 sợi lò xo duy nhất"
![IMU Preintegration giữa hai Keyframe và tính quan sát được VIO](images/se-real-preintegration.svg)

Camera chạy $10\text{–}20\text{ Hz}$ (cứ $50\text{–}100\text{ ms}$ có 1 keyframe), trong khi IMU chạy $200\text{ Hz}$ (có 10–20 mẫu IMU nằm giữa hai keyframe $i$ và $j$).
- **Vấn đề:** Trong Factor Graph, mỗi vòng lặp tối ưu Gauss–Newton sẽ thay đổi tư thế $R_i$ của keyframe $i$. Nếu tích phân IMU theo hệ tọa độ thế giới, ta sẽ phải **tích phân lại toàn bộ hàng nghìn mẫu IMU** sau mỗi vòng lặp — cực kỳ chậm!
- **Giải pháp Preintegration (Forster et al.):** Chuyển tích phân về **hệ tọa độ địa phương của keyframe $i$** để tạo ra đúng 1 phép đo tương đối $(\Delta R_{ij}, \Delta v_{ij}, \Delta p_{ij})$ hoàn toàn **độc lập với $(R_i, v_i, p_i)$**:
  $$R_j = R_i\,\Delta R_{ij}, \qquad v_j = v_i + g\Delta t_{ij} + R_i\,\Delta v_{ij}, \qquad p_j = p_i + v_i\Delta t_{ij} + \tfrac{1}{2}g\Delta t_{ij}^2 + R_i\,\Delta p_{ij}$$
- **Khi bias thay đổi một chút $\delta b$:** Vẫn không cần tích phân lại! Chỉ cần hiệu chỉnh bậc nhất bằng Jacobian: $\Delta R_{ij}(\bar{b}_g + \delta b_g) \approx \Delta R_{ij}(\bar{b}_g)\,\mathrm{Exp}\!\left(\frac{\partial \Delta R_{ij}}{\partial b_g}\delta b_g\right)$.

### 6.3. Tính quan sát được trong VIO & Covariance Intersection
- **4 bậc tự do không quan sát được trong VIO:** Không có GPS và la bàn, hệ không thể biết vị trí tuyệt đối $(x, y, z)$ và góc hướng toàn cục **Yaw**.
- **Những gì quan sát được:** **Roll và Pitch** luôn quan sát được vì gia tốc kế "cảm nhận" được vector trọng lực $g$ kéo thẳng xuống đất. **Tỉ lệ mét (scale)** của camera đơn **chỉ quan sát được khi robot có gia tốc $a \neq 0$** (tăng tốc, phanh, vào cua) — đó là lý do phải lắc nhẹ drone/điện thoại khi khởi tạo VIO!
- **Lỗi "tự tin ảo" của EKF và cách sửa FEJ:** Khi EKF tuyến tính hóa tại các ước lượng thay đổi theo thời gian, sai số xấp xỉ khiến bộ lọc "tưởng nhầm" mình quan sát được góc Yaw, làm phương sai $P$ co nhỏ giả tạo. Cách sửa là **First-Estimates Jacobian (FEJ)** (khóa điểm tuyến tính hóa đầu tiên) hoặc dùng **Invariant EKF**.
- **Gộp hai ước lượng có tương quan chưa biết (Covariance Intersection):** Khi hai robot chia sẻ bản đồ con cho nhau (cả hai có thể từng dùng chung thông tin gốc), ta không được dùng cập nhật Kalman thường (sẽ làm $P$ nhỏ giả tạo). Thay vào đó dùng **Covariance Intersection**: $P^{-1} = \omega P_a^{-1} + (1 - \omega) P_b^{-1}$ với $\omega \in [0, 1]$ — luôn đảm bảo an toàn, không bao giờ tự tin ảo!

---

## 7. Kiểm tra tính nhất quán: Làm sao biết bộ lọc đang "nói dối"?

Một bộ lọc có quỹ đạo nhìn "mượt đẹp" chưa chắc đã đúng — nó có thể đang **tự tin ảo** ($P$ báo sai số $\pm 2\text{ cm}$ nhưng thực tế robot đã lệch $50\text{ cm}$!). Kỹ sư dùng hai chỉ số thống kê chuẩn $\chi^2$ để "khám bệnh" bộ lọc:

![Kiểm tra tính nhất quán NIS, lọc nhiễu Gating và bảng chẩn đoán lỗi](images/se-real-nis-gating.svg)

1. **NIS (Normalized Innovation Squared — KHÔNG cần ground-truth!):**
   $$\mathrm{NIS}_k = \nu_k^T S_k^{-1} \nu_k$$
   - Chạy được **ngay trên robot thật ngoài hiện trường** vì chỉ cần innovation $\nu$ và $S$ của chính bộ lọc!
   - Nếu bộ lọc nhất quán, giá trị trung bình của NIS phải xấp xỉ **số chiều phép đo $k$** (ví dụ đo GPS 2D $(x, y)$ thì $\overline{\mathrm{NIS}} \approx 2$).
2. **NEES (Normalized Estimation Error Squared — cần ground-truth):**
   $$\mathrm{NEES}_k = e_k^T P_k^{-1} e_k$$
   - Dùng trong mô phỏng (Gazebo) hoặc phòng bắt chuyển động (Vicon/OptiTrack). Bộ lọc nhất quán khi trung bình NEES xấp xỉ **số chiều trạng thái $n$**.
3. **Lọc bỏ phép đo đột biến (Chi-square Gating):**
   - Trước khi cập nhật phép đo mới, kiểm tra $\nu^T S^{-1} \nu > \chi^2_{k;\, 0{,}95}$ (ngưỡng $3{,}84$ cho $k=1$; $5{,}99$ cho $k=2$; $7{,}81$ cho $k=3$).
   - Nếu vượt ngưỡng (ví dụ GPS bị dội tường nhảy vọt $10\text{ m}$ hoặc LiDAR quét nhầm người đi ngang), **bỏ qua phép đo đó ngay lập tức** để bảo vệ trạng thái!
4. **Đọc triệu chứng NIS để sửa đúng bệnh:**
   - **NIS quá lớn:** Đặt $Q$ hoặc $R$ quá nhỏ (tự tin ảo), sai mô hình động học, hoặc **lệch mốc thời gian** giữa các cảm biến.
   - **NIS quá nhỏ:** Đặt $Q$ hoặc $R$ quá lớn (bộ lọc quá rụt rè, trễ pha).
   - **Innovation $\nu$ lệch hẳn khỏi $0$ (không dao động quanh $0$):** Còn bias chưa ước lượng hoặc sai ngoại tham số lắp đặt cảm biến (extrinsic).
   - **Innovation tương quan theo thời gian (kéo dài cùng dấu nhiều bước liên tiếp):** Nhiễu cảm biến không phải nhiễu trắng (ví dụ GPS đa đường) hoặc $Q$ đang thiếu bậc tự do.

---

## 8. Những cái bẫy thực chiến (Và hậu quả thật trên Robot)

| Cái bẫy trong code | Chuyện gì xảy ra trên thực tế? | Cách sửa đúng |
|---|---|---|
| Không chuẩn hóa góc trong innovation $\nu$ | Robot ở $1^\circ$, cảm biến đo $359^\circ$ → $\nu = +358^\circ$ thay vì $-2^\circ$ → robot quay tít mù! | Luôn đưa góc về $(-\pi, \pi]$ bằng `atan2(sin(d), cos(d))`. |
| Đặt hiệp phương sai cảm biến $R = 0$ | Bộ lọc tin cảm biến $100\%$, chỉ 1 nhiễu nhỏ cũng làm trạng thái nhảy loạn hoặc lỗi chia $0$. | Luôn đặt $R$ bằng phương sai nhiễu vật lý thật (có sàn dương nhỏ). |
| Đưa cùng một nguồn dữ liệu vào 2 lần | Ví dụ vừa nạp vận tốc bánh xe vừa nạp vị trí tích phân từ chính bánh xe đó → bộ lọc tưởng có 2 cảm biến độc lập, $P$ co nhỏ giả tạo! | Chỉ đưa mỗi nguồn thông tin độc lập vào đúng một lần (hoặc dùng Covariance Intersection). |
| Bỏ qua độ trễ & đồng bộ thời gian | Robot chạy $1\text{ m/s}$ mà camera trễ $50\text{ ms}$ so với IMU → lệch vị trí ngay $\mathbf{5\text{ cm}}$ ở mỗi khung hình! | Đồng bộ phần cứng (PTP / trigger) hoặc ước lượng $\Delta t$ và bù độ trễ theo hàng đợi thời gian. |
| $P$ mất đối xứng sau hàng nghìn bước | Phân rã Cholesky ném ngoại lệ `Not Positive Definite` làm crash node định vị giữa lúc robot đang chạy. | Dùng **dạng Joseph** và ép `P = 0.5 * (P + P.T)` sau mỗi lần cập nhật. |
| Nhầm mật độ nhiễu datasheet với $\sigma$ mẫu | Ở $200\text{ Hz}$, ma trận $Q$ sai lệch hệ số $\sqrt{200} \approx 14$ lần → bộ lọc mất nhất quán nặng. | Luôn chia $\sqrt{\Delta t}$ cho nhiễu trắng và nhân $\sqrt{\Delta t}$ cho bước ngẫu nhiên bias. |
| Cộng thẳng sai số góc vào quaternion | $q + \delta q$ phá vỡ chuẩn $\lVert q\rVert = 1$ và gây sai số lớn khi quay nhanh. | Dùng $q \leftarrow q \otimes \mathrm{Exp}(\delta\theta)$ rồi chuẩn hóa lại quaternion. |
| Khởi tạo VIO khi robot đứng yên | Không có gia tốc → tỉ lệ camera đơn và bias gia tốc kế không quan sát được → hệ thống ước lượng tỉ lệ sai hoàn toàn. | Di chuyển robot/drone có gia tốc và xoay nhẹ đủ trục trong vài giây đầu khởi tạo. |

---

## Tóm lại một câu cho mỗi chương

1. **Lọc Bayes:** Vòng lặp bất tận giữa *Dự đoán* (di chuyển làm tăng bất định) và *Hiệu chỉnh* (đo cảm biến làm sắc nét lại niềm tin).
2. **Lọc Kalman tuyến tính:** Trung bình có trọng số tối ưu theo độ lợi $K = P^- H^T S^{-1}$, luôn dùng dạng Joseph để giữ $P$ bền vững số học.
3. **Bộ lọc phi tuyến:** Chọn **ESKF** cho IMU/Drone (sai số quay 3 chiều luôn nhỏ), **UKF** khi khó viết Jacobian, và **Particle Filter** cho định vị 2D đa đỉnh toàn cục.
4. **Factor Graph & Smoothing:** Biểu diễn SLAM như mạng lưới lò xo để **khép vòng (Loop Closure)** kéo thẳng cả quỹ đạo, và dùng biên hóa Schur cho cửa sổ trượt thời gian thực.
5. **Mô hình động học & IMU:** Dùng tích phân điểm giữa cho robot vi sai; nhớ gia tốc kế đứng yên đọc $+9{,}81\text{ m/s}^2$ và bias chỉ $0{,}01\text{ m/s}^2$ làm trôi $18\text{ m}$ sau $60\text{ s}$.
6. **IMU nhiễu & Preintegration:** Đừng quên hệ số $\sqrt{\Delta t}$ khi rời rạc hóa datasheet; Preintegration gom 20 mẫu IMU thành 1 factor tương đối độc lập pose đầu; VIO cần gia tốc để quan sát tỉ lệ.
7. **Kiểm tra nhất quán:** Theo dõi **NIS** (trung bình $\approx k$) ngay trên robot thật để bắt lỗi tự tin ảo và dùng ngưỡng $\chi^2$ (Gating) chặn cảm biến đột biến.
8. **Lỗi hay gặp:** Chuẩn hóa góc innovation về $(-\pi, \pi]$, đồng bộ mốc thời gian, không nạp trùng nguồn đo và luôn giữ đối xứng cho ma trận $P$.
