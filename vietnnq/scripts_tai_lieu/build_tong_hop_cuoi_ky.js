// End-of-term summary (Vietnamese) for Việt, IT5440: everything Việt and Claude did from 08/11 to 01/12/2026,
// explained so that it can be answered without AI, ordered by the final exam of "Yêu cầu tổng kết.txt":
// history, the essay (question 2), the own role (question 3), AI ethics (question 1, prepared before the slides of
// chapter 16 arrive), the final presentation, a study plan.
//   node docs/build_tong_hop_cuoi_ky.js [output.docx]
// Numbers come from data_mteval.js (run folders of branch vietnnq-tcas-repro, slides of the 2nd group report).
const { writeDoc } = require("C:/IT5440/Project/docs/word/layout.js");
const D = require("./data_mteval.js");
const { need, vi, pct, NAME, SIR, ALL } = D;

const OUT = process.argv[2] || "C:/IT5440/NewProject/Bao_cao_tong_hop_cuoi_ky_IT5440_01-12-2026.docx";
const R = D.repro();
const S2 = D.slides2();
const B = D.bias();

// ------------------------------------------------------------------ numbers of this week (summary.json)
const P = B.profile;
const SD = B.seeded;
const seededN = SD.n;
const seededDet = Object.values(SD.by_program).reduce((a, v) => a + v.detected, 0);
const mullExact = SD.mull.exact.n, mullNone = SD.mull.none.n;
const sirMut = SIR.reduce((a, s) => a + P[s].mutants, 0), sirKilled = SIR.reduce((a, s) => a + P[s].killed, 0);
const top2 = SIR.map((s) => P[s].top2_operator_share);
const rb = B.sqlite_realbugs;
const duck = B.sqlancer.DuckDB;
const claim = (design, g, c = "mc_line_beats_stmt") => B.claims[design][g][c] || {};
const holds = (design, g) => claim(design, g).holds || 0;
const defined = (design, g) => ALL.length - (claim(design, g).undefined || 0);
need(rb.detected.length === 1 && rb.run === 83, "SQLite real bugs: the text says 1 of 83 detected");
// the conclusion "MC_line beats C_stmt" under other ground truths: no SIR package changes; SQLite does under G2 and G7
const chg = Object.fromEntries(["G2_MS_min", "G3_MS_dedup", "G4_MS_core", "G5_MS_default", "G6_MS_opbal", "G7_MS_strict",
  "G8_FD_seeded"].map((g) => [g, D.claimChanges(B, "cross", g)]));
need(["G2_MS_min", "G3_MS_dedup", "G4_MS_core", "G5_MS_default", "G6_MS_opbal", "G7_MS_strict"].every((g) =>
  chg[g].every((c) => !SIR.includes(c.s))), "the text says no SIR package changes its conclusion when mutants are counted differently");
need(chg.G7_MS_strict.some((c) => c.s === "sqlite") && chg.G2_MS_min.some((c) => c.s === "sqlite"), "the text says SQLite changes under G2 and G7");
const g1 = B.claims.cross.G1_MS_mt.mc_line_beats_stmt;
const g2low = ALL.filter((s) => B.sensitivity[s].designs.cross.gt.G2_MS_min.defined
  && B.sensitivity[s].designs.cross.gt.G2_MS_min.ranking_tau_vs_G1 < 0.5).map((s) => NAME[s]);
need(g2low.length >= 1, "the Q&A names the packages where minimal mutants move the ranking");
need(P.totinfo.killed === 89 && P.totinfo.minimal_sets === 15, "tot_info: the text quotes 89 killed and 15 minimal");
need(mullExact < seededN / 5, "the text says few seeded faults are Mull mutants");

// ------------------------------------------------------------------ colours of the checklist cells
const FILL = { done: "E2F0D9", part: "FFF2CC", todo: "EDEDED" };
const cell = (k, text) => ({ text, fill: FILL[k] });

const blocks = [
  { t: "h1", text: "Báo cáo tổng hợp cuối kỳ IT5440: những gì Việt và Claude đã làm, giải thích để tự trình bày" },
  { t: "p", text: "Viết cho **Nguyễn Nho Quốc Việt** (20262096M), nhóm KMHMT-05, đề tài KH-01, thành viên **Nhóm 1** của dự án MTEval. Ngày 01/12/2026. Tài liệu gom toàn bộ việc bạn đã làm cùng Claude (trợ lý AI trong Claude Code) từ 08/11 đến nay, và giải thích lại theo đúng cấu trúc bài thi cuối kỳ trong `Yêu cầu tổng kết.txt`." },
  { t: "ok", title: "Đọc nhanh trong 2 phút", lines: [
    "**Bài thi:** buổi trình bày cuối (final presentation) chiếm 60–70% điểm. Thêm bài tự luận 30–45 phút, **không dùng AI, không dùng tài liệu**, gồm 3 câu: (1) đạo đức sử dụng AI (chương 16, thầy sẽ gửi slide và câu hỏi); (2) hiểu tiểu luận mình làm, với câu hỏi mở rộng từ nội dung tiểu luận; (3) trình bày vai trò của mình trong làm việc nhóm.",
    "**Tiểu luận của nhóm:** MTEval, bộ dữ liệu và công cụ để kiểm tra **thước đo nào cho biết đúng chất lượng một bộ test kiểm thử biến hình**. Thước đo được chấm bằng cách so điểm của nó với số **mutant** (lỗi nhân tạo) mà bộ test giết được.",
    `**Kết quả chính của nhóm (báo cáo lần 2):** phải cố định cỡ bộ test k (không cố định thì τ của coverage là ${vi(S2.kFree, 2)}, cố định thì chỉ ${vi(S2.kFixed, 2)}). MC và mc_hit bám khả năng bắt lỗi tốt nhất (τ ${vi(S2.mc, 2)} và ${vi(S2.mchit, 2)}, coverage ${vi(S2.cov, 2)}).`,
    `**Vai trò của bạn:** Nhóm 1 (kiểm chứng dữ liệu). Bạn tạo lại từ mã nguồn dữ liệu của ${SIR.length} chương trình SIR trên máy chủ intekcom rồi so từng file với gói trên Zenodo (mức C, chặt nhất); tìm ra ${vi(R._totalUnstable)} ô kill không ổn định, một lỗi tỉ lệ trong code sinh cặp của schedule2, gói print_tokens chạy bằng code cũ. Tuần này bạn làm rõ lỗi cài tay, nguồn lỗi thật và độ lệch (bias) của mutant.`,
    `**Phát hiện tuần này:** chỉ ${mullExact}/${seededN} lỗi cài tay là một mutant Mull; mutant thừa rất nhiều (tot_info: ${P.totinfo.killed} mutant bị giết nhưng chỉ ${P.totinfo.minimal_sets} mutant tối thiểu); SQLite có ${rb.entries} lỗi thật nhưng bộ cặp test chỉ phát hiện ${rb.detected.length}. Kết luận “MC hơn coverage” phụ thuộc chương trình (đúng ở ${g1.holds}, ngược ở ${g1.fails} trong ${ALL.length} gói); ở 6 chương trình SIR nó không đổi khi đổi cách đếm mutant, ở SQLite nó mất khi bỏ kill lẫn crash hoặc chỉ giữ mutant tối thiểu, và nó yếu đi khi dùng lỗi cài tay làm đáp án.`,
    "**Đạo đức AI:** AI chỉ hỗ trợ; người dùng chịu trách nhiệm kiểm chứng, công khai việc dùng AI, giữ bí mật mật khẩu/token, không bịa số liệu. Dự án này có nhiều ví dụ thật cho cả 4 ý (Phần 4).",
  ] },
  { t: "p", text: "Cách dùng: đọc Phần 1 để nắm lịch sử; Phần 2 ôn câu 2; Phần 3 ôn câu 3; Phần 4 ôn câu 1 (cập nhật khi có slide chương 16); Phần 5 chuẩn bị buổi trình bày; Phần 6 là lịch ôn. Chi tiết kỹ thuật nằm ở các file riêng liệt kê trong Phụ lục A, nhất là **file giải thích dự án** (`Giai_thich_du_an_MTEval_01-12-2026.docx`) và **báo cáo tuần** (`Bao_cao_tuan_loi_cai_tay_mutant_01-12-2026.docx`)." },

  // ================================================================ 1. HISTORY
  { t: "pagebreak" },
  { t: "h1", text: "Phần 1. Lịch sử môn học và dự án" },
  { t: "p", text: "Môn IT5440 (Nguyên lý và kỹ thuật phân tích chương trình, ĐH Bách khoa Hà Nội) làm theo nhóm 7 học viên. Nhóm KMHMT-05 làm đề tài KH-01, trưởng nhóm là anh Nguyễn Hữu Phương. Đề tài đi qua hai giai đoạn: **Metamorphic Coverage** (tái hiện và kiểm tra lại một bài báo) rồi **MTEval** (bộ dữ liệu và đánh giá nhiều thước đo), sau khi thầy góp ý." },
  { t: "table", head: ["Thời gian", "Diễn biến", "Việc bạn làm (cùng Claude), file kết quả"], widths: [13, 37, 50], rows: [
    ["4–5/11", "Chia nhóm, chọn đề tài KH-01: Metamorphic Coverage (MC)", "—"],
    ["8/11", "Đọc bài báo MC (Ba, Jiang, Rigger, ISSTA 2026) và kiến thức nền chương 9 (phân tích chương trình cho kiểm thử)", "Báo cáo đọc hiểu `Metamorphic_Coverage_Bao_cao.docx`, `…_new.docx`; slide `Metamorphic Coverage – Báo cáo lần 1.pptx`"],
    ["11–13/11", "Tái hiện bài báo: dựng môi trường, sinh cặp, đột biến; chuyển sang chạy trên máy chủ intekcom", "Nhật ký `Project\\HISTORY.md`, `Metamorphic_Coverage_Nhat_ky_thuc_nghiem.docx`; đề cương `De_cuong_nghien_cuu_RQ_phuong_phap.docx`; bản thử MC-Lab; slide họp nhóm 13/11"],
    ["16–19/11", "Nhóm lớn lập repo `png261/mc-validity` (_Revisiting Metamorphic Coverage_), chia đội A, B, C theo RQ1 hiệu lực, RQ2 cơ chế, RQ3 dẫn hướng; báo cáo lần 1 của nhóm", "Bạn ở **đội A (RQ1)**: dựng kit, kiểm tái lập, ước lượng chi phí chạy mutant (`RQ1_NhomA_Nhiem_vu_va_Hien_trang.docx`, `RQ1_NhomA_Bao_cao_tien_do_2026-11-19.docx`)"],
    ["20/11", "Mutant treo làm bước chạy rất lâu (issue #13). Thầy góp ý: chỉ xoay quanh MC thì ít việc, chưa khách quan; cần so sánh với các phương pháp MT khác", "`RQ1_Mutant_treo_va_huong_xu_ly_2026-11-20.docx`; đề xuất chỉnh RQ (`De_xuat_chinh_RQ_bao_cao_lan_2_2026-11-20.docx`, slide 21/11); nhận xét 3 định hướng (4 file `Nhan_xet_*`, `Tong_hop_nhan_xet_3_dinh_huong_2026-11-20.docx`)"],
    ["21–27/11", "Chọn hướng **MTEval**; thầy định hướng lại, nhóm chia **Nhóm 1** (dữ liệu: Chi, chị Trang, Việt) và **Nhóm 2** (thước đo, RQ: anh Đức, anh Quang Anh, anh Đức, anh Huy). Dữ liệu v1-preview đưa lên Zenodo (bản nháp). Báo cáo lần 2: RQ1 hiệu lực, RQ2 quy mô, RQ3 cơ chế", "Chi viết báo cáo kiểm chứng (27/11); chị Trang chạy print_tokens (27/11)"],
    ["28–29/11", "Việc riêng của bạn: lấy mã nguồn, tạo lại dữ liệu từ đầu rồi so với gói Zenodo, làm tcas trước", "Tái lập tcas, tot_info, replace, schedule, schedule2, print_tokens; chạy lại mọi ô kill 5 lần; nhánh `vietnnq-tcas-repro` (thư mục `runs/2026-11-28_*`); `Bao_cao_tai_lap_*.docx`, `Tong_hop_ket_qua_28-11-2026.docx`, `Giai_thich_du_an_MTEval_29-11-2026.docx`"],
    ["29/11", "Gửi báo cáo trước 12h, họp checkpoint 21h; giao việc tuần này", "Việc của bạn: làm rõ lỗi cài tay, tìm thêm lỗi thật; làm rõ cách cài mutant và bias"],
    ["30/11–1/12", "Làm việc tuần này", "Phân tích trên intekcom (`runs/2026-12-01_seeded_faults_mutant_bias`), báo cáo tuần, file giải thích bản 01/12, tài liệu này"],
    ["21h thứ Năm 3/12", "Họp tổng kết kết quả, chia việc viết paper gửi thầy", "Trình bày kết quả tuần (báo cáo tuần, mục “Đọc nhanh”)"],
    ["Tháng 12/2026", "Hoàn thành tiểu luận, trình bày cuối kỳ, thi tự luận", "Phần 5, Phần 6 của tài liệu này"],
  ] },
  { t: "info", title: "Vì sao đề tài đổi từ Metamorphic Coverage sang MTEval", lines: [
    "Giai đoạn đầu chỉ kiểm tra **một** thước đo (MC) của **một** bài báo. Thầy nhận xét như vậy ít việc và chưa khách quan, cần so với các cách đo khác cùng hướng kiểm thử biến hình.",
    "MTEval mở rộng: so **nhiều** thước đo (coverage, MC, mc_hit, khoảng cách thực thi, đa dạng đầu vào...) trên **nhiều quy mô** chương trình (SIR nhỏ, DBMS lớn), với dữ liệu công khai, tái lập được. Câu hỏi của MC vẫn là một phần (MC là một trong các thước đo).",
  ] },

  // ================================================================ 2. THE ESSAY
  { t: "pagebreak" },
  { t: "h1", text: "Phần 2. Hiểu tiểu luận MTEval (chuẩn bị câu 2)" },
  { t: "h2", text: "2.1 MTEval trong 6 câu" },
  { t: "numbered", instance: 1, items: [
    "Nhiều phần mềm không có **oracle** (không biết trước kết quả đúng): hệ quản trị CSDL, trình biên dịch, phần mềm khoa học.",
    "**Kiểm thử biến hình** (metamorphic testing, MT) không cần oracle: chạy hai lần có liên quan (test nguồn và test theo sau) và kiểm tra **quan hệ biến hình** (MR) giữa hai kết quả.",
    "Câu hỏi thực tế: một bộ test MT đã **đủ tốt** chưa? Người ta dùng **thước đo độ đầy đủ** (adequacy criterion) như coverage, MC, mc_hit, khoảng cách, đa dạng đầu vào...",
    "Thước đo nào đáng tin? MTEval trả lời bằng **đánh giá thước đo** (meta-evaluation): bốc nhiều bộ test cùng cỡ k, tính điểm thước đo và **mutation score** (tỉ lệ mutant bị giết), rồi đo tương quan hạng Kendall τ giữa hai thứ.",
    "Để làm được cần **bộ dữ liệu**: cặp test, coverage của từng phía, kết quả của từng cặp trên từng mutant (ma trận kill). MTEval có 5 gói trong bản v1-preview trên Zenodo (SQLite, DuckDB, tcas, tot_info, replace) và các gói SIR khác.",
    "Nhóm 1 bảo đảm dữ liệu đúng và tạo lại được; Nhóm 2 dùng dữ liệu để chấm thước đo và trả lời RQ1–RQ3.",
  ] },
  { t: "h2", text: "2.2 Các khái niệm phải tự giải thích được" },
  { t: "table", head: ["Khái niệm", "Giải thích ngắn", "Ví dụ trong dự án"], widths: [20, 45, 35], rows: [
    ["Oracle, bài toán oracle", "Cách biết kết quả đúng của một test; bài toán oracle là khi không có cách đó", "Câu SQL phức tạp trên dữ liệu ngẫu nhiên"],
    ["MR, cặp test", "Quy tắc liên hệ hai lần chạy; test nguồn + test theo sau = một cặp", "tot_info: nhân mọi số trong bảng với k thì chỉ số 2info nhân k"],
    ["Thước đo độ đầy đủ", "Con số cho biết bộ test tốt đến đâu mà không cần biết lỗi ở đâu", "C_stmt (độ phủ dòng), MC, mc_hit"],
    ["MC (Metamorphic Coverage)", "Phần code chỉ **một** trong hai phía của cặp chạy qua", "Cặp chạy cùng đường thì MC = 0 dù coverage cao"],
    ["Mutant, kill", "Bản chương trình có một chỗ sửa nhỏ; bị giết khi MR bị vi phạm trên nó", "Mull đổi `>` thành `>=`"],
    ["Mutation score (MS_mt)", "Tỉ lệ mutant bị bộ test giết; dùng làm **đáp án** (ground truth)", "Nhóm 2 dùng MS_mt làm đáp án"],
    ["Kendall τ, Δτ", "Hai cách xếp hạng các bộ test giống nhau đến đâu (−1..1); Δτ = τ(thước đo) − τ(coverage)", "Δτ > 0: thước đo hơn coverage"],
    ["Cố định k", "So các bộ test cùng số cặp, để tách ảnh hưởng của cỡ bộ test", `Không cố định k thì τ coverage ${vi(S2.kFree, 2)}, cố định thì ${vi(S2.kFixed, 2)}`],
    ["Lỗi cài tay (seeded fault)", "Lỗi do người cố ý viết vào chương trình (bộ Siemens, 1994)", `${seededN} bản lỗi của 6 chương trình SIR`],
    ["Lỗi thật (real fault)", "Lỗi xảy ra thật khi phát triển, có báo cáo và bản sửa", `${rb.entries} lỗi SQLite trong gói; Defect4MR`],
    ["Tái lập (reproduce)", "Người khác, máy khác, chỉ từ mã nguồn, tạo lại đúng dữ liệu", "Việc của bạn, mức C"],
    ["Zenodo, DOI", "Kho lưu dữ liệu nghiên cứu của CERN; DOI là mã trích dẫn vĩnh viễn", "Bản nháp 24424157"],
  ] },
  { t: "h2", text: "2.3 Câu hỏi nghiên cứu và kết quả hiện có" },
  { t: "p", text: "Theo slide báo cáo lần 2 của nhóm (`presentations/2nd_report.pdf` trên nhánh main):" },
  { t: "table", head: ["RQ", "Câu hỏi", "Kết quả đã trình bày"], widths: [16, 34, 50], rows: [
    ["**RQ1 · Hiệu lực**", "Cách đo nào bám khả năng bắt lỗi khi cố định k?", `MC và mc_hit tốt nhất (τ ${vi(S2.mc, 2)} và ${vi(S2.mchit, 2)}), coverage làm mốc (${vi(S2.cov, 2)}); đa dạng văn bản thường âm. Cố định k là bắt buộc.`],
    ["**RQ2 · Quy mô**", "Kết quả có giữ từ chương trình nhỏ đến DBMS?", "k hầu như không đổi kết quả; kịch bản MR (trong một MR hay trộn nhiều MR) và quy mô chương trình thì có. mc_hit ổn định nhất."],
    ["**RQ3 · Cơ chế**", "Vì sao cách đo thắng hoặc thua?", `MC thắng nhờ code vi sai (mutant ở dòng vi sai dễ bị giết hơn ×${S2.x10}–${S2.x17}), thua ở code chung; coverage bão hòa ở chương trình nhỏ.`],
  ] },
  { t: "note", title: "Lưu ý khi trả lời", lines: [
    "Repo cũ mc-validity cũng có RQ1–RQ3 nhưng nghĩa khác (hiệu lực, cơ chế, **dẫn hướng fuzzing**). Khi thi, nói RQ của **MTEval** như bảng trên, và có thể nhắc nguồn gốc mc-validity.",
    "Nhóm 2 đang làm tiếp (báo cáo Q1–Q3 ngày 29/11: Q1 dataset có đủ không, Q2 metric tốt nhất theo phạm vi, Q3 xếp hạng và trùng lặp). Số liệu cuối cùng có thể khác slide lần 2: trước khi thi nên xem bản paper cuối.",
  ] },
  { t: "h2", text: "2.4 Phần dữ liệu và kiểm chứng (Nhóm 1)" },
  { t: "p", text: "Ba mức kiểm chứng: **A** tải gói và kiểm checksum, **B** chạy lại một phần (Chi); **C** tạo lại toàn bộ từ mã nguồn trên máy khác rồi so từng file (bạn). Kết quả mức C:" },
  { t: "table", head: ["Chương trình", "Cặp (hợp lệ)", "Mutant", "File trùng byte", "Mutant kill trùng", "Ô không ổn định", "Phần lõi trùng"], widths: [15, 15, 10, 15, 15, 14, 16],
    rows: SIR.map((p) => [NAME[p], `${vi(R[p].pairs)} (${vi(R[p].valid)})`, vi(R[p].mutants), `${vi(R[p].filesSame)}/${vi(R[p].filesAll)}`,
      `${R[p].killSame}/${R[p].killAll}`, vi(R[p].unstable), `${R[p].coreSame}/${R[p].coreAll}`]) },
  { t: "bullets", items: [
    "**Đầu vào tái lập được:** cặp test, file đầu vào của test theo sau, coverage, cặp hợp lệ và kết quả bản lỗi trùng từng byte với gói Zenodo.",
    `**Kill có phần ngẫu nhiên:** ${vi(R._totalUnstable)} ô cho kết quả khác nhau giữa 5 lần chạy (nhiều nhất ở replace); timeout phụ thuộc tốc độ máy. Bỏ mutant có ô không ổn định hoặc timeout thì phần còn lại (phần lõi) trùng Zenodo.`,
    `**Lỗi tìm ra:** code repo dùng sai tỉ lệ cho schedule2 (chỉ ${vi(R._schedule2RepoFiles.byte_identical)}/${vi(R._schedule2RepoFiles.ref)} file trùng; sửa thì ${vi(R.schedule2.filesSame)}/${vi(R.schedule2.filesAll)}); gói print_tokens chạy bằng runner cũ không có trong repo; thiếu code kill_stability; seed của tcas ghi sai.`,
  ] },
  { t: "h2", text: "2.5 Kết quả tuần này: lỗi cài tay, lỗi thật, bias của mutant" },
  { t: "bullets", items: [
    `**Lỗi cài tay** là lỗi do người viết vào chương trình (bộ Siemens, Hutchins và cộng sự, 1994): 10 người cài, mỗi bản thường sửa một dòng, chỉ giữ lỗi mà 3 đến 350 test của SIR phát hiện được. MR của MTEval phát hiện ${seededDet}/${seededN} bản lỗi của 6 chương trình.`,
    `Đọc từng bản lỗi: chỉ **${mullExact}/${seededN}** là đúng một mutant Mull có thể tạo; **${mullNone}/${seededN}** thuộc loại Mull không có (thiếu/thừa điều kiện hay câu lệnh, đổi toán hạng, đổi && thành ||, lệch một...). Mutant của MTEval vì vậy chỉ đại diện cho một phần nhỏ các kiểu lỗi.`,
    `**Mutant thừa:** nhiều mutant bị giết bởi đúng cùng một tập cặp. Ví dụ tot_info có ${P.totinfo.killed} mutant bị giết nhưng chỉ ${P.totinfo.distinct_kill_sets} tập kill khác nhau và ${P.totinfo.minimal_sets} mutant tối thiểu.`,
    `**Lỗi thật:** gói SQLite đã có ${rb.entries} lỗi thật (danh sách bug của SQLancer, 2019–2020) nhưng bộ ${vi(P.sqlite.valid_pairs)} cặp test chỉ phát hiện ${rb.detected.length}. Cùng danh sách có ${duck.fixed_logic} lỗi logic đã sửa của DuckDB. Các chương trình Siemens không có lỗi thật.`,
    `**Kết luận có đổi không?** Với đáp án của Nhóm 2 (MS_mt), MC_line hơn C_stmt có ý nghĩa ở ${holds("cross", "G1_MS_mt")}/${defined("cross", "G1_MS_mt")} gói và kém hơn ở ${g1.fails} gói; dùng mutant tối thiểu: ${holds("cross", "G2_MS_min")}/${defined("cross", "G2_MS_min")}; bỏ trùng: ${holds("cross", "G3_MS_dedup")}/${defined("cross", "G3_MS_dedup")}; dùng lỗi cài tay: ${holds("cross", "G8_FD_seeded")}/${defined("cross", "G8_FD_seeded")}. Ở 6 chương trình SIR, cách đếm mutant không đổi kết luận; ở SQLite, lợi thế của MC mất khi bỏ kill lẫn crash hoặc chỉ giữ mutant tối thiểu. Loại lỗi và chương trình ảnh hưởng nhiều hơn cách đếm.`,
  ] },
  { t: "h2", text: "2.6 Hạn chế của tiểu luận (nên tự nói ra trước khi bị hỏi)" },
  { t: "bullets", items: [
    "**Đáp án là mutant**: kết luận chỉ chắc cho mutant Mull; với lỗi cài tay, kết luận yếu đi; lỗi thật trên SIR không có, trên SQLite gần như không được phát hiện.",
    "**Bộ toán tử khác nhau giữa hai tầng**: SIR dùng `cxx_all` (40 toán tử), SQLite và DuckDB dùng `cxx_default` (18 toán tử) và chỉ lấy mẫu 2.000 mutant: so sánh nhỏ với lớn (RQ2) bị lẫn yếu tố này.",
    "**Ít chương trình**: 5 gói trong bản v1-preview (2 DBMS); 3 MR cho mỗi chương trình SIR, do tác giả bài báo Xie và cộng sự đặt.",
    "**Kill có phần ngẫu nhiên** và phụ thuộc máy (ô không ổn định, timeout).",
    "**Chưa lọc mutant tương đương** (chính gói ghi trong mục limitations).",
  ] },
  { t: "h2", text: "2.7 Câu hỏi mở rộng có thể gặp, kèm gợi ý trả lời" },
  { t: "table", head: ["Câu hỏi", "Gợi ý trả lời"], widths: [36, 64], rows: [
    ["Vì sao không dùng luôn số lỗi thật để chấm thước đo?", "Lỗi thật ít, khó tìm và phải có bản lỗi lẫn bản sửa. Mutant tạo tự động được hàng nghìn. Just và cộng sự (FSE 2014) cho thấy khả năng giết mutant tương quan với khả năng phát hiện lỗi thật, nên mutant là đáp án thay thế phổ biến. Nhưng phải nói rõ đó là thay thế, và kiểm tra lại bằng lỗi cài tay hoặc lỗi thật khi có."],
    ["Vì sao phải cố định cỡ bộ test k?", `Bộ test lớn hơn thì vừa phủ nhiều hơn vừa giết nhiều mutant hơn, nên tương quan cao chỉ vì cỡ (Inozemtseva và Holmes, ICSE 2014). Trong dữ liệu nhóm: không cố định k thì τ coverage ${vi(S2.kFree, 2)}, cố định thì ${vi(S2.kFixed, 2)}.`],
    ["MC khác coverage thế nào? Vì sao MC có thể tốt hơn?", "Coverage đếm code mà **một trong hai hoặc cả hai** phía chạy qua; MC chỉ đếm code **đúng một** phía chạy qua. Lỗi chỉ lộ ra khi hai phía đi khác nhau; nếu hai phía chạy y hệt thì MR không thể bị vi phạm (common path blindness)."],
    ["Khi nào MC kém?", `Khi lỗi nằm ở code chung mà cả hai phía cùng chạy (ví dụ phần tạo dữ liệu dùng chung ở DBMS): MC không thấy vùng đó. Trong dữ liệu tuần này (cùng thiết lập với Nhóm 2), MC_line kém C_stmt ở ${D.ALL.filter((s) => B.sensitivity[s].designs.cross.gt.G1_MS_mt.claims.mc_line_beats_stmt === "fails").map((s) => NAME[s]).join(", ")}.`],
    ["Lỗi cài tay khác mutant và lỗi thật thế nào?", "Lỗi cài tay: do người viết, nhắm giống lỗi thật, có chọn lọc (giữ lỗi mà 3–350 test phát hiện). Mutant: máy tạo theo toán tử cố định, rất nhiều. Lỗi thật: xảy ra thật. Andrews và cộng sự (ICSE 2005): mutant giống lỗi thật về độ khó, lỗi cài tay khó phát hiện hơn lỗi thật."],
    ["Mutant thừa (subsumed) làm sai kết quả thế nào?", "Nhiều mutant bị giết bởi cùng các cặp sẽ được đếm nhiều lần, làm một vài “lỗi” nặng ký hơn. Papadakis và cộng sự (ISSTA 2016) chỉ ra điều này có thể gây kết luận sai; cách chữa là tính trên tập mutant tối thiểu (MS_mt_min) và báo cáo cả hai."],
    ["Dữ liệu có đáng tin không? Làm sao biết?", "Bạn đã tái lập mức C: đầu vào trùng từng byte, kill trùng ở phần lõi; chỗ lệch đều có nguyên nhân (ô ngẫu nhiên, timeout, code cũ). Audit tự động chỉ bắt dữ liệu sai cấu trúc, không bắt được dữ liệu bịa nhất quán, nên cần chạy lại độc lập."],
    ["Ô kill không ổn định là gì, xử lý sao?", "Cùng mutant, cùng cặp, mỗi lần chạy ra kết quả khác (bộ nhớ chưa khởi tạo, tín hiệu SIGABRT ngẫu nhiên, timeout theo tốc độ máy). Chạy lại 5 lần, đánh dấu ô đổi kết quả, tính thêm trên phần lõi."],
    ["Có thể lấy thêm lỗi thật cho SIR không?", "Bộ Siemens không có lịch sử phát triển nên không có lỗi thật. Muốn có thì thêm chương trình khác: `space` của SIR, IntroClass, Codeflaws (lỗi của người lập trình trong bài tập, thi đấu), hoặc CoREBench, DBGBench cho grep."],
    ["Vì sao SQLite có lỗi thật mà vẫn không dùng được?", `Các cặp được sinh ngẫu nhiên cho phiên bản mới, còn lỗi nằm ở bản 2019–2020 và cần câu truy vấn rất cụ thể. ${rb.run} lỗi chạy được nhưng chỉ ${rb.detected.length} lỗi bị phát hiện, quá ít để làm đáp án.`],
    ["Nếu đổi đáp án thì kết luận có đổi không?", `Bỏ mutant trùng, bỏ mutant không ổn định, bỏ kill lẫn crash: xếp hạng thước đo gần như giữ nguyên. Chỉ giữ mutant tối thiểu: đổi mạnh ở ${g2low.join(" và ")}. Ở 6 chương trình SIR kết luận “MC hơn coverage” không đổi; ở SQLite nó mất khi bỏ kill lẫn crash. Dùng lỗi cài tay thì kết luận yếu hơn hoặc không xác định (ít lỗi được phát hiện).`],
    ["Hạn chế lớn nhất là gì, khắc phục ra sao?", "Đáp án dựa trên mutant. Khắc phục: báo cáo nhiều đáp án (MS_mt, MS_mt_min, lỗi cài tay), thêm lỗi thật có cặp phát hiện được (sinh cặp trên bản lỗi), cùng bộ toán tử cho mọi tầng."],
    ["Zenodo dùng để làm gì?", "Giữ bản dữ liệu đã chốt, có DOI, công bố xong không sửa được; ai tải cũng nhận đúng bản đó, kiểm bằng checksum."],
    ["Nhóm 1 và Nhóm 2 liên quan thế nào?", "Nhóm 1 bảo đảm dữ liệu đúng và tái lập được; Nhóm 2 dùng dữ liệu đó để chấm thước đo. Dữ liệu sai thì mọi kết luận của Nhóm 2 sai theo."],
  ] },

  // ================================================================ 3. ROLE
  { t: "pagebreak" },
  { t: "h1", text: "Phần 3. Vai trò của bạn trong nhóm (chuẩn bị câu 3)" },
  { t: "h2", text: "3.1 Tóm tắt trong 3 câu" },
  { t: "info", title: "Có thể nói nguyên văn", lines: [
    "Em ở **Nhóm 1** của dự án MTEval, nhóm kiểm chứng bộ dữ liệu. Phần chính của em là **tái lập dữ liệu ở mức chặt nhất**: lấy mã nguồn, tự chạy lại toàn bộ quy trình trên máy chủ cho 6 chương trình SIR, rồi so từng file với gói trên Zenodo.",
    `Em tìm ra các chỗ dữ liệu chưa tái lập được và nguyên nhân: ${vi(R._totalUnstable)} ô kill không ổn định, lỗi tỉ lệ trong code sinh cặp của schedule2, gói print_tokens chạy bằng code cũ, cùng các chỗ hướng dẫn thiếu; rồi gửi đề xuất sửa cho trưởng nhóm.`,
    `Tuần cuối em làm rõ lỗi cài tay, nguồn lỗi thật và độ lệch của mutant, và kiểm tra kết luận của Nhóm 2 có đổi khi đổi đáp án không: chỉ ${mullExact}/${seededN} lỗi cài tay là mutant Mull, nên nhóm cần nói rõ kết luận là “đối với mutant”.`,
  ] },
  { t: "h2", text: "3.2 Đóng góp theo giai đoạn" },
  { t: "table", head: ["Giai đoạn", "Vai trò", "Việc cụ thể", "Kết quả dùng cho nhóm"], widths: [14, 16, 40, 30], rows: [
    ["8–13/11", "Đọc hiểu, tái hiện", "Đọc bài MC và chương 9; dựng môi trường tái hiện, đột biến; đề cương RQ; bản thử MC-Lab", "Báo cáo đọc hiểu, đề cương, slide họp nhóm 13/11"],
    ["16–20/11", "Đội A (RQ1) của mc-validity", "Kit, kiểm tái lập R2/R3, ước lượng chi phí mutant; sàng lọc và kiểm chứng mutant treo; nhận xét 3 định hướng khi thầy góp ý", "Báo cáo tiến độ RQ1, phân tích mutant treo, so sánh 3 định hướng cho buổi chốt 21/11"],
    ["28–29/11", "Nhóm 1: tái lập mức C", `Tái lập ${SIR.length} chương trình SIR; chạy lại mọi ô kill 5 lần; so từng file; ghi chỗ hướng dẫn thiếu; góp ý báo cáo của Chi`, "Nhánh `vietnnq-tcas-repro`, file tổng hợp, tin nhắn cho Chi và Huy, đề xuất thêm mức C vào báo cáo kiểm chứng"],
    ["30/11–1/12", "Nhóm 1: lỗi cài tay, lỗi thật, mutant", "Phân loại từng bản lỗi cài tay; đo bias của mutant trên 8 gói; chấm lại τ theo 8 đáp án; khảo sát nguồn lỗi thật", "Báo cáo tuần, kết quả trong `runs/2026-12-01_seeded_faults_mutant_bias`, đề xuất cho paper"],
  ] },
  { t: "h2", text: "3.3 Cách làm việc nhóm" },
  { t: "bullets", items: [
    "**Phân công rõ:** nhận việc từ trưởng nhóm nhỏ (Chi), báo cáo theo đúng từng việc được giao (bảng checklist), hỏi lại khi hướng dẫn mơ hồ (mục câu hỏi cho Chi).",
    "**Không làm hỏng việc của người khác:** máy chủ dùng chung, chỉ dùng tối đa 12/16 luồng, không dùng sudo, không đụng container và dữ liệu của người khác (gói SQLite/DuckDB do thành viên khác tải về chỉ được đọc, không sửa, không chép đi).",
    "**Minh bạch và kiểm chứng được:** mỗi lần chạy có README tiếng Việt, script, log, mã băm SHA-256, đưa lên nhánh riêng `vietnnq-tcas-repro`, không sửa nhánh chính.",
    "**Giao tiếp bằng kết quả:** gửi tin nhắn tóm tắt kèm file, chỉ ra con số và nguyên nhân, đề xuất cách sửa cụ thể (ví dụ sửa tỉ lệ của schedule2).",
    "**Bảo mật:** mật khẩu máy chủ và token Zenodo không ghi vào file hay git.",
  ] },
  { t: "h2", text: "3.4 Bài nói mẫu khoảng 2 phút" },
  { t: "p", text: "“Nhóm em có 7 người, chia hai nhóm nhỏ. Nhóm 1 gồm Chi, chị Trang và em, lo kiểm chứng bộ dữ liệu MTEval; Nhóm 2 dùng dữ liệu để chấm các thước đo. Việc của em là tái lập dữ liệu ở mức chặt nhất: chỉ từ mã nguồn và hướng dẫn, em chạy lại toàn bộ quy trình trên máy chủ, gồm sinh cặp test, đo coverage, chạy mutant, cho 6 chương trình SIR, rồi so từng file với bản trên Zenodo. Kết quả: đầu vào tái lập trùng từng byte, nhưng kết quả kill có phần ngẫu nhiên. Em chạy lại mỗi ô 5 lần để tách các ô không ổn định, và chỉ ra ba lỗi cần sửa trước khi công bố: tỉ lệ sai trong code sinh cặp của schedule2, gói print_tokens chạy bằng code cũ không có trong repo, và phần kill_stability thiếu code. Tuần cuối em làm rõ khái niệm lỗi cài tay, khảo sát nguồn lỗi thật, và đo độ lệch của mutant; em thấy ở các chương trình nhỏ cách đếm mutant không làm đổi kết luận, nhưng ở SQLite thì có, và mutant chỉ đại diện cho một phần nhỏ kiểu lỗi, nên nhóm cần báo cáo thêm các đáp án khác và ghi rõ giới hạn này trong bài báo. Em phối hợp qua trưởng nhóm, ghi mọi kết quả lên nhánh riêng có README để mọi người kiểm tra lại được.”" },
  { t: "h2", text: "3.5 Câu hỏi phụ có thể gặp" },
  { t: "table", head: ["Câu hỏi", "Gợi ý"], widths: [38, 62], rows: [
    ["Em gặp khó khăn gì nhất?", "Kết quả kill không trùng mà không rõ vì sao. Em tách nguyên nhân bằng cách chạy lại nhiều lần trên cùng máy: ô nào tự đổi kết quả là ngẫu nhiên, ô nào luôn khác là do code hoặc máy."],
    ["Nếu làm lại em sẽ làm khác gì?", "Thống nhất ngay từ đầu phiên bản code, image Docker và cách đếm timeout với người tạo gói; ghi lại máy chạy trong gói; lên kế hoạch chia nhân cho các mutant chạy lâu."],
    ["Em dùng AI thế nào?", "Dùng Claude Code để viết script, chạy trên máy chủ theo quy tắc em đặt (duyệt kế hoạch trước, không lưu mật khẩu), đọc tài liệu và soạn báo cáo; em kiểm tra lại số liệu từ file kết quả và chịu trách nhiệm về nội dung (Phần 4)."],
    ["Đóng góp của em ảnh hưởng gì tới kết quả nhóm?", "Nhóm 2 biết phần nào của dữ liệu dùng chắc được (đầu vào, phần lõi), phần nào cần thận trọng (ô không ổn định); bài báo có thêm mục giới hạn về đáp án mutant và lỗi cài tay."],
  ] },
  { t: "h2", text: "3.6 Bài học rút ra" },
  { t: "bullets", items: [
    "Tái lập không chỉ là chạy lại: phải ghi đủ phiên bản code, môi trường, seed, giới hạn thời gian; thiếu một thứ là kết quả lệch.",
    "Dữ liệu đánh giá cũng có thiên lệch như dữ liệu học máy: phải hỏi đáp án đại diện cho cái gì.",
    "Trên máy chung, quy tắc dùng tài nguyên và bảo mật quan trọng như kết quả.",
  ] },

  // ================================================================ 4. AI ETHICS
  { t: "pagebreak" },
  { t: "h1", text: "Phần 4. Đạo đức sử dụng AI (chuẩn bị câu 1)" },
  { t: "note", title: "Bản chuẩn bị, cần đối chiếu lại", lines: [
    "Thầy chưa gửi slide chương 16 và câu hỏi. Phần này dựa trên các khung đạo đức AI phổ biến và trên chính cách nhóm dùng AI trong dự án. Khi có slide, đối chiếu thuật ngữ và ý chính của thầy (mục 4.6).",
  ] },
  { t: "h2", text: "4.1 Các nguyên tắc chính" },
  { t: "table", head: ["Nguyên tắc", "Nghĩa", "Ví dụ thật trong dự án", "Nên làm"], widths: [16, 26, 32, 26], rows: [
    ["Minh bạch", "Nói rõ khi nào, phần nào có AI tham gia", "Repo MTEval có file hướng dẫn cho trợ lý AI (`AGENTS.md`, `CLAUDE.md` ở mỗi thư mục); kế hoạch MTEval ghi “có hỗ trợ AI”", "Ghi trong tiểu luận phần nào dùng AI, dùng thế nào, theo quy định của môn"],
    ["Trách nhiệm, con người kiểm soát", "Người dùng chịu trách nhiệm cuối; AI không thay quyết định", "Bạn duyệt kế hoạch trước mọi lần chạy trên máy chủ; quyết định xóa thư mục, dừng container do bạn đưa ra", "Duyệt, đọc lại, tự giải thích được mọi kết quả"],
    ["Độ tin cậy", "AI có thể sai hoặc bịa (hallucination)", "File giải thích 29/11 có câu sai về lỗi cài tay, sửa ở bản 01/12; script hôm nay có lỗi làm mọi bộ test giống hệt nhau, phát hiện nhờ chạy thử và xem kết quả", "Đọc số từ file kết quả, kiểm chứng bằng chạy thử, đối chiếu nguồn gốc"],
    ["Quyền riêng tư, bảo mật", "Không đưa dữ liệu nhạy cảm vào nơi không an toàn", "Mật khẩu máy chủ và token Zenodo chỉ truyền qua biến môi trường/stdin, không ghi file, không lên git; repo có kiểm tra lộ bí mật (gitleaks)", "Không dán mật khẩu, dữ liệu cá nhân vào công cụ AI khi không cần"],
    ["Công bằng, thiên lệch", "Dữ liệu lệch dẫn tới kết luận lệch", "Mutant của Mull chỉ đại diện một phần kiểu lỗi; Defect4MR chỉ gồm lỗi có bản sửa công khai và viết được thành MR (selection bias)", "Hỏi dữ liệu đại diện cho ai/cái gì; báo cáo giới hạn"],
    ["Liêm chính học thuật", "Không đạo văn, không bịa số liệu, trích dẫn đủ", "Audit tự động không bắt được dữ liệu bịa nhất quán, nên nhóm chạy lại độc lập; mọi bài báo dùng đều có trong `references/`", "Trích dẫn nguồn; tuân thủ quy định “không AI” khi thi"],
    ["Sở hữu trí tuệ, giấy phép", "Tôn trọng giấy phép của mã và dữ liệu", "MTEval dùng giấy phép Apache 2.0; câu hỏi giấy phép SIR có cho phân phối lại hay không đã được nêu ngày 20/11", "Kiểm tra giấy phép trước khi công bố dữ liệu"],
    ["Tác động môi trường, tài nguyên", "Tính toán tốn điện, máy chung", "Giới hạn 12/16 luồng, dọn thư mục cũ trên máy chủ (28/11)", "Chỉ chạy cái cần, ước lượng thời gian trước"],
  ] },
  { t: "h2", text: "4.2 Các văn bản, khung tham khảo" },
  { t: "bullets", items: [
    "UNESCO, _Recommendation on the Ethics of Artificial Intelligence_ (11/2021): khung đạo đức AI toàn cầu đầu tiên được các nước thành viên thông qua.",
    "OECD AI Principles (2019, cập nhật 2024): AI đáng tin cậy, lấy con người làm trung tâm, minh bạch, an toàn, có trách nhiệm giải trình.",
    "Nhóm chuyên gia cấp cao của EU, _Ethics Guidelines for Trustworthy AI_ (2019): 7 yêu cầu: con người tham gia và giám sát; vững chắc và an toàn; quyền riêng tư và quản trị dữ liệu; minh bạch; đa dạng, không phân biệt đối xử, công bằng; lợi ích xã hội và môi trường; trách nhiệm giải trình.",
    "Đạo luật AI của EU (_AI Act_, Quy định (EU) 2024/1689): quản lý theo mức rủi ro (cấm, rủi ro cao, rủi ro hạn chế, rủi ro tối thiểu).",
    "Việt Nam: Quyết định 127/QĐ-TTg ngày 26/01/2021 ban hành Chiến lược quốc gia về nghiên cứu, phát triển và ứng dụng trí tuệ nhân tạo đến năm 2030.",
    "ACM _Code of Ethics and Professional Conduct_ (2018): nghĩa vụ của người làm nghề máy tính (tránh gây hại, trung thực, tôn trọng quyền riêng tư...).",
  ] },
  { t: "h2", text: "4.3 AI đã được dùng thế nào trong việc của bạn (nói thật, nói rõ)" },
  { t: "bullets", items: [
    "Claude (trong Claude Code) đọc tài liệu và code, viết script phân tích, chạy thí nghiệm trên máy chủ theo quy tắc bạn đặt, soạn các file Word bằng script đọc số từ file kết quả.",
    "Bạn duyệt kế hoạch (chạy ở đâu, cách làm, bao lâu) trước khi chạy; mật khẩu chỉ dùng qua biến môi trường.",
    "Các lỗi của AI đã gặp và được sửa nhờ kiểm tra: một câu sai về lỗi cài tay trong file giải thích 29/11; lỗi tạo bộ test giống hệt nhau trong script hôm nay (phát hiện khi chạy thử, sửa trước khi chạy thật).",
    "Theo quyết định của bạn ngày 28/11, các commit không ghi dòng đồng tác giả AI. Vì vậy nên nêu việc dùng AI trong tiểu luận hoặc lời cảm ơn nếu môn học yêu cầu, để bảo đảm minh bạch.",
    "Bài thi tự luận không cho dùng AI: tài liệu này viết để bạn tự hiểu và tự nói lại được, không phải để học thuộc câu chữ của AI.",
  ] },
  { t: "h2", text: "4.4 Dàn ý trả lời một câu hỏi đạo đức AI" },
  { t: "numbered", instance: 2, items: [
    "Nêu vấn đề và nguyên tắc liên quan (ví dụ minh bạch, trách nhiệm, bảo mật).",
    "Giải thích vì sao nguyên tắc đó quan trọng (ai bị ảnh hưởng, rủi ro gì).",
    "Đưa một ví dụ thật (lấy từ dự án ở bảng 4.1).",
    "Nêu biện pháp cụ thể (kiểm chứng, công khai, giới hạn quyền, bảo vệ dữ liệu).",
    "Kết luận: AI là công cụ hỗ trợ, con người chịu trách nhiệm cuối cùng.",
  ] },
  { t: "info", title: "Ví dụ ngắn: “Sinh viên có nên dùng AI để làm tiểu luận không?”", lines: [
    "Có thể dùng như một công cụ, với ba điều kiện: (1) **minh bạch**: ghi rõ phần nào có AI hỗ trợ, theo quy định của môn; (2) **trách nhiệm**: tự kiểm chứng mọi số liệu, trích dẫn, vì AI có thể sai hay bịa; (3) **liêm chính**: không nộp nội dung mình không hiểu, không bịa kết quả.",
    "Ví dụ trong dự án của em: AI viết script và soạn báo cáo, nhưng số liệu đọc tự động từ file kết quả; một câu sai trong tài liệu do AI soạn đã được phát hiện khi đối chiếu bài báo gốc. Vì vậy người học vẫn phải hiểu và chịu trách nhiệm, và khi thi không có AI thì vẫn phải tự trình bày được.",
  ] },
  { t: "h2", text: "4.5 Câu hỏi luyện tập" },
  { t: "bullets", items: [
    "Thế nào là AI đáng tin cậy? Nêu các yêu cầu và cho ví dụ.",
    "Thiên lệch dữ liệu là gì? Ví dụ trong học máy và trong đánh giá phần mềm (mutant).",
    "Ai chịu trách nhiệm khi AI đưa ra kết quả sai trong một nghiên cứu?",
    "Dùng AI khi lập trình có rủi ro bảo mật nào? Cách phòng tránh?",
    "Có nên ghi AI là đồng tác giả không? Vì sao?",
  ] },
  { t: "h2", text: "4.6 Khi thầy gửi slide chương 16" },
  { t: "bullets", items: [
    "Đối chiếu danh sách nguyên tắc ở 4.1 với thuật ngữ của slide; bổ sung ý thầy nhấn mạnh.",
    "Chuẩn bị 2–3 ví dụ từ dự án cho mỗi nhóm câu hỏi trong bộ câu hỏi thầy gửi.",
    "Tự viết tay dàn ý 1 trang cho mỗi câu, vì thi không có tài liệu.",
  ] },

  // ================================================================ 5. FINAL PRESENTATION
  { t: "pagebreak" },
  { t: "h1", text: "Phần 5. Chuẩn bị buổi trình bày cuối kỳ (60–70% điểm)" },
  { t: "h2", text: "5.1 Cấu trúc đề xuất cho cả nhóm" },
  { t: "numbered", instance: 3, items: [
    "Bài toán: oracle, MT, câu hỏi “bộ test đã đủ tốt chưa”.",
    "Các thước đo được so sánh và cách đánh giá thước đo (cố định k, τ).",
    "Bộ dữ liệu MTEval: các tầng, các gói, Zenodo.",
    "Kiểm chứng dữ liệu (Nhóm 1): tái lập, ô không ổn định, lỗi đã sửa, đáp án mutant và lỗi cài tay.",
    "Kết quả RQ1–RQ3 (Nhóm 2).",
    "Hạn chế và hướng phát triển; câu hỏi.",
  ] },
  { t: "h2", text: "5.2 Phần của bạn (3–4 slide)" },
  { t: "table", head: ["Slide", "Nội dung", "Số liệu nên có"], widths: [16, 46, 38], rows: [
    ["1. Vì sao kiểm chứng dữ liệu", "Dữ liệu sai thì mọi kết luận về thước đo sai; ba mức A, B, C", "—"],
    ["2. Tái lập mức C", `${SIR.length} chương trình SIR, so từng file với Zenodo`, `File trùng byte, kill trùng, phần lõi trùng (bảng 2.4)`],
    ["3. Kill không ổn định và lỗi tìm ra", "Chạy lại 5 lần; schedule2 sai tỉ lệ; print_tokens dùng code cũ", `${vi(R._totalUnstable)} ô không ổn định`],
    ["4. Đáp án có đáng tin không", "Lỗi cài tay vs mutant vs lỗi thật; kết luận khi đổi đáp án", `${mullExact}/${seededN} lỗi cài tay là mutant Mull; SQLite ${rb.detected.length}/${rb.run} lỗi thật được phát hiện`],
  ] },
  { t: "h2", text: "5.3 Câu hỏi phản biện thường gặp" },
  { t: "bullets", items: [
    "“Mutant có thay được lỗi thật không?” → trả lời theo 2.7 và kết quả tuần này.",
    "“Dữ liệu của nhóm có tái lập được trên máy khác không?” → mức C, phần lõi, các chỗ đã sửa.",
    "“Kết luận có còn đúng với chương trình khác không?” → hạn chế 2.6; RQ2 cho thấy quy mô và kịch bản MR làm đổi kết quả.",
  ] },

  // ================================================================ 6. STUDY PLAN
  { t: "h1", text: "Phần 6. Kế hoạch ôn tập" },
  { t: "table", head: ["Khi nào", "Việc", "Trạng thái"], widths: [22, 58, 20], rows: [
    ["Trước họp 3/12", "Đọc “Đọc nhanh” của báo cáo tuần; chuẩn bị trình bày 3 phút kết quả tuần", cell("part", "Đang làm")],
    ["Sau họp 3/12", "Nhận phần viết paper; viết mục dữ liệu và giới hạn (lỗi cài tay, mutant)", cell("todo", "Chưa làm")],
    ["Khi có slide chương 16", "Cập nhật Phần 4; viết dàn ý tay cho từng câu hỏi", cell("todo", "Chờ slide")],
    ["Trước buổi trình bày", "Làm 3–4 slide phần của bạn (5.2); tập bài nói 2 phút (3.4)", cell("todo", "Chưa làm")],
    ["Trước thi tự luận", "Tự trả lời không nhìn tài liệu: bảng 2.7, 3.5, 4.5; viết tay dàn ý 3 câu", cell("todo", "Chưa làm")],
  ] },

  // ================================================================ APPENDICES
  { t: "pagebreak" },
  { t: "h1", text: "Phụ lục" },
  { t: "h2", text: "Phụ lục A. Các file đã làm, theo thời gian" },
  { t: "table", head: ["Ngày", "File", "Nội dung"], widths: [12, 50, 38], rows: [
    ["8/11", "`C:\\IT5440\\Metamorphic_Coverage_Bao_cao.docx`, `…_new.docx`, `Metamorphic Coverage – Báo cáo lần 1.pptx`", "Đọc hiểu bài MC, kiến thức nền chương 9"],
    ["13/11", "`C:\\IT5440\\De_cuong_nghien_cuu_RQ_phuong_phap.docx`, `Metamorphic_Coverage_Nhat_ky_thuc_nghiem.docx`, `Metamorphic_Coverage_Slide_hop_nhom.pptx`", "Đề cương RQ, nhật ký thực nghiệm, slide họp nhóm"],
    ["19/11", "`C:\\IT5440\\RQ1_NhomA_Nhiem_vu_va_Hien_trang.docx`, `RQ1_NhomA_Bao_cao_tien_do_2026-11-19.docx`", "Đội A, RQ1 của mc-validity"],
    ["20/11", "`C:\\IT5440\\RQ1_Mutant_treo_va_huong_xu_ly_2026-11-20.docx`, `De_xuat_chinh_RQ_*`, `Nhan_xet_dinh_huong_*`, `Tong_hop_nhan_xet_3_dinh_huong_2026-11-20.docx`", "Mutant treo; chỉnh RQ sau góp ý; nhận xét 3 định hướng"],
    ["28/11", "`C:\\IT5440\\NewProject\\Bao_cao_tai_lap_tcas_2026-11-28.docx`, `Bao_cao_tai_lap_SIR_2026-11-28.docx`", "Tái lập tcas; tái lập tot_info, replace"],
    ["29/11", "`C:\\IT5440\\NewProject\\Tong_hop_ket_qua_28-11-2026.docx`, `Giai_thich_du_an_MTEval_29-11-2026.docx`", "Tổng hợp kết quả, tin nhắn cho Chi/Huy; giải thích dự án"],
    ["1/12", "`C:\\IT5440\\NewProject\\Bao_cao_tuan_loi_cai_tay_mutant_01-12-2026.docx`", "Việc tuần này: lỗi cài tay, lỗi thật, mutant và bias"],
    ["1/12", "`C:\\IT5440\\NewProject\\Giai_thich_du_an_MTEval_01-12-2026.docx`", "File giải thích bản cập nhật"],
    ["1/12", "`C:\\IT5440\\NewProject\\Bao_cao_tong_hop_cuoi_ky_IT5440_01-12-2026.docx`", "Tài liệu này"],
    ["GitHub", "`png261/mteval`, nhánh `vietnnq-tcas-repro`: `runs/2026-11-28_*`, `runs/2026-12-01_seeded_faults_mutant_bias`", "Script, kết quả, log, README tiếng Việt"],
    ["Máy chủ", "intekcom `~/IT5440/mteval_repro`, `~/IT5440/mteval_bias_2026-12-01`", "Dữ liệu chạy đầy đủ"],
  ] },
  { t: "h2", text: "Phụ lục B. Tài liệu tham khảo chính" },
  { t: "refs", items: [
    "J. Ba, Y. Jiang, M. Rigger. Metamorphic Coverage. ISSTA 2026 (arXiv 2508.16307).",
    "T. Y. Chen, S. C. Cheung, S. M. Yiu. Metamorphic testing: a new approach for generating next test cases. HKUST-CS98-01, 1998.",
    "M. Hutchins, H. Foster, T. Goradia, T. Ostrand. Experiments on the effectiveness of dataflow- and controlflow-based test adequacy criteria. ICSE 1994.",
    "H. Do, S. Elbaum, G. Rothermel. Supporting controlled experimentation with testing techniques: an infrastructure and its potential impact. Empirical Software Engineering 10(4), 2005.",
    "J. H. Andrews, L. C. Briand, Y. Labiche. Is mutation an appropriate tool for testing experiments? ICSE 2005.",
    "R. Just và cộng sự. Are mutants a valid substitute for real faults in software testing? FSE 2014.",
    "M. Papadakis và cộng sự. Threats to the validity of mutation-based test assessment. ISSTA 2016.",
    "L. Inozemtseva, R. Holmes. Coverage is not strongly correlated with test suite effectiveness. ICSE 2014.",
    "X. Xie, W. E. Wong, T. Y. Chen, B. Xu. Metamorphic slice: an application in spectrum-based fault localization. IST 55(5), 2013.",
    "A. Denisov, S. Pankevich. Mull it over: mutation testing based on LLVM. ICST Workshops 2018.",
    "UNESCO. Recommendation on the Ethics of Artificial Intelligence. 2021.",
    "High-Level Expert Group on AI (EU). Ethics Guidelines for Trustworthy AI. 2019.",
  ] },
];

writeDoc({ title: "Báo cáo tổng hợp cuối kỳ IT5440", shortTitle: "IT5440 · Tổng hợp cuối kỳ · 01/12/2026",
  description: "Tổng hợp việc đã làm và chuẩn bị bài thi cuối kỳ IT5440", blocks, outPath: OUT })
  .then((p) => console.log("written", p));
