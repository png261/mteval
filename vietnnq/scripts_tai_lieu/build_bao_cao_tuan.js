// Weekly report (Vietnamese) of 01/12/2026 for the meeting of 21h Thursday 03/12: the two tasks of Việt in
// "việc tuần này.txt" (seeded faults and real faults; how the mutants are made and whether they bias the evaluation),
// as checklist tables plus the analysis of runs/2026-12-01_seeded_faults_mutant_bias.
//   node docs/build_bao_cao_tuan.js [output.docx]
// Every number is read from the run folder (summary.json, crosscheck_nhom2.json, seeded_labels.csv) or the repo.
const fs = require("fs");
const path = require("path");
const { execSync } = require("child_process");
const { writeDoc } = require("C:/IT5440/Project/docs/word/layout.js");
const D = require("./data_mteval.js");
const { need, vi, pct, sgn, NAME, SIR, ALL, J, BIAS_DIR, REPO } = D;

const OUT = process.argv[2] || "C:/IT5440/NewProject/Bao_cao_tuan_loi_cai_tay_mutant_01-12-2026.docx";
const B = D.bias();
const P = B.profile, S = B.sensitivity, CL = B.claims, AG = B.agreement, SD = B.seeded;
const XC = J(BIAS_DIR, "results", "crosscheck_nhom2.json");
const RES = path.join(D.RUNS, BIAS_DIR, "results");
need(fs.existsSync(path.join(RES, "seeded", "seeded_labels.csv")), "seeded_labels.csv missing");
const factory = execSync(`git -C "${REPO}" show origin/fix/audit-22-11:factory/release_v1/README.md`, { encoding: "utf8" });
const pin = (re, what) => { const m = factory.match(re); need(m, `factory README: ${what}`); return m[1].trim(); };
const pinSIR = pin(/\| SIR Siemens programs \(v2\.0, replace v2\.1\) \| ([^|]+)\|/, "SIR mirror");
const pinGrep = pin(/\| SIR grep \(v5, GNU grep 2\.4\.2\) \| ([^|]+)\|/, "grep");
const pinBa = pin(/\| Ba et al\. artifact \(Metamorphic Coverage, ISSTA 2026\) \| ([^|]+)\|/, "Ba et al. artifact");

// ------------------------------------------------------------------ labels
const KIND = { rel: "Đổi toán tử quan hệ (<, <=, >, >=, ==, !=)", logic: "Đổi toán tử logic (&& thành ||, && thành &)",
  arith: "Đổi phép toán số học hoặc phép gán (* thành -, += thành =, bỏ dấu trừ)", const: "Đổi hằng số (giá trị, #define, bảng, cỡ mảng)",
  operand: "Đổi biến, hằng ký hiệu hoặc kiểu dữ liệu", offby1: "Lệch một (chỉ số hoặc giới hạn ±1)",
  "cond-": "Thiếu một vế điều kiện (kể cả bỏ câu kiểm tra)", "cond+": "Thừa một vế điều kiện", "stmt-": "Thiếu câu lệnh",
  "stmt+": "Thừa câu lệnh hoặc nhãn case", expr: "Viết lại biểu thức theo cách khác", multi: "Sửa nhiều chỗ trong một bản" };
const MULL = { exact: "Trùng khớp: một mutant Mull tạo đúng thay đổi này", combo: "Tổ hợp: mỗi phần là một mutant Mull, nhưng bản lỗi gộp nhiều phần",
  effect: "Cùng hiệu ứng: mutant Mull khác nhưng tác dụng như nhau", family: "Cùng loại nhưng khác giá trị hoặc toán tử",
  none: "Mull không có toán tử loại này" };
const GT = { G1_MS_mt: "G1 · MS_mt: mọi mutant (đáp án Nhóm 2 đang dùng)", G2_MS_min: "G2 · chỉ mutant tối thiểu (bỏ mutant bị bao hàm)",
  G3_MS_dedup: "G3 · bỏ mutant trùng (mỗi tập kill một mutant)", G4_MS_core: "G4 · phần lõi: bỏ mutant có ô không ổn định hoặc timeout",
  G5_MS_default: "G5 · chỉ toán tử cxx_default (như tầng DBMS)", G6_MS_opbal: "G6 · mỗi toán tử nặng như nhau",
  G7_MS_strict: "G7 · kill chặt: bỏ ô vừa kill vừa crash/timeout", G8_FD_seeded: "G8 · lỗi cài tay của SIR" };
const GTS = Object.keys(GT);

// ------------------------------------------------------------------ derived numbers and the checks behind the text
const seededN = SD.n;
const seededDet = Object.values(SD.by_program).reduce((a, v) => a + v.detected, 0);
const mullN = (k) => (SD.mull[k] || { n: 0 }).n;
const kindN = (k) => (SD.kind[k] || { n: 0 }).n;
const killedSIR = SIR.reduce((a, s) => a + P[s].killed, 0), mutSIR = SIR.reduce((a, s) => a + P[s].mutants, 0);
const rb = B.sqlite_realbugs, sq = B.sqlancer;
const pctOf = (a, b) => pct(a / b);
const med = (xs) => { const s = [...xs].sort((a, b) => a - b); return s.length % 2 ? s[(s.length - 1) / 2] : (s[s.length / 2 - 1] + s[s.length / 2]) / 2; };
const ag = (design, g, key) => (AG[design][g] || {})[key];
const tally = (design, g, c) => CL[design][g][c] || {};
const fmtTally = (t) => `${t.holds || 0} giữ · ${t.fails || 0} ngược · ${t.unclear || 0} chưa rõ` + (t.undefined ? ` · ${t.undefined} không tính được` : "");
const countDefined = (design, g) => ALL.length - (tally(design, g, "mc_line_beats_stmt").undefined || 0);
const discBetween = SIR.map((s) => P[s].discriminating.k25.between);
const killedOnly = SIR.map((s) => P[s].killed);
const subsumed = ALL.map((s) => P[s].subsumed_share_of_killed);
const top2 = SIR.map((s) => P[s].top2_operator_share);
const sirLogic = SIR.reduce((a, s) => a + ((P[s].families.logical || {}).n || 0), 0);
need(sirLogic === 0 && ALL.every((s) => !(P[s].families.logical)), "the text says no subject has logical-operator mutants");
// dropping duplicates, unstable/timeout mutants or crash cells (G3, G4, G7) leaves the ranking unchanged on every
// package; keeping only the minimal mutants (G2) leaves it on most packages but moves it a lot on a few
const countingGT = ["G2_MS_min", "G3_MS_dedup", "G4_MS_core", "G7_MS_strict"];
const stableGT = ["G3_MS_dedup", "G4_MS_core", "G7_MS_strict"];
for (const g of countingGT) need(ag("cross", g, "ranking_tau_median") >= 0.7, `cross ${g}: ranking agreement below 0.7, text must change`);
for (const g of stableGT) need(ag("cross", g, "ranking_tau_min") >= 0.7, `cross ${g}: a package with ranking agreement below 0.7, text must change`);
const rk = (s, g, design = "cross") => S[s].designs[design].gt[g].ranking_tau_vs_G1;
const g2low = ALL.filter((s) => S[s].designs.cross.gt.G2_MS_min.defined && rk(s, "G2_MS_min") < 0.5);
need(g2low.length >= 1 && g2low.length <= 3, "G2: the text names the packages whose ranking moves a lot");
const g2lowTxt = g2low.map((s) => `${NAME[s]} (${vi(rk(s, "G2_MS_min"), 2)})`).join(", ");
const stableMin = Math.min(...stableGT.map((g) => ag("cross", g, "ranking_tau_min")));
// which packages change the conclusion "MC_line beats C_stmt" under each ground truth (cross design)
const chg = Object.fromEntries(GTS.slice(1).map((g) => [g, D.claimChanges(B, "cross", g)]));
need(["G3_MS_dedup", "G4_MS_core", "G5_MS_default", "G6_MS_opbal"].every((g) => chg[g].length === 0), "the text says G3-G6 change no conclusion");
const chgSIR = ["G2_MS_min", "G7_MS_strict"].flatMap((g) => chg[g]).filter((c) => SIR.includes(c.s));
need(chgSIR.length === 0, "the text says no SIR package changes its conclusion under G2 or G7");
need(chg.G7_MS_strict.some((c) => c.s === "sqlite") && chg.G2_MS_min.some((c) => c.s === "sqlite"), "the text says SQLite loses the MC_line advantage under G2 and G7");
const sqG1 = S.sqlite.designs.cross.gt.G1_MS_mt.metrics.MC_line, sqG2 = S.sqlite.designs.cross.gt.G2_MS_min.metrics.MC_line,
  sqG7 = S.sqlite.designs.cross.gt.G7_MS_strict.metrics.MC_line;
const dci = (m) => `${sgn(m.dtau)} [${sgn(m.dlo)}; ${sgn(m.dhi)}]`;
// seeded faults are harder than killed mutants (lower median p) in every SIR program; significant where p < 0.05
const harder = SIR.filter((s) => P[s].seeded.difficulty_detected.p.median < P[s].difficulty_killed.p.median);
const mwSig = SIR.filter((s) => (P[s].seeded.mannwhitney_p_killed_mutants_vs_detected_faults || {}).p_value < 0.05);
const lowDet = SIR.filter((s) => P[s].seeded.detected / P[s].seeded.versions < 0.5);
const fmtP = (p) => (p < 0.001 ? "< 0,001" : vi(p, 3));
need(ag("cross", "G8_FD_seeded", "gt_tau_with_G1_median") <= 0.5, "G8: the text says the seeded faults agree weakly with MS_mt");
const g1 = tally("cross", "G1_MS_mt", "mc_line_beats_stmt");
need((g1.holds || 0) > 0 && (g1.fails || 0) > 0, "the text says MC_line beats C_stmt on some programs and loses on others");
const holdsList = (design, g) => ALL.filter((s) => { const v = S[s].designs[design].gt[g]; return v && v.defined && v.claims.mc_line_beats_stmt === "holds"; });
const failsList = (design, g) => ALL.filter((s) => { const v = S[s].designs[design].gt[g]; return v && v.defined && v.claims.mc_line_beats_stmt === "fails"; });
need(XC && Object.values(XC).every((o) => Object.values(o).every((m) => m.match)), "cross-check with Nhóm 2 does not match");
const nXC = Object.values(XC).reduce((a, o) => a + Object.keys(o).length, 0);

// status cells
const FILL = { done: "E2F0D9", part: "FFF2CC", todo: "EDEDED", other: "DDEBF7" };
const st = (k, label, detail) => ({ text: `${k === "done" ? "☑" : "☐"} **${label}**${detail ? `\n${detail}` : ""}`, fill: FILL[k] });

const sensRow = (design, s) => {
  const d = S[s].designs[design];
  const c = (g) => { const v = d.gt[g]; if (!v || !v.defined) return "—"; const m = v.metrics.MC_line;
    if ([m.dtau, m.dlo, m.dhi].some((x) => x === null)) return "—"; return `${sgn(m.dtau)} [${sgn(m.dlo)}; ${sgn(m.dhi)}]`; };
  const top = (g) => { const v = d.gt[g]; return v && v.defined ? v.top[0] : "—"; };
  return [NAME[s], top("G1_MS_mt"), c("G1_MS_mt"), c("G2_MS_min"), c("G6_MS_opbal"), c("G8_FD_seeded")];
};

const blocks = [
  { t: "h1", text: "Báo cáo tuần 30/11–06/12: lỗi cài tay, lỗi thật và độ lệch (bias) của mutant" },
  { t: "p", text: "Phần việc của **Việt** (Nhóm 1) trong `việc tuần này.txt`, cho buổi họp **21h thứ Năm 03/12/2026**. Viết ngày 01/12/2026. Mọi con số do script đọc thẳng từ kết quả phân tích trên máy chủ intekcom (thư mục `runs/2026-12-01_seeded_faults_mutant_bias` của nhánh `vietnnq-tcas-repro`); dữ liệu là các gói MTEval v1 trên Zenodo, chỉ đọc." },
  { t: "ok", title: "Đọc nhanh: trả lời 2 câu hỏi được giao", lines: [
    `**Lỗi cài tay là gì?** Là lỗi do **người** cố ý viết vào chương trình để làm thí nghiệm (bộ Siemens, Hutchins và cộng sự, ICSE 1994): mỗi bản lỗi thường sửa một dòng; người làm chỉ giữ những lỗi mà từ 3 đến 350 test của SIR phát hiện được. Đó **không phải lỗi thật**, và theo Andrews và cộng sự (ICSE 2005) chúng khó phát hiện hơn lỗi thật. Trong 6 gói SIR có ${seededN} bản lỗi cài tay; các MR của MTEval phát hiện ${seededDet}.`,
    `**Lỗi cài tay có giống mutant không?** Đọc từng bản lỗi: chỉ **${mullN("exact")}/${seededN}** đúng là một mutant Mull; **${mullN("none")}/${seededN}** thuộc loại Mull **không có** (thiếu hoặc thừa điều kiện, câu lệnh, đổi biến, đổi && thành ||, lệch một...).`,
    `**Lấy thêm lỗi thật được không?** Bộ Siemens không có lỗi thật để lấy. SQLite **đã có** ${rb.entries} lỗi thật trong gói (danh sách bug của SQLancer) nhưng ${vi(P.sqlite.valid_pairs)} cặp test chỉ phát hiện ${rb.detected.length}/${rb.run} lỗi. DuckDB có ${sq.DuckDB.fixed_logic} lỗi logic đã sửa trong cùng danh sách; grep có lỗi thật trong CoREBench, DBGBench nhưng ở phiên bản grep khác. Có lỗi thôi chưa đủ: phải có cặp test phát hiện được chúng (mục 3).`,
    `**Mutant được cài thế nào?** Mull 0.34 thêm mọi mutant vào một chương trình, mỗi lần chạy bật một mutant. SIR dùng nhóm toán tử \`cxx_all\` và chạy mọi mutant; SQLite, DuckDB dùng \`cxx_default\` và lấy mẫu 2.000 mutant (khoảng ${pct(P.sqlite.mutants / P.sqlite.population)} của SQLite). Một mutant bị giết khi cặp test làm MR bị vi phạm.`,
    `**Có bias không?** Có, đo được: không có mutant đổi toán tử logic; 2 toán tử lớn nhất chiếm tới ${pct(Math.max(...top2))} mutant của một chương trình SIR; mutant thừa nhiều (tot_info: ${P.totinfo.killed} mutant bị giết, ${P.totinfo.minimal_sets} mutant tối thiểu); SIR và DBMS dùng hai bộ toán tử khác nhau.`,
    `**Bias có làm sai đánh giá không?** Chấm lại τ của 11 thước đo theo 8 đáp án, cùng cách lấy mẫu với Nhóm 2 (đã khớp ${nXC}/${nXC} số của báo cáo Q1–Q3). Bỏ mutant trùng, bỏ mutant không ổn định, bỏ kill lẫn crash (G3, G4, G7) thì xếp hạng thước đo gần như giữ nguyên ở **mọi** gói. Chỉ giữ **mutant tối thiểu** (G2) thì giữ ở đa số gói nhưng đổi mạnh ở ${g2lowTxt}. Đổi **bộ toán tử** (G5, G6) thì τ nhỏ đi. Dùng **lỗi cài tay** (G8) thì đáp án chỉ tương quan yếu với MS_mt và kết luận yếu đi. Kết luận “MC_line hơn C_stmt” phụ thuộc **chương trình** nhiều hơn phụ thuộc đáp án: giữ ở ${holdsList("cross", "G1_MS_mt").map((s) => NAME[s]).join(", ")}, ngược lại ở ${failsList("cross", "G1_MS_mt").map((s) => NAME[s]).join(", ")}. Ở 6 gói SIR kết luận này không đổi với mọi cách đếm mutant; riêng **SQLite mất lợi thế của MC_line** khi bỏ kill lẫn crash hoặc chỉ giữ mutant tối thiểu.`,
  ] },

  // ================================================================ 1. checklist
  { t: "h2", text: "1. Checklist theo việc được giao" },
  { t: "p", text: "Các việc của Nhóm 1 trong `việc tuần này.txt`; hai việc ghi “(Tôi làm)” là của bạn. Hai việc còn lại không thuộc phần của bạn; mục 6 ghi thông tin có sẵn có thể giúp người làm." },
  { t: "table", head: ["#", "Việc (nguyên văn)", "Trạng thái", "Đã có", "Còn thiếu / cần nhóm quyết"], widths: [4, 27, 15, 30, 24], rows: [
    ["1", "Làm rõ lỗi cài tay là gì? (Tôi làm)", st("done", "Xong"), `Định nghĩa, nguồn gốc, quy tắc chọn lỗi; phân loại ${seededN} bản lỗi; so với mutant (mục 2)`, "—"],
    ["1b", "Tìm hiểu xem lấy thêm được lỗi thật cho các bộ không có lỗi thật (Tôi làm)", st("part", "Một phần", "đã khảo sát"), `Nguồn lỗi thật cho từng bộ, số lượng, khó khăn; kiểm tra ${rb.entries} lỗi SQLite có sẵn (mục 3)`, "Chọn phương án (mục 3.4) rồi mới tích hợp; cần thời gian máy"],
    ["2", "Làm rõ version cụ thể của các chương trình…", st("other", "Không thuộc phần của bạn"), "Phiên bản ghim trong repo (mục 6)", "Người được giao trả lời"],
    ["3", "Làm rõ cách cài mutant thế nào? Có bị bias dẫn đến bước đánh giá sau có thể bị sai không? (Tôi làm)", st("done", "Xong"), "Quy trình Mull (mục 4); đo bias trên 8 gói; chấm lại theo 8 đáp án (mục 5)", "Nhóm 2 quyết định cách báo cáo (mục 5.5)"],
    ["4", "Tìm hiểu thêm các MR cho các bộ dataset…", st("other", "Không thuộc phần của bạn"), "Nguồn MR hiện dùng (mục 6)", "Người được giao trả lời"],
    ["—", "Nhóm tự check xem có thể cải thiện phần nào", st("done", "Có đề xuất"), "Đề xuất ở mục 3.4 và 5.5", "Họp 03/12"],
  ] },

  // ================================================================ 2. seeded faults
  { t: "h2", text: "2. Việc 1: lỗi cài tay là gì" },
  { t: "h3", text: "2.1 Nguồn gốc" },
  { t: "bullets", items: [
    "Năm 1994, nhóm nghiên cứu của Siemens (Hutchins, Foster, Goradia, Ostrand, ICSE 1994) cần nhiều chương trình có lỗi đã biết để hỏi: bộ test có độ phủ cao có bắt được nhiều lỗi hơn không. Họ lấy 7 chương trình C nhỏ (tcas, tot_info, replace, schedule, schedule2, print_tokens, print_tokens2) và **tự tay cài lỗi** vào đó.",
    "Theo mô tả của bộ dữ liệu: 10 người cài lỗi, phần lớn không biết việc của nhau; mục tiêu là lỗi **giống thật nhất có thể** theo kinh nghiệm của họ; mỗi bản lỗi thường chỉ sửa **một dòng** và chứa **một lỗi**; mỗi chương trình có từ 7 đến 41 bản lỗi.",
    "**Có chọn lọc:** họ chỉ giữ lỗi “không quá dễ, không quá khó”, tức là được phát hiện bởi **ít nhất 3 và nhiều nhất 350** test trong bộ test của chương trình. Bộ SIR còn ghi rằng 3 bản lỗi được cung cấp ban đầu thực ra tương đương chương trình gốc.",
    "Sau đó bộ Siemens được đưa lên kho SIR (Do, Elbaum, Rothermel, 2005) và trở thành dữ liệu chuẩn của rất nhiều nghiên cứu kiểm thử.",
  ] },
  { t: "h3", text: "2.2 So sánh ba loại lỗi" },
  { t: "table", head: ["", "Lỗi thật", "Lỗi cài tay", "Mutant"], widths: [16, 28, 28, 28], rows: [
    ["Ai tạo", "Lập trình viên vô tình, trong quá trình phát triển", "Nhà nghiên cứu cố ý viết", "Công cụ tự động (Mull) theo toán tử cố định"],
    ["Số lượng", "Ít, phải đi tìm (báo cáo lỗi + bản sửa)", "Vài chục mỗi chương trình", "Hàng trăm đến hàng chục nghìn"],
    ["Ưu điểm", "Đúng là cái cần bắt", "Gần lỗi thật hơn mutant về hình thức; có sẵn", "Nhiều, tự động, tái lập được"],
    ["Nhược điểm", "Hiếm, khó tái lập, phải có bản lỗi và bản sửa", "Có chọn lọc (3–350 test); kiểu lỗi theo thói quen người cài; khó phát hiện hơn lỗi thật (Andrews và cộng sự 2005)", "Chỉ những kiểu sửa mà toán tử tạo được; nhiều mutant thừa, mutant tương đương"],
    ["Trong MTEval", `Defect4MR (49 lỗi, bộ riêng); SQLite ${rb.entries} lỗi trong gói`, `${seededN} bản lỗi của 6 chương trình SIR (thư mục \`faults/\` của gói)`, `${vi(ALL.reduce((a, s) => a + P[s].mutants, 0))} mutant trong 8 gói`],
  ] },
  { t: "h3", text: "2.3 Lỗi cài tay trong các gói MTEval" },
  { t: "p", text: "Bước `faults` của quy trình biên dịch từng bản lỗi (clang-15 -O0) và chạy **mọi cặp hợp lệ** trên nó; bản lỗi bị phát hiện khi một cặp làm MR bị vi phạm (giống cách giết mutant). Bản gốc build cùng cách là đối chứng, không được phát hiện gì." },
  { t: "table", head: ["Chương trình", "Bản lỗi cài tay", "MR phát hiện", "Mutant", "Mutant bị giết"], widths: [20, 20, 20, 20, 20],
    rows: [...SIR.map((s) => [NAME[s], vi(P[s].seeded.versions), `${P[s].seeded.detected} (${pctOf(P[s].seeded.detected, P[s].seeded.versions)})`,
      vi(P[s].mutants), `${P[s].killed} (${pctOf(P[s].killed, P[s].mutants)})`]),
    ["**Tổng 6 chương trình**", `**${seededN}**`, `**${seededDet} (${pctOf(seededDet, seededN)})**`, `**${vi(mutSIR)}**`, `**${killedSIR} (${pctOf(killedSIR, mutSIR)})**`]] },
  { t: "p", text: `Ba MR mỗi chương trình (Xie và cộng sự, 2013) chỉ phát hiện được một phần lỗi cài tay; ở ${lowDet.map((s) => NAME[s]).join(", ")} hơn một nửa số lỗi không bị phát hiện. Đây là giới hạn của **MR**, không phải của lỗi: một lỗi làm hai phía của cặp sai giống nhau thì MR vẫn thỏa.` },
  { t: "h3", text: "2.4 Lỗi cài tay thực chất là những thay đổi gì" },
  { t: "p", text: `Script so từng bản lỗi với chương trình gốc (bỏ chú thích), rồi bạn đọc lại cả ${seededN} diff để gán loại thay đổi và xem Mull (bộ \`cxx_all\`, mutant bậc 1) có tạo được thay đổi đó không. Nhãn và lý do từng bản nằm trong \`results/seeded/seeded_labels.csv\`.` },
  { t: "table", head: ["Loại thay đổi", "Số bản", "MR phát hiện", "Mull tạo được (trùng khớp)"], widths: [52, 14, 16, 18],
    rows: Object.keys(KIND).filter((k) => kindN(k)).map((k) => [KIND[k], vi(kindN(k)), vi(SD.kind[k].detected), vi((SD.kind_x_mull[k] || {}).exact || 0)]) },
  { t: "table", head: ["Mull có tạo được không", "Số bản", "MR phát hiện"], widths: [64, 18, 18],
    rows: Object.keys(MULL).filter((k) => mullN(k)).map((k) => [MULL[k], `${mullN(k)} (${pctOf(mullN(k), seededN)})`, vi(SD.mull[k].detected)]) },
  { t: "bullets", items: [
    `Chỉ ${mullN("exact")} bản là đúng một mutant Mull (phần lớn là đổi toán tử quan hệ như \`>=\` thành \`>\`, và hằng số trong phép gán như 400 thành 401, đúng kiểu “lật bit thấp nhất” của \`cxx_assign_const\`).`,
    `${kindN("cond-") + kindN("stmt-")} bản là **thiếu điều kiện hoặc thiếu câu lệnh**; ${kindN("logic")} bản đổi \`&&\` thành \`||\`: Mull bộ \`cxx_all\` không có toán tử nào làm những việc này (chỉ xóa được lời gọi hàm void).`,
    "Đây đúng là loại lỗi Just và cộng sự (FSE 2014) thấy hay gắn với lỗi thật: đổi điều kiện, đổi toán tử quan hệ, xóa câu lệnh. Mull có toán tử quan hệ nhưng thiếu hai loại còn lại.",
  ] },
  { t: "h3", text: "2.5 Lỗi cài tay khó hay dễ phát hiện hơn mutant" },
  { t: "p", text: "Độ khó đo bằng p = tỉ lệ cặp hợp lệ phát hiện được (chỉ xét lỗi/mutant bị phát hiện ít nhất một lần), và q₂₅ = xác suất một bộ 25 cặp ngẫu nhiên phát hiện được." },
  { t: "table", head: ["Chương trình", "Mutant bị giết: p trung vị", "Lỗi cài tay: p trung vị", "Mutant: q₂₅ trung vị", "Lỗi cài tay: q₂₅ trung vị", "Kiểm định Mann–Whitney (p)"], widths: [16, 17, 17, 16, 16, 18],
    rows: SIR.map((s) => { const m = P[s].difficulty_killed, f = P[s].seeded.difficulty_detected; const mw = P[s].seeded.mannwhitney_p_killed_mutants_vs_detected_faults;
      return [NAME[s], pct(m.p.median, 2), f.p ? pct(f.p.median, 2) : "—", pct(m.q25.median, 0), f.q25 ? pct(f.q25.median, 0) : "—", mw ? fmtP(mw.p_value) : "ít dữ liệu"]; }) },
  { t: "p", text: `Ý nghĩa: ở ${harder.length}/${SIR.length} chương trình, lỗi cài tay bị phát hiện bởi tỉ lệ cặp **nhỏ hơn** mutant, tức là khó phát hiện hơn, khớp với nhận xét của Andrews và cộng sự (2005). Khác biệt có ý nghĩa thống kê ở ${mwSig.map((s) => NAME[s]).join(", ") || "không chương trình nào"}; các chương trình khác có quá ít lỗi được phát hiện để kết luận chắc. Điều quan trọng hơn nữa là **loại thay đổi khác nhau** (mục 2.4): bộ mutant không chứa phần lớn kiểu lỗi mà con người hay mắc. Riêng tot_info, mutant bị giết có p trung vị ${pct(P.totinfo.difficulty_killed.p.median, 0)}: phần lớn bị gần như mọi bộ test giết, nên ít giúp phân biệt bộ test tốt với bộ test kém.` },

  // ================================================================ 3. real faults
  { t: "h2", text: "3. Việc 1b: lấy thêm lỗi thật cho các bộ chưa có" },
  { t: "h3", text: "3.1 Hiện trạng" },
  { t: "bullets", items: [
    "**Defect4MR** (bộ riêng của MTEval, Zenodo 10.5281/zenodo.21203424): 49 lỗi thật của 20 thư viện tính toán khoa học, 34 lỗi đã kiểm hai nhánh (bản lỗi và bản sửa). Không có coverage theo từng test, nên chưa dùng được cho các thước đo dựa trên coverage.",
    `**SQLite**: gói (bản ${B.sqlite_meta.package_version}) **đã chứa** \`realbugs.json\`: ${rb.entries} lỗi logic SQLite do SQLancer tìm năm 2019–2020; mỗi lỗi build bản lỗi và bản sửa từ sqlite.org rồi chạy mọi cặp. ${rb.run} lỗi chạy được, ${rb.bug_test_reproduces} lỗi tái hiện được bằng test gốc trong báo cáo lỗi, nhưng **chỉ ${rb.detected.length} lỗi bị một cặp của bộ dữ liệu phát hiện** (“${rb.detected[0].title}”, ${rb.detected[0].pairs} cặp). README của repo vẫn ghi “Real-defect data in the package: none”.`,
    "**DuckDB, 6 chương trình SIR, grep**: không có lỗi thật. Các chương trình Siemens chỉ có lỗi cài tay; grep có lỗi cài tay qua `FaultSeeds.h`.",
  ] },
  { t: "h3", text: "3.2 Nguồn lỗi thật theo từng bộ" },
  { t: "table", head: ["Bộ", "Nguồn lỗi thật", "Số lượng", "Khó khăn", "Đánh giá"], widths: [13, 27, 17, 25, 18], rows: [
    ["tcas, tot_info, replace, schedule, schedule2, print_tokens, print_tokens2", "Không có: các chương trình viết cho thí nghiệm 1994, không có lịch sử phát triển thật. Thay thế: thêm chương trình mới có lỗi thật, như `space` của SIR, IntroClass, Codeflaws (lỗi của người lập trình trong bài tập, thi đấu)", "—", "Phải viết MR và sinh cặp cho chương trình mới", "Giữ lỗi cài tay, gọi đúng tên là lỗi cài tay"],
    ["grep (SIR, GNU grep 2.4.2)", "CoREBench (lỗi hồi quy thật của grep, findutils, make, coreutils); DBGBench (lỗi thật của find, grep, có bản vá, test, Docker)", "CoREBench 15 lỗi grep; DBGBench 13 lỗi grep", "Lỗi ở các phiên bản grep 2010–2012 (git), cách xa 2.4.2: phải build lại phiên bản và sinh cặp mới", "Khả thi, công sức trung bình"],
    ["SQLite", `Danh sách bug SQLancer (\`github.com/sqlancer/bugs\`, \`bugs.json\`)`, `${sq.SQLite.fixed} lỗi đã sửa, gồm ${sq.SQLite.fixed_logic} lỗi logic (đã có trong gói) và ${sq.SQLite.oracle_fixed.crash || 0} lỗi crash`, "Cặp test sinh cho bản mới; lỗi ở bản 2019–2020 cần câu truy vấn đặc biệt", "Có lỗi nhưng chưa phát hiện được (mục 3.3)"],
    ["DuckDB", "Cùng danh sách SQLancer", `${sq.DuckDB.fixed} lỗi đã sửa năm 2020: ${sq.DuckDB.fixed_logic} lỗi logic (TLP), ${sq.DuckDB.oracle_fixed.crash || 0} lỗi crash`, "Phiên bản DuckDB 2020 khác xa bản trong gói; build C++ lâu", "Khả thi nhưng tốn máy; nên thử trước 5–10 lỗi"],
    ["Z3, CVC4, TVM", "Danh sách bug trong bài Ba và cộng sự (ISSTA 2026) và các công cụ fuzzing tìm ra", "—", "Chưa có gói trong bản v1-preview", "Để phiên bản sau"],
  ] },
  { t: "h3", text: "3.3 Vì sao SQLite có lỗi thật mà vẫn chưa dùng được" },
  { t: "bullets", items: [
    `Trên ${rb.run} lỗi đã chạy, tổng cộng ${vi(rb.cells.pass)} lượt (cặp, lỗi) cho kết quả như nhau trên bản lỗi và bản sửa, ${vi(rb.cells.na)} lượt không chạy được trên bản cũ (lỗi cú pháp hoặc crash, vì cặp sinh cho bản mới), và chỉ ${rb.cells.detect} lượt phát hiện lỗi.`,
    "Lỗi thật của DBMS cần những câu truy vấn rất cụ thể (kiểu chỉ mục, collation, NULL...). Một bộ 6.000 cặp ngẫu nhiên hầu như không chạm tới đúng điều kiện đó.",
    "Hệ quả: không thể dùng tỉ lệ lỗi thật bị phát hiện làm đáp án cho SQLite hiện nay (hầu hết bộ test đều bằng 0). Đây là lý do mc-validity trước đây đã ghi trước rằng không kết luận về lỗi thật khi bộ cặp phát hiện quá ít lỗi.",
  ] },
  { t: "h3", text: "3.4 Đề xuất cho nhóm (cần quyết ở buổi họp)" },
  { t: "table", head: ["Phương án", "Làm gì", "Được gì", "Công sức"], widths: [16, 40, 26, 18], rows: [
    ["A. Ghi đúng tên", "Gọi lỗi SIR là “lỗi cài tay”, nói rõ trong bài báo rằng 6 chương trình SIR không có lỗi thật; báo cáo kết quả trên lỗi cài tay như một đáp án phụ (mục 5)", "Trung thực, làm ngay được", "Vài giờ viết"],
    ["B. Lỗi thật DBMS có thể phát hiện được", "Với mỗi lỗi thật SQLite/DuckDB: sinh cặp bằng SQLancer ngay trên bản lỗi (cùng MR) cho tới khi có cặp phát hiện, rồi chạy cả bản sửa (hai nhánh như Defect4MR); dùng làm bộ cặp riêng cho đánh giá", "Đáp án lỗi thật có độ phân giải; dùng lại `realbugs.py`, `fix_bisect.py` của mc-validity", "Vài ngày máy; build nhiều bản SQLite (nhanh), DuckDB (chậm)"],
    ["C. Thêm chương trình nhỏ có lỗi thật", "Thêm grep theo CoREBench/DBGBench, hoặc một bộ chương trình nhỏ có lỗi thật (IntroClass, Codeflaws) kèm MR", "Lỗi thật ở tầng nhỏ", "Một đến hai tuần (MR, cặp, coverage, kill)"],
  ] },
  { t: "p", text: "Đề xuất: làm ngay A; thử B với một mẫu nhỏ trước (ví dụ 10 lỗi SQLite) để đo xem có bao nhiêu lỗi được phát hiện; C để phiên bản sau." },

  // ================================================================ 4. how mutants are made
  { t: "h2", text: "4. Việc 2: mutant được cài thế nào" },
  { t: "h3", text: "4.1 Công cụ và cơ chế" },
  { t: "bullets", items: [
    "**Mull 0.34.2** (Denisov và Pankevich, ICSTW 2018) chạy như một plugin của trình biên dịch clang-15: khi biên dịch, nó chèn **mọi mutant** vào cùng một chương trình, mỗi mutant nằm sau một “công tắc”. Mỗi lần chạy, bật đúng một công tắc (biến môi trường mang tên mutant) là được một mutant. Mull dùng thông tin cây cú pháp của clang để bỏ các mutant không ứng với mã nguồn (junk).",
    "**Liệt kê:** `mull-runner --dry-run` cho danh sách mutant (tên toán tử, file, dòng, cột).",
    "**Chạy:** với mỗi mutant, chỉ chạy các cặp hợp lệ có ít nhất một phía chạy qua dòng bị sửa (theo coverage); bật mutant, chạy cả hai phía; **bị giết** khi đầu ra của hai phía vi phạm quan hệ của MR; crash và timeout được ghi riêng, không tính là giết.",
    "**Giới hạn:** mỗi phía 2 giây (SIR); một mutant bị timeout 50 lần thì dừng; đầu ra quá 16 MB bị cắt và tính là crash (từ 27/11).",
    "**Không có bước lọc mutant tương đương** (mutant cho kết quả giống hệt bản gốc với mọi đầu vào): chính `subject_meta.json` của các gói ghi điều này trong mục limitations.",
  ] },
  { t: "h3", text: "4.2 Bộ toán tử: hai tầng khác nhau" },
  { t: "table", head: ["", "SIR (6 chương trình)", "SQLite, DuckDB"], widths: [22, 39, 39], rows: [
    ["Nhóm toán tử Mull", "`cxx_all`: 40 toán tử (quan hệ, biên, số học, tăng/giảm, phép gán, hằng trong phép gán, bitwise, lời gọi hàm)", "`cxx_default`: 18 toán tử (quan hệ, biên, số học, tăng/giảm)"],
    ["Chọn mutant", "Toàn bộ mutant Mull tạo được", `Lấy mẫu đều 2.000 mutant (seed 2026) từ ${vi(P.sqlite.population)} (SQLite) và ${vi(P.duckdb.population)} (DuckDB); DuckDB còn ${vi(P.duckdb.mutants)} sau khi bỏ 5 mutant treo`],
    ["Không có", "Đổi toán tử logic (&&, ||), phủ định điều kiện, xóa câu lệnh nói chung (chỉ xóa lời gọi hàm void), đổi biến", "Như SIR, thêm: hằng trong phép gán, lời gọi hàm, bitwise"],
  ] },
  { t: "p", text: `Kiểm tra trên dữ liệu: không gói nào có mutant thuộc nhóm toán tử logic. Ở tcas, cách suy \`cxx_default\` từ tên toán tử khớp với trường \`cxx_default\` của gói trên cả ${P.tcas.mutants} mutant; các gói SIR khác không có trường này.` },

  // ================================================================ 5. bias
  { t: "h2", text: "5. Việc 2: mutant có gây bias làm sai bước đánh giá không" },
  { t: "h3", text: "5.1 Các nguồn bias và số đo trên dữ liệu" },
  { t: "table", head: ["Nguồn bias", "Cơ chế", "Đo được trên dữ liệu"], widths: [20, 40, 40], rows: [
    ["Bộ toán tử hẹp", "Chỉ những kiểu sửa mà toán tử làm được; thiếu đổi điều kiện, xóa câu lệnh, là những kiểu hay gắn với lỗi thật (Just và cộng sự 2014)", `0 mutant toán tử logic; chỉ ${mullN("exact")}/${seededN} lỗi cài tay trùng một mutant (mục 2.4)`],
    ["Toán tử lệch số lượng", "Vài toán tử sinh rất nhiều mutant (hằng trong phép gán, lời gọi hàm), nặng ký hơn trong MS_mt", `2 toán tử lớn nhất chiếm ${pct(Math.min(...top2))}–${pct(Math.max(...top2))} mutant mỗi chương trình SIR`],
    ["Mutant thừa", "Nhiều mutant bị giết bởi đúng cùng các cặp, hoặc bị một mutant khác bao hàm; được đếm nhiều lần (Papadakis và cộng sự 2016)", `Tỉ lệ mutant bị giết nhưng bị bao hàm: ${pct(Math.min(...subsumed))}–${pct(Math.max(...subsumed))} tùy gói`],
    ["Mutant không phân biệt được bộ test", "Mutant bị gần như mọi bộ 25 cặp giết, hoặc gần như không bộ nào giết, không giúp xếp hạng bộ test", `Ở SIR chỉ ${Math.min(...discBetween)}–${Math.max(...discBetween)} mutant mỗi chương trình có xác suất bị giết trong khoảng 5–95%`],
    ["Hai tầng khác toán tử và cách chọn", "SIR dùng cxx_all, chạy toàn bộ; DBMS dùng cxx_default, lấy mẫu ~10%", "So sánh nhỏ và lớn (RQ2) bị lẫn yếu tố này"],
    ["Kill lẫn crash, ô không ổn định", "Crash ở một phía làm đầu ra khác, trông như vi phạm MR; một số ô đổi kết quả giữa các lần chạy", `SQLite ${vi(P.sqlite.kill_cells_also_crash)}/${vi(P.sqlite.kill_cells)} ô kill cũng là ô crash hoặc timeout; DuckDB ${vi(P.duckdb.kill_cells_also_crash)}/${vi(P.duckdb.kill_cells)}; SIR: ô không ổn định ở replace, print_tokens (28/11)`],
    ["Mutant không chạy tới hoặc không giết được", "Có thể là mutant tương đương, hoặc MR không nhạy với chỗ sửa", `SQLite ${vi(P.sqlite.unreached)}/${vi(P.sqlite.mutants)} và DuckDB ${vi(P.duckdb.unreached)}/${vi(P.duckdb.mutants)} mutant không cặp nào chạy tới`],
    ["Đáp án dựa trên MR", "Chỉ lỗi làm MR vi phạm mới được tính; lỗi làm hai phía sai giống nhau không bao giờ bị giết", "Lỗi cài tay: MR phát hiện " + `${seededDet}/${seededN}`],
  ] },
  { t: "h3", text: "5.2 Hồ sơ mutant của từng gói" },
  { t: "table", head: ["Gói", "Mutant", "Bị giết", "Tập kill khác nhau", "Mutant tối thiểu", "Không chạy tới", "Chạy tới, không bị giết", "Phân biệt được (k=25)"], widths: [12, 11, 11, 13, 13, 12, 14, 14],
    rows: ALL.map((s) => [NAME[s], vi(P[s].mutants), vi(P[s].killed), vi(P[s].distinct_kill_sets), vi(P[s].minimal_sets), vi(P[s].unreached), vi(P[s].reached_not_killed), vi(P[s].discriminating.k25.between)]) },
  { t: "h3", text: "5.3 Kết luận có đổi khi đổi đáp án không" },
  { t: "p", text: `Cách làm: giống Nhóm 2 (báo cáo Q1–Q3 ngày 29/11): bộ test 25 cặp hợp lệ bốc ngẫu nhiên, seed 0. Thiết kế **cross** lấy 500 bộ từ mọi cặp; thiết kế **within** lấy 200 bộ trong từng MR rồi lấy trung bình τ theo MR. Với mỗi bộ, tính 11 thước đo bằng chính thư viện \`mteval\` (nhánh main) và 8 đáp án; tính Kendall τ, khoảng tin cậy bootstrap 95% (${vi(S.tcas.boot)} lần), và Δτ so với C_stmt. Kiểm tra chéo: 100 bộ đầu trùng đúng các bộ của Nhóm 2; τ của D_info, D_exec khớp ${nXC}/${nXC} số trong báo cáo của họ.` },
  { t: "table", head: ["Đáp án", "τ giữa đáp án này và G1 (trung vị các gói)", "Xếp hạng 11 thước đo giống G1: trung vị (gói thấp nhất)", "“MC_line hơn C_stmt” (số gói)"], widths: [32, 19, 23, 26],
    rows: GTS.map((g) => [GT[g], g === "G1_MS_mt" ? "1" : (ag("cross", g, "gt_tau_with_G1_median") === undefined ? "—" : vi(ag("cross", g, "gt_tau_with_G1_median"), 2)),
      g === "G1_MS_mt" ? "1" : (ag("cross", g, "ranking_tau_median") === undefined ? "—" : `${vi(ag("cross", g, "ranking_tau_median"), 2)} (${vi(ag("cross", g, "ranking_tau_min"), 2)})`), fmtTally(tally("cross", g, "mc_line_beats_stmt"))]) },
  { t: "p", text: "Cách đọc: cột 2 cho biết đáp án mới xếp hạng các bộ test giống MS_mt đến đâu; cột 3 cho biết thứ tự 11 thước đo (theo τ) có giữ như khi dùng MS_mt không (1 = giữ nguyên); cột 4 đếm số gói mà khoảng tin cậy của Δτ(MC_line − C_stmt) nằm hẳn trên 0 (giữ), hẳn dưới 0 (ngược) hay chứa 0 (chưa rõ)." },
  { t: "p", text: "Bảng trên là thiết kế cross. Thiết kế within cho cùng xu hướng:" },
  { t: "table", head: ["Đáp án", "τ với G1 (trung vị)", "Xếp hạng giống G1 (trung vị)", "“MC_line hơn C_stmt”"], widths: [34, 20, 20, 26],
    rows: GTS.map((g) => [GT[g], g === "G1_MS_mt" ? "1" : (ag("within", g, "gt_tau_with_G1_median") === undefined ? "—" : vi(ag("within", g, "gt_tau_with_G1_median"), 2)),
      g === "G1_MS_mt" ? "1" : (ag("within", g, "ranking_tau_median") === undefined ? "—" : vi(ag("within", g, "ranking_tau_median"), 2)), fmtTally(tally("within", g, "mc_line_beats_stmt"))]) },
  { t: "p", text: "Theo từng gói (thiết kế cross): thước đo đứng đầu với G1, và Δτ = τ(MC_line) − τ(C_stmt) kèm khoảng tin cậy 95% với 4 đáp án:" },
  { t: "table", head: ["Gói", "Đứng đầu (G1)", "Δτ với G1", "Δτ với G2 (tối thiểu)", "Δτ với G6 (cân bằng toán tử)", "Δτ với G8 (lỗi cài tay)"], widths: [12, 14, 18, 18, 19, 19],
    rows: ALL.map((s) => sensRow("cross", s)) },
  { t: "h3", text: "5.4 Trả lời câu hỏi: bias có làm sai bước đánh giá không" },
  { t: "numbered", instance: 1, items: [
    `**Phần lớn các cách đếm mutant không đổi kết luận.** Bỏ mutant trùng, bỏ mutant không ổn định hoặc timeout, hay bỏ kill lẫn crash thì xếp hạng 11 thước đo gần như giữ nguyên ở mọi gói (τ xếp hạng thấp nhất ${vi(stableMin, 2)}). Chỉ giữ mutant tối thiểu thì xếp hạng giữ ở đa số gói (trung vị ${vi(ag("cross", "G2_MS_min", "ranking_tau_median"), 2)}) nhưng đổi mạnh ở ${g2lowTxt}: ở đó tập mutant tối thiểu nhỏ (${g2low.map((s) => `${NAME[s]} ${P[s].minimal_sets} trên ${P[s].killed} mutant bị giết`).join("; ")}), đáp án thô hơn. Về kết luận cụ thể “MC_line hơn C_stmt”: ở cả 6 gói SIR không đổi với mọi cách đếm; các gói đổi là ${D.changeTxt(chg.G2_MS_min)} với mutant tối thiểu, và ${D.changeTxt(chg.G7_MS_strict)} khi bỏ kill lẫn crash. Ở SQLite, Δτ của MC_line so với C_stmt là ${dci(sqG1)} với MS_mt, nhưng ${dci(sqG7)} khi bỏ kill lẫn crash và ${dci(sqG2)} với mutant tối thiểu: lợi thế của MC ở SQLite dựa một phần vào các kill lẫn crash và các mutant thừa. Vì vậy nên báo cáo cả MS_mt, MS_mt_min và kill chặt, như Papadakis và cộng sự (2016) khuyên.`,
    `**Bộ toán tử làm kết quả yếu đi.** Chỉ giữ toán tử cxx_default, hoặc cho mỗi toán tử nặng như nhau, thì τ của các thước đo nhỏ đi và xếp hạng đổi nhiều hơn (trung vị ${vi(ag("cross", "G6_MS_opbal", "ranking_tau_median"), 2)} với G6). Hai tầng SIR và DBMS lại dùng hai bộ toán tử khác nhau, nên khi so nhỏ với lớn (RQ2) nên tính SIR với cxx_default để cùng điều kiện.`,
    `**Đáp án lỗi cài tay khác hẳn đáp án mutant.** τ giữa hai đáp án chỉ khoảng ${vi(ag("cross", "G8_FD_seeded", "gt_tau_with_G1_median"), 2)} (trung vị). Với lỗi cài tay, “MC_line hơn C_stmt” giữ ở ${(tally("cross", "G8_FD_seeded", "mc_line_beats_stmt").holds || 0)}/${countDefined("cross", "G8_FD_seeded")} chương trình tính được. Nguyên nhân: mỗi chương trình chỉ có vài lỗi được phát hiện, và lỗi cài tay là kiểu thay đổi khác (mục 2.4).`,
    `**Chương trình quyết định nhiều hơn đáp án.** Với cùng đáp án G1, MC_line hơn C_stmt ở ${holdsList("cross", "G1_MS_mt").map((s) => NAME[s]).join(", ")} nhưng kém hơn ở ${failsList("cross", "G1_MS_mt").map((s) => NAME[s]).join(", ")}. Gộp nhiều chương trình thành một con số trung bình sẽ che điều này.`,
    "**Kết luận:** có bias đo được. Ở 6 chương trình SIR, các cách đếm mutant không làm đổi kết luận của Nhóm 2; ở SQLite, kết luận MC hơn coverage dựa một phần vào kill lẫn crash và mutant thừa, nên chưa chắc. Điều cần nói rõ trong bài báo: kết luận đúng **cho mutant Mull** trên các chương trình đã chọn; với lỗi cài tay, kết luận yếu hoặc không xác định; lỗi thật chưa đủ để kiểm.",
  ] },
  { t: "h3", text: "5.5 Đề xuất cho Nhóm 2 và bài báo" },
  { t: "bullets", items: [
    "Báo cáo kết quả chính với MS_mt, kèm một bảng độ nhạy: MS_mt_min (đã có trong thư viện), kill chặt (kill_matrix_strict), và lỗi cài tay cho 6 chương trình SIR. Có thể dùng thẳng các file `results/sensitivity/` của thư mục kết quả.",
    "Khi so SIR với DBMS (RQ2), tính SIR chỉ với mutant cxx_default để hai tầng cùng bộ toán tử.",
    "Báo cáo theo từng chương trình trước khi gộp; nêu rõ chương trình nào MC thắng, chương trình nào thua.",
    "Mục giới hạn của bài báo: không lọc mutant tương đương; thiếu toán tử logic và xóa câu lệnh; lỗi SIR là lỗi cài tay; lỗi thật SQLite gần như không được phát hiện; DBMS lấy mẫu ~10% mutant.",
    "Sửa README: gói SQLite **có** dữ liệu lỗi thật (`realbugs.json`), dù chưa dùng được làm đáp án.",
  ] },

  // ================================================================ 6. the two other tasks
  { t: "h2", text: "6. Thông tin sẵn có cho hai việc còn lại của Nhóm 1" },
  { t: "table", head: ["Việc", "Thông tin trong repo (factory/release_v1/README.md, nhánh fix/audit-22-11)"], widths: [26, 74], rows: [
    ["Version của các chương trình", `SIR Siemens v2.0 (replace v2.1): ${pinSIR}. grep v5 (GNU grep 2.4.2): ${pinGrep}. SQLite, DuckDB: theo artifact của Ba và cộng sự (${pinBa}); cặp SQLite sinh cho check-in SQLite 0450236c (ghi trong mục real_bugs của gói). Chưa có giải thích vì sao chọn các phiên bản này: đó là câu hỏi người được giao cần trả lời.`],
    ["Nguồn MR", "SIR: 3 MR mỗi chương trình theo Xie, Wong, Chen, Xu (IST 2013, mục 4.1.3). grep: 6 MR (Xie 2013 MR1–3; Cao 2013 MR1, 3, 6). SQLite, DuckDB: 6 MR của SQLancer theo artifact Ba và cộng sự (aggregate, distinct, groupby, having, norec, where)."],
  ] },

  // ================================================================ 7. how to rerun
  { t: "h2", text: "7. Cách làm và cách chạy lại" },
  { t: "bullets", items: [
    "Máy chủ intekcom, thư mục `~/IT5440/mteval_bias_2026-12-01`; image `python:3.12-slim` với venv có sẵn, không mạng, ghim CPU, giới hạn RAM; các gói chỉ đọc (6 gói SIR tải từ Zenodo ngày 28/11; gói SQLite, DuckDB trong `~/.cache/mteval/subjects`, do thành viên khác tải, chỉ đọc, đã hỏi bạn trước).",
    "Script: `mutant_profile.py` (hồ sơ mutant và lỗi cài tay), `seeded_diffs.py` và `seeded_labels.py` (so và gán nhãn lỗi cài tay), `gt_sensitivity.py` (chấm lại theo 8 đáp án), `crosscheck_nhom2.py` (đối chiếu Nhóm 2), `summarize_bias.py` (tổng hợp); chạy qua `run_bias.sh`.",
    "Danh sách bug SQLancer tải từ `raw.githubusercontent.com/sqlancer/bugs` ngày 01/12/2026, mã băm trong README của thư mục kết quả.",
  ] },

  // ================================================================ appendices
  { t: "h2", text: "Phụ lục A. Tin nhắn gửi nhóm" },
  { t: "code", lines: [
    "Chào Chi và cả nhóm,",
    "Em gửi kết quả 2 việc tuần này (lỗi cài tay / lỗi thật; cách cài mutant và bias). Chi tiết: báo cáo Word đính kèm",
    "và nhánh vietnnq-tcas-repro, thư mục runs/2026-12-01_seeded_faults_mutant_bias.",
    `1) Lỗi cài tay = lỗi do người viết (Siemens 1994), chọn lọc theo 3–350 test, không phải lỗi thật. ${seededN} bản ở 6 gói SIR, MR phát hiện ${seededDet}.`,
    `   Chỉ ${mullN("exact")}/${seededN} bản là một mutant Mull; ${mullN("none")}/${seededN} thuộc loại Mull không có (thiếu điều kiện/câu lệnh, && -> ||, ...).`,
    `2) Lỗi thật: SIR Siemens không có. Gói SQLite đã có ${rb.entries} lỗi thật nhưng pool chỉ phát hiện ${rb.detected.length}/${rb.run}.`,
    `   DuckDB có ${sq.DuckDB.fixed_logic} lỗi logic trong danh sách SQLancer. Đề xuất: A ghi đúng tên ngay; B thử sinh cặp trên bản lỗi với ~10 lỗi SQLite.`,
    "3) Bias: chấm lại 11 metric theo 8 đáp án, cùng setup Nhóm 2 (khớp số của báo cáo Q1-Q3). Bỏ mutant trùng,",
    "   phần lõi, kill chặt: xếp hạng gần như không đổi ở mọi gói; chỉ giữ mutant tối thiểu: đổi mạnh ở " + g2low.map((s) => NAME[s]).join(", ") + ";",
    "   bộ toán tử làm tau nhỏ đi; lỗi cài tay cho kết luận yếu hơn. MC_line > C_stmt phụ thuộc chương trình nhiều hơn đáp án;",
    "   ở SIR không đổi với mọi cách đếm, riêng SQLite mất lợi thế của MC khi bỏ kill lẫn crash hoặc chỉ giữ mutant tối thiểu.",
    "   Đề xuất cho paper: bảng độ nhạy (MS_mt, MS_mt_min, strict, lỗi cài tay), SIR dùng cxx_default khi so với DBMS.",
    "Em sẽ trình bày ngắn ở buổi họp 21h thứ Năm. Cảm ơn mọi người.",
  ] },
  { t: "h2", text: "Phụ lục B. Tài liệu tham khảo" },
  { t: "refs", items: [
    "M. Hutchins, H. Foster, T. Goradia, T. Ostrand. Experiments on the effectiveness of dataflow- and controlflow-based test adequacy criteria. ICSE 1994.",
    "H. Do, S. Elbaum, G. Rothermel. Supporting controlled experimentation with testing techniques: an infrastructure and its potential impact. Empirical Software Engineering 10(4), 2005.",
    "J. H. Andrews, L. C. Briand, Y. Labiche. Is mutation an appropriate tool for testing experiments? ICSE 2005.",
    "R. Just, D. Jalali, L. Inozemtseva, M. D. Ernst, R. Holmes, G. Fraser. Are mutants a valid substitute for real faults in software testing? FSE 2014.",
    "M. Papadakis và cộng sự. Threats to the validity of mutation-based test assessment. ISSTA 2016.",
    "P. Ammann, M. E. Delamaro, J. Offutt. Establishing theoretical minimal sets of mutants. ICST 2014.",
    "T. T. Chekam, M. Papadakis, Y. Le Traon, M. Harman. An empirical study on mutation, statement and branch coverage fault revelation that avoids the unreliable clean program assumption. ICSE 2017.",
    "A. Denisov, S. Pankevich. Mull it over: mutation testing based on LLVM. ICST Workshops 2018; tài liệu Mull, mục “Supported Mutation Operators”.",
    "X. Xie, W. E. Wong, T. Y. Chen, B. Xu. Metamorphic slice: an application in spectrum-based fault localization. IST 55(5), 2013.",
    "M. Böhme, A. Roychoudhury. CoREBench: studying complexity of regression errors. ISSTA 2014; M. Böhme và cộng sự. Where is the bug and how is it fixed? (DBGBench). ESEC/FSE 2017.",
    "M. Rigger, Z. Su. Detecting optimization bugs in database engines via NoREC. ESEC/FSE 2020; Finding bugs in database systems via query partitioning (TLP). OOPSLA 2020; danh sách bug: github.com/sqlancer/bugs.",
    "J. Ba, Y. Jiang, M. Rigger. Metamorphic Coverage. ISSTA 2026.",
  ] },
];

writeDoc({ title: "Báo cáo tuần: lỗi cài tay, lỗi thật, bias của mutant", shortTitle: "Nhóm 1 · Việt · Báo cáo tuần 01/12/2026",
  description: "Lỗi cài tay, lỗi thật và độ lệch của mutant trong MTEval", blocks, outPath: OUT }).then((p) => console.log("written", p));
