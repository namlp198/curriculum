# 17. Xử lý ảnh cổ điển — Hiểu sâu qua thế giới thực (Thị giác công nghiệp & Visual SLAM)

> **Tài liệu đồng hành cùng:** [17-xu-ly-anh.md](../17-xu-ly-anh.md) (bản tóm tắt công thức để tra cứu nhanh).
>
> **Cách đọc hiệu quả:** Hãy tưởng tượng xuyên suốt tài liệu này có hai hệ thống chạy thật 24/7: (1) **Camera kiểm tra chất lượng (AOI)** soi bo mạch PCB và chi tiết kim loại trên băng chuyền nhà máy với độ chính xác $0{,}1\text{ mm}$, và (2) **Camera của robot tự hành** chạy **ORB-SLAM** ở 30 khung hình/giây trong nhà kho. Quy ước tọa độ ảnh: mảng `I[y, x]` (hàng $y$ trước, cột $x$ sau), gốc $(0, 0)$ ở góc trên trái, trục $y$ hướng xuống.

---

## 1. Ảnh số: Thứ tự kênh, không gian màu và cú lừa Gamma sRGB

Một bức ảnh không chỉ là mảng số ngẫu nhiên — nó mang theo quy ước vật lý của cảm biến và mắt người. Hiểu sai ngay bước đọc ảnh sẽ làm hỏng toàn bộ pipeline phía sau mà code **không hề báo lỗi**.

![Không gian màu BGR/RGB, HSV tách sáng và mã hóa Gamma sRGB](images/ip-real-color-pipeline.svg)

### 1.1. Đổi sang ảnh xám: Tại sao hệ số của màu xanh lá (G) lớn nhất?
- Chuẩn **BT.601** (OpenCV dùng mặc định trong `cv2.cvtColor`): $Y = 0{,}299R + 0{,}587G + 0{,}114B$.
- Chuẩn **BT.709** (HDTV, sRGB hiện đại): $Y = 0{,}2126R + 0{,}7152G + 0{,}0722B$.
- **Lý do sinh học:** Mắt người nhạy nhất với ánh sáng màu xanh lá (~555 nm) và kém nhạy nhất với màu xanh dương. Nếu bạn lấy trung bình cộng $(R+G+B)/3$, vùng màu xanh dương sẽ sáng bất thường còn vùng màu xanh lá bị tối đi sai tự nhiên.

### 1.2. Thứ tự kênh BGR vs RGB và Không gian HSV
- **Cái bẫy BGR:** OpenCV đọc ảnh theo thứ tự **BGR** (tàn dư lịch sử từ các hãng camera thập niên 1990), trong khi Matplotlib, PIL và hầu hết mô hình PyTorch/YOLO huấn luyện trên **RGB**. Nếu quên đảo kênh, biển báo **STOP màu đỏ** biến thành **màu xanh dương** và mô hình AI tụt độ chính xác một cách âm thầm!
- **Tách màu khỏi độ sáng bằng HSV:** Trên băng chuyền hoặc ngoài trời, khi mây che nắng hay đèn nhà xưởng chớp sáng tối, cả 3 kênh $(R, G, B)$ cùng nhảy loạn xạ. Chuyển sang **HSV (Hue – Saturation – Value)** tách riêng **màu sắc (H)** khỏi **độ sáng (V)**. Trong OpenCV 8-bit, góc màu $0^\circ\text{–}360^\circ$ được chia đôi lưu vào **$H \in [0, 179]$** để vừa khít kiểu `uint8` ($0\text{–}255$). Nhờ vậy, robot bắt cọc tiêu màu cam chỉ cần lọc $H \in [8, 22]$ và $S > 100$ bất chấp nắng hay bóng râm!

### 1.3. Mã hóa Gamma sRGB ($\gamma \approx 2{,}2$) và Bài toán băng thông
- **Tại sao không lưu ánh sáng tuyến tính?** Mắt người phân biệt độ tối rất tinh tế nhưng kém nhạy ở vùng sáng chói. Để tiết kiệm 8 bit/kênh mà không bị sọc màu (banding) ở vùng tối, chuẩn **sRGB** nén ảnh bằng đường cong $\gamma \approx 2{,}2$: một nguồn sáng có **50% cường độ vật lý** không được lưu là `128`, mà được lưu là **`186`** ($0{,}5^{1/2{,}2} \times 255 \approx 186$)!
- **Hệ quả thực tế:** Nếu bạn làm mờ, trộn ảnh (alpha blending) hoặc thu nhỏ ảnh trực tiếp trên giá trị sRGB, vùng giao nhau giữa sọc trắng và đen sẽ bị **tối sẫm sai vật lý**. Các thuật toán đo đạc chính xác và đồ họa 3D luôn chuyển về **không gian tuyến tính** trước khi tính toán rồi mới nén lại sRGB để hiển thị.
- **Băng thông camera thật:** 1 khung hình Full HD màu chưa nén tốn $1920 \times 1080 \times 3\text{ byte} \approx \mathbf{6{,}2\text{ MB}}$. Ở $30\text{ fps}$, luồng dữ liệu đạt **$187\text{ MB/s}$** ($\approx 1{,}5\text{ Gbps}$) — vượt quá khả năng của cáp mạng Gigabit Ethernet (125 MB/s) nếu không dùng nén hoặc hạ độ phân giải/ảnh xám!

---

## 2. Phép toán điểm và phân ngưỡng: Tách vật khỏi nền dưới ánh sáng khắc nghiệt

Phép toán điểm thay đổi từng pixel độc lập dựa vào cường độ hiện tại của nó, còn phân ngưỡng biến ảnh xám thành mặt nạ nhị phân (0 = nền, 255 = vật thể cần đo).

### 2.1. Biến đổi độ sáng và Histogram
- **Kéo giãn tương phản:** $s = (r - r_{\min})\dfrac{L-1}{r_{\max} - r_{\min}}$ — kéo một ảnh mờ đục (ví dụ chỉ nằm trong mức xám 80–140) bung ra hết dải 0–255.
- **Chỉnh Gamma:** $s = (L-1)\left(\dfrac{r}{L-1}\right)^\gamma$. Chọn $\gamma < 1$ (vd $0{,}5$) để **kéo sáng vùng tối** (nhìn rõ biển số xe trong bóng râm) mà không làm cháy lóa vùng sáng.
- **Cân bằng Histogram:** $s_k = (L-1)\,\mathrm{CDF}(r_k)$ — dùng hàm phân bố tích lũy kéo phẳng histogram ra đều khắp 0–255. Tuy nhiên khi áp lên ảnh tối có vùng trời/tường phẳng, nó kéo giãn luôn cả nhiễu cảm biến thành đốm lốm đốm.

### 2.2. Otsu vs Ngưỡng thích nghi (Adaptive) và CLAHE

![Histogram hai đỉnh và ngưỡng Otsu](../images/ip-otsu.svg)

**Thuật toán Otsu** tự động tìm ngưỡng $t$ sao cho hai nhóm pixel (vật và nền) tách biệt nhau rõ nhất — tức cực đại hóa **phương sai giữa hai lớp**:

$$\sigma_B^2(t) = \omega_0(t)\,\omega_1(t)\,\left[\mu_0(t) - \mu_1(t)\right]^2$$

Khi histogram có **hai đỉnh rõ rệt** (như linh kiện tối đặt trên đèn nền backlight trắng đều trong nhà máy), Otsu tìm ra đúng đáy thung lũng giữa hai đỉnh mà không cần con người nhập tay.

![Phân ngưỡng thích nghi dưới ánh sáng lệch và cơ chế CLAHE](images/ip-real-threshold-clahe.svg)

Nhưng hãy nhìn thực tế ở hình trên:
- **Khi đèn chiếu nghiêng (bên trái sáng 220, bên phải tối 95):** Một ngưỡng toàn cục duy nhất (Otsu $t = 140$) sẽ **thất bại thảm hại** — chữ ở bên trái (mức xám 155 > 140) bị xóa trắng hòa vào nền, trong khi nền bên phải (95 < 140) bị biến thành đen thui!
- **Ngưỡng thích nghi (Adaptive Threshold):** Thay vì 1 ngưỡng cho cả ảnh, tại mỗi pixel $(x, y)$, ngưỡng bằng **trung bình (hoặc trung bình Gauss) của vùng lân cận trừ đi hằng số $C$**. Đường ngưỡng uốn lượn bám sát độ sáng nền cục bộ → bắt trọn 100% ký tự và mối hàn từ vùng sáng sang vùng tối!
- **CLAHE (Contrast Limited Adaptive Histogram Equalization):** Chia ảnh thành từng ô nhỏ (ví dụ $8 \times 8$), nhưng **cắt ngọn histogram** ở ngưỡng `clipLimit` rồi rải đều phần cắt cho mọi mức xám trước khi tính CDF. Nhờ đó camera robot đi ra/vào hầm tối thấy rõ chi tiết trong bóng râm mà **không khuếch đại nhiễu hạt** — bí quyết giúp ORB-SLAM trích xuất được đặc trưng ngay cả trong hành lang thiếu sáng!

---

## 3. Lọc không gian: Diệt nhiễu mà không làm hỏng cạnh

Mỗi loại nhiễu ngoài đời thực cần một "khắc tinh" riêng. Dùng nhầm bộ lọc sẽ làm nhòe mờ chi tiết đo đạc hoặc biến nhiễu thành cạnh giả.

![So sánh 4 bộ lọc không gian kinh điển trên đường cắt cạnh](images/ip-real-spatial-filters.svg)

### 3.1. Chọn đúng bộ lọc làm mịn & làm nét
- **Lọc Trung bình (Box):** $\frac{1}{k^2}\mathbf{1}_{k \times k}$. Siêu nhanh (dùng **ảnh tích phân — Integral Image** tính tổng mọi cửa sổ kích thước bất kỳ chỉ tốn đúng $O(1)$ = 4 phép cộng trừ!), nhưng làm nhòe cạnh mạnh và tạo hiện tượng gợn khối vuông.
- **Lọc Gauss ($G_\sigma$):** $G_\sigma(x, y) \propto e^{-(x^2+y^2)/2\sigma^2}$, kích thước kernel $2\lceil 3\sigma\rceil + 1$ (vd $\sigma = 1 \Rightarrow 7\times 7$). Khử nhiễu nhiệt Gauss cực mượt, đẳng hướng theo mọi góc, và **tách được** thành 2 tích chập 1D (ngang rồi dọc) nên giảm số phép tính từ $k^2$ xuống $2k$. Nhược điểm: làm nhòe cạnh sắc.
- **Lọc Trung vị (Median):** Thay pixel giữa bằng giá trị trung vị của cửa sổ. Như thấy ở ô 2 hình trên, nó **diệt sạch 100% nhiễu muối tiêu (salt-and-pepper / điểm ảnh chết)** mà vẫn **giữ nguyên cạnh dựng đứng** — điều mà Gauss không thể làm (Gauss làm nhòe hạt muối tiêu thành một cục bướu!).
- **Lọc Song phương (Bilateral):** Nhân hai trọng số: gần về vị trí ($\sigma_s$) **VÀ** giống về độ sáng ($\sigma_r$). Ở hai bên một mép cạnh sắc, dù pixel rất gần nhau nhưng chênh lệch độ sáng lớn nên trọng số $\approx 0$ → **làm mịn vùng phẳng mà giữ sắc lẹm mép cạnh** (tuy chậm hơn Gauss nhiều lần).
- **Làm nét (Unsharp Mask):** $I_{\text{nét}} = I + \alpha(I - G_\sigma * I)$. Trừ đi bản mờ để lấy phần chi tiết tần số cao rồi cộng khuếch đại lại vào ảnh gốc — giúp chữ khắc laser mờ trên linh kiện nổi bật rõ rệt.

### 3.2. Đạo hàm ảnh: Tại sao cấm lấy đạo hàm trực tiếp trên ảnh thô?

![Đạo hàm của tín hiệu có nhiễu, trước và sau khi làm mịn Gauss](../images/ip-edge.svg)

Hãy nhìn hình trên:
- Đạo hàm nhạy cực độ với thay đổi nhanh — mà **nhiễu cảm biến chính là thay đổi nhanh nhất**! Lấy sai phân thô $I[x+1] - I[x]$ hay dùng bộ lọc **Laplace** (đạo hàm bậc hai) trực tiếp trên ảnh nhiễu sẽ làm nhiễu nổ tung lấn át hoàn toàn cạnh thật.
- **Sobel ($G_x, G_y$):** Khéo léo ghép **làm mịn Gauss 1D** theo phương dọc với **đạo hàm** theo phương ngang trong cùng 1 ma trận $3 \times 3$. Từ đó tính được độ lớn gradient $\sqrt{G_x^2 + G_y^2}$ (độ sắc của cạnh) và hướng $\mathrm{atan2}(G_y, G_x)$ (luôn **vuông góc** với đường cạnh).
- **LoG và DoG:** Muốn dùng đạo hàm bậc hai (Laplace) tìm điểm cắt 0, bắt buộc phải làm mịn Gauss trước (**LoG — Laplacian of Gaussian**). Vì hiệu hai ảnh làm mờ Gauss ở hai tỉ lệ cách nhau $\sigma_2 / \sigma_1 \approx 1{,}6$ (**DoG — Difference of Gaussians**) xấp xỉ rất sát LoG mà tính cực nhanh, DoG đã trở thành nền tảng phát hiện điểm đặc trưng đa tỉ lệ của **SIFT**.
- **Xử lý biên ảnh:** Khi đặt kernel ở mép ảnh, đệm toàn số `0` (đen) sẽ tạo một cạnh giả chạy dọc 4 viền ảnh → OpenCV mặc định dùng **phản xạ gương `BORDER_REFLECT_101`** để tránh lỗi này.

---

## 4. Cạnh, góc và đặc trưng: Đôi mắt định vị của Visual SLAM

Làm sao robot biết góc bàn ở khung hình $t$ chính là góc bàn ở khung hình $t-1$ để tính chuyển động của camera? Ta cần những điểm **định vị được chính xác theo cả 2 chiều** và **nhận ra được khi xoay/phóng to**.

### 4.1. Bộ dò cạnh Canny (4 bước chuẩn mực)
1. **Làm mịn Gauss** để diệt nhiễu trước khi lấy đạo hàm.
2. **Tính Gradient** (Sobel) lấy độ lớn và hướng cạnh.
3. **NMS (Non-Maximum Suppression):** Dọc theo hướng vuông góc với cạnh, chỉ giữ lại đúng pixel có độ lớn gradient lớn nhất cục bộ → **gọt mảnh cạnh dày 5 pixel thành nét sắc đúng 1 pixel**.
4. **Ngưỡng trễ (Hysteresis Thresholding):** Dùng 2 ngưỡng tỉ lệ cao : thấp khoảng $2:1$ đến $3:1$ (vd $150$ và $50$). Điểm vượt $150$ chắc chắn là cạnh mạnh; điểm nằm giữa $50\text{–}150$ **chỉ được giữ lại nếu nó nối liền với một cạnh mạnh** → giữ liền mạch đường viền thật mà loại sạch đốm nhiễu rời rạc!

### 4.2. Góc Harris, Shi–Tomasi và Bài toán khẩu độ (Aperture Problem)

![Harris/Shi-Tomasi và Lowe Ratio Test trong ORB-SLAM](images/ip-real-harris-features.svg)

Xét ma trận cấu trúc $M$ gom tích các đạo hàm trong cửa sổ $w$:

$$M = \sum_{x, y} w \begin{bmatrix} I_x^2 & I_x I_y \\ I_x I_y & I_y^2 \end{bmatrix}, \qquad R = \det M - k\,(\mathrm{tr}\,M)^2,\quad k = 0{,}04\text{–}0{,}06$$

Nhìn nửa trái hình trên (cửa sổ trượt trên khung cửa nhà kho):
- **Vùng phẳng ($\lambda_1, \lambda_2$ cùng nhỏ):** Dịch cửa sổ sang trái, phải, lên, xuống đều thấy một màu trắng y hệt → không thể định vị.
- **Vùng cạnh ($\lambda_1 \gg \lambda_2$):** Dịch vuông góc với cạnh thì thấy đổi màu ngay, nhưng **trượt dọc theo cạnh** thì ảnh trong cửa sổ không hề thay đổi (**bài toán khẩu độ** — giống hệt robot trượt dọc hành lang ở cheatsheet 16!).
- **Góc ($\lambda_1, \lambda_2$ cùng lớn):** Dịch theo **bất kỳ hướng nào** độ sáng cũng thay đổi mạnh → khóa chặt tọa độ $(x, y)$! Harris dùng $R = \lambda_1\lambda_2 - k(\lambda_1+\lambda_2)^2$ để tránh tính căn bậc hai, còn **Shi–Tomasi** dùng thẳng $\min(\lambda_1, \lambda_2)$ (tối ưu hơn cho thuật toán bám điểm quang học Lucas–Kanade KLT).

### 4.3. Mô tả đặc trưng (SIFT / ORB / AKAZE), Ratio Test và Hough
- **SIFT:** Vector 128 số thực, bất biến mạnh với tỉ lệ và góc xoay, so khớp bằng khoảng cách Euclid $L_2$. Chính xác hàng đầu nhưng hơi chậm cho robot thời gian thực không có GPU.
- **ORB (Oriented FAST + Rotated BRIEF):** Vector nhị phân **256 bit** (chỉ 32 byte!), so khớp bằng **khoảng cách Hamming** (1 lệnh `XOR` + `POPCNT` của CPU tính trong vài nano-giây!). Nhanh gấp ~10 lần SIFT → xương sống của **ORB-SLAM2 / ORB-SLAM3** chạy 30 fps trên CPU!
- **AKAZE:** Xây không gian tỉ lệ phi tuyến (giữ sắc cạnh tốt hơn làm mờ Gauss), mô tả nhị phân nhanh.
- **Lowe Ratio Test & RANSAC:** Nhìn nửa phải hình trên — trên bức tường gạch lặp hoa văn, nhiều viên gạch giống hệt nhau nên điểm gần nhất ($d_1 = 28$) và gần nhì ($d_2 = 30$) gần bằng nhau ($d_1/d_2 = 0{,}93 > 0{,}75$) → **loại bỏ ngay** vì quá mơ hồ! Chỉ giữ các cặp độc nhất có $d_1 < 0{,}75\,d_2$, sau đó chạy **RANSAC** với mô hình hình học (Homography hoặc Essential Matrix) để lọc sạch những cặp khớp nhầm cuối cùng.
- **Biến đổi Hough đường thẳng:** Đổi đường thẳng $y = ax + b$ (vỡ khi thẳng đứng $a = \infty$) sang dạng cực $\rho = x\cos\theta + y\sin\theta$. Mỗi pixel cạnh bỏ phiếu cho một đường hình sin trong bảng tích lũy $(\rho, \theta)$; các điểm cùng nằm trên một vạch kẻ làn đường sẽ giao nhau tại **đúng 1 đỉnh phiếu** — phát hiện làn đường kể cả khi vạch bị đứt đoạn hoặc bị xe khác che một phần!

---

## 5. Hình thái học và vùng liên thông: Làm sạch mặt nạ & Đếm linh kiện công nghiệp

Sau khi phân ngưỡng, mặt nạ nhị phân ngoài đời thực luôn lấm tấm bụi trắng trên nền đen và có lỗ đen thủng bên trong vật trắng. **Hình thái học (Morphology)** dùng một "cây chổi" nhỏ (phần tử cấu trúc $B$, ví dụ hình vuông/tròn $3\times 3$ hay $5\times 5$) để dọn dẹp hình dạng cực kỳ gọn gàng.

![Co, giãn, mở, đóng trên ảnh nhị phân](../images/ip-morphology.svg)

### 5.1. Sáu phép toán hình thái học và tác dụng thực chiến
- **Co (Erosion, $A \ominus B$):** Chỉ giữ pixel khi toàn bộ phần tử $B$ nằm gọn trong vật $A$ → gọt mỏng vật, tách hai linh kiện dính hờ và xóa đốm nhiễu nhỏ.
- **Giãn (Dilation, $A \oplus B$):** Phình to vật thêm bán kính của $B$ → nối liền nét đứt, lấp khe hẹp.
- **Mở (Opening, $(A \ominus B) \oplus B$):** Co trước rồi giãn lại → **xóa sạch bụi sáng nhỏ hơn $B$** trong khi **giữ nguyên kích thước vật lớn** (không bị gầy đi như chỉ dùng Co!).
- **Đóng (Closing, $(A \oplus B) \ominus B$):** Giãn trước rồi co lại → **lấp kín các lỗ tối và vết nứt nhỏ** bên trong linh kiện mà không làm phình kích thước ngoài.
- **Gradient hình thái $(A \oplus B) - (A \ominus B)$:** Lấy bản phình trừ bản gọt → ra đúng **đường viền** vật thể.

![Ứng dụng Top-Hat và Moment vùng liên thông trong Thị giác công nghiệp](images/ip-real-morphology-industrial.svg)

- **Top-Hat ($A - (A \circ B)$):** Nhìn nửa trái hình trên — một tấm kim loại cong bị đèn chiếu sáng rực ở giữa, tối ở hai mép, nhưng có 2 vết xước sáng mảnh. Phép Mở $(A \circ B)$ với $B$ lớn hơn bề rộng vết xước sẽ xóa vết xước và trả về đúng **bản ước lượng nền sáng cong**. Lấy ảnh gốc trừ nền $A - (A \circ B)$ làm phẳng nền về 0, để lại 2 vết xước nổi bật đều tăm tắp!

### 5.2. Vùng liên thông (Connected Components) và Moment
Nhìn nửa phải hình trên — bài toán cánh tay robot Delta gắp linh kiện chạy trên băng chuyền:
- **Kề 4 vs Kề 8:** Hai pixel chạm nhau ở góc chéo là **2 vật rời** theo kề 4, nhưng là **1 vật liền** theo kề 8. Luôn dùng nghịch nhau giữa vật và nền (vật kề 8 thì nền kề 4) để tránh nghịch lý tô-pô (đường biên khép kín nhưng nền vẫn lọt qua được!).
- **Moment ảnh:** Từ mỗi vùng liên thông, ta tính tức thì:
  - Diện tích $m_{00} = \sum I(x, y)$ (dùng lọc bỏ hạt bụi nhỏ hơn 50 pixel).
  - **Trọng tâm** $(c_x, c_y) = (m_{10}/m_{00},\ m_{01}/m_{00})$ — chính là tọa độ tâm hút chân không gửi thẳng xuống bộ điều khiển cánh tay robot!

---

## 6. Biến đổi hình học và đa tỉ lệ: Xoay, nắn phối cảnh & Kim tự tháp ảnh

![Phân cấp biến đổi hình học, Ánh xạ ngược, Kim tự tháp và Lấy nét Laplace](images/ip-real-geom-quality.svg)

### 6.1. Thang bậc 5 phép biến đổi hình học (2 → 8 bậc tự do)
Nhìn nửa trái hình trên — càng nhiều bậc tự do, phép biến đổi càng linh hoạt nhưng giữ lại càng ít tính chất hình học:
1. **Tịnh tiến (2 DoF):** Chỉ dịch $(t_x, t_y)$. Giữ nguyên mọi thứ (hướng, kích thước, hình dạng).
2. **Euclid / Cứng (3 DoF):** Xoay $\theta$ + tịnh tiến. Giữ nguyên độ dài và góc (như chuyển động linh kiện phẳng trên băng chuyền).
3. **Đồng dạng (4 DoF):** Thêm tỉ lệ $s$. Giữ nguyên góc và tỉ lệ cạnh.
4. **Affine (6 DoF):** Thêm trượt xiên (shear) và co giãn không đều. Hình vuông thành hình bình hành — vẫn giữ các **đường song song** và tỉ lệ đoạn thẳng trên cùng một đường.
5. **Homography / Phối cảnh (8 DoF):** Ma trận $3 \times 3$ (chuẩn hóa 1 hệ số). Đường song song có thể hội tụ tại điểm tụ, chỉ còn giữ nguyên **đường thẳng**! Đây là phép tính biến ảnh camera nhìn xiên mặt đường thành **ảnh nhìn từ trên xuống (Bird's-Eye View — BEV)** hoặc ghép ảnh panorama.

### 6.2. Ánh xạ ngược (Backward Mapping) và Nội suy
- **Tại sao không dùng ánh xạ xuôi?** Nếu duyệt từng pixel $(x, y)$ của ảnh nguồn rồi đẩy sang ảnh đích $(x', y') = T(x, y)$, khi phóng to hoặc xoay, nhiều ô trên ảnh đích sẽ không có pixel nào rơi vào → tạo đầy **lỗ đen (holes)**!
- **Ánh xạ ngược:** Duyệt từng pixel nguyên $(x', y')$ trên **ảnh đích**, tính ngược vị trí thực $(x, y) = T^{-1}(x', y')$ trên ảnh nguồn rồi **nội suy**:
  - **Gần nhất (`INTER_NEAREST`):** Bắt buộc khi biến đổi **ảnh nhãn phân vùng (segmentation mask)**! Nếu dùng song tuyến trên nhãn (nhãn 0 = nền, nhãn 2 = người), đường biên sẽ sinh ra nhãn giả `1` (xe hơi)!
  - **Song tuyến (`INTER_LINEAR`):** Cân bằng tốt giữa tốc độ và độ mượt (mặc định khi phóng to/xoay).
  - **Song lập phương (`INTER_CUBIC`):** Mượt và nét hơn, nhưng có thể tạo viền vọt lố nhẹ (ringing) ở cạnh tương phản cao.
  - **Khi thu nhỏ ảnh:** Phải dùng **`INTER_AREA`** (hoặc làm mờ Gauss trước) để chống **chồng phổ (aliasing)** — tránh vân moiré và răng cưa chớp nháy.

### 6.3. Kim tự tháp ảnh (Image Pyramid): Chỉ tốn thêm 33% RAM!
Trong Optical Flow (KLT) hay ORB-SLAM, nếu robot chạy nhanh làm vật thể nhảy tới 30 pixel giữa 2 khung hình, cửa sổ tìm kiếm nhỏ sẽ bị trượt mất dấu. Ta tạo **kim tự tháp ảnh** (mỗi tầng giảm một nửa chiều rộng và chiều cao): tìm chuyển động thô ở tầng đỉnh (30 pixel chỉ còn 3–4 pixel!) rồi tinh chỉnh dần xuống tầng gốc.
- **Chi phí bộ nhớ cực rẻ:** Tổng diện tích mọi tầng là chuỗi hình học:
  $$1 + \frac{1}{4} + \frac{1}{16} + \frac{1}{64} + \dots = \frac{1}{1 - 1/4} = \frac{4}{3} \approx 1{,}33\times$$
  Tức lưu cả một kim tự tháp vô hạn tầng cũng **chỉ tốn thêm tối đa 33% RAM** so với ảnh gốc!

---

## 7. Chất lượng ảnh: Đo độ mờ, nhiễu và giới hạn vật lý của cảm biến

Trong thị giác công nghiệp và nén ảnh, ta cần những thước đo định lượng rõ ràng thay vì nhìn bằng mắt:

| Chỉ số | Công thức / Bản chất | Con số thực tế cần nhớ |
|---|---|---|
| **PSNR** | $10\log_{10}\dfrac{\mathrm{MAX}^2}{\mathrm{MSE}}$ (đơn vị dB) | Với ảnh 8-bit ($\mathrm{MAX}=255$): **30 dB** ứng với sai số $\mathrm{RMSE} \approx 8$ mức xám (bắt đầu thấy lỗi nén); **40 dB** ứng với $\mathrm{RMSE} \approx 2{,}6$ (mắt thường khó phân biệt với ảnh gốc). |
| **SSIM** | So sánh cục bộ **độ sáng**, **tương phản** và **cấu trúc** (tối đa = 1). | Hai ảnh bị dịch 1 pixel hoặc tăng sáng nhẹ có PSNR tụt thê thảm nhưng mắt thấy y hệt → **SSIM** phản ánh cảm nhận người tốt hơn nhiều. |
| **Độ nét (Autofocus)** | **Phương sai của ảnh Laplace** $\mathrm{Var}(\nabla^2 I)$ (xem góc dưới phải hình trên). | Ảnh nét có cạnh gắt → đáp ứng Laplace lớn → phương sai đạt đỉnh! Động cơ ống kính chỉ việc quét vị trí tìm đỉnh phương sai Laplace để lấy nét tự động (chỉ so sánh trên **cùng một cảnh**). |
| **Nhiễu photon (Shot noise)** | Giới hạn vật lý lượng tử: $\mathrm{SNR} = \sqrt{N}$ với $N$ electron thu được. | Thu được $10\,000\text{ e}^-$ cho $\mathrm{SNR} = 100$ (**40 dB**). Trong phòng tối chỉ thu được $100\text{ e}^-$ → $\mathrm{SNR} = 10$ (20 dB): không thuật toán nào cứu nổi nếu không tăng ánh sáng hoặc mở khẩu/tăng phơi sáng! |

---

## 8. Những cái bẫy thực chiến (Và hậu quả thật trong OpenCV / Computer Vision)

| Lỗi trong code | Chuyện gì xảy ra trên thực tế? | Cách sửa đúng |
|---|---|---|
| **Lẫn BGR và RGB** | OpenCV đọc BGR, đưa thẳng vào PyTorch/Matplotlib → màu đỏ và xanh dương hoán đổi, mô hình AI tụt mAP âm thầm không báo lỗi. | Luôn chuyển tường minh `cv2.cvtColor(img, cv2.COLOR_BGR2RGB)` ngay sau `cv2.imread`. |
| **Tràn số `uint8` (Wrap-around vs Saturation)** | Trong NumPy: `uint8(250) + uint8(10) = 4` (vùng trắng sáng đột ngột biến thành đen kịt!); còn `cv2.add` bão hòa về `255`. | Chuyển sang `np.int16` hoặc `np.float32` trước mọi phép cộng, trừ ảnh (đặc biệt khi tính sai phân khung hình!). |
| **Nhầm `(x, y)` với `(hàng, cột)`** | NumPy đánh chỉ số `img[y, x]` (hàng trước, cột sau), nhưng hàm vẽ OpenCV `cv2.circle(img, (x, y), ...)` lại nhận `(cột, hàng)` → vẽ sai vị trí hoặc crash `IndexError` trên ảnh chữ nhật! | Ghi nhớ thần chú: **Mảng là `[y, x]` (H, W); Hình học vẽ là `(x, y)` (W, H)**. |
| **Thu nhỏ ảnh không lọc trước** | Vạch kẻ, lưới tản nhiệt, chân chip trên PCB xuất hiện vân moiré ngoằn ngoèo và cạnh răng cưa. | Dùng `cv2.resize(..., interpolation=cv2.INTER_AREA)` khi thu nhỏ. |
| **Lấy đạo hàm khi chưa làm mịn** | Nhiễu cảm biến lấn át hoàn toàn đường biên thật. | Dùng Sobel, Scharr, Canny hoặc làm mờ Gauss trước khi lấy Laplace (LoG). |
| **Phân ngưỡng cố định dưới ánh sáng thay đổi** | Đèn nhà xưởng sáng/tối đi một chút hoặc bóng người đi ngang là hệ thống đếm lỗi sạch! | Dùng Otsu, ngưỡng thích nghi, Top-Hat — hoặc **kiểm soát chiếu sáng bằng đèn vòng/đèn nền + che chắn ánh sáng ngoài** (luôn là giải pháp rẻ và bền nhất trong thị giác công nghiệp!). |
| **Phân ngưỡng hoặc đo đạc trên ảnh nén JPEG** | Thuật toán nén JPEG tạo các khối vuông $8 \times 8$ và nhiễu viền quanh chữ → phân ngưỡng sinh ra đường biên giả sai lệch hàng pixel! | Luôn lưu/truyền ảnh **không nén (RAW, BMP, PNG)** cho mọi bài toán đo lường kích thước và kiểm tra lỗi AOI. |

---

## Tóm lại một câu cho mỗi chương

1. **Ảnh số:** Chú ý thứ tự kênh BGR/RGB, dùng HSV để tách màu khỏi biến thiên độ sáng, và nhớ sRGB có đường cong gamma $\approx 2{,}2$ nên cần tuyến tính hóa khi trộn/làm mờ chuẩn vật lý.
2. **Phép toán điểm & Phân ngưỡng:** Otsu tự tìm ngưỡng tốt khi histogram có hai đỉnh rõ; khi ánh sáng không đều phải dùng ngưỡng thích nghi và CLAHE để tăng tương phản mà không khuếch đại nhiễu.
3. **Lọc không gian:** Gauss khử nhiễu nhiệt nhưng làm nhòe cạnh, Median diệt sạch nhiễu muối tiêu, Bilateral mịn vùng phẳng mà giữ cạnh, và luôn làm mịn trước khi lấy đạo hàm.
4. **Cạnh, góc & Đặc trưng:** Canny gọt cạnh sắc 1 pixel bằng NMS và ngưỡng trễ; Harris/Shi–Tomasi tìm góc khóa 2 chiều ($\lambda_1, \lambda_2$ lớn); ORB + Lowe Ratio Test + RANSAC là bộ khung thời gian thực của Visual SLAM.
5. **Hình thái học & Vùng liên thông:** Mở xóa bụi sáng, Đóng lấp lỗ tối, Top-Hat tách lỗi nhỏ trên nền sáng cong, còn Moment vùng liên thông cho thẳng diện tích và trọng tâm để tay máy gắp vật.
6. **Biến đổi hình học & Đa tỉ lệ:** Nắm rõ thang bậc 2→8 DoF (đến Homography chiếu phối cảnh), dùng ánh xạ ngược để không thủng lỗ, `INTER_AREA` khi thu nhỏ, và kim tự tháp ảnh chỉ tốn thêm tối đa 33% RAM.
7. **Chất lượng ảnh:** PSNR đo sai số pixel (30–40 dB), SSIM gần cảm nhận người, phương sai Laplace dùng lấy nét tự động, còn nhiễu photon $\sqrt{N}$ là giới hạn vật lý của cảm biến thiếu sáng.
8. **Lỗi hay gặp:** Tránh nhầm BGR/RGB, tràn số `uint8`, lộn `[y, x]` với `(x, y)`, ảnh nén JPEG khi đo đạc, và đừng quên rằng chiếu sáng tốt luôn thắng mọi thuật toán vá lỗi!
