# Thiết bị phản ứng dòng đẩy, bộ trộn và bộ chia dòng trong process-sim-lab (tập 2)

39 scenes, 2961 words (about 19.7 min at 150 words per minute).

## Mở đầu

**Narrator** (intro): Xin chào các bạn, chào mừng trở lại với series process-sim-lab từ con số không. Đây là tập hai của series. Lần trước chúng ta đã xây bình phản ứng khuấy trộn liên tục. Hôm nay chúng ta mở thêm ba khối nữa trong cùng bộ mã. Khối thứ nhất là thiết bị phản ứng dòng đẩy. Trong tiếng Anh, nó được viết tắt là pê ép e, theo từng chữ cái. Hai khối còn lại nhỏ thôi, nhưng ở đâu cũng gặp: bộ trộn và bộ chia dòng. Cả ba khối được thêm trong cùng một pull request, với mười tám bài kiểm thử. Cuối video, bạn sẽ hiểu vì sao một cái ống lại thắng một cái bình. Bạn cũng sẽ biết cách kiểm tra bộ trộn và bộ chia dòng.

**Guest** (ask-look): Vậy thiết bị phản ứng dòng đẩy trông như thế nào hả anh?

## Cái ống

**Narrator** (tube): Hãy hình dung một cái ống dài thay cho cái bình. Dòng chất lỏng đi vào ở một đầu và đi ra ở đầu kia. Không có cánh khuấy nào cả. Mỗi lát chất lỏng mỏng di chuyển dọc ống như một pít tông. Nó không trộn với lát phía trước, cũng không trộn với lát phía sau. Trong khi lát đó di chuyển, phản ứng biến chất A thành sản phẩm. Vì vậy lượng chất A giảm dần dọc theo ống. Trong hình, màu xanh đậm ở cửa vào nhạt dần về phía cửa ra.

**Narrator** (plug): Đây là điều ngược lại với khuấy trộn hoàn toàn. Trong bình khuấy, một giọt nguyên liệu mới bị pha loãng ngay lập tức. Nó rơi vào khối chất lỏng đã phản ứng gần hết. Còn trong ống, mỗi lát bắt đầu với nồng độ đầy đủ của dòng vào. Nó phản ứng nhanh ở gần cửa vào, nơi nồng độ A còn cao. Nó phản ứng chậm dần ở gần cửa ra, nơi chất A chỉ còn ít. Mỗi lát nằm trong ống đúng cùng một khoảng thời gian. Khoảng thời gian đó vẫn là tau, tức thể tích chia cho lưu lượng.

**Guest** (ask-assume): Mô hình cái ống có dùng cùng các giả thiết như cái bình không anh?

## Giả thiết

**Narrator** (assumptions): Gần như giống hệt. Trạng thái dừng, và nhiệt độ cố định. Lưu lượng thể tích không đổi, vì khối lượng riêng của chất lỏng không đổi. Chỉ có một phản ứng từ A sang B, và nó không chạy ngược lại. Mỗi mol A phản ứng tạo ra đúng một mol sản phẩm. Tốc độ phản ứng là bậc một, bằng k nhân với nồng độ. Và có thêm một giả thiết mới, đó là dòng đẩy lý tưởng. Không có trộn lẫn dọc theo ống, và không có chênh lệch theo mặt cắt ngang của ống.

## Cân bằng mol

**Narrator** (balance): Cái bình chỉ cần một phương trình cân bằng cho toàn bộ thể tích. Cái ống thì cần cân bằng trên một lát mỏng, có thể tích là đê vê. Lượng đi vào lát bằng lượng đi ra, cộng với lượng phản ứng bên trong lát. Vì vậy, đạo hàm của ép A theo thể tích bằng âm k nhân xê A, tức nồng độ. Nồng độ vẫn bằng ép A chia cho lưu lượng. Tách biến, rồi lấy tích phân từ cửa vào tới cửa ra. Ta được ép A bằng ép A không, nhân với e mũ âm k tau.

**Guest** (ask-conversion): Còn độ chuyển hoá thì sao anh?

**Narrator** (conversion): Độ chuyển hoá bằng một trừ e mũ âm k tau. Số Damkohler vẫn là k nhân tau, giống hệt như với cái bình. Vậy một lần nữa, độ chuyển hoá chỉ phụ thuộc vào số Damkohler. Chỉ có hình dạng đường cong là khác. Với cái bình, độ chuyển hoá là Da chia cho một cộng Da. Với cái ống, nó là một trừ e mũ âm Da.

**Narrator** (halflife): Bài kiểm thử đầu tiên chọn một trường hợp bạn có thể nhẩm trong đầu. Nó đặt k tau bằng logarit tự nhiên của hai. Khi đó e mũ âm k tau bằng một nửa, nên độ chuyển hoá cũng bằng một nửa. Bài kiểm thử dùng thể tích một mét khối. Lưu lượng là không phẩy không một mét khối trên giây. Vậy tau bằng một trăm giây. Dòng vào có mười mol chất A mỗi giây. Năm mol mỗi giây đi ra mà chưa phản ứng. Năm mol còn lại đã chuyển thành sản phẩm.

## Mã nguồn

**Narrator** (code-func): Đây là hàm isothermal pfr first order. Hãy đặt nó cạnh hàm của cái bình trong tập một. Gần như là cùng một đoạn mã. Tau bằng thể tích chia cho lưu lượng. Số Damkohler bằng hằng số tốc độ nhân với tau. Chỉ có dòng tính độ chuyển hoá là thay đổi. Phần còn lại là cùng một cách ghi sổ. Lượng đã phản ứng được trừ khỏi chất A, và cộng vào sản phẩm. Dòng ra giữ nguyên nhiệt độ và áp suất của dòng vào. Kết quả vẫn có bốn trường như cũ. Đó là dòng ra, độ chuyển hoá, thời gian lưu và số Damkohler.

**Guest** (ask-expm1): Sao dòng đó lại gọi hàm e x p m một, mà không viết một trừ e x p cho gọn hả anh?

**Narrator** (expm1): Vì sai số làm tròn. Khi số Damkohler rất nhỏ, e mũ âm Da rất gần với một. Lấy hai số gần bằng nhau trừ cho nhau sẽ làm mất gần hết các chữ số có nghĩa. Ví dụ, lấy số Damkohler bằng mười mũ âm mười hai. Công thức thông thường sai khoảng hai phần một trăm nghìn. Hàm e x p m một tính trực tiếp e mũ x trừ một. Vì vậy nó giữ được đủ độ chính xác. Một bài kiểm thử kiểm tra trường hợp này tới mười một chữ số thập phân.

**Narrator** (checks): Trước tất cả những bước đó, hàm kiểm tra đầu vào, giống hệt như cái bình. Hằng số tốc độ phải lớn hơn hoặc bằng không. Thể tích và lưu lượng phải lớn hơn không. Chất phản ứng phải có trong dòng vào. Và sản phẩm phải là một cấu tử khác. Mỗi đầu vào sai đều báo lỗi value error, với thông báo rõ ràng. Một bài kiểm thử đưa vào cả năm trường hợp sai đó.

## Ống và bình

**Guest** (ask-compare): Mình chạy cái ống với đúng các con số của cái bình trong tập một được không anh?

**Narrator** (example): Được, và đó là cách tốt nhất để so sánh hai thiết bị. Dòng vào vẫn có mười mol chất A mỗi giây, và năm mươi mol nước mỗi giây. Nhiệt độ là ba trăm ba mươi độ Kelvin. Hằng số tốc độ là không phẩy không một trên giây. Thể tích là hai mét khối. Lưu lượng thể tích là không phẩy không không bốn mét khối trên giây. Chúng ta gọi cả hai hàm với đúng cùng các đối số đó.

**Narrator** (example-numbers): Tau bằng năm trăm giây, và số Damkohler bằng năm, như lần trước. Cái bình chuyển hoá được năm phần sáu, khoảng tám mươi ba phẩy ba phần trăm. Cái ống chuyển hoá được khoảng chín mươi chín phẩy ba phần trăm. Bây giờ hãy nhìn lượng chất A còn lại. Cái bình để lọt một phẩy sáu bảy mol mỗi giây. Cái ống chỉ để lọt không phẩy không sáu bảy mol mỗi giây. Tức là lượng A chưa phản ứng ít hơn khoảng hai mươi lăm lần, với cùng một thể tích.

**Narrator** (profile): Biểu đồ này cho thấy lý do. Nó theo dõi phần chất A còn lại, từ cửa vào tới cửa ra. Trong cái ống, đường cong giảm đều. Nó còn không phẩy không không sáu bảy ở cửa ra. Trong cái bình, toàn bộ thể tích nằm ở một giá trị duy nhất, là một phần sáu. Tốc độ phản ứng bằng k nhân với nồng độ. Vì vậy cái bình chạy cả thể tích của nó ở tốc độ thấp của cửa ra. Cái ống chạy phần lớn thể tích ở nồng độ cao hơn, nên tốc độ phản ứng cũng cao hơn.

## Tính kích thước

**Guest** (ask-size): Trong tập một, cái bình cần ba phẩy sáu mét khối để đạt chín mươi phần trăm. Còn cái ống thì cần bao nhiêu anh?

**Narrator** (sizing): Lại đảo ngược công thức. Một trừ ích bằng e mũ âm Da. Vậy số Damkohler bằng âm logarit tự nhiên của một trừ ích. Với chín mươi phần trăm, đó là logarit tự nhiên của mười, khoảng hai phẩy ba không. Với k bằng không phẩy không một trên giây, tau khoảng hai trăm ba mươi giây. Với cùng lưu lượng như trước, thể tích khoảng không phẩy chín hai mét khối. Pull request có một bài kiểm thử cho mục tiêu này. Bài đó dùng lưu lượng lớn hơn, là không phẩy không một. Khi đó ống cần hai phẩy ba không mét khối. Bài kiểm thử so độ chuyển hoá chín mươi phần trăm tới chín chữ số thập phân.

**Narrator** (sizing-compare): Đây là hai thiết bị đặt cạnh nhau. Với chín mươi phần trăm, cái bình cần ba phẩy sáu mét khối. Cái ống chỉ cần khoảng không phẩy chín hai. Tức là nhỏ hơn khoảng ba phẩy chín lần. Với chín mươi chín phần trăm, cái bình cần ba mươi chín phẩy sáu mét khối. Cái ống chỉ cần khoảng một phẩy tám bốn. Lúc này cái bình lớn hơn khoảng hai mươi mốt rưỡi lần. Mục tiêu càng cao, cái ống càng thắng xa.

## Bình nối tiếp

**Guest** (ask-series): Tập một có nói nhiều bình nối tiếp sẽ tiến gần tới cái ống. Mã nguồn có kiểm tra điều đó thật không anh?

**Narrator** (series): Có, trong một bài kiểm thử của thiết bị dòng đẩy. Bài đó dùng tổng số Damkohler bằng hai. Một bình chuyển hoá được hai phần ba. Cái ống chuyển hoá được khoảng tám mươi sáu phẩy năm phần trăm. Bây giờ chia cùng thể tích đó thành N bình bằng nhau. Hai bình cho bảy mươi lăm phần trăm. Ba bình cho bảy mươi tám phẩy bốn. Mười bình cho khoảng tám mươi ba phẩy tám. Một trăm bình cho khoảng tám mươi sáu phẩy hai. Các cột leo dần tới đường gạch của cái ống. Nhưng chúng không bao giờ vượt qua đường đó.

**Narrator** (series-test): Đây là bài kiểm thử đó. Đầu tiên nó kiểm tra hai thiết bị đơn lẻ, tới mười hai và chín chữ số thập phân. Sau đó nó gọi nối tiếp hàm của cái bình hai nghìn lần. Mỗi bình nhận một phần hai nghìn của thể tích. Dòng ra của bình này là dòng vào của bình sau. Sau hai nghìn bình, độ chuyển hoá vẫn thấp hơn cái ống. Nhưng nó cách cái ống không quá hai nhân mười mũ âm bốn. Khi tôi chạy thử, khoảng cách là một phẩy ba lăm nhân mười mũ âm bốn. Một công thức ước lượng nhanh cũng cho đúng con số đó. Đó là Da bình phương, nhân e mũ âm Da, chia cho hai lần số bình.

## Bộ trộn

**Guest** (ask-mixer): Giờ tới bộ trộn. Ngoài việc cộng các con số, nó còn gì nữa không anh?

**Narrator** (mixer): Chủ yếu là cộng, và đó chính là điều quan trọng. Bài kiểm thử gộp hai dòng. Dòng thứ nhất có hai mol chất A mỗi giây và một mol chất B, ở áp suất ba bar. Dòng thứ hai có ba mol chất A và bốn mol chất C, ở áp suất hai bar. Ở dòng ra, A là năm mol, B là một mol và C là bốn mol. Tổng cộng là mười mol mỗi giây, nên phần mol của A đúng bằng một nửa. Áp suất dòng ra là hai bar, tức là áp suất thấp hơn trong hai dòng.

**Narrator** (mixer-code): Trong mã nguồn, một vòng lặp cộng lưu lượng của từng cấu tử vào một từ điển. Cấu tử chỉ có trong một dòng vào thì đi thẳng qua. Áp suất dòng ra là giá trị nhỏ nhất trong các áp suất dòng vào. Tại sao lại là nhỏ nhất? Nếu không có bơm hay máy nén, các dòng chỉ gặp nhau được ở áp suất thấp nhất. Bộ trộn không có bơm bên trong. Vì vậy nó lấy áp suất thấp nhất.

**Narrator** (mixer-temp): Nhiệt độ mới là phần khó. Thư viện chưa có nhiệt dung, nên chưa thể làm cân bằng năng lượng. Bộ trộn không tự đoán. Nếu mọi dòng vào cùng một nhiệt độ, dòng ra lấy đúng nhiệt độ đó. Nếu chúng khác nhau, bạn phải tự đưa vào nhiệt độ dòng ra. Nếu không, hàm báo lỗi value error. Trong bài kiểm thử, nước nóng ở ba trăm sáu mươi độ Kelvin gặp nước lạnh. Nước lạnh ở ba trăm độ Kelvin. Khi không nêu nhiệt độ, lời gọi hàm thất bại. Khi nêu ba trăm ba mươi độ Kelvin, hàm trả về hai mol nước mỗi giây ở nhiệt độ đó.

## Bộ chia dòng

**Guest** (ask-splitter): Còn bộ chia dòng thì sao anh? Nghe như bộ trộn chạy ngược lại.

**Narrator** (splitter): Gần đúng như vậy. Bộ chia dòng tách một dòng thành nhiều dòng theo tỉ lệ. Dòng vào của bài kiểm thử có sáu mol A và bốn mol B mỗi giây. Một phần tư đi ra dòng xả, và ba phần tư đi vào dòng hồi lưu. Dòng xả nhận một phẩy năm mol A và một mol B mỗi giây. Dòng hồi lưu nhận bốn phẩy năm mol A và ba mol B mỗi giây. Mọi dòng ra đều giữ thành phần của dòng vào. Ở đây chất A chiếm sáu mươi phần trăm trong mỗi dòng ra, giống hệt dòng vào. Nhiệt độ và áp suất cũng giữ nguyên.

**Narrator** (splitter-code): Ở đây phần kiểm tra quan trọng hơn phần tính toán. Mỗi tỉ lệ phải nằm trong khoảng từ không tới một. Tổng các tỉ lệ phải bằng một, sai lệch không quá mười mũ âm chín. Vì vậy cặp không phẩy năm và không phẩy sáu bị từ chối, vì tổng là một phẩy một. Cặp không phẩy năm và không phẩy bốn cũng bị từ chối. Ngay cả một giá trị không phải là số cũng không qua được bước kiểm tra khoảng. Sau khi kiểm tra xong, mỗi dòng ra bằng lưu lượng dòng vào nhân với tỉ lệ của nó.

**Narrator** (roundtrip): Một bài kiểm thử khép vòng lại. Nó chia dòng vào thành ba dòng ra. Các tỉ lệ là không phẩy một, không phẩy ba và không phẩy sáu. Rồi nó trộn ba dòng ra đó lại với nhau. Kết quả lại có sáu mol A và bốn mol B, tổng cộng mười mol mỗi giây. Chia rồi trộn lại thì được đúng dòng ban đầu. Đó là một phép cân bằng mol mà bạn nhìn thấy được.

## Ghép các khối

**Guest** (ask-together): Em có thể tự nối các khối này với nhau không anh?

**Narrator** (chain): Được, mỗi khối nhận vào các dòng và trả về các dòng. Đây là một chuỗi nhỏ tôi đã chạy cho video này. Hai dòng vào gặp nhau ở bộ trộn. Một dòng có sáu mol A và hai mươi mol nước. Dòng kia có bốn mol A và ba mươi mol nước. Bộ trộn cho ra đúng dòng vào của ví dụ, mười mol A và năm mươi mol nước. Áp suất của nó là áp suất thấp hơn, một phẩy năm bar. Cái ống lúc nãy chuyển hoá chín mươi chín phẩy ba phần trăm. Sau đó bộ chia dòng đưa một phần tư dòng ra vào dòng xả. Mỗi dòng trong chuỗi này là kết quả của đúng một lời gọi hàm.

**Narrator** (flowsheet): Các tuần sau xây tiếp trên ba khối này. Trong sơ đồ công nghệ, tên loại khối của chúng là pfr, mixer và splitter. Bộ trộn có một hoặc nhiều dòng vào, và bộ chia có một dòng ra cho mỗi tỉ lệ. Tầng agent cung cấp cả ba khối làm công cụ cho trợ lý AI. Trong phần tính kích thước, thiết bị dòng đẩy báo thể tích và thời gian lưu. Bộ trộn và bộ chia thì không có gì để tính kích thước. Chúng ta sẽ tới sơ đồ có dòng hồi lưu ở tập năm.

## Giới hạn và tóm tắt

**Guest** (ask-limits): Vậy các khối này không làm được gì hả anh?

**Narrator** (limits): Chúng được giữ đơn giản có chủ đích. Không có cân bằng năng lượng, nên bộ trộn cần bạn đưa vào nhiệt độ dòng ra. Cái ống chỉ xử lý một phản ứng bậc một ở một nhiệt độ. Dòng ra giữ nguyên áp suất của dòng vào, nên không có tổn thất áp suất dọc ống. Và ống thật luôn có một chút trộn lẫn dọc theo chiều dài. Mô hình này bỏ qua điều đó. Với những trường hợp đó, bạn cần một mô hình lớn hơn. Nhưng để học, vài dòng mã này đã rất hữu ích. Chúng cũng giúp kiểm tra nhanh một thiết kế bằng tay.

**Narrator** (recap): Chúng ta tóm tắt lại. Thiết bị dòng đẩy có độ chuyển hoá bằng một trừ e mũ âm Da. Ở cùng số Damkohler, nó thắng bình khuấy trộn. Mục tiêu càng cao, khoảng cách càng lớn. Nhiều bình nối tiếp thu hẹp khoảng cách đó. Mã nguồn kiểm tra điều này với hai nghìn bình. Bộ trộn cộng các dòng và lấy áp suất thấp nhất. Bộ chia dòng giữ nguyên thành phần, và tổng các tỉ lệ phải bằng một.

**Narrator** (outro): Mã nguồn và mười tám bài kiểm thử đều được mở công khai. Chúng nằm trong kho process-sim-lab trên GitHub. Bạn hãy thử chạy ví dụ với thể tích một mét khối. Hãy đoán cả hai độ chuyển hoá trước khi chạy. Tuần sau, ở tập ba, chúng ta sẽ tách pha lỏng và pha hơi trong một bình tách pha. Cảm ơn các bạn đã xem.
