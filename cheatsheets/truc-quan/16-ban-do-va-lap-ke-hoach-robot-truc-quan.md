# 16. Bản đồ, scan matching và lập kế hoạch chuyển động — Hiểu sâu qua thế giới thực (SLAM & Nav2)

> **Tài liệu đồng hành cùng:** [16-ban-do-va-lap-ke-hoach-robot.md](../16-ban-do-va-lap-ke-hoach-robot.md) (bản tóm tắt công thức để tra cứu nhanh).
>
> **Cách đọc hiệu quả:** Hãy theo chân một **robot tự hành AMR** chạy trong nhà kho rộng $100\text{ m} \times 100\text{ m}$ (chạy ROS 2 + Nav2), mang **LiDAR 2D/3D**, **IMU**, **encoder bánh xe** và hệ tọa độ chuẩn **REP-103** ($x$ tiến tới trước, $y$ sang trái, $z$ hướng lên). Mọi công thức trong tài liệu này đều là một khâu sống còn giúp robot **vẽ bản đồ → biết mình ở đâu → tránh kệ hàng & người đi bộ → chạy êm tới đích**.

---

## 1. Lưới chiếm dụng (Occupancy Grid): Robot biến tia laser thành bản đồ như thế nào?

Trong thực tế, tia LiDAR không hoàn hảo: đôi khi nó bắn trúng hạt bụi, bị phản xạ nhẹ, hoặc có một công nhân vừa đi ngang qua rồi biến mất. Nếu robot chỉ ghi nhị phân `0` (trống) hay `1` (tường) theo tia đo mới nhất, bản đồ sẽ nhấp nháy liên tục và không thể dùng được.

Giải pháp là lưu **xác suất bị chiếm $p \in (0, 1)$** cho từng ô lưới (ví dụ mỗi ô $5\text{ cm} \times 5\text{ cm}$). Thay vì nhân chia xác suất Bayes phức tạp và dễ tràn số gần 0 hay 1, kỹ sư đổi sang **log-odds**:

$$l = \log\frac{p}{1 - p}, \qquad l_t = l_{t-1} + l_{\text{inv}}(z_t) - l_0, \qquad p = \frac{1}{1 + e^{-l}}$$

![Quét tia Bresenham và cập nhật Log-Odds trên Lưới chiếm dụng](images/rb-real-occupancy-raycast.svg)

### 1.1. Quét tia Bresenham và cập nhật cộng tuyến tính
Hãy nhìn một tia LiDAR bắn từ tâm robot đến kệ hàng (hình trên):
- **Tiên nghiệm $p_0 = 0{,}5 \Rightarrow l_0 = 0$:** Trước khi nhìn thấy, robot không biết ô đó trống hay có tường. Trên ROS `nav_msgs/OccupancyGrid`, ô chưa biết có giá trị **`-1`** — khác hoàn toàn với ô đã quét và chắc chắn trống (**`0`**).
- **Mô hình cảm biến nghịch:**
  - Mọi ô nằm **dọc thân tia** (tia đi xuyên qua được) được cộng $l_{\text{free}} = \log(0{,}4/0{,}6) = -0{,}405$ (kéo xác suất về gần 0).
  - Ô **cuối tia** (nơi tia bật lại) được cộng $l_{\text{occ}} = \log(0{,}7/0{,}3) = +0{,}847$ (kéo xác suất lên gần 1).
  - Các ô **phía sau bức tường** không nằm trên tia → giữ nguyên trạng thái chưa biết (`-1`).
  - Nếu tia **vượt quá tầm đo tối đa** (`max_range`, ví dụ $20\text{ m}$), nó chỉ xóa trống các ô dọc tia mà **tuyệt đối không** đánh dấu tường ở rìa tầm đo.

![Xác suất chiếm của một ô sau các lần trúng và trượt](../images/rb-logodds.svg)

### 1.2. Ý nghĩa của con số và lý do phải "kẹp" (clamp) log-odds
- **Ví dụ số thực tế:** Một công nhân đứng trước robot trong 0,3 giây (3 vòng quét LiDAR trúng): $l = 3 \times 0{,}847 = +2{,}54 \Rightarrow p = 92{,}7\%$. Sau đó công nhân bước đi, 2 vòng quét tiếp theo đi xuyên qua ô đó: $l = 2{,}54 - 2 \times 0{,}405 = +1{,}73 \Rightarrow p = 85\%$.
- **Đánh đổi:** Bản đồ lọc nhiễu cực tốt (1 tia nhiễu bụi không thể tạo tường giả), nhưng phản ứng hơi chậm khi vật di động rời đi. Nếu một bức tường đứng yên 10 phút được quét 6 000 lần mà ta **không kẹp** $l$ (ví dụ kẹp trong $[-5, +5]$), $l$ sẽ lên tới $+5000$ — đến lúc người ta dỡ bức tường đó đi, robot phải quét lại hàng nghìn lần mới xóa nổi "bức tường ma"!

### 1.3. Bài toán bộ nhớ 2D vs 3D
- Kho $100\text{ m} \times 100\text{ m}$ ở độ phân giải $5\text{ cm}$: $2000 \times 2000 = 4\text{ triệu ô}$. Với 1 byte/ô (`int8`), cả bản đồ chỉ tốn **$4\text{ MB}$** — chạy nhẹ nhàng trên Raspberry Pi.
- Nhưng nếu lên 3D dày đặc với trần cao $5\text{ m}$ ($100$ tầng ô $5\text{ cm}$), bộ nhớ vọt lên **$400\text{ MB}$** (phần lớn là không khí trống rỗng!). Vì thế trong 3D thực chiến, người ta dùng **OctoMap** (cây bát phân gộp các khối trống lớn thành 1 nút), **bản đồ độ cao 2,5D** (cho robot mặt đất), hoặc **TSDF/ESDF** (lưu trực tiếp khoảng cách tới bề mặt gần nhất để lập kế hoạch bay cho drone).

---

## 2. Scan matching: Chồng hai lần quét LiDAR để biết robot vừa đi đâu

Khi robot chạy từ thời điểm $t-1$ sang $t$, bánh xe có thể bị trượt trên sàn bóng làm odometry sai lệch. **Scan matching** lấy đám mây điểm LiDAR mới $\{p_i\}$ và xoay/dịch nó bằng $(R, t)$ sao cho khớp khít nhất lên đám mây hoặc bản đồ cũ $\{q_i\}$.

### 2.1. Thuật toán Kabsch (khi đã biết ai ghép với ai)
Nếu biết chắc điểm $p_i$ ứng với điểm $q_i$, bài toán tìm $(R, t)$ cực tiểu hóa $\sum \lVert Rp_i + t - q_i\rVert^2$ có nghiệm đóng tuyệt đẹp qua SVD:
$$H = \sum_i (p_i - \bar p)(q_i - \bar q)^T = U\Sigma V^T, \quad R = V\,\mathrm{diag}(1, 1, \det(VU^T))\,U^T, \quad t = \bar q - R\bar p$$
- Thành phần $\det(VU^T)$ đảm bảo $\det(R) = +1$ (phép quay thật, không biến robot thành hình phản chiếu trong gương!).
- Trong 2D (robot chạy sàn phẳng), công thức gọn thành 1 dòng: $\theta = \mathrm{atan2}(H_{12} - H_{21},\ H_{11} + H_{22})$. Nếu cần ước lượng cả hệ số tỉ lệ (như ghép hai quỹ đạo camera đơn) thì dùng biến thể **Umeyama** trên $\mathrm{Sim}(3)$.

![ICP điểm-điểm vs điểm-mặt và suy biến hành lang dài](images/rb-real-scan-matching.svg)

### 2.2. Các họ thuật toán Scan Matching ngoài thực tế
Trong thực tế ta **chưa biết** cặp tương ứng $(p_i, q_i)$, nên phải lặp hoặc tìm kiếm trên lưới:

| Thuật toán | Hình dung trực giác | Khi nào dùng trong thực chiến? |
|---|---|---|
| **ICP điểm–điểm** | Kéo từng điểm $p_i$ về thẳng điểm $q_i$ gần nhất. | Đơn giản, dễ code; nhưng trên tường phẳng các điểm rời rạc kéo chéo nhau nên trượt rất chậm (cần 30–50 vòng), dễ kẹt nếu khởi tạo lệch. |
| **ICP điểm–mặt** | Chỉ phạt khoảng cách **vuông góc với mặt tường** $n_i^T(Rp_i + t - q_i)$. | Hội tụ nhanh gấp 5 lần (chỉ 5–10 vòng) vì điểm trượt tự do dọc theo mặt tường. Cần tính pháp tuyến $n_i$ (bằng PCA cục bộ). |
| **GICP** | Gắn cho mỗi điểm một elip hiệp phương sai cục bộ (dẹt dọc theo mặt phẳng). | "Con lai" tốt nhất của hai cách trên — cực bền, dùng rộng rãi trong LiDAR SLAM hiện đại. |
| **NDT** | Chia không gian thành ô lưới, mỗi ô là một phân phối Gauss. | Hàm chi phí trơn, **không cần** tìm điểm gần nhất bằng KD-tree; phổ biến trong xe tự lái (Autoware). |
| **Correlative CSM** | Chấm điểm vét cạn trên một cửa sổ $(x, y, \theta)$ bằng bản đồ đa phân giải (thô → mịn). | Không sợ khởi tạo kém, **không kẹt cực tiểu cục bộ** → trái tim của `slam_toolbox` và Google Cartographer! |

- **Tối ưu tốc độ thực chiến:** Đám mây điểm LiDAR 3D có 100 000 điểm/vòng quét — không thể chạy ICP trực tiếp! Luôn **hạ mẫu bằng Voxel Grid** (ví dụ 1 điểm mỗi khối $10\text{ cm}$) trước, dựng **KD-tree** ($O(n\log n)$, truy vấn $O(\log n)$), và loại cặp xấu bằng ngưỡng khoảng cách hoặc hàm mất mát bền **Huber / Cauchy** để người đi bộ không kéo lệch vị trí robot.

### 2.3. Cơn ác mộng mang tên "Suy biến hành lang" (Corridor Degeneracy)
Hãy nhìn nửa phải hình trên:
- Robot chạy dọc một hành lang phẳng dài $40\text{ m}$ (không cửa, không cột).
- Độ tin cậy của kết quả scan matching được đo bằng ma trận hiệp phương sai $\approx \sigma^2 (J^T J)^{-1}$ (chính là trọng số cho cạnh trong Pose Graph).
- Theo phương ngang hành lang ($y$): hai bức tường kẹp chặt robot → trị riêng $\lambda_{\max}$ của $J^T J$ rất lớn.
- Theo phương dọc hành lang ($x$): dù robot đứng yên hay tiến lên $2\text{ m}$, lát cắt LiDAR nhìn thấy hai đường thẳng song song **y hệt nhau** → trị riêng nhỏ nhất $\lambda_{\min} \approx 0$!
- **Hậu quả:** Thuật toán ICP vẫn báo "hội tụ hoàn hảo, sai số bằng 0", nhưng robot tưởng mình đứng yên làm bản đồ hành lang $40\text{ m}$ bị co ngắn thành $15\text{ m}$!
- **Cách khắc phục (Zhang & Singh):** Kiểm tra các trị riêng của $J^T J$; bất kỳ hướng riêng nào có $\lambda_i$ nhỏ hơn ngưỡng thì **khóa không cho scan matching cập nhật hướng đó**, mà tin hoàn toàn vào **Encoder bánh xe / IMU**.

---

## 3. Costmap: "Bản đồ nguy hiểm" giúp robot không quẹt tường

Bản đồ SLAM chỉ cho biết ô nào có tường. Nhưng nếu planner chỉ tránh đúng ô tường đó, nó sẽ vẽ đường đi **sát rạt mép tường cách 1 cm** — và thân robot rộng $60\text{ cm}$ sẽ đâm sầm vào tường ngay lập tức!

**Costmap** biến bản đồ vật cản thành trường chi phí từ `0` đến `255` bằng cách "thổi phồng" (inflation) xung quanh mỗi vật cản:

$$\mathrm{cost}(d) = 252\, e^{-k(d - r_{\text{ins}})}, \qquad r_{\text{ins}} < d \le r_{\text{infl}}$$

![Chi phí inflation theo khoảng cách tới vật cản](../images/rb-inflation.svg)

### 3.1. Giải mã từng con số 0 – 255 trong Nav2
- **`254` (Lethal):** Đúng ô có vật cản thật.
- **`253` (Inscribed):** Nằm trong bán kính nội tiếp $r_{\text{ins}}$ của robot. Chỉ cần **tâm robot** bước vào ô `253`, thân robot **chắc chắn va chạm** bất kể xoay hướng nào!
- **`1–252` (Inflation):** Vùng đệm giảm dần theo hàm mũ. Robot *đi vào được* nhưng phải trả chi phí cao hơn — nhờ đó planner tự động giữ khoảng cách an toàn ở giữa hành lang.
- **`0` (Free):** Trống hoàn toàn, đi thoải mái.
- **`255` (Unknown):** Chưa biết.

![Costmap đa lớp và bài toán robot đi qua cửa hẹp 0,9 m](images/rb-real-costmap-doorway.svg)

### 3.2. Bài toán thực chiến: Chỉnh `cost_scaling_factor` ($k$) để robot chịu chui qua cửa hẹp
Hãy nhìn nửa phải hình trên — đây là lỗi kỹ sư Nav2 gặp nhiều nhất khi triển khai thực tế:
- Robot có bán kính nội tiếp $r_{\text{ins}} = 0{,}3\text{ m}$ (đường kính $0{,}6\text{ m}$) cần đi qua **cửa rộng $0{,}9\text{ m}$**.
- Khi robot căn chuẩn giữa cửa, tâm robot cách mỗi bên khung cửa đúng $d = 0{,}45\text{ m}$ (còn dư $15\text{ cm}$ mỗi bên — dư sức qua!).
- **Nếu đặt $k = 3$ (chi phí giảm chậm):** Chi phí ngay giữa cửa là $252\,e^{-3(0{,}45 - 0{,}3)} = \mathbf{160}$. Planner thấy đi qua cửa quá "đắt" nên thà đi vòng $20\text{ m}$ sang lối khác hoặc đứng im báo lỗi!
- **Nếu tăng $k = 10$ (chi phí tụt nhanh khi rời tường):** Chi phí giữa cửa chỉ còn $252\,e^{-10(0{,}15)} = \mathbf{56}$. Planner tạo ra một "thung lũng chi phí thấp" ngay chính giữa cửa, dẫn robot chui qua êm ái!
- **Quy tắc chọn bán kính thổi phồng:** Luôn chọn $r_{\text{infl}} \ge r_{\text{ins}} + \dfrac{\ln(252)}{k} \approx r_{\text{ins}} + \dfrac{5{,}5}{k}$ để chi phí hạ êm về 0, tránh tạo một "bậc thang/vách dựng đứng" ở rìa vùng inflation.

### 3.3. Footprint đa giác và Kiến trúc xếp lớp (Layers)
- Nếu robot hình chữ nhật (ví dụ xe kéo hàng $1{,}2\text{ m} \times 0{,}6\text{ m}$), bán kính nội tiếp $r_{\text{ins}} = 0{,}3\text{ m}$ quyết định vùng cấm tuyệt đối `253`, còn bán kính ngoại tiếp $r_{\text{circ}} \approx 0{,}67\text{ m}$ quyết định vùng nào cần kiểm tra va chạm đầy đủ theo đúng góc xoay $\theta$ của đa giác.
- **Xếp lớp thông minh:** Nav2 cộng gộp **Static Layer** (tường cố định từ bản đồ) + **Obstacle/Voxel Layer** (vật cản mới từ LiDAR/Camera, vừa đánh dấu vừa xóa bằng quét tia) + **Inflation Layer** (thổi phồng lên trên). **Global Costmap** phủ cả nhà kho (cho Planner), còn **Local Costmap** là cửa sổ nhỏ (ví dụ $4\text{ m} \times 4\text{ m}$) cuốn theo robot (cho Controller né người ở tần số 20 Hz).

---

## 4. Lập kế hoạch toàn cục (Global Planning): Tìm đường từ A đến B

Sau khi có Global Costmap, Global Planner tìm một đường đi từ vị trí hiện tại tới điểm đích. Chọn sai planner là lý do kinh điển khiến xe tự hành không thể bám nổi đường vừa vẽ!

![So sánh độ dài dư của lưới và A* 2D vs Hybrid-A*](images/rb-real-global-planners.svg)

### 4.1. Cái giá của việc đi trên lưới: Độ dài dư (Grid Discretization Error)
Hãy nhìn nửa trái hình trên:
- Nếu chỉ cho phép đi **4 hướng** (lên/xuống/trái/phải — khoảng cách Manhattan), để đi chéo 45° từ góc này sang góc kia của hình vuông cạnh $10\text{ m}$, đường thẳng Euclid dài $14{,}14\text{ m}$ nhưng đường lưới 4 hướng dài tới $20\text{ m}$ — **dư tới $\sqrt{2} \approx 41\%$**!
- Nếu cho phép đi **8 hướng** (thêm đường chéo 45°), độ dài dư tối đa giảm mạnh xuống còn **$8{,}2\%$** (xảy ra khi góc đi là $22{,}5^\circ$).
- Tuy nhiên đường lưới vẫn bị gãy khúc răng cưa → trong Nav2, sau khi chạy Dijkstra/A* (NavFn, Smac 2D) ta luôn chạy thêm **Path Smoother** (làm mượt đường cong) hoặc dùng planner any-angle (như Theta*).

### 4.2. Chọn đúng thuật toán cho đúng cấu trúc cơ khí Robot
Hãy nhìn nửa phải hình trên — so sánh xe nâng bánh lái trước (Ackermann) chạy qua khe giữa hai kệ hàng:
- **Dijkstra / A\* (NavFn, Smac 2D):** Tìm trên lưới $(x, y)$, hoàn toàn bỏ qua hướng đầu xe $\theta$ và bán kính quay. Đường đi có thể **rẽ gắt 90° ngay góc kệ** → chỉ hợp với **robot vi sai tròn** có thể đứng yên xoay tại chỗ.
- **Hybrid-A\* (Smac Hybrid-A\*):** Tìm trong không gian liên tục $(x, y, \theta)$ bằng cách nối các **cung tròn Dubins** (chỉ tiến) hoặc **Reeds–Shepp** (tiến và lùi) luôn tôn trọng bán kính quay tối thiểu $R_{\min}$ (ví dụ $1{,}5\text{ m}$). Nhờ đó xe nâng hoặc ô tô tự lái có thể cua mượt hoặc tự biết **lùi đỏ đuôi (3-point turn)** trong ngõ cụt!
- **State Lattice:** Tính sẵn một bộ "động tác mẫu" (motion primitives) phù hợp mọi động học phức tạp (robot hình chữ nhật, bánh omni không đối xứng) rồi ghép lại trên đồ thị.
- **RRT / RRT\* và PRM:** Khi số chiều tăng lên 6–7 (như cánh tay robot 6 khớp), chia lưới 6D sẽ nổ tung bộ nhớ ($100^6 = 10^{12}$ ô!). Ta dùng phương pháp lấy mẫu ngẫu nhiên: **RRT\*** dựng cây tìm kiếm tối ưu tiệm cận cho từng yêu cầu đơn lẻ, còn **PRM** dựng sẵn "mạng đường giao thông" trong môi trường tĩnh để truy vấn lặp lại hàng trăm lần trong vài mili-giây.

---

## 5. Điều khiển cục bộ (Local Control): Biến đường vẽ thành lệnh tốc độ $(v, \omega)$

Global Planner vẽ ra một sợi dây dẫn đường. Nhiệm vụ của **Controller** (chạy 20–50 lần mỗi giây) là tính vận tốc dài $v$ (m/s) và vận tốc góc $\omega$ (rad/s) để robot bám sợi dây đó mà không đâm vào vật cản mới xuất hiện.

### 5.1. Động học robot vi sai (Differential Drive)
Với hai bánh trái/phải cách nhau khoảng cách $b$ (ví dụ $b = 0{,}5\text{ m}$), tốc độ hai bánh $v_l, v_r$ quy đổi trực tiếp thành chuyển động tâm robot:
$$v = \frac{v_r + v_l}{2}, \qquad \omega = \frac{v_r - v_l}{b}$$
Ngược lại, khi Controller xuất ra $(v, \omega)$, firmware điều khiển động cơ tính ngay tốc độ từng bánh: $v_r = v + \frac{b}{2}\omega$ và $v_l = v - \frac{b}{2}\omega$.

### 5.2. Pure Pursuit — Hình học của chiếc cung tròn đuổi mục tiêu
![Hình học của Pure Pursuit](../images/rb-purepursuit.svg)

Robot chọn một điểm mục tiêu nằm trên đường dẫn phía trước cách nó một khoảng **lookahead $L$**, có độ lệch ngang $y_L$ trong hệ tọa độ của robot. Độ cong $\kappa = 1/R$ của cung tròn duy nhất tiếp xúc với hướng xe và đi qua điểm mục tiêu đó là:

$$\kappa = \frac{2 y_L}{L^2} = \frac{2\sin\alpha}{L}, \qquad \omega = v\kappa$$

- **Ví dụ số:** Đặt lookahead $L = 0{,}6\text{ m}$, điểm mục tiêu lệch sang trái $y_L = 0{,}1\text{ m}$. Độ cong cần thiết là $\kappa = \frac{2 \times 0{,}1}{0{,}6^2} = 0{,}56\text{ m}^{-1}$ (tương ứng bán kính cua $R = 1{,}8\text{ m}$). Nếu robot đang chạy $v = 0{,}5\text{ m/s}$, lệnh quay là $\omega = 0{,}5 \times 0{,}56 = 0{,}28\text{ rad/s}$ ($\approx 16^\circ/\text{s}$).

![Lookahead Pure Pursuit, lấy mẫu DWA/MPPI và Quãng đường dừng](images/rb-real-controllers-stopping.svg)

### 5.3. So sánh 4 Controller chủ lực trong Nav2
Hãy nhìn nửa trái hình trên để thấy rõ cá tính của từng bộ điều khiển:
1. **Regulated Pure Pursuit (RPP):** Cải tiến từ Pure Pursuit kinh điển — tự động kéo dài $L$ theo vận tốc $v$, đồng thời **tự giảm tốc độ $v$ khi vào cua gắt** ($\kappa$ lớn) hoặc khi **sắp chạm vật cản** trong costmap. Cực kỳ mượt và ổn định cho robot kho bãi, xe Ackermann.
   - *Chỉnh $L$:* $L$ quá ngắn → robot đánh lái giật cục, dao động hình sin quanh đường; $L$ quá dài → robot **cắt góc** lao thẳng vào cạnh kệ hàng!
2. **DWB / DWA (Dynamic Window Approach):** Chỉ lấy mẫu các cặp $(v, \omega)$ nằm trong **cửa sổ động** mà động cơ thật sự đạt được trong bước thời gian $\Delta t$ (tôn trọng gia tốc tối đa $[v_c \pm a\Delta t]$), mô phỏng thử robot chạy 1,5 giây tới, rồi chấm điểm bằng các hàm *critic* (tránh vật cản, bám đường, hướng về đích). Dễ tinh chỉnh từng tiêu chí nhưng chỉ thử vận tốc hằng trong khoảng ngắn.
3. **MPPI (Model Predictive Path Integral):** Thế hệ mới mạnh nhất trong Nav2 — lấy mẫu hàng nghìn **chuỗi** điều khiển nhiễu ngẫu nhiên trên GPU/SIMD CPU, tính chi phí $S_k$ cho từng quỹ đạo rồi lấy trung bình có trọng số $w_k \propto e^{-(S_k - S_{\min})/\lambda}$. Nhờ tối ưu cả chuỗi hành động (như "né sang trái trước rồi mới vòng về phải"), MPPI xử lý vật cản động (người đi bộ) vượt trội hẳn DWA.
4. **Rotation Shim:** Khi robot đang quay lưng lại với hướng đường đi mới, thay vì cua một vòng rộng dễ quẹt tường, Rotation Shim cho robot vi sai **xoay tại chỗ về đúng hướng đường** trước rồi mới bàn giao cho RPP/DWB/MPPI chạy tiếp.

### 5.4. Quãng đường dừng khẩn cấp: Định luật $v^2$ không thể thương lượng
Nhìn nửa phải hình trên:
$$d_{\text{dừng}} = v\,t_{\text{phản ứng}} + \frac{v^2}{2a}$$
- Ở **$v = 1\text{ m/s}$**, độ trễ cảm biến + điều khiển $t_{\text{phản ứng}} = 0{,}2\text{ s}$ (trôi $0{,}2\text{ m}$), gia tốc phanh an toàn $a = 0{,}5\text{ m/s}^2$ (phanh $1{,}0\text{ m}$) → tổng quãng đường dừng là **$1{,}2\text{ m}$**.
- Nếu kỹ sư hào hứng tăng tốc gấp đôi lên **$v = 2\text{ m/s}$**, quãng đường phanh tăng **gấp 4 lần** thành $4{,}0\text{ m}$ → tổng $d_{\text{dừng}} = \mathbf{4{,}4\text{ m}}$! Nếu Local Costmap chỉ rộng $3\text{ m} \times 3\text{ m}$ (tầm nhìn trước mặt $1{,}5\text{ m}$), robot sẽ **nhìn thấy người đi bộ quá muộn và chắc chắn va chạm**!

---

## 6. Đánh giá quỹ đạo SLAM: Đo sao cho trung thực?

Sau khi xây xong hệ thống SLAM, làm sao chứng minh thuật toán mới chính xác hơn thuật toán cũ? Công cụ tiêu chuẩn công nghiệp là **`evo`**, xoay quanh hai chỉ số cốt lõi **ATE** và **RPE**.

![ATE vs RPE và chọn phép căn chỉnh SE(3), 4-DoF, Sim(3)](images/rb-real-trajectory-eval.svg)

### 6.1. ATE vs RPE — Nhìn hai góc độ khác nhau của sai số
- **ATE (Absolute Trajectory Error):** Sau khi căn chỉnh toàn bộ quỹ đạo ước lượng $\{P_i\}$ khớp lên quỹ đạo chuẩn Ground Truth $\{Q_i\}$ bằng phép biến đổi $S$, ta tính RMSE của khoảng cách giữa từng cặp điểm cùng dấu thời gian:
  $$\mathrm{ATE}_{\text{RMSE}} = \sqrt{\frac{1}{N}\sum_{i=1}^{N} \lVert \mathrm{trans}(Q_i^{-1} S P_i)\rVert^2}$$
  - *Tính chất:* Phản ánh độ nhất quán tổng thể của bản đồ (ví dụ vòng lặp đóng kín tốt không). Nhưng **rất nhạy với 1 lỗi góc sớm**: nếu ngay phút thứ 1 robot bị lệch hướng 3° rồi chạy hoàn hảo 50 m sau đó, cả đoạn đuôi bị vểnh ra xa làm ATE vọt lên hàng mét!
- **RPE (Relative Pose Error):** So sánh chuyển động tương đối trên từng đoạn ngắn $\Delta$ (ví dụ mỗi $1\text{ m}$ hoặc $1\text{ s}$): $(Q_i^{-1}Q_{i+\Delta})^{-1}(P_i^{-1}P_{i+\Delta})$.
  - *Tính chất:* Không phụ thuộc vào phép căn chỉnh toàn cục, đo trực tiếp **độ trôi cục bộ (drift)** — thường báo cáo theo phần trăm quãng đường (ví dụ: trôi $0{,}8\%$ trên $100\text{ m}$ tức lệch $80\text{ cm}$).

### 6.2. Chọn phép căn chỉnh $S$: Đừng vô tình "gian lận" kết quả!
Hãy nhìn nửa phải hình trên — chọn sai bậc tự do căn chỉnh sẽ phá hỏng hoàn toàn ý nghĩa benchmark:
- **$\mathrm{SE}(3)$ (6 bậc tự do — xoay 3D + tịnh tiến 3D):** Bắt buộc cho **LiDAR SLAM, Stereo Camera, RGB-D** vì cảm biến đo trực tiếp khoảng cách thật bằng mét.
- **4-DoF (chỉ xoay Yaw + tịnh tiến $x, y, z$):** Bắt buộc cho **VIO / LIO** (có IMU). Vì gia tốc kế IMU đo vector trọng lực $g$ nên góc nghiêng Roll và Pitch đã quan sát được tuyệt đối — không được phép xoay Roll/Pitch khi căn chỉnh để che lỗi ước lượng trọng lực!
- **$\mathrm{Sim}(3)$ (7 bậc tự do — thêm hệ số tỉ lệ $s$):** **CHỈ** dùng cho **Monocular SLAM** (1 camera đơn không thể biết căn phòng rộng 5 m hay 50 m). Nếu bật cờ `--correct_scale` ($\mathrm{Sim}(3)$) khi chấm điểm LiDAR SLAM, `evo` sẽ tự động phóng to/thu nhỏ bản đồ của bạn để ép ATE nhỏ lại — giấu nhẹm lỗi sai tỉ lệ!

---

## 7. Những cái bẫy thực chiến (Và hậu quả thật khi chạy SLAM & Nav2)

| Lỗi thường gặp | Chuyện gì xảy ra trên Robot thật? | Cách xử lý chuẩn kỹ sư |
|---|---|---|
| **Cây TF sai hoặc lệch dấu thời gian** | Khi robot xoay, bản đồ bị "nhòe quạt" như vết cọ vẽ; scan matching báo lỗi liên tục dù tham số chuẩn. | Kiểm tra `tf2_tools view_frames`, đồng bộ đồng hồ (Chrony/PTP) giữa máy tính và LiDAR trước khi đụng vào bất kỳ tham số nào. |
| **Coi ô chưa biết (`-1` / `255`) là trống (`0`)** | Global Planner tự tin vạch đường lao thẳng vào vùng đen chưa quét (có thể là cầu thang hoặc hố sâu!). | Luôn bật `track_unknown_space: true` trong Costmap và cấm planner đi qua vùng chưa biết trừ khi đang làm bài toán Exploration có chủ đích. |
| **Chỉnh Inflation quá lớn hoặc quá nhỏ** | Quá lớn → cửa rộng $0{,}9\text{ m}$ bị bịt kín, robot đứng chôn chân. Quá nhỏ → robot đi ôm sát tường, quẹt gương/khung xe khi hơi lệch làn. | Tính tay $\mathrm{cost}(d_{\text{cửa}})$ theo công thức $252\,e^{-k(d-r_{\text{ins}})}$ và đảm bảo $r_{\text{infl}} \ge r_{\text{ins}} + 5{,}5/k$. |
| **Lookahead $L$ quá ngắn hoặc quá dài** | Quá ngắn → robot lắc qua lắc lại như rắn bò. Quá dài → robot **cắt cua** húc thẳng vào góc kệ hàng! | Dùng Regulated Pure Pursuit để $L$ tỉ lệ theo tốc độ $v$, kèm kẹp `[min_lookahead, max_lookahead]` và giảm tốc theo độ cong. |
| **Tin tuyệt đối vào scan matching trong hành lang dài** | Robot đi hết hành lang 40 m nhưng trên bản đồ mới đi được 15 m, sau đó nhảy vị trí loạn xạ. | Theo dõi trị riêng nhỏ nhất của $J^T J$ và hợp nhất chặt với Encoder bánh xe + IMU. |
| **Dùng $\mathrm{Sim}(3)$ đánh giá LiDAR SLAM** | Báo cáo ATE đẹp bất thường nhưng mang ra chạy thực tế robot luôn dừng hụt hoặc quá đích $5\%$. | Luôn khóa căn chỉnh $\mathrm{SE}(3)$ cho LiDAR/Stereo và 4-DoF cho VIO/LIO; chạy lặp nhiều lần và ghi rõ cấu hình `evo`. |
| **Quên xử lý kính trong suốt / inox sáng bóng** | Tia laser LiDAR đi xuyên qua cửa kính (không thấy cửa) hoặc phản xạ gương ra vô cực → robot húc vỡ cửa kính! | Kết hợp cảm biến siêu âm / ToF / Bumper cơ học, hoặc vẽ sẵn **Keepout Filter** (vùng cấm) đè lên bản đồ Nav2 tại các vách kính cố định. |

---

## Tóm lại một câu cho mỗi chương

1. **Lưới chiếm dụng:** Dùng log-odds biến cập nhật Bayes thành phép cộng tuyến tính dọc tia Bresenham, nhớ phân biệt ô chưa biết (`-1`) với ô trống (`0`) và kẹp giá trị để bản đồ thích nghi được.
2. **Scan matching:** ICP điểm–mặt hội tụ nhanh hơn điểm–điểm trên tường phẳng, CSM bền với khởi tạo kém, nhưng mọi thuật toán LiDAR đều suy biến trong hành lang dài ($\lambda_{\min}(J^T J) \approx 0$) nếu thiếu Odometry/IMU.
3. **Costmap:** Thổi phồng vật cản thành chi phí `0–255` theo hàm mũ để robot giữ khoảng cách an toàn, trong đó hệ số $k$ quyết định robot có chịu chui qua cửa hẹp hay không.
4. **Lập kế hoạch toàn cục:** Lưới 4/8 hướng tạo đường dài dư và gãy khúc nên cần làm mượt; robot vi sai dùng A* 2D, xe Ackermann bắt buộc dùng Hybrid-A*, còn tay máy nhiều khớp dùng RRT*/PRM.
5. **Điều khiển cục bộ:** Pure Pursuit/RPP bám đường mượt bằng cung tròn lookahead $L$, DWA/MPPI lấy mẫu quỹ đạo để né vật cản động, và tầm nhìn cảm biến phải luôn lớn hơn quãng đường dừng $v t_{\text{phản ứng}} + v^2/(2a)$.
6. **Đánh giá quỹ đạo:** ATE đo độ khớp toàn cục, RPE đo độ trôi cục bộ, và tuyệt đối chọn đúng phép căn chỉnh ($\mathrm{SE}(3)$ cho LiDAR, 4-DoF cho VIO/LIO, chỉ $\mathrm{Sim}(3)$ cho camera đơn).
7. **Lỗi hay gặp:** Trước khi chỉnh tham số phức tạp, hãy luôn kiểm tra TF, đồng bộ thời gian, vùng chưa biết, độ rộng cửa trên costmap và các bề mặt kính phản xạ.
