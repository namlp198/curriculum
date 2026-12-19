# 05. Mạch điện và xử lý tín hiệu tương tự — Hiểu sâu qua thế giới thực (Hệ thống nhúng, Cảm biến & Robot)

> **Tài liệu đồng hành cùng:** [05-mach-dien-tin-hieu-tuong-tu.md](../05-mach-dien-tin-hieu-tuong-tu.md) (bản tóm tắt công thức để tra cứu nhanh).
>
> **Cách đọc hiệu quả:** Hãy mở nắp bo mạch điều khiển của **robot tự hành** (chạy vi điều khiển STM32 3,3 V, dùng pin LiPo 3S 12,6 V và động cơ 24 V): mọi đại lượng vật lý ngoài đời thực (điện áp pin, dòng động cơ, ánh sáng cảm biến, độ rung IMU) đều là **tín hiệu tương tự (analog)** yếu ớt và đầy nhiễu. Nhiệm vụ của chương này là đưa tín hiệu đó đi an toàn qua chuỗi lọc, khuếch đại, số hóa (ADC) vào CPU, và điều khiển lại động cơ công suất lớn bằng MOSFET mà không làm cháy mạch!

![Chuỗi thu thập tín hiệu từ cảm biến tới ứng dụng](../images/an-chain.svg)

---

## 1. Định luật và phần tử: Đọc pin 12,6 V vào chip 3,3 V mà không làm nổ MCU

### 1.1. Ohm, Kirchhoff, Chia áp và Công suất qua bài toán thật
Pin LiPo 3S sạc đầy có điện áp **$12{,}6\text{ V}$**, nhưng chân ADC của STM32 chỉ chịu tối đa **$3{,}3\text{ V}$** — nối thẳng là bốc khói ngay lập tức! Ta phải dùng **mạch chia áp** gồm $R_1 = 30\text{ k}\Omega$ và $R_2 = 10\text{ k}\Omega$:

![Mạch chia áp đọc pin LiPo 12.6V và tương đương Thévenin](images/ec-real-divider-thevenin.svg)

- **Định luật Ohm ($V = IR$) & Nối tiếp:** Tổng trở $R_1 + R_2 = 40\text{ k}\Omega \Rightarrow$ dòng rò liên tục từ pin là $I = 12{,}6 / 40\,000 = 0{,}315\text{ mA}$ (rất nhỏ, không làm hao pin!).
- **Công suất tỏa nhiệt ($P = V^2 / R$):** $P = 12{,}6^2 / 40\,000 \approx 3{,}97\text{ mW}$ — điện trở dán 0603 (chịu 100 mW) mát lạnh hoàn toàn. (Ngược lại, nếu bạn chọn nhầm $R_1 = 30\;\Omega, R_2 = 10\;\Omega$, công suất vọt lên **$3{,}97\text{ W}$** — điện trở sẽ bốc khói sau 2 giây!).
- **Chia áp (không tải):** $V_{out} = 12{,}6 \times \frac{10}{30 + 10} = 3{,}15\text{ V} \le 3{,}3\text{ V}$ → an toàn cho ADC.
- **Định lý Thévenin ($V_{th}, R_{th}$) — "Chiếc hộp đen thần kỳ":** Nhìn từ chân ADC ngược ra mạch chia áp, toàn bộ pin và 2 điện trở hành xử **y hệt** một nguồn lý tưởng $V_{th} = 3{,}15\text{ V}$ mắc nối tiếp một điện trở nội $R_{th} = R_1 \parallel R_2 = \frac{30 \times 10}{30 + 10} = 7{,}5\text{ k}\Omega$.
  - *Hệ quả thực tế:* Nếu bạn cắm thêm một tải $R_{\text{load}} = 10\text{ k}\Omega$ vào chân $V_{out}$, nó sẽ chia áp tiếp với $R_{th} = 7{,}5\text{ k}\Omega$, làm điện áp sụt thê thảm từ $3{,}15\text{ V}$ xuống còn $3{,}15 \times \frac{10}{17{,}5} = 1{,}8\text{ V}$! Đó là lý do công thức chia áp chỉ đúng khi tải có trở kháng rất lớn so với $R_{th}$.

### 1.2. Trực giác vật lý của ba phần tử R, C, L
Hãy nhớ **định luật bảo toàn năng lượng** dưới dạng cơ học (xem nửa phải hình trên):
- **Điện trở ($R$):** Như **ma sát** — cản dòng điện và đốt năng lượng thành nhiệt ($P = I^2 R$).
- **Tụ điện ($C$, $i = C\frac{dv}{dt}$, $Z_C = \frac{1}{j\omega C}$):** Như **bình tích áp nước** — **điện áp trên tụ KHÔNG THỂ thay đổi đột ngột** (muốn đổi áp tức thời phải có dòng vô hạn!).
  - Với tín hiệu DC ($\omega = 0$): $Z_C = \infty$ (hở mạch — chặn DC).
  - Với nhiễu tần số cao ($\omega$ lớn): $Z_C \approx 0$ (ngắn mạch xuống đất — **xả sạch nhiễu nguồn**, đó là lý do tụ decoupling nằm khắp bo mạch!).
- **Cuộn cảm ($L$, $v = L\frac{di}{dt}$, $Z_L = j\omega L$):** Như **bánh đà nặng có quán tính** — **dòng điện qua cuộn cảm KHÔNG THỂ ngắt đột ngột**! Nếu bạn đột ngột ngắt công tắc động cơ (tải cảm $L$), dòng đang chạy buộc phải tìm lối thoát và kích điện áp vọt lên hàng trăm volt — đây là nguyên nhân số 1 làm chết MOSFET (Mục 8).

---

## 2. Mạch RC: Hằng số thời gian $\tau$, chống dội nút nhấn và lọc nhiễu

$$\tau = RC, \qquad f_c = \frac{1}{2\pi RC}, \qquad H(j\omega) = \frac{1}{1 + j\omega RC}$$

![Đáp ứng bước và đáp ứng tần số của mạch RC](../images/an-rc.svg)

Một điện trở $R = 10\text{ k}\Omega$ và một tụ $C = 100\text{ nF}$ (chưa tới 200 đồng tiền linh kiện) tạo ra $\tau = 1\text{ ms}$ và tần số cắt $f_c = \frac{1}{2\pi \cdot 10^{-3}} \approx 159\text{ Hz}$. Hãy xem nó làm hai việc kỳ diệu trên bo mạch STM32:

![Mạch RC chống dội nút nhấn và lọc nhiễu PWM](images/ec-real-rc-debounce.svg)

### 2.1. Trong miền thời gian — Quy tắc 1τ – 3τ – 5τ (Chống dội nút nhấn)
Khi bạn bấm một nút nhấn cơ khí trên robot, hai lá đồng bên trong thực tế **nảy tanh tách hàng chục lần trong 2–5 ms** (đường màu đỏ) — nếu nối thẳng vào chân ngắt MCU, một lần bấm sẽ bị đếm thành 8 lần!
- Qua mạch RC với $\tau = 1\text{ ms}$:
  - Sau **$1\tau = 1\text{ ms}$:** Tụ nạp được **63,2%** ($2{,}09\text{ V}$).
  - Sau **$3\tau = 3\text{ ms}$:** Đạt **95,0%** ($3{,}14\text{ V}$).
  - Sau **$5\tau = 5\text{ ms}$:** Đạt **99,3%** (coi như đã nạp đầy hoàn toàn).
- Mọi cú nảy siêu nhanh đều bị tụ $C$ "nuốt trọn", đầu ra lên êm ái thành đúng 1 xung sạch!
- **Thời gian sườn lên 10–90% ($t_r \approx 2{,}2\tau \approx 0{,}35/f_c$):** Trong truyền thông tốc độ cao (SPI 10 MHz), nếu dây dẫn có điện dung ký sinh lớn làm $f_c$ giảm xuống 5 MHz, thì $t_r \approx 0{,}35 / (5\cdot 10^6) = 70\text{ ns}$ — xung vuông bị bo tròn méo thành tam giác và mất dữ liệu!

### 2.2. Trong miền tần số — Bộ lọc thông thấp (Lọc nhiễu PWM động cơ)
- Cảm biến nhiệt độ hoặc góc xoay biến đổi chậm quanh **10–15 Hz** ($\ll 159\text{ Hz}$): đi qua mạch RC nguyên vẹn (~0 dB).
- Nhiễu từ bộ lái động cơ PWM ở **16 kHz** (gấp 100 lần $f_c = 159\text{ Hz}$, tức 2 decade): mỗi decade suy hao −20 dB → tổng suy hao **−40 dB**, tức là biên độ nhiễu bị **giảm đi 100 lần**!

---

## 3. Biến đổi Laplace và hàm truyền: Đọc "sức khỏe" mạch điện trên mặt phẳng $s$

$$X(s) = \int_0^\infty x(t) e^{-st}\,dt, \qquad H(s) = \frac{Y(s)}{X(s)}, \qquad s = \sigma + j\omega$$

Tại sao kỹ sư điện và điều khiển lại chuyển phương trình vi phân khó chịu sang miền $s$?
- **Phép màu đại số:** Đạo hàm $\frac{d}{dt}$ biến thành **nhân với $s$**, tích phân $\int dt$ biến thành **chia cho $s$**, tích chập phức tạp biến thành **phép nhân $Y(s) = X(s)H(s)$**! Một mạch RLC phức tạp chỉ còn là bài toán chia áp đại số với $Z_C = \frac{1}{sC}$ và $Z_L = sL$.

![Mặt phẳng s và độ ổn định hệ thống cùng quy tắc Bode](images/ec-real-s-plane-bode.svg)

### 3.1. Nhìn vị trí các cực (nghiệm mẫu số của $H(s)$) để đoán ngay số phận hệ thống
Mỗi cực $p = \sigma + j\omega$ tương ứng một thành phần đáp ứng $e^{\sigma t} \cos(\omega t)$:
- **Nửa trái mặt phẳng ($\sigma < 0$, vùng xanh lá):** $e^{\sigma t} \to 0$ theo thời gian → hệ **ổn định**, mọi nhiễu động đều tắt dần. Cực càng xa trục ảo sang trái, tắt càng nhanh.
- **Ngay trên trục ảo ($\sigma = 0$):** Dao động mãi không tắt (mạch tạo dao động).
- **Nửa phải mặt phẳng ($\sigma > 0$, vùng đỏ):** $e^{\sigma t} \to \infty$ → hệ **mất ổn định**! Trong mạch op-amp là tiếng rít tự kích, còn trên robot tự lái là hiện tượng đánh lái rung lắc dữ dội rồi lao vào tường!

### 3.2. Đồ thị Bode — Bản đồ tần số vẽ bằng tay trong 10 giây
Thay $s = j\omega$ vào $H(s)$, ta được đáp ứng tần số:
- **Mỗi cực ở $f_c$:** Sau tần số $f_c$, biên độ cắm đầu xuống thêm **−20 dB/decade** (tần số tăng 10 lần → biên độ giảm 10 lần), và pha bị trễ dần tới **−90°**.
- **Mỗi zero nửa trái ở $f_z$:** Nâng dốc thêm **+20 dB/decade** và kéo pha lên **+90°**.
- **Cảnh báo sống còn với mạch hồi tiếp:** Hệ 2 cực làm trễ pha tới **−180°**. Nếu tại tần số mà pha chạm −180° mà độ lợi vòng vẫn $\ge 1$ (0 dB), tín hiệu hồi tiếp âm bị đảo dấu thành **hồi tiếp dương** → mạch op-amp hoặc bộ điều khiển PID sẽ **tự dao động mất ổn định**!

---

## 4. Khuếch đại thuật toán (Op-amp): Từ lý tưởng đến giới hạn thật trên datasheet

![Mạch đảo, không đảo và đệm](../images/an-opamp.svg)

Khi có **hồi tiếp âm** (nối đầu ra ngược về chân `−`), bạn chỉ cần nhớ đúng **2 quy tắc vàng** là giải được 90% mạch op-amp:
1. **Không có dòng điện chảy vào hai chân `+` và `−`** ($I_+ = I_- = 0$).
2. **Op-amp tự gồng hết sức giữ $V_+ = V_-$** (nối tắt ảo).

### 4.1. Bốn mạch kinh điển trong hệ thống nhúng & cảm biến
- **Mạch đệm (Buffer, độ lợi 1):** $V_{out} = V_{in}$, nhưng đầu vào trở kháng siêu lớn (không hút dòng làm sụt áp cảm biến), còn đầu ra trở kháng cực nhỏ (lái khỏe tụ lấy mẫu ADC).
- **Khuếch đại vi sai & Instrumentation (3 op-amp, $A_v = 1 + 2R/R_G$):** Để đo dòng động cơ robot $5\text{ A}$, ta cho dòng chảy qua điện trở **Shunt $10\text{ m}\Omega$** tạo ra sụt áp nhỏ xíu $50\text{ mV}$. Mạch khuếch đại vi sai lấy hiệu $(V_2 - V_1)$ nhân lên **$50\times$ thành $2{,}50\text{ V}$** cho ADC đọc, đồng thời **triệt tiêu nhiễu chung (common-mode)** bám trên cả hai dây!
- **Mạch Transimpedance (TIA, $V_{out} = -I_{in} R_f$):** Cảm biến quang **Photodiode** (trong LiDAR, cảm biến dò line, cảm biến nhịp tim) không xuất ra điện áp mà xuất ra **dòng điện siêu nhỏ vài $\mu\text{A}$**. Mạch TIA dùng $R_f = 100\text{ k}\Omega$ biến $10\;\mu\text{A}$ thành $1{,}0\text{ V}$ sạch sẽ!

### 4.2. Bốn giới hạn thật mà datasheet sẽ "cắn" bạn nếu bỏ qua

![Op-amp khuếch đại dòng Shunt, Slew Rate và Bộ lọc Sallen-Key](images/ec-real-opamp-sensor.svg)

1. **Tích độ lợi – băng thông (GBW):** Op-amp rẻ tiền LM358 có $\mathrm{GBW} = 1\text{ MHz}$. Nếu bạn thiết kế độ lợi **$50\times$** để đo dòng động cơ, băng thông thật của mạch tụt ngay xuống chỉ còn $1\text{ MHz} / 50 = 20\text{ kHz}$! Muốn khuếch đại mạnh ở tần số cao, phải chia làm 2 tầng hoặc mua op-amp GBW cao hơn.
2. **Tốc độ quét (Slew Rate — SR):** Là tốc độ tối đa mà điện áp đầu ra có thể thay đổi ($\text{V}/\mu\text{s}$). Với sóng sin $f = 100\text{ kHz}$, biên độ đỉnh $1\text{ V}$, độ dốc lớn nhất là $2\pi f V_{peak} \approx 0{,}63\text{ V}/\mu\text{s}$. Nếu dùng LM358 ($SR \approx 0{,}3\text{ V}/\mu\text{s}$), sóng sin đẹp đẽ sẽ bị **méo bẹp thành sóng tam giác** (nửa trái hình trên)!
3. **Điện áp lệch đầu vào ($V_{OS}$):** Do linh kiện bán dẫn không bao giờ đối xứng 100%, dù chập hai đầu vào bằng 0, op-amp vẫn tự tưởng có $V_{OS} = 2\text{ mV}$. Với độ lợi $50\times$, sai số đầu ra bị phóng đại lên **$100\text{ mV}$** (tương đương bạn đọc nhầm dòng động cơ đang đứng yên thành $0{,}2\text{ A}$!).
4. **Biên đầu ra (Rail-to-rail):** Op-amp thường (như LM358 cấp nguồn $3{,}3\text{ V}$) chỉ kéo đầu ra lên được tối đa ~$1{,}8\text{ V}$ chứ **không chạm được $3{,}3\text{ V}$**! Luôn kiểm tra mục *Output Voltage Swing* trên datasheet, kể cả loại quảng cáo "rail-to-rail" (thường vẫn hụt 20–50 mV khi kéo tải).

---

## 5. Bộ lọc tích cực bậc hai: Khi mạch RC bậc một cắt nhiễu quá "hiền"

$$H(s) = \frac{\omega_0^2}{s^2 + \frac{\omega_0}{Q}s + \omega_0^2}, \qquad \zeta = \frac{1}{2Q}$$

![Bộ lọc thông thấp bậc hai với các Q khác nhau](../images/an-filter2.svg)

Mạch RC bậc một chỉ giảm nhiễu **−20 dB/decade** (tần số tăng 10 lần nhiễu mới giảm 10 lần). Nếu tín hiệu cảm biến là $1\text{ kHz}$ và nhiễu nằm ngay ở $5\text{ kHz}$, mạch RC bậc một gần như bó tay. Ta dùng **bộ lọc tích cực bậc hai (Sallen–Key)** cắt dốc gấp đôi (**−40 dB/decade**, xem nửa phải hình `ec-real-opamp-sensor.svg` ở trên)!

### Chọn họ bộ lọc nào theo hệ số phẩm chất $Q$?
- **Butterworth ($Q = 0{,}707$, Sallen–Key chọn $C_1 = 2C_2$):** Dải thông **phẳng tuyệt đối** (không có gợn lồi lõm), độ cắt sắc gọn → **lựa chọn mặc định** cho đo lường cảm biến và lọc chống chồng phổ trước ADC.
- **Bessel ($Q = 0{,}577$):** Cắt kém gắt hơn một chút nhưng **trễ nhóm phẳng** (mọi tần số đi qua cùng tốc độ) → giữ nguyên dạng xung vuông, không bị vọt lố (overshoot). Cực kỳ cần cho tín hiệu xung siêu âm, encoder hoặc nhịp tim ECG.
- **Chebyshev I ($Q > 0{,}707$, ví dụ $Q = 1{,}5$):** Vách cắt cực dốc ngay sau $f_0$, nhưng phải trả giá bằng **gợn sóng (ripple)** ngay trong dải thông và xung bị rung lắc.
- **Elliptic:** Dốc nhất có thể với cùng bậc lọc, nhưng gợn ở cả hai dải và méo pha nặng — dùng trong viễn thông/RF khi cần tách hai kênh tần số nằm sát rạt nhau.

---

## 6. Nhiễu: Kẻ thù vật lý không thể xóa bỏ của mọi mạch đo lường

Ngay cả khi bạn tắt hết động cơ, tắt Wi-Fi và nhốt bo mạch vào hộp sắt kín mít, tín hiệu vẫn còn nhiễu vì **nhiệt độ phòng ($300\text{ K}$) làm các electron bên trong điện trở rung lắc hỗn loạn**!

- **Nhiễu nhiệt (Johnson–Nyquist) $v_{rms} = \sqrt{4kTRB}$:**
  - *Ví dụ số:* Điện trở $10\text{ k}\Omega$ ở $300\text{ K}$, đo trong băng thông $10\text{ kHz}$ tự sinh ra **$1{,}29\;\mu\text{V}_{rms}$**. Nếu bạn chọn điện trở $1\text{ M}\Omega$ (lớn gấp 100 lần), nhiễu nhiệt tăng gấp 10 lần lên $12{,}9\;\mu\text{V}_{rms}$!
  - *Bài học thiết kế:* Đừng chọn điện trở quá lớn trong mạch khuếch đại tín hiệu yếu, và **luôn bóp băng thông $B$ xuống đúng mức cần thiết** (băng thông nhiễu tương đương của mạch RC bậc một là $B = \frac{\pi}{2} f_c \approx 1{,}57 f_c$).
- **Nhiễu Shot ($i_{rms} = \sqrt{2q I_{DC} B}$):** Do dòng điện gồm các hạt electron rời rạc rơi lách tách như hạt mưa lên mái tôn — rất quan trọng trong cảm biến quang **Photodiode** và **cảm biến ảnh CMOS** khi chụp thiếu sáng!
- **Nhiễu $kT/C$ ($v_{rms} = \sqrt{kT/C}$):** Nhiễu nhiệt bị "đóng băng" trên tụ lấy mẫu mỗi khi khóa ADC đóng lại. Tụ càng nhỏ, nhiễu $kT/C$ càng lớn.
- **Cộng nhiễu độc lập ($v_{\text{tổng}} = \sqrt{v_1^2 + v_2^2 + \dots}$):** Vì nhiễu cộng theo bình phương (RSS), nếu nguồn nhiễu A là $100\;\mu\text{V}$ và nguồn nhiễu B là $20\;\mu\text{V}$, tổng chỉ là $\sqrt{100^2 + 20^2} = 102\;\mu\text{V}$. **Đừng tốn tiền tối ưu nguồn nhiễu nhỏ khi chưa dẹp nguồn nhiễu lớn nhất!**

---

## 7. Giao tiếp với ADC: Số hóa thế giới thực vào vi điều khiển STM32

![Tụ Sample-and-Hold của ADC và lọc chống chồng phổ](images/ec-real-adc-sampling.svg)

### 7.1. Độ phân giải (LSB), SNR lý tưởng và ENOB
Xét ADC 12-bit trên STM32 với điện áp tham chiếu $V_{ref} = 3{,}3\text{ V}$:
- **Bước lượng tử ($\mathrm{LSB} = V_{ref}/2^N$):** $3{,}3 / 4096 \approx \mathbf{0{,}806\text{ mV}}$. Mọi biến thiên điện áp nhỏ hơn $0{,}8\text{ mV}$ đều bị làm tròn mất (tạo ra **nhiễu lượng tử** $\mathrm{LSB}/\sqrt{12} \approx 0{,}23\text{ mV}_{rms}$).
- **SNR lý tưởng ($6{,}02 N + 1{,}76\text{ dB}$):** Với $N = 12$ bit, trần lý tưởng là **$74\text{ dB}$** (tỉ số tín hiệu/nhiễu tối đa ~5 000 lần). Mỗi thêm **1 bit** ADC cho bạn thêm đúng **6 dB** (gấp đôi độ phân giải).
- **Số bit hiệu dụng (ENOB):** Trên thực tế, nhiễu mạch in và sai số phi tuyến làm SINAD của ADC 12-bit tụt xuống khoảng $65\text{ dB} \Rightarrow \mathrm{ENOB} = (65 - 1{,}76)/6{,}02 \approx \mathbf{10{,}5\text{ bit}}$ (1,5 bit cuối chỉ toàn nhiễu nhảy loạn!).
- **Mẹo Oversampling (lấy trung bình $4^n$ mẫu → thêm $n$ bit):** Nếu có nhiễu trắng cỡ 1 LSB, lấy trung bình **16 mẫu ($4^2$)** giúp ADC 12-bit đạt độ mịn tương đương **14-bit** miễn phí!

### 7.2. Cái bẫy trở kháng cao & Tụ Sample-and-Hold ($C_{S/H}$)
Hãy nhìn nửa trái hình trên — **đây là lỗi gặp ở 80% kỹ sư nhúng mới làm mạch chia áp pin!**
- Bên trong chân ADC có một công tắc và một tụ lấy mẫu nhỏ $C_{S/H} \approx 8\text{ pF}$. Khi ADC lấy mẫu, công tắc đóng lại trong thời gian rất ngắn $t_{sample}$ (ví dụ $0{,}5\;\mu\text{s}$) để nạp tụ $C_{S/H}$ lên đúng điện áp của cảm biến.
- Để sai số nạp nhỏ hơn $\frac{1}{2}\text{ LSB}$ cho ADC $N = 12$ bit, thời gian nạp phải thỏa mãn:
  $$t_{sample} \ge (R_s + R_{ADC}) C_{S/H} (N + 1)\ln 2 \approx 9\tau$$
- **Ví dụ số:** Nếu bạn dùng mạch chia áp trở kháng cao $R_s = 100\text{ k}\Omega$ để tiết kiệm pin, hằng số thời gian là $\tau = 100\text{ k}\Omega \times 8\text{ pF} = 0{,}8\;\mu\text{s} \Rightarrow$ cần tới **$7{,}2\;\mu\text{s}$** để nạp đủ chính xác! Nếu để $t_{sample} = 0{,}5\;\mu\text{s}$, tụ nạp chưa được một nửa, số đọc ADC sai lệch hàng trăm đơn vị và còn bị nhiễu chéo (crosstalk) từ kênh ADC liền kề!
- **Hai cách xử lý chuẩn:** (1) Đặt một **tụ gốm $100\text{ nF}$** ngay sát chân ADC (hoạt động như "bể chứa điện tích" gấp 12 500 lần $C_{S/H}$ để bơm điện tức thì cho tín hiệu chậm như điện áp pin), HOẶC (2) đặt một **Op-amp đệm** trước chân ADC cho tín hiệu biến đổi nhanh.

### 7.3. Lọc chống chồng phổ (Anti-Aliasing) — Bắt buộc nằm TRƯỚC ADC!
Nhìn nửa phải hình trên: Nếu bạn lấy mẫu ADC ở tần số $f_s = 1\text{ kHz}$ (giới hạn Nyquist $f_s/2 = 500\text{ Hz}$), nhưng trên dây cảm biến có nhiễu động cơ ở $900\text{ Hz}$, thì sau khi ADC lấy mẫu, nhiễu $900\text{ Hz}$ sẽ bị **gập gương (alias)** biến thành một tín hiệu giả ở $1000 - 900 = \mathbf{100\text{ Hz}}$ nằm trộn lẫn vào dữ liệu thật! Một khi đã bị gập chồng phổ, **không có bộ lọc số (FIR/IIR/Kalman) nào trên đời gỡ ra được nữa** → bắt buộc lọc analog trước chân ADC.

---

## 8. MOSFET làm khóa: Lái động cơ 24 V bằng tín hiệu PWM từ vi điều khiển

Chân GPIO của STM32 chỉ xuất được tối đa $3{,}3\text{ V} / 20\text{ mA}$ — không đủ sức kéo nổi một chiếc động cơ DC $24\text{ V} / 5\text{ A}$ ($120\text{ W}$). Ta dùng **MOSFET kênh N** làm công tắc điện tử đóng ngắt 20 000 lần/giây (PWM 20 kHz).

![MOSFET lái động cơ PWM, Diode dập xung và Tổn hao chuyển mạch](images/ec-real-mosfet-pwm.svg)

### 8.1. Ba nguồn sinh nhiệt quyết định MOSFET có bốc khói không
1. **Tổn hao dẫn ($P_{\text{dẫn}} = I_{rms}^2 R_{DS(on)}$):** Khi MOSFET bật hoàn toàn, nó giống một điện trở cực nhỏ $R_{DS(on)} = 20\text{ m}\Omega$. Với dòng $5\text{ A}$, nó tỏa nhiệt $5^2 \times 0{,}02 = \mathbf{0{,}5\text{ W}}$.
   - **Cái bẫy kinh điển $V_{GS(th)}$:** Đừng bao giờ chọn MOSFET theo điện áp ngưỡng $V_{GS(th)} = 2\text{ V}$ rồi nghĩ STM32 $3{,}3\text{ V}$ sẽ bật tốt! Ở $V_{GS(th)}$, MOSFET mới hé mở được vài trăm $\mu\text{A}$ ($R_{DS(on)}$ còn rất lớn!). Hãy luôn đọc dòng **$R_{DS(on)}$ được đo ở mức $V_{GS}$ thật** (chọn loại *Logic-Level MOSFET* có thông số $R_{DS(on)}$ tại $V_{GS} = 3{,}3\text{ V}$ hoặc dùng IC **Gate Driver** đẩy lên $10\text{ V}$).
2. **Tổn hao chuyển mạch ($P_{sw} \approx \frac{1}{2} V_{DS} I_D (t_r + t_f) f_{sw}$):** Nhìn hai hình tam giác màu đỏ ở nửa phải hình trên — trong khoảnh khắc bật ($t_r$) và tắt ($t_f$), **cả điện áp $V_{DS}$ lẫn dòng $I_D$ cùng khác 0** tạo ra xung nhiệt nhọn! Tần số PWM $f_{sw}$ càng cao hoặc nạp xả cổng càng chậm ($R_g$ quá lớn), MOSFET càng nóng ran.
3. **Tổn hao mạch lái cổng ($P_g = Q_g V_{GS} f_{sw}$):** Cổng Gate của MOSFET thực chất là một tụ điện cần nạp/xả điện tích $Q_g$ mỗi chu kỳ.
4. **Tính nhiệt độ mối nối ($T_J = T_A + P_{\text{tổng}} R_{\theta JA}$):** Với tổng công suất $0{,}9\text{ W}$, môi trường $T_A = 25^\circ\text{C}$, vỏ TO-220 không gắn tản nhiệt ($R_{\theta JA} = 62^\circ\text{C/W}$), chip nóng lên $25 + 0{,}9 \times 62 = \mathbf{80{,}8^\circ\text{C}}$ (còn an toàn dưới giới hạn $150^\circ\text{C}$, nhưng sờ tay sẽ bỏng!).

### 8.2. Diode dập xung (Flyback Diode) — "Áo giáp chống sét" cho tải cảm
Động cơ và cuộn hút relay đều là **cuộn cảm $L$**. Khi MOSFET đột ngột khóa lại trong 50 ns, dòng $5\text{ A}$ bị chặn đứng khiến $v = L\frac{di}{dt}$ **vọt lên vài trăm volt** đánh thủng ngay MOSFET! Gắn **Diode dập** song song ngược chiều với động cơ tạo ra một vòng tròn an toàn để dòng quán tính của cuộn cảm tự chảy vòng tiêu tán êm ái.

---

## 9. Những lỗi phần cứng kinh điển (Khiến bo mạch chạy chập chờn hoặc bốc khói)

| Lỗi thiết kế mạch | Chuyện gì xảy ra trên thực tế? | Cách sửa đúng chuẩn kỹ sư |
|---|---|---|
| **Nối mạch chia áp trở kháng cao ($100\text{ k}\Omega$) thẳng vào ADC** | Tụ $C_{S/H}$ không kịp nạp → giá trị ADC sụt thấp, nhảy loạn hoặc bị ảnh hưởng bởi kênh ADC khác. | Thêm tụ $100\text{ nF}$ sát chân ADC (tín hiệu chậm) hoặc op-amp đệm (tín hiệu nhanh), và tăng *sampling time* trong phần mềm. |
| **Dùng Op-amp hở vòng làm bộ so sánh (Comparator)** | Op-amp bị đẩy vào bão hòa sâu, thoát ra cực chậm (mất hàng chục $\mu\text{s}$), đầu ra chập chờn khi tín hiệu có nhiễu quanh ngưỡng. | Dùng IC **Comparator chuyên dụng** (như LM393) và thêm điện trở hồi tiếp dương tạo **độ trễ (Hysteresis / Schmitt trigger)**. |
| **Quên tụ Decoupling $100\text{ nF}$ sát chân nguồn IC** | Khi MCU chuyển mạch ở tần số MHz, dòng xung đột ngột qua độ tự cảm dây đồng làm **sụt áp nguồn cục bộ** → MCU tự reset vô cớ hoặc đọc ADC đầy nhiễu! | Đặt 1 tụ gốm $100\text{ nF}$ **càng sát chân VCC–GND của từng IC càng tốt** (cách dưới 2–3 mm). |
| **Tính $f_c = 1/(RC)$ thay vì $1/(2\pi RC)$** | Nhầm giữa tần số góc $\omega_c$ (rad/s) và tần số $f_c$ (Hz) → tần số cắt bị sai lệch **gấp 6,28 lần**! | Luôn nhớ chia cho $2\pi$: $R = 10\text{ k}\Omega, C = 100\text{ nF} \Rightarrow f_c \approx 159\text{ Hz}$ (không phải $1000\text{ Hz}$). |
| **Ghép 2 tầng RC nối tiếp rồi nhân thẳng $H_1(s) \cdot H_2(s)$** | Tầng RC phía sau hút dòng làm **tải nặng tầng phía trước**, làm lệch hoàn toàn tần số cắt tính toán. | Đặt op-amp đệm giữa 2 tầng, chọn $R_2 \ge 10 R_1$, hoặc dùng thẳng mạch lọc bậc hai **Sallen–Key**. |

---

## Tóm lại một câu cho mỗi chương

1. **Định luật & Phần tử:** Chia áp hạ điện áp pin, Thévenin cho biết trở kháng ra $R_{th}$ khi kéo tải, tụ $C$ chống đổi áp đột ngột còn cuộn cảm $L$ chống đổi dòng đột ngột.
2. **Mạch RC:** Hằng số $\tau = RC$ quyết định tốc độ nạp sạch nút nhấn ($5\tau \approx 99{,}3\%$), còn $f_c = 1/(2\pi RC)$ quyết định ngưỡng cắt nhiễu cao tần (−20 dB/decade).
3. **Laplace & Bode:** Biến vi phân thành đại số miền $s$; mọi cực phải nằm nửa trái mặt phẳng $s$ để hệ ổn định, và tránh để độ trễ pha chạm −180° khi độ lợi vòng còn $\ge 1$.
4. **Op-amp:** Khi có hồi tiếp âm thì $V_+ = V_-$ và dòng vào bằng 0, nhưng luôn kiểm tra băng thông thật ($\mathrm{GBW}/A_v$), Slew Rate, Offset và biên nguồn trên datasheet.
5. **Bộ lọc bậc hai:** Sallen–Key cắt nhiễu gắt gấp đôi (−40 dB/decade); chọn Butterworth ($C_1 = 2C_2$) để phẳng biên độ hoặc Bessel để giữ nguyên dạng xung.
6. **Nhiễu:** Nhiễu nhiệt tăng theo $\sqrt{RB}$, cộng nhiễu độc lập theo căn tổng bình phương — luôn dẹp nguồn nhiễu lớn nhất và bóp băng thông về đúng nhu cầu.
7. **Giao tiếp ADC:** Mỗi bit tăng 6 dB SNR; phải đảm bảo nạp kịp tụ $C_{S/H}$ (chống trở kháng nguồn cao) và lọc chống chồng phổ analog *trước* khi lấy mẫu.
8. **MOSFET làm khóa:** Chọn theo $R_{DS(on)}$ ở $V_{GS}$ thật (không theo $V_{GS(th)}$), tính đủ tổn hao dẫn + chuyển mạch cho $T_J$, và **luôn gắn diode dập** cho động cơ/relay.
9. **Lỗi hay gặp:** Luôn gắn tụ decoupling $100\text{ nF}$ sát chân IC, dùng comparator có trễ thay vì op-amp hở vòng, nhớ chia $2\pi$ khi tính $f_c$, và đừng nhân 2 tầng RC khi chưa có đệm.
