# 05. Mạch điện và xử lý tín hiệu tương tự

> **Dùng nhiều ở:** Embedded Systems ([Module 04](https://github.com/namlp198/embedded-systems-master-curriculum/blob/main/01-Engineering-Fundamentals/04-Analog-Electronics-and-Sensors.md), [Module 12](https://github.com/namlp198/embedded-systems-master-curriculum/blob/main/03-STM32-Low-Level/12-ADC-DAC-and-Analog.md)), Computer Vision (cảm biến ảnh), Network (tầng vật lý).

![Chuỗi thu thập tín hiệu từ cảm biến tới ứng dụng](images/an-chain.svg)

## 1. Định luật và phần tử

| Nội dung | Công thức |
|---|---|
| Ohm | $V = IR$ |
| Kirchhoff dòng KCL (Kirchhoff's Current Law) | Tổng dòng vào một nút bằng 0 |
| Kirchhoff áp KVL (Kirchhoff's Voltage Law) | Tổng điện áp quanh một vòng kín bằng 0 |
| Công suất | $P = VI = I^2R = V^2/R$ |
| Nối tiếp / song song | $R_1 + R_2$ / $\dfrac{R_1R_2}{R_1+R_2}$ |
| Chia áp (không tải) | $V_{out} = V_{in}\dfrac{R_2}{R_1+R_2}$ |
| Thévenin | Nguồn $V_{th}$ (áp hở mạch) nối tiếp $R_{th}$ |

| Phần tử | Quan hệ $v$–$i$ | Trở kháng | Năng lượng | Không thể đổi đột ngột |
|---|---|---|---|---|
| R | $v = Ri$ | $R$ | tiêu tán | |
| C | $i = C\dfrac{dv}{dt}$ | $\dfrac{1}{j\omega C}$ | $\frac{1}{2}CV^2$ | điện áp |
| L | $v = L\dfrac{di}{dt}$ | $j\omega L$ | $\frac{1}{2}LI^2$ | dòng điện |

## 2. Mạch RC

$$
\tau = RC, \qquad f_c = \frac{1}{2\pi RC}, \qquad H(j\omega) = \frac{1}{1 + j\omega RC}
$$

![Đáp ứng bước và đáp ứng tần số của mạch RC](images/an-rc.svg)

| Thời gian | 1τ | 2τ | 3τ | 4τ | 5τ |
|---|---|---|---|---|---|
| Mức nạp | 63,2% | 86,5% | 95,0% | 98,2% | 99,3% |

Thời gian sườn lên 10–90% của hệ bậc một: $t_r \approx 2{,}2\tau \approx 0{,}35/f_c$.

**Ví dụ số.** R = 10 kΩ, C = 100 nF: τ = 1 ms, $f_c$ ≈ 159 Hz.

## 3. Biến đổi Laplace và hàm truyền

$$
X(s) = \int_0^\infty x(t) e^{-st} dt, \qquad H(s) = \frac{Y(s)}{X(s)}, \qquad s = \sigma + j\omega
$$

| $x(t)$, $t \ge 0$ | $X(s)$ | Phép toán | Trong miền $s$ |
|---|---|---|---|
| $\delta(t)$ | $1$ | Đạo hàm | $sX(s) - x(0)$ |
| $1$ | $1/s$ | Tích phân | $X(s)/s$ |
| $t$ | $1/s^2$ | Trễ $T$ | $e^{-sT}X(s)$ |
| $e^{-at}$ | $1/(s+a)$ | Tích chập | $X(s)H(s)$ |
| $\sin\omega t$ | $\omega/(s^2+\omega^2)$ | Giá trị cuối | $\lim_{s\to0} sX(s)$ |
| $\cos\omega t$ | $s/(s^2+\omega^2)$ | | (chỉ khi các cực của $sX(s)$ ở nửa trái) |

Hệ ổn định khi mọi cực nằm ở nửa trái mặt phẳng $s$. Đáp ứng tần số là $H(s)$ tại $s = j\omega$. **Đồ thị Bode:** mỗi cực thêm −20 dB/decade và tới −90°; mỗi zero nửa trái thêm +20 dB/decade và tới +90°.

## 4. Khuếch đại thuật toán

Quy tắc lý tưởng khi có hồi tiếp âm: (1) dòng vào hai đầu bằng 0; (2) $V_+ = V_-$.

![Mạch đảo, không đảo và đệm](images/an-opamp.svg)

| Mạch | Hàm truyền |
|---|---|
| Cộng đảo | $V_{out} = -R_f\left(\dfrac{V_1}{R_1} + \dfrac{V_2}{R_2}\right)$ |
| Vi sai, $V_2$ qua $R_2$ vào đầu +, $R_3$ xuống đất, $R_f/R_1 = R_3/R_2$ | $V_{out} = \dfrac{R_f}{R_1}(V_2 - V_1)$ |
| Transimpedance (photodiode) | $V_{out} = -I_{in}R_f$ |
| Instrumentation 3 op-amp | $A_v = 1 + 2R/R_G$ (tầng sau độ lợi 1) |

| Giới hạn thật | Kiểm tra |
|---|---|
| Gain-bandwidth | $f_{-3dB} \approx \mathrm{GBW}/(1 + R_f/R_g)$ |
| Slew rate | Cần $SR \ge 2\pi f V_{peak}$ cho sóng sin |
| Offset | Sai số đầu ra ≈ $V_{OS}(1 + R_f/R_g)$ |
| Biên đầu ra, dải common-mode | So với datasheet, kể cả loại rail-to-rail |

**Ví dụ số.** Sóng sin 100 kHz, đỉnh 1 V cần SR (Slew Rate) ≥ 0,63 V/µs. Op-amp GBW (Gain–Bandwidth product) 1 MHz với độ lợi 10 chỉ còn băng thông khoảng 100 kHz.

## 5. Bộ lọc tích cực bậc hai

$$
H(s) = \frac{\omega_0^2}{s^2 + \frac{\omega_0}{Q}s + \omega_0^2}, \qquad \zeta = \frac{1}{2Q}
$$

![Bộ lọc thông thấp bậc hai với các Q khác nhau](images/an-filter2.svg)

| Họ bộ lọc | Đặc điểm | Chọn khi |
|---|---|---|
| Butterworth | Biên độ phẳng nhất trong dải thông | Mặc định cho đo lường |
| Bessel | Trễ nhóm phẳng, ít méo dạng xung | Cần giữ dạng sóng, xung |
| Chebyshev I | Dốc hơn, có gợn trong dải thông | Cần chuyển tiếp nhanh |
| Elliptic | Dốc nhất, gợn ở cả hai dải | Chấp nhận gợn và méo pha |

Sallen–Key độ lợi 1, $R_1 = R_2 = R$, với $C_1$ là tụ hồi tiếp từ đầu ra và $C_2$ là tụ xuống đất: $f_0 = \dfrac{1}{2\pi R\sqrt{C_1C_2}}$, $Q = \dfrac{1}{2}\sqrt{C_1/C_2}$. Butterworth cần $C_1 = 2C_2$.

## 6. Nhiễu

| Nguồn | Công thức |
|---|---|
| Nhiễu nhiệt điện trở | $v_{rms} = \sqrt{4kTRB}$ |
| Nhiễu shot | $i_{rms} = \sqrt{2qI_{DC}B}$ |
| Nhiễu kT/C của mạch lấy mẫu | $v_{rms} = \sqrt{kT/C}$ |
| Cộng nhiễu độc lập | $v = \sqrt{v_1^2 + v_2^2 + \dots}$ |
| Băng thông nhiễu của RC (Resistor–Capacitor) bậc một | $B = \frac{\pi}{2}f_c$ |
| SNR (Signal-to-Noise Ratio) | $20\log_{10}(V_{signal,rms}/V_{noise,rms})$ dB |

**Ví dụ số.** 10 kΩ, 300 K, băng thông 10 kHz: nhiễu nhiệt ≈ 1,29 µV rms.

## 7. Giao tiếp với ADC

| Đại lượng | Công thức |
|---|---|
| Bước lượng tử | $\mathrm{LSB} = V_{ref}/2^N$ |
| Nhiễu lượng tử | $\mathrm{LSB}/\sqrt{12}$ rms |
| SNR lý tưởng (sin toàn thang) | $6{,}02N + 1{,}76$ dB |
| Số bit hiệu dụng | $\mathrm{ENOB} = (\mathrm{SINAD} - 1{,}76)/6{,}02$ |
| Thời gian lấy mẫu tối thiểu, sai số ½ LSB (Least Significant Bit) | $t \ge (R_s + R_{ADC})C_{S/H}(N+1)\ln 2$ |
| Lấy trung bình $4^n$ mẫu | Thêm $n$ bit hiệu dụng, nếu nhiễu trắng và đủ lớn so với LSB |

**Ví dụ số.** ADC (Analog-to-Digital Converter) 12 bit, $V_{ref}$ = 3,3 V: LSB ≈ 0,806 mV, SNR lý tưởng ≈ 74 dB, và cần khoảng 9 hằng số thời gian để lấy mẫu chính xác tới ½ LSB.

**Lọc chống chồng phổ** phải nằm *trước* ADC, và suy hao đủ tại $f_s - f_{max}$. Lọc số không gỡ được phần đã chồng phổ ([06](06-xu-ly-tin-hieu-so.md)).

## 8. MOSFET làm khóa

| Đại lượng | Công thức |
|---|---|
| Tổn hao dẫn | $I_{rms}^2 R_{DS(on)}$ |
| Tổn hao chuyển mạch (tải cảm, ước lượng) | $\frac{1}{2}V_{DS}I_D(t_r + t_f)f_{sw}$ |
| Tổn hao mạch lái cổng | $Q_g V_{GS} f_{sw}$ |
| Nhiệt độ mối nối | $T_J = T_A + P R_{\theta JA}$ |

Tải cảm (relay, động cơ) cần diode dập hoặc đường hồi dòng. Chọn MOSFET (Metal–Oxide–Semiconductor Field-Effect Transistor) theo $R_{DS(on)}$ tại $V_{GS}$ thật, không theo $V_{GS(th)}$.

## 9. Lỗi hay gặp

- **Nối mạch chia áp trở kháng cao thẳng vào ADC.** Tụ S/H không kịp nạp; thêm tụ tại chân ADC hoặc op-amp đệm.
- **Dùng op-amp hở vòng làm bộ so sánh.** Phục hồi bão hòa chậm; dùng comparator có trễ (hysteresis).
- **Quên tụ decoupling** 100 nF sát chân nguồn.
- **Tính $f_c$ bằng $1/(RC)$.** Đó là $\omega_c$ (rad/s); tần số Hz phải chia thêm $2\pi$.
- **Ghép hai tầng RC rồi nhân hàm truyền.** Tầng sau tải tầng trước, trừ khi có đệm hoặc trở kháng chênh lớn.

## Nguồn

1. P. Horowitz, W. Hill, *The Art of Electronics*, 3rd ed., Cambridge University Press, 2015. Mục 1, 2, 4, 6, 8.
2. A. Agarwal, *MIT 6.002 Circuits and Electronics*, MIT OpenCourseWare: <https://ocw.mit.edu/courses/6-002-circuits-and-electronics-spring-2007/>. Mục 1, 2.
3. A. V. Oppenheim, *MIT RES.6-007 Signals and Systems*, MIT OpenCourseWare: <https://ocw.mit.edu/courses/res-6-007-signals-and-systems-spring-2011/>. Mục 3.
4. Texas Instruments, *Op Amps for Everyone*, SLOD006B: <https://web.mit.edu/6.101/www/reference/op_amps_everyone.pdf>. Mục 4, 5.
5. W. Kester, Analog Devices, MT-001, *Taking the Mystery out of the Infamous Formula, "SNR = 6.02N + 1.76dB"*: <https://www.analog.com/media/en/training-seminars/tutorials/MT-001.pdf>. Mục 7.
