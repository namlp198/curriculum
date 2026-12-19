# 06. Xử lý tín hiệu số — Hiểu sâu qua thế giới thực (IMU, Động cơ, Siêu âm & Camera Robot)

> **Tài liệu đồng hành cùng:** [06-xu-ly-tin-hieu-so.md](../06-xu-ly-tin-hieu-so.md) (bản tóm tắt công thức để tra cứu nhanh).
>
> **Cách đọc hiệu quả:** Hãy đặt mình vào vị trí kỹ sư lập trình cho **một robot tự hành** đang chạy trên nền nhà kho gồ ghề, trang bị **cảm biến quán tính IMU (gia tốc kế + con quay hồi chuyển)**, **encoder bánh xe**, **cảm biến siêu âm/LiDAR** và **Camera** kết nối vào vi điều khiển **STM32**. Dữ liệu thô từ thế giới vật lý luôn ngập tràn nhiễu rung động cơ, gai điện áp và giới hạn tốc độ lấy mẫu — Xử lý tín hiệu số (DSP) chính là bộ công cụ biến dòng số thô hỗn loạn đó thành thông tin sạch để SLAM và bộ điều khiển hoạt động chính xác.

---

## 1. Lấy mẫu: Khi vi điều khiển "nhìn nhầm" rung động cơ thành robot đang nghiêng

Thế giới vật lý (góc nghiêng, vận tốc, rung động) biến thiên liên tục theo thời gian, nhưng vi điều khiển STM32 chỉ có thể đọc từng "ảnh chụp" rời rạc qua ADC sau mỗi chu kỳ lấy mẫu $T_s = 1/f_s$.

**Định lý Nyquist–Shannon:** Muốn khôi phục trọn vẹn tín hiệu có tần số cao nhất $f_{\max}$, bạn bắt buộc phải lấy mẫu nhanh hơn gấp đôi: $f_s > 2 f_{\max}$. Ngược lại, mọi thành phần tần số $f > f_s/2$ sẽ bị "gấp ngược" xuống dải tần thấp dưới hình dạng một sóng giả (aliasing) tại:

$$f_{\text{alias}} = \left\lvert f - f_s \cdot \mathrm{round}(f/f_s) \right\rvert$$

![Tín hiệu 9 Hz lấy mẫu ở 10 Hz trông như 1 Hz](../images/ds-aliasing.svg)

![Lấy mẫu IMU trên Robot: Bẫy Chồng phổ vs Lọc tương tự Anti-Aliasing](images/dsp-real-aliasing-imu.svg)

### 1.1. Câu chuyện thực chiến: Rung động cơ 90 Hz biến thành sóng giả 10 Hz trên IMU
Hãy xem nửa trái hình trên:
- Khung robot mang IMU đang chạy với động cơ hộp số rung ở tần số **$f = 90\text{ Hz}$**. Bản thân robot chỉ nghiêng/lắc rất chậm trong khoảng **$0\text{–}15\text{ Hz}$**.
- Nếu bạn cấu hình STM32 đọc IMU ở **$f_s = 100\text{ Hz}$** ($T_s = 10\text{ ms}$) mà không lọc tương tự trước ADC:
  $$f_{\text{alias}} = \lvert 90 - 100 \cdot \mathrm{round}(0{,}9) \rvert = 10\text{ Hz}$$
- Tín hiệu rung 90 Hz của động cơ **bị gấp xuống thành một dao động giả 10 Hz** — nằm lọt thỏm ngay trong băng thông chuyển động thật của robot! Từ thời điểm đó, thuật toán cân bằng hay SLAM không còn cách nào phân biệt được robot đang thật sự rung lắc 10 Hz hay chỉ do động cơ rung 90 Hz.
- **Quy tắc kỹ sư:** Không bao giờ lấy mẫu sát ngưỡng lý thuyết $2f_{\max}$. Luôn đặt **mạch lọc thông thấp tương tự (Anti-Aliasing Filter — RC hoặc bộ lọc nội trong chip IMU)** để dìm nhiễu cao tần trước ADC, kết hợp chọn **$f_s$ gấp 5 đến 10 lần băng thông cần đo** (ví dụ tín hiệu robot $0\text{–}25\text{ Hz} \Rightarrow$ chọn $f_s = 250\text{–}500\text{ Hz}$).

### 1.2. Ý nghĩa vật lý của 3 đại lượng cơ bản trong DSP

| Thuật ngữ | Công thức | Ý nghĩa trực quan trên Robot |
|---|---|---|
| **Chu kỳ lấy mẫu** | $T_s = 1/f_s$ | Khoảng nghỉ giữa hai lần ngắt timer đọc cảm biến. Với $f_s = 500\text{ Hz}$, cứ đúng $2\text{ ms}$ STM32 đọc IMU một lần. |
| **Tần số góc chuẩn hóa** | $\omega = 2\pi f/f_s$ (rad/mẫu) | Chuyển tần số từ đơn vị Hz về **góc quay trên vòng tròn sau mỗi mẫu**. Tần số Nyquist $f_s/2$ luôn ứng với $\omega = \pi$ (nửa vòng tròn — mỗi mẫu đảo dấu một lần!). |
| **Độ phân giải phổ DFT** | $\Delta f = f_s/N = 1/T_{\text{quan sát}}$ | Muốn phân biệt rõ hai nguồn rung cách nhau $1\text{ Hz}$ (ví dụ $45\text{ Hz}$ và $46\text{ Hz}$), bạn **bắt buộc phải thu dữ liệu đủ lâu** $T_{\text{quan sát}} = 1/\Delta f = 1\text{ giây}$ (tức $N = 500$ mẫu ở $500\text{ Hz}$). |

---

## 2. Hệ LTI và tích chập: Làm mượt Encoder & Đo khoảng cách bằng Tương quan chéo

$$y[n] = (x * h)[n] = \sum_k h[k]\, x[n-k]$$

Một hệ thống **tuyến tính bất biến theo thời gian (LTI)** (như hầu hết các bộ lọc số tuyến tính) được mô tả **trọn vẹn 100%** chỉ bằng **đáp ứng xung $h[n]$** — tức đầu ra khi bạn "gõ" vào hệ một xung đơn vị $[1, 0, 0, \dots]$.

![Tích chập (Lọc nhiễu Encoder) và Tương quan chéo (Đo khoảng cách Siêu âm)](images/dsp-real-conv-xcorr.svg)

### 2.1. Tích chập là gì khi nhìn vào tín hiệu Encoder bánh xe?
- Khi robot chạy chậm, encoder bánh xe đếm xung thưa nên tốc độ tính ra bị giật cục răng cưa $x[n]$.
- Ta cho $x[n]$ đi qua bộ lọc trung bình trượt 5 mẫu với đáp ứng xung $h = [0{,}2,\ 0{,}2,\ 0{,}2,\ 0{,}2,\ 0{,}2]$.
- Ở mỗi thời điểm $n$, phép tích chập $(x * h)[n]$ đơn giản là **lấy trung bình có trọng số của 5 mẫu gần nhất** (trượt cửa sổ $h$ dọc theo tín hiệu).
- **Ví dụ số kiểm chứng:** $[1, 2, 3] * [1, 1] = [1,\ 1+2,\ 2+3,\ 3] = [1, 3, 5, 3]$. Độ dài đầu ra luôn là $N_x + N_h - 1 = 3 + 2 - 1 = 4$ (phần đuôi kéo dài thêm $N_h - 1$ mẫu vì bộ lọc còn "nhớ" năng lượng của xung cũ).
- **Ổn định BIBO (Bounded-Input Bounded-Output):** Đầu vào hữu hạn cho đầu ra hữu hạn khi và chỉ khi $\sum \lvert h[n]\rvert < \infty$ — nghĩa là "tiếng vang" $h[n]$ của bộ lọc phải tắt dần về 0, không được phình to mãi.
- **Siêu năng lực đối ngẫu:** Tích chập trong miền thời gian (tốn $O(N^2)$) tương đương **phép nhân từng điểm** trong miền tần số! Nhờ định lý này, lọc một đoạn âm thanh hay ảnh lớn bằng FFT nhanh hơn hàng trăm lần.

### 2.2. Tương quan chéo $r_{xy}[k] = \sum_n x[n]\,y[n+k]$ — "Tìm độ trễ trong biển nhiễu"
Nhìn nửa phải hình trên:
- Cảm biến siêu âm phát ra một chùm xung $x[n]$ và thu về tín hiệu phản xạ $y[n]$ bị ngập trong nhiễu nền.
- Nếu chỉ nhìn ngưỡng biên độ đơn giản, nhiễu rất dễ kích hoạt nhầm. Thay vào đó, ta trượt bản mẫu $x[n]$ qua $y[n]$ và tính tổng tích $r_{xy}[k]$ (tương quan chéo).
- Đúng tại độ dịch $k_0 = 24\text{ mẫu}$ nơi hai hình dạng sóng khớp nhau tuyệt đối, $r_{xy}[k]$ **vọt lên một đỉnh nhọn cực rõ**!
- Với chu kỳ lấy mẫu $T_s = 0{,}25\text{ ms}$, độ trễ là $\Delta t = 24 \times 0{,}25\text{ ms} = 6\text{ ms} \Rightarrow$ khoảng cách tới vật cản là $d = \frac{343\text{ m/s} \times 0{,}006\text{ s}}{2} \approx 1{,}03\text{ m}$.
- **Ứng dụng trong SLAM:** Cùng công thức này dùng để **đồng bộ lệch đồng hồ (time-offset calibration)** giữa tốc độ góc của IMU và tốc độ góc ước lượng từ Camera!

---

## 3. Họ biến đổi Fourier: "Chiếc lăng kính" tách nguồn rung của Robot

Nếu trong miền thời gian, dữ liệu gia tốc kế IMU chỉ là một đường ngoằn ngoèo khó đọc, thì **Biến đổi Fourier** đóng vai trò như một **chiếc lăng kính thủy tinh** tách ánh sáng trắng thành cầu vồng: nó cho biết tín hiệu chứa những tần số nào và mỗi tần số mạnh bao nhiêu.

![Phân tích FFT trên IMU Robot và Tác dụng Cửa sổ Hann chống Rò phổ](images/dsp-real-fft-motor.svg)

### 3.1. Phân biệt 4 thành viên trong "họ nhà Fourier"

| Biến đổi | Đầu vào (Thời gian) | Đầu ra (Tần số) | Dùng ở đâu trong thực tế? |
|---|---|---|---|
| **Biến đổi Fourier (CTFT)** | Liên tục | Liên tục | Phân tích lý thuyết mạch tương tự, sóng vô tuyến. |
| **Chuỗi Fourier** | Liên tục, tuần hoàn | Rời rạc (hài bậc $k$) | Phân tích sóng vuông PWM điều khiển động cơ (gồm sóng cơ bản + các hài lẻ $3f, 5f\dots$). |
| **DTFT** | Rời rạc (vô hạn mẫu) | Liên tục, tuần hoàn $2\pi$ | Tính **đáp ứng tần số chính xác** $H(e^{j\omega})$ khi thiết kế bộ lọc số. |
| **DFT / FFT** | Rời rạc, $N$ mẫu | Rời rạc, $N$ bin | **Thứ duy nhất chạy thật trên máy tính / STM32!** |

### 3.2. Đọc đúng phổ FFT trên Robot (Những con số không thể nhầm)
Giả sử bạn thu $N = 500$ mẫu từ IMU ở $f_s = 500\text{ Hz}$ (tức $1\text{ giây}$ dữ liệu) và chạy FFT:
1. **Độ phân giải:** Mỗi bin $k$ cách nhau đúng $\Delta f = 500 / 500 = 1\text{ Hz}$. Bin $k = 45$ chính là tần số $45\text{ Hz}$.
2. **Chỉ cần nửa đầu phổ:** Vì tín hiệu cảm biến là số thực, nửa sau đối xứng liên hợp ($X[N-k] = X[k]^*$). Ta chỉ cần đọc **$N/2 + 1 = 251$ bin** (từ $0\text{ Hz}$ đến Nyquist $250\text{ Hz}$).
3. **Biên độ vật lý thật:** Sóng sin có biên độ $A$ nằm đúng bin $k$ ($0 < k < N/2$) sẽ có độ lớn FFT bằng $N \cdot A / 2$, nên muốn đổi ngược ra đơn vị vật lý (ví dụ $\text{m/s}^2$ hoặc $\text{rad/s}$) bạn phải tính:
   $$A = \frac{2\lvert X[k]\rvert}{N}$$
4. **Tốc độ FFT:** Tính DFT trực tiếp tốn $N^2 = 250\,000$ phép nhân phức; thuật toán FFT (Cooley–Tukey) chỉ tốn $O(N\log_2 N) \approx 4\,500$ phép nhân (**nhanh hơn ~55 lần**), đủ sức chạy thời gian thực ngay trên STM32F4/H7!

### 3.3. Bốn tính chất vàng của Fourier khi nhìn ra thế giới thực
- **Trễ $n_0$ mẫu $\leftrightarrow$ Nhân $e^{-j\omega n_0}$:** Độ trễ không làm thay đổi biên độ sóng, chỉ làm xoay pha tuyến tính theo tần số (tần số càng cao lệch pha càng nhiều — nguyên nhân trực tiếp làm tụt pha dự trữ của bộ điều khiển ở Bài 07!).
- **Nhân $\cos(\omega_0 n)$ $\leftrightarrow$ Dịch phổ tới $\pm\omega_0$:** Nguyên lý của **điều chế sóng mang** trong Wi-Fi, Bluetooth, điều khiển RC và bộ tách sóng đồng bộ.
- **Xung hẹp $\leftrightarrow$ Phổ rộng (Nguyên lý bất định thời gian–tần số):** Một cú va chạm ngắn $1\text{ ms}$ (bánh robot sập ổ gà) chứa năng lượng trải rộng tới hàng trăm Hz — đó là lý do cú va chạm làm rung toàn bộ khung cơ khí ở mọi tần số cộng hưởng.
- **Định lý Parseval $\sum \lvert x[n]\rvert^2 = \frac{1}{N}\sum \lvert X[k]\rvert^2$:** Tổng năng lượng rung động đo trong miền thời gian bằng đúng tổng năng lượng trên mọi bin tần số (nhờ đó bạn tính được ngay tổng năng lượng nhiễu trong dải $40\text{–}150\text{ Hz}$).

---

## 4. Rò phổ và cửa sổ: Vì sao lỗi bạc đạn yếu bị "nuốt chửng" trong FFT?

Khi bạn cắt ra một đoạn $N$ mẫu để chạy FFT, FFT ngầm giả định đoạn dữ liệu đó **lặp lại tuần hoàn vô tận**. Nếu một sóng sin có **số chu kỳ không nguyên** trong khung cửa sổ (ví dụ $45{,}5$ chu kỳ), điểm đầu và điểm cuối của đoạn bị **đứt gãy nhảy bậc** → tạo ra hàng loạt tần số giả tràn lan sang các bin lân cận. Hiện tượng đó gọi là **rò phổ (spectral leakage)**.

![Rò phổ khi số chu kỳ không nguyên, và tác dụng của cửa sổ Hann](../images/ds-leakage.svg)

### 4.1. Cửa sổ (Windowing) giải cứu thế nào?
Hãy nhìn nửa phải của hình `dsp-real-fft-motor.svg` phía trên:
- Robot đang có nguồn rung rất mạnh từ bánh răng ở **$45{,}5\text{ Hz}$** (0 dB), và một dấu hiệu lỗi bạc đạn còn yếu ở **$60\text{ Hz}$** (nhỏ hơn **$-32\text{ dB}$**, tức biên độ chỉ bằng $1/40$).
- Nếu để nguyên (tức dùng **cửa sổ Chữ nhật**), búp phụ của đỉnh $45{,}5\text{ Hz}$ chỉ giảm xuống $-13\text{ dB}$ rồi tụt rất chậm → **che phủ hoàn toàn đỉnh $60\text{ Hz}$!**
- Khi nhân tín hiệu với **cửa sổ Hann** (uốn êm hai đầu đoạn dữ liệu về 0 để xóa sạch vết đứt gãy), búp phụ tụt xuống **$-31\text{ dB}$** và rơi cực nhanh → **đỉnh $60\text{ Hz}$ lập tức lộ rõ!**
- **Cái giá phải trả (Đánh đổi kinh điển):** Bề rộng búp chính (từ zero tới zero) bị phình rộng từ 2 bin lên 4 bin (Hann/Hamming) hoặc 6 bin (Blackman) — bạn đổi một chút độ sắc nét giữa hai đỉnh sát nhau để lấy khả năng nhìn thấy tín hiệu yếu cạnh tín hiệu mạnh.

| Cửa sổ | Bề rộng búp chính | Búp phụ cao nhất | Khi nào chọn trong thực chiến? |
|---|---|---|---|
| **Chữ nhật** | 2 bin | $-13\text{ dB}$ | Tín hiệu quá độ ngắn (đã tự về 0 ở hai đầu) hoặc biết chắc số chu kỳ nguyên. |
| **Hann** | 4 bin | $-31\text{ dB}$ | **Mặc định an toàn nhất** cho mọi bài toán phân tích phổ rung động / âm thanh. |
| **Hamming** | 4 bin | $-41\text{ dB}$ | Thiết kế bộ lọc FIR theo phương pháp cửa sổ. |
| **Blackman** | 6 bin | $-57\text{ dB}$ | Tìm tín hiệu cực yếu (như hài méo hoặc lỗi cơ khí sớm) nằm ngay cạnh đỉnh cực mạnh. |

### 4.2. Hai kỹ thuật thường bị hiểu nhầm
- **Zero-padding (Chèn thêm số 0 vào cuối trước khi FFT):** Nếu bạn chỉ thu $0{,}2\text{ giây}$ dữ liệu ($\Delta f = 5\text{ Hz}$) rồi chèn thêm $0{,}8\text{ giây}$ toàn số 0, FFT sẽ vẽ ra lưới $1\text{ Hz}$ trông rất mịn — nhưng đó **chỉ là nội suy đồ thị**, hoàn toàn **không** tách được hai đỉnh cách nhau $2\text{ Hz}$! Muốn tăng độ phân giải thật, chỉ có một cách duy nhất: **thu mẫu lâu hơn**.
- **Phương pháp Welch:** Phổ của một đoạn tín hiệu nhiễu rất lởm chởm (phương sai lớn). Welch cắt dữ liệu thành nhiều đoạn **chồng lấp 50%**, áp cửa sổ Hann từng đoạn, tính FFT rồi **lấy trung bình phổ công suất** → đường nền nhiễu phẳng mịn hẳn, đỉnh tín hiệu nổi bật lên ngay.

---

## 5. Biến đổi Z: Bản đồ Cực–Zero và trực giác "Mặt bạt đàn hồi"

$$X(z) = \sum_n x[n]\, z^{-n}, \qquad H(z) = \frac{\sum_k b_k z^{-k}}{1 + \sum_k a_k z^{-k}}$$

Biến đổi Z là phiên bản rời rạc của Biến đổi Laplace (Bài 05): ký hiệu **$z^{-1}$ đơn giản là một ô nhớ trễ 1 mẫu** (`x_prev` trong code C). Khi bạn đánh giá $H(z)$ dọc theo **vòng tròn đơn vị** $z = e^{j\omega}$ (đi từ góc $\omega = 0$ đến $\omega = \pi$), bạn thu được ngay **đáp ứng tần số** của bộ lọc!

![Vị trí cực và đáp ứng xung tương ứng](../images/ds-poles.svg)

![Biến đổi Z: Bản đồ Cực-Zero trên Vòng đơn vị và Bộ lọc Notch triệt nhiễu](images/dsp-real-zplane-filter.svg)

### 5.1. Trực giác "Mặt bạt đàn hồi" cho Cực (Pole) và Zero
Hãy tưởng tượng mặt phẳng phức $z$ là một **tấm bạt cao su căng phẳng**, còn độ cao của tấm bạt dọc theo vòng tròn đơn vị $|z| = 1$ chính là độ lợi $\lvert H(e^{j\omega})\rvert$:
- **Zero (nghiệm tử số, ký hiệu $\circ$):** Là **chiếc đinh ghim tấm bạt xuống sát mặt đất (độ cao 0)**. Nếu đặt cặp Zero nằm đúng trên vòng đơn vị ở góc $\omega_{\text{notch}} = 2\pi \cdot 50 / f_s$, tín hiệu nhiễu điện lưới $50\text{ Hz}$ (hoặc rung động cơ $90\text{ Hz}$) sẽ bị triệt về đúng 0!
- **Cực (nghiệm mẫu số, ký hiệu $\times$):** Là **chiếc cột chống đẩy tấm bạt nhô cao lên**.
  - Nếu đặt cực gần ngay phía trong vòng đơn vị sát cạnh Zero ($r = 0{,}8\text{–}0{,}95$), nó kéo tấm bạt dựng ngược lên lại ngay bên cạnh hố 0 → tạo thành **bộ lọc Notch siêu sắc nhọn** chỉ cắt đúng $50\text{ Hz}$ mà giữ nguyên $48\text{ Hz}$ và $52\text{ Hz}$!
  - Nếu đặt cực gần vòng đơn vị mà không có Zero cạnh bên, nó tạo **đỉnh cộng hưởng** (hệ dễ rung vang).
- **Quy tắc sống còn về ổn định:** Với hệ nhân quả, đáp ứng xung tắt dần về 0 khi và chỉ khi **mọi cực đều nằm gọn bên trong vòng tròn đơn vị ($\lvert z\rvert < 1$)**. Chỉ cần một cực trôi ra ngoài ($\lvert z\rvert > 1$) — do thiết kế sai hoặc làm tròn số fixed-point — đầu ra sẽ phình to theo hàm mũ $r^n$ cho tới khi tràn số!

### 5.2. Chuyển bộ lọc tương tự sang số: Biến đổi song tuyến & Bù méo tần số (Prewarp)
- Phép ánh xạ tự nhiên $z = e^{sT_s}$ biến nửa trái mặt phẳng $s$ (ổn định liên tục) thành bên trong vòng tròn đơn vị $|z| < 1$ (ổn định rời rạc).
- Trong thực tế, để chuyển nhanh công thức bộ lọc tương tự (Butterworth, Chebyshev) sang bộ lọc số IIR mà không bị aliasing, người ta dùng **biến đổi song tuyến (Bilinear Transform)**:
  $$s = \frac{2}{T_s}\,\frac{1 - z^{-1}}{1 + z^{-1}}$$
- Phép này nén cả trục tần số vô hạn $\Omega \in [0, \infty)$ vào đoạn hữu hạn $\omega \in [0, \pi]$, nên tần số cao bị nén méo đi. Vì vậy trước khi thay công thức, ta phải **bù méo tần số (prewarp)** $\Omega = \frac{2}{T_s}\tan(\omega/2)$ để tần số cắt $f_c$ của bộ lọc số rơi **chính xác từng Hz** vào chỗ ta muốn!

---

## 6. Bộ lọc FIR và IIR: Chọn bộ lọc nào cho Vi điều khiển & IMU Robot?

![Đáp ứng tần số của FIR theo cửa sổ và so sánh ba bộ lọc nhẹ](../images/ds-filters.svg)

### 6.1. Cuộc đối đầu FIR vs IIR trong thực chiến

| Tiêu chí | FIR ($y[n] = \sum b_k x[n-k]$) | IIR ($y[n] = \sum b_k x[n-k] - \sum a_k y[n-k]$) |
|---|---|---|
| **Bản chất** | Không có hồi tiếp (chỉ dùng đầu vào cũ). | Có hồi tiếp (dùng lại cả đầu ra $y$ cũ). |
| **Ổn định** | **Luôn ổn định 100%** (mọi cực ở gốc $z=0$). | Có thể mất ổn định nếu cực lệch ra ngoài $|z|=1$. |
| **Pha & Hình dạng sóng** | **Pha tuyến tính** (nếu $b_k$ đối xứng): mọi tần số trễ đúng $(N-1)/2$ mẫu → **không làm méo hình dạng xung**. | Pha phi tuyến: các tần số trễ khác nhau. |
| **Chi phí CPU cho cùng độ dốc cắt** | Tốn nhiều phép nhân (thường cần 31–101 tap). | **Cực nhẹ!** Một biquad bậc 2 chỉ tốn **5 phép nhân** đã cắt dốc bằng FIR 30 tap. |
| **Ứng dụng trên Robot** | Xử lý âm thanh, tín hiệu ECG/radar cần giữ chuẩn hình dạng xung, hoặc khi CPU dư dả. | **Vòng điều khiển thời gian thực (IMU, tốc độ motor)** cần độ trễ cực thấp và CPU siêu nhẹ. |

### 6.2. Bốn bộ lọc "nhỏ mà có võ" chạy trên mọi vi điều khiển

![Bộ lọc nhẹ cho Vi điều khiển: Trung vị (Median), EMA và Bộ lọc bù IMU](images/dsp-real-imu-filters.svg)

1. **Trung bình trượt $N$ mẫu:** $\frac{1}{N}\sum_{k=0}^{N-1} x[n-k]$. Có tần số cắt $f_{-3\text{dB}} \approx 0{,}443 f_s/N$ và **triệt tuyệt đối về 0** tại các tần số $m f_s/N$. Mẹo cực hay: nếu nhiễu lưới điện là $50\text{ Hz}$ và $f_s = 500\text{ Hz}$, chọn đúng $N = 10$ mẫu sẽ biến bộ trung bình trượt thành một bộ lọc triệt sạch $50\text{ Hz}, 100\text{ Hz}, 150\text{ Hz}\dots$ chỉ với phép cộng trừ!
2. **EMA (Exponential Moving Average — IIR bậc 1):** `y += alpha * (x - y)` với $\alpha = 1 - e^{-2\pi f_c/f_s}$. Chỉ tốn **1 biến nhớ và 1 phép nhân**, giống hệt mạch lọc RC tương tự! Ví dụ với $f_s = 1000\text{ Hz}$ và muốn cắt nhiễu trên $f_c = 20\text{ Hz}$: $\alpha \approx 0{,}118$.
3. **Bộ lọc trung vị (Median-3 hoặc Median-5):** Nhìn nửa trái hình trên — khi cảm biến siêu âm hoặc ToF gặp tia phản xạ nhiễu tạo ra **gai xung đột biến (outlier)**, EMA bị kéo vọt theo gai và hồi phục chậm, còn **Median chém bay 100% gai nhiễu mà vẫn giữ sắc nét cạnh bậc thang**! (Chú ý: Median là bộ lọc **phi tuyến**).
4. **Bộ lọc bù (Complementary Filter) cho góc nghiêng IMU:** Nhìn nửa phải hình trên:
   $$\theta[n] = a\,(\theta[n-1] + \omega\, T_s) + (1 - a)\,\theta_{\text{acc}}, \qquad a = \frac{\tau}{\tau + T_s}$$
   - **Con quay hồi chuyển (Gyroscope $\omega$):** Tích phân $\omega T_s$ cho góc cực mượt và miễn nhiễm với rung lắc ngang, nhưng bị **trôi (drift)** dần sau vài chục giây. Ta lấy **98% ($a = 0{,}98$)** (tương đương lọc thông cao).
   - **Gia tốc kế ($\theta_{\text{acc}} = \mathrm{atan2}(a_x, a_z)$):** Không bao giờ trôi về dài hạn vì luôn hướng về trọng lực, nhưng rất ồn khi robot tăng tốc hay rung. Ta lấy **2% ($1-a = 0{,}02$)** (lọc thông thấp).
   - Cộng hai nhánh lại: vừa không trôi, vừa miễn nhiễm rung động, mà chỉ tốn 3 phép nhân trên STM32!

### 6.3. Biquad Butterworth bậc 2 — "Ngựa thồ" chuẩn công nghiệp
Khi EMA bậc 1 cắt chưa đủ gắt (chỉ $-20\text{ dB/decade}$), kỹ sư nâng lên **Biquad Butterworth bậc 2** ($-40\text{ dB/decade}$, dải thông phẳng tối đa không gợn sóng).

Với $K = \tan(\pi f_c/f_s)$ và $n = 1/(1 + \sqrt{2}K + K^2)$:
$$b_0 = b_2 = K^2 n, \quad b_1 = 2b_0, \quad a_1 = 2(K^2 - 1)n, \quad a_2 = (1 - \sqrt{2}K + K^2)n$$

- **Ví dụ thực tế ($f_c = 100\text{ Hz},\ f_s = 1000\text{ Hz}$):** $b_0 = b_2 = 0{,}06746$; $b_1 = 0{,}13491$; $a_1 = -1{,}14298$; $a_2 = 0{,}41280$.
- **Mẹo kiểm tra nhanh không bao giờ sai (Kiểm tra độ lợi DC):** Thế $z = 1$ vào $H(z)$ phải ra đúng $1$:
  $$\frac{b_0 + b_1 + b_2}{1 + a_1 + a_2} = \frac{0{,}06746 + 0{,}13491 + 0{,}06746}{1 - 1{,}14298 + 0{,}41280} = \frac{0{,}26983}{0{,}26982} \approx 1{,}000$$
- **Triển khai chuẩn trên C (Direct Form II Transposed):** Chỉ cần **5 phép nhân và 2 biến trạng thái `z1, z2`**, lại ít bị tràn số học nội bộ hơn hẳn Direct Form I trên số dấu phẩy động:
  ```c
  float y = b0 * x + z1;
  z1 = b1 * x - a1 * y + z2;
  z2 = b2 * x - a2 * y;
  ```

---

## 7. Fixed-point (Số dấu phẩy tĩnh): Chạy DSP siêu tốc trên MCU không có FPU

Nhiều vi điều khiển giá rẻ (Cortex-M0/M3, DSP lõi nguyên) không có bộ xử lý dấu phẩy động (FPU) — một phép nhân `float` mô phỏng phần mềm tốn hàng chục chu kỳ CPU, trong khi phép nhân số nguyên `int16`/`int32` chỉ tốn **1 chu kỳ**!

![Số dấu phẩy tĩnh Fixed-Point (MCU) và Tích chập 2D tách được (Camera)](images/dsp-real-fixedpoint-2d.svg)

### 7.1. Hiểu nhanh định dạng Q15, Q2.13 và Q31
- **Q15 (`int16_t`):** 1 bit dấu + 15 bit phần lẻ. Ta coi số nguyên $m$ biểu diễn giá trị thực $m / 2^{15} = m / 32768$. Dải giá trị là $[-1,\ +0{,}99997]$ với bước nhảy nhỏ nhất $2^{-15} \approx 3{,}05 \times 10^{-5}$.
- **Quy tắc nhân Q15 $\times$ Q15:** Kết quả ra dạng **Q30** (nằm gọn trong `int32_t`). Để cộng dồn nhiều tích (MAC trong FIR/IIR) mà không tràn, ta cộng trong thanh ghi **64-bit**, cuối cùng mới **dịch phải 15 bit** (có cộng thêm $2^{14}$ để làm tròn) đưa về lại Q15.
- **Cái bẫy kinh điển của Biquad trên Q15:** Quay lại ví dụ Biquad Butterworth ở Mục 6.3, hệ số **$a_1 = -1{,}14298$** có độ lớn **vượt quá 1**! Bạn **không thể** lưu trực tiếp vào Q15 (nó sẽ bị cắt về $-1{,}0$, làm lệch vị trí cực và phá hỏng hoặc gây nổ bộ lọc).
- **Cách xử lý chuẩn (CMSIS-DSP):** Chuyển sang **Q2.13** (dải $[-4, 4)$), hoặc **chia đôi toàn bộ hệ số** để đưa vào Q15 rồi đặt `postShift = 1` (nhân lại 2 ở đầu ra).

---

## 8. Mở rộng cho ảnh Camera: Tích chập 2D tách được & Chống Aliasing 2D

Mọi kiến thức DSP 1D bạn vừa học đều mở rộng trực tiếp sang **ảnh Camera 2D** của robot (mỗi pixel $f[i,j]$ là một mẫu không gian):
$$g[i,j] = \sum_{u,v} h[u,v]\, f[i-u, j-v]$$

Nhìn nửa phải hình trên:
- **Tích chập tách được (Separable Kernel):** Khi cần làm mờ Gauss $5 \times 5$ trên ảnh Full HD ($1920 \times 1080 \approx 2$ triệu pixel) trước khi dò cạnh Canny hoặc trích xuất đặc trưng SLAM, tích chập 2D trực tiếp tốn **$k^2 = 25$ phép nhân/pixel** (50 triệu phép nhân/khung hình). Vì ma trận Gauss có hạng 1 ($h = h_y h_x^T$), ta chỉ cần lọc 1D theo hàng ngang ($5$ phép nhân) rồi lọc 1D theo cột dọc ($5$ phép nhân) → chỉ còn **$2k = 10$ phép nhân/pixel (nhanh gấp 2,5×; với kernel $11 \times 11$ nhanh gấp 5,5×)** mà kết quả toán học **giống hệt 100%**!
- **Làm mờ trước khi thu nhỏ ảnh (Anti-Aliasing 2D):** Trong Visual SLAM, thuật toán tạo **kim tự tháp ảnh (Image Pyramid)** bằng cách giảm kích thước ảnh đi 2 lần mỗi tầng. Nếu bạn chỉ vứt bỏ các hàng/cột chẵn mà quên lọc thông thấp Gauss trước, các chi tiết sọc mảnh (gạch lát sàn, lưới sắt) sẽ bị **aliasing 2D tạo ra vân Moiré giả**, khiến thuật toán bám đặc trưng bị trượt sai hoàn toàn!

---

## 9. Những cái bẫy thực chiến (Và hậu quả thật khi nạp firmware lên Robot)

| Lỗi hay gặp | Chuyện gì xảy ra trên thực tế? | Cách sửa đúng |
|---|---|---|
| **Cố dùng bộ lọc số sau ADC để chữa aliasing** | Rung động cơ 90 Hz đã gập thành sóng giả 10 Hz sau ADC 100 Hz; lọc số 20 Hz vẫn cho sóng 10 Hz đi qua nguyên vẹn! | Đặt **lọc tương tự RC** (hoặc bật DLPF phần cứng trong chip IMU) trước ADC, và tăng $f_s$. |
| **Sai dấu hệ số $a_1, a_2$ khi chép từ Python sang STM32** | SciPy (`scipy.signal.butter`) dùng quy ước $y = \sum b_k x - a_1 y_{n-1} - a_2 y_{n-2}$, còn **CMSIS-DSP** dùng dấu **cộng** $+a_1 y_{n-1} + a_2 y_{n-2}$. Chép nguyên xi làm **cực nhảy ra ngoài vòng đơn vị → đầu ra nổ lên `NaN` ngay sau 10 ms!** | Luôn **đổi dấu $a_1, a_2$** khi nạp vào CMSIS-DSP và kiểm tra đáp ứng xung trước khi chạy động cơ. |
| **Dùng `scipy.signal.filtfilt` offline rồi kỳ vọng robot chạy y hệt** | `filtfilt` lọc xuôi rồi lọc **ngược từ tương lai về quá khứ** nên độ trễ pha = 0. Trên robot thời gian thực bạn không có dữ liệu tương lai! Dùng bộ lọc nhân quả thật sẽ có trễ pha làm vòng điều khiển rung lắc. | Đánh giá độ trễ thực tế bằng `lfilter` / `sosfilt`, không dùng `filtfilt` để ước lượng hiệu năng real-time. |
| **Nhân hai phổ FFT mà quên chèn số 0 (zero-padding)** | Kết quả ra **tích chập vòng (circular convolution)**: phần đuôi của tín hiệu bị quấn ngược lên đè hỏng phần đầu! | Luôn chèn 0 để độ dài FFT tối thiểu là $N_{\text{FFT}} \ge N_x + N_h - 1$ (làm tròn lên lũy thừa 2). |
| **Dùng IIR bậc cao (bậc 6–8) dạng một đa thức `(b, a)` duy nhất** | Nghiệm đa thức bậc cao cực kỳ nhạy với sai số làm tròn `float32`: chỉ cần lệch $10^{-6}$ ở hệ số là cực trôi ra ngoài $|z|>1$ gây mất ổn định! | Luôn tách thành **chuỗi các tầng Biquad bậc 2** (`output='sos'` trong SciPy, nối tiếp bằng `sosfilt` hoặc `arm_biquad_cascade_df2T_f32`). |

---

## Tóm lại một câu cho mỗi chương

1. **Lấy mẫu:** Phải lọc tương tự trước ADC và lấy mẫu nhanh gấp 5–10× băng thông, vì sóng nhiễu một khi đã bị aliasing gấp xuống tần số thấp thì lọc số không thể cứu được.
2. **Hệ LTI & Tích chập:** Đáp ứng xung $h[n]$ mô tả trọn vẹn bộ lọc, tích chập làm mượt tín hiệu nhiễu còn tương quan chéo tìm chính xác độ trễ xung phản xạ/đồng bộ cảm biến.
3. **Họ biến đổi Fourier:** FFT là lăng kính chạy tốc độ $O(N\log N)$ tách dữ liệu cảm biến hỗn loạn thành từng đỉnh tần số vật lý cụ thể.
4. **Rò phổ & Cửa sổ:** Nhân tín hiệu với cửa sổ Hann/Blackman trước khi FFT để triệt búp phụ rò phổ, giúp nhìn thấy tín hiệu lỗi yếu nằm cạnh nguồn rung mạnh.
5. **Biến đổi Z:** Cực bên trong vòng đơn vị ($|z|<1$) giữ hệ ổn định và tạo đỉnh, còn Zero đặt trên vòng đơn vị tạo hố triệt 0 chính xác tại tần số nhiễu (lọc Notch).
6. **Bộ lọc FIR & IIR:** FIR luôn ổn định và pha tuyến tính nhưng nặng; IIR (EMA, Biquad) siêu nhẹ cho MCU, còn Median chuyên diệt gai xung và Complementary Filter hợp nhất Gyro + Gia tốc kế không trôi.
7. **Fixed-point:** Q15 cho phép tính DSP tốc độ 1 chu kỳ trên MCU không có FPU, nhưng luôn phải cộng dồn 64-bit và cẩn thận các hệ số Biquad vượt biên $[-1, 1)$.
8. **Mở rộng cho ảnh:** Tách kernel Gauss 2D thành hai bước 1D giảm mạnh phép tính ($k^2 \to 2k$), và luôn làm mờ trước khi thu nhỏ ảnh để chống vân Moiré.
9. **Lỗi hay gặp:** Luôn kiểm tra dấu hệ số $a$ giữa SciPy và CMSIS-DSP, tách IIR bậc cao thành chuỗi Biquad (`sos`), và không nhầm `filtfilt` phi nhân quả với bộ lọc thời gian thực.
