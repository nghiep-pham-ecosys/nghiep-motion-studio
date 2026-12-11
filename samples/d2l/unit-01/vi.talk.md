<!-- Talk file of the narrated Vietnamese explainer of d2l unit 1 (sections 2.1-2.3), from notes.vi.md and run/. -->
<!-- The same scenes as en.talk.md, in Vietnamese; terms follow d2l.aivivn.com (glossary in notes.vi.md). -->
<!-- Build: just explainer ../d2l-notes/units/unit-01/notes.vi.md --talk samples/d2l/unit-01/vi.talk.md -->
Title: d2l bài 1: tensor, xử lý dữ liệu và đại số tuyến tính với PyTorch
Job: vi-d2l-u01
Lang: vi
Narrator: Nghiệp | host.png

## Mở đầu
[points Đắm mình vào Học Sâu, bài 1 | 2.1 Thao tác với dữ liệu | 2.2 Xử lý sơ bộ dữ liệu | 2.3 Đại số tuyến tính | source Dựa trên d2l.ai, CC BY-SA 4.0]
Host: Xin chào, đây là bài 1 trong loạt ghi chú học sách Dive into Deep Learning.
Host: Sách của Zhang, Lipton, Li và Smola, đọc miễn phí tại d2l.ai.
Host: Video này đi qua ba mục của chương 2.
Host: Thao tác với dữ liệu, xử lý sơ bộ dữ liệu, và đại số tuyến tính.
[points Cách làm của loạt bài | Tự chạy code PyTorch của sách | Mọi con số trên màn hình lấy từ lần chạy đó | Giọng đọc là giọng tôi, nhân bản bằng AI | Ghi chú có bản tiếng Anh và tiếng Việt]
Host: Loạt bài này làm như sau.
Host: Tôi tự chạy code PyTorch của sách, trên laptop của mình.
Host: Mọi con số bạn thấy trên màn hình đều lấy từ lần chạy đó.
Host: Giọng bạn đang nghe là giọng của tôi, nhân bản bằng một mô hình AI chạy trên máy.
Host: Và ghi chú có cả bản tiếng Anh lẫn tiếng Việt.
[points Lần chạy | Python 3.9.25 | torch 2.0.0+cu118, CUDA 11.8 | d2l 1.0.3 | 24 + 5 + 30 ô code, không có hình vẽ]
Host: Trước hết là môi trường, vì phiên bản rất quan trọng.
Host: Python 3.9, torch 2.0.0 cho CUDA 11.8, và d2l 1.0.3.
Host: Ba mục chạy dưới dạng notebook, không cần giao diện.
Host: Lần lượt là 24 ô, 5 ô và 30 ô, không ô nào vẽ hình.

## 2.1 Tensor
[points Tensor là gì? | Một hộp số xếp theo các trục | 1 trục: vector | 2 trục: ma trận | Nhiều trục hơn: tensor bậc cao]
Host: Bắt đầu với mục 2.1, thao tác với dữ liệu.
Host: Trong học sâu, mọi thứ được lưu trong tensor.
Host: Tensor là một hộp số, xếp theo các trục.
Host: Có một trục, ta gọi là vector.
Host: Có hai trục, đó là ma trận.
Host: Nhiều hơn hai trục, ta gọi đơn giản là tensor bậc cao.
Host: Tensor của PyTorch dùng giống mảng NumPy.
Host: Nhưng nó chạy được trên GPU, và tự theo dõi được gradient.
[code run/2.1-ndarray.txt 7-18 | Tạo tensor, đếm phần tử, xem kích thước]
Host: Đây là tensor đầu tiên của sách.
Host: Hàm arange cho các số từ 0 đến trước 12.
Host: Ta chọn kiểu float32, kiểu thường dùng trong học sâu.
Host: Hàm numel đếm mọi phần tử. Nó in ra 12.
Host: Còn kích thước là torch.Size 12: một trục, dài mười hai.
[code run/2.1-ndarray.txt 20-25 | reshape: vẫn 12 số, thành 3 hàng 4 cột]
Host: Giờ ta đổi kích thước thành 3 hàng, 4 cột.
Host: Thứ tự các số giữ nguyên. Chỉ cách xếp thay đổi.
Host: Hãy nhớ tensor này. Lát nữa nó sẽ gây bất ngờ.
[code run/2.1-ndarray.txt 27-35 | zeros: 2 khối, mỗi khối 3 hàng 4 cột]
Host: Ta cũng có thể tạo tensor toàn số 0.
Host: Kích thước 2, 3, 4 nghĩa là hai khối, mỗi khối ba hàng bốn cột.
[code run/2.1-ndarray.txt 47-57 | Số ngẫu nhiên, và tensor từ list của Python]
Host: Hàm randn lấy số ngẫu nhiên từ phân phối chuẩn.
Host: Lần chạy của tôi bắt đầu bằng âm 1.1202. Của bạn sẽ khác.
Host: Còn hàm tensor biến một list lồng nhau của Python thành tensor.

## Chỉ số và cắt chọn
[code run/2.1-ndarray.txt 62-66 | Đọc một hàng, đọc một lát cắt]
Host: Tiếp theo là đọc một phần của tensor.
Host: Chỉ số âm 1 là hàng cuối: 8, 9, 10, 11.
Host: Lát cắt từ 1 đến 3 cho hàng 1 và hàng 2. Không lấy điểm cuối.
[code run/2.1-ndarray.txt 68-73 | Ghi một phần tử]
Host: Ta cũng ghi được. Ở đây phần tử 1, 2 thành 17.
Host: Chỉ số hàng trước, chỉ số cột sau.
[code run/2.1-ndarray.txt 75-80 | Ghi cả một lát cắt]
Host: Còn ở đây, hàng 0 và hàng 1, mọi cột, đều thành 12.
Host: Hãy để ý những số 12 này.

## Các phép toán
[code run/2.1-ndarray.txt 91-99 | Phép toán theo từng phần tử]
Host: Phép toán đi theo từng phần tử, trên các tensor cùng kích thước.
Host: x là 1, 2, 4, 8, còn y toàn số 2.
Host: Phép cộng cho 3, 4, 6, 10.
Host: Phép nhân cho 2, 4, 8, 16.
Host: Phép chia cho 0.5, 1, 2, 4.
Host: Và lũy thừa cho 1, 4, 16, 64.
[code run/2.1-ndarray.txt 101-113 | Nối theo hàng, hoặc theo cột]
Host: Hàm cat nối hai tensor.
Host: Với dim bằng 0, nó chồng các hàng: 6 hàng, 4 cột.
Host: Với dim bằng 1, nó đặt cạnh nhau: 3 hàng, 8 cột.
[code run/2.1-ndarray.txt 115-123 | So sánh, và cộng tất cả]
Host: Phép so sánh cho một tensor đúng sai, theo từng phần tử.
Host: Còn sum cộng mọi phần tử. Ở đây nó in ra 66.

## Lan truyền và bộ nhớ
[code run/2.1-ndarray.txt 128-141 | Lan truyền: một cột cộng một hàng]
Host: Nếu kích thước không khớp thì sao? Khi đó PyTorch lan truyền.
Host: Ở đây a là một cột 3 số, b là một hàng 2 số.
Host: PyTorch chép cột sang ngang, và chép hàng xuống dưới.
Host: Cả hai thành 3 nhân 2, rồi mới cộng.
Host: Kết quả là 0, 1, rồi 1, 2, rồi 2, 3.
[code run/2.1-ndarray.txt 146-150 | Y = Y + X tạo tensor mới]
Host: Giờ đến bộ nhớ. Dòng này trông vô hại: Y bằng Y cộng X.
Host: Nhưng nó tạo tensor mới, rồi gán tên Y cho tensor đó.
Host: Phép kiểm in ra False: vùng nhớ cũ không còn được dùng.
[code run/2.1-ndarray.txt 152-164 | Ghi tại chỗ: giữ nguyên vùng nhớ]
Host: Muốn dùng lại bộ nhớ, hãy ghi vào tensor đang có.
Host: Z hai chấm, gán bằng X cộng Y, in cùng một id hai lần.
Host: Còn X cộng bằng Y in ra True. Nó được tính tại chỗ.
[code run/2.1-ndarray.txt 167-178 | Sang NumPy và sang số Python]
Host: Tensor đổi sang NumPy và ngược lại rất dễ.
Host: Tensor có một phần tử thì thành số Python bình thường.
Host: Hàm item cho 3.5, còn int cho 3.

## Bất ngờ trong lần chạy
[code run/2.1-ndarray.txt 85-89 | torch.exp(x): sao nhiều số giống nhau thế?]
Host: Giờ là điều bất ngờ tôi đã hứa.
Host: Ở đoạn trước, tôi tính hàm mũ của x.
Host: x là 0 đến 11, nên tôi chờ e mũ 0, đến e mũ 11.
Host: Nhưng tám số đầu lại giống hệt nhau.
Host: Đó là e mũ 12, lặp lại tám lần.
Host: Bốn số cuối là e mũ 8, đến e mũ 11.
[flow Vì sao x bị đổi | x: 12 số trong bộ nhớ -> X là khung nhìn của x, X[:2] = 12 ghi số 12 -> x cũng thấy các số 12]
Host: Vậy ai đã đổi x? Ta chưa hề ghi vào x.
Host: Câu trả lời: reshape cho ta một khung nhìn, không phải bản sao.
Host: X và x dùng chung một vùng nhớ.
Host: Khi ghi 12 vào hai hàng đầu của X, x cũng đổi theo.
Host: Tám số đầu của x đã thành 12.
[code run/mistakes.txt 1-6 | Kiểm tra: khung nhìn dùng chung bộ nhớ, clone thì không]
Host: Con trỏ dữ liệu của X bằng của x: True.
Host: Sau clone thì là False. Clone tạo một bản sao thật.
[points Lỗi hay gặp số 1 | reshape và lát cắt là khung nhìn | Ghi qua khung nhìn là đổi tensor gốc | Cần bản sao? Gọi clone()]
Host: Vậy, lỗi hay gặp số một.
Host: Tưởng rằng reshape, hay một lát cắt, tạo ra bản sao.
Host: Ghi qua một khung nhìn sẽ đổi luôn tensor gốc.
Host: Cần một bản sao độc lập thì hãy gọi clone.

## 2.2 Xử lý sơ bộ dữ liệu
[points Mục 2.2: từ bảng sang tensor | Đọc file CSV bằng pandas | Biến hạng mục thành cột 0/1 | Điền các số bị thiếu | Chuyển sang tensor]
Host: Mục 2.2 là xử lý sơ bộ dữ liệu.
Host: Dữ liệu thật thường là một bảng, có ô trống và cột chữ.
Host: Nhưng mô hình chỉ nhận tensor toàn số.
[code run/2.2-pandas.txt 4-14 | Ghi một file CSV nhỏ: 4 căn nhà]
Host: Sách ghi một file nhỏ gồm 4 căn nhà.
Host: Mỗi nhà có số phòng, loại mái, và giá.
Host: NA đánh dấu một giá trị bị thiếu.
[code run/2.2-pandas.txt 16-25 | Đọc bằng pandas]
Host: Pandas đọc file thành một bảng.
Host: Giá trị bị thiếu hiện ra là NaN, nghĩa là không phải số.
Host: Giá nhà đi từ 106000 đến 178100.
[code run/2.2-pandas.txt 28-38 | Tách dữ liệu, rồi one-hot loại mái]
Host: Hai cột đầu là đầu vào. Cột giá là mục tiêu.
Host: Rồi get_dummies biến loại mái thành các cột 0 và 1.
Host: Cách này gọi là biểu diễn one-hot.
Host: Với dummy_na bằng true, mái bị thiếu có cột riêng.
[code run/2.2-pandas.txt 40-47 | Điền ô trống bằng giá trị trung bình]
Host: Giờ đến số phòng bị thiếu. Ta điền bằng giá trị trung bình.
Host: Các giá trị đã biết là 2 và 4, nên trung bình là 3.
Host: Cả hai ô trống thành 3.0. Bước này gọi là quy buộc.
[code run/2.2-pandas.txt 50-62 | Chuyển sang tensor]
Host: Bước cuối: chuyển sang tensor.
Host: X có 4 hàng, 3 cột. y chứa 4 mức giá.
Host: Nhưng hãy nhìn kiểu dữ liệu: torch.float64.
[code run/mistakes.txt 9-10 | Dữ liệu float64 vào một lớp float32]
Host: Đó là lỗi hay gặp số hai.
Host: Các lớp của PyTorch mặc định dùng float32.
Host: Tôi đưa X kiểu float64 này vào một lớp tuyến tính, và nó báo lỗi.
Host: Lỗi nói rằng mat1 và mat2 phải cùng kiểu dữ liệu.
Host: Cách sửa rất ngắn: gọi float trên X trước khi huấn luyện.
[points Thêm một bẫy | Chỉ tính trung bình trên dữ liệu huấn luyện | Nếu không, dữ liệu kiểm tra sẽ rò vào huấn luyện]
Host: Thêm một bẫy cho các bài sau.
Host: Khi chia tập huấn luyện và tập kiểm tra, hãy dùng trung bình của tập huấn luyện.
Host: Nếu không, dữ liệu kiểm tra sẽ rò vào huấn luyện.

## 2.3 Vô hướng, vector, ma trận
[points Mục 2.3: đại số tuyến tính | Số vô hướng: 0 trục | Vector: 1 trục | Ma trận: 2 trục | Tensor: bao nhiêu trục cũng được]
Host: Mục 2.3 là đại số tuyến tính, ngôn ngữ của mạng nơ-ron.
Host: Số vô hướng, vector, ma trận và tensor đều là tensor.
Host: Chúng chỉ khác nhau ở số trục: không, một, hai, hoặc nhiều hơn.
[code run/2.3-linear-algebra.txt 10-15 | Số vô hướng]
Host: Đầu tiên là số vô hướng. x là 3, y là 2.
Host: Ta được 5, 6, 1.5 và 9.
[code run/2.3-linear-algebra.txt 20-35 | Vector: chỉ số, độ dài, kích thước]
Host: Vector là một dãy số: ở đây là 0, 1, 2.
Host: Chỉ số 2 cho phần tử cuối, là 2.
Host: Độ dài là 3, và kích thước là torch.Size 3.
[code run/2.3-linear-algebra.txt 40-50 | Ma trận và chuyển vị]
Host: Ma trận có hàng và cột. Ma trận này có 3 hàng, 2 cột.
Host: Chuyển vị, viết là chấm T, đổi hàng thành cột.
Host: Giờ nó có 2 hàng, 3 cột.
[code run/2.3-linear-algebra.txt 52-57 | Ma trận đối xứng bằng chuyển vị của nó]
Host: Có những ma trận bằng chính chuyển vị của nó.
Host: Ta gọi chúng là ma trận đối xứng. Phép kiểm đúng ở mọi vị trí.
[code run/2.3-linear-algebra.txt 62-70 | Một tensor có 3 trục]
Host: Với 24 số, ta dựng được một tensor có 3 trục.
[code run/2.3-linear-algebra.txt 75-87 | Sao chép bằng clone; nhân từng phần tử]
Host: Ở đây clone cho B một bản sao của A, ở vùng nhớ mới.
Host: A nhân B là nhân theo từng phần tử.
Host: Ta được các bình phương: 0, 1, 4, 9, 16, 25.
Host: Tích theo từng phần tử này có tên là tích Hadamard.

## Phép rút gọn
[code run/2.3-linear-algebra.txt 110-120 | Cộng theo một trục thì trục đó biến mất]
Host: Giờ đến phép rút gọn. A có kích thước 2 nhân 3, tổng là 15.
Host: Ta cũng có thể cộng theo một trục.
Host: Cộng theo trục 0 thì mất các hàng. Kích thước còn 3.
Host: Cộng theo trục 1 thì mất các cột. Kích thước còn 2.
Host: Quy tắc là: cộng theo trục nào thì trục đó biến mất.
[code run/2.3-linear-algebra.txt 126-132 | Trung bình, toàn bộ và theo cột]
Host: Giá trị trung bình cũng vậy.
Host: Trung bình toàn bộ là 2.5, tức tổng chia cho số phần tử.
Host: Trung bình theo trục 0 cho mỗi cột một giá trị: 1.5, 2.5, 3.5.
[code run/2.3-linear-algebra.txt 137-147 | keepdims: giữ trục, rồi chia theo từng hàng]
Host: Đôi khi ta muốn giữ lại trục đó.
Host: Với keepdims bằng true, kích thước là 2 nhân 1, chứ không chỉ là 2.
Host: Tổng các hàng là 3 và 12.
Host: Vì trục được giữ, A chia cho các tổng này sẽ lan truyền theo từng hàng.
[code run/mistakes.txt 7-8 | Không có keepdims: lỗi kích thước]
Host: Lỗi hay gặp số ba.
Host: Không có keepdims, các tổng có kích thước 2, và phép chia báo lỗi.
Host: PyTorch cố ghép 2 tổng với 3 cột.
Host: Với ma trận vuông thì không báo lỗi. Kết quả sai mà không ai hay.
[code run/2.3-linear-algebra.txt 149-152 | Tổng tích lũy]
Host: Tổng tích lũy thì giữ mọi trục.
Host: Dọc trục 0, hàng thứ hai thành 3, 5, 7.

## Các phép nhân và chuẩn
[code run/2.3-linear-algebra.txt 157-164 | Tích vô hướng]
Host: Giờ đến các phép nhân.
Host: Tích vô hướng nhân hai vector theo từng phần tử, rồi cộng lại.
Host: x là 0, 1, 2, còn y toàn số 1. Tích vô hướng là 3.
[code run/2.3-linear-algebra.txt 169-171 | Ma trận nhân vector]
Host: Ma trận nhân vector là lấy tích vô hướng với từng hàng.
Host: A là 2 nhân 3, x có 3 phần tử, kết quả có 2: 5 và 14.
Host: Dấu a còng cũng làm vậy, và hay gặp nhất trong code.
[code run/2.3-linear-algebra.txt 176-182 | Phép nhân ma trận]
Host: Ma trận nhân ma trận lặp lại điều đó cho từng cột.
Host: 2 nhân 3, nhân với 3 nhân 4, cho 2 nhân 4.
Host: Kích thước bên trong phải khớp: 3 và 3.
[points Dấu sao hay a còng? | A * B: từng phần tử, cùng kích thước | A @ B: phép nhân ma trận, kích thước trong khớp | (2, 3) @ (3, 4) cho (2, 4)]
Host: Dấu sao nhân theo từng phần tử.
Host: Dấu a còng là phép nhân ma trận.
[code run/2.3-linear-algebra.txt 187-198 | Chuẩn: độ lớn của vector]
Host: Cuối cùng là chuẩn. Chuẩn đo độ lớn của một vector.
Host: Với u là 3 và âm 4, chuẩn L2 là 5.
Host: Đó là căn bậc hai của 9 cộng 16.
Host: Chuẩn L1 cộng các trị tuyệt đối: 3 cộng 4 là 7.
Host: Với ma trận toàn số 1, cỡ 4 nhân 9, chuẩn Frobenius là 6.
Host: Đó là căn bậc hai của 36 số một.

## Tự kiểm tra và tóm tắt
[points Câu 1 | A có kích thước (2, 3) | Kích thước của A.sum(axis=1)? | Và khi keepdims=True?]
Host: Giờ là lúc tự kiểm tra. Bạn có thể dừng video.
Host: Câu một. A có kích thước 2 nhân 3.
Host: Tổng theo trục 1 có kích thước nào, khi có và không có keepdims?
Host: Đáp án: kích thước 2 khi không có keepdims, và 2 nhân 1 khi có.
[points Câu 2 | x = torch.arange(12) | X = x.reshape(3, 4) | X[0, 0] = 17 | Giờ x[0] là bao nhiêu?]
Host: Câu hai. Ta đổi x thành X bằng reshape.
Host: Rồi gán phần tử đầu tiên của X bằng 17.
Host: Phần tử đầu tiên của x giờ là bao nhiêu?
Host: Đáp án: cũng là 17, vì X là khung nhìn của x.
[points Câu 3 | Một bảng có cột chữ và ô trống | Hai bước nào trước torch.tensor?]
Host: Câu ba. Một bảng có cột chữ và vài ô trống.
Host: Hai bước nào cần làm trước khi chuyển sang tensor?
Host: Đáp án: one-hot các hạng mục, và điền các ô trống.
[points Cần nhớ | Kiểm tra kích thước trước tiên | Khung nhìn dùng chung bộ nhớ: clone() để sao chép | keepdims=True giữ trục để lan truyền | A * B là từng phần tử, A @ B là phép nhân ma trận]
Host: Tóm tắt bài 1.
Host: Khi code lỗi, hãy kiểm tra kích thước trước tiên.
Host: Khung nhìn dùng chung bộ nhớ. Clone tạo bản sao.
Host: Keepdims giữ trục lại, để tổng đó vẫn lan truyền được.
Host: Dấu sao là theo từng phần tử, dấu a còng là phép nhân ma trận.
[points Bài sau: bài 2 | 2.4 Giải tích | 2.5 Tính vi phân tự động | 2.6 Xác suất và thống kê | 2.7 Tài liệu]
Host: Bài sau, bài 2: giải tích, tính vi phân tự động và xác suất.
Host: Kịch bản video và bản kiểm chứng có link trong phần mô tả.
Host: Cảm ơn bạn đã học cùng tôi. Hẹn gặp lại ở bài 2.
