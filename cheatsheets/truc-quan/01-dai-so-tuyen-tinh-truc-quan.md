# 01. Đại số tuyến tính — Hiểu sâu qua thế giới thực (Robot tự hành, SLAM & Computer Vision)

> **Tài liệu đồng hành cùng:** [01-dai-so-tuyen-tinh.md](../01-dai-so-tuyen-tinh.md) (bản tóm tắt công thức để tra cứu nhanh).
>
> **Cách đọc hiệu quả:** Hãy tưởng tượng xuyên suốt tài liệu này có **một robot tự hành** đang chạy trong nhà kho và hành lang, mang trên mình **LiDAR 3D**, **Stereo Camera (2 mắt)**, **cảm biến quán tính IMU** và **encoder bánh xe**. Mọi công thức trong Đại số tuyến tính đều là một phép tính vật lý thật đang chạy 30–100 lần mỗi giây trong bộ não của robot đó.

---

## 1. Phép toán cơ bản: Robot nhìn không gian như thế nào?

Trong sách giáo khoa, vector là một cột số và ma trận là một bảng số. Trong thế giới thực của robot:
- **Vector $x \in \mathbb{R}^3$** là một **vị trí**, một **hướng nhìn**, một **vận tốc** hoặc một **tia sáng** trong không gian 3D.
- **Ma trận $A$** là một **hành động biến đổi không gian** (xoay camera, chiếu vật 3D lên ảnh 2D, phóng to/bóp méo ảnh, chuyển tọa độ từ robot sang bản đồ).

![Tích vô hướng, phép chiếu và định thức trong Robot](images/la-real-ops.svg)

### 1.1. Tích vô hướng $x^T y = \lVert x\rVert \lVert y\rVert \cos\theta$ — "Có cùng hướng không?"
- **Bản chất:** Đo mức độ **đồng thuận về hướng** giữa hai vector.
- **Thế giới thực (Robot tránh vật cản):** Giả sử robot đang lao theo vector hướng $a$, cảm biến phát hiện một thùng hàng ở vị trí tương đối $b$:
  - $a^T b > 0$: Thùng hàng nằm **phía trước mặt** → cần giảm tốc hoặc né.
  - $a^T b = 0$: Thùng hàng nằm **ngay bên hông (90°)** → đã đi ngang qua.
  - $a^T b < 0$: Thùng hàng đã ở **sau lưng** → không cần bận tâm nữa.
- **Trong Computer Vision & AI (Độ tương tự cosine):** Khi camera trích xuất đặc trưng khuôn mặt hoặc embedding ảnh thành hai vector $x, y$, phép tính $\cos\theta = \frac{x^T y}{\lVert x\rVert \lVert y\rVert}$ bỏ qua độ sáng/cường độ (độ dài vector), chỉ so sánh xem hai bức ảnh có "cùng bản chất" hay không.

### 1.2. Phép chiếu $\dfrac{a^T b}{a^T a} a$ — "Tách khoảng cách tiến và độ lệch ngang"
- **Bản chất:** Thả một đường vuông góc từ đầu mút $b$ xuống đường thẳng hướng $a$. Phần bóng đổ lên $a$ là phần của $b$ **đi cùng phương với $a$**.
- **Thế giới thực:** Khi robot cần bám theo một làn đường (hướng $a$) nhưng đang đứng lệch tại $b$:
  - Hình chiếu $\dfrac{a^T b}{a^T a}a$ cho biết robot đã **đi được bao xa dọc làn**.
  - Phần dư vuông góc $b - \dfrac{a^T b}{a^T a}a$ chính là **sai số lệch làn (cross-track error)** để bộ điều khiển đánh lái trái/phải kéo robot về tâm đường.

### 1.3. Tích có hướng 3D $a \times b = [a]_\times b$ — "Mô-men xoắn & hình học hai camera"
- **Bản chất:** Cho ra một vector **vuông góc** với cả $a$ và $b$ (theo quy tắc bàn tay phải), độ dài bằng diện tích hình bình hành tạo bởi hai vector đó.
- **Thế giới thực:**
  - **Cánh tay robot:** Lực $F$ đặt cách khớp quay một cánh tay đòn $r$ tạo ra mô-men xoắn $\tau = r \times F$.
  - **Computer Vision (Hình học epipolar):** Nếu hai camera nhìn cùng một điểm 3D, vector nối hai camera ($t$) và hai tia nhìn phải cùng nằm trên một mặt phẳng. Điều kiện đồng phẳng đó được viết gọn bằng ma trận phản đối xứng $[t]_\times$ trong **Ma trận bản chất (Essential Matrix)** $E = [t]_\times R$.

### 1.4. Nhân ma trận $AB$ và nghịch đảo $(AB)^{-1} = B^{-1}A^{-1}$ — "Chuỗi hành động & đi ngược về điểm xuất phát"
- **Bản chất:** Nhân $A(Bx)$ nghĩa là **áp dụng phép biến đổi $B$ trước, rồi mới áp dụng $A$**. Vì thứ tự có quan trọng (xoay robot 90° rồi đi thẳng 2 m **khác hẳn** đi thẳng 2 m rồi xoay 90°), nên $AB \neq BA$.
- **Tại sao đảo thứ tự khi lấy nghịch đảo $(AB)^{-1} = B^{-1}A^{-1}$?** Hãy nghĩ như việc **đi tất ($B$) rồi đi giày ($A$)**: muốn tháo ra, bạn bắt buộc phải **tháo giày ($A^{-1}$) trước rồi mới tháo tất ($B^{-1}$)**.
- **Trong Robot (Chuỗi khớp / TF tree trong ROS 2):** Để biết một điểm LiDAR ở tọa độ Bản đồ, ta nhân chuỗi biến đổi:
  $$p_{\text{map}} = T_{\text{map} \leftarrow \text{robot}} \cdot T_{\text{robot} \leftarrow \text{lidar}} \cdot p_{\text{lidar}}$$

### 1.5. Ma trận trực giao $Q^T Q = I$ và Định thức $\det(A)$
- **Ma trận trực giao $Q$** (mà trong 3D với $\det Q = +1$ chính là **ma trận quay $R$**): Khi quay robot hay quay camera, vật thể **không bị giãn dài hay méo góc** — đó chính là ý nghĩa hình học của $Q^T Q = I$. Tuyệt vời hơn: để quay ngược lại ($Q^{-1}$), máy tính không cần giải hệ phức tạp mà chỉ cần **chuyển vị $Q^T$** (đổi hàng thành cột, tốn gần như 0 phép tính!).
- **Định thức $\det(A)$:** Là **hệ số nhân diện tích (2D) hoặc thể tích (3D)** của phép biến đổi (xem nửa phải hình trên):
  - $|\det(A)| = 1$: Bảo toàn thể tích (phép quay).
  - $|\det(A)| = 2{,}2$: Làm vùng không gian giãn rộng gấp 2,2 lần.
  - $\det(A) = 0$: Không gian bị **ép bẹp** mất ít nhất 1 chiều (như camera chiếu thế giới 3D lên ảnh phẳng 2D — bạn mất thông tin chiều sâu nên **không thể** nghịch đảo ngược từ 1 ảnh 2D ra lại tọa độ 3D được!).

---

## 2. Hệ $Ax = b$, hạng và bốn không gian con: Khi nào cảm biến bị "mù"?

Trong kỹ thuật ước lượng (SLAM, định vị, hiệu chỉnh camera), ta luôn gặp hệ phương trình $Ax = b$:
- $x$: **Trạng thái thật cần tìm** (ví dụ: vị trí $(x, y, \theta)$ của robot).
- $b$: **Dữ liệu đo được từ cảm biến** (khoảng cách tia LiDAR, tọa độ pixel trên ảnh).
- $A$: **Mô hình vật lý** biến trạng thái $x$ thành phép đo $b$.

![Không gian không N(A) trong hành lang LiDAR và Đổi cơ sở](images/la-real-nullspace.svg)

### 2.1. Bốn không gian con nhìn từ bài toán định vị robot

| Không gian | Ký hiệu | Ý nghĩa đời thực trong Robot & SLAM |
|---|---|---|
| **Không gian cột** | $C(A)$ | Tập mọi phép đo **hợp lý về mặt vật lý** mà cảm biến có thể sinh ra. Nếu phép đo thật $b$ có nhiễu, nó sẽ nằm hơi lệch ra ngoài $C(A)$ → ta phải chiếu $b$ xuống $C(A)$ (Mục 7). |
| **Không gian hàng** | $C(A^T)$ | Các hướng chuyển động của robot mà cảm biến **nhìn thấy rõ** (quan sát được). |
| **Không gian không** | $N(A)$ | Các hướng chuyển động mà cảm biến **hoàn toàn mù** ($A\Delta x = 0$: robot nhúc nhích theo $\Delta x$ nhưng số đo cảm biến không nhúc nhích!). |
| **Không gian không trái** | $N(A^T)$ | Phần **nhiễu / mâu thuẫn** giữa các cảm biến không thể giải thích được bằng mô hình $A$. |

### 2.2. Trường hợp kinh điển: Robot đi vào hành lang dài (Corridor Degeneracy)
Hãy nhìn nửa trái hình trên:
- Robot chạy giữa hai bức tường phẳng song song dài tít tắp, không có cửa hay cột mốc.
- **Dịch ngang ($\Delta y$):** Khoảng cách từ LiDAR tới tường trái tăng, tường phải giảm → phép đo thay đổi ngay. Hướng này nằm trong **không gian hàng $C(A^T)$** (quan sát được).
- **Trượt dọc hành lang ($\Delta x$):** Dù robot tiến lên 1 mét hay lùi 1 mét, mọi tia LiDAR bắn vào hai bức tường phẳng vẫn trả về **y hệt một tập khoảng cách**! Tức là $A \begin{bmatrix}\Delta x \\ 0\end{bmatrix} = 0$.
- **Hệ quả toán học:** Ma trận $A$ bị **thiếu hạng (rank-deficient)**, không gian không $N(A)$ khác $\{0\}$, nên phương trình $Ax = b$ có **vô số nghiệm** (robot không biết mình đang ở khúc nào của hành lang).
- **Cách kỹ sư xử lý thực tế:** Gắn thêm **encoder bánh xe (Odometry)** hoặc **Camera** (nhìn hoa văn sàn/đèn trần) — về mặt đại số tuyến tính, ta đang **thêm hàng mới vào ma trận $A$** để tăng hạng $r$ lên bằng $n$ và bóp nghẹt $N(A)$ về $\{0\}$!

### 2.3. Hình dạng ma trận $A$ tương ứng với tình huống thực tế nào?
- **Ma trận cao ($m > n$, nhiều phương trình hơn ẩn):** Tình huống phổ biến nhất! Ví dụ: cần tìm 3 ẩn $(x, y, \theta)$ của robot nhưng LiDAR bắn ra 720 tia đo. Do có nhiễu, không có vị trí nào khớp 100% cả 720 tia → dùng **Bình phương tối thiểu** để tìm vị trí "ít sai nhất".
- **Ma trận rộng ($m < n$, ít phương trình hơn ẩn):** Ví dụ: cánh tay robot 7 khớp (7 ẩn góc khớp) chỉ cần đưa đầu kẹp tới 1 vị trí 3D $(x, y, z)$ (3 phương trình). Có vô số tư thế cánh tay chạm được điểm đó → ta chọn **nghiệm chuẩn nhỏ nhất** (tư thế tốn ít năng lượng quay khớp nhất).

### 2.4. Đổi cơ sở $x_{\text{mới}} = P^{-1}x$ và $A_{\text{mới}} = P^{-1}AP$
Nhìn nửa phải hình trên: cùng một cọc tiêu $P$ đứng yên trong nhà kho, nhưng:
- Bản đồ kho ghi tọa độ nó là $(5\text{ m}, 3\text{ m})$.
- Robot đang đứng xoay nghiêng 30° lại thấy nó ở $(2\text{ m}, 1{,}5\text{ m})$ phía trước mặt mình.
- Vật thể không đổi, chỉ có **hệ trục cơ sở** đổi từ Bản đồ sang Robot. Ma trận $P$ đơn giản là bảng ghi các trục $(X_{\text{robot}}, Y_{\text{robot}})$ viết trong hệ Bản đồ.

---

## 3. Trực giao, phép chiếu và phân rã QR: Nắn thẳng hệ trục cảm biến

Trong thế giới lý tưởng, 3 trục $(X, Y, Z)$ của cảm biến gia tốc IMU hay camera phải vuông góc chính xác 90° và có cùng tỉ lệ 1:1. Nhưng khi sản xuất hoặc lắp gá cơ khí lên khung robot, các trục này luôn bị **nghiêng lệch nhẹ** (ví dụ 89,2° thay vì 90°).

![Gram-Schmidt nắn thẳng hệ trục cảm biến bị lắp lệch](images/la-real-qr-gs.svg)

### 3.1. Gram–Schmidt & Phân rã $A = QR$ có ý nghĩa gì?
Hãy xem 3 bước trong hình trên:
1. Bạn có hai vector trục đo bị nghiêng $(a_1, a_2)$ xếp thành ma trận $A$.
2. **Bước 1:** Giữ nguyên hướng $a_1$, co lại thành độ dài 1 → được trục chuẩn đầu tiên $q_1$.
3. **Bước 2:** Lấy $a_2$ **trừ đi phần bóng đổ của nó lên $q_1$** là $(q_1^T a_2) q_1$. Phần còn lại $\tilde{q}_2$ chắc chắn **vuông góc tuyệt đối 90°** với $q_1$. Chia cho độ dài của nó → được trục chuẩn thứ hai $q_2$.
4. **Kết quả $A = QR$:**
   - **$Q$** chứa bộ trục **trực chuẩn hoàn hảo** (vuông góc 90°, dài bằng 1).
   - **$R$** (tam giác trên) lưu lại "công thức pha trộn" ban đầu: cột của $A$ bị dài hơn bao nhiêu và nghiêng bao nhiêu độ so với khung chuẩn $Q$.

### 3.2. Phép chiếu vuông góc $P = QQ^T$ và tại sao máy tính dùng Householder
- Khi đã có khung trực chuẩn $Q$, muốn chiếu bất kỳ dữ liệu nào $b$ lên không gian đó chỉ cần nhân $QQ^T b$ (không cần nghịch đảo $(A^T A)^{-1}$ vừa chậm vừa dễ sai số!).
- **Vì sao thư viện Eigen / NumPy dùng phản xạ Householder thay vì Gram–Schmidt cổ điển?** Trong máy tính, số dấu phẩy động bị làm tròn. Nếu hai tia cảm biến gần song song nhau, phép trừ lặp đi lặp lại của Gram–Schmidt cổ điển làm mất tính vuông góc (hai trục tưởng 90° hóa ra thành 88°). **Phản xạ Householder** $H = I - 2uu^T$ là phép soi gương trực giao tuyệt đối (giữ nguyên độ dài 100%), nên giữ ổn định số học cực tốt.

---

## 4. Trị riêng và vector riêng: "Khung xương" của biến đổi và sự sống còn của bộ điều khiển

$$Av = \lambda v$$

![Vector riêng giữ nguyên phương khi nhân với A](../images/la-eigen.svg)

### 4.1. Hiểu hình học: Giữa cơn bão biến đổi, ai giữ vững phương hướng?
Khi một ma trận $A$ tác động lên cả mặt phẳng (như kéo giãn một tấm cao su):
- Hầu hết mọi vector $x$ đều bị **xoay lệch sang hướng khác** và thay đổi độ dài.
- Riêng các **vector riêng $v$** là những "trục xương sống" đặc biệt: chúng **không hề bị xoay hướng**, chỉ bị kéo dài ra hoặc co ngắn lại đúng bằng hệ số **trị riêng $\lambda$**.

### 4.2. Liên hệ thế giới thực: Độ ổn định của Robot giữ làn đường
Giả sử mỗi 0,1 giây, bộ điều khiển tự lái cập nhật sai số vị trí và góc lệch làn $x_k$ theo quy luật tuyến tính:
$$x_{k+1} = A x_k \quad\Rightarrow\quad x_k = A^k x_0$$

Nếu phân rã $x_0$ theo các vector riêng của $A$, sau $k$ bước, thành phần dọc theo mỗi vector riêng sẽ bị nhân với **$\lambda_i^k$**. Điều gì xảy ra với robot trên đường?

![Trị riêng và độ ổn định giữ làn của Robot tự hành](images/la-real-stability.svg)

- **Mọi $|\lambda_i| < 1$ (Ổn định):** Ví dụ $\lambda = 0{,}7 \Rightarrow 0{,}7^{10} \approx 0{,}028$. Robot bị gió thổi lệch làn nhưng tự lái kéo êm về tâm đường!
- **Có $|\lambda_i| = 1$ (Biên ổn định):** Robot lắc qua lắc lại quanh tâm làn mãi không tắt.
- **Chỉ cần MỘT $|\lambda_i| > 1$ (Mất ổn định):** Ví dụ $\lambda = 1{,}25 \Rightarrow 1{,}25^{10} \approx 9{,}3$. Mỗi bước đánh lái lại càng quá đà hơn bước trước, chỉ sau vài giây robot lao ra khỏi đường!
- **Trị riêng phức $re^{\pm i\theta}$ có nghĩa là gì?** Không có gì huyền bí cả! Nó đơn giản là **chuyển động vừa xoay (dao động hình sin góc $\theta$), vừa co giãn biên độ theo bán kính $r$** — y hệt hình ảnh robot lắc lư trái-phải khi bám làn.

> **Mở rộng sang thế giới Internet (Lặp lũy thừa & PageRank):** Khi bạn nhân lặp $x \leftarrow Ax / \lVert Ax\rVert$, thành phần ứng với trị riêng lớn nhất $\lambda_1$ sẽ lấn át tất cả các thành phần khác. Google dùng đúng phép lặp này trên ma trận liên kết hàng tỉ trang web để tìm vector riêng trội — đó chính là điểm xếp hạng uy tín của từng trang web!

---

## 5. Dạng toàn phương, SPD và Cholesky: Đám mây bất định của Robot

![Ba dạng toàn phương theo dấu trị riêng](../images/la-quadratic.svg)

### 5.1. Dạng toàn phương $x^T A x$ — "Bản đồ địa hình của hàm lỗi"
Khi robot tối ưu vị trí hoặc huấn luyện mạng nơ-ron, hàm sai số xung quanh điểm tối ưu trông giống hệt mặt cong $f(x) = x^T A x$:
- **Xác định dương (SPD — mọi $\lambda_i > 0$):** Mặt cong hình **cái bát trũng**. Thả viên bi ở đâu nó cũng lăn xuống **đúng một đáy duy nhất** (cực tiểu toàn cục). Đó là lý do các bài toán tối ưu lồi (như bộ lọc Kalman, bình phương tối thiểu) cực kỳ đáng tin cậy.
- **Không xác định (có $\lambda > 0$ và $\lambda < 0$):** Mặt cong hình **yên ngựa** — theo hướng này đang ở đáy nhưng theo hướng vuông góc lại đang ở đỉnh dốc!
- **Nửa xác định dương (có $\lambda = 0$):** Hình **cái máng dài** — đáy không phải một điểm mà là cả một rãnh phẳng (tương ứng chính xác với bài toán robot trượt dọc hành lang ở Mục 2!).

### 5.2. Ma trận hiệp phương sai $\Sigma$, Khoảng cách Mahalanobis và Cholesky $L$
Trong SLAM và bộ lọc Kalman, robot **không bao giờ biết chính xác 100%** mình đang ở đâu; nó chỉ biết vị trí ước lượng $\mu$ kèm một **ma trận hiệp phương sai $\Sigma$** (luôn là ma trận đối xứng xác định dương SPD).

![Elip hiệp phương sai, khoảng cách Mahalanobis và làm trắng Cholesky](images/la-real-covariance.svg)

Hãy nhìn hình trên để hiểu 3 công thức cực kỳ quan trọng trong thực tế:
1. **Elip bất định $e^T \Sigma^{-1} e = c$:** Robot chạy thẳng nên sai số dọc hướng chạy (trượt bánh) lớn hơn nhiều so với sai số ngang. Đám mây vị trí có thể của robot tạo thành một **hình elip dẹt**, với hai trục chính là **vector riêng của $\Sigma$** và độ dài bán trục là **$\sqrt{c\lambda_i}$**.
2. **Tại sao cần khoảng cách Mahalanobis $\lVert e\rVert_\Sigma = \sqrt{e^T \Sigma^{-1} e}$ thay vì khoảng cách Euclid?**
   - Xét hai phép đo GPS $z_1$ và $z_2$ cùng cách vị trí ước lượng $\mu$ đúng 1 mét (nằm trên cùng vòng tròn nét đứt).
   - $z_1$ nằm dọc theo chiều trượt bánh (bên trong elip bất định) → hoàn toàn **hợp lý**!
   - $z_2$ nằm lệch ngang sang bên hông (nằm tuốt ngoài elip) → gần như chắc chắn là **nhiễu đột biến (outlier)** cần loại bỏ!
   - Khoảng cách Mahalanobis tự động "chia mỗi chiều cho độ bất định của chiều đó", giúp robot phân biệt ngay đâu là phép đo thật, đâu là nhiễu (ứng dụng gọi là **gating** trong Kalman Filter).
3. **Phân rã Cholesky $\Sigma = LL^T$ làm được phép màu gì?**
   - **Làm trắng (Whitening) $\tilde{e} = L^{-1} e$:** Biến cái elip dẹt nghiêng ngả thành **hình tròn chuẩn bán kính 1** (nửa phải hình trên)! Trong không gian đã làm trắng, khoảng cách Mahalanobis biến thành khoảng cách Euclid thông thường $\lVert \tilde{e}\rVert_2$ — các bộ giải tối ưu phi tuyến (Ceres, g2o) trong SLAM đều dùng mẹo này.
   - **Sinh dữ liệu mô phỏng $x = \mu + Lz$:** Trong mô phỏng robot (Monte Carlo / Particle Filter), máy tính chỉ sinh được nhiễu hình tròn $z \sim \mathcal{N}(0, I)$. Nhân với $L$ sẽ "kéo giãn và xoay" đám điểm tròn đó thành đúng hình elip bất định $\Sigma$ của cảm biến thật!

---

## 6. SVD và PCA: "Con dao Thụy Sĩ" của Computer Vision & LiDAR 3D

$$A = U \Sigma V^T = \sum_{i=1}^{r} \sigma_i u_i v_i^T$$

![SVD gồm ba bước xoay, co giãn, xoay](../images/la-svd.svg)

### 6.1. Hiểu hình học SVD: Mọi ma trận phức tạp đều chỉ là 3 động tác đơn giản
Dù ma trận $A$ méo mó hay hình chữ nhật cỡ nào, khi tác động lên một hình tròn, nó **luôn luôn** chỉ làm đúng 3 việc theo thứ tự:
1. **$V^T$ (Xoay):** Xoay hình tròn sao cho các trục đặc biệt khớp vào trục tọa độ.
2. **$\Sigma$ (Co giãn):** Kéo dài hoặc nén ngắn dọc theo từng trục theo các giá trị kỳ dị $\sigma_1 \ge \sigma_2 \ge \dots \ge 0$.
3. **$U$ (Xoay lần nữa):** Xoay hình elip kết quả sang hướng cuối cùng trong không gian đầu ra.

### 6.2. Hai ứng dụng thực chiến cực mạnh của PCA & SVD

![PCA tìm pháp tuyến mặt phẳng LiDAR và SVD nén ma trận ảnh](images/la-real-svd-lidar.svg)

#### Ứng dụng A: PCA trên đám mây điểm LiDAR 3D — Tìm mặt phẳng tường & mặt đường
- LiDAR quét một mảng tường và trả về 50 điểm 3D có nhiễu nhẹ. Làm sao robot biết bức tường đó nghiêng góc nào?
- **Chạy PCA (SVD trên tọa độ đã trừ trung bình):**
  - Hai trục chính đầu ($v_1, v_2$) có giá trị kỳ dị $\sigma_1, \sigma_2$ **rất lớn** → chúng nằm dọc theo chiều dài và chiều cao của bức tường.
  - Trục cuối cùng ($v_3$) có giá trị kỳ dị $\sigma_3 \approx 0$ (chỉ bằng độ nhiễu vài mm của tia laser) → đó chính là **vector pháp tuyến vuông góc với mặt tường**!
- *(Liên hệ hình dưới: Trong 2D, PCA tìm trục trải rộng nhất để giữ phương sai lớn nhất; trục còn lại vuông góc chính là hướng có độ dày mỏng nhất).*

![PCA trên năm điểm](../images/la-pca.svg)

#### Ứng dụng B: Nén ảnh Camera & Nền tảng của LoRA (trong AI/LLM)
- Một bức ảnh đen trắng $1000 \times 1000$ cần lưu **1 000 000 con số**.
- Nhờ phân rã tổng hạng 1 $A = \sigma_1 u_1 v_1^T + \sigma_2 u_2 v_2^T + \dots$, lớp đầu tiên ($\sigma_1$) đã vẽ xong bố cục ánh sáng chính, các lớp tiếp theo vẽ chi tiết lớn, còn hàng trăm lớp cuối ($\sigma$ rất nhỏ) hầu như chỉ là **nhiễu hạt**.
- Chỉ cần giữ $k = 50$ lớp đầu, ta chỉ lưu $50 \times (1000 + 1000) = 100\,000$ số (**giảm 10 lần dung lượng**) mà mắt thường nhìn gần như y hệt!
- **Trong AI (LoRA):** Khi tinh chỉnh mô hình ngôn ngữ lớn (LLM), thay vì cập nhật ma trận trọng số khổng lồ $W$ ($4096 \times 4096$), người ta chỉ học phần thay đổi hạng thấp $\Delta W = B A$ (tương đương giữ $k = 8$ hay $16$ giá trị kỳ dị quan trọng nhất).

#### Ứng dụng C: "Nắn lại" ma trận quay bị trôi do sai số số học (Procrustes / ICP)
- Trong SLAM, sau khi nhân hàng nghìn phép quay liên tiếp, ma trận quay $M$ bị trôi không còn trực giao hoàn hảo ($M^T M \neq I$).
- Chiếu $M$ về ma trận quay chuẩn gần nhất bằng SVD cực gọn: phân rã $M = U\Sigma V^T$, rồi ép toàn bộ hệ số co giãn $\Sigma$ về $1$ (giữ $\det = +1$): $R = U \cdot \mathrm{diag}(1, 1, \det(UV^T)) \cdot V^T$.

---

## 7. Bình phương tối thiểu: Kết hợp hàng trăm cảm biến nhiễu thành một sự thật

$$\hat{x} = \mathrm{argmin}_x \lVert Ax - b\rVert^2 \quad\Rightarrow\quad A^T A \hat{x} = A^T b$$

![Nghiệm bình phương tối thiểu là hình chiếu của b](../images/la-projection.svg)

### 7.1. Ý nghĩa hình học: "Điểm gần sự thật nhất có thể"
Khi có 100 tia LiDAR đo một bức tường thẳng, vì tia nào cũng có nhiễu vài milimét nên **không có đường thẳng nào đi qua cả 100 điểm** (vector đo $b$ nằm ngoài không gian cột $C(A)$).
- Nghiệm bình phương tối thiểu $A\hat{x}$ chính là **hình chiếu vuông góc của $b$ xuống $C(A)$** — điểm gần $b$ nhất theo khoảng cách Euclid.
- Vì hình chiếu là vuông góc, vector sai số (phần dư) $e = b - A\hat{x}$ phải vuông góc với mọi cột của $A$: $A^T(b - A\hat{x}) = 0 \iff A^T A \hat{x} = A^T b$.

### 7.2. Bình phương tối thiểu có trọng số — "Không phải cảm biến nào cũng đáng tin như nhau"

![Bình phương tối thiểu có trọng số: Kết hợp LiDAR và GPS](images/la-real-lsq-fusion.svg)

Hãy xem hình trên: robot vừa có **LiDAR** (sai số chuẩn $\sigma = 2\text{ cm}$) vừa có **cảm biến siêu âm / GPS** (sai số chuẩn $\sigma = 50\text{ cm}$).
- Nếu giải bình phương tối thiểu thông thường (coi mọi điểm đo bình đẳng), vài điểm GPS nhiễu nặng sẽ **kéo lệch cả bức tường**!
- Giải pháp: Gắn ma trận trọng số $W = \Sigma^{-1}$ (trọng số tỉ lệ nghịch với bình phương sai số $1/\sigma^2$). LiDAR được trọng số $2500$, GPS chỉ được trọng số $4$ → đường khớp $(A^T W A)\hat{x} = A^T W b$ bám sát cảm biến chính xác và chỉ dùng GPS để tham khảo nhẹ.

### 7.3. Ba biến thể cực quan trọng trong thực tế
- **Ridge / Tikhonov $(A^T A + \lambda I)\hat{x} = A^T b$:** Khi robot đi vào hành lang thiếu thông tin (Mục 2), $A^T A$ gần suy biến và nghiệm sẽ nhảy loạn xạ. Cộng thêm $\lambda I$ giống như gắn một sợi dây cao su nhẹ kéo nghiệm không cho vọt quá xa, đổi một chút độ lệch để lấy sự ổn định (đây chính là ý tưởng của thuật toán **Levenberg–Marquardt** trong SLAM và **Weight Decay** trong Deep Learning!).
- **Ma trận thông tin $I = A^T W A$:** Mỗi lần cảm biến đo thêm 1 tia mới, ta chỉ việc **cộng thêm** $a_i^T w_i a_i$ vào ma trận thông tin. Càng nhiều phép đo tốt, thông tin càng lớn, và độ bất định $\mathrm{Cov}(\hat{x}) = (A^T W A)^{-1}$ càng thu nhỏ lại!
- **Bình phương tối thiểu đệ quy (RLS):** Robot chạy ngoài đường không thể lưu 1 triệu phép đo từ sáng đến tối để giải lại từ đầu. Công thức đệ quy cập nhật trực tiếp $\hat{x}$ và $P$ mỗi khi có 1 phép đo mới — đó chính là **Bộ lọc Kalman**!

---

## 8. Ma trận khối và phần bù Schur: Bí mật giúp SLAM chạy 30 khung hình/giây

Trong bài toán **Bundle Adjustment** (cốt lõi của Visual SLAM, Google Street View, tái tạo 3D từ ảnh), robot chụp **10 ảnh camera** (mỗi camera có 6 ẩn tư thế → 60 ẩn) và nhìn thấy **10 000 điểm đặc trưng 3D** trong phòng (mỗi điểm có 3 ẩn $(X,Y,Z)$ → 30 000 ẩn).

Nếu giải trực tiếp hệ $30\,060 \times 30\,060$ bằng khử Gauss $O(n^3)$, máy tính cần khoảng $10^{13}$ phép tính — **mất nhiều phút cho 1 khung hình**!

![Phần bù Schur trong Bundle Adjustment (SLAM & SfM)](images/la-real-schur.svg)

### Phần bù Schur $S = A - B D^{-1} C$ giải cứu thế nào?
Hãy nhìn cấu trúc hình mũi tên của ma trận thông tin $M$:
- Các điểm 3D **không nhìn thấy lẫn nhau** — chúng chỉ được nhìn thấy bởi các Camera!
- Vì thế khối khổng lồ $D$ ($30\,000 \times 30\,000$) thực chất toàn số 0, chỉ có **10 000 khối nhỏ $3 \times 3$ nằm trên đường chéo**!
- Nghịch đảo 10 000 ma trận $3 \times 3$ độc lập tốn chưa tới **1 mili-giây**!
- Sau khi tính $D^{-1}$, phần bù Schur $S = A - B D^{-1} B^T$ "gấp gọn" toàn bộ thông tin của 10 000 điểm 3D vào một ma trận bé xíu **$60 \times 60$** chỉ còn các Camera!
- Giải hệ $60 \times 60$ trong nháy mắt để ra tư thế Camera, rồi thế ngược ra 10 000 điểm 3D. Từ **vài phút rút xuống còn vài mili-giây**!

> **Công thức Woodbury trong Kalman Filter:** Cùng một tư duy "đổi nghịch đảo lớn thành nghịch đảo nhỏ". Trạng thái robot có thể có 100 biến (vị trí, vận tốc, sai lệch IMU, tọa độ các cọc tiêu), nhưng cảm biến GPS mỗi lần chỉ đo 3 số $(x, y, z)$. Woodbury giúp ta chỉ phải nghịch đảo ma trận **$3 \times 3$** thay vì **$100 \times 100$**.

---

## 9. Chọn phân rã nào trong thực chiến? (Bản đồ chọn nhanh cho kỹ sư)

Thay vì nhớ máy móc công thức flop, hãy nhớ **tính cách** của từng công cụ khi viết code cho Robot & Computer Vision:

| Tình huống thực tế | Chọn phân rã | Vì sao? |
|---|---|---|
| Tối ưu bản đồ SLAM (Pose Graph), cập nhật hiệp phương sai Kalman | **Cholesky ($LL^T$)** | Ma trận thông tin luôn SPD. Nhanh **gấp đôi** LU, ổn định, và tự báo lỗi ngay nếu ma trận bị mất SPD do bug! |
| Khớp mặt phẳng, hiệu chỉnh camera (Calibration), bình phương tối thiểu chuẩn | **QR** | Không cần bình phương ma trận thành $A^T A$ nên không làm hỏng độ chính xác số; nhanh hơn SVD đáng kể. |
| Tính Homography, Ma trận cơ bản (Essential/Fundamental), PCA, hoặc khi nghi ngờ hệ **thiếu hạng** (hành lang dài) | **SVD** | Chậm hơn nhưng **bất tử**: không bao giờ sập khi ma trận suy biến, đồng thời chỉ rõ ngay hướng nào bị mù ($\sigma_i \approx 0$). |
| Bản đồ SLAM lớn có 50 000 tư thế robot (99,9% phần tử bằng 0) | **Cholesky thưa (Sparse) + sắp thứ tự AMD** | Ma trận đặc chiếm hàng chục GB RAM; ma trận thưa chỉ lưu các cạnh kết nối thật (vài MB) và giải trong vài ms. |

---

## 10. Chuẩn và số điều kiện $\kappa(A)$: Tại sao Stereo Camera đo vật xa lại cực kỳ kém chính xác?

$$\kappa(A) = \frac{\sigma_{\max}}{\sigma_{\min}}, \qquad \frac{\lVert\delta x\rVert}{\lVert x\rVert} \le \kappa(A)\frac{\lVert\delta b\rVert}{\lVert b\rVert}$$

Hãy so sánh hai hình dưới đây — một bên là đại số tuyến tính thuần túy, một bên là **hai mắt camera của robot tự hành** đang đo khoảng cách tới một chiếc xe phía trước!

![Hai đường thẳng gần song song: nghiệm rất nhạy](../images/la-conditioning.svg)

![Số điều kiện κ(A) trong đo độ sâu Stereo Camera](images/la-real-triangulation.svg)

### Nhìn ra thế giới thực: Tam giác hóa (Triangulation)
- **Khi vật ở gần (góc nhìn hai camera rộng ~60°):** Hai tia nhìn cắt nhau dứt khoát. Dù thuật toán nhận diện ảnh lệch 1 pixel, giao điểm chỉ xê dịch vài cm → **$\kappa(A)$ nhỏ**, bài toán **điều kiện tốt (well-conditioned)**.
- **Khi vật ở rất xa (ví dụ cách 50 m, hai camera cách nhau 12 cm):** Hai tia nhìn gần như song song (giống hệt hai đường thẳng trong hình `la-conditioning.svg`). Chỉ cần ảnh nhiễu lệch đúng **1 pixel**, giao điểm trượt vọt đi **5–10 mét**! Lúc này **$\kappa(A)$ cực lớn** (điều kiện xấu — ill-conditioned).
- **Ý nghĩa của $\kappa(A^T A) = \kappa(A)^2$:** Nếu bài toán gốc có $\kappa(A) = 10^4$ (mất 4 chữ số chính xác trên kiểu `float` 7 chữ số, vẫn còn dùng được), thì khi bạn lập phương trình chuẩn $A^T A \hat{x} = A^T b$, số điều kiện vọt lên $10^8$ — **xóa sạch toàn bộ 7 chữ số có nghĩa của `float`**, kết quả ra toàn rác! Đó là lý do kỹ sư dùng QR/SVD thay vì tự nhân $A^T A$.

### Bốn cách cứu bài toán có số điều kiện xấu trong thực tế
1. **Chia thang đơn vị (Scaling):** Trong một hệ phương trình SLAM, tọa độ phòng đo bằng **milimét** ($10\,000$) còn góc quay đo bằng **radian** ($0{,}01$). Chênh lệch $10^6$ lần làm $\kappa(A)$ tăng vọt vô cớ → luôn đưa về cùng cỡ (mét và radian, hoặc chuẩn hóa cột).
2. **Chuẩn hóa tọa độ ảnh (Hartley Normalization):** Trước khi tính Homography/Fundamental Matrix từ tọa độ pixel $(0..1920, 0..1080)$, bắt buộc dịch tâm về $(0,0)$ và co khoảng cách trung bình về $\sqrt{2}$. Nếu quên bước này, ma trận $A$ sẽ có $\kappa \sim 10^{10}$ và thuật toán gần như luôn sai!
3. **Thêm $\lambda I$ (Ridge / Damping):** Khi đi vào hành lang hoặc gặp vật quá xa, thêm $\lambda I$ chặn mẫu số $\sigma_{\min}$ không cho về 0.
4. **Cắt bỏ $\sigma_i$ quá nhỏ:** Trong SVD, coi các hướng có $\sigma_i < \text{ngưỡng}$ là không quan sát được (không cập nhật trạng thái robot theo hướng mù đó).

---

## 11. Những cái bẫy thực chiến (Và hậu quả thật khi chạy trên Robot)

| Lỗi trong code | Chuyện gì xảy ra trên thực tế? | Cách sửa đúng |
|---|---|---|
| Tính `np.linalg.inv(A) @ b` | Chậm hơn và mất độ chính xác số khi ma trận hơi xấu. | Dùng `np.linalg.solve(A, b)` hoặc `lstsq`. |
| Kiểm tra suy biến bằng `abs(det(A)) < 1e-6` | Một ma trận $10 \times 10$ rất tốt nhưng có đường chéo toàn $0{,}1$ sẽ có $\det = 10^{-10}$ (báo suy biến oan!). | Luôn kiểm tra tỉ số giá trị kỳ dị $\sigma_{\min} / \sigma_{\max}$ (hoặc `np.linalg.cond(A)`). |
| Quên giữ đối xứng cho ma trận hiệp phương sai $P$ | Sau vài nghìn vòng lặp Kalman Filter, sai số làm tròn dấu phẩy động làm $P_{12} \neq P_{21}$ một chút ($10^{-16}$) → phân rã Cholesky ném lỗi và **làm crash hệ thống định vị giữa lúc robot đang chạy**! | Sau mỗi bước cập nhật, luôn thêm dòng `P = 0.5 * (P + P.T)`. |
| Nhầm `Vt[-1]` với `Vt[:, -1]` trong `np.linalg.svd` | NumPy trả về $V^T$ (vector kỳ dị nằm theo **hàng**), còn Eigen/MATLAB trả về $V$ (nằm theo **cột**). Lấy nhầm cột cuối sẽ ra vector vô nghĩa, làm Homography hoặc tư thế camera sai hoàn toàn! | Với NumPy, luôn lấy **hàng cuối** `Vt[-1]`. |
| Quên trừ trung bình trước khi chạy PCA trên đám mây điểm LiDAR | Trục chính đầu tiên sẽ chỉ thẳng từ gốc tọa độ $(0,0,0)$ tới bức tường thay vì trải dọc theo bức tường → tính sai hoàn toàn pháp tuyến! | Luôn tính `X_centered = X - X.mean(axis=0)` trước khi gọi SVD. |

---

## Tóm lại một câu cho mỗi chương

1. **Phép toán cơ bản:** Tích vô hướng đo độ cùng hướng, phép chiếu tách thành phần tiến/lệch, ma trận trực giao là phép quay không méo, định thức là hệ số giãn thể tích.
2. **Hệ $Ax=b$ & 4 không gian con:** $N(A)$ là những hướng chuyển động mà cảm biến bị mù (như trượt dọc hành lang phẳng).
3. **Trực giao & QR:** Nắn các trục cảm biến bị nghiêng lệch thành hệ trục chuẩn 90°.
4. **Trị riêng & Vector riêng:** Quyết định bộ điều khiển tự lái hội tụ êm ($|\lambda| < 1$) hay lắc dữ dội lao khỏi đường ($|\lambda| > 1$).
5. **SPD & Cholesky:** Mô tả elip bất định của robot, lọc nhiễu bằng khoảng cách Mahalanobis và biến elip thành hình tròn bằng phép làm trắng $L^{-1}e$.
6. **SVD & PCA:** Tìm pháp tuyến mặt tường LiDAR ($\sigma$ nhỏ nhất), nén ảnh / LoRA (giữ $\sigma$ lớn nhất), nắn lại ma trận quay bị trôi.
7. **Bình phương tối thiểu:** Dung hòa hàng trăm phép đo nhiễu, ưu tiên cảm biến chính xác hơn bằng trọng số $W = \Sigma^{-1}$.
8. **Phần bù Schur:** Gấp gọn hàng nghìn điểm 3D độc lập vào hệ nhỏ chỉ còn các Camera để SLAM chạy thời gian thực.
9. **Chọn phân rã:** Cholesky cho SPD/SLAM, QR cho bình phương tối thiểu, SVD khi cần an toàn tuyệt đối trước suy biến.
10. **Số điều kiện $\kappa(A)$:** Đo độ nhạy trước nhiễu — như hai tia Stereo Camera nhìn vật ở xa gần song song nhau.
