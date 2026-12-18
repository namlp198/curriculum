# 02. Giải tích

> **Dùng nhiều ở:** Computer Vision ([1.2](https://github.com/namlp198/computer-vision-master-curriculum/blob/main/01-math/lessons/1.2-calculus-optimization-va-robust-estimation.md)), SLAM & Nav2 (M00, M01), AI Engineering ([1.2](https://github.com/namlp198/ai-engineering-master-curriculum/blob/main/01-ml-fundamentals/lessons/1.2-mang-no-ron.md)), Embedded (Module 01, 12A).

## 1. Giới hạn, đạo hàm và tích phân

| Giới hạn hay dùng | Giá trị |
|---|---|
| $\lim_{x\to 0} \dfrac{\sin x}{x}$ | 1 |
| $\lim_{x\to 0} \dfrac{1 - \cos x}{x^2}$ | 1/2 |
| $\lim_{n\to\infty} (1 + \frac{a}{n})^n$ | $e^a$ |
| $\lim_{x\to\infty} \dfrac{x^k}{e^x}$, $\lim_{x\to\infty}\dfrac{\ln x}{x^\epsilon}$ với $\epsilon > 0$ | 0: mũ thắng đa thức, đa thức thắng log |

**L'Hôpital:** dạng 0/0 hoặc ∞/∞ thì $\lim f/g = \lim f'/g'$ nếu giới hạn vế phải tồn tại. Trong code, dạng 0/0 ở gần 0 (như $\sin\theta/\theta$ trong công thức Rodrigues) phải thay bằng khai triển Taylor. **Khả vi thì liên tục**, chiều ngược lại sai: $\lvert x\rvert$ và ReLU (Rectified Linear Unit) liên tục nhưng không khả vi tại 0.

$$
f'(x) = \lim_{h \to 0} \frac{f(x+h) - f(x)}{h}, \qquad \int_a^b f'(x) dx = f(b) - f(a)
$$

![Đạo hàm là độ dốc tiếp tuyến, tích phân là diện tích](images/ca-derivative-integral.svg)

*Trái: cát tuyến tiến tới tiếp tuyến khi Δx → 0. Phải: tổng Riemann tiến tới tích phân khi bề rộng → 0.*

| $f(x)$ | $f'(x)$ | Nguyên hàm (bỏ hằng số) |
|---|---|---|
| $x^n$ | $n x^{n-1}$ | $\dfrac{x^{n+1}}{n+1}$ với $n \neq -1$ |
| $e^{ax}$ | $a e^{ax}$ | $\dfrac{e^{ax}}{a}$ |
| $\ln x$ | $\dfrac{1}{x}$ | $x \ln x - x$ |
| $\sin x$ | $\cos x$ | $-\cos x$ |
| $\cos x$ | $-\sin x$ | $\sin x$ |
| $\tan x$ | $\dfrac{1}{\cos^2 x}$ | $-\ln \lvert\cos x\rvert$ |
| $\arctan x$ | $\dfrac{1}{1+x^2}$ | $x \arctan x - \frac{1}{2}\ln(1+x^2)$ |
| $\sigma(x) = \dfrac{1}{1+e^{-x}}$ | $\sigma(1-\sigma)$ | $\ln(1+e^x)$ |
| $\tanh x$ | $1 - \tanh^2 x$ | $\ln\cosh x$ |
| $a^x$ | $a^x\ln a$ | $\dfrac{a^x}{\ln a}$ |
| $\max(0, x)$ (ReLU) | 0 khi $x < 0$, 1 khi $x > 0$ | $\frac{1}{2}\max(0, x)^2$ |

| Quy tắc | Công thức |
|---|---|
| Tích | $(fg)' = f'g + fg'$ |
| Thương | $(f/g)' = (f'g - fg')/g^2$ |
| Chuỗi | $(f(g(x)))' = f'(g(x)) g'(x)$ |
| Hàm ngược | $(f^{-1})'(y) = 1/f'(x)$ với $y = f(x)$ |
| Hàm ẩn $F(x, y) = 0$ | $dy/dx = -F_x/F_y$ |
| Đạo hàm log | $f' = f \cdot (\ln f)'$, tiện cho tích nhiều thừa số |
| Tích phân từng phần | $\int u dv = uv - \int v du$ |
| Đổi biến | $\int f(g(x)) g'(x) dx = \int f(u) du$ |
| Leibniz (cận thay đổi) | $\dfrac{d}{dt}\int_0^{t} f(s) ds = f(t)$ |

**Đọc đồ thị từ đạo hàm:**

| Dấu hiệu | Ý nghĩa |
|---|---|
| $f' > 0$, $f' < 0$ | Đồng biến, nghịch biến |
| $f' = 0$ và $f'' > 0$ | Cực tiểu địa phương |
| $f' = 0$ và $f'' < 0$ | Cực đại địa phương |
| $f''$ đổi dấu | Điểm uốn |
| $f'' \ge 0$ khắp nơi | Hàm lồi: cực tiểu địa phương là toàn cục |

**Giá trị trung bình:** tồn tại $c$ trong khoảng để $f(b) - f(a) = f'(c)(b - a)$. Hệ quả: nếu $\lvert f'\rvert \le L$ thì $f$ là $L$-Lipschitz; khi $L < 1$, phép lặp $x \leftarrow f(x)$ hội tụ về điểm bất động.

**Tích phân suy rộng đáng nhớ:**

| Tích phân | Giá trị |
|---|---|
| $\int_{-\infty}^{\infty} e^{-x^2/(2\sigma^2)} dx$ | $\sigma\sqrt{2\pi}$: hệ số chuẩn hóa của phân phối chuẩn |
| $\int_0^\infty e^{-at} dt$ | $1/a$ với $a > 0$ |
| $\int_0^\infty t^{n} e^{-t} dt$ | $n!$ |
| $\int_1^\infty x^{-p} dx$ | $1/(p-1)$ khi $p > 1$, phân kỳ khi $p \le 1$ |

**Số phức và công thức Euler.** $e^{i\theta} = \cos\theta + i\sin\theta$, nên $\cos\theta = \frac{1}{2}(e^{i\theta} + e^{-i\theta})$. Nhân với $e^{i\theta}$ là quay góc $\theta$. Đạo hàm của $e^{i\omega t}$ chỉ là nhân với $i\omega$; vì vậy phương trình vi phân tuyến tính trở thành đại số trong miền tần số (bản 05, 06, 07).

## 2. Chuỗi Taylor

$$
f(x + h) = f(x) + f'(x) h + \frac{1}{2} f''(x) h^2 + O(h^3)
$$

![Xấp xỉ Taylor của sin x](images/ca-taylor.svg)

*Xấp xỉ chỉ tốt gần điểm khai triển; thêm bậc sẽ mở rộng vùng dùng được.*

| Hàm | Khai triển quanh 0 | Miền hội tụ |
|---|---|---|
| $e^x$ | $1 + x + \frac{x^2}{2} + \frac{x^3}{6} + \dots$ | mọi $x$ |
| $\sin x$ | $x - \frac{x^3}{6} + \frac{x^5}{120} - \dots$ | mọi $x$ |
| $\cos x$ | $1 - \frac{x^2}{2} + \frac{x^4}{24} - \dots$ | mọi $x$ |
| $\ln(1+x)$ | $x - \frac{x^2}{2} + \frac{x^3}{3} - \dots$ | $-1 < x \le 1$ |
| $\dfrac{1}{1-x}$ | $1 + x + x^2 + \dots$ | $\lvert x\rvert < 1$ |

**Sai số.** Khi dừng ở bậc $n$, phần dư là $R_n = \dfrac{f^{(n+1)}(c)}{(n+1)!}h^{n+1}$ với $c$ nằm giữa $x$ và $x + h$. **Ví dụ:** $\sqrt{1{,}1} \approx 1 + 0{,}05 - 0{,}00125 = 1{,}04875$; giá trị đúng 1,048809, sai dưới 0,0001.

| Xấp xỉ khi $x$ nhỏ | Dùng ở |
|---|---|
| $(1 + x)^a \approx 1 + ax$ | Sai số tương đối, mở rộng căn |
| $1 - (1-p)^n \approx np$ | Xác suất lỗi hiếm (khi $np \ll 1$) |
| $\sqrt{a^2 + x^2} \approx a + \dfrac{x^2}{2a}$ | Sai lệch quang trình, khoảng cách |
| $R(\theta) \approx I + [\theta]_\times$ | Tuyến tính hóa phép quay (bản 08) |

Góc nhỏ: $\sin\theta \approx \theta$ có sai số tương đối khoảng 0,5% ở 10° và khoảng 4,7% ở 30°.

**Hội tụ của chuỗi.** $\sum ar^n = a/(1-r)$ khi $\lvert r\rvert < 1$; $\sum 1/n$ phân kỳ; $\sum 1/n^p$ hội tụ khi $p > 1$. Tiêu chuẩn tỉ số: $\lim\lvert a_{n+1}/a_n\rvert < 1$ thì hội tụ.

## 3. Nhiều biến: gradient, Jacobian, Hessian

| Đối tượng | Định nghĩa | Kích thước |
|---|---|---|
| Gradient của $f: \mathbb{R}^n \to \mathbb{R}$ | $\nabla f = [\partial f/\partial x_i]$ | $n \times 1$ |
| Jacobian của $f: \mathbb{R}^n \to \mathbb{R}^m$ | $J_{ij} = \partial f_i/\partial x_j$ | $m \times n$ |
| Hessian của $f: \mathbb{R}^n \to \mathbb{R}$ | $H_{ij} = \partial^2 f/\partial x_i \partial x_j$ | $n \times n$, đối xứng nếu đạo hàm bậc hai liên tục |
| Đạo hàm theo hướng đơn vị $u$ | $D_u f = \nabla f^T u$ | vô hướng |

$$
f(x + \delta) \approx f(x) + \nabla f^T \delta + \frac{1}{2}\delta^T H \delta
$$

![Gradient vuông góc với đường mức](images/ca-gradient.svg)

*Gradient vuông góc với đường mức và dài hơn ở nơi hàm dốc hơn.*

**Quy tắc chuỗi nhiều biến.** Với $y = f(g(x))$: $J_{y}(x) = J_f(g(x)) J_g(x)$. Đây là nền của lan truyền ngược và của Jacobian trong EKF (Extended Kalman Filter). Nếu một biến ảnh hưởng qua nhiều đường, **cộng** đạo hàm của từng đường.

**Ví dụ Jacobian (robot hai bánh).** Trạng thái $(x, y, \theta)$, đi quãng $d$ rồi quay $\Delta\theta$: $f = (x + d\cos\theta; y + d\sin\theta; \theta + \Delta\theta)$. Khi đó

$$
\frac{\partial f}{\partial(x, y, \theta)} = \begin{bmatrix} 1 & 0 & -d\sin\theta \\ 0 & 1 & d\cos\theta \\ 0 & 0 & 1 \end{bmatrix}
$$

Với $\theta = 0$, $d = 10$ m, sai 1° (0,01745 rad) về hướng gây sai ngang khoảng 0,17 m: cột cuối cho thấy sai số góc lớn dần theo quãng đường.

| Phép đo | Jacobian theo $(x, y)$, với $r = \sqrt{x^2 + y^2}$ |
|---|---|
| Khoảng cách $r$ | $[x/r, y/r]$ |
| Góc $\mathrm{atan2}(y, x)$ | $[-y/r^2, x/r^2]$ |
| Chiếu camera $u = f x/z$ theo $(x, z)$ | $[f/z, -fx/z^2]$ |

**Phân loại điểm dừng** ($\nabla f = 0$):

| Hessian | Điểm dừng |
|---|---|
| Xác định dương | Cực tiểu địa phương |
| Xác định âm | Cực đại địa phương |
| Có trị riêng trái dấu | Điểm yên ngựa |
| Có trị riêng bằng 0, các trị còn lại cùng dấu | Chưa kết luận được |

**Ví dụ số.** $f = x^3 - 3x + y^2$: $\nabla f = (3x^2 - 3; 2y) = 0$ tại $(\pm 1; 0)$; $H = \mathrm{diag}(6x, 2)$. Tại (1; 0) là cực tiểu, tại (−1; 0) là điểm yên ngựa.

**Cực trị có ràng buộc (Lagrange).** Tối ưu $f(x)$ với $g(x) = 0$: tại nghiệm, hai gradient song song.

$$
\mathcal{L}(x, \lambda) = f(x) + \lambda g(x), \qquad \nabla f + \lambda\nabla g = 0, \qquad g(x) = 0
$$

![Nhân tử Lagrange: đường mức tiếp xúc với ràng buộc](images/ca-lagrange.svg)

**Ví dụ số (ứng với hình).** Cực tiểu $x^2 + y^2$ với $x + 2y = 5$: $2x + \lambda = 0$, $2y + 2\lambda = 0$ nên $y = 2x$, suy ra (1; 2) và giá trị 5. Với ràng buộc $g \le 0$, dùng điều kiện KKT (Karush–Kuhn–Tucker conditions): thêm $\lambda \ge 0$ và $\lambda g = 0$ (bản 04). Cực đại $x^TAx$ với $\lVert x\rVert = 1$ dẫn thẳng tới $Ax = \lambda x$, tức bài toán trị riêng.

## 4. Đạo hàm ma trận hay dùng

Gradient viết dạng cột (cùng kích thước với $x$).

| Hàm vô hướng | Gradient theo $x$ |
|---|---|
| $a^T x$ | $a$ |
| $x^T A x$ | $(A + A^T) x$, bằng $2Ax$ khi $A$ đối xứng |
| $\lVert Ax - b\rVert^2$ | $2A^T(Ax - b)$ |
| $\frac{1}{2} r(x)^T W r(x)$, $W$ đối xứng | $J^T W r$ với $J = \partial r/\partial x$ |
| $\lVert x\rVert$ | $x/\lVert x\rVert$ với $x \neq 0$ |

| Hàm của ma trận $X$ | Gradient theo $X$ |
|---|---|
| $\mathrm{tr}(A^T X)$ | $A$ |
| $\ln\det X$ | $X^{-T}$ |
| $a^TXb$ | $ab^T$ |
| $\lVert X\rVert_F^2$ | $2X$ |
| $\lVert XA - B\rVert_F^2$ | $2(XA - B)A^T$ |

Nghịch đảo phụ thuộc tham số $t$: $\dfrac{dX^{-1}}{dt} = -X^{-1}\dfrac{dX}{dt}X^{-1}$.

| Thành phần mạng nơ-ron | Đạo hàm |
|---|---|
| Lớp tuyến tính $y = Wx + b$, biết $g = \partial L/\partial y$ | $\partial L/\partial W = gx^T$, $\partial L/\partial b = g$, $\partial L/\partial x = W^Tg$ |
| Hàm kích hoạt $y = \phi(z)$ theo phần tử | $\partial L/\partial z = g \odot \phi'(z)$ |
| Softmax $p_i = e^{z_i}/\sum_j e^{z_j}$ | $\partial p_i/\partial z_j = p_i(\delta_{ij} - p_j)$ |
| Softmax + cross-entropy, nhãn one-hot $y$ | $\partial L/\partial z = p - y$ |
| Log-sum-exp $\ln\sum_j e^{z_j}$ | $p$ (chính là softmax) |

**Ví dụ số.** Logit (2; 1; 0), lớp đúng là lớp 1: p = (0,665; 0,245; 0,090), L = 0,408, gradient = (−0,335; 0,245; 0,090). Tổng gradient luôn bằng 0.

## 5. Vi phân tự động và lan truyền ngược

| Cách tính đạo hàm | Chi phí cho $f: \mathbb{R}^n \to \mathbb{R}^m$ | Dùng khi |
|---|---|---|
| Sai phân số | $n + 1$ lần tính $f$ trở lên, có sai số | Kiểm tra |
| Chế độ tiến (dual number) | Tỉ lệ với $n$ lần tính $f$ | Ít đầu vào: Jacobian nhỏ, Ceres |
| Chế độ ngược (backprop) | Tỉ lệ với $m$ lần tính $f$, tốn bộ nhớ | Một mất mát, hàng triệu tham số |

**Dual number:** tính với $a + b\epsilon$, $\epsilon^2 = 0$, thì $f(x + \epsilon) = f(x) + f'(x)\epsilon$. Ví dụ $(3 + \epsilon)^2 = 9 + 6\epsilon$.

![Lan truyền ngược trên đồ thị tính toán](images/ca-backprop.svg)

*Đi tiến để tính giá trị (xanh), đi ngược để nhân dần đạo hàm (cam).*

**Ví dụ số (ứng với hình).** $L = \frac{1}{2}(\sigma(wx + b) - t)^2$ với w = 0,5; x = 2; b = −0,5; t = 1. Tiến: z = 0,5; y = 0,622; L = 0,0713. Ngược: ∂L/∂y = −0,378; ∂L/∂z = −0,378 · 0,235 = −0,0887; ∂L/∂w = −0,0887 · 2 = −0,177. Một bước gradient descent với η = 1 đưa L xuống 0,0392.

## 6. Phương trình vi phân

| Loại | Cách giải |
|---|---|
| Tách biến $\dot{x} = g(t)h(x)$ | $\int dx/h(x) = \int g(t)dt$ |
| Tuyến tính bậc 1 $\dot{x} + a(t)x = q(t)$ | Nhân thừa số tích phân $e^{\int a dt}$ |
| Tuyến tính hệ số hằng | Nghiệm của đa thức đặc trưng; hoặc biến đổi Laplace (bản 05) |
| Phi tuyến | Tuyến tính hóa quanh điểm cân bằng, hoặc giải số |

| Dạng | Nghiệm |
|---|---|
| $\dot{x} = a x$ | $x(t) = x_0 e^{at}$ |
| $\tau\dot{x} + x = K u$ (bước $u$ hằng, $x_0 = 0$) | $x(t) = K u (1 - e^{-t/\tau})$ |
| $\dot{x} = A x + B u$ | $x(t) = e^{At}x_0 + \int_0^t e^{A(t-s)}B u(s) ds$ |
| $\ddot{x} + 2\zeta\omega_n\dot{x} + \omega_n^2 x = 0$ | Dao động tắt dần khi $0 < \zeta < 1$ |

**Hệ bậc 2** có nghiệm đặc trưng $s = -\zeta\omega_n \pm \omega_n\sqrt{\zeta^2 - 1}$: $\zeta > 1$ tắt dần không dao động, $\zeta = 1$ tới hạn, $0 < \zeta < 1$ dao động tắt dần. Phương trình bậc cao đưa về hệ bậc 1 bằng cách đặt $x_1 = x$, $x_2 = \dot{x}$.

**Tuyến tính hóa.** Quanh điểm cân bằng $f(x^*) = 0$: $\delta\dot{x} \approx J\delta x$. Con lắc $\ddot{\theta} = -\frac{g}{l}\sin\theta$ trở thành $\ddot{\theta} = -\frac{g}{l}\theta$ quanh vị trí treo (ổn định, dao động) và $+\frac{g}{l}\delta\theta$ quanh vị trí dựng đứng (mất ổn định).

**Rời rạc hóa** với chu kỳ $T$ và $u$ giữ nguyên trong chu kỳ: $A_d = e^{AT}$, $B_d = \int_0^T e^{As}ds B$. Với vị trí–vận tốc–gia tốc: $A_d = [1, T; 0, 1]$, $B_d = [T^2/2; T]$.

| Phương pháp số | Công thức một bước | Sai số toàn cục |
|---|---|---|
| Euler tiến | $x_{k+1} = x_k + h f(t_k, x_k)$ | $O(h)$ |
| Điểm giữa RK2 (2nd-order Runge–Kutta) | $x_{k+1} = x_k + h f(t_k + \frac{h}{2}, x_k + \frac{h}{2}k_1)$ | $O(h^2)$ |
| RK4 | $x_{k+1} = x_k + \frac{h}{6}(k_1 + 2k_2 + 2k_3 + k_4)$ | $O(h^4)$ |

Trong RK4: $k_1 = f(t_k, x_k)$; $k_2 = f(t_k + \frac{h}{2}, x_k + \frac{h}{2}k_1)$; $k_3 = f(t_k + \frac{h}{2}, x_k + \frac{h}{2}k_2)$; $k_4 = f(t_k + h, x_k + h k_3)$.

**Ví dụ số.** $\dot{x} = -x$, $x_0 = 1$, $h = 0{,}1$, tính $x(1)$. Giá trị đúng 0,367879; Euler cho 0,348678 (sai 5,2%); RK4 cho 0,367880 (sai dưới 0,0001%).

![Euler tiến, Euler lùi và RK4](images/ca-ode.svg)

**Ổn định và hệ cứng.** Với $\dot{x} = -\lambda x$, Euler tiến nhân mỗi bước với $1 - h\lambda$, nên cần $h < 2/\lambda$. Ví dụ λ = 50, h = 0,05: hệ số −1,5 và nghiệm nổ dần 1; −1,5; 2,25; −3,375. Euler lùi $x_{k+1} = x_k/(1 + h\lambda)$ ổn định với mọi $h > 0$. Hệ có cả thành phần rất nhanh và rất chậm gọi là hệ cứng (stiff): dùng bộ giải ẩn (BDF (Backward Differentiation Formula), Radau) thay vì RK4. Với chuyển động cơ học dài hạn, Euler nửa ẩn (cập nhật vận tốc trước, rồi dùng vận tốc mới để cập nhật vị trí) giữ năng lượng tốt hơn Euler tiến.

## 7. Đạo hàm số và tích phân số

| Phương pháp | Công thức | Sai số | Bước $h$ gợi ý (`double`) |
|---|---|---|---|
| Sai phân tiến | $\dfrac{f(x+h) - f(x)}{h}$ | $O(h)$ | khoảng $10^{-8}$ lần thang của $x$ |
| Sai phân trung tâm | $\dfrac{f(x+h) - f(x-h)}{2h}$ | $O(h^2)$ | khoảng $10^{-5}$ lần thang của $x$ |
| Hình thang | $h(\frac{f_0}{2} + f_1 + \dots + f_{n-1} + \frac{f_n}{2})$ | $O(h^2)$ | |
| Simpson ($n$ chẵn) | $\frac{h}{3}(f_0 + 4f_1 + 2f_2 + \dots + 4f_{n-1} + f_n)$ | $O(h^4)$ | |

![Sai số đạo hàm số theo bước h](images/ca-fd-error.svg)

*Đạo hàm của sin tại 1. Bên phải: sai số cắt cụt giảm khi h giảm. Bên trái: sai số làm tròn tăng khi h quá nhỏ.*

**Ví dụ số.** $\int_0^\pi \sin x dx = 2$. Với 4 khoảng: hình thang 1,8961, Simpson 2,0046. Với 8 khoảng: 1,9742 và 2,00027. Gấp đôi số khoảng giảm sai số khoảng 4 lần (hình thang) và 16 lần (Simpson).

| Kỹ thuật khác | Ý tưởng |
|---|---|
| Ngoại suy Richardson | $\frac{1}{3}(4D(h/2) - D(h))$ nâng sai phân trung tâm từ $O(h^2)$ lên $O(h^4)$ |
| Bước phức | $\mathrm{Im} f(x + ih)/h$: không bị trừ hai số gần nhau, dùng được $h = 10^{-20}$ |
| Cầu phương Gauss | $n$ điểm tính đúng đa thức tới bậc $2n - 1$ |
| Monte Carlo | Sai số $O(1/\sqrt{N})$, không phụ thuộc số chiều (bản 03) |

Đạo hàm khuếch đại nhiễu: nhiễu biên độ $\epsilon$ trên mẫu cách nhau $h$ gây sai số cỡ $\epsilon/h$. Với dữ liệu cảm biến hãy lọc trước, hoặc khớp đa thức cục bộ (Savitzky–Golay).

Dùng sai phân trung tâm để kiểm tra Jacobian giải tích; sai số tương đối nên dưới $10^{-5}$.

## 8. Tích phân bội và giải tích vector

| Toán tử | Công thức | Ý nghĩa |
|---|---|---|
| Div | $\nabla \cdot F = \partial_x F_x + \partial_y F_y + \partial_z F_z$ | Độ phát tán tại một điểm |
| Curl | $\nabla \times F$ | Độ xoáy; trường gradient luôn có curl bằng 0 |
| Laplace | $\nabla^2 f = \partial_x^2 f + \partial_y^2 f + \partial_z^2 f$ | Phát hiện cạnh trong ảnh, khuếch tán |

**Đổi biến trong tích phân bội:** $\int f(x)dx = \int f(g(u)) \lvert\det J_g(u)\rvert du$.

| Tọa độ | Phần tử thể tích |
|---|---|
| Cực | $dx dy = r dr d\theta$ |
| Trụ | $r dr d\theta dz$ |
| Cầu ($\phi$ tính từ trục $z$) | $\rho^2\sin\phi d\rho d\phi d\theta$ |
| Tuyến tính $x = Au$ | $\lvert\det A\rvert du$ |

**Ví dụ số.** Diện tích hình tròn: $\int_0^{2\pi}\int_0^R r dr d\theta = \pi R^2$. Cũng bằng tọa độ cực, $\left(\int e^{-x^2/2}dx\right)^2 = 2\pi\int_0^\infty re^{-r^2/2}dr = 2\pi$, từ đó có hệ số của phân phối chuẩn.

| Định lý | Nội dung |
|---|---|
| Trường thế | $\int_C \nabla f \cdot dr = f(cuối) - f(đầu)$, không phụ thuộc đường đi |
| Green | $\oint_C (P dx + Q dy) = \iint (\partial_x Q - \partial_y P) dA$ |
| Phân kỳ (Gauss) | Thông lượng qua mặt kín = tích phân của div bên trong |
| Stokes | Lưu số quanh biên = thông lượng của curl qua mặt |

Green cho công thức diện tích đa giác từ các đỉnh: $\frac{1}{2}\lvert\sum_i (x_iy_{i+1} - x_{i+1}y_i)\rvert$, dùng để tính diện tích contour.

## 9. Lỗi hay gặp

- **Chọn $h$ quá nhỏ.** Sai số làm tròn lớn lên khi $h$ giảm; nhỏ hơn không phải lúc nào cũng tốt hơn.
- **Nhầm layout Jacobian.** Có tài liệu viết $m \times n$, có tài liệu viết chuyển vị. Kiểm tra bằng kích thước.
- **Dùng độ thay vì radian.** Mọi công thức đạo hàm lượng giác ở trên cần radian.
- **Trừ hai góc mà không chuẩn hóa.** Đưa hiệu về $(-\pi, \pi]$ bằng `atan2(sin(d), cos(d))`.
- **Quên cộng đạo hàm từ mọi nhánh.** Biến dùng hai lần trong đồ thị thì gradient là tổng hai đường; PyTorch cũng cộng dồn gradient giữa các lần `backward()`, nên phải `zero_grad()`.
- **Tính softmax hoặc log trực tiếp.** $e^{1000}$ tràn số; trừ $\max z$ trước, dùng `log_softmax` hoặc `logsumexp`.
- **Chia cho 0 trong đạo hàm của chuẩn.** $x/\lVert x\rVert$ không xác định tại 0; thêm $\epsilon$ hoặc tối ưu bình phương của chuẩn.
- **Quên $\lvert\det J\rvert$ khi đổi biến**, kể cả khi đổi biến mật độ xác suất (bản 03).
- **Dùng Euler tiến với bước lớn.** Với $\dot{x} = -x/\tau$, Euler tiến mất ổn định khi $h > 2\tau$.

## Nguồn

1. G. Strang, E. Herman và cộng sự, *Calculus Volume 1–3*, OpenStax: <https://openstax.org/details/books/calculus-volume-1>. Mục 1, 2, 6, 8.
2. D. Auroux, *MIT 18.02SC Multivariable Calculus*, MIT OpenCourseWare: <https://ocw.mit.edu/courses/18-02sc-multivariable-calculus-fall-2010/>. Mục 3, 8.
3. NIST, *Digital Library of Mathematical Functions*, chương 4: <https://dlmf.nist.gov/4>. Đạo hàm, chuỗi của hàm sơ cấp.
4. M. P. Deisenroth, A. A. Faisal, C. S. Ong, *Mathematics for Machine Learning*, chương 5: <https://mml-book.github.io/>. Mục 3, 4, 5.
5. W. H. Press và cộng sự, *Numerical Recipes*, 3rd ed., Cambridge University Press, 2007. Mục 6, 7.
6. A. G. Baydin, B. A. Pearlmutter, A. A. Radul, J. M. Siskind, "Automatic Differentiation in Machine Learning: a Survey", *JMLR* 18, 2018: <https://arxiv.org/abs/1502.05767>. Mục 5.
