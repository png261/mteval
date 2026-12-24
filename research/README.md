# Đề xuất nghiên cứu tiếp theo

Phương án phát triển MTEval sau học phần. Đây là kế hoạch dự kiến. Những phần chưa có kết quả đều được ghi là dự kiến.

## 1. Kết quả có thể kế thừa

- Bộ dữ liệu công khai gồm 11 hệ thống C/C++, 49.604 cặp test hợp lệ và 44.403 mutant ([Zenodo](https://doi.org/10.5281/zenodo.24424157)).
- Framework `mteval`: thêm một cách đo mới là viết một lớp Python, phần lấy mẫu, chấm điểm và thống kê dùng lại được.
- Giao thức đánh giá năm bước, rút ra từ việc đo ảnh hưởng của kích thước bộ test (+0,38 [+0,32; +0,44]).
- Kết quả về năm cách đo đã công bố: chưa có cách đo nào tốt hơn độ phủ nhánh một cách đáng tin.

## 2. Hạn chế cần giải quyết

1. **Ít hệ thống.** Lợi thế trung bình của MC là +0,05 [-0,08; +0,17], chưa kết luận được.
2. **Đáp án là mutant.** Lỗi cài sẵn chỉ có ở chương trình nhỏ, và các cặp test chỉ phát hiện 1/83 lỗi thật của SQLite.
3. **Chưa giải thích được khác biệt giữa các hệ thống.** Δτ của MC trải từ -0,28 đến +0,45. Ba đặc điểm đã thử đều không dự báo được.
4. **MR kém đa dạng.** Bảy chương trình SIR dùng MR từ cùng một bài, các DBMS đều dùng MR của SQLancer.

## 3. Bài toán và câu hỏi nghiên cứu

Bài toán: cho một hệ thống và một tập MR, chọn cách đo độ đủ phù hợp trước khi chạy mutation testing.

- **RQ A.** Khi có đủ hệ thống, lợi thế trung bình của MC so với độ phủ nhánh có đạt 0,10 không?
- **RQ B.** Kết hợp MC với độ phủ nhánh có xếp hạng bộ test tốt hơn từng cách đo riêng lẻ trên hệ thống chưa thấy không?
- **RQ C.** Thứ hạng của các cách đo trên mutant có giữ được trên lỗi thật không?

## 4. Phương pháp dự kiến

**Mô hình phân cấp cho RQ A.** Với hệ thống s thuộc nhóm g(s), chẳng hạn DBMS, SMT solver, trình biên dịch:

```
Δτ_s = μ + a_g(s) + β·x_s + u_s + e_s,   a_g ~ N(0, ω²),  u_s ~ N(0, σ²),  e_s ~ N(0, v_s)
```

Trong đó μ là lợi thế trung bình, x_s là đặc điểm của hệ thống, còn v_s là phương sai do lấy mẫu bộ test, ước lượng bằng bootstrap. Mô hình này xử lý được việc các hệ thống cùng nhóm giống nhau, điều mà trung bình đơn giản hiện nay bỏ qua.

**Cỡ mẫu.** Số hệ thống cần để thấy lợi thế δ với lực 80% ở mức 5%, theo xấp xỉ chuẩn:

```
n ≈ (1,96 + 0,84)² · σ² / δ²
```

Với độ lệch chuẩn quan sát được 0,188, cần khoảng 133 hệ thống cho δ = 0,046 (lợi thế hiện tại của MC), nhưng chỉ khoảng 28 hệ thống cho δ = 0,10. Vì vậy mục tiêu hợp lý là khoảng 30 hệ thống và câu hỏi "MC có hơn từ 0,10 trở lên không", thay vì chạy đủ 133 hệ thống.

**Cách đo kết hợp cho RQ B.** Điểm của bộ test T:

```
S_w(T) = w · Cov_branch(T) + (1 - w) · MC(T)
```

Hai thành phần được chuẩn hóa theo thứ hạng trong cùng hệ thống. Trọng số w chọn trên các hệ thống còn lại rồi chấm trên hệ thống để riêng (leave-one-system-out), để tránh chọn và đánh giá trên cùng dữ liệu. Cách đo kết hợp bị bác bỏ nếu CI 95% của mức hơn so với độ phủ nhánh chứa 0.

Khác với bài hiện tại, các quy tắc kết luận sẽ được ghi và công bố trước khi chạy.

## 5. Thực nghiệm cần bổ sung

| Việc | Mục đích | Ghi chú |
|:---|:---|:---|
| Thêm khoảng 20 hệ thống, ưu tiên trình biên dịch, thư viện số và công cụ dòng lệnh cỡ vừa | RQ A, RQ B | Tốn máy nhất. Riêng CVC4 ước khoảng 2.800 giờ chạy trên một tiến trình, nên cần lấy mẫu mutant |
| Thêm MR ngoài SQLancer và ngoài bộ MR của SIR | RQ A, RQ C | Cần kiểm tra cặp hợp lệ trên chương trình gốc |
| Thu thập lỗi thật mà MR phát hiện được | RQ C | Chọn lỗi có sẵn ca tái hiện, đếm số lỗi phát hiện được trước khi chấm cách đo |
| Tìm thêm mutant tương đương ngoài 230 mutant đã tìm được | Biết rõ hơn vì sao nhiều mutant không bị kill | Cách so code đã tối ưu chỉ tìm được một phần, cần kiểm tra bằng tay hoặc công cụ khác |
| Đo lại với các cách đo đa dạng văn bản đầy đủ | TD mới tính được trên một hệ thống | Cần mô hình ngôn ngữ cho 4 thành phần còn thiếu |

## 6. Hướng công bố

Nhóm chỉ nộp bài sau khi thầy đồng ý. Các hướng theo gợi ý ở lần đánh giá thứ tư, hạn nộp cần tra lại trên trang chính thức:

| Sản phẩm | Nơi dự kiến | Nội dung |
|:---|:---|:---|
| Bài tạp chí | e-Informatica Software Engineering Journal. Dự phòng: J.UCS, STVR, EMSE | Bài hiện tại sau khi tiếp thu góp ý |
| Bài về bộ dữ liệu | ICST 2027, Testing Tools and Data Showcase (hạn 12/02/2027) | Chỉ mô tả dữ liệu và công cụ, không lặp lại kết quả của bài tạp chí |
| Bài mở rộng | Chọn sau khi có kết quả của RQ A đến RQ C | Khoảng 30 hệ thống, cách đo kết hợp, lỗi thật |

## 7. Kế hoạch và thành viên

| Giai đoạn | Việc chính | Đầu ra |
|:---|:---|:---|
| Tháng 1/2027 | Hoàn thiện bài theo góp ý cuối kỳ, chuyển sang mẫu của nơi nộp | Bản thảo để thầy duyệt |
| Tháng 2/2027 | Viết bài về bộ dữ liệu | Bài nộp Data Showcase, nếu thầy đồng ý |
| Tháng 3 đến 5/2027 | Thêm hệ thống và MR, thu thập lỗi thật | Bộ dữ liệu phiên bản 2 |
| Tháng 6 đến 7/2027 | Trả lời RQ A đến RQ C | Kết quả cho bài mở rộng |

Thành viên có nguyện vọng tiếp tục nghiên cứu cùng thầy: Nguyễn Hữu Phương, Nguyễn Khánh Chi và Dương Minh Đức.
