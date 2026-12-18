# 06. Xử lý tín hiệu số

> **Dùng nhiều ở:** Embedded Systems ([Module 12A](https://github.com/namlp198/embedded-systems-master-curriculum/blob/main/03-STM32-Low-Level/12A-DSP-and-Control.md)), Computer Vision ([2.2](https://github.com/namlp198/computer-vision-master-curriculum/blob/main/02-image-processing/lessons/2.2-spatial-filtering.md), [2.3](https://github.com/namlp198/computer-vision-master-curriculum/blob/main/02-image-processing/lessons/2.3-frequency-domain.md)), SLAM & Nav2 (lọc IMU).
>
> **Đọc trước:** [05. Mạch điện và tín hiệu tương tự](05-mach-dien-tin-hieu-tuong-tu.md).

## 1. Lấy mẫu

Tín hiệu có băng thông tới $f_{max}$ khôi phục được khi $f_s > 2f_{max}$. Thành phần tần số $f$ cao hơn $f_s/2$ xuất hiện ở:

$$
f_{alias} = \left\lvert f - f_s \cdot \mathrm{round}(f/f_s) \right\rvert
$$

![Tín hiệu 9 Hz lấy mẫu ở 10 Hz trông như 1 Hz](images/ds-aliasing.svg)

| Thuật ngữ | Giá trị |
|---|---|
| Chu kỳ lấy mẫu | $T_s = 1/f_s$ |
| Tần số góc chuẩn hóa | $\omega = 2\pi f/f_s$ (rad/mẫu), Nyquist tại $\omega = \pi$ |
| Độ phân giải DFT (Discrete Fourier Transform) $N$ điểm | $\Delta f = f_s/N = 1/T_{\text{quan sát}}$ |

Thực tế chọn $f_s$ từ 5 tới 10 lần băng thông để bộ lọc chống chồng phổ dễ làm hơn.

## 2. Hệ LTI và tích chập

$$
y[n] = (x * h)[n] = \sum_k h[k] x[n-k]
$$

- LTI (Linear Time-Invariant) được mô tả hoàn toàn bởi đáp ứng xung $h[n]$. Ổn định BIBO (Bounded-Input Bounded-Output) khi $\sum \lvert h[n]\rvert < \infty$.
- Độ dài tích chập: $N_x + N_h - 1$.
- Tích chập trong thời gian là phép nhân trong tần số, và ngược lại.
- Tương quan chéo: $r_{xy}[k] = \sum_n x[n]y[n+k]$. Vị trí đỉnh cho biết độ trễ của $y$ so với $x$.

**Ví dụ số.** [1, 2, 3] ∗ [1, 1] = [1, 3, 5, 3].

## 3. Họ biến đổi Fourier

| Biến đổi | Thời gian | Tần số | Công thức |
|---|---|---|---|
| Fourier | Liên tục | Liên tục | $X(f) = \int x(t)e^{-j2\pi ft}dt$ |
| Chuỗi Fourier | Liên tục, tuần hoàn | Rời rạc | $c_k = \frac{1}{T}\int_T x(t)e^{-j2\pi kt/T}dt$ |
| DTFT (Discrete-Time Fourier Transform) | Rời rạc | Liên tục, chu kỳ $2\pi$ | $X(\omega) = \sum_n x[n]e^{-j\omega n}$ |
| DFT FFT (Fast Fourier Transform) | Rời rạc, $N$ mẫu | Rời rạc, $N$ bin | $X[k] = \sum_{n=0}^{N-1} x[n]e^{-j2\pi kn/N}$ |

| Trong thời gian | Trong tần số |
|---|---|
| Trễ $n_0$ mẫu | Nhân $e^{-j\omega n_0}$: chỉ đổi pha |
| Nhân $\cos\omega_0 n$ | Dịch phổ tới $\pm\omega_0$ |
| Xung hẹp | Phổ rộng |
| Parseval | $\sum_n \lvert x[n]\rvert^2 = \frac{1}{N}\sum_k \lvert X[k]\rvert^2$ |

FFT tốn $O(N\log N)$ so với $O(N^2)$ của DFT trực tiếp. Với tín hiệu thực, $X[N-k] = X[k]^\ast$ nên chỉ cần $N/2+1$ bin. Biên độ sóng sin nằm đúng bin $k$ ($0 < k < N/2$) là $2\lvert X[k]\rvert/N$.

## 4. Rò phổ và cửa sổ

![Rò phổ khi số chu kỳ không nguyên, và tác dụng của cửa sổ Hann](images/ds-leakage.svg)

| Cửa sổ | Bề rộng búp chính (bin) | Búp phụ cao nhất | Dùng khi |
|---|---|---|---|
| Chữ nhật | 2 | −13 dB | Số chu kỳ nguyên, tín hiệu quá độ |
| Hann | 4 | −31 dB | Mặc định để phân tích phổ |
| Hamming | 4 | −41 dB | Thiết kế FIR (Finite Impulse Response) |
| Blackman | 6 | −57 dB | Tìm tín hiệu yếu cạnh tín hiệu mạnh |

Bề rộng tính từ zero tới zero. Chèn số 0 (zero-padding) chỉ nội suy phổ cho mịn, không tăng độ phân giải thật. Phương pháp Welch lấy trung bình phổ của nhiều đoạn chồng nhau để giảm phương sai.

## 5. Biến đổi Z

$$
X(z) = \sum_n x[n]z^{-n}, \qquad H(z) = \frac{\sum_k b_k z^{-k}}{1 + \sum_k a_k z^{-k}}
$$

![Vị trí cực và đáp ứng xung tương ứng](images/ds-poles.svg)

- Trễ một mẫu tương ứng với $z^{-1}$. Đáp ứng tần số là $H(z)$ tại $z = e^{j\omega}$.
- Hệ nhân quả ổn định khi mọi cực có $\lvert z\rvert < 1$.
- Cực gần vòng đơn vị tạo đỉnh, zero trên vòng đơn vị tạo điểm triệt.
- Ánh xạ từ miền liên tục: $z = e^{sT_s}$. Song tuyến: $s = \dfrac{2}{T_s}\dfrac{1 - z^{-1}}{1 + z^{-1}}$, cần bù méo tần số (prewarp) $\Omega = \frac{2}{T_s}\tan(\omega/2)$.

## 6. Bộ lọc FIR và IIR

| | FIR | IIR (Infinite Impulse Response) |
|---|---|---|
| Phương trình | $y[n] = \sum b_k x[n-k]$ | $y[n] = \sum b_k x[n-k] - \sum a_k y[n-k]$ |
| Ổn định | Luôn ổn định | Phụ thuộc cực và lượng tử hóa hệ số |
| Pha | Tuyến tính nếu hệ số đối xứng | Phi tuyến |
| Số phép tính cho cùng độ dốc | Nhiều | Ít |
| Trễ nhóm | $(N-1)/2$ mẫu (FIR đối xứng $N$ tap) | Thay đổi theo tần số |

![Đáp ứng tần số của FIR theo cửa sổ và so sánh ba bộ lọc nhẹ](images/ds-filters.svg)

| Bộ lọc nhẹ cho vi điều khiển | Công thức | Ghi chú |
|---|---|---|
| Trung bình trượt $N$ | $\frac{1}{N}\sum_{k=0}^{N-1} x[n-k]$ | $f_{-3dB} \approx 0{,}443 f_s/N$; triệt tại $mf_s/N$ |
| EMA (Exponential Moving Average) | $y[n] = y[n-1] + \alpha(x[n] - y[n-1])$ | $\alpha = 1 - e^{-2\pi f_c/f_s}$ |
| Trung vị $N$ | Giá trị giữa của $N$ mẫu | Phi tuyến, loại xung nhọn, giữ cạnh |
| Bù (complementary) | $\theta = a(\theta + \omega T_s) + (1-a)\theta_{acc}$ | $a = \tau/(\tau + T_s)$ |

**Biquad thông thấp Butterworth**, với $K = \tan(\pi f_c/f_s)$ và $n = 1/(1 + \sqrt{2}K + K^2)$:

$$
b_0 = b_2 = K^2n, \quad b_1 = 2b_0, \quad a_1 = 2(K^2-1)n, \quad a_2 = (1 - \sqrt{2}K + K^2)n
$$

**Ví dụ số.** $f_c$ = 100 Hz, $f_s$ = 1 kHz: b₀ = b₂ = 0,06746; b₁ = 0,13491; a₁ = −1,14298; a₂ = 0,41280. Kiểm tra độ lợi DC (Direct Current): (b₀ + b₁ + b₂)/(1 + a₁ + a₂) = 1.

```c
/* Direct Form II Transposed: 5 phép nhân, 2 biến trạng thái */
float y = b0 * x + z1;
z1 = b1 * x - a1 * y + z2;
z2 = b2 * x - a2 * y;
```

## 7. Fixed-point

| Định dạng | Dải | Độ phân giải |
|---|---|---|
| Q15 (Q-format fixed-point with 15 fractional bits) (int16) | $[-1, 1)$ | $2^{-15} \approx 3{,}05 \cdot 10^{-5}$ |
| Q2.13 (int16) | $[-4, 4)$ | $2^{-13}$ |
| Q31 (int32) | $[-1, 1)$ | $2^{-31}$ |

Tích hai số Q15 là Q30: dịch phải 15 (có làm tròn) để về Q15. Cộng dồn trong 64 bit để tránh tràn. Hệ số a₁ ở ví dụ trên vượt 1 nên không biểu diễn được bằng Q15.

## 8. Mở rộng cho ảnh

Tích chập 2D: $g[i,j] = \sum_{u,v} h[u,v] f[i-u, j-v]$. Kernel tách được ($h = h_y h_x^T$, ví dụ Gauss) giảm chi phí mỗi pixel từ $k^2$ xuống $2k$ phép nhân. Làm mờ trước khi giảm kích thước ảnh, vì cùng lý do chống chồng phổ.

## 9. Lỗi hay gặp

- **Lọc sau ADC (Analog-to-Digital Converter) để chữa aliasing.** Không có tác dụng; phải lọc tương tự hoặc tăng $f_s$.
- **Sai dấu hệ số $a$.** SciPy (Scientific Python) dùng $-a_1y$; CMSIS-DSP (Cortex Microcontroller Software Interface Standard – Digital Signal Processing) lưu hệ số với dấu ngược lại, nên phải đổi dấu $a_1, a_2$.
- **Dùng `filtfilt` khi phân tích rồi kỳ vọng kết quả đó trên thiết bị.** `filtfilt` không nhân quả, không chạy thời gian thực được.
- **Nhân hai FFT mà không chèn 0.** Kết quả là tích chập vòng; cần độ dài FFT ít nhất $N_x + N_h - 1$.
- **Dùng IIR bậc cao dạng một đa thức.** Tách thành chuỗi biquad (`output='sos'`) để ổn định số.

## Nguồn

1. A. V. Oppenheim, *MIT RES.6-008 Digital Signal Processing*, MIT OpenCourseWare: <https://ocw.mit.edu/courses/res-6-008-digital-signal-processing-spring-2011/>. Mục 1–6.
2. A. V. Oppenheim, R. W. Schafer, *Discrete-Time Signal Processing*, 3rd ed., Pearson, 2010, chương 7. Bảng cửa sổ.
3. S. W. Smith, *The Scientist and Engineer's Guide to Digital Signal Processing*: <https://www.dspguide.com/>. Trung bình trượt, FIR, IIR.
4. J. O. Smith, *Introduction to Digital Filters*, CCRMA, Stanford University: <https://ccrma.stanford.edu/~jos/filters/>. Cực, zero, biquad.
5. Arm, *CMSIS-DSP*, Biquad Cascade IIR Filters: <https://arm-software.github.io/CMSIS-DSP/latest/group__BiquadCascadeDF1.html>. Quy ước dấu hệ số.
6. SciPy, *Signal processing*: <https://docs.scipy.org/doc/scipy/tutorial/signal.html>.
