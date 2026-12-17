# 02. Giải tích

> **Dùng nhiều ở:** Computer Vision ([1.2](https://github.com/namlp198/computer-vision-master-curriculum/blob/main/01-math/lessons/1.2-calculus-optimization-va-robust-estimation.md)), SLAM & Nav2 (M00, M01), AI Engineering ([1.2](https://github.com/namlp198/ai-engineering-master-curriculum/blob/main/01-ml-fundamentals/lessons/1.2-mang-no-ron.md)), Embedded (Module 01, 12A).

## 1. Đạo hàm và tích phân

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

| Quy tắc | Công thức |
|---|---|
| Tích | $(fg)' = f'g + fg'$ |
| Thương | $(f/g)' = (f'g - fg')/g^2$ |
| Chuỗi | $(f(g(x)))' = f'(g(x)) g'(x)$ |
| Tích phân từng phần | $\int u dv = uv - \int v du$ |
| Đổi biến | $\int f(g(x)) g'(x) dx = \int f(u) du$ |
| Leibniz (cận thay đổi) | $\dfrac{d}{dt}\int_0^{t} f(s) ds = f(t)$ |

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

Góc nhỏ: $\sin\theta \approx \theta$ có sai số tương đối khoảng 0,5% ở 10° và khoảng 4,7% ở 30°.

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

**Quy tắc chuỗi nhiều biến.** Với $y = f(g(x))$: $J_{y}(x) = J_f(g(x)) J_g(x)$. Đây là nền của lan truyền ngược và của Jacobian trong EKF.

**Phân loại điểm dừng** ($\nabla f = 0$):

| Hessian | Điểm dừng |
|---|---|
| Xác định dương | Cực tiểu địa phương |
| Xác định âm | Cực đại địa phương |
| Có trị riêng trái dấu | Điểm yên ngựa |
| Có trị riêng bằng 0, các trị còn lại cùng dấu | Chưa kết luận được |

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

## 5. Phương trình vi phân

| Dạng | Nghiệm |
|---|---|
| $\dot{x} = a x$ | $x(t) = x_0 e^{at}$ |
| $\tau\dot{x} + x = K u$ (bước $u$ hằng, $x_0 = 0$) | $x(t) = K u (1 - e^{-t/\tau})$ |
| $\dot{x} = A x + B u$ | $x(t) = e^{At}x_0 + \int_0^t e^{A(t-s)}B u(s) ds$ |
| $\ddot{x} + 2\zeta\omega_n\dot{x} + \omega_n^2 x = 0$ | Dao động tắt dần khi $0 < \zeta < 1$ |

| Phương pháp số | Công thức một bước | Sai số toàn cục |
|---|---|---|
| Euler tiến | $x_{k+1} = x_k + h f(t_k, x_k)$ | $O(h)$ |
| Điểm giữa (RK2) | $x_{k+1} = x_k + h f(t_k + \frac{h}{2}, x_k + \frac{h}{2}k_1)$ | $O(h^2)$ |
| RK4 | $x_{k+1} = x_k + \frac{h}{6}(k_1 + 2k_2 + 2k_3 + k_4)$ | $O(h^4)$ |

Trong RK4: $k_1 = f(t_k, x_k)$; $k_2 = f(t_k + \frac{h}{2}, x_k + \frac{h}{2}k_1)$; $k_3 = f(t_k + \frac{h}{2}, x_k + \frac{h}{2}k_2)$; $k_4 = f(t_k + h, x_k + h k_3)$.

**Ví dụ số.** $\dot{x} = -x$, $x_0 = 1$, $h = 0{,}1$, tính $x(1)$. Giá trị đúng 0,367879; Euler cho 0,348678 (sai 5,2%); RK4 cho 0,367880 (sai dưới 0,0001%).

## 6. Đạo hàm số và tích phân số

| Phương pháp | Công thức | Sai số | Bước $h$ gợi ý (`double`) |
|---|---|---|---|
| Sai phân tiến | $\dfrac{f(x+h) - f(x)}{h}$ | $O(h)$ | khoảng $10^{-8}$ lần thang của $x$ |
| Sai phân trung tâm | $\dfrac{f(x+h) - f(x-h)}{2h}$ | $O(h^2)$ | khoảng $10^{-5}$ lần thang của $x$ |
| Hình thang | $h(\frac{f_0}{2} + f_1 + \dots + f_{n-1} + \frac{f_n}{2})$ | $O(h^2)$ | |
| Simpson ($n$ chẵn) | $\frac{h}{3}(f_0 + 4f_1 + 2f_2 + \dots + 4f_{n-1} + f_n)$ | $O(h^4)$ | |

Dùng sai phân trung tâm để kiểm tra Jacobian giải tích; sai số tương đối nên dưới $10^{-5}$.

## 7. Giải tích vector

| Toán tử | Công thức | Ý nghĩa |
|---|---|---|
| Div | $\nabla \cdot F = \partial_x F_x + \partial_y F_y + \partial_z F_z$ | Độ phát tán tại một điểm |
| Curl | $\nabla \times F$ | Độ xoáy; trường gradient luôn có curl bằng 0 |
| Laplace | $\nabla^2 f = \partial_x^2 f + \partial_y^2 f + \partial_z^2 f$ | Phát hiện cạnh trong ảnh, khuếch tán |
| Đổi biến | $dx dy = r dr d\theta$ | Jacobian của tọa độ cực là $r$ |

## 8. Lỗi hay gặp

- **Chọn $h$ quá nhỏ.** Sai số làm tròn lớn lên khi $h$ giảm; nhỏ hơn không phải lúc nào cũng tốt hơn.
- **Nhầm layout Jacobian.** Có tài liệu viết $m \times n$, có tài liệu viết chuyển vị. Kiểm tra bằng kích thước.
- **Dùng độ thay vì radian.** Mọi công thức đạo hàm lượng giác ở trên cần radian.
- **Trừ hai góc mà không chuẩn hóa.** Đưa hiệu về $(-\pi, \pi]$ bằng `atan2(sin(d), cos(d))`.
- **Dùng Euler tiến với bước lớn.** Với $\dot{x} = -x/\tau$, Euler tiến mất ổn định khi $h > 2\tau$.

## Nguồn

1. G. Strang, E. Herman và cộng sự, *Calculus Volume 1–3*, OpenStax: <https://openstax.org/details/books/calculus-volume-1>. Mục 1, 2, 7.
2. D. Auroux, *MIT 18.02SC Multivariable Calculus*, MIT OpenCourseWare: <https://ocw.mit.edu/courses/18-02sc-multivariable-calculus-fall-2010/>. Mục 3, 7.
3. NIST, *Digital Library of Mathematical Functions*, chương 4: <https://dlmf.nist.gov/4>. Đạo hàm, chuỗi của hàm sơ cấp.
4. M. P. Deisenroth, A. A. Faisal, C. S. Ong, *Mathematics for Machine Learning*, chương 5: <https://mml-book.github.io/>. Đạo hàm vector và ma trận.
5. W. H. Press và cộng sự, *Numerical Recipes*, 3rd ed., Cambridge University Press, 2007. Đạo hàm số, Runge–Kutta.
