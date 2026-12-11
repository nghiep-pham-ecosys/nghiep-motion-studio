# Fact check: d2l bài 2: đạo hàm, autograd và xác suất với PyTorch

Reviewed-by: Pham Quoc Nghiep (approved in chat 2026-12-11; claims checked against sources by Claude Code)
Date: 2026-12-03
Narration: 3184b241b88c

Source: the study notes notes.vi.md and the code and run outputs next to them.
Check each claim against its source, then tick it. The builder found every number below in the file and
line it names; check that the sentence uses it in the same sense.

DRAFT for Nghiep's review (written by the lane on 2026-12-03): nothing is ticked, so the gate's fact check fails
until a person checks each claim, ticks it and writes their name after `Reviewed-by:`. Every number comes from
the run of the book's PyTorch code on 2026-12-03 (run/*.txt, versions in run/versions.json), from our extra
checks (run/mistakes.txt) and worked numbers of the text (run/worked.txt), or from the notes, which copy those
outputs. Code cards show lines of those files unchanged. The coin cells are random: another run prints other
counts.

- [x] Code card: 2.4-calculus.txt lines 14-24, shown unchanged - source: 2.4-calculus.txt:14
- [x] Code card: 2.4-calculus.txt lines 29-38, shown unchanged - source: 2.4-calculus.txt:29
- [x] Code card: 2.4-calculus.txt lines 78-82, shown unchanged - source: 2.4-calculus.txt:78
- [x] Code card: worked.txt lines 2-6, shown unchanged - source: worked.txt:2
- [x] Code card: mistakes.txt lines 2-10, shown unchanged - source: mistakes.txt:2
- [x] Code card: 2.5-autograd.txt lines 10-23, shown unchanged - source: 2.5-autograd.txt:10
- [x] Code card: 2.5-autograd.txt lines 25-32, shown unchanged - source: 2.5-autograd.txt:25
- [x] Code card: 2.5-autograd.txt lines 34-39, shown unchanged - source: 2.5-autograd.txt:34
- [x] Code card: 2.5-autograd.txt lines 44-49, shown unchanged - source: 2.5-autograd.txt:44
- [x] Code card: 2.5-autograd.txt lines 54-68, shown unchanged - source: 2.5-autograd.txt:54
- [x] Code card: 2.5-autograd.txt lines 73-82, shown unchanged - source: 2.5-autograd.txt:73
- [x] Code card: 2.5-autograd.txt lines 84-91, shown unchanged - source: 2.5-autograd.txt:84
- [x] Code card: mistakes.txt lines 11-19, shown unchanged - source: mistakes.txt:11
- [x] Code card: 2.6-probability.txt lines 14-24, shown unchanged - source: 2.6-probability.txt:14
- [x] Code card: 2.6-probability.txt lines 26-33, shown unchanged - source: 2.6-probability.txt:26
- [x] Code card: worked.txt lines 7-10, shown unchanged - source: worked.txt:7
- [x] Code card: worked.txt lines 11-15, shown unchanged - source: worked.txt:11
- [x] Code card: worked.txt lines 16-20, shown unchanged - source: worked.txt:16
- [x] Code card: mistakes.txt lines 20-27, shown unchanged - source: mistakes.txt:20
- [x] Code card: 2.7-lookup-api.txt lines 17-30, shown unchanged - source: 2.7-lookup-api.txt:17
- [x] Code card: mistakes.txt lines 28-30, shown unchanged - source: mistakes.txt:28
- [x] "Đắm mình vào Học Sâu, bài 2" (m-u panel) - source: 2 at notes.vi.md:3
- [x] "2.4 Giải tích" (m-u panel) - source: 2.4 at notes.vi.md:6
- [x] "2.5 Tính vi phân tự động" (m-u panel) - source: 2.5 at notes.vi.md:21
- [x] "2.6 Xác suất và thống kê" (m-u panel) - source: 2.6 at notes.vi.md:21
- [x] "2.7 Tài liệu" (m-u panel) - source: 2.7 at notes.vi.md:6
- [x] "Xin chào, đây là bài 2 trong loạt ghi chú học sách Dive into Deep Learning." (m-u-1) - source: 2 at notes.vi.md:6
- [x] "Video này đi qua bốn mục của chương 2." (m-u-3) - source: 2 at notes.vi.md:12
- [x] "Giống bài 1, tôi tự chạy code PyTorch của sách." (m-u-5) - source: 1 at notes.vi.md:23
- [x] "Python 3.9.25, torch 2.0.0+cu118, d2l 1.0.3" (m-u panel) - source: 3.9 at notes.vi.md:23, 2.0 at notes.vi.md:23, 1.0 at notes.vi.md:23
- [x] "8 + 13 + 6 + 4 ô code, khoảng 19 s" (m-u panel) - source: 8 at notes.vi.md:24, 13 at notes.vi.md:24, 6 at notes.vi.md:24, 4 at notes.vi.md:9, 19 at notes.vi.md:25
- [x] "2 hình vẽ" (m-u panel) - source: 2 at notes.vi.md:3
- [x] "Python 3.9, torch 2.0.0 cho CUDA 11.8, và d2l 1.0.3." (m-u-9) - source: 3.9 at notes.vi.md:23, 2.0 at notes.vi.md:23, 11.8 at notes.vi.md:23, 1.0 at notes.vi.md:23
- [x] "Bốn mục lần lượt có 8, 13, 6 và 4 ô code." (m-u-10) - source: 8 at notes.vi.md:24, 13 at notes.vi.md:24, 6 at notes.vi.md:24, 4 at notes.vi.md:9
- [x] "Chúng chạy trong khoảng 19 giây, và có hai ô vẽ hình." (m-u-11) - source: 19 at notes.vi.md:25
- [x] "Bắt đầu với mục 2.4, giải tích." (2-4-o-h-m-1) - source: 2.4 at notes.vi.md:6
- [x] "Sau đó cho h tiến dần về 0." (2-4-o-h-m-6) - source: 0 at notes.vi.md:73
- [x] "f(x) = 3x² - 4x, và độ dốc tại x = 1" (2-4-o-h-m panel) - source: 1 at notes.vi.md:23
- [x] "Hàm của sách là f của x bằng 3 x bình phương, trừ 4 x." (2-4-o-h-m-7) - source: 3 at notes.vi.md:50, 4 at notes.vi.md:7
- [x] "Tính tay, đạo hàm của nó là 6 x trừ 4." (2-4-o-h-m-8) - source: 6 at notes.vi.md:24, 4 at notes.vi.md:46
- [x] "Vậy tại x bằng 1, độ dốc đúng bằng 2." (2-4-o-h-m-9) - source: 1 at notes.vi.md:23, 2 at notes.vi.md:3
- [x] "Với h bằng 0.1, ước lượng là 2.3." (2-4-o-h-m-11) - source: 0.1 at notes.vi.md:54, 2.3 at notes.vi.md:54
- [x] "Rồi 2.03, rồi 2.003, cứ thế tiếp." (2-4-o-h-m-12) - source: 2.03 at notes.vi.md:55, 2.003 at notes.vi.md:56
- [x] "Dòng cuối, với h bằng 0.00001, in ra 2.00003." (2-4-o-h-m-13) - source: 0.00001 at notes.vi.md:58, 2.00003 at notes.vi.md:58
- [x] "Thật ra, với hàm này sai số đúng bằng 3 nhân h." (2-4-o-h-m-15) - source: 3 at notes.vi.md:50
- [x] "Vẽ f và tiếp tuyến tại x = 1" (ti-p-tuy-n panel) - source: 1 at notes.vi.md:64
- [x] "Đường thẳng có độ dốc 2, và đi qua f của 1, tức là âm 1." (ti-p-tuy-n-5) - source: 2 at notes.vi.md:64, 1 at notes.vi.md:64
- [x] "Vậy đường thẳng đó là y bằng 2 x trừ 3." (ti-p-tuy-n-6) - source: 2 at notes.vi.md:3, 3 at notes.vi.md:50
- [x] "f(x) và tiếp tuyến tại x = 1" (ti-p-tuy-n panel) - source: 1 at notes.vi.md:64
- [x] "Đường đứt nét chạm đường cong tại x bằng 1, và chỉ tại đó." (ti-p-tuy-n-8) - source: 1 at notes.vi.md:23
- [x] "Và gradient của bình phương chuẩn của x đơn giản là 2 x." (gradient-v-quy-t-c-d-y-c-6) - source: 2 at notes.vi.md:6
- [x] "A là 1, 2, 3, 4, còn x là 1 và âm 1." (gradient-v-quy-t-c-d-y-c-8) - source: 1 at notes.vi.md:23, 2 at notes.vi.md:3, 3 at notes.vi.md:50, 4 at notes.vi.md:7
- [x] "Gradient của autograd và công thức đều in ra âm 3, âm 3." (gradient-v-quy-t-c-d-y-c-9) - source: 3 at notes.vi.md:77
- [x] "Với float64, h bằng mười mũ âm tám cho 2.00000." (l-i-hay-g-p-s-1-3) - source: 2.00000 at notes.vi.md:83
- [x] "Nhưng h bằng mười mũ âm mười hai lại cho 2.00018." (l-i-hay-g-p-s-1-4) - source: 2.00018 at notes.vi.md:83
- [x] "Với h bằng mười mũ âm năm, tôi được 2.00272, chứ không phải 2.00003." (l-i-hay-g-p-s-1-7) - source: 2.00272 at notes.vi.md:84, 2.00003 at notes.vi.md:58
- [x] "Mục 2.5: autograd" (2-5-t-nh-vi-ph-n-t-ng panel) - source: 2.5 at notes.vi.md:98
- [x] "Mục 2.5 là tính vi phân tự động, hay autograd." (2-5-t-nh-vi-ph-n-t-ng-1) - source: 2.5 at notes.vi.md:98
- [x] "Ở đây x là 0, 1, 2, 3." (2-5-t-nh-vi-ph-n-t-ng-7) - source: 0 at notes.vi.md:40, 1 at notes.vi.md:23, 2 at notes.vi.md:3, 3 at notes.vi.md:50
- [x] "y bằng 2 nhân tích vô hướng của x với chính nó." (2-5-t-nh-vi-ph-n-t-ng-10) - source: 2 at notes.vi.md:3
- [x] "Tức là 2 nhân 0 cộng 1 cộng 4 cộng 9, bằng 28." (2-5-t-nh-vi-ph-n-t-ng-11) - source: 2 at notes.vi.md:3, 0 at notes.vi.md:40, 1 at notes.vi.md:23, 4 at notes.vi.md:7, 9 at notes.vi.md:119, 28 at notes.vi.md:113
- [x] "Sau backward, x chấm grad là 0, 4, 8, 12." (2-5-t-nh-vi-ph-n-t-ng-13) - source: 0 at notes.vi.md:176, 4 at notes.vi.md:115, 8 at notes.vi.md:115, 12 at notes.vi.md:115
- [x] "Tính tay, gradient của 2 x chuyển vị x là 4 x." (2-5-t-nh-vi-ph-n-t-ng-14) - source: 2 at notes.vi.md:6, 4 at notes.vi.md:46
- [x] "Với y bằng tổng của x, gradient toàn là số 1." (t-l-i-vector-v-detach-2) - source: 1 at notes.vi.md:119
- [x] "Nên ta truyền một vector toàn số 1, giống như lấy tổng của y trước." (t-l-i-vector-v-detach-5) - source: 1 at notes.vi.md:132
- [x] "Gradient là 0, 2, 4, 6: tức là 2 x." (t-l-i-vector-v-detach-6) - source: 0 at notes.vi.md:119, 2 at notes.vi.md:6, 4 at notes.vi.md:119, 6 at notes.vi.md:24
- [x] "z là u nhân x. Nên gradient của z chỉ là u, không phải 3 x bình phương." (t-l-i-vector-v-detach-9) - source: 3 at notes.vi.md:180
- [x] "Còn y vẫn giữ đồ thị của nó: gradient của nó vẫn là 2 x." (t-l-i-vector-v-detach-11) - source: 2 at notes.vi.md:6
- [x] "Hàm này nhân đôi b cho tới khi chuẩn của nó đạt 1000, rồi chọn một nhánh." (lu-ng-i-u-khi-n-v-l-i-s-2) - source: 1000 at notes.vi.md:157
- [x] "Gradient in ra 0, 8, 16, 24: gấp đôi giá trị đúng." (lu-ng-i-u-khi-n-v-l-i-s-8) - source: 0 at notes.vi.md:119, 8 at notes.vi.md:170, 16 at notes.vi.md:170, 24 at notes.vi.md:170
- [x] "Mục 2.6: xác suất" (2-6-tung-ng-xu panel) - source: 2.6 at notes.vi.md:21
- [x] "Mục 2.6 là xác suất và thống kê." (2-6-tung-ng-xu-1) - source: 2.6 at notes.vi.md:21
- [x] "100 lần tung, theo hai cách" (2-6-tung-ng-xu panel) - source: 100 at notes.vi.md:244
- [x] "Với Python thường, 100 lần tung cho 50 mặt ngửa và 50 mặt sấp." (2-6-tung-ng-xu-5) - source: 100 at notes.vi.md:199, 50 at notes.vi.md:205
- [x] "Hàm Multinomial của PyTorch làm việc đó trong một lệnh: 51 và 49." (2-6-tung-ng-xu-6) - source: 51 at notes.vi.md:208, 49 at notes.vi.md:208
- [x] "Chia cho 100 ta được tần suất." (2-6-tung-ng-xu-7) - source: 100 at notes.vi.md:214
- [x] "Một lần chạy cho 0.45 và 0.55." (2-6-tung-ng-xu-8) - source: 0.45 at notes.vi.md:214, 0.55 at notes.vi.md:214
- [x] "Với 10000 lần tung, tần suất là 0.4999 và 0.5001." (2-6-tung-ng-xu-9) - source: 10000 at notes.vi.md:215, 0.4999 at notes.vi.md:215, 0.5001 at notes.vi.md:215
- [x] "Gần giá trị thật, 0.5, hơn nhiều." (2-6-tung-ng-xu-10) - source: 0.5 at notes.vi.md:215
- [x] "Ước lượng dần qua 10000 lần tung" (2-6-tung-ng-xu panel) - source: 10000 at notes.vi.md:215
- [x] "Sau đó sách tung một đồng xu 10000 lần, và vẽ ước lượng sau mỗi lần." (2-6-tung-ng-xu-11) - source: 10000 at notes.vi.md:217
- [x] "Rồi chúng nằm sát đường đứt nét ở 0.5." (2-6-tung-ng-xu-13) - source: 0.5 at notes.vi.md:203
- [x] "Bệnh có tỉ lệ 0.0015 trong dân số." (nh-l-bayes-7) - source: 0.0015 at notes.vi.md:231
- [x] "Nhưng nó báo nhầm dương tính với 1% người khỏe." (nh-l-bayes-9) - source: 1 at notes.vi.md:23
- [x] "Khả năng xét nghiệm dương tính là 0.011485." (nh-l-bayes-10) - source: 0.011485 at notes.vi.md:232
- [x] "Nên sau một lần dương tính, khả năng bị bệnh chỉ là 0.1306." (nh-l-bayes-11) - source: 0.1306 at notes.vi.md:232
- [x] "Nó phát hiện 0.98 số người bệnh, và báo nhầm với tỉ lệ 0.03." (nh-l-bayes-14) - source: 0.98 at notes.vi.md:233, 0.03 at notes.vi.md:90
- [x] "Nếu cả hai lần đều dương tính, khả năng bị bệnh là 0.8307." (nh-l-bayes-15) - source: 0.8307 at notes.vi.md:234
- [x] "Một khoản đầu tư mất trắng với xác suất 0.5, gấp 2 với 0.4, và gấp 10 với 0.1." (k-v-ng-v-l-i-s-3-3) - source: 0.5 at notes.vi.md:236, 2 at notes.vi.md:236, 0.4 at notes.vi.md:237, 10 at notes.vi.md:52, 0.1 at notes.vi.md:54
- [x] "Số tiền thu về kỳ vọng là 1.8 lần vốn." (k-v-ng-v-l-i-s-3-4) - source: 1.8 at notes.vi.md:237
- [x] "Nó in ra 8.36." (k-v-ng-v-l-i-s-3-6) - source: 8.36 at notes.vi.md:238
- [x] "Căn bậc hai của nó, độ lệch chuẩn, là 2.8914." (k-v-ng-v-l-i-s-3-7) - source: 2.8914 at notes.vi.md:238
- [x] "Tôi lặp lại mỗi thí nghiệm 1000 lần." (k-v-ng-v-l-i-s-3-10) - source: 1000 at notes.vi.md:242
- [x] "Với 10 lần tung, tỉ lệ mặt ngửa trải từ 0 đến tận 1." (k-v-ng-v-l-i-s-3-11) - source: 10 at notes.vi.md:243, 0 at notes.vi.md:243, 1 at notes.vi.md:243
- [x] "Với 100 lần tung, từ 0.330 đến 0.680." (k-v-ng-v-l-i-s-3-12) - source: 100 at notes.vi.md:199, 0.330 at notes.vi.md:243, 0.680 at notes.vi.md:243
- [x] "Với 10000 lần tung, chỉ từ 0.483 đến 0.516." (k-v-ng-v-l-i-s-3-13) - source: 10000 at notes.vi.md:215, 0.483 at notes.vi.md:244, 0.516 at notes.vi.md:244
- [x] "Mục 2.7: tra tài liệu" (2-7-t-i-li-u panel) - source: 2.7 at notes.vi.md:6
- [x] "Mục 2.7 ngắn thôi: cách tra cứu." (2-7-t-i-li-u-1) - source: 2.7 at notes.vi.md:6
- [x] "Hàm trả về một tensor chứa toàn giá trị 1." (2-7-t-i-li-u-8) - source: 1 at notes.vi.md:78
- [x] "Trong 120 tên của torch distributions, 110 tên không bắt đầu bằng dấu gạch dưới." (2-7-t-i-li-u-10) - source: 120 at notes.vi.md:287, 110 at notes.vi.md:288
- [x] "Và hãy đọc tài liệu đúng phiên bản đã cài: ở đây là torch 2.0.0." (2-7-t-i-li-u-11) - source: 2.0 at notes.vi.md:289
- [x] "Câu 1" (t-ki-m-tra-v-t-m-t-t panel) - source: 1 at notes.vi.md:23
- [x] "x = [0, 1, 2, 3]" (t-ki-m-tra-v-t-m-t-t panel) - source: 0 at notes.vi.md:40, 1 at notes.vi.md:23, 2 at notes.vi.md:3, 3 at notes.vi.md:50
- [x] "y = 2 * torch.dot(x, x)" (t-ki-m-tra-v-t-m-t-t panel) - source: 2 at notes.vi.md:113
- [x] "x là 0, 1, 2, 3, và y là 2 nhân x chấm x." (t-ki-m-tra-v-t-m-t-t-4) - source: 0 at notes.vi.md:40, 1 at notes.vi.md:23, 2 at notes.vi.md:3, 3 at notes.vi.md:50
- [x] "Đáp án: 4 x, tức là 0, 4, 8, 12." (t-ki-m-tra-v-t-m-t-t-6) - source: 4 at notes.vi.md:7, 0 at notes.vi.md:40, 8 at notes.vi.md:24, 12 at notes.vi.md:83
- [x] "Câu 2" (t-ki-m-tra-v-t-m-t-t panel) - source: 2 at notes.vi.md:3
- [x] "Câu 3" (t-ki-m-tra-v-t-m-t-t panel) - source: 3 at notes.vi.md:50
- [x] "Tỉ lệ báo nhầm là 1%" (t-ki-m-tra-v-t-m-t-t panel) - source: 1 at notes.vi.md:23
- [x] "Vì sao P(bệnh khi dương tính) chỉ là 0.1306?" (t-ki-m-tra-v-t-m-t-t panel) - source: 0.1306 at notes.vi.md:252
- [x] "Tóm tắt bài 2." (t-ki-m-tra-v-t-m-t-t-15) - source: 2 at notes.vi.md:3
- [x] "Bài sau: bài 3" (t-ki-m-tra-v-t-m-t-t panel) - source: 3 at notes.vi.md:176
- [x] "3.1 Hồi quy tuyến tính" (t-ki-m-tra-v-t-m-t-t panel) - source: 3.1 at notes.vi.md:311
- [x] "3.2 Thiết kế hướng đối tượng" (t-ki-m-tra-v-t-m-t-t panel) - source: 3.2 at notes.vi.md:311
- [x] "3.3 Dữ liệu hồi quy tổng hợp" (t-ki-m-tra-v-t-m-t-t panel) - source: 3.3 at notes.vi.md:311
- [x] "Bài sau, bài 3: mô hình đầu tiên của chúng ta, hồi quy tuyến tính." (t-ki-m-tra-v-t-m-t-t-21) - source: 3 at notes.vi.md:311
- [x] "Hẹn gặp lại ở bài 3." (t-ki-m-tra-v-t-m-t-t-24) - source: 3 at notes.vi.md:50
