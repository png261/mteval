# Bảng đối chiếu tính mới

So MTEval với các công trình gần nhất: nhóm kế thừa gì, công trình đó còn hạn chế gì cho câu hỏi của bài, và MTEval thêm gì. Nguồn đầy đủ nằm ở [`references.bib`](../paper/content/references.bib). Cập nhật ngày 23/12/2026.

Câu hỏi của bài: khi kích thước bộ test cố định, các cách đo độ đủ đã công bố cho kiểm thử biến hình (MT) có xếp hạng bộ test tốt hơn độ phủ nhánh không?

## 1. Theo từng công trình

| Công trình | MTEval kế thừa | Hạn chế đối với câu hỏi này | MTEval làm thêm |
|:---|:---|:---|:---|
| Ba, Jiang, Rigger, *Metamorphic Coverage*, 2026 ([DOI](https://doi.org/10.1145/3832104)) | Cách đo MC, các hệ thống SQLite, DuckDB và Z3, các MR của SQLancer, bộ toán tử đột biến mặc định của Mull | Tương quan chỉ so với độ phủ dòng. Kích thước bộ test chỉ cố định ở một phần thực nghiệm. Artifact không có độ phủ hay kill của từng cặp | Đánh giá lại MC trên chính các DBMS đó với kích thước cố định, so với baseline mạnh hơn là độ phủ nhánh, và công bố dữ liệu từng cặp |
| Cao và cộng sự, QSIC 2013 ([DOI](https://doi.org/10.1109/QSIC.2013.43)) | Sáu khoảng cách thực thi. Lấy BCMD làm đại diện vì đó là khoảng cách tốt nhất của bài gốc | Chấm theo từng MR, không theo bộ test. Không kiểm soát kích thước. Không công bố dữ liệu | Đưa BCMD lên mức bộ test (lấy trung bình qua các cặp) và so với độ phủ nhánh trên 11 hệ thống |
| Fu và cộng sự, 2024 ([DOI](https://doi.org/10.48550/arXiv.2412.20692)) | Tiêu chí k-MR và tham số 3 mà bài gốc khuyên dùng cho độ phủ nhánh | 7 chương trình, lớn nhất 10.068 LOC. Không cố định kích thước. Nhóm không tìm thấy artifact | Tính k-MR trên 8 hệ thống với kích thước cố định. Kết luận chỉ áp dụng cho bộ test rút cặp độc lập theo MR, nơi ít đầu vào nguồn đi với nhiều MR |
| Giramata và cộng sự, AITest 2025 ([DOI](https://doi.org/10.1109/AITest66680.2025.00031)) | Hai trong sáu thành phần đa dạng văn bản của TD | Dùng để xếp thứ tự MR cho mô hình ngôn ngữ, không để đo độ đủ của bộ test | Thử TD như một cách đo độ đủ. Chỉ tính được trên replace, nên không kết luận |
| Feldt và cộng sự, ICST 2016 ([DOI](https://doi.org/10.1109/ICST.2016.33)) | Test Set Diameter (TSDm) | Không dành cho MT | Áp dụng cho bộ test gồm các cặp, trên 6 hệ thống |
| Srinivasan và Kanewala, AITest 2025 ([DOI](https://doi.org/10.1109/AITest66680.2025.00025)) | Ý tưởng so nhiều cách đo trên cùng chương trình | Xếp thứ tự MR, 4 chương trình Java. Không có dữ liệu từng cặp | So ở mức bộ test, cùng đáp án và cùng kích thước |
| Inozemtseva và Holmes, ICSE 2014 ([DOI](https://doi.org/10.1145/2568225.2568271)) | Coi kích thước bộ test là biến gây nhiễu. Mẫu số của mutation score chỉ gồm mutant mà pool kill được | Kiểm thử thông thường trên Java, không có MR | Đo mức gây nhiễu của kích thước trong MT: +0,38 [+0,32; +0,44] với độ phủ nhánh |
| Xu và cộng sự, MR-Scout, 2024 ([DOI](https://doi.org/10.1145/3656340)) | Không dùng trực tiếp | Công bố hơn 11.000 test có mã hóa MR, nhưng không có độ phủ từng bên và kill matrix | Mỗi cặp có đủ MR, độ phủ từng bên và kết quả trên từng mutant |

## 2. Theo từng đóng góp

| Đóng góp của bài | Phần kế thừa | Phần mới | Giới hạn của khẳng định |
|:---|:---|:---|:---|
| Benchmark từng cặp test cho 11 hệ thống C/C++ | Chương trình SIR, grep, các DBMS và Z3, công cụ Mull và gcov | Kết hợp trên cùng một cặp: nhãn MR, độ phủ từng bên, kill matrix tách riêng crash và timeout | "Đầu tiên" theo hiểu biết của nhóm và theo các artifact nhóm đã mở |
| So năm cách đo với độ phủ nhánh trên cùng đáp án | Cả năm cách đo, Kendall τ_b, hiệu chỉnh Holm | Phép so đầu tiên mà nhóm biết ở mức bộ test với kích thước cố định. Không cách đo nào tốt hơn một cách đáng tin, MC chưa kết luận được | Đáp án là mutant. 11 hệ thống chưa đủ cho MC |
| Đo ảnh hưởng của giao thức đánh giá, đề xuất năm bước | Kết quả của Inozemtseva và Holmes về kích thước | Số đo cụ thể cho MT: kích thước, gộp tổ hợp MR, tỷ lệ MR, số MR | Chỉ ảnh hưởng của kích thước là chắc chắn. Khi gộp tổ hợp MR, CI của BCMD không chứa 0 nhưng chưa hiệu chỉnh (Holm trên 19 mức thay đổi: p = 0,32), của MC chứa 0; kết quả gộp là thăm dò |
| Kiểm tra với lỗi không phải mutant | Lỗi cài sẵn của SIR, lỗi thật của SQLite | Báo kết quả của cùng các cách đo trên lỗi cài sẵn, và việc các MR của SQLancer chỉ phát hiện 1/83 lỗi thật | Kiểm tra thêm sau khi có kết quả chính, dữ liệu ít |

Bài không đề xuất cách đo mới và không chứng minh định lý mới.

## 3. Nhóm đã kiểm tra tính mới thế nào

Ngày 20/12/2026 nhóm tìm trên OpenAlex và arXiv, được 95 kết quả khác nhau. Không có bài nào so ít nhất hai tiêu chí độ đủ cho MT trên cùng các cặp test với kích thước bộ test cố định. Truy vấn ở [`README.md`](README.md), quyết định cho từng bài ở [`literature_search_2026-12-20.csv`](literature_search_2026-12-20.csv). Ngày 24/12/2026 nhóm lặp lại truy vấn trên IEEE Xplore (22 kết quả, đều đã có trong 95 bài) và ACM Digital Library (25 kết quả, 7 bài mới); 7 bài mới cũng không đạt tiêu chí ([`literature_search_2026-12-24.csv`](literature_search_2026-12-24.csv)).

Ba giới hạn: việc tìm được làm sau khi khẳng định về tính mới đã được viết; nhóm chưa tìm trên Scopus (không có quyền truy cập), Web of Science và Google Scholar; và 45 trong 95 bài bị loại chỉ qua tiêu đề. Bảy bài gần chủ đề trước đây chỉ xét theo tiêu đề đã được đọc tóm tắt ngày 23/12/2026 (một bài đọc toàn văn bản preprint); không bài nào đạt tiêu chí. Bài gần nhất là Srinivasan và Kanewala (xếp thứ tự MR theo độ đa dạng dữ liệu): bài này so các cách xếp thứ tự MR ở cùng số MR, không so tiêu chí độ đủ trên cùng các cặp test.
