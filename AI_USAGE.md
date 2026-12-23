# Sử dụng công cụ AI

Nhóm KHMT-05 · Đề tài KH-01 (MTEval)

Nhóm dùng công cụ AI để **hỗ trợ** công việc. Mọi kết quả (số liệu, mã nguồn, trích dẫn, văn bản) đều do thành viên tự kiểm tra và xác minh lại, được các thành viên kiểm tra chéo và được nhóm trưởng duyệt trước khi đưa vào kho.

## Công cụ đã dùng

| Công cụ | Mô hình | Cách dùng |
|:---|:---|:---|
| Claude Code (Anthropic) | Claude Opus, Sonnet, Fable | Trợ lý lập trình và viết trong terminal, làm việc trực tiếp trên kho mã nguồn |
| Kiro (AWS) | Claude | Viết mã phân tích, soạn bản nháp và kiểm số cho phần kiểm tra chéo (xem [CONTRIBUTIONS.md](CONTRIBUTIONS.md)) |

Các commit làm bằng Claude Code có dòng `Co-Authored-By: Claude …` trong lịch sử git. Các commit làm bằng Kiro không có dòng này; phần dùng AI của chúng được ghi ở [CONTRIBUTIONS.md](CONTRIBUTIONS.md).

## Phạm vi sử dụng

| AI hỗ trợ | Do thành viên quyết định và chịu trách nhiệm |
|:---|:---|
| Tóm tắt và tra cứu tài liệu đã thu thập | Chọn hướng nghiên cứu, câu hỏi nghiên cứu và phương pháp |
| Viết và sửa mã nguồn, test, script thực nghiệm | Thiết kế thực nghiệm, chọn hệ thống, MR và cách đo |
| Sửa lỗi, refactor, cấu hình CI | Chạy thực nghiệm và sinh dữ liệu bằng pipeline của nhóm |
| Soạn thảo, rút gọn, chỉnh văn phong; dịch tiếng Việt – tiếng Anh | Diễn giải kết quả và rút ra kết luận |
| Định dạng LaTeX, bảng biểu, tài liệu của kho | Nội dung cuối cùng của bài báo, báo cáo và slide |

AI **không** được dùng để tạo ra số liệu, kết quả thực nghiệm hay trích dẫn: mọi con số đều sinh từ script trong `code/experiments/` trên dữ liệu thật, mọi trích dẫn đều phải có trong `references.bib`, và các bài chính được liệt kê kèm DOI trong `references/README.md`.

## Cách kiểm tra kết quả

1. **Tự kiểm tra:** người dùng AI đọc lại toàn bộ thay đổi, chạy lại mã và đối chiếu với tài liệu gốc trước khi gửi.
2. **Kiểm tra tự động:** mọi thay đổi mã phải qua test (`pytest`), `ruff`, `mypy` và quét bí mật (gitleaks) trên CI.
3. **Tái lập số liệu:** bảng và số trong bài báo được sinh lại từ script và kết quả đã commit; không chép tay số do AI đưa ra.
4. **Đối chiếu nguồn:** mỗi cách đo được đối chiếu với bài báo gốc và mã gốc của tác giả; mỗi trích dẫn được đối chiếu với bản PDF của bài (kho không lưu PDF của tác giả khác, chỉ lưu DOI).
5. **Kiểm tra chéo giữa các thành viên:** kết quả quan trọng được một thành viên khác kiểm tra độc lập (ví dụ: dựng lại bộ dữ liệu từ mã nguồn, phân tích kiểm tra chéo các kết luận RQ).
6. **Nhóm trưởng duyệt:** mọi thay đổi vào nhánh `main` đi qua pull request và được nhóm trưởng review trước khi merge.

## Trách nhiệm

Nhóm chịu trách nhiệm hoàn toàn về nội dung của kho, bài báo, báo cáo và slide. Phần đóng góp của từng thành viên xem [CONTRIBUTIONS.md](CONTRIBUTIONS.md).
