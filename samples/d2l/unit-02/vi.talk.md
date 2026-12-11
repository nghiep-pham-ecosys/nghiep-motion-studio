<!-- Talk file of the narrated Vietnamese explainer of d2l unit 2 (sections 2.4-2.7), from notes.vi.md and run/. -->
<!-- The same scenes as en.talk.md, in Vietnamese; terms follow d2l.aivivn.com (glossary in notes.vi.md). -->
<!-- The inset is host.vi.png (Vietnamese text); copy it next to notes.vi.md in d2l-notes. -->
<!-- Build: just explainer ../d2l-notes/units/unit-02/notes.vi.md --talk samples/d2l/unit-02/vi.talk.md -->
Title: d2l bài 2: đạo hàm, autograd và xác suất với PyTorch
Job: vi-d2l-u02
Lang: vi
Narrator: Nghiệp | host.vi.png

## Mở đầu
[points Đắm mình vào Học Sâu, bài 2 | 2.4 Giải tích | 2.5 Tính vi phân tự động | 2.6 Xác suất và thống kê | 2.7 Tài liệu | source Dựa trên d2l.ai, CC BY-SA 4.0]
Host: Xin chào, đây là bài 2 trong loạt ghi chú học sách Dive into Deep Learning.
Host: Sách của Zhang, Lipton, Li và Smola, đọc miễn phí tại d2l.ai.
Host: Video này đi qua bốn mục của chương 2.
Host: Giải tích, tính vi phân tự động, xác suất, và cách tra tài liệu.
[points Cách làm của loạt bài | Tự chạy code PyTorch của sách | Mọi con số trên màn hình lấy từ lần chạy đó | Giọng đọc là giọng tôi, nhân bản bằng AI]
Host: Giống bài 1, tôi tự chạy code PyTorch của sách.
Host: Mọi con số bạn thấy trên màn hình đều lấy từ lần chạy đó.
Host: Và giọng bạn đang nghe là giọng tôi, nhân bản bằng AI chạy trên máy.
[points Lần chạy | Python 3.9.25, torch 2.0.0+cu118, d2l 1.0.3 | 8 + 13 + 6 + 4 ô code, khoảng 19 s | 2 hình vẽ]
Host: Môi trường vẫn như bài trước.
Host: Python 3.9, torch 2.0.0 cho CUDA 11.8, và d2l 1.0.3.
Host: Bốn mục lần lượt có 8, 13, 6 và 4 ô code.
Host: Chúng chạy trong khoảng 19 giây, và có hai ô vẽ hình.
Host: Vài ô lấy số ngẫu nhiên, nên lần chạy của bạn sẽ in số khác.

## 2.4 Đạo hàm
[points Vì sao cần giải tích? | Huấn luyện là đổi tham số để mất mát nhỏ đi | Đạo hàm cho biết nên đổi theo hướng nào | Đạo hàm là độ dốc của hàm tại một điểm]
Host: Bắt đầu với mục 2.4, giải tích.
Host: Huấn luyện mô hình là thay đổi tham số, sao cho mất mát nhỏ đi.
Host: Muốn biết nên đổi một tham số theo hướng nào, ta cần đạo hàm của nó.
Host: Đạo hàm là độ dốc của hàm tại một điểm.
Host: Ta bước một bước nhỏ h, rồi chia độ thay đổi của f cho h.
Host: Sau đó cho h tiến dần về 0.
[code run/2.4-calculus.txt 14-24 | f(x) = 3x² - 4x, và độ dốc tại x = 1]
Host: Hàm của sách là f của x bằng 3 x bình phương, trừ 4 x.
Host: Tính tay, đạo hàm của nó là 6 x trừ 4.
Host: Vậy tại x bằng 1, độ dốc đúng bằng 2.
Host: Giờ hãy xem các con số khi h nhỏ dần.
Host: Với h bằng 0.1, ước lượng là 2.3.
Host: Rồi 2.03, rồi 2.003, cứ thế tiếp.
Host: Dòng cuối, với h bằng 0.00001, in ra 2.00003.
Host: Mỗi lần bước nhỏ đi mười lần, sai số cũng nhỏ đi mười lần.
Host: Thật ra, với hàm này sai số đúng bằng 3 nhân h.

## Tiếp tuyến
[code run/2.4-calculus.txt 29-38 | Các hàm vẽ được lưu vào gói d2l]
Host: Tiếp theo, sách viết vài hàm vẽ nhỏ.
Host: Chúng được lưu vào gói d2l, để các chương sau dùng lại.
Host: Một hàm đặt kích thước hình, một hàm đặt các trục và chú thích.
[code run/2.4-calculus.txt 78-82 | Vẽ f và tiếp tuyến tại x = 1]
Host: Rồi sách vẽ f, cùng với một đường thẳng.
Host: Đường thẳng có độ dốc 2, và đi qua f của 1, tức là âm 1.
Host: Vậy đường thẳng đó là y bằng 2 x trừ 3.
[image run/2.4-calculus-fig1.png | f(x) và tiếp tuyến tại x = 1]
Host: Đây là hình từ lần chạy của tôi.
Host: Đường đứt nét chạm đường cong tại x bằng 1, và chỉ tại đó.
Host: Đường đó là tiếp tuyến, và độ dốc của nó là đạo hàm.

## Gradient và quy tắc dây chuyền
[points Từ một đầu vào đến nhiều đầu vào | Đạo hàm riêng: đổi một đầu vào, giữ nguyên các đầu vào khác | Gradient: vector của mọi đạo hàm riêng | Gradient của xᵀAx là (A + Aᵀ)x | Gradient của ‖x‖² là 2x]
Host: Một mô hình thật có hàng triệu tham số, không phải một.
Host: Đạo hàm riêng đổi một đầu vào, và giữ nguyên các đầu vào khác.
Host: Gom mọi đạo hàm riêng vào một vector, ta được gradient.
Host: Sách liệt kê vài quy tắc cho vector.
Host: Ví dụ, gradient của x chuyển vị A x là A cộng A chuyển vị, nhân x.
Host: Và gradient của bình phương chuẩn của x đơn giản là 2 x.
[code run/worked.txt 2-6 | Kiểm quy tắc bằng autograd]
Host: Tôi đã kiểm quy tắc đó bằng PyTorch.
Host: A là 1, 2, 3, 4, còn x là 1 và âm 1.
Host: Gradient của autograd và công thức đều in ra âm 3, âm 3.
[flow Quy tắc dây chuyền | x -> u = g(x) -> y = f(u) -> dy/dx = dy/du · du/dx]
Host: Giờ đến quy tắc dây chuyền, trái tim của học sâu.
Host: Một mạng là một chuỗi hàm: x cho u, và u cho y.
Host: Quy tắc dây chuyền nói: nhân các đạo hàm dọc theo chuỗi.
Host: Tính vi phân tự động làm đúng việc này, cho mọi tham số.

## Lỗi hay gặp số 1
[code run/mistakes.txt 2-10 | h nhỏ hơn chưa chắc đã tốt hơn]
Host: Lỗi hay gặp số một.
Host: Nghĩ rằng h càng nhỏ thì đạo hàm càng đúng.
Host: Với float64, h bằng mười mũ âm tám cho 2.00000.
Host: Nhưng h bằng mười mũ âm mười hai lại cho 2.00018. Tệ hơn!
Host: Với float32, kiểu mặc định của PyTorch, nó sai sớm hơn nhiều.
Host: Với h bằng mười mũ âm năm, tôi được 2.00272, chứ không phải 2.00003.
Host: Ta trừ hai số gần bằng nhau, nên mất độ chính xác.
Host: Đó là một lý do học sâu dùng gradient chính xác từ autograd.

## 2.5 Tính vi phân tự động
[points Mục 2.5: autograd | requires_grad: ghi lại mọi phép toán | Các bản ghi tạo thành đồ thị tính toán | backward() đi ngược đồ thị bằng quy tắc dây chuyền | Gradient nằm trong .grad]
Host: Mục 2.5 là tính vi phân tự động, hay autograd.
Host: Tính đạo hàm bằng tay vừa chậm, vừa dễ sai.
Host: Nên PyTorch ghi lại mọi phép toán trên một tensor có yêu cầu gradient.
Host: Các bản ghi đó tạo thành một đồ thị tính toán.
Host: Gọi backward sẽ đi ngược đồ thị đó, bằng quy tắc dây chuyền.
Host: Và gradient được lưu vào thuộc tính grad của tensor.
[code run/2.5-autograd.txt 10-23 | Yêu cầu gradient, rồi tính y = 2xᵀx]
Host: Ở đây x là 0, 1, 2, 3.
Host: Ta bật requires grad. Thuộc tính grad lúc đầu là None.
Host: y bằng 2 nhân tích vô hướng của x với chính nó.
Host: Tức là 2 nhân 0 cộng 1 cộng 4 cộng 9, bằng 28.
Host: Để ý grad function trong kết quả: đồ thị nhớ bước cuối cùng.
[code run/2.5-autograd.txt 25-32 | backward() điền vào x.grad]
Host: Sau backward, x chấm grad là 0, 4, 8, 12.
Host: Tính tay, gradient của 2 x chuyển vị x là 4 x.
Host: Và phép kiểm in ra True bốn lần.

## Đặt lại, vector và detach
[code run/2.5-autograd.txt 34-39 | Đặt lại gradient, rồi một hàm mới]
Host: Trước một hàm mới, ta đặt lại gradient bằng zero gạch dưới.
Host: Với y bằng tổng của x, gradient toàn là số 1.
[code run/2.5-autograd.txt 44-49 | backward() trên vector cần tham số gradient]
Host: Hàm backward cần một kết quả vô hướng.
Host: Ở đây y là x nhân x, một vector bốn số.
Host: Nên ta truyền một vector toàn số 1, giống như lấy tổng của y trước.
Host: Gradient là 0, 2, 4, 6: tức là 2 x.
[code run/2.5-autograd.txt 54-68 | detach(): giá trị mà autograd coi là hằng số]
Host: Đôi khi ta muốn một phần phép tính được coi là hằng số.
Host: detach cho u, cùng giá trị với y, nhưng bị cắt khỏi đồ thị.
Host: z là u nhân x. Nên gradient của z chỉ là u, không phải 3 x bình phương.
Host: Phép kiểm in ra True bốn lần.
Host: Còn y vẫn giữ đồ thị của nó: gradient của nó vẫn là 2 x.

## Luồng điều khiển và lỗi số 2
[code run/2.5-autograd.txt 73-82 | Vòng lặp và if đều được: đồ thị dựng trong lúc code chạy]
Host: Đồ thị được dựng trong lúc code chạy, nên vòng lặp và if đều dùng được.
Host: Hàm này nhân đôi b cho tới khi chuẩn của nó đạt 1000, rồi chọn một nhánh.
[code run/2.5-autograd.txt 84-91 | Gradient của một hàm có vòng lặp]
Host: a là một số ngẫu nhiên, và d là f của a.
Host: Với một đường đi cố định, d chỉ là một số k nhân a.
Host: Nên gradient phải bằng d chia a, và phép kiểm in ra True.
[code run/mistakes.txt 11-19 | Quên đặt lại gradient]
Host: Lỗi hay gặp số hai: quên đặt lại gradient.
Host: Tôi chạy backward hai lần trong một vòng lặp, không có zero gạch dưới.
Host: Gradient in ra 0, 8, 16, 24: gấp đôi giá trị đúng.
Host: Trong vòng lặp huấn luyện, mỗi bước sẽ càng lúc càng lớn.
Host: Còn gọi backward trên một vector thì báo lỗi.
Host: Lỗi nói gradient chỉ tự tạo được cho đầu ra vô hướng.

## 2.6 Tung đồng xu
[points Mục 2.6: xác suất | Mô hình không bao giờ thấy hết dữ liệu | Ước lượng xác suất bằng cách đếm | Càng nhiều mẫu, càng gần sự thật]
Host: Mục 2.6 là xác suất và thống kê.
Host: Mô hình không bao giờ thấy hết dữ liệu, nên câu trả lời luôn có độ bất định.
Host: Xác suất là ngôn ngữ để nói về độ bất định đó.
Host: Sách bắt đầu rất đơn giản, bằng cách tung một đồng xu cân đối.
[code run/2.6-probability.txt 14-24 | 100 lần tung, theo hai cách]
Host: Với Python thường, 100 lần tung cho 50 mặt ngửa và 50 mặt sấp.
Host: Hàm Multinomial của PyTorch làm việc đó trong một lệnh: 51 và 49.
[code run/2.6-probability.txt 26-33 | Từ số đếm sang tần suất]
Host: Chia cho 100 ta được tần suất. Một lần chạy cho 0.45 và 0.55.
Host: Với 10000 lần tung, tần suất là 0.4999 và 0.5001.
Host: Gần giá trị thật, 0.5, hơn nhiều.
[image run/2.6-probability-fig1.png | Ước lượng dần qua 10000 lần tung]
Host: Sau đó sách tung một đồng xu 10000 lần, và vẽ ước lượng sau mỗi lần.
Host: Lúc đầu, hai đường nhảy lên xuống rất mạnh.
Host: Rồi chúng nằm sát đường đứt nét ở 0.5.
Host: Đây là luật số lớn.
Host: Sai số giảm theo một chia căn bậc hai của n.

## Định lý Bayes
[points Đồng thời, biên, có điều kiện | Đồng thời: P(A, B), cả hai cùng xảy ra | Biên hóa: lấy tổng bỏ biến kia | Có điều kiện: P(A khi biết B) | Bayes: P(A khi biết B) = P(B khi biết A) P(A) / P(B)]
Host: Với hai biến ngẫu nhiên, ta cần thêm vài khái niệm.
Host: Xác suất đồng thời là khả năng cả hai cùng xảy ra.
Host: Lấy tổng để bỏ một biến đi, ta được xác suất biên.
Host: Xác suất có điều kiện là khả năng của A, khi đã biết B.
Host: Và định lý Bayes lật ngược một xác suất có điều kiện.
[code run/worked.txt 7-10 | Một bệnh hiếm và một lần xét nghiệm]
Host: Ví dụ của sách là một xét nghiệm y khoa.
Host: Bệnh có tỉ lệ 0.0015 trong dân số.
Host: Xét nghiệm không bao giờ bỏ sót người bệnh.
Host: Nhưng nó báo nhầm dương tính với 1% người khỏe.
Host: Khả năng xét nghiệm dương tính là 0.011485.
Host: Nên sau một lần dương tính, khả năng bị bệnh chỉ là 0.1306.
Host: Phần lớn ca dương tính là báo nhầm, vì bệnh quá hiếm.
[code run/worked.txt 11-15 | Lần xét nghiệm thứ hai, độc lập]
Host: Giờ thêm một xét nghiệm thứ hai, yếu hơn, độc lập với lần đầu.
Host: Nó phát hiện 0.98 số người bệnh, và báo nhầm với tỉ lệ 0.03.
Host: Nếu cả hai lần đều dương tính, khả năng bị bệnh là 0.8307.
Host: Hai bằng chứng yếu cộng lại cho ta biết rất nhiều.

## Kỳ vọng và lỗi số 3
[code run/worked.txt 16-20 | Số tiền thu về kỳ vọng và phương sai của một khoản đầu tư]
Host: Hai con số tóm tắt một biến ngẫu nhiên.
Host: Kỳ vọng là trung bình, có trọng số theo xác suất.
Host: Một khoản đầu tư mất trắng với xác suất 0.5, gấp 2 với 0.4, và gấp 10 với 0.1.
Host: Số tiền thu về kỳ vọng là 1.8 lần vốn.
Host: Phương sai đo độ phân tán quanh giá trị đó. Nó in ra 8.36.
Host: Căn bậc hai của nó, độ lệch chuẩn, là 2.8914. Một canh bạc rủi ro.
[code run/mistakes.txt 20-27 | Ít mẫu, phân tán lớn]
Host: Lỗi hay gặp số ba: tin vào tần suất đo từ ít mẫu.
Host: Tôi lặp lại mỗi thí nghiệm 1000 lần.
Host: Với 10 lần tung, tỉ lệ mặt ngửa trải từ 0 đến tận 1.
Host: Với 100 lần tung, từ 0.330 đến 0.680.
Host: Với 10000 lần tung, chỉ từ 0.483 đến 0.516.
Host: Điều này cũng đúng với độ chính xác đo trên một tập kiểm tra nhỏ.

## 2.7 Tài liệu
[points Mục 2.7: tra tài liệu | dir(module): các tên bên trong | help(function): tham số và ví dụ | Trong notebook: torch.ones? và torch.ones??]
Host: Mục 2.7 ngắn thôi: cách tra cứu.
Host: Không ai nhớ hết mọi hàm.
Host: Hàm dir liệt kê các tên bên trong một mô-đun.
Host: Hàm help in tài liệu của một hàm.
Host: Trong notebook, một dấu hỏi hiện phần trợ giúp, hai dấu hỏi hiện thêm mã nguồn.
[code run/2.7-lookup-api.txt 17-30 | help(torch.ones): chữ ký và giá trị trả về]
Host: Đây là phần trợ giúp của torch chấm ones.
Host: Chữ ký cho thấy size đứng đầu, sau đó là các tham số theo tên như dtype và device.
Host: Hàm trả về một tensor chứa toàn giá trị 1.
[code run/mistakes.txt 28-30 | dir() liệt kê cả tên nội bộ]
Host: Một cái bẫy: dir liệt kê cả các tên nội bộ của Python.
Host: Trong 120 tên của torch distributions, 110 tên không bắt đầu bằng dấu gạch dưới.
Host: Và hãy đọc tài liệu đúng phiên bản đã cài: ở đây là torch 2.0.0.

## Tự kiểm tra và tóm tắt
[points Câu 1 | x = [0, 1, 2, 3] | y = 2 * torch.dot(x, x) | Sau y.backward(), x.grad là gì?]
Host: Giờ là lúc tự kiểm tra. Bạn có thể dừng video.
Host: Câu một. x là 0, 1, 2, 3, và y là 2 nhân x chấm x.
Host: Sau backward, gradient của x là gì?
Host: Đáp án: 4 x, tức là 0, 4, 8, 12.
[points Câu 2 | Gọi backward() hai lần | Quên x.grad.zero_() | x.grad sẽ ra sao?]
Host: Câu hai. Bạn gọi backward hai lần, và quên đặt lại gradient.
Host: Chuyện gì xảy ra?
Host: Đáp án: các gradient cộng dồn, nên bạn được gấp đôi giá trị đúng.
[points Câu 3 | Xét nghiệm không bỏ sót người bệnh | Tỉ lệ báo nhầm là 1% | Vì sao P(bệnh khi dương tính) chỉ là 0.1306?]
Host: Câu ba. Một xét nghiệm không bỏ sót ai, và hiếm khi báo nhầm.
Host: Vì sao một kết quả dương tính vẫn nhiều khả năng là báo nhầm?
Host: Đáp án: bệnh hiếm, nên số ca báo nhầm nhiều hơn số người bệnh.
[points Cần nhớ | Gradient là vector các độ dốc | autograd dựng đồ thị trong lúc code chạy | Đặt lại gradient trước mỗi backward() | detach() tạo hằng số | Tần suất cần nhiều mẫu]
Host: Tóm tắt bài 2.
Host: Gradient là vector các độ dốc, và quy tắc dây chuyền nhân chúng lại.
Host: Autograd dựng đồ thị trong lúc code của bạn chạy.
Host: Hãy đặt lại gradient trước mỗi lần backward mới.
Host: Detach biến một giá trị thành hằng số.
Host: Và một tần suất cần nhiều mẫu trước khi bạn tin nó.
[points Bài sau: bài 3 | 3.1 Hồi quy tuyến tính | 3.2 Thiết kế hướng đối tượng | 3.3 Dữ liệu hồi quy tổng hợp]
Host: Bài sau, bài 3: mô hình đầu tiên của chúng ta, hồi quy tuyến tính.
Host: Link sách có trong phần mô tả.
Host: Cảm ơn bạn đã học cùng tôi. Hẹn gặp lại ở bài 3.
