# 13. Mô hình ngôn ngữ lớn (LLM) và RAG — Hiểu sâu qua thế giới thực (Trợ lý AI kỹ thuật cho Robot & Nhà máy)

> **Tài liệu đồng hành cùng:** [13-llm-va-rag.md](../13-llm-va-rag.md) (bản tóm tắt công thức để tra cứu nhanh).
>
> **Cách đọc hiệu quả:** Hãy tưởng tượng bạn đang xây dựng **một Trợ lý AI kỹ thuật nội bộ (RAG Assistant)** cho đội vận hành 100 robot AGV và nhà máy thông minh. Hệ thống chạy một mô hình **LLM 8B tham số trên GPU 24 GB VRAM**, kết nối với kho **1 triệu đoạn tài liệu kỹ thuật, nhật ký lỗi CAN/Wi-Fi và hướng dẫn sửa chữa**. Mỗi khi kỹ sư hỏi *"Khắc phục mã lỗi `CAN_ERR_0x18` trên AGV thế nào?"*, mọi công thức từ BPE, KV cache, TTFT/TPOT, Top-p, HNSW cho tới BM25, RRF và đánh giá RAG 2 tầng đều đang chạy nối tiếp nhau trong vài trăm mili-giây.

---

## 1. Token: Đơn vị tiền tệ, bộ nhớ và "cặp kính" mà LLM nhìn thế giới

LLM **không bao giờ đọc từng chữ cái** cũng không đọc từng từ tiếng Việt trọn vẹn. Trước khi vào mạng nơ-ron, mọi văn bản đều bị cắt thành các mảnh số nguyên gọi là **token** bằng thuật toán **BPE (Byte-Pair Encoding)**.

![Tách token BPE và sự chênh lệch số token giữa Tiếng Anh, Tiếng Việt và Mã lỗi](images/llm-real-tokenization.svg)

### 1.1. BPE hoạt động thế nào và tại sao LLM hay "đếm chữ sai"?
Nhìn nửa trái hình trên:
- BPE bắt đầu từ từng byte riêng lẻ (`r`, `o`, `b`, `o`, `t`), rồi lặp đi lặp lại việc **gộp cặp xuất hiện nhiều nhất** trong kho huấn luyện thành token mới (`ro` $\to$ `bot` $\to$ `robot`).
- Vì từ `"robot"` cuối cùng chỉ là **1 con số nguyên duy nhất** (ví dụ ID `18492`), mô hình **không nhìn thấy bên trong nó có mấy chữ `'o'`**! Đó là lý do các LLM cực giỏi viết code nhưng lại dễ đếm sai số chữ cái, đảo ngược chuỗi hay cộng nhầm số có 12 chữ số.

### 1.2. Tiếng Anh vs Tiếng Việt vs Mã lỗi — Cú sốc chi phí & ngữ cảnh
Nhìn nửa phải hình trên cho cùng một thông báo kỹ thuật:
- **Tiếng Anh:** `"Robot motor overheated"` $\approx$ **4 token** (trung bình ~4 ký tự hoặc 0,75 từ mỗi token).
- **Tiếng Việt:** `"Động cơ robot quá nhiệt"` có thể bị cắt thành **8–9 token** (gấp đôi tiếng Anh!) vì dấu thanh và byte UTF-8 ít xuất hiện hơn trong tập huấn luyện gốc.
- **Mã lỗi & JSON:** `"ERR_MTR_0x4F2A"` bị băm vụn thành **7 token**.
- **Hệ quả thực tế về tiền và giới hạn ngữ cảnh:**
  $$\text{Chi phí} = n_{in}\cdot p_{in} + n_{out}\cdot p_{out}$$
  - Giá token đầu ra ($p_{out}$) thường đắt gấp **3–5 lần** token đầu vào ($p_{in}$) vì pha sinh token (Decode) tốn tài nguyên GPU hơn rất nhiều (Mục 2).
  - Cửa sổ ngữ cảnh (ví dụ 8 192 hoặc 128 000 token) tính **gộp cả đầu vào lẫn đầu ra** — một câu hỏi tiếng Việt kèm 10 trang log JSON có thể chạm trần nhanh gấp đôi bạn tưởng!

---

## 2. Kích thước, VRAM và tốc độ suy luận: Tại sao GPU 24 GB vẫn dễ tràn bộ nhớ?

Khi triển khai LLM 8B (như Llama-3 8B) tại nhà máy, câu hỏi đầu tiên của kỹ sư luôn là: *"Cần bao nhiêu GB VRAM và chạy được bao nhiêu token/giây?"*

### 2.1. Công thức nhẩm tham số & FLOP trong 5 giây
Với mô hình có $L$ tầng, chiều ẩn $d$, từ vựng $V$ và mạng FFN rộng $4d$:
- **Mỗi tầng Transformer:** Khối Attention tốn $\approx 4d^2$ tham số ($W_Q, W_K, W_V, W_O$), khối FFN tốn $\approx 8d^2$ ($4d \times d$ lên rồi xuống) $\Rightarrow$ tổng mỗi tầng $\approx \mathbf{12d^2}$.
- **Tổng tham số:** $N \approx 12Ld^2 + Vd$.
- **Số phép tính (FLOP):**
  - Suy luận (Inference): mỗi token đi qua mỗi tham số 1 lần nhân + 1 lần cộng $\Rightarrow$ **$\approx 2N$ FLOP/token**.
  - Huấn luyện (Training): thêm lan truyền ngược (tính gradient cho đầu vào và cho trọng số) $\Rightarrow$ gấp 3 lần suy luận $\Rightarrow$ **$\approx 6ND$ FLOP** cho $D$ token huấn luyện.

### 2.2. Trọng số vs KV Cache — "Quả bom ngầm" gây tràn VRAM (OOM)
- **Bộ nhớ trọng số:** $N \times \text{byte/số}$. Mô hình **8B** ở `fp16` (2 byte) chiếm **$8\times 10^9 \times 2 \approx 16\text{ GB}$**; nén lượng tử hóa `int4` (0,5 byte + hệ số scale) chỉ còn **~4–5 GB**.
- **Bộ nhớ KV Cache:** Để không phải tính lại Attention cho toàn bộ prompt cũ mỗi lần sinh thêm 1 token mới, GPU phải lưu lại toàn bộ vector Key và Value của mọi token trước đó:
  $$\text{KV Cache} = 2 \cdot L \cdot n_{kv} \cdot d_{\text{head}} \cdot T \cdot B \cdot \text{byte}$$

![Bộ nhớ KV cache tăng tuyến tính theo độ dài ngữ cảnh](../images/llm-kvcache.svg)

- **Con số thực tế cho mô hình 8B** ($L = 32$, $n_{kv} = 8$ nhờ GQA, $d_{\text{head}} = 128$, `fp16` = 2 byte):
  - Mỗi token tốn: $2 \times 32 \times 8 \times 128 \times 2 = \mathbf{131\,072\text{ byte} = 128\text{ KiB}}$.
  - Một kỹ sư hỏi kèm tài liệu dài $T = 8\,192$ token $\Rightarrow$ riêng KV cache đã tốn **$1\text{ GiB}$**.
  - Nếu có **10 kỹ sư** hỏi cùng lúc ($B = 10$), KV cache vọt lên **10 GiB** + 16 GB trọng số FP16 = **26 GB > 24 GB VRAM $\Rightarrow$ sập server (OOM)!**

![Pha Prefill (tính toán song song) vs Pha Decode (nghẽn băng thông VRAM) và Bộ nhớ GPU](images/llm-real-prefill-decode.svg)

### 2.3. Prefill vs Decode, TTFT vs TPOT — Tại sao GPU 1000 TFLOPS vẫn chỉ ra 60 token/s?
Nhìn hình trên để hiểu bản chất vật lý của suy luận LLM:
1. **Pha Prefill (Giới hạn bởi năng lực tính toán — Compute-bound):** Toàn bộ 2000 token prompt được đưa vào GPU nhân ma trận **song song cùng lúc**. Thời gian chờ hàng đợi + Prefill chính là **TTFT (Time To First Token)** — thời gian kỹ sư thấy chữ đầu tiên hiện ra.
2. **Pha Decode (Giới hạn bởi băng thông bộ nhớ — Memory-bandwidth-bound):** Từ token thứ 2 trở đi, mô hình buộc phải sinh **từng token một**. Để sinh ra đúng **1 token**, GPU phải đọc lại **toàn bộ 16 GB trọng số + KV cache** từ VRAM qua bus bộ nhớ!
   $$\text{token/s (batch 1)} \lesssim \frac{\text{Băng thông bộ nhớ VRAM}}{\text{byte trọng số} + \text{byte KV cache}}$$
   - **Ví dụ số:** GPU có băng thông **1 TB/s** (1000 GB/s) chạy mô hình 8B FP16 (16 GB trọng số) $\Rightarrow$ tối đa chỉ đạt $1000 / 16 \approx \mathbf{60\text{ token/s}}$ (tức **TPOT $\approx 16{,}7\text{ ms/token}$**).
   - **Phép màu của Batching & Lượng tử hóa INT4:**
     - Phục vụ 16 user cùng lúc (`batch = 16`): GPU chỉ cần đọc 16 GB trọng số **1 lần duy nhất** rồi nhân cho cả 16 user $\Rightarrow$ tổng thông lượng tăng gần tuyến tính lên ~900 token/s!
     - Lượng tử hóa trọng số xuống **INT4** (~4,5 GB): vừa giải phóng **11,5 GB VRAM** cho KV cache (chống OOM), vừa giảm lượng byte phải đọc mỗi bước nên tốc độ sinh token cho 1 user nhảy vọt gấp **~3 lần**!
- **Tổng thời gian chờ của người dùng:** $\mathrm{TTFT} + (n_{out} - 1)\cdot \mathrm{TPOT}$.

---

## 3. Sinh token và độ bất định: Nhiệt độ $\tau$, Top-p và "Con xúc xắc" Perplexity

Ở bước cuối cùng, LLM xuất ra một vector điểm thô gọi là **logit** $z$ cho toàn bộ $V$ từ trong từ vựng, rồi biến thành xác suất qua hàm Softmax có **nhiệt độ $\tau$**:

$$p_i = \frac{\exp(z_i / \tau)}{\sum_j \exp(z_j / \tau)}$$

![Nhiệt độ làm phân phối nhọn hơn hoặc phẳng hơn](../images/llm-temperature.svg)

### 3.1. Chỉnh nhiệt độ $\tau$, Top-k và Top-p sao cho Trợ lý kỹ thuật không "nói nhảm"?
- **Greedy ($\tau \to 0$):** Luôn chọn token có xác suất cao nhất. Dùng cho **trích xuất JSON, phân loại mã lỗi, sinh lệnh SQL/API** — nơi ta cần sự chính xác tuyệt đối, không cần "văn chương bay bổng".
- **Top-k vs Top-p (Nucleus Sampling):** Nhìn nửa trái hình dưới:
  - **Top-k ($k = 3$)** luôn cắt cứng ở 3 ứng viên. Khi mô hình đã chắc chắn tới 90% chỉ có 2 mã lỗi hợp lý (`ERR_01` 62%, `ERR_02` 28%), Top-k vẫn lôi thêm `WARN_9` (5%) vào làm tăng nguy cơ nói sai.
  - **Top-p ($p = 0{,}90$)** thông minh hơn: chỉ giữ **tập nhỏ nhất có tổng xác suất $\ge 90\%$**. Khi mô hình chắc chắn, tập này tự co lại còn 1–2 token; khi viết văn bản mở, nó tự nới rộng ra 15–20 token!
- **Phạt lặp (Repetition Penalty):** Trừ nhẹ điểm logit của các token vừa xuất hiện gần đây để chặn tình trạng LLM kẹt vòng lặp vô hạn (*"kiểm tra dây cáp, kiểm tra dây cáp, kiểm tra..."*).

![Lấy mẫu Top-k, Top-p (Nucleus) và trực giác Perplexity](images/llm-real-sampling-ppl.svg)

### 3.2. Perplexity (PPL) và nghịch lý "$\tau = 0$ vẫn không tất định 100%"
- **Perplexity:** $\mathrm{PPL} = \exp\left(-\frac{1}{T}\sum_t \log p(x_t \mid x_{<t})\right) = e^{\mathrm{NLL}}$.
  - **Trực giác dễ nhớ (nửa phải hình trên):** Perplexity giống như số mặt của **con xúc xắc đều** mà mô hình đang tung để đoán từ tiếp theo!
  - $\mathrm{NLL} = 2{,}0\text{ nat} \Rightarrow \mathrm{PPL} = e^{2{,}0} \approx \mathbf{7{,}4}$: trung bình ở mỗi vị trí, mô hình phân vân như giữa ~7 lựa chọn ngang nhau.
  - **Cảnh báo:** Không bao giờ so sánh PPL giữa hai mô hình dùng **tokenizer khác nhau** (tokenizer chia nhỏ nhiều mảnh dễ đoán hơn sẽ có PPL thấp giả tạo!).
- **Vì sao đặt $\tau = 0$ mà hai lần gọi API vẫn ra hơi khác nhau?** Trong phần cứng GPU song song, phép cộng số dấu phẩy động không có tính kết hợp tuyệt đối: $(a + b) + c \neq a + (b + c)$. Khi kích thước batch thay đổi trên server, thứ tự cộng thay đổi nhẹ ở chữ số thập phân cuối, đủ làm lật thứ hạng khi hai token có logit gần bằng nhau! Vì vậy trong sản phẩm thật, hãy kiểm thử bằng **tiêu chí ngữ nghĩa / schema**, không kiểm thử bằng so khớp chuỗi từng ký tự (`==`).

---

## 4. Embedding và tìm kiếm vector: Biến 1 triệu đoạn tài liệu thành bản đồ ý nghĩa

Làm sao Trợ lý AI hiểu rằng câu hỏi tiếng Việt *"Quá nhiệt motor"* và đoạn tài liệu tiếng Anh *"Motor thermal fault"* nói về **cùng một sự cố**, dù không trùng một chữ cái nào? Câu trả lời là **Embedding**: mã hóa mỗi đoạn văn thành một vector (ví dụ $d = 1024$ chiều) sao cho các câu cùng nghĩa nằm sát nhau trên mặt cầu đơn vị.

![Không gian vector Cosine và Chỉ mục đồ thị đa tầng HNSW](images/llm-real-vector-index.svg)

### 4.1. Cosine, Tích vô hướng và L2 — Ba anh em cùng một nhà
- **Cosine:** $\cos\theta = \dfrac{a^T b}{\lVert a\rVert \lVert b\rVert}$ chỉ đo **góc lệch hướng**, bỏ qua độ dài vector.
- Khi mọi embedding đã được **chuẩn hóa về độ dài 1** ($\lVert a\rVert = \lVert b\rVert = 1$), thì:
  - Tích vô hướng $a^T b = \cos\theta$ (tính cực nhanh!).
  - Khoảng cách Euclid bình phương $\lVert a - b\rVert^2 = 2 - 2\cos\theta$ $\Rightarrow$ **cho ra chính xác cùng một thứ hạng top-k**!

### 4.2. Chọn chỉ mục vector (Flat, HNSW, IVF+PQ) & Bài toán RAM
- **Tính nhanh RAM:** 1 triệu đoạn văn, $d = 1024$, `float32` (4 byte) $\Rightarrow$ $10^6 \times 1024 \times 4 \approx \mathbf{4{,}1\text{ GB}}$ riêng cho vector thô (chưa tính đồ thị chỉ mục). Lượng tử hóa xuống `int8` (1 byte) cắt ngay **4 lần RAM** xuống còn **~1 GB** mà gần như không rớt độ chính xác!
- **Chọn chỉ mục theo quy mô:**
  - **Flat (vét cạn $O(Nd)$):** So sánh câu hỏi với từng vector một. Chính xác 100%, dùng rất tốt dưới ~$10^5$ vector hoặc dùng làm chuẩn (ground truth) để đo recall.
  - **HNSW (nửa phải hình trên):** Xếp các vector thành đồ thị nhiều tầng giống **hệ thống đường cao tốc $\to$ đường tỉnh $\to$ ngõ nhỏ**. Tìm kiếm nhảy vài bước ở tầng trên rồi hạ dần xuống tầng 0 trong gần **$O(\log N)$** — mặc định số 1 trong thực tế, chỉ tốn thêm RAM lưu cạnh đồ thị.
  - **IVF (+ PQ):** Gom cụm vector trước, khi tìm chỉ quét vài cụm gần nhất; kết hợp Product Quantization (PQ) để nén mạnh khi có hàng chục/trăm triệu vector mà RAM hạn chế.

### 4.3. Nghệ thuật chia đoạn (Chunking)
- Đoạn **quá ngắn** (50 token): cắt đứt ngữ cảnh (ví dụ giữ lại câu *"Thay cầu chì 15A"* nhưng mất tiêu đề *"Cho bo mạch nguồn AGV v2"*).
- Đoạn **quá dài** (2000 token): trộn 5 chủ đề vào chung 1 vector khiến embedding bị "nhòa", đồng thời tốn nhiều token nạp vào LLM.
- **Công thức khởi đầu an toàn:** Cắt theo **cấu trúc tài liệu trước** (tiêu đề, mục, bảng, đoạn văn), giữ kích thước khoảng **300–600 token**, chồng lấn (**overlap**) **10–20%** để không mất câu nằm ở ranh giới.

---

## 5. Truy hồi lai (Hybrid Retrieval), RRF và Xếp hạng lại (Rerank)

Đây là bí quyết phân biệt một hệ thống RAG đồ chơi với một hệ thống RAG chạy thật trong nhà máy.

![Luồng RAG: truy hồi lai, gộp, xếp hạng lại, sinh câu trả lời](../images/llm-rag.svg)

### 5.1. Tại sao chỉ tìm kiếm Vector là CHƯA ĐỦ? Vai trò sống còn của BM25
Giả sử kỹ sư gõ: *"Khắc phục mã lỗi `CAN_ERR_0x18` trên AGV"*.
- **Vector search** hiểu tốt ngữ nghĩa *"khắc phục lỗi giao tiếp trên xe tự hành"*, nhưng lại **rất yếu với mã lỗi hiếm** `CAN_ERR_0x18` (nó có thể trả về mã `CAN_ERR_0x12` vì hai vector gần nhau!).
- **BM25 (Best Matching 25)** là "thợ săn từ khóa" kinh điển:
  $$\mathrm{BM25}(q, D) = \sum_{t \in q}\mathrm{IDF}(t)\,\frac{f(t, D)(k_1 + 1)}{f(t, D) + k_1\left(1 - b + b\,\dfrac{|D|}{\mathrm{avgdl}}\right)}$$
  - **$\mathrm{IDF}(t)$ (độ hiếm):** Từ `"trên"` xuất hiện ở mọi tài liệu nên $\mathrm{IDF} \approx 0$; còn mã `"CAN_ERR_0x18"` chỉ xuất hiện ở 3 tài liệu trong kho 1 triệu đoạn nên $\mathrm{IDF}$ cực lớn!
  - **$k_1 \in [1{,}2;\ 2]$ (bão hòa tần suất):** Một tài liệu lặp mã `CAN_ERR_0x18` 50 lần không hề tốt gấp 50 lần tài liệu nhắc 3 lần — $k_1$ bẻ cong đường điểm cho bão hòa sớm.
  - **$b = 0{,}75$ (phạt tài liệu dài):** Tài liệu dài gấp đôi trung bình ($\lvert D\rvert / \mathrm{avgdl} = 2$) tự nhiên dễ chứa nhiều từ hơn, nên $b$ phạt nhẹ để công bằng với đoạn ngắn súc tích.

![Truy hồi lai BM25 + Vector, gộp thứ hạng RRF và Cross-Encoder Rerank](images/llm-real-hybrid-rrf.svg)

### 5.2. Gộp danh sách bằng RRF (Reciprocal Rank Fusion) — Không cần chuẩn hóa điểm!
Điểm BM25 có thể là `18,4` trong khi điểm Cosine là `0,83` — bạn không thể cộng trực tiếp hai con số khác thang đo này. **RRF** giải quyết cực kỳ thanh lịch bằng cách **chỉ nhìn vào thứ hạng (`rank`)**:

$$\mathrm{RRF}(d) = \sum_{r}\frac{1}{k + \mathrm{rank}_r(d)}, \qquad k = 60$$

Nhìn ví dụ thực tế ở hình trên:
- **Tài liệu A** đứng **#1** ở BM25 nhưng rớt tận **#10** ở Vector $\Rightarrow \frac{1}{61} + \frac{1}{70} \approx \mathbf{0{,}0307}$.
- **Tài liệu B** đứng **#3** ở cả BM25 lẫn Vector $\Rightarrow \frac{1}{63} + \frac{1}{63} \approx \mathbf{0{,}0317}$.
- **Kết quả:** **Tài liệu B thắng!** RRF tự động thưởng cao cho tài liệu được **cả hai bộ truy hồi cùng đồng thuận** (vừa đúng mã lỗi, vừa đúng ngữ nghĩa sửa chữa).

### 5.3. Bi-encoder (Nhanh) kết hợp Cross-encoder Rerank (Chính xác)
- **Bi-encoder (Embedding):** Mã hóa 1 triệu tài liệu **trước một lần** lưu vào DB. Khi có câu hỏi, chỉ mã hóa câu hỏi trong 5 ms rồi tìm gần nhất — cực rẻ nhưng không cho từng từ trong câu hỏi "nhìn chéo" vào từng từ trong tài liệu.
- **Cross-encoder (Reranker):** Nối thẳng `[Câu hỏi] + [Tài liệu]` rồi chạy Attention toàn phần giữa chúng! Chính xác hơn vượt trội, nhưng quá chậm để quét 1 triệu đoạn $\Rightarrow$ chiến lược chuẩn là dùng **Hybrid + RRF lọc ra Top 20–100**, rồi cho **Cross-encoder chốt Top 5** gửi vào LLM!

---

## 6. Đánh giá RAG: Đừng sửa mù — Hãy đo riêng 2 tầng và kiểm tra cỡ mẫu!

Rất nhiều đội kỹ thuật thấy Trợ lý AI trả lời sai liền vội vã đổi prompt hoặc nâng cấp lên LLM đắt tiền hơn, trong khi thực tế **bộ tìm kiếm (Retriever) còn chưa hề lấy ra đúng đoạn tài liệu chứa đáp án**!

![Ma trận chẩn đoán RAG 2 tầng và Khoảng tin cậy 95% theo cỡ mẫu](images/llm-real-rag-eval.svg)

### 6.1. Đo riêng Tầng Truy hồi và Tầng Sinh câu trả lời
- **Tầng 1 — Truy hồi (Retriever) có tìm đúng bằng chứng không?**
  - **Recall@k:** Trong tất cả tài liệu đúng, ta đã vớt được bao nhiêu phần trăm vào Top $k$? *(Chỉ số quan trọng nhất cho RAG — nếu Recall@5 thấp, LLM giỏi cỡ nào cũng bó tay!)*
  - **Precision@k:** Trong Top $k$ lấy về, tỉ lệ tài liệu thật sự liên quan là bao nhiêu? *(Quá thấp sẽ bơm toàn rác làm nhiễu LLM và tốn tiền token).*
  - **MRR (Mean Reciprocal Rank):** Trung bình $1/\mathrm{rank}$ của kết quả đúng đầu tiên (đứng #1 được 1,0; đứng #2 được 0,5; đứng #5 chỉ còn 0,2).
  - **nDCG@k:** Chấm điểm khi tài liệu có nhiều mức độ liên quan (0 = sai, 1 = liên quan nhẹ, 2 = trúng phóc), ưu tiên tài liệu tốt nằm ở top đầu nhờ chia $\log_2(i + 1)$.
- **Tầng 2 — Sinh câu trả lời (Generator):**
  - **Faithfulness (Tính trung thực):** Tỉ lệ các khẳng định trong câu trả lời thực sự có cơ sở từ ngữ cảnh đã truy hồi (phát hiện **ảo giác / hallucination**).
  - **Answer Relevance:** Câu trả lời có trả lời thẳng vào câu hỏi của kỹ sư không (hay nói đúng sự thật nhưng lạc đề)?

Nhìn ma trận 4 ô ở nửa trái hình trên: đo tách biệt giúp bạn **bắt bệnh trúng đích ngay lập tức** — lỗi do Chunking/Hybrid hay lỗi do Prompt/LLM!

### 6.2. Cỡ mẫu thống kê & Giám khảo LLM (LLM-as-a-Judge)
$$\text{Khoảng tin cậy 95\%} = \pm 1{,}96\sqrt{\frac{p(1 - p)}{n}}$$
Nhìn đồ thị nửa phải hình trên:
- Nếu bộ kiểm thử chỉ có **$n = 30$ câu**, biên độ sai số lên tới **$\pm 18\%$** — hoàn toàn là nhiễu!
- Với **$n = 100$ câu** ở độ chính xác 80%, sai số vẫn là **$\pm 7{,}8$ điểm phần trăm**. Nếu cấu hình mới tăng từ 80% lên 83% (+3 điểm), bạn **chưa có bất kỳ cơ sở thống kê nào** để kết luận nó tốt hơn!
- Để đạt sai số $\pm 5\%$ ở trường hợp xấu nhất ($p = 0{,}5$), cần khoảng **$n \approx 385$ câu**. *(Mẹo thực chiến: luôn so sánh hai cấu hình theo **cặp trên cùng một bộ câu hỏi** — kiểm định ghép cặp giúp giảm mạnh số mẫu cần thiết!)*
- **Khi dùng LLM làm giám khảo chấm điểm tự động:**
  1. **Hiệu chuẩn với người thật:** Chấm tay ~50–100 mẫu để xem giám khảo LLM có đồng thuận với kỹ sư hay không trước khi tin nó.
  2. **Đổi thứ tự khi so sánh cặp (A vs B và B vs A):** LLM có thiên vị rất mạnh với đáp án đứng đầu (position bias).
  3. **Rubric rõ ràng (thang 1–3 hoặc đúng/sai theo tiêu chí)** thay vì hỏi mơ hồ *"Câu nào tốt hơn?"*.

---

## 7. Những cái bẫy thực chiến khi triển khai LLM & RAG

| Lỗi hay gặp | Chuyện gì xảy ra trên thực tế? | Cách sửa đúng |
|---|---|---|
| **Ước token bằng số ký tự / 4** | Hóa đơn API tiếng Việt và log JSON vọt gấp đôi dự toán; prompt bị cắt cụt bất ngờ! | Luôn đếm bằng đúng tokenizer của mô hình (ví dụ `tiktoken`, HuggingFace tokenizer) trước khi chạy. |
| **Quên tính KV cache khi chọn GPU** | Tính 8B FP16 = 16 GB tưởng vừa khít card 24 GB, nhưng 10 người dùng chat tài liệu dài 8K cùng lúc là **crash OOM ngay**! | Tính luôn $2 L n_{kv} d_{\text{head}} T B \cdot \text{byte}$; dùng lượng tử hóa INT4/FP8 hoặc PagedAttention (vLLM). |
| **Chỉ dùng tìm kiếm Vector cho kho kỹ thuật** | Hỏi mã lỗi `CAN_ERR_0x18` hay mã linh kiện `STM32F407` thì tìm ra toàn mã gần giống nhưng sai hoàn toàn! | Luôn dùng **Truy hồi lai (BM25 + Vector)** gộp bằng **RRF**, kèm Cross-encoder Rerank cho Top 20–50. |
| **Trộn embedding của 2 mô hình / 2 phiên bản** | Đổi sang mô hình embedding mới chỉ cho tài liệu mới thêm, giữ nguyên vector cũ $\Rightarrow$ hai không gian vector hoàn toàn lệch pha, tìm kiếm hỏng toàn tập! | Đổi mô hình embedding là bắt buộc **nhúng lại (re-index) 100%** kho tài liệu. |
| **Chỉ đánh giá end-to-end mà không đo truy hồi** | Loay hoay sửa prompt cả tuần nhưng hệ thống vẫn sai vì Retriever không lấy được đoạn chứa đáp án. | Tách riêng bộ chỉ số **Recall@k / MRR** (truy hồi) và **Faithfulness** (sinh câu trả lời). |
| **Kết luận cải tiến từ 20–30 câu test** | Chạy lại lần sau điểm lại tụt vì chênh lệch 3–5% nằm gọn trong nhiễu thống kê! | Tính khoảng tin cậy 95%, xây bộ test đủ lớn và so sánh theo cặp trên cùng tập câu hỏi. |

---

## Tóm lại một câu cho mỗi chương

1. **Token:** BPE cắt văn bản thành mảnh số nguyên — tiếng Việt và mã lỗi tốn nhiều token hơn tiếng Anh nhiều lần, nên luôn đo bằng đúng tokenizer để tính chi phí và ngữ cảnh.
2. **Kích thước & tính toán:** Prefill (TTFT) bị giới hạn bởi sức tính GPU, còn Decode (TPOT) bị nghẽn bởi băng thông đọc trọng số + KV cache — lượng tử hóa và batching là chìa khóa tăng tốc và chống tràn VRAM.
3. **Sinh token & độ bất định:** Nhiệt độ $\tau$ và Top-p điều chỉnh độ tập trung xác suất (dùng $\tau \to 0$ cho đầu ra cấu trúc), còn Perplexity đo "số mặt xúc xắc" mà mô hình đang phân vân.
4. **Embedding & chỉ mục vector:** Với vector đơn vị thì Cosine, tích vô hướng và L2 cho cùng thứ hạng; dùng HNSW ($O(\log N)$) và chunking theo cấu trúc kèm overlap 10–20% để cân bằng tốc độ và ngữ cảnh.
5. **Truy hồi lai & xếp hạng lại:** Kết hợp BM25 (bắt trúng mã lỗi/từ khóa) với Vector (hiểu ngữ nghĩa), gộp bằng RRF để thưởng sự đồng thuận rồi chốt Top 5 bằng Cross-encoder.
6. **Đánh giá RAG:** Đo tách biệt tầng truy hồi (Recall@k, MRR, nDCG) và tầng sinh (Faithfulness, Relevance), đồng thời kiểm tra cỡ mẫu thống kê trước khi tuyên bố một cấu hình mới tốt hơn.
