# 10. Học máy và mạng nơ-ron — Hiểu sâu qua thế giới thực (Robot tự hành, Computer Vision & AI Engineering)

> **Tài liệu đồng hành cùng:** [10-hoc-may.md](../10-hoc-may.md) (bản tóm tắt công thức để tra cứu nhanh).
>
> **Cách đọc hiệu quả:** Hãy tưởng tượng xuyên suốt tài liệu này có **một hệ thống nhận thức của robot giao hàng tự hành** chạy trên mạch nhúng **Jetson Orin** ở tốc độ **30 FPS** (mỗi khung hình chỉ có **33 ms** ngân sách tính toán): camera trước phân loại và phát hiện người đi bộ/biển báo, phân đoạn làn đường, theo dõi quỹ đạo từng vật thể, đồng thời kết nối với một mô hình ngôn ngữ/thị giác lớn (VLM/LLM) để nhận lệnh người vận hành. Mọi công thức từ hàm mất mát, lan truyền ngược, tích chập, attention đến lượng tử hóa INT8 đều là thứ trực tiếp quyết định robot **nhìn đúng ở 30 FPS** hay **đâm vào thùng hàng**.

---

## 1. Khung bài toán: Mạng nơ-ron thực chất đang tối ưu điều gì?

$$
\min_\theta \frac{1}{n}\sum_{i=1}^{n} \ell(f_\theta(x_i), y_i) + \lambda\Omega(\theta)
$$

Mọi bài toán học có giám sát — từ phân loại ảnh biển báo, dự đoán vận tốc xe đến huấn luyện LLM — đều chỉ là cuộc kéo co giữa hai lực:
- **Số hạng mất mát dữ liệu $\frac{1}{n}\sum \ell(f_\theta(x_i), y_i)$:** Ép mô hình $f_\theta$ khớp sát các mẫu huấn luyện $(x_i, y_i)$ đã thu thập.
- **Số hạng hiệu chỉnh $\lambda\Omega(\theta)$ (Regularization):** Sợi dây cương giữ cho các trọng số $\theta$ không "học vẹt" theo nhiễu của từng ảnh (ví dụ: nhớ luôn cả vết bẩn trên kính camera hay ánh nắng buổi sáng hôm quay dữ liệu).

![Khớp thiếu, vừa và quá khớp](../images/ml-fit.svg)

### 1.1. Phân rã Bias – Variance nhìn từ camera robot
Với sai số bình phương: $\text{Sai số kỳ vọng} = \text{Bias}^2 + \text{Variance} + \text{Nhiễu không khử được}$.
- **Khớp thiếu (High Bias):** Mạng quá nhỏ (ví dụ mạng nông chỉ 2 tầng tích chập để nhận diện 80 loại vật thể ngoài đường). Trên cả tập train lẫn tập validation, độ chính xác đều lẹt đẹt 55% — mô hình không đủ sức chứa để học hình dạng vật thể.
- **Khớp vừa (Điểm ngọt):** Đủ sâu để hiểu đặc trưng tổng quát (bánh xe, dáng người, biển tròn viền đỏ) mà bỏ qua nhiễu nền.
- **Quá khớp (High Variance):** Mạng 50 triệu tham số nhưng chỉ huấn luyện trên 500 ảnh nhà kho. Train đạt 99,8%, nhưng ra hành lang khác ánh sáng thì rớt xuống 62% — mô hình đã "thuộc lòng" từng bức ảnh train.
- **Nhiễu không khử được:** Ảnh mờ do rung động cơ ở tốc độ cao hoặc vật bị che kín 95% — ngay cả con người cũng không thể đoán chắc 100%.

### 1.2. Chẩn đoán thực chiến trong phòng lab
| Dấu hiệu quan sát | Chẩn đoán thật sự | Hành động sửa ngay |
|---|---|---|
| Train mAP 42%, Val mAP 40% | **Khớp thiếu** | Dùng backbone lớn hơn (ResNet-18 → ResNet-50), giảm $\lambda$, tăng thời gian train, kiểm tra xem ảnh đầu vào có bị resize quá bé (như 64×64) mất hết chi tiết không. |
| Train mAP 96%, Val mAP 68% | **Quá khớp** | Thu thêm dữ liệu, bật augmentation (đổi sáng, lật ngang, mosaic), tăng weight decay / dropout, dùng **dừng sớm (early stopping)**. |
| Val mAP 94%, chạy ngoài kho còn 55% | **Lệch phân phối hoặc rò rỉ dữ liệu** | Rất có thể bạn đã chia ngẫu nhiên các khung hình liên tiếp của cùng 1 video (frame 100 vào train, frame 101 vào val!). Phải chia theo **ngày quay, nhà kho hoặc robot khác nhau**. |

---

## 2. Hàm mất mát: Dạy mô hình biết cái gì "đắt giá" trong thế giới thực

Chọn hàm mất mát không phải là chuyện hình thức — đó là cách bạn **định nghĩa hình phạt** khi robot đoán sai.

![Các hàm mất mát thực chiến: Focal Loss, Dice và InfoNCE](images/ml-real-losses.svg)

### 2.1. Hồi quy: Khi nào dùng MSE, khi nào dùng L1 / Huber?
- **MSE $(y - \hat{y})^2$** (giả định nhiễu Gaussian): Phạt sai số theo bình phương. Nếu một phép đo LiDAR bị nhiễu đột biến (outlier) lệch 5 mét, bình phương thành $25$ — một điểm nhiễu đơn lẻ đủ sức kéo lệch cả mô hình!
- **L1 $|y - \hat{y}|$ và Huber (Smooth L1):** Phạt tuyến tính với sai số lớn nên cực kỳ bền vững trước outlier. Trong phát hiện vật thể (Faster R-CNN, YOLO), hồi quy tọa độ hộp luôn dùng **Smooth L1 / Huber** hoặc trực tiếp dùng **IoU loss** thay vì MSE.

### 2.2. Phân loại & Phép màu đạo hàm của Softmax + Cross-Entropy
$$
\mathrm{softmax}(z)_i = \frac{e^{z_i}}{\sum_j e^{z_j}}, \qquad \frac{\partial \ell_{CE}}{\partial z} = \hat{p} - y_{\text{onehot}}
$$
- **Tại sao công thức đạo hàm này lại đẹp đến vậy?** Giả sử mô hình dự đoán xác suất "người đi bộ" là $\hat{p} = 0{,}2$ trong khi nhãn thật là $y = 1$. Gradient đẩy vào logit đúng bằng $0{,}2 - 1 = -0{,}8$ (tỉ lệ trực tiếp với độ sai!). Dù xác suất rất gần 0, gradient không bị triệt tiêu như khi dùng MSE trên sigmoid.
- **Label smoothing ($\varepsilon = 0{,}1$):** Thay vì ép nhãn đúng cứng nhắc là `1,0` và các nhãn khác `0,0` (khiến trọng số phình vô hạn để đẩy logit lên $+\infty$), ta đặt nhãn đúng thành $1 - \varepsilon + \varepsilon/K$ (ví dụ 0,91 với $K=10$) và các lớp khác $\varepsilon/K$ (0,01). Kết quả: mô hình bớt "tự tin thái quá" và tổng quát hóa tốt hơn.

### 2.3. Bốn hàm mất mát chuyên dụng trong CV & AI hiện đại
1. **Focal Loss $-(1 - \hat{p}_y)^\gamma \ln \hat{p}_y$ (Nhìn Panel 1 hình trên):** Trên một bức ảnh đường phố 1280×720, bộ phát hiện một giai đoạn (RetinaNet, YOLO) sinh ra ~100.000 ô ứng viên, trong đó **99,9% là nền đường dễ đoán** ($\hat{p}_y \approx 0{,}9$). Với Cross-Entropy thường, tổng loss của 99.900 ô nền dễ lấn át hoàn toàn 10 ô người đi bộ! Focal Loss (với $\gamma = 2$) nhân thêm $(1 - 0{,}9)^2 = 0{,}01$ — **nén loss của mẫu dễ xuống 100 lần**, buộc mạng dồn toàn lực vào các vật thể khó và hiếm.
2. **IoU / GIoU / DIoU / CIoU Loss:** Tối ưu trực tiếp độ chồng lấp diện tích hộp thay vì tối ưu 4 con số $(x, y, w, h)$ rời rạc. Khi hai hộp không chạm nhau ($\text{IoU} = 0$, gradient biến mất), **GIoU** thêm hộp bao ngoài cùng, **DIoU** thêm khoảng cách hai tâm, còn **CIoU** thêm cả tỉ lệ khung hình $w/h$ để hộp hội tụ nhanh và khít hơn.
3. **Dice Loss $1 - \dfrac{2|A \cap B|}{|A| + |B|}$ (Nhìn Panel 2 hình trên):** Khi phân đoạn vết nứt mặt đường hoặc vạch kẻ nhỏ chỉ chiếm **2% tổng pixel**, một mô hình "lười biếng" đoán toàn bộ là nền vẫn đạt **98% pixel accuracy**, nhưng **Dice = 0** (Loss = 1,0 — phạt tối đa!). Thực tế kỹ sư thường cộng **Cross-Entropy + Dice Loss** để vừa ổn định gradient ban đầu, vừa bắt dính các vùng nhỏ.
4. **InfoNCE & Chưng cất tri thức (Distillation):**
   - **InfoNCE** (Panel 3 hình trên, nền tảng của CLIP, DINOv2, SimCLR): Kéo hai góc nhìn của cùng một vật thể (cặp dương) lại gần nhau và đẩy toàn bộ mẫu khác trong batch (mẫu âm) ra xa. Nhiệt độ $\tau$ nhỏ (ví dụ $0{,}07$) làm softmax sắc hơn, tập trung phạt nặng các mẫu âm "na ná" mẫu dương.
   - **Chưng cất (Distillation):** Muốn nén mạng giáo viên lớn (ResNet-101, chạy 40 ms) xuống mạng học sinh nhỏ (MobileNet, chạy 5 ms trên Jetson), ta dạy học sinh bắt chước cả **phân bố xác suất mềm $p_t^{(T)}$** của giáo viên (chia logit cho nhiệt độ $T \approx 4$ để lộ ra tri thức ẩn: "ảnh con chó này hơi giống con cáo 15%, không hề giống xe tải 0,001%"). Nhân $T^2$ để giữ độ lớn gradient không đổi khi tăng $T$.

### 2.4. Hiệu chỉnh L2, L1 và AdamW
- **L2 (Weight Decay):** Co đều mọi trọng số về gần 0, tránh một vài trọng số quá lớn gây nhạy với nhiễu.
- **L1:** Tạo ra nghiệm thưa (nhiều trọng số bằng đúng 0) — hữu ích khi muốn chọn lọc đặc trưng.
- **Tại sao phải dùng AdamW thay vì Adam + L2?** Trong Adam truyền thống, số hạng L2 bị đưa vào gradient $g$ rồi chia cho $\sqrt{\hat{v}}$ — khiến các trọng số có gradient lớn lại bị co ít hơn! **AdamW** tách riêng bước co trọng số ($\theta \leftarrow (1 - \eta\lambda)\theta$) khỏi bước cập nhật thích nghi của Adam, giúp Transformer và CNN hiện đại tổng quát hóa tốt hơn rõ rệt.

---

## 3. Mạng nơ-ron và lan truyền ngược: Dòng chảy tín hiệu lỗi

Tầng $l$: $z^l = W^l a^{l-1} + b^l$, $a^l = g(z^l)$. Đặt $\delta^l = \partial \ell / \partial z^l$:
$$
\delta^{l} = (W^{l+1})^T \delta^{l+1} \odot g'(z^l), \qquad \frac{\partial\ell}{\partial W^l} = \delta^l (a^{l-1})^T, \qquad \frac{\partial\ell}{\partial b^l} = \delta^l
$$

![Lan truyền ngược trên đồ thị tính toán nhỏ](../images/ml-backprop.svg)

### 3.1. Hiểu trực quan: "Ai phải chịu trách nhiệm cho sai số?"
Hãy hình dung một dây chuyền lắp ráp 50 công đoạn (mạng 50 tầng). Cuối dây chuyền, sản phẩm bị lệch 5 mm (loss $\ell$).
- **Lan truyền xuôi (Forward):** Dữ liệu ảnh đi từ tầng 1 → tầng 50 để ra dự đoán, đồng thời lưu lại các giá trị trung gian $a^l$ trong VRAM (đó là lý do **huấn luyện tốn VRAM gấp 4–8 lần suy luận**!).
- **Lan truyền ngược (Backward):** Áp dụng quy tắc chuỗi từ tầng 50 lùi về tầng 1. Mỗi nút nhận "mức độ trách nhiệm" $\delta^{l+1}$ từ phía sau, nhân với đạo hàm cục bộ $g'(z^l)$ của chính mình, rồi truyền tiếp về trước.

![Các hàm kích hoạt và đạo hàm](../images/ml-activations.svg)

### 3.2. Chọn hàm kích hoạt & Khởi tạo trọng số: Giữ tín hiệu không chết yểu
Nhìn hình đạo hàm phía trên, bạn sẽ hiểu ngay tại sao mạng 20 tầng dùng Sigmoid thời xưa không thể train nổi:
- **Sigmoid:** Đạo hàm lớn nhất chỉ là **$0{,}25$**. Khi đi ngược qua 20 tầng, tín hiệu gradient bị nhân $0{,}25^{20} \approx 9 \times 10^{-13}$ → **gradient biến mất hoàn toàn**, các tầng đầu gần như đứng yên bất động! Vì vậy Sigmoid ngày nay chỉ dùng ở **tầng đầu ra hai lớp** hoặc **cổng (gate)** trong LSTM/SiLU.
- **ReLU:** Với $z > 0$, đạo hàm bằng đúng **$1$** → gradient đi ngược xuyên qua nhiều tầng không bị suy hao. Nhược điểm: nếu learning rate quá lớn đẩy $z < 0$ cho mọi mẫu, đạo hàm bằng $0$ vĩnh viễn → **"nơ-ron chết" (Dead ReLU)**.
- **GELU / SiLU (Swish):** Phiên bản làm mượt của ReLU, có vùng âm cong nhẹ cho phép một ít gradient đi qua — mặc định trong Transformer (BERT, GPT, ViT) và YOLOv8/v11.
- **Khởi tạo Xavier ($2/(n_{in}+n_{out})$) vs He ($2/n_{in}$):** Nếu khởi tạo trọng số quá lớn, tín hiệu tăng vọt thành `NaN` sau 10 tầng; quá nhỏ thì tụt về 0. Vì ReLU cắt bỏ nửa âm (mất một nửa phương sai), **khởi tạo He** nhân đôi phương sai lên $2/n_{in}$ để giữ phương sai tín hiệu ổn định bằng 1 xuyên suốt mạng sâu.

### 3.3. Adam: Tự chỉnh tốc độ bước cho từng tham số
Trong mạng nơ-ron, có trọng số nhận gradient rất lớn ở mọi bước (ví dụ trọng số nền ảnh), có trọng số chỉ thỉnh thoảng nhận gradient nhỏ (ví dụ lớp biển báo hiếm).
- **$m$ (Moment bậc 1, $\beta_1 = 0{,}9$):** Quán tính trung bình trượt của gradient — giúp băng qua các rãnh nhiễu.
- **$v$ (Moment bậc 2, $\beta_2 = 0{,}999$):** Trung bình trượt của bình phương gradient — đo "độ lớn thường xuyên" của gradient tại từng tham số.
- Chia $\hat{m} / (\sqrt{\hat{v}} + \epsilon)$ giúp **giảm bước nhảy** ở các chiều gradient lớn và **phóng đại bước nhảy** ở các chiều gradient nhỏ. Hiệu chỉnh độ chệch $1 - \beta^t$ là bắt buộc ở vài bước đầu vì $m_0 = v_0 = 0$.

---

## 4. Chuẩn hóa, kiến trúc và học chuyển giao

![Chuẩn hóa BatchNorm/LayerNorm/GroupNorm và LoRA hạng thấp](images/ml-real-norm-lora.svg)

### 4.1. Tại sao chuẩn hóa (Normalization) là bắt buộc trong mạng sâu?
Khi các tầng đầu cập nhật trọng số, phân phối đầu vào của các tầng sau liên tục dịch chuyển. Công thức chuẩn hóa $y = \gamma \frac{x - \mu}{\sqrt{\sigma^2 + \epsilon}} + \beta$ kéo phân phối về trung bình 0, phương sai 1, rồi cho phép mạng tự học lại độ co giãn $\gamma$ và độ dịch $\beta$ phù hợp.

Nhìn nửa trái hình trên để chọn đúng loại cho bài toán của bạn:
- **BatchNorm:** Tính $\mu, \sigma$ trên cả batch $N$ và không gian $H \times W$ cho từng kênh. Rất tốt cho CNN phân loại ảnh (batch 32–256). **Cạm bẫy thực chiến:** Khi huấn luyện phát hiện vật thể hoặc phân đoạn ảnh độ phân giải cao (1024×1024), GPU chỉ chứa nổi **batch = 2 hoặc 4** → ước lượng $\mu, \sigma$ trên 2 ảnh nhiễu kinh khủng làm mô hình học hỏng!
- **GroupNorm:** Chia số kênh (ví dụ 64 kênh) thành các nhóm nhỏ (ví dụ 32 nhóm, mỗi nhóm 2 kênh) và chuẩn hóa **trên từng ảnh độc lập**. Không phụ thuộc batch size → cứu tinh cho Detection/Segmentation khi batch nhỏ.
- **LayerNorm & RMSNorm:** Chuẩn hóa mọi đặc trưng của **một token độc lập**, hoàn toàn không phụ thuộc batch hay độ dài chuỗi → mặc định của Transformer. **RMSNorm** bỏ luôn bước trừ trung bình $\mu$, chỉ chia cho $\sqrt{\frac{1}{d}\sum x_i^2 + \epsilon}$ — tiết kiệm ~10–15% thời gian tính toán chuẩn hóa mà chất lượng tương đương (dùng trong Llama, Qwen, Gemma).
- **Dropout (tỉ lệ $p$):** Khi train, tắt ngẫu nhiên tỉ lệ $p$ nơ-ron và nhân các nơ-ron còn lại với $1/(1-p)$ (inverted dropout) để giá trị kỳ vọng không đổi. Khi suy luận (`model.eval()`), tắt dropout để mọi nơ-ron cùng làm việc.

### 4.2. Bốn kiến trúc xương sống (Backbone) định hình CV hiện đại
- **ResNet ($y = x + F(x)$):** Trước ResNet, mạng 56 tầng còn có **sai số train cao hơn** mạng 20 tầng vì gradient khó truyền qua 56 phép nhân liên tiếp. Kết nối tắt $+x$ tạo một **"đường cao tốc" cho gradient**: $\frac{\partial y}{\partial x} = I + \frac{\partial F}{\partial x}$ — ngay cả khi nhánh $F$ có đạo hàm rất nhỏ, tín hiệu lỗi vẫn truyền thẳng qua ma trận đơn vị $I$ về tận tầng đầu!
- **U-Net:** Encoder nén ảnh để hiểu *"đây là vật gì"* (ngữ cảnh rộng), Decoder phóng to lại để biết *"ở chính xác pixel nào"*. Các **kết nối tắt ngang** giữa Encoder và Decoder ghép trực tiếp biên sắc nét ở độ phân giải cao vào bước giải mã → chuẩn vàng cho phân đoạn đường đi và ảnh y tế.
- **FPN (Feature Pyramid Network):** Tầng nông độ phân giải cao nhìn rõ **biển báo 12×12 px ở xa**, tầng sâu nhìn rõ **xe tải 400×300 px ở gần**. FPN trộn đặc trưng ngữ nghĩa từ tầng sâu ngược xuống tầng nông, tạo tháp đa tỉ lệ giúp YOLO/Faster R-CNN bắt tốt cả vật nhỏ lẫn vật lớn.
- **ViT (Vision Transformer):** Cắt ảnh thành các mảnh vuông (patch) rồi xử lý hệt như câu văn trong LLM. Khác với CNN (có thiên kiến cục bộ sẵn), ViT không giả định cấu trúc không gian mạnh nên cần rất nhiều dữ liệu hoặc tiền huấn luyện tự giám sát (**DINOv2, MAE**) mới vượt được CNN.

### 4.3. Học chuyển giao & LoRA: Tinh chỉnh mô hình tỉ tham số trên 1 GPU
Không ai huấn luyện từ con số 0 nếu đã có trọng số tiền huấn luyện (ImageNet, COCO, DINOv2, Llama):
- **Dữ liệu ít (< 1.000 ảnh), miền gần:** Đóng băng backbone, chỉ huấn luyện lớp đầu ra (linear probe / head) để tránh quá khớp.
- **Dữ liệu đủ hoặc miền khác (ảnh nhiệt, ảnh X-quang, LiDAR range image):** Mở khóa và tinh chỉnh toàn bộ với learning rate nhỏ hơn 10× so với train từ đầu.
- **LoRA (Nhìn nửa phải hình trên):** Khi tinh chỉnh một LLM 7B hay VLM lớn, ma trận trọng số $W$ cỡ $4096 \times 4096$ có **16,8 triệu tham số** cho mỗi tầng chiếu — giữ trạng thái Adam (momentum + variance) cho toàn bộ mô hình tốn hàng chục GB VRAM! LoRA đóng băng $W$, chỉ gắn song song hai ma trận dẹt hạng thấp $B \in \mathbb{R}^{4096 \times 8}$ và $A \in \mathbb{R}^{8 \times 4096}$:
  - Chỉ phải huấn luyện $8 \times (4096 + 4096) = \mathbf{65\,536}$ tham số — chỉ bằng **0,4%**!
  - Tuyệt vời nhất: sau khi train xong, ta cộng gộp trực tiếp $W_{\text{mới}} = W + \frac{\alpha}{r}BA$ → **0 ms độ trễ cộng thêm** khi chạy thực tế!

---

## 5. Tích chập (CNN): Đếm tham số, phép tính MAC và trường nhìn

![Tích chập 224x224->112x112 và mở rộng Trường nhìn Receptive Field](images/ml-real-cnn-rf.svg)

Mọi tầng tích chập 2D trên camera robot đều bị chi phối bởi 4 công thức:
- **Kích thước đầu ra:** $H_{out} = \left\lfloor\dfrac{H_{in} + 2p - d(k-1) - 1}{s}\right\rfloor + 1$
- **Số tham số (chiếm dung lượng Flash/Disk):** $(k^2 C_{in} + 1) C_{out}$
- **Phép nhân–cộng MAC (chiếm thời gian chạy ms trên GPU/NPU):** $k^2 C_{in} C_{out} H_{out} W_{out}$
- **Trường nhìn (Receptive Field):** $r_l = r_{l-1} + (k_l - 1)\prod_{i < l} s_i$

### 5.1. Ví dụ số thực tế: Tầng đầu của ResNet trên ảnh 224×224
Nhìn nửa trái hình trên với ảnh RGB $224 \times 224 \times 3$, bộ lọc $k = 7$, bước nhảy $s = 2$, đệm $p = 3$, ra $64$ kênh:
- **Kích thước đầu ra:** $\lfloor(224 + 2\cdot 3 - 7)/2\rfloor + 1 = \mathbf{112 \times 112}$.
- **Số tham số:** $(7^2 \times 3 + 1) \times 64 = \mathbf{9\,472}$ tham số (chỉ tốn 37 KB ở FP32 — cực kỳ nhỏ!).
- **Số phép tính MAC:** $7^2 \times 3 \times 64 \times 112 \times 112 \approx \mathbf{118\text{ triệu MAC}}$!
- **Bài học xương máu cho kỹ sư Edge AI:** Số tham số ít **không đồng nghĩa** với chạy nhanh! Các tầng đầu có kích thước ảnh $H_{out} W_{out}$ rất lớn nên đốt hàng trăm triệu MAC và băng thông VRAM dù chỉ có vài nghìn tham số. Ngược lại, tầng Fully Connected cuối cùng có hàng triệu tham số nhưng chỉ chạy 1 lần nên tốn rất ít MAC.

### 5.2. Trường nhìn (Receptive Field): Nơ-ron có "nhìn đủ rộng" không?
Nhìn nửa phải hình trên:
- Nếu bạn thiết kế một mạng phân loại xe tải (chiếm vùng $150 \times 150$ px trên ảnh) nhưng trường nhìn tối đa của tầng cuối chỉ là $31 \times 31$ px, mỗi nơ-ron chỉ thấy một mẩu tôn phẳng — **không bao giờ phân biệt được xe tải với bức tường**!
- **Tại sao mạng hiện đại thích xếp chồng nhiều tầng $3 \times 3$ thay vì dùng $7 \times 7$?** Ba tầng $3 \times 3$ liên tiếp cho đúng trường nhìn $7 \times 7$ px, nhưng chỉ tốn $3 \times 3^2 = 27$ tham số mỗi kênh so với $7^2 = 49$ (giảm 45% chi phí), lại chèn thêm được 3 tầng phi tuyến ReLU/SiLU!
- Dùng **tích chập giãn (dilated convolution, $d > 1$)** giúp mở rộng trường nhìn cực nhanh mà không giảm độ phân giải ảnh — rất phổ biến trong phân đoạn ngữ nghĩa (DeepLab).

---

## 6. Attention: Phép so sánh toàn cục và cái giá bậc hai $O(T^2 d)$

$$
\mathrm{Attention}(Q, K, V) = \mathrm{softmax}\left(\frac{QK^T}{\sqrt{d_k}} + M\right)V
$$

![Scaled Dot-Product Attention, Mặt nạ nhân quả và Chi phí O(T^2) trên ViT](images/ml-real-attention.svg)

### 6.1. Hiểu bản chất $Q, K, V$ như một hệ thống tra cứu mềm
Hãy tưởng tượng bạn đang ở thư viện (hoặc robot đang tìm thông tin trong khung ảnh):
- **$Q$ (Query — câu hỏi):** Token hiện tại đang cần tìm thông tin gì? (ví dụ: từ *"tránh"* đang hỏi *"tránh cái gì?"*).
- **$K$ (Key — nhãn mục lục):** Mỗi token khác giới thiệu mình chứa thông tin gì. Tích vô hướng $QK^T$ đo độ khớp giữa câu hỏi và mục lục.
- **$V$ (Value — nội dung thật):** Sau khi softmax biến độ khớp thành bộ trọng số cộng lại bằng 1, đầu ra là tổng có trọng số của các nội dung $V$.

### 6.2. Ba chi tiết kỹ thuật sống còn trong công thức Attention
1. **Chia cho $\sqrt{d_k}$:** Giả sử các phần tử của $q$ và $k$ có trung bình 0, phương sai 1. Khi $d_k = 64$, tổng $q^T k = \sum_{i=1}^{64} q_i k_i$ có phương sai bằng **$64$** (độ lệch chuẩn $8$). Đưa các số cỡ $\pm 15$ vào softmax sẽ làm một ô nhảy lên $0{,}999999$ còn mọi ô khác bằng $0$ → **softmax bão hòa, đạo hàm tắt ngúm**! Chia cho $\sqrt{64} = 8$ kéo phương sai về đúng **$1$**.
2. **Mặt nạ nhân quả $M$ (Nhìn Panel 1 hình trên):** Khi huấn luyện LLM sinh văn bản song song, token thứ 3 không được phép "nhìn trộm" token thứ 4, 5 ở tương lai. Ta cộng $-\infty$ vào toàn bộ tam giác trên của $QK^T$ trước softmax để $e^{-\infty} = 0$.
3. **Mã hóa vị trí (Positional Encoding & RoPE):** Bản thân phép $QK^T$ là phép tính trên tập hợp — đảo lộn thứ tự các từ trong câu không làm đổi kết quả nếu không gắn vị trí! Các LLM hiện đại (Llama, Qwen, Mistral) dùng **RoPE (Rotary Position Embedding)**: xoay vector $Q$ và $K$ một góc tỉ lệ với vị trí token để tích vô hướng $q_m^T k_n$ tự động chỉ phụ thuộc vào **khoảng cách tương đối $(m - n)$**.

### 6.3. Bẫy chi phí bậc hai $O(T^2 d)$ trong thực tế
Nhìn Panel 2 hình trên với **ViT** trên ảnh $224 \times 224$:
- **Patch $16 \times 16$:** $(224/16)^2 = 14 \times 14 = \mathbf{196}$ token (+ 1 token `[CLS]`). Ma trận attention có $196^2 \approx 38\,400$ ô.
- **Patch $8 \times 8$:** Chia đôi kích thước patch → số token tăng **4 lần** lên $\mathbf{784}$ token → ma trận attention phình thành $784^2 \approx 614\,600$ ô — **tốn gấp 16 lần tính toán và bộ nhớ**!
- *(Ghi chú: Phần chuyên sâu về sinh token, KV cache và RAG của LLM nằm ở [cheatsheet 13](../13-llm-va-rag.md)).*

---

## 7. Huấn luyện trong thực tế: Biến công thức thành mô hình hội tụ

Huấn luyện mạng sâu trong thực tế giống như lái một chiếc xe đua: chỉ cần chỉnh sai learning rate hoặc tràn số FP16 là cả 10 giờ thuê GPU đổ sông đổ biển.

![Lịch learning rate: warmup rồi giảm theo cosine, so với giảm theo bậc](../images/ml-lr-schedule.svg)

![Mixed Precision BF16 vs FP16 và Quy trình kiểm tra trước khi train](images/ml-real-train-debug.svg)

### 7.1. Learning Rate, Warmup và Quy tắc đổi Batch Size
- **Tìm LR (LR Finder):** Đừng đoán mò! Quét LR tăng theo cấp số nhân (từ $10^{-7}$ lên $1$) trong vài trăm bước đầu, vẽ đồ thị Loss theo LR, rồi chọn LR **thấp hơn khoảng 10 lần** điểm loss bắt đầu lao dốc hoặc vọt lên.
- **Warmup (Nhìn hình `ml-lr-schedule.svg`):** Ở vài trăm bước đầu tiên, trọng số vừa khởi tạo ngẫu nhiên nên gradient rất hỗn loạn và ước lượng phương sai $v$ của Adam chưa ổn định. Tăng LR tuyến tính từ gần $0$ lên đỉnh giúp mạng "khởi động êm" không bị phá vỡ cấu trúc tiền huấn luyện; sau đó giảm mượt theo đường **Cosine** để hạ cánh êm xuống đáy hàm mất mát.
- **Khi tăng Batch Size lên $k$ lần** (ví dụ từ 32 lên 128, tức $k = 4$, khi chuyển từ 1 GPU sang 4 GPU): Gradient mượt hơn $\sqrt{k}$ lần nên ta tăng LR khoảng **$k$ lần với SGD** hoặc **$\sqrt{k}$ lần với Adam**, và luôn kéo dài thêm bước warmup.

### 7.2. Mixed Precision (BF16 vs FP16), Gradient Clipping và Augmentation
- **BF16 vs FP16 (Nhìn Panel 1 hình `ml-real-train-debug.svg`):** Cả hai đều giảm một nửa dung lượng VRAM và chạy nhanh gấp 2–3 lần trên Tensor Cores. Nhưng **FP16** chỉ có 5 bit mũ (giá trị lớn nhất chỉ $65\,504$, nhỏ nhất $6\times 10^{-5}$) nên gradient nhỏ dễ bị cắt về 0 hoặc tràn thành `NaN` → bắt buộc dùng **Dynamic Loss Scaling (`GradScaler`)**. Ngược lại, **BF16** (trên RTX 30xx/40xx, A100, H100) giữ nguyên **8 bit mũ y hệt FP32** ($10^{\pm 38}$) nên **không cần loss scaling** và cực kỳ ít khi bị `NaN`!
- **Gradient Clipping (`max_norm = 1.0`):** Cắt gọn độ dài vector gradient khi gặp một mẫu dữ liệu dị biệt làm đạo hàm vọt lên $10^4$ — bắt buộc với Transformer và RNN.
- **Augmentation cho CV:** Khi lật ngang ảnh, xoay, cắt (crop) hay ghép 4 ảnh (Mosaic), **phải biến đổi đồng bộ cả nhãn**! Một lỗi kinh điển trong nhận diện tư thế người (pose estimation): lật ngang ảnh nhưng quên đổi nhãn *"vai trái ↔ vai phải"*, khiến mô hình lẫn lộn vĩnh viễn.
- **Tái lập & Checkpoint:** Cố định seed (Python, NumPy, PyTorch, CUDA) và khi lưu checkpoint nhớ lưu **cả `optimizer.state_dict()`, `scheduler.state_dict()` và số bước hiện tại** — nếu chỉ lưu trọng số mô hình rồi train tiếp, Adam mất sạch quán tính $m, v$ làm loss nhảy vọt!

### 7.3. Bảng cấp cứu nhanh khi train bị lỗi
| Triệu chứng | Kiểm tra theo thứ tự ưu tiên |
|---|---|
| **Loss không giảm ngay từ đầu** | (1) Kiểm tra xem ảnh và nhãn có bị lệch cặp không; (2) Đầu vào quên chia 255 hoặc chuẩn hóa sai mean/std; (3) LR quá nhỏ ($10^{-7}$) hoặc quá lớn; (4) Quên `optimizer.zero_grad()`. |
| **Loss nổ thành `NaN`** | (1) Giảm LR xuống 3–10×; (2) Tìm chỗ tính `log(0)` hoặc chia cho `0` (thêm `1e-8`); (3) Chuyển FP16 sang BF16 hoặc bật `GradScaler`; (4) Bật gradient clipping. |
| **Validation dao động dữ dội** | (1) Tập validation quá nhỏ (ví dụ chỉ 30 ảnh); (2) Dùng BatchNorm với batch size nhỏ (< 8); (3) LR quá cao không có cosine decay. |

---

## 8. Đánh giá: Đừng để con số Accuracy 99% đánh lừa bạn

![Phân bố điểm, ROC và PR cho cùng một mô hình](../images/ml-roc.svg)

### 8.1. Tại sao ROC-AUC 0,92 vẫn có thể là một thảm họa ngoài đời thực?
Hãy nhìn thật kỹ hình `ml-roc.svg` phía trên — đây là một trong những bài học đắt giá nhất của AI Engineering:
- Giả sử hệ thống kiểm tra lỗi bo mạch trên dây chuyền sản xuất (hoặc cảnh báo người đi bộ bất ngờ): chỉ **10% mẫu là dương (có lỗi)**, 90% là bình thường.
- Trên đường **ROC**, diện tích **AUC = 0,92** trông vô cùng ấn tượng! Vì sao? Vì trục hoành $\text{FPR} = FP / (FP + TN)$ có mẫu số $TN$ (mẫu âm) khổng lồ — báo nhầm 100 chiếc bo mạch tốt trong số 900 chiếc chỉ làm FPR nhích nhẹ ~0,11.
- Nhưng nhìn sang đường **PR (Precision–Recall)**: tại cùng ngưỡng đó, **Precision chỉ là 0,37** — nghĩa là cứ 10 lần hệ thống hú còi dừng dây chuyền thì có tới **6 lần là báo động giả**!
- **Quy tắc sắt:** Khi lớp dương hiếm (phát hiện lỗi, gian lận, phát hiện vật thể, y tế), **luôn xem đường PR (AP) và MCC**, tuyệt đối không chỉ nhìn Accuracy hay ROC-AUC.

### 8.2. Chọn đúng chỉ số cho từng quyết định kỹ thuật
- **Precision $TP/(TP+FP)$** quan trọng khi **báo nhầm tốn kém**: xe tự hành phanh gấp giữa đường cao tốc vì tưởng bóng cây là người đi bộ (phantom braking).
- **Recall $TP/(TP+FN)$** quan trọng khi **bỏ sót gây thảm họa**: robot không nhìn thấy người đi bộ bước ra trước đầu xe, hoặc bỏ sót khối u trên ảnh chụp.
- **F1 = $2PR/(P+R)$:** Trung bình điều hòa — chỉ cao khi **cả hai** cùng cao (Precision 1,0 và Recall 0,02 cho F1 chỉ 0,04, không bị đánh lừa như trung bình cộng 0,51).
- **MCC (Matthews Correlation Coefficient):** Nằm trong $[-1, +1]$, chỉ đạt điểm cao khi mô hình làm tốt trên **cả 4 ô** $TP, TN, FP, FN$ — đáng tin nhất khi lớp mất cân bằng nặng.
- **RMSE vs MAE:** RMSE phạt mạnh các sai số ngoại lai lớn; MAE đo sai số trung bình tuyệt đối dễ diễn giải trực tiếp bằng đơn vị thật (ví dụ: sai số ước lượng khoảng cách trung bình là 12 cm).
- **ECE (Expected Calibration Error):** Khi mô hình báo *"tôi chắc chắn 90% đây là xe máy"*, liệu trong thực tế 90% số lần nó nói vậy có đúng thật không? Mạng nơ-ron sâu hiện đại thường bị **tự tin thái quá** (nói 95% nhưng thực tế chỉ đúng 75% → ECE cao). Trong robot tự hành, độ tin cậy chưa hiệu chuẩn sẽ làm hỏng bước trộn cảm biến (sensor fusion)!
- **Kỷ luật đánh giá:** Luôn báo cáo kèm **khoảng tin cậy** ([cheatsheet 03](../03-xac-suat-thong-ke.md), mục 6) và **chọn ngưỡng quyết định trên tập validation**, tuyệt đối không đụng vào tập test để chỉnh ngưỡng.

---

## 9. Phát hiện, phân đoạn và theo dõi vật thể (Detection, Segmentation & Tracking)

### 9.1. Ba định dạng hộp giới hạn (Bounding Box) — Nguồn gốc của hàng tá bug thầm lặng
- **Pascal VOC / `torchvision`:** $(x_1, y_1, x_2, y_2)$ theo pixel (góc trên-trái và góc dưới-phải).
- **COCO:** $(x, y, w, h)$ theo pixel (góc trên-trái và rộng, cao).
- **YOLO:** $(c_x, c_y, w, h)$ **tâm hộp**, chuẩn hóa về đoạn $[0, 1]$ theo kích thước ảnh.

![Độ nhạy IoU với vật nhỏ và thuật toán theo dõi ByteTrack](images/ml-real-iou-track.svg)

### 9.2. Tại sao IoU cực kỳ khắc nghiệt với vật thể nhỏ ở xa?
Nhìn Panel 1 hình trên:
- Một biển báo ở cách xe 40 m chỉ chiếm **$10 \times 10$ px**. Chỉ cần mạng dự đoán lệch nhẹ **2 pixel** theo cả hai trục, phần giao còn $8 \times 8 = 64$ px, phần hợp là $100 + 100 - 64 = 136$ px → $\text{IoU} = 64/136 \approx \mathbf{0{,}47}$ — **rớt ngay dưới ngưỡng 0,50** và bị chấm là sai hoàn toàn!
- Cùng mức lệch 2 pixel đó trên chiếc ô tô gần ($100 \times 100$ px): $\text{IoU} = 9604/10396 \approx \mathbf{0{,}92}$ — đạt điểm xuất sắc!

### 9.3. NMS (Non-Maximum Suppression) và kỷ nguyên không cần NMS

![NMS giữ hộp điểm cao nhất và bỏ các hộp trùng](../images/ml-nms.svg)

Một mạng YOLO có thể đề xuất 5 hộp hơi lệch nhau quanh cùng một người đi bộ. **NMS** lấy hộp điểm tự tin cao nhất, xóa mọi hộp cùng lớp có $\text{IoU} > \text{ngưỡng}$ (thường $0{,}45\text{–}0{,}7$), rồi lặp lại:
- Ngưỡng NMS quá thấp (0,3): hai người đứng sát nhau bị xóa mất một người!
- Ngưỡng NMS quá cao (0,85): một người bị vẽ 2–3 hộp chồng lên nhau.
- Các kiến trúc Transformer như **DETR / RT-DETR** gán khớp 1-1 bằng thuật toán Hungary ngay lúc huấn luyện nên **không cần NMS**, chạy mượt và ổn định hơn trong đám đông.

### 9.4. Giải mã bảng chỉ số Detection, Segmentation và Tracking
- **mAP@0,5 (VOC):** Tính diện tích đường PR (AP) của từng lớp với điều kiện hộp đúng khi $\text{IoU} \ge 0{,}5$, rồi lấy trung bình các lớp. Dễ đạt điểm cao ngay cả khi hộp vẽ hơi lỏng lẻo.
- **mAP@0,5:0,95 (COCO):** Trung bình trên 10 ngưỡng khắt khe từ $0{,}5$ đến $0{,}95$ (bước $0{,}05$). Muốn cao chỉ số này, hộp dự đoán phải **ôm cực sát** vật thể.
- **Dice vs mIoU (Phân đoạn):** $\text{Dice} = \frac{2\,\text{IoU}}{1 + \text{IoU}}$, nên $\text{IoU} = 0{,}50$ tương đương $\text{Dice} = 0{,}67$. Đừng bao giờ so sánh Dice của bài báo này với mIoU của bài báo kia!
- **MOTA vs IDF1 vs HOTA (Theo dõi đa vật thể):**
  - **MOTA** đếm tổng lỗi phát hiện (FN, FP) và đổi ID (IDSW) — thiên mạnh về bộ phát hiện tốt.
  - **IDF1** đo khả năng giữ đúng danh tính xuyên suốt video — thiên về liên kết.
  - **HOTA $= \sqrt{\text{DetA} \cdot \text{AssA}}$** là chuẩn hiện đại vì cân bằng công bằng giữa phát hiện và giữ ID.

### 9.5. Tracking-by-Detection: SORT, DeepSORT và ByteTrack
Nhìn Panel 2 hình `ml-real-iou-track.svg`:
- **SORT:** Dùng **Bộ lọc Kalman** vận tốc không đổi ([cheatsheet 09](../09-uoc-luong-trang-thai.md)) dự đoán hộp ở khung hình tiếp theo, rồi ghép với hộp phát hiện mới bằng **thuật toán Hungary** tối thiểu hóa chi phí $1 - \text{IoU}$.
- **DeepSORT:** Cộng thêm khoảng cách đặc trưng ngoại hình (ReID) để nhận lại người sau khi khuất sau cột vài giây.
- **ByteTrack:** Một ý tưởng cực kỳ thông minh mà không cần mạng ReID nặng: khi người đi bộ bị che nửa thân, YOLO vẫn phát hiện ra nhưng với điểm tin cậy thấp (ví dụ $0{,}25$). Thay vì vứt bỏ như SORT, ByteTrack ghép hộp điểm cao ở bước 1, rồi lấy **các track chưa khớp đem ghép với hộp điểm thấp ở bước 2** → cứu sống ID bị che khuất mà vẫn chạy nhẹ nhàng > 30 FPS trên Jetson!

---

## 10. Mô hình cổ điển và Tối ưu mô hình cho Edge AI

### 10.1. Khi nào KHÔNG nên dùng Deep Learning?
- **Hồi quy tuyến tính / Logistic:** Khi cần tốc độ micro-giây trên MCU, ít dữ liệu và cần giải thích rõ từng hệ số (nhớ **chuẩn hóa đặc trưng** khi dùng L1/L2 để không phạt oan biến có đơn vị nhỏ).
- **Gradient Boosting (XGBoost, LightGBM, CatBoost):** Vẫn là "ông vua" trên **dữ liệu dạng bảng** (cảm biến công nghiệp, log hệ thống, dự đoán bảo trì). Lưu ý: cây quyết định **không ngoại suy được** ra ngoài khoảng giá trị đã thấy trong tập train!
- **k-means:** Gom cụm cực nhanh (ví dụ lượng tử hóa màu, tìm anchor box cho YOLO), nhưng phải chọn trước $k$ và chỉ khớp tốt với các cụm gần hình cầu.

### 10.2. Lượng tử hóa INT8, Tỉa (Pruning) và Triển khai TensorRT

![Lượng tử hóa Affine INT8 và Per-Channel trên Edge AI](images/ml-real-quant-int8.svg)

Trên mạch nhúng (Jetson Orin, Raspberry Pi, NPU), nút thắt lớn nhất không chỉ là tốc độ tính toán mà là **băng thông đọc trọng số từ RAM**. Đổi từ FP32 (4 byte) sang INT8 (1 byte) giúp **nhỏ đi 4 lần** và chạy **nhanh hơn 2–4 lần**:
$$
q = \mathrm{clamp}\!\left(\mathrm{round}\!\left(\frac{x}{s}\right) + z,\; -128,\; 127\right), \qquad x \approx s(q - z), \qquad s = \frac{x_{\max} - x_{\min}}{255}
$$
- **PTQ (Post-Training Quantization):** Cho khoảng 200–500 ảnh đại diện chạy qua mô hình đã train để đo dải $[x_{\min}, x_{\max}]$ của từng tầng kích hoạt. Không cần train lại! **Lưu ý sống còn:** Tập ảnh hiệu chuẩn phải giống môi trường thật (nếu chỉ hiệu chuẩn bằng ảnh ban ngày, ban đêm kích hoạt lệch dải sẽ làm rớt mAP thê thảm).
- **QAT (Quantization-Aware Training):** Khi PTQ làm rớt độ chính xác quá ngưỡng chấp nhận (thường gặp ở MobileNet hoặc mô hình nhẹ), chèn phép làm tròn giả lập vào lúc train để mạng tự thích nghi với nhiễu lượng tử hóa.
- **Per-Channel vs Per-Tensor (Nhìn nửa phải hình trên):** Trong một tầng tích chập, kênh 0 có trọng số chạy trong $[-10, 10]$ còn kênh 2 chỉ trong $[-0{,}5, 0{,}5]$. Nếu dùng chung 1 hệ số $s$ cho cả tensor, toàn bộ kênh 2 bị bẹp vào vài mức nguyên và mất sạch thông tin! **Per-channel** cấp cho mỗi kênh đầu ra một $s_c$ riêng — gần như bắt buộc cho trọng số CNN.
- **Tỉa (Pruning):** Xóa các trọng số nhỏ rời rạc (unstructured pruning) tạo ma trận thưa nhưng GPU/NPU vẫn phải nhân như thường nên **hầu như không nhanh hơn**. Chỉ khi **tỉa cả kênh (structured pruning)** rồi tinh chỉnh lại thì mới chắc chắn giảm độ trễ thật.
- **Quy trình xuất triển khai (PyTorch → ONNX → TensorRT):**
  1. **FP16 / BF16 trước:** Gần như không mất độ chính xác mà đã nhanh ~2×.
  2. **So sánh sai số số học:** Đưa cùng 1 ảnh vào PyTorch và TensorRT/ONNX, kiểm tra sai lệch đầu ra (FP32 cỡ $10^{-5}$, FP16 cỡ $10^{-3}$).
  3. **Đo lại mAP / F1 trên tập validation** với đúng pipeline tiền xử lý C++/Python triển khai.
  4. **Cuối cùng mới đo FPS / độ trễ (ms)** — đừng bao giờ tối ưu tốc độ cho một mô hình đang xuất ra kết quả sai!

---

## 11. Những cái bẫy thực chiến (Và hậu quả thật khi chạy trên hệ thống)

| Lỗi trong code | Chuyện gì xảy ra trên thực tế? | Cách sửa đúng |
|---|---|---|
| **Rò rỉ dữ liệu (Data Leakage)** | Tính mean/std trên toàn bộ dataset trước khi chia train/val, hoặc chia ngẫu nhiên frame của cùng một video → Val đạt 98% nhưng chạy thật ngoài đường rớt xuống 60%. | Chia tập theo **video / ngày / địa điểm** trước, chỉ tính thống kê chuẩn hóa trên tập train. |
| **Double Softmax** | Gọi `F.softmax(logits)` rồi truyền vào `nn.CrossEntropyLoss` (vốn đã tích hợp `LogSoftmax`) → gradient yếu đi nghiêm trọng, mô hình học cực chậm hoặc kẹt loss. | Luôn truyền **logits thô** vào `CrossEntropyLoss` / `BCEWithLogitsLoss`. |
| **Quên `model.eval()`** | Khi suy luận trên robot, Dropout vẫn tắt ngẫu nhiên nơ-ron và BatchNorm tính thống kê trên 1 ảnh đơn lẻ → dự đoán nhảy loạn xạ mỗi khung hình! | Luôn bọc suy luận bằng `model.eval()` và `with torch.no_grad():` (hoặc `torch.inference_mode()`). |
| **Báo Accuracy khi lớp mất cân bằng** | Dây chuyền 99% sản phẩm đạt, 1% lỗi → mô hình luôn in `"OK"` đạt 99% accuracy nhưng để lọt 100% hàng hỏng! | Dùng **PR-AUC, F1, Recall tại mức Precision cố định, hoặc MCC**. |
| **Không thử quá khớp 1 batch trước** | Chạy train 12 tiếng trên 100.000 ảnh rồi mới phát hiện pipeline bị lệch nhãn hoặc sai hàm loss. | Luôn chạy test quá khớp **1 batch 8–16 mẫu** (tắt augment/dropout) — loss phải tụt về gần 0 sau vài chục bước. |
| **Nhầm định dạng hộp** | Truyền `(x1, y1, x2, y2)` vào hàm đánh giá hoặc loss đang chờ `(cx, cy, w, h)` → code không báo lỗi nào, nhưng mAP mãi quanh 0,00! | Luôn vẽ trực quan vài ảnh kèm ground-truth và prediction sau khi nạp dataloader. |
| **Lệch tiền xử lý Train vs Deploy** | Train đọc ảnh bằng PIL (RGB, resize bilinear), triển khai C++ đọc bằng OpenCV (**BGR**, resize area) → mAP sụt âm thầm 5–15% mà không hề có exception! | Đóng gói chuẩn tiền xử lý (RGB/BGR, mean/std, letterbox) thành test unit dùng chung giữa train và deploy. |

---

## Tóm lại một câu cho mỗi chương

1. **Khung bài toán:** Học máy là cuộc cân bằng giữa khớp dữ liệu train và giữ mô hình đủ đơn giản để không học vẹt nhiễu ngoài đời thực.
2. **Hàm mất mát:** Chọn hàm mất mát là định nghĩa hình phạt cho sai lầm — dùng Focal/Dice khi vật nhỏ hiếm, Huber/CIoU khi có nhiễu hộp, và InfoNCE khi học biểu diễn tương phản.
3. **Lan truyền ngược & Tối ưu:** Gradient truyền ngược trách nhiệm sai số qua từng tầng; ReLU/GELU, khởi tạo He và Adam giữ cho dòng gradient không tắt ngúm hay nổ tung.
4. **Chuẩn hóa, Kiến trúc & LoRA:** Chọn GroupNorm/LayerNorm khi batch nhỏ, kết nối tắt (ResNet/U-Net/FPN) để giữ thông tin sâu-nông, và LoRA để tinh chỉnh mô hình khổng lồ với 0,4% tham số.
5. **Tích chập (CNN):** Tầng đầu ít tham số nhưng đốt nhiều MAC nhất; phải đảm bảo trường nhìn đủ rộng để bao trọn vật thể cần nhận diện.
6. **Attention:** Cho phép mọi token giao tiếp toàn cục nhờ chia $\sqrt{d_k}$ và mặt nạ nhân quả, nhưng phải trả giá bằng độ phức tạp bậc hai $O(T^2 d)$.
7. **Huấn luyện thực tế:** Quét LR, dùng warmup + cosine, ưu tiên BF16, kẹp gradient, và luôn thử quá khớp 1 batch nhỏ trước khi train lớn.
8. **Đánh giá:** Đừng tin Accuracy hay ROC-AUC khi lớp dương hiếm — hãy xem PR, MCC, độ hiệu chuẩn ECE và chọn ngưỡng trên tập validation.
9. **Phát hiện, Phân đoạn & Theo dõi:** IoU cực nhạy với vật nhỏ ở xa; dùng mAP@0,5:0,95, HOTA và tận dụng hộp điểm thấp trong ByteTrack để giữ ID khi bị che khuất.
10. **Mô hình cổ điển & Tối ưu mô hình:** Dùng Gradient Boosting cho dữ liệu bảng; khi lên Edge AI, dùng lượng tử hóa INT8 per-channel (PTQ/QAT) và luôn kiểm tra sai số đầu ra trước khi đo tốc độ.
11. **Lỗi hay gặp:** Rò rỉ dữ liệu, quên `model.eval()`, double softmax và lệch tiền xử lý RGB/BGR là những cái bẫy giết chết độ chính xác trong im lặng.
