# 13. Mô hình ngôn ngữ lớn và RAG

> **Dùng nhiều ở:** AI Engineering ([2.1](https://github.com/namlp198/ai-engineering-master-curriculum/blob/main/02-llm-fundamentals/lessons/2.1-tokenization.md), [2.2](https://github.com/namlp198/ai-engineering-master-curriculum/blob/main/02-llm-fundamentals/lessons/2.2-transformer-va-kv-cache.md), [2.4](https://github.com/namlp198/ai-engineering-master-curriculum/blob/main/02-llm-fundamentals/lessons/2.4-dieu-khien-va-do-inference.md), [4.3](https://github.com/namlp198/ai-engineering-master-curriculum/blob/main/04-context-rag/lessons/4.3-hybrid-retrieval.md), [4.5](https://github.com/namlp198/ai-engineering-master-curriculum/blob/main/04-context-rag/lessons/4.5-danh-gia-rag.md)), Computer Vision ([12.1](https://github.com/namlp198/computer-vision-master-curriculum/blob/main/12-advanced-perception/lessons/12.1-foundation-models-for-vision.md), [15.4](https://github.com/namlp198/computer-vision-master-curriculum/blob/main/15-humanoid-vision/lessons/15.4-vision-language-action.md)).
>
> **Đọc trước:** [10. Học máy (attention)](10-hoc-may.md), [03. Xác suất thống kê](03-xac-suat-thong-ke.md), [12. Entropy và cross-entropy](12-thong-tin-truyen-thong-mang.md).
>
> **Ký hiệu:** $N$ số tham số, $L$ số tầng, $d$ chiều ẩn, $T$ độ dài chuỗi (token), $V$ kích thước từ vựng.

## 1. Token

| Nội dung | Ghi nhớ |
|---|---|
| BPE (Byte-Pair Encoding) | Bắt đầu từ byte, lặp lại việc gộp cặp xuất hiện nhiều nhất thành token mới |
| Tiếng Anh | Khoảng 4 ký tự hoặc 0,75 từ mỗi token |
| Tiếng Việt, mã nguồn, số | Thường tốn nhiều token hơn cho cùng nội dung; đo bằng đúng tokenizer của mô hình |
| Chi phí một lời gọi | $n_{in} \cdot p_{in} + n_{out} \cdot p_{out}$; giá token ra thường gấp vài lần token vào |
| Giới hạn ngữ cảnh | Tính chung token vào và token ra |

Token là đơn vị của mọi thứ: giá, độ trễ, giới hạn ngữ cảnh. Mô hình không "thấy" ký tự, nên đếm chữ, đảo chuỗi và so sánh số nhiều chữ số dễ sai.

## 2. Kích thước và chi phí tính toán

| Đại lượng | Công thức xấp xỉ |
|---|---|
| Tham số mỗi tầng (FFN (Feed-Forward Network) rộng 4d) | $\approx 12d^2$: attention $4d^2$, FFN $8d^2$ |
| Tổng tham số | $N \approx 12Ld^2 + Vd$ |
| FLOP (Floating-Point Operation) suy luận | $\approx 2N$ cho mỗi token |
| FLOP huấn luyện | $\approx 6ND$ với $D$ token huấn luyện |
| Bộ nhớ trọng số | $N \times$ byte mỗi số: 8B ở fp16 là 16 GB (gigabyte), ở int4 khoảng 4–5 GB |
| KV (Key–Value) cache | $2 \cdot L \cdot n_{kv} \cdot d_{head} \cdot T \cdot B \cdot$ byte |

![Bộ nhớ KV cache tăng tuyến tính theo độ dài ngữ cảnh](images/llm-kvcache.svg)

*Mô hình 8B: 32 tầng, 8 đầu KV, d_head = 128, fp16. Mỗi token tốn 128 KiB (kibibyte); 8192 token là 1 GiB (gibibyte) cho mỗi chuỗi.*

**Prefill và decode.** Prefill xử lý cả prompt song song, bị giới hạn bởi khả năng tính toán. Decode sinh từng token, mỗi bước phải đọc lại toàn bộ trọng số và KV cache, nên bị giới hạn bởi băng thông bộ nhớ:

$$
\text{token/s (batch 1)} \lesssim \frac{\text{băng thông bộ nhớ}}{\text{byte trọng số} + \text{byte KV cache}}
$$

**Ví dụ số.** 16 GB trọng số trên GPU (Graphics Processing Unit) 1 TB (terabyte)/s: tối đa khoảng 60 token/s cho một chuỗi. Batch lớn hơn dùng chung một lần đọc trọng số, nên tổng thông lượng tăng gần tuyến tính cho tới khi chạm giới hạn tính toán hoặc bộ nhớ KV.

| Chỉ số độ trễ | Định nghĩa |
|---|---|
| TTFT (Time To First Token) | Thời gian tới token đầu tiên: hàng đợi + prefill |
| TPOT (Time Per Output Token) | Thời gian mỗi token ra trong pha decode |
| Tổng | $\mathrm{TTFT} + (n_{out} - 1) \cdot \mathrm{TPOT}$ |

## 3. Sinh token và độ bất định

$$
p_i = \frac{\exp(z_i / \tau)}{\sum_j \exp(z_j / \tau)}
$$

![Nhiệt độ làm phân phối nhọn hơn hoặc phẳng hơn](images/llm-temperature.svg)

*Cùng 6 logit. τ nhỏ dồn xác suất vào token lớn nhất; τ lớn làm các token hiếm có cơ hội hơn.*

| Cách chọn | Quy tắc | Dùng khi |
|---|---|---|
| Greedy, $\tau \to 0$ | Luôn lấy token xác suất cao nhất | Trích xuất, phân loại, đầu ra có cấu trúc |
| Top-k | Chỉ giữ $k$ token cao nhất rồi chuẩn hóa lại | Cắt đuôi cố định |
| Top-p (nucleus) | Giữ tập nhỏ nhất có tổng xác suất $\ge p$ | Văn bản tự nhiên, thường p = 0,9–0,95 |
| Phạt lặp | Giảm logit của token đã xuất hiện | Tránh vòng lặp |

- **Perplexity:** $\mathrm{PPL} = \exp\left(-\frac{1}{T}\sum_t \log p(x_t \mid x_{<t})\right)$. NLL (Negative Log-Likelihood) trung bình 2,0 nat cho PPL (Perplexity) ≈ 7,4: mô hình "phân vân" như giữa khoảng 7 lựa chọn đều nhau. Chỉ so sánh được khi dùng cùng tokenizer.
- **$\tau = 0$ vẫn chưa chắc tất định:** thứ tự cộng dấu phẩy động thay đổi theo batch và phần cứng. Cần tái lập thì ghi lại cả phiên bản mô hình, prompt và tham số; kiểm thử bằng tiêu chí, không bằng so khớp chuỗi.

## 4. Embedding và tìm kiếm vector

| Độ đo | Công thức | Ghi chú |
|---|---|---|
| Cosine | $\dfrac{a^T b}{\lVert a\rVert\lVert b\rVert}$ | Không phụ thuộc độ dài vector |
| Tích vô hướng | $a^T b$ | Bằng cosine khi đã chuẩn hóa |
| L2 | $\lVert a - b\rVert^2 = 2 - 2\cos$ | Với vector đơn vị: cùng thứ hạng với cosine |

| Chỉ mục | Tìm kiếm | Khi nào |
|---|---|---|
| Flat (vét cạn) | $O(Nd)$, chính xác | Dưới khoảng 10⁵ vector, hoặc làm chuẩn để đo recall |
| HNSW (Hierarchical Navigable Small World) | Đồ thị nhiều tầng, gần $O(\log N)$ | Mặc định phổ biến; tốn thêm RAM (Random-Access Memory) cho cạnh |
| IVF (Inverted File index) (+PQ (Product Quantization)) | Gom cụm, chỉ quét vài cụm; PQ nén vector | Rất nhiều vector, RAM hạn chế |

**Ví dụ số.** 1 triệu đoạn văn, d = 1024, float32: 1 triệu × 1024 × 4 byte ≈ 4,1 GB chưa kể chỉ mục. Lượng tử hóa int8 còn khoảng 1 GB.

**Chia đoạn (chunking).** Đoạn quá ngắn mất ngữ cảnh; quá dài làm loãng embedding và tốn token. Điểm khởi đầu thường gặp là vài trăm token, chồng lấn 10–20%, cắt theo cấu trúc (tiêu đề, đoạn văn) trước khi cắt theo độ dài.

## 5. Truy hồi lai và xếp hạng lại

![Luồng RAG: truy hồi lai, gộp, xếp hạng lại, sinh câu trả lời](images/llm-rag.svg)

**BM25** (Best Matching 25) cho từ khóa, mã định danh, tên riêng:

$$
\mathrm{BM25}(q, D) = \sum_{t \in q} \mathrm{IDF}(t)\,\frac{f(t, D)\,(k_1 + 1)}{f(t, D) + k_1\left(1 - b + b\,\dfrac{\lvert D\rvert}{\mathrm{avgdl}}\right)}
$$

với $\mathrm{IDF}(t) = \ln\left(\dfrac{N - n_t + 0{,}5}{n_t + 0{,}5} + 1\right)$, thường $k_1 \in [1{,}2;\ 2]$, $b = 0{,}75$. $f$ là số lần từ xuất hiện trong tài liệu; $k_1$ làm bão hòa tần suất; $b$ phạt tài liệu dài.

**RRF** (Reciprocal Rank Fusion) gộp nhiều danh sách chỉ dựa vào thứ hạng, không cần chuẩn hóa điểm:

$$
\mathrm{RRF}(d) = \sum_{r \in \text{các bộ truy hồi}} \frac{1}{k + \mathrm{rank}_r(d)}, \qquad k = 60
$$

**Ví dụ số.** Tài liệu A đứng hạng 1 ở BM25 và 10 ở vector: 1/61 + 1/70 ≈ 0,0307. Tài liệu B đứng hạng 3 ở cả hai: 2/63 ≈ 0,0317. B thắng: đồng thuận giữa hai bộ truy hồi được thưởng hơn một lần đứng đầu.

| Bước | Mô hình | Chi phí |
|---|---|---|
| Bi-encoder (embedding) | Mã hóa câu hỏi và tài liệu riêng rẽ | Tài liệu mã hóa trước; truy vấn rất rẻ |
| Cross-encoder (rerank) | Đọc cặp (câu hỏi, tài liệu) cùng lúc | Chính xác hơn, nhưng chỉ chạy trên top 20–100 |

## 6. Đánh giá RAG

Đo riêng từng tầng: truy hồi có lấy đúng tài liệu không, rồi câu trả lời có bám vào tài liệu không.

| Chỉ số | Công thức | Đo gì |
|---|---|---|
| Recall@k | Số tài liệu liên quan trong top k / tổng số liên quan | Có lấy đủ bằng chứng không |
| Precision@k | Số liên quan trong top k / k | Ngữ cảnh có bị nhiễu không |
| MRR (Mean Reciprocal Rank) | Trung bình $1/\mathrm{rank}$ của kết quả đúng đầu tiên | Kết quả đúng có đứng đầu không |
| nDCG@k | $\mathrm{DCG}/\mathrm{IDCG}$, $\mathrm{DCG} = \sum_i \dfrac{rel_i}{\log_2(i + 1)}$ | Thứ tự, có mức độ liên quan |
| Faithfulness | Tỉ lệ khẳng định trong câu trả lời được ngữ cảnh hỗ trợ | Bịa thêm (hallucination) |
| Answer relevance | Câu trả lời có đáp đúng câu hỏi không | Lạc đề, trả lời né |

**Cỡ mẫu.** Khoảng tin cậy 95% cho một tỉ lệ: $\pm 1{,}96\sqrt{p(1-p)/n}$. 100 câu hỏi với độ chính xác 80% cho ±7,8 điểm phần trăm, nên chênh 3 điểm giữa hai cấu hình chưa nói lên gì. Cần ±5% ở p = 0,5 thì phải khoảng 385 câu. So sánh hai cấu hình trên **cùng** bộ câu hỏi (cặp) thì cần ít mẫu hơn.

**Giám khảo LLM (Large Language Model).** Hiệu chuẩn với nhãn người trên một tập nhỏ trước khi tin; đổi thứ tự hai đáp án khi so cặp để khử thiên vị vị trí; chấm theo thang rõ ràng thay vì "tốt/xấu".

## 7. Lỗi hay gặp

- **Ước token bằng số ký tự.** Sai lệch lớn với tiếng Việt và mã nguồn; đếm bằng tokenizer thật trước khi tính giá.
- **Quên KV cache khi tính bộ nhớ.** Ngữ cảnh dài và batch lớn có thể tốn nhiều bộ nhớ hơn cả trọng số.
- **Chỉ dùng tìm kiếm vector.** Mã lỗi, mã sản phẩm, tên riêng thường cần BM25; dùng truy hồi lai.
- **Trộn embedding của hai mô hình hoặc hai phiên bản.** Không gian vector khác nhau; đổi mô hình là phải nhúng lại toàn bộ.
- **Đánh giá end-to-end mà không đo truy hồi.** Không biết lỗi nằm ở truy hồi hay ở sinh câu trả lời.
- **Kết luận từ vài chục mẫu.** Tính khoảng tin cậy trước khi tuyên bố cấu hình mới tốt hơn.

## Nguồn

1. A. Vaswani và cộng sự, "Attention Is All You Need", *NeurIPS*, 2017: <https://arxiv.org/abs/1706.03762>.
2. R. Sennrich, B. Haddow, A. Birch, "Neural Machine Translation of Rare Words with Subword Units", *ACL*, 2016: <https://arxiv.org/abs/1508.07909>. BPE.
3. J. Kaplan và cộng sự, "Scaling Laws for Neural Language Models", 2020: <https://arxiv.org/abs/2001.08361>. Số tham số, $2N$ và $6ND$.
4. R. Pope và cộng sự, "Efficiently Scaling Transformer Inference", *MLSys*, 2023: <https://arxiv.org/abs/2211.05102>. Prefill, decode, KV cache.
5. A. Holtzman và cộng sự, "The Curious Case of Neural Text Degeneration", *ICLR*, 2020: <https://arxiv.org/abs/1904.09751>. Top-p.
6. S. Robertson, H. Zaragoza, "The Probabilistic Relevance Framework: BM25 and Beyond", *Foundations and Trends in IR*, 2009: <https://doi.org/10.1561/1500000019>.
7. G. V. Cormack, C. L. A. Clarke, S. Büttcher, "Reciprocal Rank Fusion Outperforms Condorcet and Individual Rank Learning Methods", *SIGIR*, 2009: <https://doi.org/10.1145/1571941.1572114>.
8. Y. A. Malkov, D. A. Yashunin, "Efficient and Robust Approximate Nearest Neighbor Search Using HNSW Graphs", *IEEE TPAMI*, 2020: <https://arxiv.org/abs/1603.09320>.
9. C. D. Manning, P. Raghavan, H. Schütze, *Introduction to Information Retrieval*, Cambridge University Press, 2008: <https://nlp.stanford.edu/IR-book/>. Chỉ số đánh giá.
10. S. Es và cộng sự, "RAGAS: Automated Evaluation of Retrieval Augmented Generation", 2023: <https://arxiv.org/abs/2309.15217>. Faithfulness, answer relevance.
