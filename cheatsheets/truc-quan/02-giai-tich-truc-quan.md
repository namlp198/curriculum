# 02. Giải tích — Hiểu sâu qua thế giới thực (Robot tự hành, SLAM & Computer Vision)

> **Tài liệu đồng hành cùng:** [02-giai-tich.md](../02-giai-tich.md) (bản tóm tắt công thức để tra cứu nhanh).
>
> **Cách đọc hiệu quả:** Hãy tiếp tục theo chân **robot tự hành** của chúng ta trong nhà kho — mang theo **encoder bánh xe**, **cảm biến quán tính IMU**, **LiDAR 3D**, **camera** và **mạng nơ-ron nhận diện vật thể**. Nếu Đại số tuyến tính là *bức ảnh chụp tĩnh* về không gian 3D, thì **Giải tích chính là bộ phim chuyển động**: nó mô tả cách robot tăng tốc, xoay hướng, cách sai số lan truyền theo thời gian, và cách mạng nơ-ron hay bộ giải SLAM tự "trượt xuống dốc" để tìm trạng thái tối ưu.

---

## 1. Giới hạn, đạo hàm và tích phân: Tốc độ thay đổi & tích lũy quãng đường

Trong sách giáo khoa, đạo hàm là độ dốc tiếp tuyến còn tích phân là diện tích dưới đường cong. Trên robot thật, hai khái niệm này là hai chiều đi ngược nhau giữa **Vị trí $x(t)$**, **Vận tốc $v(t)$** và **Gia tốc $a(t)$**.

![Đạo hàm là độ dốc tiếp tuyến, tích phân là diện tích](../images/ca-derivative-integral.svg)

![Đạo hàm, tích phân động học Robot và công thức Euler](images/ca-real-kinematics.svg)

### 1.1. Đạo hàm $f'(x)$ vs. Tích phân $\int_a^b f'(x)\,dx = f(b) - f(a)$
- **Chiều đi xuống — Đạo hàm (Encoder $\to$ vận tốc $\to$ gia tốc):**
  - Bánh xe robot gắn encoder đọc quãng đường $x(t)$ mỗi $h = 0{,}01\text{ s}$. Vận tốc tức thời là $v(t) = \dot{x}(t) \approx \frac{x(t+h) - x(t)}{h}$.
  - **Cạm bẫy thực tế:** Đạo hàm là *máy khuếch đại nhiễu*! Nếu encoder nhiễu chỉ $1\text{ mm}$ ($10^{-3}\text{ m}$) ở tần số 100 Hz ($h = 0{,}01\text{ s}$), phép chia cho $h$ tạo ra nhiễu vận tốc lên tới $0{,}1\text{ m/s}$ — gấp 100 lần!
- **Chiều đi lên — Tích phân (IMU gia tốc $\to$ vận tốc $\to$ vị trí):**
  - IMU đo gia tốc $a(t)$ trực tiếp. Tích phân lần 1 ra vận tốc $v(t) = v_0 + \int_0^t a(\tau)\,d\tau$; tích phân lần 2 ra vị trí $x(t) = x_0 + \int_0^t v(\tau)\,d\tau$.
  - **Vì sao định vị chỉ dùng IMU bị "trôi" (drift) kinh khủng?** Nếu cảm biến gia tốc có sai lệch tĩnh (bias) cực nhỏ $b = 0{,}01\text{ m/s}^2$ (chưa tới $0{,}1\%$ trọng lực $g$), tích phân hai lần sẽ cộng dồn thành sai số vị trí $\Delta x = \frac{1}{2} b t^2$. Chỉ sau $t = 60\text{ s}$, robot đã tưởng mình đi lệch tận **18 mét**!

### 1.2. Giới hạn 0/0, L'Hôpital & hàm kích hoạt không khả vi
- **Tại sao giới hạn $\lim_{\theta \to 0} \frac{\sin\theta}{\theta} = 1$ sống còn trong code SLAM?** Khi robot quay một góc cực nhỏ $\theta = 10^{-9}\text{ rad}$ (đứng gần như yên), công thức quay Rodrigues chứa biểu thức $\frac{\sin\theta}{\theta}$ và $\frac{1 - \cos\theta}{\theta^2}$. Nếu máy tính chia thẳng `sin(theta) / theta` khi $\theta = 0$, kết quả lập tức ra `NaN` và làm sập toàn bộ hệ thống định vị! Kỹ sư luôn kiểm tra `if abs(theta) < 1e-6:` rồi thay bằng giới hạn/chuỗi Taylor ($1 - \theta^2/6$ và $1/2 - \theta^2/24$).
- **Khả vi thì liên tục, ngược lại sai:** Hàm $\max(0, x)$ (**ReLU** trong mạng nơ-ron) và $|x|$ (mất mát **L1**) liên tục nhưng có "góc nhọn" tại 0 nên không có đạo hàm theo nghĩa cổ điển tại đúng điểm 0. Trong Deep Learning, ta chọn đạo hàm phụ (subgradient) bằng 0 hoặc 1 tại 0 — thực tế xác suất một số dấu phẩy động rơi đúng $0{,}0000000$ gần như bằng 0.
- **Định lý giá trị trung bình & tính co (Lipschitz $L < 1$):** Nếu $|f'(x)| \le L < 1$, mỗi bước lặp $x_{k+1} = f(x_k)$ thu nhỏ khoảng cách tới nghiệm ít nhất $L$ lần — đây là lý do vòng lặp tinh chỉnh tư thế (như ICP) hay mạng nơ-ron chuẩn hóa quang phổ (Spectral Norm) hội tụ ổn định mà không nổ giá trị.

### 1.3. Các hàm đạo hàm hay gặp & ý nghĩa trong AI / Điều khiển
- **Sigmoid $\sigma(x) = \frac{1}{1+e^{-x}}$ có $\sigma' = \sigma(1-\sigma) \le 0{,}25$:** Đạo hàm tối đa chỉ bằng $0{,}25$ (và gần 0 ở hai đầu bão hòa). Nếu xếp 20 lớp sigmoid nối tiếp, đạo hàm bị nhân với $0{,}25^{20} \approx 10^{-12}$ → gây hiện tượng **triệt tiêu gradient (vanishing gradient)**. Đó là lý do mạng sâu chuyển sang **ReLU** (đạo hàm bằng đúng 1 ở vùng dương).
- **Tích phân Gauss $\int_{-\infty}^{\infty} e^{-x^2/(2\sigma^2)}\,dx = \sigma\sqrt{2\pi}$:** Đây chính là nguồn gốc của hằng số chia $\frac{1}{\sigma\sqrt{2\pi}}$ trong hàm mật độ phân phối chuẩn (bản 03), đảm bảo tổng xác suất luôn bằng đúng 1.

### 1.4. Số phức và Công thức Euler $e^{i\theta} = \cos\theta + i\sin\theta$
Nhìn nửa phải hình trên: hãy coi $e^{i\omega t}$ là một mũi tên dài 1 quay đều với tốc độ góc $\omega\text{ rad/s}$ (như trục động cơ hay sóng vô tuyến):
- Khi lấy đạo hàm theo thời gian: $\frac{d}{dt} e^{i\omega t} = i\omega e^{i\omega t}$.
- Vì nhân với $i$ tương đương **xoay ngược chiều kim đồng hồ 90°**, vector vận tốc luôn vuông góc với bán kính (tiếp tuyến với vòng tròn quay).
- **Phép màu kỹ thuật:** Đạo hàm phức tạp biến thành **phép nhân đại số đơn giản với $i\omega$**! Nhờ đó, bộ lọc thông thấp RC, bộ điều khiển PID hay xử lý tín hiệu radar/LiDAR có thể giải hoàn toàn bằng cộng-trừ-nhân-chia trong miền tần số (bản 05, 06, 07).

---

## 2. Chuỗi Taylor: Biến thế giới phi tuyến thành đường thẳng để máy tính giải nhanh

$$f(x + h) = f(x) + f'(x)h + \frac{1}{2}f''(x)h^2 + O(h^3)$$

![Xấp xỉ Taylor của sin x](../images/ca-taylor.svg)

![Chuỗi Taylor, xấp xỉ góc nhỏ và tuyến tính hóa phép quay trong Robot](images/ca-real-taylor-robot.svg)

### 2.1. Bản chất thực tế: "Phóng to đủ gần, mọi đường cong đều thẳng"
Thế giới vật lý toàn là hàm phi tuyến ($\sin\theta, \cos\theta, \sqrt{x^2+y^2}, \frac{fx}{z}$), nhưng máy tính chỉ giải siêu nhanh **hệ phương trình tuyến tính** ($Ax = b$). Chuỗi Taylor là chiếc cầu nối:
- **Bậc 1 ($f(x) + f'(x)h$):** Thay đường cong bằng **đường tiếp tuyến**. Đây là xương sống của **Extended Kalman Filter (EKF)**, **Gauss–Newton** và **Gradient Descent**.
- **Bậc 2 ($+\frac{1}{2}f''(x)h^2$):** Thay đường cong bằng **parabol** (có độ cong). Đây là xương sống của **phương pháp Newton** giúp hội tụ cực nhanh quanh đáy.

### 2.2. Những xấp xỉ Taylor "vàng" trong Robot & Computer Vision
Hãy nhìn hình trên với con số vật lý cụ thể:
- **Xe tự hành đi đoạn $d = 10\text{ m}$ lệch góc nhỏ $\theta$:**
  - Ở $\theta = 10^\circ$ ($0{,}1745\text{ rad}$): $\sin 10^\circ = 0{,}1736$ so với $\theta = 0{,}1745$ → sai lệch chỉ **0,5%** (khoảng $9\text{ mm}$ trên quãng đường 10 m!). Độ hụt tiến $d(1-\cos\theta) \approx \frac{1}{2}d\theta^2 \approx 0{,}15\text{ m}$.
  - Ở $\theta = 30^\circ$ ($0{,}5236\text{ rad}$): $\sin 30^\circ = 0{,}5000$ so với $\theta = 0{,}5236$ → sai lệch vọt lên **4,7%** ($24\text{ cm}$ trên 10 m). Bài học: **xấp xỉ chỉ tốt gần điểm khai triển**!
- **Tuyến tính hóa phép quay $R(\delta\theta) \approx I + [\delta\theta]_\times$ (nửa phải hình trên):** Trong ICP và Visual SLAM, robot cần tìm góc quay hiệu chỉnh nhỏ $\delta\theta$ để khớp đám mây điểm LiDAR mới vào bản đồ. Thay vì giải phương trình lượng giác $\sin, \cos$ phi tuyến, ta thay bước quay nhỏ bằng bước trượt tiếp tuyến $p + \delta\theta \times p$ (tuyến tính hoàn toàn theo $\delta\theta$!), giải 1 phát bằng bình phương tối thiểu, rồi cập nhật lại lên ma trận quay chuẩn $SO(3)$ và lặp lại 3–5 lần là khớp chuẩn tới từng milimét!
- **Xấp xỉ căn $\sqrt{a^2 + x^2} \approx a + \frac{x^2}{2a}$:** Khi vật lệch ngang $x = 1\text{ m}$ ở khoảng cách $a = 20\text{ m}$, khoảng cách thật là $\sqrt{401} \approx 20{,}025\text{ m}$ (chỉ tăng thêm $\frac{1^2}{40} = 0{,}025\text{ m}$).
- **Xác suất lỗi hiếm $1 - (1-p)^n \approx np$:** Một cảm biến có xác suất mất gói $p = 0{,}001$ trên mỗi khung hình; trong $n = 10$ khung hình, xác suất gặp ít nhất 1 lỗi xấp xỉ ngay $10 \times 0{,}001 = 1\%$.

---

## 3. Nhiều biến: Gradient, Jacobian, Hessian & Nhân tử Lagrange

Robot không sống trên trục số 1 chiều mà trong không gian nhiều biến $(x, y, z, \text{roll}, \text{pitch}, \text{yaw})$, còn mạng nơ-ron có hàng triệu trọng số.

![Gradient vuông góc với đường mức](../images/ca-gradient.svg)

![Jacobian của robot hai bánh và phép chiếu camera](images/ca-real-jacobian-robot.svg)

### 3.1. Phân biệt rõ 3 "anh em" đạo hàm nhiều biến

| Đối tượng | Đầu vào $\to$ Đầu ra | Hình dung đời thực |
|---|---|---|
| **Gradient $\nabla f$** ($n \times 1$) | Nhiều biến $\to$ **1 con số** (độ cao, hàm mất mát $L$) | Mũi tên chỉ **hướng leo dốc nhanh nhất** trên bản đồ địa hình, luôn vuông góc với đường đồng mức. Muốn giảm lỗi $L$, ta bước ngược chiều $-\nabla f$. |
| **Jacobian $J$** ($m \times n$) | Nhiều biến $\to$ **nhiều con số** (trạng thái robot $\to$ các phép đo cảm biến) | Bảng **độ nhạy**: phần tử $J_{ij} = \partial f_i/\partial x_j$ cho biết *nếu nhích trạng thái $x_j$ đi 1 chút, phép đo $f_i$ sẽ nhích đi bao nhiêu?* |
| **Hessian $H$** ($n \times n$) | Nhiều biến $\to$ **độ cong** của hàm mất mát | Cho biết đáy hàm lỗi là **cái bát trũng** (xác định dương → cực tiểu thật), **đỉnh núi** (xác định âm → cực đại), hay **yên ngựa** (trị riêng trái dấu → dễ kẹt khi huấn luyện mạng sâu). |

### 3.2. Đọc hiểu 2 ma trận Jacobian kinh điển nhất của Robot & Vision
Nhìn hình `ca-real-jacobian-robot.svg` ở trên:
1. **Jacobian động học robot hai bánh (nửa trái):**
   Robot đi thẳng quãng đường $d = 10\text{ m}$ theo hướng $\theta$: $x' = x + d\cos\theta$, $y' = y + d\sin\theta$, $\theta' = \theta + \Delta\theta$. Cột 3 của ma trận Jacobian là $[-d\sin\theta,\; d\cos\theta,\; 1]^T$.
   - Với $\theta = 0$, nếu la bàn/IMU sai chỉ **1°** ($0{,}01745\text{ rad}$), sai số ngang sau 10 m là $d\cos(0)\cdot \Delta\theta = 10 \times 0{,}01745 \approx \mathbf{0{,}17\text{ m}}$!
   - **Ý nghĩa thực chiến:** Sai số vị trí ban đầu chỉ cộng hằng số ($1$), nhưng sai số góc hướng $\theta$ bị **nhân khuếch đại với quãng đường $d$**. Do đó trong SLAM, một chút trôi góc (yaw drift) nguy hiểm gấp nhiều lần trôi vị trí!
2. **Jacobian phép chiếu camera $u = f\frac{x}{z}$ (nửa phải):**
   $\left[\frac{\partial u}{\partial x},\; \frac{\partial u}{\partial z}\right] = \left[\frac{f}{z},\; -\frac{fx}{z^2}\right]$.
   - Với camera tiêu cự $f = 800\text{ px}$: vật nhích ngang $\Delta x = 0{,}1\text{ m}$ ở gần ($z = 2\text{ m}$) làm pixel nhảy mạnh $\Delta u = \frac{800}{2}\times 0{,}1 = \mathbf{40\text{ pixel}}$; nhưng cùng vật đó ở xa ($z = 10\text{ m}$) chỉ nhảy **8 pixel**!
   - Còn độ nhạy theo chiều sâu tỉ lệ nghịch với **$z^2$** — giảm cực nhanh! Đó là lý do từ ảnh camera rất khó đoán chính xác khoảng cách các vật ở xa.

### 3.3. Quy tắc chuỗi nhiều biến & Cực trị có ràng buộc (Lagrange)
- **Quy tắc chuỗi $J_y(x) = J_f(g(x)) J_g(x)$:** Trạng thái robot $x \xrightarrow{g} \text{tọa độ điểm trong hệ camera } p_c \xrightarrow{f} \text{pixel ảnh } u$. Ta chỉ việc tính riêng Jacobian của phép biến đổi hệ trục và Jacobian của phép chiếu camera rồi **nhân hai ma trận lại**! Nếu một biến ảnh hưởng qua hai nhánh (ví dụ skip connection trong ResNet), phải **cộng** đạo hàm của cả hai nhánh.
- **Nhân tử Lagrange $\nabla f + \lambda \nabla g = 0$:**

![Nhân tử Lagrange: đường mức tiếp xúc với ràng buộc](../images/ca-lagrange.svg)

  - **Hình dung thực tế:** Robot cần tìm điểm gần gốc tọa độ nhất ($f = x^2 + y^2$, các vòng tròn đồng tâm) nhưng **bắt buộc phải đứng trên bức tường thẳng** $x + 2y = 5$. Hãy bơm phồng vòng tròn từ gốc ra cho tới khi nó vừa **chạm tiếp tuyến** vào bức tường — đúng tại điểm $(1; 2)$, hướng pháp tuyến của vòng tròn ($\nabla f$) và pháp tuyến của bức tường ($\nabla g$) **song song nhau**!
  - Nếu là ràng buộc bất đẳng thức $g(x) \le 0$ (ví dụ: vận tốc động cơ không vượt quá $v_{\max}$), ta thêm điều kiện **KKT**: $\lambda \ge 0$ và $\lambda g(x) = 0$ (hoặc đang chạy dưới ngưỡng nên ràng buộc không có tác dụng $\lambda = 0$, hoặc chạm trần $g = 0$ nên lực cản $\lambda > 0$ giữ lại).

---

## 4. Đạo hàm ma trận hay dùng: Rút gọn hàng trang đạo hàm riêng thành 1 dòng

Khi viết thuật toán bình phương tối thiểu, lọc Kalman hay mạng nơ-ron, ta không bao giờ ngồi đạo hàm từng phần tử $x_1, x_2, \dots, x_{1000}$. Ta đạo hàm thẳng theo vector $x$ hoặc ma trận $X$:

| Biểu thức hay gặp | Gradient | Ứng dụng thực tế ngay lập tức |
|---|---|---|
| $\lVert Ax - b\rVert^2$ | $2A^T(Ax - b)$ | Cho bằng 0 $\Rightarrow A^T A x = A^T b$: công thức **bình phương tối thiểu** khớp tường LiDAR! |
| $\frac{1}{2} r(x)^T W r(x)$ | $J^T W r$ | Gradient của hàm lỗi có trọng số trong **Gauss–Newton / SLAM** ($W = \Sigma^{-1}$). |
| $\lVert x\rVert$ | $x / \lVert x\rVert$ | Vector đơn vị hướng ra xa gốc. **Cảnh báo:** chia 0 tại $x=0$, nên thường tối ưu $\lVert x\rVert^2$ hoặc thêm $\epsilon = 10^{-8}$. |
| Lớp tuyến tính $y = Wx + b$ | $\frac{\partial L}{\partial W} = g x^T$, $\frac{\partial L}{\partial x} = W^T g$ | Xương sống mọi lớp Fully Connected / Transformer: `g` là gradient từ lớp sau truyền về. |
| **Softmax + Cross-Entropy** | $\frac{\partial L}{\partial z} = p - y$ | **Công thức đẹp nhất Deep Learning:** chỉ cần lấy **xác suất dự đoán trừ đi nhãn thật**! |

- **Kiểm chứng bằng ví dụ số:** Mạng nhận diện vật thể trên xe tự hành dự đoán 3 lớp `[Người đi bộ, Xe đạp, Cột điện]` với logit $z = (2; 1; 0)$, nhãn thật là **Người đi bộ** $y = (1; 0; 0)$:
  - Qua Softmax được xác suất $p = (0{,}665;\; 0{,}245;\; 0{,}090)$.
  - Gradient $\frac{\partial L}{\partial z} = p - y = (-0{,}335;\; +0{,}245;\; +0{,}090)$.
  - Khi đi ngược gradient ($z \leftarrow z - \eta \nabla L$), điểm logit của lớp đúng (`Người đi bộ`) được **đẩy lên** ($+0{,}335\eta$), còn hai lớp sai bị **kéo xuống** ($-0{,}245\eta$ và $-0{,}090\eta$). Lưu ý tổng các thành phần gradient luôn bằng 0!

---

## 5. Vi phân tự động và lan truyền ngược: Máy tính tính đạo hàm thế nào?

Có 3 cách để máy tính tính đạo hàm:
1. **Sai phân số $\frac{f(x+h)-f(x)}{h}$:** Chậm (cần ít nhất $n+1$ lần chạy hàm) và bị sai số làm tròn — chỉ dùng để **viết unit test kiểm tra code**!
2. **Vi phân tự động chế độ tiến (Forward Mode / Dual Number):** Gắn thêm phần vô cùng bé $\epsilon$ thỏa $\epsilon^2 = 0$. Khi tính $(3 + \epsilon)^2 = 9 + 6\epsilon$, máy tính ra **đồng thời** giá trị hàm ($9$) và đạo hàm chính xác tuyệt đối tới từng bit ($6$)!
3. **Vi phân tự động chế độ ngược (Reverse Mode / Backpropagation):** Chạy xuôi lưu lại các giá trị trung gian, rồi chạy ngược nhân dần quy tắc chuỗi từ hàm mất mát $L$ về tới từng tham số.

![Lan truyền ngược trên đồ thị tính toán](../images/ca-backprop.svg)

![So sánh vi phân tự động chế độ tiến và chế độ ngược](images/ca-real-autodiff.svg)

### Khi nào chọn Tiến, khi nào chọn Ngược? (Quy tắc $n$ vs. $m$)
Hãy nhìn hình `ca-real-autodiff.svg`:
- **SLAM / Ceres Solver ($n \ll m$):** Chỉ có **$n = 6$ ẩn tư thế robot** nhưng có **$m = 1000$ tia đo LiDAR/Camera**. Chế độ **tiến** tính 1 lượt ra nguyên 1 cột Jacobian → chỉ cần **6 lượt** là xong sạch cả ma trận $1000 \times 6$! (Không tốn bộ nhớ lưu đồ thị).
- **Deep Learning / PyTorch ($n \gg m$):** Có **$n = 10\,000\,000$ trọng số** nhưng chỉ có **$m = 1$ hàm mất mát $L$**. Chế độ **ngược (backprop)** chỉ cần **đúng 1 lượt đi ngược** là tính xong đạo hàm cho cả 10 triệu trọng số! (Đổi lại phải tốn VRAM GPU để lưu các giá trị trung gian ở lượt đi xuôi).

---

## 6. Phương trình vi phân (ODE): Mô phỏng động cơ, cánh tay robot và bộ điều khiển

Phương trình vi phân đơn giản là **luật tiến hóa của tự nhiên**: biết trạng thái hiện tại $x(t)$, phương trình cho biết vận tốc thay đổi $\dot{x}(t)$ ngay lúc đó.

![Phương trình vi phân bậc 2 giảm chấn và ổn định số của Euler](images/ca-real-ode-damping.svg)

### 6.1. Hai hệ kinh điển mọi kỹ sư Robotics đều gặp
1. **Hệ bậc 1 ($\tau\dot{x} + x = Ku \Rightarrow x(t) = Ku(1 - e^{-t/\tau})$):**
   - Ví dụ: Khi bạn cấp lệnh vận tốc $1\text{ m/s}$ cho bánh xe robot có hằng số thời gian $\tau = 0{,}2\text{ s}$, bánh xe không nhảy cái rụp lên $1\text{ m/s}$ mà tăng theo đường cong mũ: sau $1\tau$ ($0{,}2\text{ s}$) đạt **63%**, sau $3\tau$ ($0{,}6\text{ s}$) đạt **95%**, và sau $5\tau$ ($1\text{ s}$) coi như đạt **99,3%**.
2. **Hệ bậc 2 ($\ddot{\theta} + 2\zeta\omega_n\dot{\theta} + \omega_n^2\theta = \omega_n^2\theta_{\text{đích}}$) — Nửa trái hình trên:**
   - Khi cánh tay robot quay tới một góc mục tiêu (hoặc hệ thống treo xe qua ổ gà), hành vi phụ thuộc hoàn toàn vào **hệ số cản $\zeta$**:
     - **$0 < \zeta < 1$ (Thiếu cản):** Vươn nhanh nhưng bị **vọt lố (overshoot)** và rung lắc qua lại trước khi đứng yên — nguy hiểm nếu cánh tay đập vào vật cản!
     - **$\zeta = 1$ (Cản tới hạn):** Về đích **nhanh nhất có thể mà không hề vọt lố** — mục tiêu vàng khi chỉnh bộ điều khiển PD/PID.
     - **$\zeta > 1$ (Quá cản):** Êm nhưng chậm chạp, ì ạch.
3. **Tuyến tính hóa quanh điểm cân bằng:** Con lắc ngược (robot tự cân bằng hai bánh Segway) có phương trình phi tuyến $\ddot{\theta} = \frac{g}{l}\sin\theta$ quanh đỉnh đứng thẳng. Nhờ Taylor $\sin\theta \approx \theta$, ta có hệ tuyến tính $\ddot{\theta} = +\frac{g}{l}\theta$ (có nghiệm tăng mũ $e^{+\sqrt{g/l}t}$ → tự ngã nếu không điều khiển), từ đó thiết kế ngay bộ điều khiển LQR giữ robot đứng thẳng!

### 6.2. Giải số ODE: Euler tiến, RK4 và cái bẫy "Hệ cứng (Stiff)"

![Euler tiến, Euler lùi và RK4](../images/ca-ode.svg)

Khi mô phỏng vật lý trong Gazebo / Isaac Sim hoặc tích phân IMU ở chu kỳ $h$:
- **Euler tiến** ($x_{k+1} = x_k + h f(x_k)$): Sai số $O(h)$ — đơn giản nhưng tích lũy sai số nhanh (ví dụ $\dot{x} = -x$ với $h=0{,}1$, sau $1\text{ s}$ đã sai 5,2%).
- **RK4 (Runge–Kutta bậc 4):** Lấy mẫu độ dốc ở đầu, 2 lần ở giữa và ở cuối bước rồi lấy trung bình có trọng số $\frac{1}{6}(k_1 + 2k_2 + 2k_3 + k_4)$ → sai số giảm còn $O(h^4)$ (cùng ví dụ trên chỉ sai dưới **0,0001%**!).
- **Cái bẫy ổn định (nửa phải hình `ca-real-ode-damping.svg`):** Với hệ tắt nhanh $\dot{x} = -50x$ (như dòng điện cuộn dây động cơ có hằng số thời gian $\tau = 0{,}02\text{ s}$), Euler tiến chỉ ổn định khi $h < 2/\lambda = 0{,}04\text{ s}$. Chỉ cần chọn bước mô phỏng $h = 0{,}05\text{ s}$, mỗi bước giá trị bị nhân với $(1 - 2{,}5) = -1{,}5$ → nghiệm **nổ tung** thành $1;\; -1{,}5;\; +2{,}25;\; -3{,}375\dots$! Khi gặp **hệ cứng** (có thành phần thay đổi cực nhanh đi cùng thành phần chậm, như bánh xe cứng chạm đất trong mô phỏng), bắt buộc dùng **Euler lùi / bộ giải ẩn (BDF, Radau)** vốn ổn định với mọi bước $h > 0$.

---

## 7. Đạo hàm số và tích phân số: Cuộc chiến giữa sai số cắt cụt và sai số làm tròn

![Sai số đạo hàm số theo bước h](../images/ca-fd-error.svg)

### 7.1. Tại sao bước $h$ càng nhỏ KHÔNG PHẢI lúc nào cũng tốt hơn?
Nhìn đường chữ V nổi tiếng trong hình trên (khi dùng số `double` 64-bit, độ chính xác máy $\approx 10^{-16}$):
- **Bên phải ($h$ lớn):** Sai số đến từ việc cắt bỏ phần đuôi Taylor (**sai số cắt cụt**). Giảm $h$ thì sai số giảm — sai phân trung tâm $\frac{f(x+h)-f(x-h)}{2h}$ giảm nhanh theo $O(h^2)$ (gấp 2 bậc so với sai phân tiến $O(h)$).
- **Bên trái ($h$ quá nhỏ, ví dụ $h = 10^{-14}$):** Hai số $f(x+h)$ và $f(x-h)$ giống nhau gần hết các chữ số; phép trừ xóa sạch phần có nghĩa rồi đem chia cho $10^{-14}$ làm **sai số làm tròn máy tính bùng nổ**!
- **Điểm ngọt (sweet spot) khi kiểm tra Jacobian bằng code:** Dùng **sai phân trung tâm với $h \approx 10^{-5} \times \text{thang của } x$** (ví dụ $h = 10^{-6}$ cho tọa độ mét/radian). Nếu Jacobian giải tích của bạn khớp sai phân trung tâm tới sai số tương đối $< 10^{-5}$, bạn có thể yên tâm đưa lên robot chạy!
- **Mẹo bước phức $\frac{\mathrm{Im}\,f(x+ih)}{h}$:** Vì không hề có phép trừ hai số gần nhau, nó miễn nhiễm với lỗi làm tròn và dùng được tới $h = 10^{-20}$ với độ chính xác tuyệt đối 16 chữ số!

### 7.2. Tích phân số & Lọc nhiễu cảm biến
- Khi tính quãng đường hoặc năng lượng tiêu thụ từ chuỗi mẫu rời rạc: **Quy tắc hình thang** ($O(h^2)$) chính xác hơn nhiều so với cộng hình chữ nhật (Euler), còn **Simpson** ($O(h^4)$) đạt độ chính xác cực cao khi hàm mượt (gấp đôi số khoảng giảm sai số 16 lần!).
- Khi cần đạo hàm tín hiệu đo từ cảm biến nhiễu (như tính vận tốc từ vị trí GPS/UWB): **không bao giờ** lấy sai phân thô trực tiếp. Hãy lọc thông thấp trước hoặc dùng **bộ lọc Savitzky–Golay** (khớp đa thức cục bộ trên cửa sổ 5–11 mẫu rồi lấy đạo hàm của đa thức đó).

---

## 8. Tích phân bội và giải tích vector: Phát hiện cạnh ảnh, trường thế & diện tích contour

![Toán tử Laplace phát hiện cạnh, trường thế tránh vật cản và định lý Green](images/ca-real-vector-calc.svg)

### 8.1. Ba toán tử vector quen thuộc trong thế giới thực
- **Div ($\nabla \cdot F$ — Độ phát tán):** Tưởng tượng dòng nước chảy: nơi nào có vòi phun ra nước thì $\text{div} > 0$, nơi nào có lỗ thoát nước thì $\text{div} < 0$. Trong vật lý chất lỏng không nén được, $\nabla \cdot v = 0$.
- **Curl ($\nabla \times F$ — Độ xoáy):** Đặt một chong chóng nhỏ vào dòng chảy — nếu nó quay thì $\text{curl} \neq 0$. Mọi **trường thế (gradient field)** $F = \nabla f$ luôn có $\text{curl} = 0$ (không có vòng xoáy khép kín).
- **Laplace ($\nabla^2 f = \partial_x^2 f + \partial_y^2 f$ — Nửa trái hình trên):** Trong **Computer Vision**, xem ảnh như một mặt độ cao $I(x, y)$. Tại một **cạnh vật thể** (chuyển đột ngột từ nền tối sang vật sáng), đạo hàm bậc 1 đạt đỉnh còn đạo hàm bậc 2 (Laplace) **đổi dấu cắt qua 0 (zero-crossing)**. Ngoài tìm cạnh, phương sai của ảnh qua bộ lọc Laplace (`cv2.Laplacian(img).var()`) còn là cách chuẩn để **kiểm tra xem camera robot có bị mờ/out-of-focus hay không**!

### 8.2. Đổi biến tích phân bội — Đừng bao giờ quên $|\det J|$!
Khi chuyển tích phân từ tọa độ Đề-các $(x, y)$ sang tọa độ cực $(r, \theta)$ (cực kỳ phổ biến với LiDAR 2D và radar), phần tử diện tích không phải $dr\,d\theta$ mà là **$r\,dr\,d\theta$**: một ô góc $d\theta$ ở xa (bán kính $r$ lớn) có bề rộng lớn hơn nhiều so với ở gần gốc! Hệ số $r$ đó chính là định thức Jacobian $|\det J|$. Quên $|\det J|$ khi đổi biến mật độ xác suất sẽ làm tổng xác suất không còn bằng 1.

### 8.3. Trường thế tránh vật cản & Định lý Green trong OpenCV
Nhìn nửa phải hình `ca-real-vector-calc.svg`:
- **Định lý trường thế ($\int_C \nabla f \cdot dr = f(\text{cuối}) - f(\text{đầu})$):** Trong quy hoạch đường đi (Artificial Potential Fields), ta gán cho đích đến một "hố hút" (thế năng thấp) và cho vật cản một "ngọn núi đẩy" (thế năng cao). Robot chỉ việc trượt xuống dốc theo $-\nabla U$ để tự né vật cản và chui vào đích!
- **Định lý Green & `cv2.contourArea()`:** Thay vì phải đếm từng pixel bên trong một vật thể méo mó trên ảnh, định lý Green biến tích phân diện tích bên trong thành **tổng chạy dọc theo các đỉnh viền (contour)**:
  $$S = \frac{1}{2}\left|\sum_i (x_i y_{i+1} - x_{i+1} y_i)\right|$$
  Chỉ cần duyệt 50 điểm biên thay vì quét 50 000 pixel bên trong — cực nhanh trong thời gian thực!

---

## 9. Những cái bẫy thực chiến (Và hậu quả thật khi chạy trên Robot)

| Lỗi trong code | Chuyện gì xảy ra trên thực tế? | Cách sửa đúng |
|---|---|---|
| Chọn bước sai phân $h = 10^{-12}$ vì nghĩ "càng nhỏ càng chính xác" | Sai số làm tròn bùng nổ, kiểm tra Jacobian báo sai oan dù công thức đúng! | Dùng sai phân trung tâm với $h \approx 10^{-6}$ (cho biến cỡ $O(1)$ trên `double`). |
| Đưa độ (`deg`) vào công thức đạo hàm lượng giác | Đạo hàm $\sin(\theta)$ bằng $\cos(\theta)$ chỉ đúng với **radian**; dùng độ làm Jacobian sai lệch đúng hệ số $180/\pi \approx 57{,}3$ lần! | Đổi toàn bộ nội bộ sang **radian** ngay khi nhận dữ liệu cảm biến. |
| Trừ hai góc hướng trực tiếp `theta_goal - theta_now` | Khi robot đang ở $179^\circ$ và đích ở $-179^\circ$, hiệu bằng $-358^\circ$ → robot **quay tròn một vòng 358°** thay vì nhích $2^\circ$! | Luôn chuẩn hóa hiệu góc về $(-\pi, \pi]$ bằng `atan2(sin(d), cos(d))`. |
| Quên `optimizer.zero_grad()` trong PyTorch | PyTorch mặc định **cộng dồn** gradient từ các nhánh (để hỗ trợ quy tắc chuỗi nhiều nhánh); quên xóa làm bước cập nhật sau cộng cả rác của batch trước. | Gọi `optimizer.zero_grad()` đầu mỗi bước huấn luyện. |
| Tính `exp(z)` trực tiếp trong Softmax | Chỉ cần một logit bằng $1000$, `exp(1000)` tràn thành `inf`, dẫn tới `inf / inf = NaN` làm hỏng cả mô hình! | Luôn trừ `max(z)` trước khi lấy mũ, hoặc dùng `log_softmax` / `logsumexp`. |
| Dùng Euler tiến với bước $h$ lớn cho mô phỏng cứng | Khi $h > 2\tau$, nghiệm dao động đổi dấu và **nổ ra vô cực**, làm robot bay khỏi bản đồ mô phỏng! | Giảm bước $h$, hoặc chuyển sang RK4 / bộ giải ẩn (Euler lùi, BDF). |

---

## Tóm lại một câu cho mỗi chương

1. **Giới hạn, đạo hàm & tích phân:** Đạo hàm ra vận tốc nhưng khuếch đại nhiễu, tích phân ra vị trí nhưng cộng dồn trôi ($\frac{1}{2}bt^2$), còn công thức Euler $e^{i\omega t}$ biến đạo hàm dao động thành phép nhân $i\omega$.
2. **Chuỗi Taylor:** Biến các phép quay và cảm biến phi tuyến thành bài toán tuyến tính cục bộ để robot giải siêu nhanh quanh trạng thái hiện tại.
3. **Gradient, Jacobian, Hessian & Lagrange:** Gradient chỉ hướng dốc nhất, Jacobian đo độ nhạy (như sai 1° góc hướng gây lệch 0,17 m sau 10 m), Hessian phân loại đáy/yên ngựa, Lagrange tìm cực trị bám sát ràng buộc.
4. **Đạo hàm ma trận:** Viết gọn tối ưu bình phương tối thiểu thành $A^T Ax = A^T b$ và gradient Softmax + Cross-Entropy thành đúng một hiệu $p - y$.
5. **Vi phân tự động & Backprop:** Chọn chế độ tiến (Dual number) khi ít ẩn nhiều đo như SLAM/Ceres, và chế độ ngược (Backprop) khi triệu trọng số 1 hàm lỗi như Deep Learning.
6. **Phương trình vi phân (ODE):** Hệ số cản $\zeta$ quyết định cánh tay robot êm hay vọt lố, còn bước $h$ quá lớn làm Euler tiến nổ tung trên hệ cứng.
7. **Đạo hàm số & tích phân số:** Sai phân trung tâm $h \approx 10^{-5}$ là điểm ngọt để kiểm tra Jacobian; luôn lọc nhiễu trước khi đạo hàm dữ liệu cảm biến.
8. **Tích phân bội & giải tích vector:** Toán tử Laplace tìm cạnh ảnh, trường thế $-\nabla U$ dẫn robot né vật cản, định lý Green tính diện tích contour chỉ từ các đỉnh viền, và đừng bao giờ quên $|\det J|$ khi đổi biến.
