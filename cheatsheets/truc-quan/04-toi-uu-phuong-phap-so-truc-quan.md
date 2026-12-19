# 04. Tối ưu và phương pháp số — Hiểu sâu qua thế giới thực (Robot tự hành, SLAM & Computer Vision)

> **Tài liệu đồng hành cùng:** [04-toi-uu-phuong-phap-so.md](../04-toi-uu-phuong-phap-so.md) (bản tóm tắt công thức để tra cứu nhanh).
>
> **Cách đọc hiệu quả:** Hãy tiếp tục đồng hành với **robot tự hành** trong nhà kho: mỗi 33 ms (30 khung hình/giây), robot phải giải các bài toán tối ưu để **căn chỉnh vị trí từ 500 đặc trưng ảnh (Visual SLAM)**, **tìm quỹ đạo tránh chướng ngại vật (Nav2)**, **loại bỏ các điểm ghép ảnh sai bằng RANSAC** và tính toán ổn định trên bộ xử lý nhúng có giới hạn dấu phẩy động. Mọi công thức dưới đây đều là những "động cơ" đang chạy ngầm trong Ceres Solver, g2o, OpenCV và PyTorch.

---

## 1. Điều kiện tối ưu: Đứng ở đáy thung lũng và bị tường vật cản chặn lại

Trong tối ưu hóa, bạn luôn có một **hàm chi phí $f(x)$** cần làm nhỏ nhất (ví dụ: tổng sai số khoảng cách, năng lượng tiêu thụ, hay sai số tái chiếu pixel) và tập biến quyết định $x$ (ví dụ: tư thế robot, góc lái, trọng số mạng).

### 1.1. Không có ràng buộc ($\min f(x)$) — "Mặt đất phẳng và lõm xuống"
- **$\nabla f(x^\ast) = 0$:** Độ dốc bằng 0 theo mọi hướng. Nhưng cẩn thận: đỉnh núi, đáy thung lũng và điểm yên ngựa đều có độ dốc bằng 0!
- **$H(x^\ast) \succeq 0$ (Hessian nửa xác định dương):** Đảm bảo mặt cong **ngửa lên như cái bát** theo mọi hướng → chắc chắn bạn đang ở đáy chứ không phải đỉnh núi hay yên ngựa.
- **Sức mạnh của Hàm lồi ($H \succeq 0$ khắp nơi):** Nếu bài toán là lồi (như quy hoạch đường đi trong không gian tự do hay bình phương tối thiểu tuyến tính), **mọi cực tiểu địa phương đều là cực tiểu toàn cục**. Bạn khởi tạo robot ở đâu cũng về đúng một đáp án duy nhất. Ngược lại, bài toán SLAM hay Deep Learning là **không lồi** (có nhiều thung lũng giả) → vị trí khởi tạo ban đầu cực kỳ quan trọng!

### 1.2. Ràng buộc đẳng thức $h(x) = 0$ (Lagrange) và bất đẳng thức $g(x) \le 0$ (KKT)

![Điều kiện Lagrange và KKT trong quy hoạch đường đi Robot](images/op-real-kkt.svg)

Hãy nhìn hình trên với một bài toán cực kỳ đời thực của **robot giao hàng**:
1. **Nhân tử Lagrange ($\nabla f + \sum_j \nu_j \nabla h_j = 0$):**
   - Robot chạy trên một **đường ray cố định $h(x) = 0$** và muốn dừng ở điểm **gần kệ hàng mục tiêu nhất** (tối thiểu hóa khoảng cách $f(x)$).
   - Tại điểm gần nhất $x^\ast$, vòng tròn đồng mức của $f(x)$ vừa vặn **tiếp xúc** với đường ray. Hai đường tiếp xúc nghĩa là hai vector pháp tuyến $\nabla f$ và $\nabla h$ **song song nhau** — không còn thành phần lực nào dọc theo đường ray để trượt gần hơn được nữa!
2. **Điều kiện KKT (Karush–Kuhn–Tucker) với vùng an toàn $g(x) \le 0$:**
   - Trong thực tế, robot không chạy trên ray mà chạy trong **hành lang tự do có tường vật cản** ($g(x) \le 0$ là vùng an toàn, $g(x) > 0$ là đâm tường) và có giới hạn tốc độ $v \le 1{,}5\text{ m/s}$.
   - **Điều kiện bù chặt $\mu_i g_i(x^\ast) = 0$ với $\mu_i \ge 0$** có ý nghĩa vật lý tuyệt đẹp:
     - **Trường hợp 1 (Ràng buộc ngủ):** Mục tiêu nằm gọn trong vùng an toàn ($g(x^\ast) < 0$). Bức tường không hề cản trở robot → lực đẩy của tường **$\mu = 0$**, bài toán quay về $\nabla f = 0$ như không có tường.
     - **Trường hợp 2 (Ràng buộc kích hoạt):** Mục tiêu nằm phía sau bức tường. Robot bị chặn dính sát mép tường ($g(x^\ast) = 0$). Lúc này lực kéo về đích ($-\nabla f$) bị cân bằng chính xác bởi phản lực đẩy ra của tường ($\mu \nabla g$ với $\mu > 0$ — tường chỉ biết **đẩy ra**, không bao giờ hút robot dính vào!).

---

## 2. Phương pháp lặp: Chọn "đôi giày" nào để leo xuống đáy thung lũng?

Với bài toán phi tuyến (SLAM, hiệu chuẩn camera, huấn luyện AI), ta không thể giải một phát ra nghiệm mà phải **đi từng bước lặp** $x_{k+1} = x_k + \delta_k$.

![So sánh gradient descent, momentum và Newton](../images/op-descent.svg)

Nhìn vào hình trên, hãy hiểu tính cách của từng thuật toán qua **thung lũng dẹt** (hệ số điều kiện $\kappa$ lớn — một chiều cực dốc, một chiều thoai thoải, ví dụ trộn giữa mét và radian):

| Phương pháp | Cơ chế đời thực | Tốc độ & Chi phí | Dùng ở đâu trong Robot / AI? |
|---|---|---|---|
| **Gradient Descent** | Chỉ nhìn độ dốc ngay dưới chân ($-\eta\nabla f$). Trong thung lũng dẹt, nó bị **dích dắc** qua lại hai vách tường, tiến rất chậm. | Rẻ ($O(n)$), nhưng chậm khi $\kappa$ lớn. | Bài toán khổng lồ hoặc làm nền tảng. |
| **Momentum** | Như hòn bi nặng có **quán tính** ($\beta \approx 0{,}9$): các cú dích dắc trái-phải tự triệt tiêu nhau, còn lực dọc đáy thung lũng cộng dồn giúp lao nhanh xuống đích. | Rẻ ($O(n)$), nhanh hơn GD rõ rệt. | Huấn luyện CNN (ResNet, YOLO). |
| **Adam** | Tự điều chỉnh bước đi **riêng cho từng biến** bằng cách chia cho căn bậc hai của độ lớn gradient trung bình. | Rất dễ hội tụ không cần tinh chỉnh nhiều. | Mặc định cho Transformer, LLM, mạng nơ-ron. |
| **Newton** | Đo cả **độ cong (Hessian $H$)** để vẽ cái bát parabol khớp mặt đất và nhảy thẳng một bước tới đáy ($-H^{-1}\nabla f$). | Hội tụ **bậc hai** (siêu nhanh), nhưng tính & nghịch đảo $H$ tốn $O(n^3)$. | Bài toán ít biến ($n < 100$) có Hessian sẵn. |
| **BFGS / L-BFGS** | Không tính $H$ trực tiếp mà **đoán dần $H^{-1}$** từ lịch sử các bước gradient đã đi. L-BFGS chỉ nhớ 10–20 bước gần nhất. | Hội tụ siêu tuyến tính, tốn rất ít RAM. | Tối ưu quỹ đạo trơn, đăng ký ảnh, ML cổ điển. |
| **Gauss–Newton** | Dành riêng cho tổng bình phương $\frac{1}{2}\lVert r(x)\rVert^2$: xấp xỉ $H \approx J^T W J$ (chỉ cần đạo hàm bậc 1 $J$, bỏ số hạng bậc 2!). | Gần bậc hai khi phần dư $r$ nhỏ, cực nhanh. | Hiệu chuẩn camera, ICP, SLAM khi khởi tạo đã gần đúng. |
| **Levenberg–Marquardt (LM)** | Con lai hoàn hảo giữa **GD** và **Gauss–Newton**: cộng thêm phanh $\lambda D$ vào đường chéo $(J^T W J + \lambda D)\delta = -J^T W r$. | Vừa an toàn khi ở xa, vừa siêu nhanh khi gần đích. | **Tiêu chuẩn vàng** trong Ceres Solver, g2o, OpenCV `solvePnP` / Bundle Adjustment! |

---

## 3. Chọn bước: Đi quá đà thì bay khỏi thung lũng, đi nhỏ quá thì trời tối chưa tới

![Ba tốc độ học: chậm, dao động, phân kỳ](../images/op-stepsize.svg)

### 3.1. Hằng số Lipschitz $L$ — "Giới hạn tốc độ an toàn"
- $L$ đo **độ cong gắt nhất** của hàm lỗi (tương ứng trị riêng lớn nhất của Hessian).
- Nếu bước học $\eta > 2/L$, bạn nhảy vượt qua đáy thung lũng sang vách đối diện ở vị trí còn **cao hơn lúc xuất phát** → phân kỳ nổ `NaN`!
- **Ví dụ số:** Nếu độ cong lớn nhất của hàm lỗi là $L = 100$, tốc độ học tối đa để không nổ là $\eta < 0{,}02$, và bước an toàn chuẩn là $\eta = 1/L = 0{,}01$.

### 3.2. Armijo Line Search & Nhịp điều chỉnh $\lambda$ của Levenberg–Marquardt

![Levenberg-Marquardt và Armijo Line Search trong SLAM](images/op-real-lm-slam.svg)

- **Armijo Backtracking (Nửa phải hình trên):** Sau khi chọn hướng đi $p$, ta thử bước dài $\alpha = 1$. Nhưng đừng chỉ đòi hỏi $f(x+\alpha p) < f(x)$ (giảm 0,00001 thì đi tới bao giờ!), mà đòi hỏi nó phải **giảm ít nhất một phần $c_1 = 10^{-4}$ so với độ dốc dự kiến** (nằm dưới đường nét đứt màu cam). Nếu vọt lố lên trên đường cam, ta **cắt đôi $\alpha \leftarrow 0{,}5\alpha$** cho đến khi đạt chuẩn.
- **Chế độ chuyển số tự động của Levenberg–Marquardt (Nửa trái hình trên):**
  - Khi robot khởi tạo tư thế bị lệch xa 2 mét, xấp xỉ Gauss–Newton có thể nhảy sai chỗ làm tăng lỗi. LM lập tức **tăng $\lambda$ lên (ví dụ $\times 10$)** → phanh lại thành bước ngắn an toàn kiểu Gradient Descent.
  - Khi bước đi thành công làm lỗi giảm tốt, LM **giảm $\lambda$ xuống (ví dụ $\div 3$)** → mở ga thành bước nhảy Gauss–Newton lao thẳng về đích chỉ trong 3–5 vòng lặp!

---

## 4. Bình phương tối thiểu phi tuyến: Trái tim của Visual SLAM và Bundle Adjustment

$$\min_x \sum_i \rho\left(\lVert r_i(x)\rVert_{\Sigma_i}\right)$$

Đây là công thức quan trọng nhất của toàn bộ ngành Robotics & Computer Vision. Khi camera trên robot quay nhìn một căn phòng, ta biết tọa độ 3D của 500 điểm đặc trưng $P_i$ và nhìn thấy chúng trên ảnh ở tọa độ pixel $u_i$. Ta cần tìm tư thế camera $x = (R, t)$ để sai số tái chiếu $r_i(x) = u_i - \pi(T \cdot P_i)$ là nhỏ nhất.

![Bình phương tối thiểu phi tuyến và sai số tái chiếu trong SLAM](images/op-real-nls-reproj.svg)

### Giải phẫu 5 bước trong 1 vòng lặp của Ceres Solver / g2o:
1. **Tính phần dư $r$ và Jacobian $J$:** Giả sử tại tư thế ước lượng hiện tại, góc tường chiếu lên ảnh bị lệch **4,2 pixel** so với ảnh thật ($r_i = [3{,}5,\; 2{,}3]^T$). Ma trận Jacobian $J_i = \partial r_i / \partial x$ cho biết: *nếu xoay camera thêm 0,01 rad, điểm ảnh sẽ dịch bao nhiêu pixel?*
2. **Đưa vào trọng số bền vững $W$:** Nhân với độ tin cậy của cảm biến $\Sigma_i^{-1}$ (pixel rõ nét tin hơn pixel mờ) và trọng số chống outlier $w_i$ (Mục 5).
3. **Giải hệ $(J^T W J + \lambda D)\delta = -J^T W r$:** Với SLAM 10 000 điểm 3D, ta dùng **Cholesky thưa** hoặc **Phần bù Schur** (xem bài 01) để giải trong 2–5 ms.
4. **Cập nhật trên đa tạp $x \leftarrow x \oplus \delta$:**
   - **Tại sao không viết $x + \delta$?** Vị trí $t \in \mathbb{R}^3$ thì cộng thẳng được, nhưng **ma trận quay $R \in SO(3)$ không thể cộng trực tiếp** ($R + \Delta R$ sẽ không còn là ma trận quay trực giao nữa!). Phép $\oplus$ nghĩa là nhân thêm một phép quay nhỏ $R \leftarrow R \cdot \exp([\delta_\theta]_\times)$ để giữ $R$ luôn nằm chuẩn trên đa tạp quay 3D.
5. **Phần thưởng miễn phí khi hội tụ — Độ bất định $\Sigma_{\hat{x}} \approx (J^T W J)^{-1}$:**
   - Ngay khi solver dừng, nghịch đảo của ma trận $J^T W J$ cho bạn biết luôn **sai số chuẩn của vị trí vừa tìm được** (ví dụ: robot chắc chắn vị trí $X$ trong khoảng $\pm 1{,}5\text{ cm}$, nhưng vị trí $Z$ kém chắc hơn ở $\pm 4{,}0\text{ cm}$)!

---

## 5. Chống outlier: Một con sâu làm rầu nồi canh bình phương tối thiểu

Trong thế giới thực, dữ liệu cảm biến **luôn có outlier (nhiễu đột biến)**: thuật toán ORB/SIFT ghép nhầm một chiếc lá bên trái ảnh sang vệt bóng nắng bên phải ảnh, hoặc tia LiDAR đập vào người đi ngang qua hành lang.

![Hàm mất mát bền vững và trọng số](../images/op-robust.svg)

### 5.1. Tại sao hàm bình phương $r^2/2$ lại chết thảm trước outlier?
- Giả sử có 99 cặp điểm ảnh khớp đúng (sai số ~1 pixel) và chỉ **1 cặp ghép nhầm** có sai số **100 pixel**.
- Vì bình phương ($100^2 = 10\,000$), **1 điểm sai duy nhất đó có tiếng nói nặng gấp 100 lần tổng cả 99 điểm đúng cộng lại**! Kết quả tư thế camera bị kéo lệch hoàn toàn.
- **Cách Huber và Cauchy cứu nguy (IRLS — Bình phương tối thiểu lặp có trọng số):**
  - **Huber ($\delta = 1{,}345\sigma$):** Với sai số nhỏ ($\le 1{,}345\sigma$), giữ nguyên bình phương để tối ưu mượt và chính xác. Khi sai số vượt ngưỡng (outlier), chuyển sang hàm tuyến tính → trọng số tự động giảm xuống $w(r) = \delta/|r|$ (điểm lệch $100\sigma$ bị giảm trọng số đi 74 lần!).
  - **Cauchy ($c = 2{,}385\sigma$):** Thậm chí mạnh tay hơn, trọng số $1/(1 + r^2/c^2)$ rơi về gần 0 hẳn khi $r$ rất lớn → "bịt miệng" hoàn toàn các outlier điên rồ (ví dụ đóng vòng lặp SLAM bị nhận nhầm 2 hành lang giống nhau).
  - *Lưu ý sống còn:* Các hằng số $\delta = 1{,}345$ và $c = 2{,}385$ chỉ đúng khi bạn đã **chuẩn hóa phần dư $r/\sigma$** (chia cho độ lệch chuẩn nhiễu pixel, ví dụ $\sigma = 1{,}5\text{ px}$).

### 5.2. RANSAC: Khi outlier chiếm tới 50% dữ liệu

Hàm Huber/Cauchy chỉ giúp khi khởi tạo đã khá gần đúng. Nếu 50% cặp điểm ghép giữa 2 khung hình camera là rác, ta phải dùng **RANSAC** trước rồi mới chạy tối ưu phi tuyến sau!

![RANSAC loại outlier trong ghép ảnh và số vòng lặp N](images/op-real-ransac-homography.svg)

- **Ý tưởng cực kỳ thông minh:** Thay vì dùng tất cả 500 cặp điểm cùng lúc, chỉ bốc ngẫu nhiên **số cặp tối thiểu $s$** đủ để dựng mô hình (ví dụ $s = 4$ cặp cho Homography ghép ảnh phẳng), rồi đếm xem có bao nhiêu cặp trong 500 cặp còn lại **đồng thuận (inlier)** với mô hình đó. Lặp lại $N$ lần và giữ mô hình có đông inlier nhất!
- **Nhìn con số bùng nổ từ công thức $N = \frac{\ln(1-p)}{\ln(1-w^s)}$ (với độ tin cậy $p = 99\%$):**
  - Nếu tỉ lệ điểm đúng là $w = 80\%$, tìm Homography ($s = 4$) chỉ cần **9 vòng lặp** (chưa tới 0,1 ms).
  - Nhưng nếu môi trường khó khiến một nửa điểm ghép bị sai ($w = 50\%$):
    - Khớp đường thẳng LiDAR ($s = 2$) cần **17 vòng**.
    - Khớp Homography ($s = 4$) vọt lên **72 vòng**.
    - Khớp Ma trận cơ bản Fundamental Matrix ($s = 8$) bùng nổ lên tới **1 177 vòng**!
  - **Bài học thực chiến:** Luôn chọn **bộ giải tối thiểu (minimal solver)** có $s$ nhỏ nhất có thể (dùng Essential Matrix 5 điểm khi đã hiệu chuẩn camera thay vì Fundamental 8 điểm sẽ giảm số vòng lặp từ 1 177 xuống còn 146 — **nhanh gấp 8 lần**!).

---

## 6. Giải phương trình $f(x) = 0$: Tìm thời điểm va chạm và góc khớp robot

Khi nào robot cần giải $f(x) = 0$?
- **Phát hiện va chạm liên tục (Continuous Collision Detection):** Tìm đúng thời điểm $t^\ast \in [0, 1]$ mà khoảng cách giữa thân robot và góc tường bằng 0.
- **Khử méo ảnh ống kính (Undistortion):** Biết tọa độ điểm ảnh bị méo $r_d$, cần tìm bán kính thật $r$ từ phương trình đa thức $r(1 + k_1 r^2 + k_2 r^4) - r_d = 0$.
- **Động học ngược (Inverse Kinematics):** Tìm góc khớp $\theta$ để đầu kẹp cánh tay chạm đúng điểm mục tiêu.

![Giải phương trình f(x)=0: Chia đôi vs Newton](images/op-real-root-finding.svg)

Hãy so sánh tốc độ trong hình trên khi tính $\sqrt{2}$ (giải $x^2 - 2 = 0$):
- **Chia đôi (Bisection):** Luôn giữ khoảng $[a, b]$ đổi dấu ($f(a)f(b) < 0$), mỗi bước cắt đôi khoảng. Để đạt 16 chữ số thập phân của `double` ($10^{-16}$), cần khoảng **53 bước** — chậm nhưng **không bao giờ phân kỳ**.
- **Newton ($x_{k+1} = x_k - f(x_k)/f'(x_k)$):** Thay đường cong bằng tiếp tuyến và nhảy thẳng vào giao điểm với trục hoành. Số chữ số đúng **nhân đôi sau mỗi bước**:
  - $x_0 = 1$ (0 chữ số) → $x_1 = 1{,}5$ (1 chữ số) → $x_2 = 1{,}4167$ (2 chữ số) → $x_3 = 1{,}414216$ (5 chữ số) → $x_4 = 1{,}41421356237$ (11 chữ số) → bước 5 đạt trọn 16 chữ số!
  - Nhược điểm: Nếu gặp chỗ $f'(x) \approx 0$ (đường cong nằm ngang), tiếp tuyến bắn nghiệm ra tận vô cực!
- **Cát tuyến (Secant):** Khi không có công thức đạo hàm $f'$, dùng 2 điểm gần nhất nối thành đường thẳng thay tiếp tuyến (hội tụ bậc tỉ lệ vàng $1{,}618$).
- **Brent (`scipy.optimize.brentq`):** **Lựa chọn mặc định tốt nhất cho 1 biến** — vừa giữ khung đổi dấu an toàn như Chia đôi, vừa tranh thủ nội suy nhanh như Cát tuyến/Newton.

---

## 7. Số dấu phẩy động (IEEE 754): Khi phép cộng trong máy tính nói dối bạn

Trên giấy toán học, $0{,}1 + 0{,}2 = 0{,}3$ và $(a + b) - a = b$. Nhưng trong vi điều khiển STM32 hay GPU NVIDIA, số thực được nén vào **hữu hạn bit** gồm 3 phần: **Dấu (Sign)**, **Số mũ (Exponent — quyết định dải rộng)** và **Phần trị (Mantissa — quyết định độ mịn)**.

![Số dấu phẩy động IEEE 754 và Gauge Freedom trong SLAM](images/op-real-float-precision.svg)

### 7.1. Bốn kiểu số và ứng dụng thực tế
- **`float64` (`double`, 64 bit, $\epsilon \approx 2{,}22 \cdot 10^{-16}$):** ~15–17 chữ số thập phân chính xác. **Bắt buộc dùng cho SLAM, Kalman Filter, tọa độ GPS toàn cầu và giải hệ tuyến tính lớn.**
- **`float32` (`float`, 32 bit, $\epsilon \approx 1{,}19 \cdot 10^{-7}$):** Chỉ có **~7 chữ số thập phân**!
  - **Thảm họa GPS trên `float32` (xem nửa trái hình trên):** Tọa độ UTM của robot ngoài trời cỡ $X = 5\,000\,000\text{ m}$. Ở tầm lớn này, khoảng cách giữa 2 số `float32` liền kề nhau là $5\cdot 10^6 \times 1{,}19\cdot 10^{-7} \approx 0{,}5\text{ m}$! Nếu robot nhích lên $10\text{ cm}$ mỗi khung hình, phép cộng `5000000.0f + 0.1f` sẽ **làm tròn về y hệt `5000000.0f`** → robot đứng yên trên bản đồ rồi nhảy cóc nửa mét một lần!
  - *Cách sửa:* Luôn trừ đi một gốc địa phương (Local Origin, ví dụ điểm xuất phát của robot) ngay khi đọc GPS để tọa độ chỉ quanh vài trăm mét, hoặc dùng `double`.
- **`float16` vs `bfloat16` (16 bit trong AI/GPU):**
  - `float16` chỉ có 5 bit mũ → số lớn nhất là **65 504**. Khi tính gradient trong mạng nơ-ron, rất dễ bị tràn thành `Inf` (overflow) hoặc tụt về `0` (underflow) nếu không dùng *loss scaling*.
  - `bfloat16` (Google Brain thiết kế cho TPU/GPU AI) giữ nguyên **8 bit mũ** như `float32` (dải rộng tới $3{,}39 \cdot 10^{38}$ — không bao giờ tràn!) và chỉ cắt phần trị xuống 7 bit. Mạng nơ-ron rất "lì" với độ nhiễu làm tròn nhỏ nhưng rất sợ tràn số, nên `bfloat16` là vũ khí thống trị khi huấn luyện LLM!

### 7.2. Bốn quy tắc phòng thủ khi viết code số học
1. **Không bao giờ viết `a == b` với số thực:** Dùng đồng thời ngưỡng tương đối và tuyệt đối $\lvert a - b\rvert \le \max(\epsilon_{rel}\max(\lvert a\rvert, \lvert b\rvert), \epsilon_{abs})$ (trong Python là `math.isclose`, `np.allclose`).
2. **Tránh triệt tiêu thảm họa (Catastrophic Cancellation):** Trừ hai số rất lớn gần bằng nhau (ví dụ tính phương sai $\frac{1}{N}\sum x_i^2 - \bar{x}^2$) sẽ xóa sạch các chữ số có nghĩa ở đầu, chỉ còn lại rác làm tròn!
   - Dùng `math.log1p(x)` cho $\ln(1+x)$, `math.expm1(x)` cho $e^x - 1$, `math.hypot(x, y)` cho $\sqrt{x^2 + y^2}$ (tránh tràn khi $x, y$ lớn).
3. **Thủ thuật Log-Sum-Exp trong Softmax / Particle Filter:** Khi tính $\ln\sum_i e^{z_i}$ với $z_i = 1000$, $e^{1000}$ nổ ngay `Inf`! Hãy trừ giá trị lớn nhất $m = \max_i z_i$ trước: $m + \ln\sum_i e^{z_i - m}$.
4. **Cộng dồn hàng triệu mẫu (Odometry / Tích phân IMU):** Cộng số nhỏ vào tổng đang rất lớn sẽ dần nuốt mất số nhỏ → dùng **tổng Kahan** hoặc `math.fsum` để bù phần bị làm tròn sau mỗi phép cộng.

---

## 8. Những lỗi tối ưu hay gặp nhất trên Robot (Và cách bắt bệnh ngay)

| Lỗi trong thực chiến | Triệu chứng trên Robot / Solver | Cách khắc phục triệt để |
|---|---|---|
| **Không chuẩn hóa biến** | Trộn tọa độ milimét ($10\,000$), góc radian ($0{,}01$) và pixel ($1000$) làm số điều kiện $\kappa > 10^8$ → GD/LM chạy dích dắc không hội tụ. | Chia mọi phần dư cho độ lệch chuẩn $\sigma$ và đưa các biến về cùng thang cỡ $O(1)$. |
| **Sai dấu hoặc sai công thức Jacobian** | LM liên tục tăng $\lambda \to \infty$ và từ chối mọi bước cập nhật (hàm lỗi không chịu giảm dù khởi tạo rất tốt!). | Luôn viết unit test kiểm tra Jacobian giải tích bằng **sai phân trung tâm** $\frac{f(x+h)-f(x-h)}{2h}$ với $h \approx 10^{-6}$ trước khi chạy solver. |
| **Áp dụng Huber/Cauchy lên phần dư chưa chia $\sigma$** | Với sai số mét ($\sigma = 0{,}02\text{ m}$), mọi điểm đều nhỏ hơn $\delta = 1{,}345$ → hàm Huber mất tác dụng hoàn toàn (biến thành bình phương thường!). | Luôn làm trắng phần dư $\tilde{r} = \Sigma^{-1/2} r$ trước khi đưa vào hàm bền vững $\rho(\cdot)$. |
| **Gauge Freedom trong SLAM** (xem nửa phải hình trên) | Bản đồ SLAM chỉ có các phép đo tương đối giữa các tư thế → cả bản đồ dịch chuyển hoặc xoay tự do không làm thay đổi hàm lỗi → ma trận $J^T J$ bị suy biến! | **Ghim chặt (fix)** pose đầu tiên $x_0 = (0,0,0)$ hoặc thêm ràng buộc prior GPS/IMU. |
| **Quên kiểm tra trạng thái kết thúc của solver** | Solver chạy hết `max_iterations = 50` rồi thoát ra ở giữa dốc, code vẫn lấy nghiệm rác đó đẩy vào bộ điều khiển lái robot! | Luôn đọc cờ `termination_type` (`CONVERGENCE` vs `NO_CONVERGENCE`) và có phương án dự phòng khi không hội tụ. |

---

## Tóm lại một câu cho mỗi chương

1. **Điều kiện tối ưu:** Đáy tự do cần $\nabla f = 0, H \succeq 0$; khi đụng biên an toàn $g(x) \le 0$, điều kiện KKT giữ cân bằng giữa lực kéo về đích và phản lực tường ($\mu g = 0$).
2. **Phương pháp lặp:** GD/Momentum/Adam cho bài toán hàng triệu biến; Gauss–Newton và Levenberg–Marquardt là tiêu chuẩn vàng cho bình phương tối thiểu phi tuyến trong SLAM & Vision.
3. **Chọn bước:** Bước vượt quá $2/L$ sẽ phân kỳ; Armijo cắt đôi bước khi vọt lố, còn LM tự tăng/giảm $\lambda$ để chuyển nhịp giữa an toàn (GD) và tốc độ (Gauss–Newton).
4. **Bình phương tối thiểu phi tuyến:** Tuyến tính hóa lặp bằng Jacobian $J$, cập nhật phép quay trên đa tạp $\oplus$, và nhận miễn phí ma trận hiệp phương sai $\Sigma_{\hat{x}} \approx (J^T W J)^{-1}$ khi hội tụ.
5. **Chống outlier:** Huber/Cauchy hạ trọng số các điểm lệch lớn (sau khi đã chia $\sigma$), còn RANSAC lọc sạch tập dữ liệu nhiễu nặng bằng cách bốc mẫu tối thiểu $s$ lặp $N$ lần.
6. **Giải phương trình:** Chia đôi chậm nhưng bất tử, Newton nhân đôi số chữ số đúng mỗi bước, và Brent kết hợp ưu điểm cả hai làm lựa chọn mặc định cho 1 biến.
7. **Số dấu phẩy động:** Đừng để tọa độ lớn trên `float32` nuốt mất bước nhỏ, dùng `bfloat16` chống tràn khi train AI, và dùng `log1p`/`hypot`/Log-Sum-Exp/Kahan để tránh mất chính xác.
8. **Lỗi hay gặp:** Luôn chuẩn hóa theo $\sigma$, kiểm tra Jacobian bằng sai phân trung tâm, ghim gốc chống Gauge Freedom và kiểm tra cờ hội tụ của solver.
