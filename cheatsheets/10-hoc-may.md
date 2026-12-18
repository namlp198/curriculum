# 10. Học máy và mạng nơ-ron

> **Dùng nhiều ở:** AI Engineering ([1.1](https://github.com/namlp198/ai-engineering-master-curriculum/blob/main/01-ml-fundamentals/lessons/1.1-hoc-may-cot-loi.md), [1.2](https://github.com/namlp198/ai-engineering-master-curriculum/blob/main/01-ml-fundamentals/lessons/1.2-mang-no-ron.md), [1.3](https://github.com/namlp198/ai-engineering-master-curriculum/blob/main/01-ml-fundamentals/lessons/1.3-do-luong-va-danh-gia.md), [2.2](https://github.com/namlp198/ai-engineering-master-curriculum/blob/main/02-llm-fundamentals/lessons/2.2-transformer-va-kv-cache.md)), Computer Vision ([4.4](https://github.com/namlp198/computer-vision-master-curriculum/blob/main/04-ml-dl/lessons/4.4-modern-deep-learning.md), [4.5](https://github.com/namlp198/computer-vision-master-curriculum/blob/main/04-ml-dl/lessons/4.5-training-engineering.md), [5.2](https://github.com/namlp198/computer-vision-master-curriculum/blob/main/05-2d-perception/lessons/5.2-object-detection.md), [5.3](https://github.com/namlp198/computer-vision-master-curriculum/blob/main/05-2d-perception/lessons/5.3-image-segmentation.md), [5.4](https://github.com/namlp198/computer-vision-master-curriculum/blob/main/05-2d-perception/lessons/5.4-object-tracking.md), [10.3](https://github.com/namlp198/computer-vision-master-curriculum/blob/main/10-cuda-edge-ai/lessons/10.3-model-optimization.md)).
>
> **Đọc trước:** [02. Giải tích](02-giai-tich.md), [03. Xác suất thống kê](03-xac-suat-thong-ke.md), [04. Tối ưu](04-toi-uu-phuong-phap-so.md).

## 1. Khung bài toán

$$
\min_\theta \frac{1}{n}\sum_{i=1}^{n} \ell(f_\theta(x_i), y_i) + \lambda\Omega(\theta)
$$

![Khớp thiếu, vừa và quá khớp](images/ml-fit.svg)

*Sai số train không tăng khi thêm bậc đa thức; sai số so với hàm thật thì không.*

| Dấu hiệu | Chẩn đoán | Cách xử lý |
|---|---|---|
| Train kém, validation kém | Khớp thiếu | Mô hình lớn hơn, thêm đặc trưng, train lâu hơn, giảm hiệu chỉnh |
| Train tốt, validation kém | Quá khớp | Thêm dữ liệu, augmentation, hiệu chỉnh, dừng sớm |
| Validation tốt, thực tế kém | Lệch phân phối hoặc rò rỉ dữ liệu | Chia tập theo thời gian, thiết bị hoặc địa điểm |

Với sai số bình phương: sai số kỳ vọng = bias² + variance + nhiễu không khử được.

## 2. Hàm mất mát

| Bài toán | Hàm mất mát | Giả định xác suất |
|---|---|---|
| Hồi quy | $(y - \hat{y})^2$ | Nhiễu chuẩn |
| Hồi quy bền vững | $\lvert y - \hat{y}\rvert$ hoặc Huber | Nhiễu Laplace (với trị tuyệt đối) |
| Hai lớp | $-y\ln\hat{p} - (1-y)\ln(1-\hat{p})$ | Bernoulli |
| Nhiều lớp | $-\ln\hat{p}_{y}$, với $\hat{p} = \mathrm{softmax}(z)$ | Categorical |
| Mất cân bằng | Focal: $-(1-\hat{p}_y)^\gamma\ln\hat{p}_y$ | |
| Phát hiện vật thể | $1 - \mathrm{IoU}$ và các biến thể GIoU (Generalized Intersection over Union), DIoU (Distance Intersection over Union), CIoU (Complete Intersection over Union) | |
| Phân đoạn | Dice: $1 - \dfrac{2\lvert A \cap B\rvert}{\lvert A\rvert + \lvert B\rvert}$, thường cộng với cross-entropy | Ít nhạy với lớp nền chiếm đa số |
| Học tương phản | InfoNCE (Information Noise-Contrastive Estimation): $-\ln\dfrac{e^{\mathrm{sim}(z_i, z_j)/\tau}}{\sum_k e^{\mathrm{sim}(z_i, z_k)/\tau}}$ | Cặp dương $(i, j)$, các mẫu khác trong batch là âm |
| Chưng cất | $\alpha\,\mathrm{CE}(y, p_s) + (1 - \alpha)\,T^2\,D_{KL}(p_t^{(T)} \Vert p_s^{(T)})$ | $p^{(T)}$ là softmax của logit chia $T$ |

$$
\mathrm{softmax}(z)_i = \frac{e^{z_i}}{\sum_j e^{z_j}}, \qquad \frac{\partial \ell_{CE}}{\partial z} = \hat{p} - y_{onehot}
$$

Hiệu chỉnh L2 co trọng số về 0; L1 tạo nghiệm thưa. Với Adam, dùng weight decay tách rời AdamW (Adam with decoupled Weight decay). Label smoothing $\varepsilon$: nhãn đúng thành $1 - \varepsilon + \varepsilon/K$, nhãn khác $\varepsilon/K$.

## 3. Mạng nơ-ron và lan truyền ngược

Tầng $l$: $z^l = W^la^{l-1} + b^l$, $a^l = g(z^l)$. Đặt $\delta^l = \partial\ell/\partial z^l$:

$$
\delta^{l} = (W^{l+1})^T\delta^{l+1} \odot g'(z^l), \qquad \frac{\partial\ell}{\partial W^l} = \delta^l(a^{l-1})^T, \qquad \frac{\partial\ell}{\partial b^l} = \delta^l
$$

![Lan truyền ngược trên đồ thị tính toán nhỏ](images/ml-backprop.svg)

*Mỗi nút nhân đạo hàm từ phía sau với đạo hàm cục bộ của nó.*

![Các hàm kích hoạt và đạo hàm](images/ml-activations.svg)

| Hàm | Dùng ở | Lưu ý |
|---|---|---|
| ReLU (Rectified Linear Unit) | Mặc định cho CNN (Convolutional Neural Network), MLP (Multi-Layer Perceptron) | Nơ-ron có thể "chết" khi đầu vào luôn âm |
| GELU (Gaussian Error Linear Unit), SiLU (Sigmoid Linear Unit) | Transformer | Trơn, tốn phép tính hơn |
| Sigmoid | Đầu ra hai lớp, cổng | Đạo hàm tối đa 0,25: gradient biến mất |

| Khởi tạo | Phương sai trọng số | Dùng với |
|---|---|---|
| Xavier / Glorot | $2/(n_{in} + n_{out})$ | tanh, sigmoid |
| He / Kaiming | $2/n_{in}$ | ReLU |

**Adam:** $m \leftarrow \beta_1m + (1-\beta_1)g$; $v \leftarrow \beta_2v + (1-\beta_2)g^2$; $\hat{m} = m/(1-\beta_1^t)$; $\hat{v} = v/(1-\beta_2^t)$; $\theta \leftarrow \theta - \eta\hat{m}/(\sqrt{\hat{v}} + \epsilon)$. Mặc định 0,9; 0,999; 10⁻⁸.

## 4. Chuẩn hóa, kiến trúc và học chuyển giao

| Chuẩn hóa | Lấy trung bình và phương sai theo | Lưu ý |
|---|---|---|
| BatchNorm (Batch Normalization) | Batch và không gian, từng kênh | Suy luận dùng thống kê chạy; kém khi batch < 8 |
| LayerNorm (Layer Normalization) | Mọi đặc trưng của một mẫu | Không phụ thuộc batch; mặc định của Transformer |
| GroupNorm (Group Normalization) | Từng nhóm kênh của một mẫu | Thay BatchNorm khi batch nhỏ (detection, segmentation) |
| RMSNorm | Chỉ chia cho căn trung bình bình phương | Rẻ hơn LayerNorm; dùng trong nhiều LLM (Large Language Model) |

Công thức chung: $y = \gamma\,\dfrac{x - \mu}{\sqrt{\sigma^2 + \epsilon}} + \beta$. Dropout tỉ lệ $p$ nhân đầu ra giữ lại với $1/(1 - p)$ khi huấn luyện, tắt khi suy luận.

| Kiến trúc | Ý tưởng chính | Dùng cho |
|---|---|---|
| ResNet (Residual Network) | Kết nối tắt $y = x + F(x)$: gradient đi thẳng qua phép cộng | Backbone phân loại, phát hiện |
| U-Net | Encoder–decoder có kết nối tắt giữa các mức phân giải | Phân đoạn, ảnh y tế |
| FPN (Feature Pyramid Network) | Gộp đặc trưng nhiều tỉ lệ từ trên xuống | Phát hiện vật nhỏ và lớn |
| ViT (Vision Transformer) | Cắt ảnh thành patch, mỗi patch là một token | Backbone khi có nhiều dữ liệu hoặc tiền huấn luyện (DINOv2, MAE) |

**ViT.** Ảnh 224 × 224, patch 16 → 14 × 14 = 196 token (+ 1 token lớp). Chi phí attention tăng theo bình phương số token: patch 8 cho 784 token, attention tốn gấp 16 lần.

**Học chuyển giao.** Ít dữ liệu, miền gần: đóng băng backbone, chỉ huấn luyện đầu ra. Đủ dữ liệu hoặc miền khác: tinh chỉnh toàn bộ với LR (Learning Rate) nhỏ. Mô hình lớn: LoRA (Low-Rank Adaptation), $W + \frac{\alpha}{r}BA$ với $B \in \mathbb{R}^{d \times r}$, $A \in \mathbb{R}^{r \times k}$, chỉ huấn luyện $r(d + k)$ tham số: ma trận 4096 × 4096 với hạng 8 cần 65536 thay vì 16,8 triệu (0,4%).

## 5. Tích chập (CNN)

| Đại lượng | Công thức |
|---|---|
| Kích thước đầu ra | $\left\lfloor\dfrac{n + 2p - d(k-1) - 1}{s}\right\rfloor + 1$ |
| Số tham số | $(k^2C_{in} + 1)C_{out}$ |
| Phép nhân–cộng MAC (Multiply–Accumulate) | $k^2C_{in}C_{out}H_{out}W_{out}$ |
| Trường nhìn của chuỗi tầng | $r_l = r_{l-1} + (k_l - 1)\prod_{i \lt l}s_i$ |

**Ví dụ số.** Ảnh 224, k = 7, s = 2, p = 3 → đầu ra 112. Từ 3 lên 64 kênh: 9472 tham số (có bias).

## 6. Attention

$$
\mathrm{Attention}(Q, K, V) = \mathrm{softmax}\left(\frac{QK^T}{\sqrt{d_k}} + M\right)V
$$

| Đại lượng | Giá trị |
|---|---|
| Chia cho $\sqrt{d_k}$ | Giữ phương sai của tích vô hướng gần 1, tránh softmax bão hòa |
| Mặt nạ nhân quả $M$ | $-\infty$ tại vị trí tương lai |
| Chi phí theo độ dài chuỗi $T$ | Tính toán $O(T^2d)$ |

Mã hóa vị trí: sin/cos cố định, vector học được (ViT), hoặc RoPE (Rotary Position Embedding) xoay Q và K theo vị trí (đa số LLM). Phần riêng của LLM (token, sinh văn bản, KV cache, RAG (Retrieval-Augmented Generation)) nằm ở [cheatsheet 13](13-llm-va-rag.md).

## 7. Huấn luyện trong thực tế

![Lịch learning rate: warmup rồi giảm theo cosine, so với giảm theo bậc](images/ml-lr-schedule.svg)

| Nội dung | Quy tắc thường dùng |
|---|---|
| Tìm learning rate | Quét LR tăng theo cấp số nhân trong vài trăm bước; chọn thấp hơn khoảng 10 lần điểm loss tăng vọt |
| Đổi batch size | Tăng batch $k$ lần thì tăng LR khoảng $k$ lần SGD (Stochastic Gradient Descent) hoặc $\sqrt{k}$ lần (Adam), kèm warmup |
| Warmup | Tăng LR tuyến tính từ gần 0 trong vài trăm tới vài nghìn bước đầu |
| Mixed precision | bf16 cùng dải số mũ với fp32, không cần loss scaling; fp16 cần loss scaling động |
| Gradient clipping | Kẹp chuẩn gradient (thường 1,0); bắt buộc với Transformer và RNN (Recurrent Neural Network) |
| Augmentation | Lật, cắt, đổi màu, mosaic, mixup; biến đổi cả nhãn (hộp, mặt nạ, điểm mốc trái–phải) cho khớp |
| Tái lập, checkpoint | Cố định seed, ghi phiên bản thư viện; checkpoint lưu cả optimizer, scheduler, số bước |

| Triệu chứng | Kiểm tra trước |
|---|---|
| Loss không giảm ngay từ đầu | Nhãn lệch với ảnh, sai chuẩn hóa đầu vào, LR quá nhỏ hoặc quá lớn, quên `zero_grad` |
| Loss thành NaN (Not a Number) | LR quá lớn, log của 0, chia cho 0, tràn fp16 |
| Validation dao động mạnh | Tập validation quá nhỏ, hoặc BatchNorm với batch nhỏ |

## 8. Đánh giá

| Chỉ số | Công thức | Dùng khi |
|---|---|---|
| Precision | $TP/(TP + FP)$ | Báo nhầm tốn kém |
| Recall / TPR (True Positive Rate) | $TP/(TP + FN)$ | Bỏ sót tốn kém |
| FPR (False Positive Rate) | $FP/(FP + TN)$ | Trục hoành của ROC (Receiver Operating Characteristic) |
| F1 | $2PR/(P + R)$ | Cân bằng precision và recall |
| MCC (Matthews Correlation Coefficient) | $\dfrac{TP \cdot TN - FP \cdot FN}{\sqrt{(TP+FP)(TP+FN)(TN+FP)(TN+FN)}}$ | Lớp mất cân bằng |
| RMSE (Root Mean Square Error), MAE | $\sqrt{\frac{1}{n}\sum e^2}$, $\frac{1}{n}\sum\lvert e\rvert$ | Hồi quy; RMSE nhạy với outlier |
| ECE (Expected Calibration Error) | $\sum_b\frac{n_b}{n}\lvert acc_b - conf_b\rvert$ | Độ tin cậy có đúng không |

![Phân bố điểm, ROC và PR cho cùng một mô hình](images/ml-roc.svg)

*AUC (Area Under the Curve) 0,92 trông tốt, nhưng khi chỉ 10% mẫu là dương, precision tại ngưỡng này chỉ 0,37: xem PR (Precision–Recall) khi lớp dương hiếm.*

Luôn kèm khoảng tin cậy cho chỉ số ([03](03-xac-suat-thong-ke.md), mục 6). Chọn ngưỡng trên tập validation, không trên tập test.

## 9. Phát hiện, phân đoạn và theo dõi

**Định dạng hộp:** $(x_1, y_1, x_2, y_2)$ theo pixel (VOC (Visual Object Classes), torchvision); $(x, y, w, h)$ từ góc trên trái COCO (Common Objects in Context); $(c_x, c_y, w, h)$ chuẩn hóa về [0, 1] YOLO (You Only Look Once).

**IoU (Intersection over Union) nhạy với vật nhỏ.** Hộp 10 × 10 px lệch 2 px theo cả hai trục: IoU = 64/136 ≈ 0,47, rớt dưới ngưỡng 0,5. Hộp 100 × 100 lệch cùng 2 px: IoU ≈ 0,92.

![NMS giữ hộp điểm cao nhất và bỏ các hộp trùng](images/ml-nms.svg)

**NMS (Non-Maximum Suppression):** lấy hộp điểm cao nhất, bỏ mọi hộp cùng lớp có IoU với nó vượt ngưỡng (thường 0,45–0,7), lặp lại. Ngưỡng thấp làm mất vật đứng sát nhau; ngưỡng cao để lại hộp trùng. DETR (DEtection TRansformer), RT-DETR (Real-Time DEtection TRansformer) không cần NMS.

| Chỉ số | Định nghĩa | Ghi nhớ |
|---|---|---|
| AP (Average Precision) | Diện tích dưới đường PR (nội suy) của một lớp | Gộp mọi ngưỡng điểm |
| mAP (mean Average Precision)@0,5 | Trung bình AP các lớp, hộp đúng khi IoU ≥ 0,5 | Chỉ số kiểu Pascal VOC |
| mAP@0,5:0,95 | Trung bình thêm trên 10 ngưỡng IoU 0,5; 0,55; …; 0,95 | Chỉ số chính của COCO; đòi hỏi định vị chính xác |
| Dice | $\dfrac{2\lvert A \cap B\rvert}{\lvert A\rvert + \lvert B\rvert} = \dfrac{2\,\mathrm{IoU}}{1 + \mathrm{IoU}}$ | IoU 0,5 ứng với Dice 0,67 |
| mIoU (mean Intersection over Union) | Trung bình IoU theo lớp trên toàn tập | Phân đoạn ngữ nghĩa |
| MOTA (Multiple Object Tracking Accuracy) | $1 - \dfrac{\mathrm{FN} + \mathrm{FP} + \mathrm{IDSW}}{\mathrm{GT}}$ | Thiên về phát hiện |
| IDF1 (Identification F1 score) | $\dfrac{2\,\mathrm{IDTP}}{2\,\mathrm{IDTP} + \mathrm{IDFP} + \mathrm{IDFN}}$ | Thiên về giữ đúng danh tính |
| HOTA (Higher Order Tracking Accuracy) | $\sqrt{\mathrm{DetA} \cdot \mathrm{AssA}}$ | Cân bằng phát hiện và liên kết |

**Theo dõi bằng phát hiện** (SORT (Simple Online and Realtime Tracking), ByteTrack): dự đoán track bằng Kalman vận tốc không đổi ([cheatsheet 09](09-uoc-luong-trang-thai.md)), ghép với phát hiện mới bằng thuật toán Hungary trên chi phí $1 - \mathrm{IoU}$ (DeepSORT thêm đặc trưng ngoại hình; ByteTrack ghép thêm phát hiện điểm thấp để giữ track bị che).

## 10. Mô hình cổ điển và tối ưu mô hình

| Mô hình | Điểm mạnh | Lưu ý |
|---|---|---|
| Hồi quy tuyến tính, logistic | Nhanh, diễn giải được | Chuẩn hóa đặc trưng khi có hiệu chỉnh |
| Gradient boosting | Thường mạnh nhất trên dữ liệu bảng | Không ngoại suy tốt |
| k-means | Gom cụm nhanh | Phải chọn k; giả định cụm gần hình cầu |

**Lượng tử hóa int8 (affine):** $q = \mathrm{clamp}(\mathrm{round}(x/s) + z, -128, 127)$, $x \approx s(q - z)$, với $s = (x_{max} - x_{min})/255$. Luôn đo lại độ chính xác trên tập hiệu chuẩn đại diện.

| Kỹ thuật | Cách làm | Ghi nhớ |
|---|---|---|
| PTQ (Post-Training Quantization) int8 | Đo dải giá trị kích hoạt trên vài trăm ảnh hiệu chuẩn | Không cần huấn luyện lại; ảnh hiệu chuẩn phải giống dữ liệu thật |
| QAT (Quantization-Aware Training) | Chèn phép lượng tử hóa giả khi huấn luyện | Dùng khi PTQ mất quá nhiều độ chính xác |
| Theo kênh (per-channel) | Mỗi kênh đầu ra một $s$ riêng | Gần như bắt buộc cho trọng số tích chập |
| Tỉa (pruning) | Bỏ trọng số hoặc kênh nhỏ, rồi tinh chỉnh lại | Chỉ tỉa cả kênh mới chắc chắn nhanh hơn |

FP16/BF16 (16-bit Floating Point / Brain Floating Point) gần như không mất độ chính xác. Khi triển khai (ONNX (Open Neural Network Exchange), TensorRT): so đầu ra với framework gốc trên cùng đầu vào (lệch cỡ 10⁻³ với fp16) → đo độ chính xác → rồi mới đo tốc độ.

## 11. Lỗi hay gặp

- **Rò rỉ dữ liệu.** Tính trung bình và σ trên toàn bộ dữ liệu trước khi chia tập, hoặc chia ngẫu nhiên các khung hình của cùng một video.
- **Đưa softmax vào hàm cross-entropy đã có sẵn softmax** (ví dụ `nn.CrossEntropyLoss` nhận logits).
- **Quên `model.eval()`** khi suy luận: dropout và batch norm chạy sai chế độ.
- **Báo accuracy khi lớp mất cân bằng.** 99% có thể là mô hình luôn đoán "không lỗi".
- **Không thử quá khớp một batch nhỏ trước.** Nếu loss không về gần 0, pipeline có lỗi.
- **Nhầm định dạng hộp** (xyxy, xywh, tâm chuẩn hóa) khi đổi framework: mAP gần 0 mà không có lỗi nào.
- **Tiền xử lý khi triển khai khác khi huấn luyện** (BGR/RGB (Blue-Green-Red / Red-Green-Blue), chuẩn hóa, cách resize): độ chính xác giảm âm thầm.

## Nguồn

1. I. Goodfellow, Y. Bengio, A. Courville, *Deep Learning*, MIT Press, 2016: <https://www.deeplearningbook.org/>.
2. Stanford, *CS231n: Deep Learning for Computer Vision*: <https://cs231n.github.io/>. Lan truyền ngược, CNN, khởi tạo.
3. A. Vaswani và cộng sự, "Attention Is All You Need", 2017: <https://arxiv.org/abs/1706.03762>; A. Dosovitskiy và cộng sự, "An Image is Worth 16x16 Words", 2020: <https://arxiv.org/abs/2010.11929>.
4. D. P. Kingma, J. Ba, "Adam", 2014: <https://arxiv.org/abs/1412.6980>; P. Goyal và cộng sự, "Accurate, Large Minibatch SGD", 2017: <https://arxiv.org/abs/1706.02677>.
5. S. Ioffe, C. Szegedy, "Batch Normalization", 2015: <https://arxiv.org/abs/1502.03167>; K. He và cộng sự, "Deep Residual Learning for Image Recognition", 2015: <https://arxiv.org/abs/1512.03385>.
6. E. J. Hu và cộng sự, "LoRA", 2021: <https://arxiv.org/abs/2106.09685>; G. Hinton, O. Vinyals, J. Dean, "Distilling the Knowledge in a Neural Network", 2015: <https://arxiv.org/abs/1503.02531>.
7. A. Karpathy, *A Recipe for Training Neural Networks*, 2019: <https://karpathy.github.io/2019/04/25/recipe/>. Gỡ lỗi huấn luyện.
8. scikit-learn, *Metrics and scoring*: <https://scikit-learn.org/stable/modules/model_evaluation.html>; COCO detection evaluation: <https://cocodataset.org/#detection-eval>.
9. J. Luiten và cộng sự, "HOTA", *IJCV*, 2021: <https://arxiv.org/abs/2009.07736>; Y. Zhang và cộng sự, "ByteTrack", 2022: <https://arxiv.org/abs/2110.06864>.
10. B. Jacob và cộng sự, "Quantization and Training of Neural Networks for Efficient Integer-Arithmetic-Only Inference", 2017: <https://arxiv.org/abs/1712.05877>.
