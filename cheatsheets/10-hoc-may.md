# 10. Học máy và mạng nơ-ron

> **Dùng nhiều ở:** AI Engineering ([1.1](https://github.com/namlp198/ai-engineering-master-curriculum/blob/main/01-ml-fundamentals/lessons/1.1-hoc-may-cot-loi.md), [1.2](https://github.com/namlp198/ai-engineering-master-curriculum/blob/main/01-ml-fundamentals/lessons/1.2-mang-no-ron.md), [1.3](https://github.com/namlp198/ai-engineering-master-curriculum/blob/main/01-ml-fundamentals/lessons/1.3-do-luong-va-danh-gia.md), [2.2](https://github.com/namlp198/ai-engineering-master-curriculum/blob/main/02-llm-fundamentals/lessons/2.2-transformer-va-kv-cache.md)), Computer Vision (M04, M05, M10).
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
| Phát hiện vật thể | $1 - \mathrm{IoU}$ và các biến thể GIoU, DIoU, CIoU | |

$$
\mathrm{softmax}(z)_i = \frac{e^{z_i}}{\sum_j e^{z_j}}, \qquad \frac{\partial \ell_{CE}}{\partial z} = \hat{p} - y_{onehot}
$$

Hiệu chỉnh L2 co trọng số về 0; L1 tạo nghiệm thưa. Với Adam, dùng weight decay tách rời (AdamW).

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
| ReLU | Mặc định cho CNN, MLP | Nơ-ron có thể "chết" khi đầu vào luôn âm |
| GELU, SiLU | Transformer | Trơn, tốn phép tính hơn |
| Sigmoid | Đầu ra hai lớp, cổng | Đạo hàm tối đa 0,25: gradient biến mất |
| Softmax | Đầu ra nhiều lớp | Kết hợp sẵn trong hàm cross-entropy của framework |

| Khởi tạo | Phương sai trọng số | Dùng với |
|---|---|---|
| Xavier / Glorot | $2/(n_{in} + n_{out})$ | tanh, sigmoid |
| He / Kaiming | $2/n_{in}$ | ReLU |

**Adam:** $m \leftarrow \beta_1m + (1-\beta_1)g$; $v \leftarrow \beta_2v + (1-\beta_2)g^2$; $\hat{m} = m/(1-\beta_1^t)$; $\hat{v} = v/(1-\beta_2^t)$; $\theta \leftarrow \theta - \eta\hat{m}/(\sqrt{\hat{v}} + \epsilon)$. Mặc định 0,9; 0,999; 10⁻⁸.

## 4. Tích chập (CNN)

| Đại lượng | Công thức |
|---|---|
| Kích thước đầu ra | $\left\lfloor\dfrac{n + 2p - d(k-1) - 1}{s}\right\rfloor + 1$ |
| Số tham số | $(k^2C_{in} + 1)C_{out}$ |
| Phép nhân–cộng (MAC) | $k^2C_{in}C_{out}H_{out}W_{out}$ |
| Trường nhìn của chuỗi tầng | $r_l = r_{l-1} + (k_l - 1)\prod_{i \lt l}s_i$ |

**Ví dụ số.** Ảnh 224, k = 7, s = 2, p = 3 → đầu ra 112. Từ 3 lên 64 kênh: 9472 tham số (có bias).

## 5. Attention

$$
\mathrm{Attention}(Q, K, V) = \mathrm{softmax}\left(\frac{QK^T}{\sqrt{d_k}} + M\right)V
$$

| Đại lượng | Giá trị |
|---|---|
| Chia cho $\sqrt{d_k}$ | Giữ phương sai của tích vô hướng gần 1, tránh softmax bão hòa |
| Mặt nạ nhân quả $M$ | $-\infty$ tại vị trí tương lai |
| Chi phí theo độ dài chuỗi $T$ | Tính toán $O(T^2d)$ |
| Bộ nhớ KV cache | $2 \cdot L \cdot n_{kv} \cdot d_{head} \cdot T \cdot \text{byte}$ cho mỗi chuỗi |

**Ví dụ số.** L = 32 tầng, 8 đầu KV, $d_{head}$ = 128, T = 8192, 2 byte: đúng 1 GiB cho mỗi chuỗi.

## 6. Đánh giá

| Chỉ số | Công thức | Dùng khi |
|---|---|---|
| Precision | $TP/(TP + FP)$ | Báo nhầm tốn kém |
| Recall / TPR | $TP/(TP + FN)$ | Bỏ sót tốn kém |
| FPR | $FP/(FP + TN)$ | Trục hoành của ROC |
| F1 | $2PR/(P + R)$ | Cân bằng precision và recall |
| MCC | $\dfrac{TP \cdot TN - FP \cdot FN}{\sqrt{(TP+FP)(TP+FN)(TN+FP)(TN+FN)}}$ | Lớp mất cân bằng |
| IoU | Diện tích giao / diện tích hợp | Phát hiện, phân đoạn |
| mAP | Trung bình AP (diện tích dưới đường PR) theo lớp | Phát hiện vật thể |
| RMSE, MAE | $\sqrt{\frac{1}{n}\sum e^2}$, $\frac{1}{n}\sum\lvert e\rvert$ | Hồi quy; RMSE nhạy với outlier |
| ECE | $\sum_b\frac{n_b}{n}\lvert acc_b - conf_b\rvert$ | Độ tin cậy có đúng không |

![Phân bố điểm, ROC và PR cho cùng một mô hình](images/ml-roc.svg)

*AUC 0,92 trông tốt, nhưng khi chỉ 10% mẫu là dương, precision tại ngưỡng này chỉ 0,37. Hãy xem PR khi lớp dương hiếm.*

Luôn kèm khoảng tin cậy cho chỉ số ([03](03-xac-suat-thong-ke.md), mục 6). Chọn ngưỡng trên tập validation, không trên tập test.

## 7. Mô hình cổ điển và lượng tử hóa

| Mô hình | Điểm mạnh | Lưu ý |
|---|---|---|
| Hồi quy tuyến tính, logistic | Nhanh, diễn giải được | Chuẩn hóa đặc trưng khi có hiệu chỉnh |
| Gradient boosting | Thường mạnh nhất trên dữ liệu bảng | Không ngoại suy tốt |
| Random forest | Ít phải chỉnh | Mô hình lớn |
| k-means | Gom cụm nhanh | Phải chọn k; giả định cụm gần hình cầu |
| PCA | Giảm chiều | Trừ trung bình trước |

**Lượng tử hóa int8 (affine):** $q = \mathrm{clamp}(\mathrm{round}(x/s) + z, -128, 127)$, $x \approx s(q - z)$, với $s = (x_{max} - x_{min})/255$. Luôn đo lại độ chính xác trên tập hiệu chuẩn đại diện.

## 8. Lỗi hay gặp

- **Rò rỉ dữ liệu.** Tính trung bình và σ trên toàn bộ dữ liệu trước khi chia tập, hoặc chia ngẫu nhiên các khung hình của cùng một video.
- **Đưa softmax vào hàm cross-entropy đã có sẵn softmax** (ví dụ `nn.CrossEntropyLoss` nhận logits).
- **Quên `model.eval()`** khi suy luận: dropout và batch norm chạy sai chế độ.
- **Báo accuracy khi lớp mất cân bằng.** 99% có thể là mô hình luôn đoán "không lỗi".
- **Không thử quá khớp một batch nhỏ trước.** Nếu loss không về gần 0, pipeline có lỗi.

## Nguồn

1. I. Goodfellow, Y. Bengio, A. Courville, *Deep Learning*, MIT Press, 2016: <https://www.deeplearningbook.org/>. Mục 1–4.
2. C. M. Bishop, *Pattern Recognition and Machine Learning*, Springer, 2006: <https://www.microsoft.com/en-us/research/publication/pattern-recognition-machine-learning/>. Bias–variance, mô hình xác suất.
3. Stanford, *CS231n: Deep Learning for Computer Vision*: <https://cs231n.github.io/>. Lan truyền ngược, CNN, khởi tạo.
4. A. Vaswani và cộng sự, *Attention Is All You Need*, 2017: <https://arxiv.org/abs/1706.03762>. Mục 5.
5. D. P. Kingma, J. Ba, *Adam: A Method for Stochastic Optimization*, 2014: <https://arxiv.org/abs/1412.6980>.
6. scikit-learn, *Metrics and scoring*: <https://scikit-learn.org/stable/modules/model_evaluation.html>. Mục 6.
7. B. Jacob và cộng sự, *Quantization and Training of Neural Networks for Efficient Integer-Arithmetic-Only Inference*, 2017: <https://arxiv.org/abs/1712.05877>. Lượng tử hóa.
