# 08. Hình học 3D, phép quay và camera — Hiểu sâu qua thế giới thực (Robot tự hành, Drone, SLAM & Computer Vision)

> **Tài liệu đồng hành cùng:** [08-hinh-hoc-3d.md](../08-hinh-hoc-3d.md) (bản tóm tắt công thức để tra cứu nhanh).
>
> **Cách đọc hiệu quả:** Hãy tưởng tượng xuyên suốt tài liệu này có **một robot tự hành trong nhà kho** và **một chiếc drone khảo sát** mang theo **Stereo Camera**, **LiDAR 3D** và **IMU**. Mọi ma trận $T$, quaternion $q$, ánh xạ mũ $\mathrm{Exp}(\phi)$ hay ma trận chiếu $K$ đều là các phép tính đang chạy liên tục 30–200 lần mỗi giây để robot biết vật cản ở đâu, camera đang nhìn hướng nào và khoảng cách tới mục tiêu là bao nhiêu mét.
>
> **Quy ước xuyên suốt:** $T_{AB}$ biến đổi tọa độ một điểm viết trong hệ trục $B$ sang hệ trục $A$ ($p_A = T_{AB} p_B$), đồng bộ hoàn toàn với hai giáo trình SLAM & Nav2 và Computer Vision.

---

## 1. Biến đổi vật rắn: Chuỗi hệ tọa độ (TF Tree) trên Robot

Trong thế giới thực, một thùng hàng đứng yên trên sàn kho chỉ có **một vị trí vật lý duy nhất**, nhưng mỗi bộ phận trên robot lại "thấy" nó ở một tọa độ khác nhau: LiDAR đo từ đỉnh đầu robot, camera nhìn từ mũi robot, còn bản đồ kho lại tính từ góc cửa ra vào.

$$
T_{AB} = \begin{bmatrix} R_{AB} & t_{AB} \\ 0 & 1 \end{bmatrix}, \qquad p_A = R_{AB}p_B + t_{AB}
$$

![Biến đổi tọa độ giữa hai frame](../images/ge-frames.svg)

![Chuỗi biến đổi TF, điểm vs hướng và nghịch đảo trên Robot](images/ge-real-tf-chain.svg)

### 1.1. Ghép chuỗi biến đổi $T_{AC} = T_{AB} T_{BC}$ — "Quy tắc triệt tiêu chỉ số giữa"
- **Tình huống thực tế:** Robot đang đứng ở vị trí $(3{,}0\text{ m}; 2{,}0\text{ m})$ trên bản đồ kho (`map`), mũi quay góc $\theta = 30^\circ$. Trên thân robot (`base_link`), cảm biến LiDAR gắn lệch về phía trước $0{,}25\text{ m}$. Tia laser bắn trúng một thùng hàng ở tọa độ $p_{\text{lidar}} = (2{,}0;\ 0{,}5)\text{ m}$.
- Để vẽ thùng hàng đó lên bản đồ kho (`map`), ROS 2 TF2 chỉ việc nhân nối tiếp các ma trận:
  $$p_{\text{map}} = T_{\text{map\_base}} \cdot T_{\text{base\_lidar}} \cdot p_{\text{lidar}}$$
- **Mẹo kiểm tra không bao giờ nhân ngược:** Hai chỉ số kề nhau phải khớp hệt nhau (`base` triệt tiêu `base`, `lidar` triệt tiêu `lidar`) giống như rút gọn phân số!

### 1.2. Nghịch đảo $T_{BA} = T_{AB}^{-1}$ và Pose tương đối $T_{12} = T_{W1}^{-1} T_{W2}$
- **Nghịch đảo không cần `inv()` chậm chạp:** Vì ma trận quay $R_{AB}$ là trực giao ($R_{AB}^{-1} = R_{AB}^T$), ta đảo chiều biến đổi ngay lập tức:
  $$R_{BA} = R_{AB}^T, \qquad t_{BA} = -R_{AB}^T t_{AB}$$
  *(Chú ý dấu trừ và nhân $R_{AB}^T$ ở $t_{BA}$: nếu robot đứng tại $(3\text{ m}, 0)$ và xoay mặt hướng Bắc, thì góc nhìn của robot thấy gốc bản đồ $(0, 0)$ nằm bên **phải** chứ không phải phía sau!)*
- **Pose tương đối $T_{12} = T_{W1}^{-1} T_{W2}$:** Nếu hệ thống định vị báo lúc $t_1$ robot ở $T_{W1}$ và sau $0{,}1\text{ s}$ ở $T_{W2}$, thì $T_{12}$ cho biết **robot đã tiến thêm bao nhiêu mét và xoay bao nhiêu độ tính trong hệ trục của chính nó** — đây chính là phép đo Odometry trong SLAM.

### 1.3. Điểm (Point) vs Vector hướng (Direction) và SE(2)
- **Điểm vị trí** $p = [x, y, z, 1]^T$: Nếu robot dịch sang phải $5\text{ m}$, tọa độ thùng hàng cũng dịch theo → chịu cả quay $R$ và tịnh tiến $t$.
- **Vector hướng** (như vận tốc gió, vector pháp tuyến mặt tường, vector trọng lực) $v = [v_x, v_y, v_z, 0]^T$: Dù bạn đứng ở đầu kho hay cuối kho, hướng Bắc vẫn là hướng Bắc → chỉ chịu phép quay $R$, **không** cộng $t$.
- **SE(2) cho robot chạy mặt phẳng:** Khi robot chỉ chạy trên sàn phẳng (2D), ma trận $3 \times 3$ thu gọn thành quay quanh trục $z$ góc $\theta$ (ngược chiều kim đồng hồ nhìn từ trên xuống là dương):
  $$x_A = x_B\cos\theta - y_B\sin\theta + t_x, \qquad y_A = x_B\sin\theta + y_B\cos\theta + t_y$$

---

## 2. Biểu diễn phép quay: Vì sao Drone ghét Euler và yêu Quaternion?

Một phép quay 3D thực chất chỉ có **3 bậc tự do** (Roll, Pitch, Yaw), nhưng lại không tồn tại một cách biểu diễn 3 tham số nào vừa trơn tru vừa không bị suy biến ở mọi góc. Vì thế kỹ sư phải biết chọn đúng "vũ khí" cho từng việc:

| Biểu diễn | Số tham số | Dùng khi nào trong Robot / Drone? |
|---|---|---|
| **Ma trận $R$** | 9 | Xoay điểm 3D trực tiếp ($Rp$), tính toán hình học trong công thức. |
| **Euler / RPY** | 3 | Hiển thị lên màn hình cho con người đọc ("Drone đang nghiêng pitch $12^\circ$, yaw $45^\circ$"). |
| **Trục–góc $\phi = \theta u$** | 3 | Làm biến tối ưu trong SLAM / Bundle Adjustment (tối thiểu 3 biến, không ràng buộc thừa). |
| **Quaternion đơn vị $q$** | 4 | Lưu trữ tư thế trong ROS 2, tích phân IMU 200 Hz, nội suy chuyển động mượt (Slerp). |

![Drone REP-103, bẫy Gimbal Lock và Quaternion Slerp](images/ge-real-rotation-gimbal.svg)

### 2.1. Gimbal Lock — Cơn ác mộng của Drone nhào lộn
- Theo chuẩn **REP-103** của ROS, phép quay RPY được ghép theo thứ tự $R = R_z(\psi) R_y(\theta) R_x(\phi)$ (xoay Roll quanh X, Pitch quanh Y, Yaw quanh Z).
- Khi chiếc drone chúi mũi thẳng đứng lên trời hoặc xuống đất (**Pitch $\theta = \pm 90^\circ$**), trục Roll và trục Yaw bị xoay vào **trùng khít nhau thành một đường thẳng**!
- Lúc này drone mất đi 1 bậc tự do biểu diễn (Gimbal Lock): bộ điều khiển PID đọc góc Euler sẽ thấy Roll và Yaw nhảy vọt $180^\circ$ chỉ vì một rung động $0{,}1^\circ$, dễ làm drone lật nhào.

### 2.2. Công thức Rodrigues, Ma trận $[a]_\times$ và Quaternion Hamilton
- **Trục–góc $\to R$ (Rodrigues):** Xoay quanh trục đơn vị $u$ một góc $\theta$ (rad):
  $$R = I + \sin\theta [u]_\times + (1 - \cos\theta)[u]_\times^2$$
  Trong đó $[a]_\times$ là ma trận phản đối xứng sao cho $[a]_\times b = a \times b$. Ngược lại, từ $R$ rút ra góc quay tổng cộng bằng $\theta = \arccos\frac{\mathrm{tr}(R) - 1}{2}$.
- **Quaternion đơn vị $q = (q_w, q_v)$:** Lưu nửa góc quay: $q_w = \cos(\theta/2)$, $q_v = u\sin(\theta/2)$.
  - **Ví dụ kiểm tra kinh điển (Yaw $90^\circ$ quanh trục Z):** $\theta/2 = 45^\circ \implies \cos 45^\circ = \sin 45^\circ \approx 0{,}7071$, nên $(x, y, z, w) = (0;\ 0;\ 0{,}7071;\ 0{,}7071)$.
  - **Nghịch đảo siêu rẻ:** Chỉ cần đổi dấu phần ảo (liên hợp): $q^{-1} = q^* = (q_w, -q_v)$.
  - **Đặc tính phủ kép ($q$ và $-q$ là MỘT phép quay):** Khi nội suy Slerp giữa $q_1$ và $q_2$, nếu tích vô hướng $q_1 \cdot q_2 < 0$, góc giữa chúng đang là cung dài ($> 180^\circ$). Phải đổi dấu $-q_2$ trước khi Slerp, nếu không cánh tay robot sẽ quay lộn một vòng $350^\circ$ thay vì nhích nhẹ $10^\circ$!
- **Bẫy thứ tự lưu trữ giữa các thư viện:**
  - **ROS message, SciPy, `Eigen::Quaterniond::coeffs()`:** lưu `(x, y, z, w)`.
  - **Hàm tạo `Eigen::Quaterniond(w, x, y, z)`, Ceres Solver:** truyền `(w, x, y, z)`.
  - Luôn test thử với Yaw $90^\circ$ trước khi nối hai thư viện lại với nhau!

---

## 3. Nhóm Lie SO(3), SE(3): Tại sao không thể cộng thẳng hai ma trận quay?

Nếu robot đang ở tư thế $R$ và bộ tối ưu SLAM muốn nhích nó thêm một góc nhỏ $\delta$, bạn **không thể** viết $R + \Delta R$ vì tổng của hai ma trận quay **không còn là ma trận quay** ($R^T R \neq I$, hình hộp sẽ bị méo!). Tập tất cả các ma trận quay 3D hợp lệ không phải không gian phẳng $\mathbb{R}^9$ mà là một **mặt cong trơn (đa tạp — manifold)** gọi là nhóm Lie $SO(3)$.

![Không gian tiếp tuyến và ánh xạ mũ](../images/ge-manifold.svg)

![Nhiễu phải (body frame) vs Nhiễu trái (world frame) trên Drone](images/ge-real-lie-se3.svg)

### 3.1. Không gian tiếp tuyến, $\mathrm{Exp}$ và $\mathrm{Log}$ — "Bản đồ phẳng đặt lên quả địa cầu"
- Hãy tưởng tượng $SO(3)$ như bề mặt quả địa cầu, còn **không gian tiếp tuyến** $\mathfrak{so}(3)$ (tương đương $\mathbb{R}^3$) là tờ bản đồ phẳng đặt tiếp xúc tại vị trí hiện tại.
- Trên tờ bản đồ phẳng đó, các vector góc nhỏ $\phi = \theta u \in \mathbb{R}^3$ có thể cộng trừ thoải mái!
- **Ánh xạ mũ $\mathrm{Exp}(\phi)$** (chính là công thức Rodrigues) "cuộn" vector phẳng $\phi$ lên lại mặt cong $SO(3)$ thành ma trận quay chuẩn:
  $$\mathrm{Exp}(\phi) = I + \frac{\sin\theta}{\theta}[\phi]_\times + \frac{1-\cos\theta}{\theta^2}[\phi]_\times^2$$
  Khi góc rất nhỏ (ví dụ $\theta = 0{,}01\text{ rad} \approx 0{,}57^\circ$ trong 1 bước IMU $5\text{ ms}$): $\mathrm{Exp}(\phi) \approx I + [\phi]_\times$.
- **Toán tử cộng/trừ trên đa tạp ($\boxplus, \boxminus$):**
  - Cập nhật tư thế: $R \boxplus \delta = R \cdot \mathrm{Exp}(\delta)$ (luôn giữ tuyệt đối $R^T R = I$).
  - Đo sai lệch 3 chiều giữa hai tư thế: $R_1 \boxminus R_2 = \mathrm{Log}(R_2^T R_1) \in \mathbb{R}^3$ (cho biết cần xoay quanh trục nào, bao nhiêu rad để từ $R_2$ tới $R_1$).

### 3.2. Động học quay $\dot{R} = R[\omega]_\times$, Nhiễu phải vs Nhiễu trái và Adjoint
- **Con quay IMU gắn trên thân drone** đo vận tốc góc $\omega$ trong **hệ thân (body frame)**. Vì thế tích phân tư thế sau bước thời gian $\Delta t = 5\text{ ms}$ (200 Hz) luôn là **nhân bên phải**:
  $$R(t + \Delta t) = R(t) \cdot \mathrm{Exp}(\omega \Delta t)$$
- **Nhiễu phải ($R \cdot \mathrm{Exp}(\delta)$):** Xoay lệch một góc nhỏ $\delta$ quanh **trục thân của robot** (dùng cho IMU, ESKF, hầu hết bộ giải SLAM).
- **Nhiễu trái ($\mathrm{Exp}(\delta) \cdot R$):** Xoay lệch một góc nhỏ $\delta$ quanh **trục cố định của thế giới** (ví dụ sai số góc Yaw toàn cục quanh trục $Z_{\text{world}}$).
- **Adjoint chuyển đổi qua lại:** $R \cdot \mathrm{Exp}(\delta_{\text{body}}) = \mathrm{Exp}(R\,\delta_{\text{body}}) \cdot R$. Nghĩa là xoay $\delta$ trong hệ thân tương đương với xoay vector $R\delta$ trong hệ thế giới!
- **Jacobian cực kỳ gọn khi tối ưu:** Với nhiễu phải, đạo hàm của điểm đã xoay $Rp$ theo $\delta$ là $-R[p]_\times$ (còn nhiễu trái là $-[Rp]_\times$). **Quy tắc vàng:** Trong cùng một bộ lọc hoặc đồ thị tối ưu, chọn một quy ước (trái hoặc phải) và giữ nhất quán từ đầu đến cuối; cũng cần kiểm tra xem thư viện xếp thứ tự 6 biến $SE(3)$ là `(tịnh tiến, quay)` (như Sophus) hay `(quay, tịnh tiến)` (như GTSAM).

---

## 4. Camera lỗ kim & Méo ống kính: Đưa thế giới 3D lên lưới Pixel

Camera không đo khoảng cách — nó đo **hướng của tia sáng** đập vào cảm biến CMOS (ví dụ $1280 \times 720\text{ px}$). Mô hình lỗ kim (pinhole) thực chất chỉ là **định lý tam giác đồng dạng** lớp 8 viết dưới dạng ma trận $K$:

![Mô hình camera lỗ kim](../images/ge-pinhole.svg)

$$
u = f_x\frac{X}{Z} + c_x, \qquad v = f_y\frac{Y}{Z} + c_y, \qquad K = \begin{bmatrix} f_x & 0 & c_x \\ 0 & f_y & c_y \\ 0 & 0 & 1 \end{bmatrix}
$$

![Chuyển đổi trục REP-103 sang Optical và mô hình méo ống kính](images/ge-real-camera-frames.svg)

### 4.1. Giải mã từng con số vật lý trong ma trận nội tham số $K$
- **Tiêu cự theo pixel $f_x = f_{\text{mm}} / \text{kích thước pixel}_{\text{mm}}$:** Giả sử ống kính có tiêu cự $f = 3{,}6\text{ mm}$ và mỗi ô pixel trên cảm biến rộng $5{,}14\ \mu\text{m}$ ($0{,}00514\text{ mm}$). Khi đó $f_x = 3{,}6 / 0{,}00514 \approx 700\text{ px}$.
- **Tâm quang học $(c_x, c_y)$:** Thường nằm gần tâm ảnh (ví dụ $(640, 360)$ với ảnh $1280 \times 720$), là nơi tia sáng đi thẳng dọc trục $Z$ đập vào cảm biến.
- **Góc nhìn ngang (HFOV):** Với $W = 1280\text{ px}$ và $f_x = 700\text{ px}$:
  $$\mathrm{HFOV} = 2\arctan\frac{1280}{2 \times 700} \approx 84{,}9^\circ$$
- **Chiếu ngược (Back-projection):** Biết tọa độ pixel $(u, v)$ và độ sâu $Z$ (từ stereo hoặc RGB-D), ta khôi phục ngay vị trí 3D: $X = (u - c_x)Z/f_x$, $Y = (v - c_y)Z/f_y$. Nếu không biết $Z$, một pixel chỉ cho ta **một tia sáng** đi ra vô tận.

### 4.2. Cái bẫy số 1 khi nối Camera vào ROS TF: Optical Frame vs REP-103
- **Thân robot (REP-103):** $X$ tiến về phía trước, $Y$ sang trái, $Z$ hướng lên trời.
- **Frame quang học camera (Optical):** $Z$ nhìn về phía trước, $X$ sang phải (theo cột ảnh $u$), $Y$ hướng xuống dưới (theo hàng ảnh $v$).
- **Ví dụ số:** Một thùng hàng nằm trước mũi camera $4{,}0\text{ m}$, lệch sang trái $0{,}5\text{ m}$, cao hơn tâm camera $0{,}2\text{ m}$:
  - Trong REP-103: $(4{,}0;\ +0{,}5;\ +0{,}2)\text{ m}$.
  - Trong Optical: $(X = -0{,}5;\ Y = -0{,}2;\ Z = 4{,}0)\text{ m}$.
  - Chiếu lên ảnh ($f_x = f_y = 700$, $c_x = 640$, $c_y = 360$):
    $$u = 700 \times \frac{-0{,}5}{4{,}0} + 640 = 552{,}5\text{ px}, \qquad v = 700 \times \frac{-0{,}2}{4{,}0} + 360 = 325{,}0\text{ px}$$
  Quên phép xoay cố định giữa `camera_link` và `camera_optical_frame` sẽ khiến đám mây điểm RGB-D bị lật ngang nằm dọc dưới sàn trong RViz!

### 4.3. Méo ống kính xuyên tâm, tiếp tuyến và Fisheye
- Ống kính thật là thấu kính cong nên đường thẳng ngoài đời (cạnh tường, khung cửa) bị bẻ cong trên ảnh:
  - **Méo xuyên tâm (Radial):** $x_d = x(1 + k_1 r^2 + k_2 r^4 + k_3 r^6)$ với $x = X/Z, y = Y/Z, r^2 = x^2 + y^2$. $k_1 < 0$ gây **méo thùng (barrel)** hay gặp ở camera góc rộng; $k_1 > 0$ gây **méo gối (pincushion)**.
  - **Méo tiếp tuyến (Tangential, $p_1, p_2$):** Do thấu kính lắp hơi lệch không song song tuyệt đối với mặt cảm biến.
- **Ống kính mắt cá (Fisheye, HFOV $> 120^\circ$ trên drone/robot):** Mô hình lỗ kim tính $r = \tan\theta$, khi góc nhìn tiến tới $90^\circ$ thì $\tan\theta \to \infty$ làm đa thức $(k_1, k_2, k_3)$ mất kiểm soát ở mép ảnh. Mô hình **Kannala–Brandt (Fisheye đẳng cự)** chuyển sang góc $\theta = \arctan(r)$ và đặt bán kính ảnh tỉ lệ trực tiếp với $\theta_d = \theta(1 + k_1\theta^2 + \dots)$, xử lý mượt ngay cả góc nhìn $180^\circ$!

---

## 5. Hai góc nhìn (Two-View Geometry): Khôi phục chuyển động 3D từ hai bức ảnh

Khi robot chỉ có **một camera đơn** di chuyển từ vị trí $C_1$ sang $C_2$, làm sao nó biết mình vừa đi hướng nào và xoay bao nhiêu độ chỉ từ việc khớp các điểm đặc trưng (ORB, SIFT, SuperPoint) giữa hai bức ảnh?

![Hình học epipolar](../images/ge-epipolar.svg)

![Kiểm tra Cheirality của ma trận Essential và chọn mô hình H vs E/F](images/ge-real-two-view-cheirality.svg)

### 5.1. Ràng buộc đồng phẳng và bảng 5 mô hình hình học hai góc nhìn
Khi cả hai camera $C_1, C_2$ cùng nhìn một điểm 3D $X$, hai tia nhìn và đường nối tâm $t$ bắt buộc cùng nằm trên một mặt phẳng (mặt phẳng epipolar). Biểu thức đồng phẳng đó cho ra phương trình $x_2^T E x_1 = 0$ với **Ma trận bản chất** $E = [t]_\times R$.

| Mô hình | Dùng khi nào trong thực chiến? | Bậc tự do | Số cặp điểm tối thiểu |
|---|---|---|---|
| **Homography $H$** | Nhìn **mặt phẳng** (sàn kho, bảng hiệu) hoặc camera **chỉ quay tại chỗ ($t=0$)** | 8 | 4 cặp 2D–2D |
| **Fundamental $F$** | Hai ảnh từ camera **chưa biết $K$** (chưa hiệu chuẩn) | 7 | 7 (tuyến tính: 8) |
| **Essential $E$** | Camera **đã hiệu chuẩn $K$**, di chuyển tịnh tiến qua cảnh 3D | 5 | 5 cặp 2D–2D |
| **PnP (Perspective-n-Point)** | Đã có bản đồ điểm 3D, cần tìm pose 6-DOF của ảnh mới | 6 | 3 (+1 để chọn nghiệm) |
| **Kabsch / Umeyama** | Khớp hai đám mây điểm 3D–3D đã biết cặp tương ứng (LiDAR / RGB-D) | 6 | 3 điểm không thẳng hàng |

### 5.2. Ba sự thật sống còn khi chạy Visual Odometry (VO)
1. **Bất định tỉ lệ (Scale Ambiguity) của camera đơn:** Nếu bạn phóng to cả căn phòng lên gấp 2 lần và cho robot đi xa gấp 2 lần, hai bức ảnh chụp ra **giống hệt nhau từng pixel**! Vì thế ma trận $E$ chỉ có 5 bậc tự do (3 góc quay + 2 góc hướng của $t$), **không thể biết độ dài thật $\lVert t\rVert$ là 10 cm hay 10 m** nếu không có Stereo, LiDAR hoặc IMU.
2. **Phân rã $E$ ra 4 cặp $(R, t)$ và kiểm tra Cheirality:** SVD trên $E$ cho 4 tổ hợp toán học hợp lệ ($R \in \{UWV^T, UW^TV^T\}$, $t = \pm u_3$). Nhưng chỉ có **đúng 1 tổ hợp** đặt điểm 3D tam giác hóa nằm **trước mặt cả hai camera** ($Z_1 > 0$ và $Z_2 > 0$). Ba nghiệm còn lại đặt điểm ở sau lưng ít nhất một camera (nghiệm ảo).
3. **Chọn mô hình $H$ hay $F/E$ (bí quyết của ORB-SLAM):**
   - Nếu drone bay nhìn thẳng xuống nền nhà phẳng ($n^T X = d$) hoặc camera chỉ đứng yên xoay đầu ($t = 0 \implies H = K' R K^{-1}$), thì $E = [t]_\times R = 0$ bị **suy biến hoàn toàn**!
   - Do đó khi khởi tạo, ORB-SLAM tính song song **cả $H$ lẫn $F$** bằng RANSAC rồi chấm điểm sai số chiếu lại để tự chọn mô hình phù hợp với cảnh.

### 5.3. Khớp hai đám mây điểm 3D–3D (Kabsch / Umeyama)
Khi đã có cặp điểm 3D tương ứng $\{p_i, q_i\}$ (ví dụ từ cảm biến RGB-D hoặc hai vòng lặp ICP), ta trừ trọng tâm $\bar{p}, \bar{q}$, lập ma trận hiệp phương sai chéo $M = \sum q_i p_i^T$, phân rã $M = U\Sigma V^T$, rồi:
$$R = U \cdot \mathrm{diag}\big(1,\ 1,\ \det(UV^T)\big) \cdot V^T, \qquad t = \bar{q} - R\bar{p}$$
Phần tử $\det(UV^T)$ ở giữa cực kỳ quan trọng: nó chặn không cho $R$ trở thành phép **soi gương** ($\det = -1$) khi đám mây điểm có nhiễu!

---

## 6. Độ sâu và tam giác hóa: Vì sao Stereo nhìn vật xa lại mờ độ sâu?

### 6.1. Tam giác hóa tuyến tính (DLT) và góc thị sai (Parallax)
Khi đã biết tư thế hai camera $P = K[R \mid t]$ và $P' = K'[R' \mid t']$, mỗi quan sát $(u, v)$ cho 2 phương trình tuyến tính theo điểm 3D thuần nhất $X \in \mathbb{R}^4$:
$$
\begin{bmatrix} u\,p_3^T - p_1^T \\ v\,p_3^T - p_2^T \\ u'\,p_3'^T - p_1'^T \\ v'\,p_3'^T - p_2'^T \end{bmatrix} X = 0
$$
Ta giải bằng SVD (lấy cột cuối của $V$, sau khi chuẩn hóa tọa độ ảnh), rồi tinh chỉnh thêm vài bước Gauss–Newton để cực tiểu sai số chiếu lại.

![Góc thị sai quyết định độ chính xác của tam giác hóa](../images/ge-triangulation.svg)

- **Bản chất vật lý của góc thị sai:** Nếu robot vừa mới nhích lên $2\text{ cm}$ mà đã đòi tam giác hóa một cột nhà cách $20\text{ m}$, góc thị sai chỉ là $\approx 0{,}06^\circ$! Hai tia nhìn gần như song song — chỉ cần lệch $0{,}5\text{ px}$, vùng bất định kéo dài cả chục mét. Vì thế các hệ VO / SLAM thực tế (như ORB-SLAM, VINS-Mono) **lọc bỏ mọi điểm có góc thị sai dưới $1^\circ\text{–}2^\circ$**, bất kể điểm đó đã xuất hiện trong bao nhiêu khung hình!

### 6.2. Stereo đã nắn (Rectified Stereo) và quy luật bình phương $Z^2$
Với camera Stereo đã nắn thẳng hai ảnh sao cho các đường epipolar nằm ngang trên cùng hàng $v$, bài toán tìm điểm tương ứng rút gọn từ tìm 2D xuống chỉ trượt ngang 1D để tìm **thị sai (disparity)** $d = u_L - u_R$ (pixel):

$$
Z = \frac{f B}{d}, \qquad \sigma_Z \approx \frac{Z^2}{f B}\sigma_d
$$

![Sai số độ sâu stereo theo khoảng cách và baseline](../images/ge-stereo.svg)

- **Con số thực chiến trên Stereo Camera phổ biến (ví dụ ZED / RealSense D435, $f = 700\text{ px}$, $B = 0{,}12\text{ m}$):**
  - **Dải tìm kiếm thị sai:** Muốn đo gần nhất $Z_{\min} = 0{,}5\text{ m} \implies d_{\max} = \frac{700 \times 0{,}12}{0{,}5} = 168\text{ px}$.
  - **Tại $Z = 5\text{ m}$:** Thị sai $d = 16{,}8\text{ px}$. Nếu thuật toán khớp sai $1\text{ px}$, độ sâu sai $\sigma_Z \approx \frac{25}{84} \approx \mathbf{0{,}30\text{ m}}$.
  - **Tại $Z = 10\text{ m}$ (khoảng cách gấp đôi):** Sai số tăng **gấp 4 lần** lên $\mathbf{1{,}19\text{ m}}$! Đó là lý do sai số tương đối $\sigma_Z / Z$ tăng tuyến tính theo khoảng cách.
  - **Đánh đổi khi chọn Baseline $B$:** Tăng $B$ gấp đôi (ví dụ từ $12\text{ cm}$ lên $24\text{ cm}$) giảm sai số đi một nửa, nhưng **vùng mù ở gần** tăng lên và góc nhìn hai mắt khác nhau nhiều hơn nên khó khớp điểm ở gần.
  - **Thị sai dưới pixel & kiểm tra trái–phải:** Nội suy parabol quanh cực trị giúp đạt $\sigma_d \approx 0{,}1\text{–}0{,}25\text{ px}$; còn kiểm tra nhất quán trái–phải (so sánh $d_L$ và $d_R$, loại bỏ nếu lệch $> 1\text{ px}$) giúp xóa sạch các pixel bị che khuất hoặc tường trắng trơn không có vân.

### 6.3. So sánh 5 công nghệ cảm biến độ sâu ngoài thực tế
| Cảm biến | Hoạt động tốt nhất ở đâu? | "Kẻ thù" vật lý |
|---|---|---|
| **Stereo thụ động** | Ngoài trời đủ sáng, cảnh giàu hoa văn (đường phố, nhà kho nhiều kệ) | Tường trắng trơn, trời tối |
| **Stereo chủ động (IR)** | Trong nhà thiếu sáng, tường trơn (chiếu lưới chấm hồng ngoại) | Nắng mặt trời trực tiếp át mất chấm IR |
| **Ánh sáng cấu trúc** | Tầm ngắn $0{,}5\text{–}4\text{ m}$ trong nhà (Kinect v1, quét 3D vật nhỏ) | Ngoài trời, nhiễu chéo khi 2 máy chiếu vào nhau |
| **ToF (Time of Flight)** | Đo pha ánh sáng gọn nhẹ, độ sâu dày đặc trong phòng | Phản xạ đa đường (góc tường), "điểm bay" ở mép vật, nhập nhằng pha khi xa |
| **LiDAR 3D** | Xe tự lái & robot ngoài trời tầm xa $30\text{–}150\text{ m}$, chính xác $\sim 2\text{ cm}$ | Thưa theo chiều dọc (16–64 tia), **xuyên qua kính** và bị vật đen hấp thụ |

---

## 7. Hiệu chuẩn và Bundle Adjustment: Tinh chỉnh toàn bộ bản đồ đến từng phần mười pixel

### 7.1. Bundle Adjustment (BA) — Tối ưu đồng thời Camera và Bản đồ 3D
Sau khi khởi tạo pose camera $\{T_i\}$ và điểm 3D $\{X_j\}$ bằng PnP và tam giác hóa, ta chiếu ngược mọi điểm 3D lên lại các bức ảnh đã nhìn thấy nó để tính **sai số chiếu lại (reprojection error)**:

$$
e_{ij} = x_{ij} - \pi\left(K_i,\ T_{C_iW} X_j\right), \qquad \min_{\{T_i\}, \{X_j\}} \sum_{i,j} \rho\left(e_{ij}^T\Sigma_{ij}^{-1}e_{ij}\right)
$$

![Cấu trúc thưa của hệ phương trình chuẩn trong bundle adjustment](../images/ge-ba-sparsity.svg)

![Hiệu chuẩn ChArUco và sai số chiếu lại trong Bundle Adjustment](images/ge-real-calib-ba.svg)

- **Vai trò của hàm mất mát bền $\rho$ (Huber / Cauchy):** Nếu bình phương thông thường, chỉ 1 cặp điểm khớp sai lệch $50\text{ px}$ sẽ tạo ra lực kéo $50^2 = 2500$ làm hỏng cả khung hình. Hàm Huber chuyển sang tăng tuyến tính khi lỗi lớn, giúp **bỏ qua cặp khớp sai (outlier)** một cách êm ái.
- **Phần bù Schur giúp chạy thời gian thực:** Với 100 camera ($600$ biến) và $10\,000$ điểm 3D ($30\,000$ biến), ma trận Hessian $30\,600 \times 30\,600$ có khối điểm là **đường chéo khối $3 \times 3$** (vì các điểm 3D không nối trực tiếp với nhau). Khử khối điểm bằng phần bù Schur rút bài toán xuống hệ đặc chỉ **$600 \times 600$** — giải trong vài mili-giây!
- **Khóa Gauge (Gauge Freedom):** Nếu bạn dịch cả bản đồ lẫn tất cả camera sang trái $5\text{ m}$, sai số chiếu lại không hề đổi! Do đó phải **khóa cố định pose camera đầu tiên** (6 bậc tự do; thêm khóa tỉ lệ = 7 bậc tự do nếu chỉ dùng 1 camera) để hệ không bị suy biến.
- **Chỉ hội tụ cục bộ:** BA giải bằng Gauss–Newton / Levenberg–Marquardt, nên **bắt buộc** phải có pose và điểm 3D khởi tạo tương đối đúng từ PnP + tam giác hóa.

### 7.2. Hiệu chuẩn nội tham số (Zhang) & Ngoại tham số (Cam–IMU / Cam–LiDAR)
- **Nội tham số ($K$ và hệ số méo):** Chụp **15–30 ảnh** bảng cờ vua hoặc ChArUco phẳng ở nhiều góc nghiêng khác nhau và **phải phủ kín cả 4 góc mép ảnh**.
  - Sai số chiếu lại RMS $< 0{,}3\text{–}0{,}5\text{ px}$ là đạt chuẩn.
  - **Bẫy kinh điển:** Nếu cả 30 ảnh đều để bảng cờ nằm giữa khung hình, RMS vẫn rất đẹp ($0{,}2\text{ px}$) nhưng hệ số méo $k_1, k_2$ ở mép ảnh bị **sai thảm hại**! Luôn kiểm chứng bằng cách chụp một ảnh mới có cạnh cửa/tường thẳng dài sát mép ảnh rồi nắn méo (undistort) bằng mắt thường.
- **Ngoại tham số (Camera–IMU, Camera–LiDAR):** Cũng là bài toán bình phương tối thiểu (như công cụ Kalibr). Để mọi trục đều quan sát được, khi quay dữ liệu hiệu chuẩn phải **lắc xoay đủ cả 3 trục Roll–Pitch–Yaw** và tịnh tiến theo 3 phương, đồng thời ước lượng luôn **độ lệch đồng hồ $\Delta t$** giữa các cảm biến!

---

## 8. Những cái bẫy thực chiến (Và hậu quả thật trên Robot)

| Cái bẫy trong code | Chuyện gì xảy ra trên thực tế? | Cách sửa đúng |
|---|---|---|
| Không ghi rõ chiều của ma trận $T$ | Nhân ngược chiều khiến vật cản phía trước robot lại hiện sau lưng. | Đặt tên tường minh `T_map_base`; kiểm tra hai chỉ số kề nhau phải khớp nhau. |
| Trộn thứ tự `(x,y,z,w)` và `(w,x,y,z)` | Drone hoặc camera bị xoay lệch $90^\circ\text{–}180^\circ$ ngay lúc khởi động. | Luôn viết unit test kiểm tra Yaw $90^\circ = (0; 0; 0{,}7071; 0{,}7071)$. |
| Nội suy từng phần tử của $R$ | Ma trận giữa đường bị méo (không còn trực giao), mô hình 3D co giãn kỳ dị. | Dùng **Slerp** trên quaternion (nhớ đổi dấu nếu $q_1 \cdot q_2 < 0$). |
| Quên frame quang học khi nối Camera vào TF | Ảnh/đám mây điểm RGB-D dựng đứng lên trời hoặc nằm ngang dưới sàn. | Gắn khớp tĩnh `camera_link → camera_optical_frame` ($Z$ nhìn, $X$ phải, $Y$ xuống). |
| Tính góc bằng `arccos` khi góc gần $0$ | Sai số dấu phẩy động làm đối số bằng $1{,}0000001 \implies$ trả về `NaN`, sập node! | Kẹp đối số vào $[-1, 1]$ hoặc dùng `atan2`. |
| Nhân $R$ hàng nghìn lần không chuẩn hóa | $R$ dần mất trực giao ($R^T R \neq I$), quỹ đạo bị giãn nở dần. | Chuẩn hóa lại quaternion sau mỗi bước, hoặc chiếu $R$ về $SO(3)$ bằng SVD. |
| Tam giác hóa điểm có thị sai quá nhỏ | Điểm 3D nhảy ra xa hàng trăm mét hoặc âm ($Z < 0$), làm nổ Bundle Adjustment. | Lọc theo **góc thị sai** ($> 1^\circ\text{–}2^\circ$), không lọc theo số khung hình. |
| Dùng mô hình đa thức cho ống kính Fisheye | Ảnh mép ngoài $>120^\circ$ bị cuộn ngược vô cực khi nắn méo. | Chuyển sang mô hình **Kannala–Brandt** (`cv::fisheye`). |
| Resize hoặc crop ảnh mà giữ nguyên $K$ | Toàn bộ PnP, Stereo và chiếu điểm 3D đều lệch vị trí! | Khi resize tỉ lệ $s$: nhân $f_x, f_y, c_x, c_y$ với $s$. Khi crop từ $(u_0, v_0)$: trừ $c_x, c_y$ đi $(u_0, v_0)$. |

---

## Tóm lại một câu cho mỗi chương

1. **Biến đổi vật rắn:** Nhân chuỗi $T_{AC} = T_{AB} T_{BC}$ khớp chỉ số giữa để đưa mọi cảm biến về cùng bản đồ; điểm chịu cả $R, t$ còn vector hướng chỉ chịu $R$.
2. **Biểu diễn phép quay:** Đọc bằng Euler, tối ưu bằng trục–góc, nhưng luôn lưu trữ và tích phân bằng **Quaternion đơn vị** để tránh Gimbal Lock.
3. **Nhóm Lie SO(3), SE(3):** Dùng $\mathrm{Exp}$/$\mathrm{Log}$ để cộng trừ góc nhỏ trên không gian tiếp tuyến phẳng rồi cuộn về đa tạp quay, và tuyệt đối không trộn nhiễu trái với nhiễu phải.
4. **Camera lỗ kim & méo:** Ma trận $K$ biến điểm 3D trong frame quang học ($Z$ tiến, $X$ phải, $Y$ xuống) thành pixel, và nhớ dùng mô hình Fisheye khi góc nhìn vượt $120^\circ$.
5. **Hai góc nhìn:** Chọn Homography $H$ khi cảnh phẳng hoặc quay thuần, chọn Essential $E$ khi tịnh tiến qua cảnh 3D rồi lọc 1/4 nghiệm bằng kiểm tra cheirality ($Z > 0$).
6. **Độ sâu & tam giác hóa:** Độ chính xác phụ thuộc góc thị sai; với Stereo, sai số độ sâu tăng theo bình phương khoảng cách ($\sigma_Z \propto Z^2 / fB$).
7. **Hiệu chuẩn & BA:** Hiệu chuẩn phải phủ kín 4 góc mép ảnh; Bundle Adjustment tối ưu đồng thời camera và điểm 3D trong thời gian thực nhờ hàm bền Huber và phần bù Schur.
8. **Lỗi hay gặp:** Ghi rõ chiều $T$, test Yaw $90^\circ$ cho quaternion, không quên frame quang học và luôn cập nhật $K$ khi đổi kích thước ảnh.
