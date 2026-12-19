# 07. Điều khiển tự động

> **Dùng nhiều ở:** Embedded Systems ([Module 12A](https://github.com/namlp198/embedded-systems-master-curriculum/blob/main/03-STM32-Low-Level/12A-DSP-and-Control.md), Project 04, 09), SLAM & Nav2 ([3.4](https://github.com/namlp198/slam-nav2-master-curriculum/blob/main/03-nav2/lessons/3.4-dieu-khien-cuc-bo.md)), Computer Vision ([9.4](https://github.com/namlp198/computer-vision-master-curriculum/blob/main/09-robotics-vision/lessons/9.4-visual-servoing.md)).
>
> **Đọc trước:** [05. Laplace và Bode](05-mach-dien-tin-hieu-tuong-tu.md), [06. Biến đổi Z](06-xu-ly-tin-hieu-so.md).

## 1. Vòng phản hồi

![Sơ đồ khối vòng điều khiển phản hồi](images/ct-loop.svg)

Với $L = CGH$ là hàm truyền vòng hở:

| Từ | Tới $y$ | Mong muốn |
|---|---|---|
| Điểm đặt $r$ | $\dfrac{CG}{1 + L}$ | Gần 1 ở tần số thấp |
| Nhiễu tải $d$ | $\dfrac{G}{1 + L}$ | Nhỏ: cần $\lvert L\rvert$ lớn ở tần số thấp |
| Nhiễu đo $n$ | $-\dfrac{L}{1 + L}$ (với $H = 1$) | Nhỏ: cần $\lvert L\rvert$ nhỏ ở tần số cao |

Hàm nhạy $S = 1/(1+L)$ và hàm bù nhạy $T = L/(1+L)$ luôn thỏa $S + T = 1$: không thể vừa khử nhiễu tải vừa khử nhiễu đo ở cùng một tần số.

## 2. Đáp ứng thời gian

**Bậc một**, $G = K/(\tau s + 1)$: đạt 63,2% sau τ; vào dải ±2% sau khoảng 4τ.

**Bậc hai**, $G = \omega_n^2/(s^2 + 2\zeta\omega_n s + \omega_n^2)$:

![Đáp ứng bước theo hệ số tắt dần](images/ct-damping.svg)

| Chỉ tiêu ($0 < \zeta < 1$) | Công thức |
|---|---|
| Độ vọt lố | $M_p = e^{-\pi\zeta/\sqrt{1-\zeta^2}}$ |
| Thời gian đạt đỉnh | $t_p = \dfrac{\pi}{\omega_n\sqrt{1-\zeta^2}}$ |
| Thời gian xác lập ±2% | $t_s \approx \dfrac{4}{\zeta\omega_n}$ |
| Thời gian sườn lên 10–90% (ζ ≈ 0,5) | $t_r \approx \dfrac{1{,}8}{\omega_n}$ |
| ζ từ độ vọt lố | $\zeta = \dfrac{-\ln M_p}{\sqrt{\pi^2 + \ln^2 M_p}}$ |

**Ví dụ số.** Yêu cầu vọt lố ≤ 15% và xác lập ≤ 200 ms: ζ ≥ 0,517; $\zeta\omega_n$ ≥ 20, nên $\omega_n$ ≥ 38,7 rad/s.

## 3. Sai số tĩnh (phản hồi đơn vị)

| Số khâu tích phân trong $L$ | Bước đơn vị | Dốc đơn vị | Parabol $t^2/2$ |
|---|---|---|---|
| 0 | $\dfrac{1}{1+K_p}$ | ∞ | ∞ |
| 1 | 0 | $\dfrac{1}{K_v}$ | ∞ |
| 2 | 0 | 0 | $\dfrac{1}{K_a}$ |

Với $K_p = \lim_{s\to0} L$, $K_v = \lim_{s\to0} sL$, $K_a = \lim_{s\to0} s^2L$. Chỉ có ý nghĩa khi vòng kín ổn định.

## 4. Ổn định

| Tiêu chí | Nội dung |
|---|---|
| Cực vòng kín | Liên tục: mọi cực có phần thực âm. Rời rạc: mọi cực có $\lvert z\rvert < 1$ |
| Routh, bậc 2 | $s^2 + as + b$: ổn định khi $a > 0$, $b > 0$ |
| Routh, bậc 3 | $s^3 + as^2 + bs + c$: ổn định khi $a, b, c > 0$ và $ab > c$ |
| Nyquist | $Z = N + P$, với $N$ là số vòng thuận chiều kim đồng hồ quanh $-1$ |

![Biên độ dự trữ và pha dự trữ](images/ct-margins.svg)

- **Pha dự trữ** PM (Phase Margin): $180° + \angle L$ tại tần số có $\lvert L\rvert = 1$. Thường nhắm 45–60°.
- **Biên độ dự trữ** GM (Gain Margin): $-20\log_{10}\lvert L\rvert$ tại tần số có pha −180°. Thường nhắm ≥ 6 dB.
- Hệ bậc hai: $\zeta \approx \mathrm{PM}/100$ khi PM < 60° (PM tính bằng độ).
- Trễ $T_d$ làm mất $\omega_{gc}T_d \cdot 180/\pi$ độ pha dự trữ. Lấy mẫu và giữ ZOH (Zero-Order Hold) tương đương trễ $T_s/2$.

## 5. PID

$$
u(t) = K_p e + K_i\int_0^t e ds + K_d\frac{de}{dt} = K_p\left(e + \frac{1}{T_i}\int_0^t e ds + T_d\frac{de}{dt}\right)
$$

![So sánh đáp ứng P, PI, PID khi đổi điểm đặt và có nhiễu tải](images/ct-pid.svg)

| Tăng | Thời gian lên | Vọt lố | Thời gian xác lập | Sai số tĩnh |
|---|---|---|---|---|
| $K_p$ | Giảm | Tăng | Ít đổi | Giảm |
| $K_i$ | Giảm | Tăng | Tăng | Về 0 |
| $K_d$ | Ít đổi | Giảm | Giảm | Không đổi |

Bảng là xu hướng thường gặp, không đúng cho mọi đối tượng.

| Cách chỉnh | Công thức |
|---|---|
| Ziegler–Nichols vòng kín PID (Proportional–Integral–Derivative) | $K_p = 0{,}6K_u$, $T_i = T_u/2$, $T_d = T_u/8$ |
| SIMC (Simple Internal Model Control) cho $\dfrac{Ke^{-\theta s}}{\tau s+1}$ PI (Proportional–Integral) | $K_p = \dfrac{\tau}{K(\tau_c + \theta)}$, $T_i = \min(\tau, 4(\tau_c + \theta))$ |

Ziegler–Nichols thường cho vọt lố lớn, chỉ dùng làm điểm bắt đầu. Với SIMC, chọn $\tau_c = \theta$ để cân bằng nhanh và bền vững.

```c
float pid(float r, float y) {
    float e  = r - y;
    d += alpha * (-(y - y_prev) / Ts - d);       /* D trên đo lường, có lọc */
    y_prev = y;
    float u0 = Kp * e + i_term + Kd * d;
    float u  = clamp(u0, u_min, u_max);
    i_term  += Ts * (Ki * e + (u - u0) / Tt);    /* chống bão hòa tích phân */
    return u;
}
```

**Điều khiển tầng (cascade):** vòng trong phải nhanh hơn vòng ngoài khoảng 5–10 lần về băng thông. Thứ tự chỉnh: dòng, tốc độ, rồi vị trí.

## 6. Không gian trạng thái

$$
\dot{x} = Ax + Bu, \qquad y = Cx + Du, \qquad G(s) = C(sI - A)^{-1}B + D
$$

| Khái niệm | Điều kiện / công thức |
|---|---|
| Điều khiển được | $\mathrm{rank}[B, AB, \dots, A^{n-1}B] = n$ |
| Quan sát được | $\mathrm{rank}[C; CA; \dots; CA^{n-1}] = n$ |
| Phản hồi trạng thái | $u = -Kx$: cực là trị riêng của $A - BK$ |
| Bộ quan sát | $\dot{\hat{x}} = A\hat{x} + Bu + L(y - C\hat{x})$: cực của $A - LC$ |
| LQR (Linear–Quadratic Regulator) | Cực tiểu $\int (x^TQx + u^TRu)dt$, $K = R^{-1}B^TP$ |
| Phương trình Riccati | $A^TP + PA - PBR^{-1}B^TP + Q = 0$ |
| Rời rạc hóa ZOH | $A_d = e^{AT_s}$, $B_d = \int_0^{T_s} e^{As}ds B$ |

**MPC** (Model Predictive Control) giải lại một bài toán tối ưu hữu hạn bước ở mỗi chu kỳ và chỉ áp dụng lệnh đầu tiên. Chọn MPC khi có ràng buộc rõ (giới hạn tốc độ, vật cản); chọn LQR khi không có ràng buộc và cần nhẹ.

## 7. Lỗi hay gặp

- **Không chống bão hòa tích phân.** Cơ cấu chấp hành bão hòa mà khâu I vẫn cộng dồn, gây vọt lố kéo dài.
- **Lấy đạo hàm của sai số.** Đổi điểm đặt tạo xung lớn; hãy lấy đạo hàm của phép đo.
- **Chu kỳ điều khiển không đều.** $K_i$ và $K_d$ hiệu dụng thay đổi theo jitter; dùng timer phần cứng.
- **Thêm bộ lọc nặng vào phép đo.** Trễ pha ăn vào pha dự trữ.
- **Chọn $f_s$ sát băng thông.** Nên lấy khoảng 10–30 lần băng thông vòng kín.

## Nguồn

1. K. J. Åström, R. M. Murray, *Feedback Systems: An Introduction for Scientists and Engineers*, 2nd ed., Princeton University Press, 2021: <https://fbswiki.org/>. Mục 1–6.
2. G. F. Franklin, J. D. Powell, A. Emami-Naeini, *Feedback Control of Dynamic Systems*, 8th ed., Pearson, 2019. Công thức đáp ứng thời gian, biên dự trữ.
3. University of Michigan, *Control Tutorials for MATLAB and Simulink*: <https://ctms.engin.umich.edu/CTMS/index.php?example=Introduction&section=ControlPID>. Bảng ảnh hưởng của $K_p$, $K_i$, $K_d$.
4. S. Skogestad, "Simple analytic rules for model reduction and PID controller tuning", *Journal of Process Control*, 2003: <https://doi.org/10.1016/S0959-1524%2802%2900062-8>. Quy tắc SIMC.
5. R. Tedrake, *Underactuated Robotics*, MIT, chương LQR: <https://underactuated.mit.edu/lqr.html>.
