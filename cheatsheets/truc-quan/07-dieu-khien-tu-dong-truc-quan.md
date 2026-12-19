# 07. Điều khiển tự động — Hiểu sâu qua thế giới thực (Động cơ, Robot tự cân bằng & Nav2)

> **Tài liệu đồng hành cùng:** [07-dieu-khien-tu-dong.md](../07-dieu-khien-tu-dong.md) (bản tóm tắt công thức để tra cứu nhanh).
>
> **Cách đọc hiệu quả:** Hãy theo chân **một robot tự hành** đang chở hàng trong nhà kho: bên trong có **vòng điều khiển dòng điện FOC 20 kHz**, **vòng PID tốc độ bánh xe 1 kHz** trên STM32, **bộ điều khiển bám làn / tránh vật cản Nav2 50 Hz** trên máy tính nhúng, và một phiên bản **robot tự cân bằng hai bánh** chạy LQR. Mọi hàm truyền, biên dự trữ hay ma trận không gian trạng thái đều tương ứng trực tiếp với việc robot chạy êm như lụa hay rung giật, đâm tường.

---

## 1. Vòng phản hồi: Cuộc chiến không hồi kết giữa Leo dốc ($d$) và Nhiễu đo ($n$)

Trong điều khiển vòng hở, nếu bạn cấp đúng 6 V cho động cơ để robot chạy $1{,}0\text{ m/s}$ trên sàn phẳng, thì ngay khi robot chở thêm hàng hoặc leo dốc $10^\circ$, tốc độ sẽ tụt thê thảm. **Vòng phản hồi (Feedback)** đo tốc độ thật $y$ từ encoder, so với điểm đặt $r$, rồi tự động bù điện áp để giữ vững tốc độ.

![Sơ đồ khối vòng điều khiển phản hồi](../images/ct-loop.svg)

![Vòng phản hồi Tốc độ Robot và Định luật bất biến S + T = 1](images/ctl-real-loop-st.svg)

### 1.1. Ba đường truyền đi tới đầu ra $y$ (với hàm truyền vòng hở $L = CGH$)
Nhìn nửa trái hình trên, trên bánh xe robot luôn có 3 tác nhân đồng thời đẩy kéo đầu ra $y$:
1. **Lệnh tốc độ $r \to y$:** $\dfrac{CG}{1 + L}$ (khi $H = 1$, đây chính là **hàm bù nhạy $T = \dfrac{L}{1+L}$**). Ở tần số thấp (khi người dùng hoặc Nav2 đổi tốc độ), ta muốn $\lvert L\rvert \gg 1$ để $T \approx 1 \Rightarrow$ **robot bám sát lệnh $r$**.
2. **Nhiễu tải $d \to y$ (leo dốc, sàn nhám, chở hàng nặng):** $\dfrac{G}{1 + L} = G \cdot S$, với **$S = \dfrac{1}{1+L}$ là hàm nhạy (Sensitivity)**. Muốn dốc $10^\circ$ không làm robot tụt tốc, ta cần $\lvert S\rvert \ll 1$, tức **$\lvert L\rvert$ phải thật lớn ở tần số thấp**.
3. **Nhiễu đo $n \to y$ (nhiễu lượng tử encoder, nhiễu rung cảm biến ở tần số cao):** $-\dfrac{L}{1 + L} = -T$. Nếu $\lvert L\rvert$ vẫn lớn ở tần số cao, bộ điều khiển sẽ tưởng nhiễu đo là xe đang giật → đánh điện áp ngược lại loạn xạ làm nóng động cơ! Vì vậy ở tần số cao, ta bắt buộc phải ép **$\lvert L\rvert \ll 1$** để $\lvert T\rvert \to 0$.

### 1.2. Định luật bảo toàn $S(j\omega) + T(j\omega) \equiv 1$ — "Không có bữa trưa miễn phí"
Nhìn nửa phải hình trên: ở **cùng một tần số**, bạn **không thể** vừa làm $|S| \to 0$ (khử nhiễu tải) vừa làm $|T| \to 0$ (khử nhiễu đo) vì tổng của chúng luôn bằng $1$!
- **May mắn của thế giới vật lý:** Nhiễu tải (lên dốc, chở hàng) thay đổi **chậm** (tần số thấp, $< 2\text{ Hz}$), còn nhiễu đo cảm biến thường ở **tần số cao** ($> 20\text{ Hz}$).
- Nhiệm vụ của kỹ sư thiết kế bộ điều khiển (Loop Shaping) là đặt **tần số cắt băng thông $\omega_c$ nằm gọn ở khoảng giữa**: đủ cao để chống dốc và bám lệnh nhanh, nhưng đủ thấp để không khuếch đại nhiễu cảm biến!

---

## 2. Đáp ứng thời gian: Đọc "tính cách" của Robot qua hai con số $\zeta$ và $\omega_n$

### 2.1. Hệ bậc một $G(s) = \dfrac{K}{\tau s + 1}$ — "Động cơ DC đơn giản & Mạch nhiệt"
- Hằng số thời gian $\tau$ là thước đo độ "lì" của hệ: sau $1\tau$ hệ đạt **$63{,}2\%$** giá trị cuối; sau **$4\tau$** hệ nằm gọn trong dải **$\pm 2\%$** (coi như đã xác lập).
- Ví dụ: động cơ bánh xe có $\tau = 50\text{ ms} \Rightarrow$ khi cấp điện áp bậc thang, sau $50\text{ ms}$ xe đạt $63{,}2\%$ tốc độ, sau $200\text{ ms}$ xe ổn định hoàn toàn. Hệ bậc một **không bao giờ vọt lố**.

### 2.2. Hệ bậc hai $G(s) = \dfrac{\omega_n^2}{s^2 + 2\zeta\omega_n s + \omega_n^2}$ — "Hầu hết vòng kín thực tế"
Khi gắn thêm bộ điều khiển PI/PID vào động cơ, vòng kín thường hành xử như một hệ bậc hai chuẩn, đặc trưng bởi **tần số tự nhiên $\omega_n$** (tốc độ phản ứng) và **hệ số tắt dần $\zeta$** (độ êm ái).

![Đáp ứng bước theo hệ số tắt dần](../images/ct-damping.svg)

![Chỉ tiêu Đáp ứng thời gian (Bậc 2) và Sai số tĩnh (Khâu tích phân)](images/ctl-real-step-specs.svg)

| Chỉ tiêu ($0 < \zeta < 1$) | Công thức | Ý nghĩa trực quan trên Robot |
|---|---|---|
| **Độ vọt lố** | $M_p = e^{-\pi\zeta/\sqrt{1-\zeta^2}}$ | Chỉ phụ thuộc **duy nhất vào $\zeta$**! $\zeta = 0{,}5 \Rightarrow M_p \approx 16\%$; $\zeta = 0{,}707 \Rightarrow M_p \approx 4{,}3\%$; $\zeta \ge 1 \Rightarrow$ không vọt lố. |
| **Thời gian đạt đỉnh** | $t_p = \dfrac{\pi}{\omega_n\sqrt{1-\zeta^2}}$ | Mất bao lâu để tốc độ vọt tới đỉnh đầu tiên. |
| **Thời gian xác lập $\pm 2\%$** | $t_s \approx \dfrac{4}{\zeta\omega_n}$ | Phụ thuộc vào tích **$\zeta\omega_n$** (tốc độ tắt dần của đường bao hàm mũ $e^{-\zeta\omega_n t}$). |
| **Thời gian sườn lên 10–90%** | $t_r \approx \dfrac{1{,}8}{\omega_n}$ ($\zeta \approx 0{,}5$) | Muốn xe vọt nhanh, phải tăng băng thông $\omega_n$. |

### 2.3. Ví dụ thiết kế thực tế từ yêu cầu bài toán
Giả sử sếp giao chỉ tiêu cho vòng tốc độ bánh xe: khi ra lệnh tăng từ $0 \to 1{,}0\text{ m/s}$, tốc độ **không được vọt quá $1{,}15\text{ m/s}$ ($M_p \le 15\%$)** và phải **ổn định trong dải $\pm 2\%$ trước $200\text{ ms}$ ($t_s \le 0{,}2\text{ s}$)**:
1. Từ $M_p \le 0{,}15$: $\zeta \ge \dfrac{-\ln(0{,}15)}{\sqrt{\pi^2 + \ln^2(0{,}15)}} \approx 0{,}517$.
2. Từ $t_s \le 0{,}2\text{ s}$: $\zeta\omega_n \ge \dfrac{4}{0{,}2} = 20 \Rightarrow \omega_n \ge \dfrac{20}{0{,}517} \approx 38{,}7\text{ rad/s}$ ($\approx 6{,}2\text{ Hz}$).
Chỉ bằng 2 dòng tính nhẩm, bạn đã biết chính xác vị trí cặp cực vòng kín cần đặt!

---

## 3. Sai số tĩnh: Tại sao chỉ dùng khâu P thì Robot luôn "hụt đích"?

Hãy nhìn nửa phải hình `ctl-real-step-specs.svg` phía trên:
- Giả sử robot cần giữ tốc độ **$1{,}0\text{ m/s}$** trên sàn có ma sát lăn (cần tối thiểu $4\text{ V}$ để thắng ma sát).
- Nếu bạn chỉ dùng **bộ điều khiển tỉ lệ P** ($u = K_p \cdot e$ — hệ **Type 0**, không có khâu tích phân): giả sử robot đạt đúng $1{,}0\text{ m/s}$, lúc đó sai số $e = 0 \Rightarrow$ lệnh điện áp $u = K_p \cdot 0 = 0\text{ V}$ → **động cơ tắt lịm và xe chậm lại ngay!**
- Vì thế, hệ Type 0 **bắt buộc phải chấp nhận một sai số tĩnh vĩnh viễn** $e_{ss} = \dfrac{1}{1 + K_p}$ (ví dụ chỉ chạy $0{,}85\text{ m/s}$) để tạo ra phần sai số $0{,}15\text{ m/s}$ nuôi điện áp $4\text{ V}$ thắng ma sát!
- **Phép màu của khâu tích phân $1/s$ (Hệ Type 1):** Khâu I cộng dồn sai số theo thời gian. Ngay cả khi sai số $e$ đã tiến về đúng $0$, bộ nhớ tích phân `i_term` vẫn giữ nguyên giá trị $4\text{ V}$ để gánh ma sát → **triệt tiêu hoàn toàn sai số tĩnh ($e_{ss} = 0$) với lệnh bậc thang**!

| Số khâu tích phân trong $L(s)$ | Bám lệnh hằng (Giữ tốc độ $1\text{ m/s}$) | Bám lệnh dốc (Bám mục tiêu chạy đều) | Bám lệnh parabol (Bám mục tiêu tăng tốc đều) |
|---|---|---|---|
| **0 (Chỉ dùng P)** | Hụt đích $\dfrac{1}{1+K_p}$ | Tụt lại xa dần ($\infty$) | $\infty$ |
| **1 (Thêm khâu I — PI/PID)** | **Chính xác $0$** | Trễ sau một khoảng cố định $\dfrac{1}{K_v}$ | $\infty$ |
| **2 (2 khâu tích phân)** | **Chính xác $0$** | **Chính xác $0$** | Trễ cố định $\dfrac{1}{K_a}$ |

*(Lưu ý: Bảng trên chỉ đúng khi vòng kín **ổn định** — thêm quá nhiều khâu tích phân sẽ làm mất pha rất mạnh và dễ khiến hệ mất ổn định!)*

---

## 4. Ổn định & Biên dự trữ: Tại sao trễ mạng CAN 25 ms làm Robot rung giật?

Một bộ điều khiển có thể chạy hoàn hảo trên mô phỏng máy tính, nhưng vừa nạp lên robot thật là bánh xe rung bần bật rồi mất kiểm soát. Nguyên nhân 90% đến từ **biên độ dự trữ (GM)** và **pha dự trữ (PM)** bị **độ trễ thời gian** ăn mòn.

![Biên độ dự trữ và pha dự trữ](../images/ct-margins.svg)

![Trễ mạng CAN / ZOH ăn mòn Pha dự trữ như thế nào?](images/ctl-real-margins-delay.svg)

### 4.1. Bản chất vật lý của sự mất ổn định (Góc pha $-180^\circ$)
- Phản hồi âm là **trừ đi** sai số để kéo hệ về đúng vị trí.
- Nhưng nếu tín hiệu đi qua động cơ, cảm biến và mạng truyền thông bị trễ đúng **nửa chu kỳ ($-180^\circ$)**, thì lệnh "kéo lại" lại đến **đúng lúc xe đang lao theo chiều ngược lại** → phản hồi âm biến thành **phản hồi dương (đẩy thêm đà như đẩy xích đu)**!
- Nếu tại tần số bị trễ $-180^\circ$ đó mà độ lợi vòng hở $\lvert L\rvert \ge 1$, mỗi nhịp lắc lại mạnh hơn nhịp trước → **hệ nổ (mất ổn định)**.

### 4.2. Hai chỉ số "dây bảo hiểm" và công thức ăn mòn do trễ
- **Pha dự trữ (Phase Margin — PM):** Tại tần số cắt $\omega_{gc}$ (nơi $\lvert L\rvert = 1$), pha của hệ còn cách ngưỡng chết $-180^\circ$ bao nhiêu độ? $\mathrm{PM} = 180^\circ + \angle L(j\omega_{gc})$.
  - **Chuẩn công nghiệp:** Nhắm **$\mathrm{PM} = 45^\circ\text{–}60^\circ$**. Nhớ quy tắc đổi nhanh cực tiện: **$\zeta \approx \mathrm{PM}/100$** (ví dụ $\mathrm{PM} = 55^\circ \Rightarrow \zeta \approx 0{,}55$, đáp ứng êm đẹp; $\mathrm{PM} = 15^\circ \Rightarrow \zeta \approx 0{,}15$, xe rung giật liên hồi!).
- **Biên độ dự trữ (Gain Margin — GM):** Tại tần số pha chạm $-180^\circ$, bạn còn có thể tăng độ lợi lên bao nhiêu dB trước khi hệ nổ? $\mathrm{GM} = -20\log_{10}\lvert L\rvert$. **Chuẩn công nghiệp: $\mathrm{GM} \ge 6\text{ dB}$** (tức chịu được sai lệch tải/độ lợi gấp 2 lần mà vẫn an toàn).
- **Kẻ thù giấu mặt — Độ trễ $T_d$:** Một độ trễ thuần $T_d$ không đổi biên độ nhưng làm tụt pha đúng:
  $$\Delta\phi = \omega_{gc} T_d \cdot \frac{180}{\pi}\text{ (độ)}$$
  Nhìn hình trên: với vòng tốc độ có $\omega_{gc} = 20\text{ rad/s}$, chỉ cần cộng dồn trễ **ZOH ($T_s/2$)** + trễ truyền gói **bus CAN** + trễ tính toán bằng **$T_d = 25\text{ ms}$**, bạn lập tức bị ăn mất $20 \times 0{,}025 \times 57{,}3 \approx \mathbf{28{,}6^\circ}$ pha dự trữ! Từ mức an toàn $51^\circ$, PM tụt thẳng xuống $22^\circ$ và bánh xe bắt đầu rung!

### 4.3. Kiểm tra ổn định nhanh bằng Đại số (Routh–Hurwitz & Nyquist)
- **Miền liên tục ($s$):** Ổn định khi mọi cực vòng kín nằm nửa trái ($\mathrm{Re}(s) < 0$). Kiểm tra nhanh không cần giải nghiệm bằng **Routh**:
  - Bậc 2 ($s^2 + as + b$): ổn định $\iff a > 0,\ b > 0$.
  - Bậc 3 ($s^3 + as^2 + bs + c$): ổn định $\iff a, b, c > 0$ và **$ab > c$**.
- **Miền rời rạc ($z$):** Mọi cực vòng kín nằm trong vòng tròn đơn vị ($\lvert z\rvert < 1$).
- **Tiêu chuẩn Nyquist ($Z = N + P$):** Dùng được cho cả hệ có **trễ thời gian $e^{-sT_d}$** hoặc hệ vòng hở vốn đã không ổn định (như robot tự cân bằng 2 bánh, $P > 0$): đếm số vòng đường cong $L(j\omega)$ quay quanh điểm tới hạn $-1$.

---

## 5. PID thực chiến & Điều khiển tầng (Cascade)

$$u(t) = K_p e + K_i\int_0^t e\,ds + K_d\frac{de}{dt} = K_p\left(e + \frac{1}{T_i}\int_0^t e\,ds + T_d\frac{de}{dt}\right)$$

![So sánh đáp ứng P, PI, PID khi đổi điểm đặt và có nhiễu tải](../images/ct-pid.svg)

### 5.1. Trực giác "Người lái xe" cho ba khâu P, I, D
Hãy tưởng tượng bạn đang lái xe giữ đúng vạch giữa làn đường:
- **P (Hiện tại — Lò xo):** Càng lệch vạch nhiều, bạn đánh vô lăng về tâm càng mạnh. Tăng $K_p$ giúp phản ứng nhanh hơn, giảm sai số tĩnh, nhưng tăng quá sẽ gây **vọt lố và lắc**.
- **I (Quá khứ — Trí nhớ bù gió ngang):** Nếu gió thổi ngang liên tục làm xe cứ lệch nhẹ sang phải mãi, bạn ghi nhớ lỗi cũ và giữ vô lăng nghiêng nhẹ sang trái để triệt tiêu hẳn độ lệch về 0. Tăng $K_i$ xóa sạch sai số tĩnh nhưng dễ gây **vọt lố và chậm xác lập**.
- **D (Tương lai — Giảm chấn):** Nếu thấy xe đang lao rất nhanh về phía vạch giữa, bạn **nhả lái sớm** trước khi tới tâm để khỏi vọt sang làn bên kia! Tăng $K_d$ giúp **giảm mạnh vọt lố và rút ngắn thời gian xác lập**, nhưng lại rất nhạy với nhiễu cảm biến tần số cao.

### 5.2. Chỉnh tham số PID bài bản: Ziegler–Nichols vs SIMC
- **Ziegler–Nichols vòng kín:** Tắt I và D, tăng dần $K_p$ tới lúc hệ dao động điều hòa ổn định (độ lợi tới hạn $K_u$, chu kỳ $T_u$), rồi đặt $K_p = 0{,}6 K_u,\ T_i = T_u/2,\ T_d = T_u/8$. *Lưu ý thực tế:* Bộ số này khá "hung hăng" (vọt lố thường 25–40%), chỉ nên dùng làm điểm xuất phát rồi hạ dần $K_p$.
- **SIMC (Simple Internal Model Control — Cực ưa chuộng trong công nghiệp):** Đo mô hình bậc một có trễ $\dfrac{K e^{-\theta s}}{\tau s + 1}$ từ đáp ứng bước thực tế, chọn hằng số thời gian vòng kín mong muốn $\tau_c = \theta$, rồi tính thẳng PI:
  $$K_p = \frac{\tau}{K(\tau_c + \theta)}, \qquad T_i = \min\!\big(\tau,\ 4(\tau_c + \theta)\big)$$
  Cho đáp ứng vừa nhanh, vừa cực kỳ êm và bền vững (PM đẹp ~60°)!

### 5.3. Hai nâng cấp BẮT BUỘC khi viết code PID thật (Không có trong sách giáo khoa cơ bản!)

![Hai cái bẫy chết người của PID thực tế: Bão hòa tích phân và Xung đạo hàm](images/ctl-real-pid-windup.svg)

Hãy đối chiếu hình trên với đúng 9 dòng code C chuẩn công nghiệp trong cheatsheet gốc:
```c
float pid(float r, float y) {
    float e  = r - y;
    d += alpha * (-(y - y_prev) / Ts - d);       /* (1) D trên đo lường y, có lọc thông thấp */
    y_prev = y;
    float u0 = Kp * e + i_term + Kd * d;
    float u  = clamp(u0, u_min, u_max);          /* Giới hạn vật lý: ví dụ ±12 V */
    i_term  += Ts * (Ki * e + (u - u0) / Tt);    /* (2) Chống bão hòa tích phân (Back-calculation) */
    return u;
}
```
1. **Chống bão hòa tích phân (Anti-Windup):** Khi bánh robot bị kẹt ngưỡng cửa, lệnh `u0` đòi $30\text{ V}$ nhưng pin chỉ cấp tối đa `u = 12 V`. Nếu không có số hạng `+(u - u0) / Tt` (mang dấu âm khi bão hòa), `i_term` sẽ tích tụ khổng lồ trong vài giây kẹt bánh; đến lúc thoát kẹt, xe lao vọt đi mất kiểm soát! Số hạng hồi tiếp `(u - u0)/Tt` tự động xả bớt phần tích phân dư ngay lập tức.
2. **Đạo hàm trên phép đo có lọc (`-(y - y_prev)/Ts`):** Khi Nav2 đổi lệnh tốc độ đột ngột từ $0 \to 1\text{ m/s}$, đạo hàm của sai số $de/dt = dr/dt - dy/dt$ sẽ bùng ra một **gai xung $dr/dt$ khổng lồ** làm giật vỡ bánh răng (Derivative Kick)! Đổi sang lấy $-dy/dt$ (vì $dr/dt = 0$ khi $r$ giữ hằng) kết hợp lọc EMA `alpha` giúp vừa giảm chấn êm, vừa bảo vệ cơ khí và không khuếch đại nhiễu encoder.

### 5.4. Điều khiển tầng (Cascade Control): Kiến trúc 3 vòng lồng nhau của mọi Robot hiện đại

![Điều khiển tầng (Cascade Control) chuẩn công nghiệp trên Robot tự hành](images/ctl-real-cascade.svg)

Thay vì dùng một bộ PID duy nhất để đổi từ **vị trí (m)** thẳng ra **PWM động cơ**, mọi robot và tay máy công nghiệp đều tách thành **3 vòng lồng nhau**:
- **Vòng trong cùng (Dòng điện / Mô-men — 20 kHz, BW ~1,5 kHz):** Khử ngay sụt áp pin và biến động điện trở cuộn dây, biến động cơ thành nguồn tạo mô-men tuyến tính tức thì.
- **Vòng giữa (Tốc độ bánh xe — 1 kHz, BW ~80 Hz):** Khử ma sát và độ dốc sàn, giúp bánh xe quay đúng vận tốc yêu cầu.
- **Vòng ngoài cùng (Vị trí / Quỹ đạo Nav2 — 50 Hz, BW ~5 Hz):** Dẫn robot đi đúng đường trên bản đồ SLAM.
- **Quy tắc vàng:** Băng thông vòng trong phải **nhanh hơn vòng ngoài 5–10 lần** để vòng ngoài có thể coi vòng trong như một khâu phản ứng tức thì không trễ. Khi tinh chỉnh trên robot thật, **bắt buộc chỉnh từ trong ra ngoài**: Dòng $\to$ Tốc độ $\to$ Vị trí!

---

## 6. Không gian trạng thái, LQR & MPC: Khi PID không còn đủ sức

PID rất tuyệt cho hệ **1 đầu vào – 1 đầu ra (SISO)** như 1 động cơ. Nhưng với **robot tự cân bằng hai bánh** (1 lực đẩy bánh xe nhưng phải kiểm soát đồng thời **4 trạng thái**: vị trí $p$, vận tốc $\dot{p}$, góc nghiêng $\theta$, tốc độ góc $\dot{\theta}$) hoặc xe tự lái có ràng buộc tường/vật cản, ta chuyển sang **Không gian trạng thái (State-Space)**:

$$\dot{x} = Ax + Bu, \qquad y = Cx + Du$$

![Không gian trạng thái (LQR + Observer) và Dự báo có ràng buộc (MPC)](images/ctl-real-ss-lqr-mpc.svg)

### 6.1. Bốn khái niệm cốt lõi của Không gian trạng thái
1. **Điều khiển được ($\mathrm{rank}[B, AB, \dots, A^{n-1}B] = n$):** Động cơ có đủ quyền lực để lái **mọi** biến trạng thái tới đích không? (Ví dụ: xe bị hỏng khớp lái thì không thể điều khiển được phương ngang).
2. **Quan sát được ($\mathrm{rank}[C; CA; \dots; CA^{n-1}] = n$):** Từ vài cảm biến đo được $y$ (ví dụ chỉ đo góc nghiêng $\theta$ và vị trí bánh $p$), ta có suy ngược ra được toàn bộ trạng thái ẩn ($\dot{p}, \dot{\theta}$) không?
3. **Bộ quan sát (Observer / Kalman Filter):** $\dot{\hat{x}} = A\hat{x} + Bu + L(y - C\hat{x})$. Dùng mô hình vật lý để dự đoán trạng thái $\hat{x}$, rồi liên tục sửa sai bằng độ lệch đo thực tế $(y - C\hat{x})$ nhân với độ lợi $L$ (cực của $A - LC$ quyết định tốc độ hội tụ ước lượng).
4. **Phản hồi trạng thái ($u = -K\hat{x}$) & LQR:** Thay vì dò tay từng hệ số $K_1, K_2, K_3, K_4$, **LQR (Linear–Quadratic Regulator)** cho bạn chọn hai ma trận trọng số cực trực quan:
   $$J = \int_0^\infty (x^T Q x + u^T R u)\,dt$$
   - **$Q$** phạt sai số trạng thái (tăng $Q_{\theta}$ để robot dựng thẳng cực gắt).
   - **$R$** phạt năng lượng điều khiển (tăng $R$ để tiết kiệm pin, động cơ chạy dịu).
   Giải phương trình Riccati offline 1 lần ra đúng ma trận độ lợi tối ưu $K = R^{-1}B^T P$. Lúc chạy trên STM32, LQR **chỉ tốn đúng 4 phép nhân cộng** `u = -(k1*p + k2*v + k3*theta + k4*omega)` — nhanh như chớp!
5. **Rời rạc hóa ZOH cho code nhúng:** $A_d = e^{AT_s},\ B_d = \int_0^{T_s} e^{As}ds\, B$ (tính bằng `scipy.signal.cont2discrete`) chuyển chính xác mô hình liên tục sang chu kỳ lấy mẫu $T_s$ của vi điều khiển.

### 6.2. Khi nào chọn LQR, khi nào chọn MPC?
Nhìn nửa phải hình trên:
- **LQR:** Siêu nhẹ (vài micro-giây trên MCU), tối ưu toàn cục, **nhưng không biết gì về ràng buộc cứng** (nó có thể đòi góc lái $60^\circ$ dù bánh chỉ quay được $30^\circ$, hoặc cắt cua chạm vào thùng hàng).
- **MPC (Model Predictive Control):** Ở mỗi chu kỳ (ví dụ $20\text{ ms}$), MPC dùng mô hình để **mô phỏng trước $N$ bước tương lai** (ví dụ 20 bước = 0,4 giây), giải một bài toán tối ưu có **ràng buộc rõ ràng** (giới hạn góc lái $|\delta| \le 30^\circ$, gia tốc tối đa, né biên tường và vật cản), **chỉ áp dụng đúng lệnh đầu tiên $u_0$**, rồi bước sau đo lại vị trí mới và giải lại từ đầu!
- **Quy tắc chọn:** Không ràng buộc cứng & cần chạy trên MCU nhỏ (cân bằng 2 bánh, giữ độ cao drone) $\to$ **LQR**. Có ràng buộc vật lý/vật cản rõ & có CPU đủ mạnh (xe tự lái, bám quỹ đạo Nav2 MPPI/MPC) $\to$ **MPC**.

---

## 7. Những cái bẫy thực chiến (Và hậu quả thật trên Robot)

| Lỗi trong thiết kế / code | Chuyện gì xảy ra trên thực tế? | Cách sửa đúng |
|---|---|---|
| **Quên chống bão hòa tích phân (Anti-windup)** | Robot vướng thảm hoặc kẹt bánh 2 giây → `i_term` phình to kịch trần → vừa gỡ kẹt là xe phóng vọt đâm vào tường! | Luôn cài đặt clamping hoặc **back-calculation** `+(u - u0)/Tt` như code Mục 5.3. |
| **Lấy đạo hàm của sai số $e = r - y$** | Mỗi lần Nav2 đổi lệnh tốc độ nhảy bậc, khâu D bắn ra xung dòng cực lớn làm **giật mạnh khung xe và mẻ bánh răng**. | Lấy đạo hàm trên phép đo **$-dy/dt$** và luôn kèm bộ lọc thông thấp cho khâu D. |
| **Chạy vòng PID trong `while(1)` có `delay()` (jitter chu kỳ)** | Chu kỳ $T_s$ lúc $8\text{ ms}$, lúc $15\text{ ms}$ làm $K_i$ và $K_d$ hiệu dụng nhảy loạn xạ → xe chạy lúc êm lúc rung khó hiểu! | Luôn đặt vòng PID trong **ngắt Timer phần cứng (Hardware Timer ISR)** có chu kỳ $T_s$ chính xác tuyệt đối. |
| **Gắn bộ lọc thông thấp quá nặng vào tín hiệu phản hồi** | Tín hiệu encoder trông rất mượt trên đồ thị, nhưng bộ lọc nặng gây **trễ pha $40^\circ\text{–}60^\circ$** ăn sạch pha dự trữ → **càng lọc kỹ, bánh xe càng rung dữ hơn!** | Chọn tần số cắt bộ lọc đo cao hơn băng thông vòng kín ít nhất **5–10 lần**, hoặc dùng bộ quan sát (Observer/KF) thay cho lọc thông thấp đơn thuần. |
| **Chọn tần số lấy mẫu $f_s$ sát băng thông vòng kín** | Chỉ cần $f_s = 2\text{–}3\times$ băng thông là độ trễ ZOH ($T_s/2$) đã ăn mất gần hết pha dự trữ! | Khác với DSP (5–10×), trong điều khiển số hãy chọn **$f_s$ gấp 10–30 lần băng thông vòng kín** (ví dụ vòng tốc độ băng thông $50\text{ Hz} \Rightarrow$ chạy PID ở $1000\text{ Hz}$). |

---

## Tóm lại một câu cho mỗi chương

1. **Vòng phản hồi:** Vì $S + T = 1$, ta đặt băng thông ở giữa — đủ cao để $\lvert L\rvert$ lớn ở tần số thấp (chống leo dốc $d$, bám lệnh $r$) và đủ thấp để $\lvert L\rvert$ nhỏ ở tần số cao (lọc nhiễu đo $n$).
2. **Đáp ứng thời gian:** Với hệ bậc hai, $\zeta$ quyết định độ vọt lố $M_p$, còn tích $\zeta\omega_n$ quyết định thời gian xác lập $t_s \approx 4/(\zeta\omega_n)$.
3. **Sai số tĩnh:** Chỉ dùng khâu P luôn bị hụt đích khi có tải/ma sát; thêm một khâu tích phân (PI/PID) đưa sai số tĩnh bậc thang về đúng $0$.
4. **Ổn định:** Giữ pha dự trữ PM $45^\circ\text{–}60^\circ$ và biên độ dự trữ GM $\ge 6\text{ dB}$, đồng thời luôn tính trừ hao phần pha bị ăn mòn bởi trễ mạng CAN, ZOH ($T_s/2$) và bộ lọc đo.
5. **PID & Cascade:** PID thực chiến bắt buộc có anti-windup và đạo hàm trên phép đo có lọc; với hệ nhiều tầng (Dòng $\to$ Tốc độ $\to$ Vị trí), vòng trong phải nhanh hơn vòng ngoài 5–10× và chỉnh từ trong ra ngoài.
6. **Không gian trạng thái, LQR & MPC:** LQR giải tối ưu cực nhẹ cho hệ nhiều biến không ràng buộc (kèm Observer ước lượng trạng thái ẩn), còn MPC dự báo $N$ bước để xử lý hoàn hảo ràng buộc góc lái và tránh vật cản.
7. **Lỗi hay gặp:** Chạy PID bằng Timer phần cứng đều đặn ở $f_s = 10\text{–}30\times$ băng thông, không lọc quá nặng đường phản hồi, và luôn khóa bão hòa tích phân.
