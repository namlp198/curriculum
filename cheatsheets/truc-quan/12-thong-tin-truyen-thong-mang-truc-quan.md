# 12. Lý thuyết thông tin, truyền thông và tính toán mạng — Hiểu sâu qua thế giới thực (Telemetry Wi-Fi/Drone, Robot AGV & Mạng nhà máy)

> **Tài liệu đồng hành cùng:** [12-thong-tin-truyen-thong-mang.md](../12-thong-tin-truyen-thong-mang.md) (bản tóm tắt công thức để tra cứu nhanh).
>
> **Cách đọc hiệu quả:** Hãy tưởng tượng bạn đang vận hành **một nhà máy thông minh có 100 robot tự hành (AGV) và drone kiểm kho**. Các robot gửi bản tin telemetry qua **Wi-Fi 2,4 GHz / 5 GHz**, truyền hình ảnh LiDAR/camera về máy chủ qua **mạng nội bộ Ethernet/quang**, và đồng bộ dữ liệu lên **đám mây ở xa 1000 km**. Mọi công thức từ Entropy, Decibel, vùng Fresnel cho tới hàng đợi M/M/1, VLSM và mã Hamming đều đang quyết định trực tiếp xem robot có bị "rớt sóng", "đơ điều khiển" hay "nghẽn cổ chai" ngoài hiện trường hay không.

---

## 1. Lý thuyết thông tin: Một bit thực sự "nặng" bao nhiêu và tốc độ giới hạn của vũ trụ?

Nhiều người nghĩ dữ liệu chỉ là các chuỗi 0 và 1. Claude Shannon nhìn sâu hơn: **thông tin là mức độ bất ngờ**. Điều gì càng hiếm xảy ra, khi nó xảy ra thì bản tin càng mang nhiều thông tin!

![Entropy nhị phân và giới hạn Shannon](../images/co-entropy.svg)

### 1.1. Lượng tin $I(x) = -\log_2 p(x)$ và Entropy $H(X)$ — "Bất ngờ trung bình"
- **Lượng tin $I(x) = -\log_2 p(x)$ bit:**
  - Nếu robot AGV cứ mỗi giây báo `"OK"` với xác suất $p = 0{,}70$, bạn chẳng bất ngờ chút nào → lượng tin chỉ là $-\log_2(0{,}70) \approx \mathbf{0{,}51\text{ bit}}$.
  - Nhưng nếu nó báo `"CRIT — Cháy pin!"` với xác suất $p = 0{,}02$, đó là tin chấn động → lượng tin vọt lên $-\log_2(0{,}02) \approx \mathbf{5{,}64\text{ bit}}$.
- **Entropy $H(X) = -\sum_x p(x)\log_2 p(x)$:** Là **số bit tối thiểu trung bình** để truyền một bản tin nếu bạn nén hoàn hảo không mất mát.
  - Nếu 4 trạng thái xảy ra đều nhau ($p = 0{,}25$ mỗi loại), bạn không đoán trước được gì → entropy đạt cực đại $\log_2 4 = \mathbf{2\text{ bit}}$.
  - Nếu trạng thái lệch hẳn về `"OK"` (70%), entropy chỉ còn **1,24 bit** — nghĩa là dữ liệu có rất nhiều phần dư thừa có thể nén bỏ!

![Mã hóa Huffman cho Telemetry Robot và Dung lượng kênh Shannon-Hartley](images/it-real-entropy-huffman.svg)

### 1.2. Mã hóa nguồn & Huffman — Nén bản tin telemetry không mất 1 bit nào
Nhìn nửa trái hình trên:
- Nếu dùng mã cố định 2 bit cho 4 trạng thái (`00`, `01`, `10`, `11`), mỗi bản tin luôn tốn **2,00 bit**.
- **Mã Huffman** gán mã ngắn cho trạng thái hay gặp và mã dài cho trạng thái hiếm: `OK` (70%) $\to$ `0` (1 bit), `WARN` (20%) $\to$ `10` (2 bit), `ERR` (8%) $\to$ `110` (3 bit), `CRIT` (2%) $\to$ `111` (3 bit).
- Độ dài trung bình rút xuống:
  $$0{,}70 \times 1 + 0{,}20 \times 2 + 0{,}08 \times 3 + 0{,}02 \times 3 = \mathbf{1{,}40\text{ bit/tin}}$$
- Đúng như định lý Shannon: độ dài mã không mất mát luôn $\ge H(X) = 1{,}24\text{ bit}$, và Huffman đạt rất sát trong khoảng $[H(X),\ H(X)+1)$. Tiết kiệm ngay **30% băng thông vô tuyến** mà không mất mẩu thông tin nào!

### 1.3. Cross-entropy, Phân kỳ KL và Thông tin tương hỗ — Cầu nối sang AI & Cảm biến
- **Cross-entropy $H(p, q) = H(p) + D_{KL}(p \Vert q)$:** Giả sử phân bố thật của robot là $p$ (entropy $1{,}24\text{ bit}$), nhưng bạn lại thiết kế bộ mã hóa theo dự đoán sai $q$ (ví dụ tưởng 4 lỗi đều nhau). Lúc đó bạn phải trả **thuế lãng phí** đúng bằng **phân kỳ KL** $D_{KL}(p \Vert q) \ge 0$ bit cho mỗi bản tin!
  - Trong **AI / Deep Learning**, huấn luyện mô hình phân loại ảnh hay LLM thực chất là chỉnh trọng số sao cho dự đoán $q$ khớp sự thật $p$ để bóp $D_{KL}(p \Vert q) \to 0$.
  - **Không đối xứng ($D_{KL}(p \Vert q) \neq D_{KL}(q \Vert p)$):** Nếu thực tế có sự kiện hiếm (`CRIT` $p = 0{,}02$) mà mô hình dự đoán $q = 0$, $p \log(p/q) = +\infty$ (phạt nặng vô cùng!). Ngược lại thì không.
- **Thông tin tương hỗ $I(X; Y) = H(X) - H(X \mid Y)$:** Đo xem khi biết tín hiệu thu $Y$ (hoặc ảnh camera), sự mơ hồ về trạng thái thật $X$ giảm đi bao nhiêu bit. Nếu $X$ và $Y$ độc lập, $I(X; Y) = 0$ (cảm biến vô dụng).

### 1.4. Dung lượng kênh Shannon–Hartley: Trần tốc độ bất khả xâm phạm
$$C = B\log_2(1 + \mathrm{SNR})$$
Nhìn nửa phải hình trên cho một luồng Wi-Fi Drone bề rộng kênh $B = 20\text{ MHz}$:
- Khi $\mathrm{SNR} = 25\text{ dB}$ (nhớ đổi sang tỉ số tuyến tính: $10^{25/10} \approx \mathbf{316\text{ lần}}$):
  $$C = 20 \times \log_2(1 + 316) \approx \mathbf{166\text{ Mbit/s}}$$
- **Bài học vật lý cực quan trọng:** Tốc độ tăng **tuyến tính** theo băng thông $B$, nhưng chỉ tăng **logarit** theo công suất phát ($\mathrm{SNR}$). Để tăng thêm ~66 Mbps trên kênh 20 MHz, bạn phải tăng công suất phát lên **gấp 10 lần (+10 dB)** — đốt sạch pin drone! Thay vào đó, mở rộng kênh từ 20 MHz lên 40 MHz hoặc dùng nhiều anten (MIMO) hiệu quả hơn rất nhiều.

---

## 2. Decibel (dB & dBm): Thước đo nén 12 bậc độ lớn vào vài phép cộng trừ

Trong vô tuyến, công suất tín hiệu trải rộng kinh khủng: bộ phát drone phóng ra **1 Watt**, nhưng khi sóng bay tới anten thu cách 500 m, tín hiệu chỉ còn **0,0000000002 Watt** (0,2 nanoWatt — nhỏ hơn **5 tỉ lần**!). Nhân chia các số có 10 chữ số 0 vừa chậm vừa dễ sai → kỹ sư dùng thang logarit **Decibel**.

![Thang đo Decibel (dBm) và quy tắc cộng dB trong vô tuyến](images/it-real-decibel-scale.svg)

### 2.1. Ba công thức nền tảng & Mẹo nhẩm thần tốc
- **Tỉ số công suất (dB):** $10\log_{10}(P_2/P_1)$ — biến phép **nhân/chia** thành **cộng/trừ**.
- **Tỉ số điện áp / biên độ (dB):** $20\log_{10}(V_2/V_1)$ (vì công suất $P = V^2 / R$, số mũ 2 nhảy ra ngoài log thành hệ số 20!).
- **Công suất tuyệt đối (dBm):** $P_{dBm} = 10\log_{10}(P_{mW})$, lấy mốc **1 mW = 0 dBm**.

Chỉ cần thuộc lòng đúng **2 mốc vàng** là tính nhẩm được gần hết kỹ thuật RF:
- **+3 dB = nhân đôi ($\times 2$)**; **−3 dB = giảm một nửa ($\div 2$)**.
- **+10 dB = nhân 10 ($\times 10$)**; **−10 dB = chia 10 ($\div 10$)**.
- Từ đó tự suy ra: $+6\text{ dB} = +3 + 3 \Rightarrow \times 4$; $+20\text{ dB} = +10 + 10 \Rightarrow \times 100$; $+1\text{ dB} \approx \times 1{,}26$.

### 2.2. Cái bẫy kinh điển: Cộng dB với dBm thì được, cộng dBm với dBm thì KHÔNG!
Nhìn nửa phải hình trên:
- **ĐÚNG (`dBm + dB = dBm`):** Bộ phát Wi-Fi công suất **20 dBm** (100 mW) gắn vào anten tăng ích **+3 dBi** (tập trung sóng gấp đôi về hướng robot) $\Rightarrow$ công suất bức xạ tương đương là $20 + 3 = \mathbf{23\text{ dBm}}$ (200 mW).
- **SAI (`20 dBm + 20 dBm = 40 dBm`):** Nếu bạn đặt 2 bộ phát 20 dBm (mỗi bộ 100 mW) cạnh nhau, tổng công suất là $100\text{ mW} + 100\text{ mW} = 200\text{ mW} = \mathbf{23\text{ dBm}}$ (chỉ tăng thêm 3 dB!), **không bao giờ** là 40 dBm (10 Watt — đủ làm nóng lò vi sóng mini!).

---

## 3. Quỹ công suất vô tuyến (Link Budget): Liệu Drone có mất sóng ở cuối nhà kho?

Quỹ công suất (Link Budget) giống hệt **bảng thu chi tài chính** cho từng mili-watt năng lượng từ khi rời chip phát cho tới khi chạm mạch thu:

$$P_{rx} = P_{tx} + G_{tx} + G_{rx} - L_{\text{cáp}} - \mathrm{FSPL} - L_{\text{khác}}$$

![Quỹ công suất của một liên kết Wi-Fi 50 m](../images/co-linkbudget.svg)

### 3.1. Suy hao không gian tự do (FSPL) & Bước sóng $\lambda = c/f$
$$\mathrm{FSPL}_{dB} = 20\log_{10}(d_{km}) + 20\log_{10}(f_{MHz}) + 32{,}44$$
- **Tại sao đi xa gấp đôi lại mất đúng 6 dB?** Năng lượng sóng tỏa ra trên mặt cầu diện tích $4\pi d^2$. Khoảng cách $d$ tăng gấp 2 $\Rightarrow$ mật độ năng lượng giảm $2^2 = 4$ lần $\Rightarrow$ $-6\text{ dB}$!
- **Tại sao Wi-Fi 5 GHz ($\lambda \approx 5{,}5\text{ cm}$) xuyên tường kém hơn 2,4 GHz ($\lambda \approx 12{,}5\text{ cm}$)?** Công thức FSPL có hạng tử $20\log_{10}(f)$: tần số gấp đôi thì bản thân diện tích thu hiệu dụng của anten chuẩn giảm 4 lần (mất thêm ~6 dB ngay cả ngoài trời trống!), chưa kể sóng bước sóng ngắn dễ bị tường bê tông hấp thụ hơn.

### 3.2. Vùng Fresnel & Bẫy "nhìn thấy nhau mà vẫn mất sóng"
Nhiều kỹ sư lắp anten trạm điều khiển và drone/AGV nhìn thấy nhau bằng mắt thường (Line-of-Sight) nhưng tín hiệu vẫn chập chờn. Thủ phạm là **vùng Fresnel thứ nhất** — hình quả bóng bầu dục bao quanh tia thẳng nối hai anten:

$$r_1 = 8{,}66\sqrt{\frac{d_{km}}{f_{GHz}}}\text{ (m)}$$

![Vùng Fresnel và Quỹ công suất vô tuyến giữa Trạm điều khiển và Drone](images/it-real-rf-fresnel.svg)

- **Ví dụ thực tế:** Trạm điều khiển và drone cách nhau $d = 0{,}5\text{ km}$ ở tần số $f = 2{,}4\text{ GHz}$ $\Rightarrow$ bán kính vùng Fresnel tại điểm giữa là $r_1 = 8{,}66\sqrt{0{,}5/2{,}4} \approx \mathbf{3{,}95\text{ m}}$.
- **Quy tắc sống còn:** Phải giữ **thông thoáng tối thiểu 60%** bán kính vùng Fresnel (tức khoảng $2{,}37\text{ m}$ xung quanh tia thẳng). Nếu một kệ hàng kim loại hay cần cẩu nhà máy nhô vào vùng 60% này, sóng phản xạ lệch pha sẽ triệt tiêu sóng chính gây suy hao nhiễu xạ cực mạnh!

### 3.3. Nền nhiễu nhiệt & SNR thực tế
$$\text{Nền nhiễu} = -174 + 10\log_{10}(B_{Hz}) + \mathrm{NF}\text{ (dBm)}$$
- $-174\text{ dBm/Hz}$ là nhiễu nhiệt tự nhiên của các electron chuyển động ở nhiệt độ phòng (~290 K). Không bộ thu nào trên Trái Đất thấp hơn mức này nếu không làm lạnh sâu.
- **Ví dụ số:** Wi-Fi kênh rộng $B = 20\text{ MHz}$ ($10\log_{10}(20\times 10^6) = 73\text{ dB}$), chip thu có hệ số nhiễu nội $\mathrm{NF} = 7\text{ dB}$:
  $$\text{Nền nhiễu} = -174 + 73 + 7 = \mathbf{-94\text{ dBm}}$$
- Nếu tăng đôi bề rộng kênh từ 20 MHz lên 40 MHz, bạn "hứng" thêm gấp đôi nhiễu nhiệt $\Rightarrow$ nền nhiễu tăng thêm **+3 dB** (lên −91 dBm), làm thu hẹp tầm phủ sóng!
- Nếu thu được $P_{rx} = -67\text{ dBm}$, ta có $\mathrm{SNR} = -67 - (-94) = \mathbf{27\text{ dB}}$ — thừa sức chạy điều chế tốc độ cao ổn định cho robot!

---

## 4. Độ trễ, thông lượng và hàng đợi: Vì sao mạng chạy 90% tải lại "đơ"?

Khi kỹ sư phàn nàn "mạng chậm quá", ta phải tách rõ 3 thành phần trễ và phân biệt giữa **độ trễ (latency)** với **thông lượng (throughput)**.

![Trễ tăng vọt khi tải gần 100%](../images/co-queue.svg)

### 4.1. Ba thành phần độ trễ của một gói tin 1500 byte
1. **Trễ nối tiếp hóa (Serialization):** Thời gian đẩy từng bit của gói tin lên dây. Một khung 1500 byte (= 12 000 bit) trên cổng Fast Ethernet 100 Mbit/s mất $12\,000 / 10^8 = \mathbf{120\ \mu\text{s}}$ (trên 1 Gbps chỉ còn $12\ \mu\text{s}$).
2. **Trễ lan truyền (Propagation):** Thời gian sóng điện từ / ánh sáng chạy dọc dây (tốc độ $\approx 2 \times 10^8\text{ m/s}$ trong sợi quang/đồng, bằng $2/3$ tốc độ ánh sáng chân không). Từ Hà Nội tới TP.HCM (~1000 km) mất tối thiểu **5 ms một chiều** (10 ms khứ hồi RTT) — dù bạn nâng cấp cáp lên 100 Gbps cũng không bao giờ giảm được 5 ms vật lý này!
3. **Trễ hàng đợi (Queueing):** Kẻ giết chết độ trễ thực tế!

![Thành phần độ trễ mạng và Ống nước BDP trong TCP](images/it-real-latency-bdp.svg)

### 4.2. Định luật Little & Hàng đợi M/M/1 vs M/D/1 — Bài học xương máu về tải 90%
- **Định luật Little ($L = \lambda W$):** Đúng cho **mọi** hệ thống ổn định! Nếu mỗi giây có $\lambda = 500$ gói tin đến router và mỗi gói nằm chờ trung bình $W = 0{,}02\text{ s}$ (20 ms), thì lúc nào trong bộ đệm router cũng đang có trung bình $L = 500 \times 0{,}02 = \mathbf{10\text{ gói}}$.
- **Hàng đợi M/M/1** (gói đến ngẫu nhiên Poisson, kích thước gói ngẫu nhiên mũ, độ sử dụng tải $\rho = \lambda/\mu$):
  $$W = \frac{1}{\mu - \lambda} = \frac{1/\mu}{1 - \rho}, \qquad L = \frac{\rho}{1 - \rho}$$
  - Ở tải $\rho = 50\%$: $1/(1 - 0{,}5) = \mathbf{2\times}$ thời gian phục vụ (rất mượt).
  - Ở tải $\rho = 90\%$: $1/(1 - 0{,}9) = \mathbf{10\times}$ thời gian phục vụ! Chỉ cần một cơn đột biến nhẹ đẩy tải lên 98% là độ trễ vọt gấp **50 lần** và tràn bộ đệm rớt gói hàng loạt. Đó là lý do các kỹ sư mạng nhà máy luôn giữ tải trung bình **dưới 50–70%**.
- **Hàng đợi M/D/1** (kích thước gói cố định — như khung telemetry cố định của robot): Phần trễ chờ trong hàng đợi chỉ bằng **một nửa** M/M/1 ($\frac{\rho}{2(1-\rho)}$)! Giảm sự biến thiên kích thước gói giúp giảm ngay một nửa độ trễ chờ!

### 4.3. BDP (Ống nước), Cửa sổ TCP, Công thức Mathis và Hiệu suất Ethernet
- **Tích băng thông–trễ ($\mathrm{BDP} = \text{tốc độ} \times \mathrm{RTT}$):** Hãy tưởng tượng đường truyền mạng là một **ống nước** dài bằng RTT và tiết diện rộng bằng băng thông.
  - Ví dụ: Đường truyền 100 Mbit/s, RTT = 50 ms $\Rightarrow$ $\mathrm{BDP} = 100\times 10^6 \times 0{,}05 / 8 = \mathbf{625\text{ kB}}$.
  - Để bơm đầy 100 Mbit/s, bên gửi phải giữ liên tục **625 kB dữ liệu đang bay trên đường dây** chưa cần nhận ACK. Nếu cửa sổ TCP (`cwnd` hoặc `rwnd`) chỉ đặt 64 kB, thông lượng bị kẹt cứng ở $64\text{ kB} / 0{,}05\text{ s} \approx \mathbf{10{,}2\text{ Mbit/s}}$ — phí mất 90% đường truyền!
- **TCP Reno giới hạn bởi mất gói (Công thức Mathis):**
  $$\text{Thông lượng} \approx \frac{\mathrm{MSS}}{\mathrm{RTT}}\sqrt{\frac{3}{2p}}$$
  - Với $\mathrm{MSS} = 1460\text{ byte}$, $\mathrm{RTT} = 50\text{ ms}$, chỉ cần tỉ lệ mất gói cực nhỏ $p = 0{,}01\%$ ($10^{-4}$, cứ 10 000 gói mới rớt 1 gói trên Wi-Fi/WAN), TCP Reno tự giảm tốc xuống chỉ còn **~28,6 Mbit/s** trên đường 100 Mbit/s!
- **Định luật Amdahl ($\text{Tăng tốc} = \frac{1}{(1-f) + f/N}$):** Nếu 20% thời gian xử lý gói tin là phần tuần tự không song song hóa được ($1 - f = 0{,}2$), thì dù bạn gắn CPU 1000 nhân ($N \to \infty$), tốc độ cũng **không bao giờ vượt quá $1 / 0{,}2 = 5\text{ lần}$**.
- **Hiệu suất Ethernet thực tế:** Mỗi gói dữ liệu ứng dụng 1460 byte (MSS) phải cõng thêm 20 byte TCP + 20 byte IP (= 1500 byte MTU) + 18 byte header/FCS Ethernet + 8 byte preamble + 12 byte khoảng cách khung (IFG) = **1538 byte trên dây** $\Rightarrow$ hiệu suất tối đa chỉ là $1460 / 1538 = \mathbf{94{,}9\%}$ (tức đường 100 Mbit/s chỉ tải được tối đa ~94,9 Mbit/s dữ liệu thật).

---

## 5. Địa chỉ IPv4 và IPv6: Quy hoạch "khu phố" cho 100 Robot, Camera & PLC

Một mạng nhà máy không thể thả chung 100 AGV, 50 camera AI và 20 bộ điều khiển PLC vào cùng một mạng phẳng — broadcast sẽ làm nhiễu loạn và lỗi một thiết bị có thể kéo sập toàn bộ. Ta phải chia mạng con (**Subnetting / VLSM**).

![Chia subnet bằng VLSM và phép AND với mask](../images/co-subnet.svg)

### 5.1. Chia VLSM thực chiến cho nhà máy từ dải `192.168.10.0/24`
Quy tắc vàng của **VLSM (Variable-Length Subnet Mask)**: luôn cấp phát từ **mạng con lớn nhất tới nhỏ nhất** để các khối lũy thừa của 2 xếp khít nhau, không chồng lấn và không để lại mảnh vụn vô dụng.

![Chia subnet VLSM cho mạng nhà máy Robot từ dải 192.168.10.0/24](images/it-real-vlsm-factory.svg)

- **100 AGV Robots** $\to$ cần `/25` (128 IP, 126 host dùng được): `.0 – .127`.
- **50 Camera AI** $\to$ cần `/26` (64 IP, 62 host): `.128 – .191`.
- **20 PLC điều khiển** $\to$ cần `/27` (32 IP, 30 host): `.192 – .223`.
- **5 Server quản lý** $\to$ cần `/29` (8 IP, 6 host): `.224 – .231`.
- **Liên kết điểm–điểm giữa 2 Router lõi** $\to$ dùng **`/31` (RFC 3021)** chỉ tốn đúng **2 IP** (`.232 – .233`), không lãng phí 2 IP mạng/broadcast như `/30`!
- Vẫn còn dư nguyên **22 IP (`.234 – .255`)** để mở rộng sau này!

### 5.2. Mẹo tính nhẩm nhanh Subnet không cần nhị phân
- **Số host dùng được** của prefix `/n` (với $n \le 30$): $2^{32-n} - 2$ (trừ 1 địa chỉ mạng đầu tiên và 1 địa chỉ broadcast cuối cùng).
- **Bước nhảy (block size):** $256 - \text{octet của mask}$. Ví dụ `/27` có mask `.224` $\Rightarrow$ bước nhảy là $256 - 224 = 32$. Các mạng sẽ bắt đầu ở `.0, .32, .64, .96, .128, .160, .192, .224`.
- **Kiểm tra 1 IP thuộc mạng nào:** Thực hiện phép `IP AND mask`. Ví dụ Robot có IP `192.168.10.205/27`: số 205 nằm giữa 192 và 223 $\Rightarrow$ địa chỉ mạng là `.192`, broadcast là `.223` (xem phần nhị phân ở đáy hình trên).
- **Dải địa chỉ riêng (RFC 1918)** không định tuyến ra Internet: `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`.
- **IPv6:** Quên chuyện thiếu IP đi! Mỗi mạng LAN chuẩn luôn là **`/64`** ($2^{64}$ địa chỉ — đủ cấp cho hàng tỉ tỉ cảm biến), một tổ chức nhận `/48` chứa tới **65 536 mạng `/64`**. Địa chỉ nội bộ tự cấu hình trên link là `fe80::/10` (Link-local), dải riêng nội bộ tương đương RFC 1918 là `fc00::/7` (ULA).

---

## 6. Mã hóa kênh và độ tin cậy: Tự sửa bit lỗi trên không & Tính sẵn sàng "5 số 9"

Trên sóng Wi-Fi nhà máy có máy hàn, động cơ biến tần gây nhiễu điện từ, các bit 0 và 1 luôn có nguy cơ bị lật. Làm sao gói lệnh phanh khẩn cấp của robot vẫn đến đúng 100%?

![Khoảng cách Hamming sửa lỗi bit và Độ sẵn sàng nối tiếp vs song song](images/it-real-reliability-hamming.svg)

### 6.1. Khoảng cách Hamming $d$ và Mã Hamming(7,4)
- **Ý tưởng hình học cực đẹp (nửa trái hình trên):** Thay vì dùng mọi chuỗi bit đều là lệnh hợp lệ, ta chỉ chọn một số **từ mã hợp lệ** nằm cách xa nhau ít nhất **$d$ lần lật bit** (khoảng cách Hamming).
  - Nếu $d = 3$ (như mã **Hamming(7,4)**: thêm 3 bit kiểm tra vào 4 bit dữ liệu): mỗi từ mã hợp lệ có một "quả cầu bảo vệ" bán kính 1 bit xung quanh không chạm vào nhau.
  - Khi nhiễu làm lật **1 bit**, từ thu được vẫn nằm trọn trong quả cầu của từ mã gốc $\Rightarrow$ bộ thu **tự động sửa đúng 100%** mà không cần xin gửi lại!
  - Tổng quát: khoảng cách $d$ giúp **phát hiện tối đa $d - 1$ lỗi** và **sửa tối đa $\lfloor(d-1)/2\rfloor$ lỗi**.
- **Xác suất hỏng cả gói tin theo BER:**
  $$P(\text{gói lỗi}) = 1 - (1 - \mathrm{BER})^n$$
  - Ví dụ: Đường truyền có $\mathrm{BER} = 10^{-6}$ (nghe rất sạch — 1 triệu bit mới sai 1 bit!), nhưng mỗi khung Ethernet dài $n = 12\,000\text{ bit}$. Xác suất ít nhất 1 bit sai làm hỏng cả gói là $1 - (1 - 10^{-6})^{12000} \approx \mathbf{1{,}2\%}$! Với TCP Reno (Mục 4), mất gói 1,2% là thảm họa làm rớt tốc độ thê thảm!

### 6.2. Độ sẵn sàng (Availability) & Sự khác biệt sinh tử giữa Nối tiếp và Song song
$$A = \frac{\mathrm{MTBF}}{\mathrm{MTBF} + \mathrm{MTTR}}$$
- **MTBF** (Mean Time Between Failures): thời gian chạy tốt trung bình giữa hai lần hỏng. **MTTR** (Mean Time To Repair): thời gian sửa chữa trung bình. Rút ngắn MTTR (nhờ giám sát tốt, có thiết bị dự phòng sẵn) tăng độ sẵn sàng hiệu quả chẳng kém gì mua phần cứng đắt tiền!
- **Quy đổi "số 9" ra thời gian chết mỗi năm:**
  - `99%` ("2 số 9"): ngừng **3,65 ngày/năm** (không thể chấp nhận cho nhà máy).
  - `99,9%` ("3 số 9"): ngừng **8,76 giờ/năm**.
  - `99,99%` ("4 số 9"): ngừng **52,6 phút/năm**.
  - `99,999%` ("5 số 9"): ngừng chỉ **5,26 phút/năm** (chuẩn viễn thông / sản xuất tự động hóa cao).
- **Mắc nối tiếp ($\prod A_i$):** Switch (99,9%) $\to$ Cáp quang (99,9%) $\to$ Router (99,9%) $\Rightarrow$ $A = 0{,}999^3 = \mathbf{99{,}7\%}$ (ngừng tới **26,3 giờ/năm**!). Hệ thống càng nhiều khâu nối tiếp, càng dễ đứt.
- **Mắc song song độc lập ($1 - \prod(1 - A_i)$):** Hai đường mạng độc lập 99,9% chạy song song $\Rightarrow$ $A = 1 - (0{,}001)^2 = \mathbf{99{,}9999\%}$ (chỉ **31 giây/năm**!).

---

## 7. Những cái bẫy thực chiến (Và hậu quả thật trong mạng nhà máy / Drone)

| Lỗi hay gặp | Chuyện gì xảy ra trên thực tế? | Cách làm đúng |
|---|---|---|
| **Nhầm bit (b) và byte (B)** | Mua đường truyền 100 Mbit/s, thấy tải file chỉ được 12 MB/s liền gọi báo hỏng mạng! | Luôn chia 8: $100\text{ Mbit/s} = 12{,}5\text{ MB/s}$ (thực tế Ethernet ~11,8 MB/s). |
| **Thay thẳng SNR (dB) vào công thức Shannon** | Tính $20\log_2(1 + 25) = 94\text{ Mbps}$ thay vì $20\log_2(1 + 316) = 166\text{ Mbps}$ — sai hoàn toàn quỹ dung lượng! | Luôn đổi $\mathrm{SNR}_{\text{tuyến tính}} = 10^{\mathrm{SNR}_{dB}/10}$ trước khi tính. |
| **Thiết kế đường truyền chạy tải trung bình 90%** | Bình thường tạm ổn, nhưng mỗi khi 10 robot đồng loạt gửi ảnh là độ trễ vọt gấp 10–50 lần, mất nhịp điều khiển! | Giữ tải trung bình $\rho \le 50\text{–}70\%$ để chừa khoảng đệm cho đột biến (burst). |
| **Dùng `ping` (RTT) để kết luận tốc độ mạng** | Ping 5 ms rất đẹp nhưng truyền file chậm rì vì cửa sổ TCP nhỏ hoặc rớt gói 0,1% trên Wi-Fi. | Đo đồng thời RTT, tỉ lệ mất gói $p$ và kích thước cửa sổ TCP (hoặc chạy `iperf3`). |
| **Tưởng 2 đường dự phòng là độc lập (SPOF)** | Cắm 2 đường cáp quang dự phòng vào cùng 1 bộ nguồn UPS hoặc đi chung 1 ống cáp — máy xúc đào trúng 1 nhát là sập cả hai! | Kiểm tra vật lý từng điểm chung (nguồn điện, tủ rack, ống cáp, switch lõi). |

---

## Tóm lại một câu cho mỗi chương

1. **Lý thuyết thông tin:** Entropy là giới hạn nén không mất mát (Huffman nén bản tin phổ biến bằng mã ngắn), còn Shannon–Hartley là trần tốc độ vật lý của kênh vô tuyến tăng tuyến tính theo băng thông và logarit theo SNR.
2. **Decibel:** Thang logarit biến phép nhân chia công suất tỉ lần thành cộng trừ (+3 dB là gấp đôi, +10 dB là gấp 10) — nhớ không bao giờ cộng trực tiếp dBm với dBm.
3. **Quỹ công suất vô tuyến:** Cộng/trừ từng dB từ công suất phát, tăng ích anten, suy hao FSPL và giữ thông thoáng ≥ 60% vùng Fresnel để đảm bảo tín hiệu thu vượt xa nền nhiễu nhiệt.
4. **Độ trễ, thông lượng & hàng đợi:** Tải tiến gần 100% làm trễ hàng đợi bùng nổ theo $1/(1-\rho)$, còn tốc độ TCP đường xa bị khống chế bởi thể tích ống BDP và công thức Mathis khi mất gói.
5. **Địa chỉ IPv4 & IPv6:** Cấp phát subnet bằng VLSM từ lớn tới nhỏ, tìm mạng bằng phép AND với mask, dùng `/31` cho liên kết điểm–điểm và `/64` cho mọi LAN IPv6.
6. **Mã hóa kênh & độ sẵn sàng:** Khoảng cách Hamming $d$ cho phép tự sửa $\lfloor(d-1)/2\rfloor$ bit lỗi mà không cần gửi lại, còn dự phòng song song thực sự độc lập mới đẩy hệ thống lên chuẩn "5 số 9".
