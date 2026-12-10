// Word document (Vietnamese) for Việt (Nhóm 1, IT5440): the MTEval project explained from the start to the end, in the
// order the user asked for: A. the whole project (course, background, MTEval, Zenodo, the SIR programs), B. the part of
// Nhóm 1, C. the user's own part (what was done 28-29/11, results, findings, next steps, exam questions), glossary.
// Version of 01/12/2026 (build_giai_thich.js made the version of 29/11): corrected section on seeded faults, the RQs
// of MTEval from the second group report, Nhóm 2's report of 29/11, the work of the week 30/11-06/12 (section A8).
//   node docs/build_giai_thich_v2.js [output.docx]
// Numbers are read from the run folders of the branch (runs/2026-11-28_*/results, runs/2026-12-01_*/results), the
// repo README and docs/PROTOCOL.md, not typed in; the script stops when a sentence no longer matches the data.
const fs = require("fs");
const path = require("path");
const { writeDoc } = require("C:/IT5440/Project/docs/word/layout.js");
const DM = require("./data_mteval.js");

const REPO = "C:/IT5440/NewProject/mteval";
const RUNS = path.join(REPO, "runs");
const OUT = process.argv[2] || "C:/IT5440/NewProject/Giai_thich_du_an_MTEval_01-12-2026.docx";
const S2 = DM.slides2();       // RQs and key numbers of the second group report
const BI = DM.bias();          // week 30/11-06/12: seeded faults, real faults, mutant bias
const seededN = BI.seeded.n;
const seededDet = Object.values(BI.seeded.by_program).reduce((a, v) => a + v.detected, 0);
const mullExact = BI.seeded.mull.exact.n, mullNone = BI.seeded.mull.none.n;
const RB = BI.sqlite_realbugs;
// checks behind the sentences of section A8 (same data as the weekly report)
for (const g of ["G2_MS_min", "G3_MS_dedup", "G4_MS_core", "G7_MS_strict"]) {
  if (!(BI.agreement.cross[g].ranking_tau_median >= 0.7)) throw new Error(`A8: counting choice ${g} changes the ranking`);
}
if (!(BI.agreement.cross.G8_FD_seeded.gt_tau_with_G1_median <= 0.5)) throw new Error("A8: seeded faults agree with MS_mt");
if (!((BI.claims.cross.G1_MS_mt.mc_line_beats_stmt.holds || 0) > 0 && (BI.claims.cross.G1_MS_mt.mc_line_beats_stmt.fails || 0) > 0)) {
  throw new Error("A8: the text says the result depends on the program");
}
for (const g of ["G2_MS_min", "G3_MS_dedup", "G4_MS_core", "G5_MS_default", "G6_MS_opbal", "G7_MS_strict"]) {
  if (DM.claimChanges(BI, "cross", g).some((c) => DM.SIR.includes(c.s))) throw new Error(`A8: a SIR package changes its conclusion under ${g}`);
}
if (!DM.claimChanges(BI, "cross", "G7_MS_strict").some((c) => c.s === "sqlite")) throw new Error("A8: the text says SQLite changes under G7");
const J = (...p) => JSON.parse(fs.readFileSync(path.join(RUNS, ...p), "utf8"));
const vi = (x, nd = 0) => Number(x).toLocaleString("vi-VN", { minimumFractionDigits: nd, maximumFractionDigits: nd });
const pct = (x, nd = 0) => `${vi(100 * x, nd)}%`;
const listM = (xs) => xs.map((k) => `m${k}`).join(", ");
const need = (cond, msg) => { if (!cond) throw new Error(msg); };

// ------------------------------------------------------------------ data: the six SIR programs
const D1 = "2026-11-28_tcas_repro/results", D2 = "2026-11-28_totinfo_replace_repro/results";
const D3 = "2026-11-28_schedule_schedule2_printtokens_repro/results", DS = "2026-11-28_kill_stability/results";
const OLD = ["tcas", "totinfo", "replace"], NEW = ["schedule", "schedule2", "printtokens"], PROGS = [...OLD, ...NEW];
const NAME = { tcas: "tcas", totinfo: "tot_info", replace: "replace", schedule: "schedule", schedule2: "schedule2", printtokens: "print_tokens" };
// schedule2 = the run with sir_gen.py set back to the ratio of the Zenodo package (1.00); schedule2_repo = code of the repo
const SUM = { tcas: J(D1, "summary.json"), totinfo: J(D2, "summary_totinfo.json"), replace: J(D2, "summary_replace.json"),
  schedule: J(D3, "summary_schedule.json"), schedule2: J(D3, "summary_schedule2_r100.json"), printtokens: J(D3, "summary_printtokens.json") };
const refMeta = (p) => (p === "tcas" ? SUM.tcas.ref_meta : SUM[p].ref);
const info = {};
for (const p of PROGS) {
  const s = SUM[p], rc = refMeta(p).counts;
  const pool = new Set(Object.values(s.gen_stats).map((m) => m.eligible + m.ineligible + (m.same_input || 0)));
  need(pool.size === 1, `${p}: the MRs disagree on the size of the SIR test pool`);
  const pairs = Object.values(s.gen_stats).reduce((a, m) => a + m.eligible, 0);
  need(pairs === rc.pairs && s.clean.pass === rc.valid_pairs && s.mutants.n === rc.mutants_population, `${p}: rebuilt counts differ from the Zenodo package`);
  info[p] = { pool: [...pool][0], faults: s.faults.versions, pairs, valid: rc.valid_pairs, mutants: rc.mutants_population };
  need(pairs < 3 * info[p].pool, `${p}: the text says there are fewer pairs than 3 x tests`);
}

// file comparisons with the Zenodo packages
const files = { tcas: J(D1, "cmp_ref_vs_L1.json"), totinfo: J(D2, "cmp_ref_vs_totinfo.json"), replace: J(D2, "cmp_ref_vs_replace.json"),
  schedule: J(D3, "cmp_ref_vs_schedule.json"), schedule2: J(D3, "cmp_ref_vs_schedule2_r100.json"),
  schedule2_repo: J(D3, "cmp_ref_vs_schedule2.json"), printtokens: J(D3, "cmp_ref_vs_printtokens.json") };
const diffList = (c) => c.files.byte_different;
for (const c of Object.values(files)) need(Array.isArray(diffList(c)) && diffList(c).length + c.files.byte_identical === c.files.ref, "a comparison file without the full list");
const frac = (f) => `${vi(f.byte_identical)}/${vi(f.ref)}`;
const isInput = (f) => f === "pairs.json" || f === "clean.json" || f.startsWith("elements") || f.startsWith("fu/");
for (const p of PROGS) need(!diffList(files[p]).some(isInput), `${p}: an input file (pairs, fu/, coverage, clean) differs from Zenodo`);
need(!diffList(files.printtokens).some((f) => f.startsWith("faults/")), "print_tokens: a seeded-fault file differs");
const fuDiff2 = diffList(files.schedule2_repo).filter((f) => f.startsWith("fu/")).length;
const l12 = SUM.tcas.cmp_L1_vs_L2.files;  // tcas built on two Docker images
need(l12.byte_identical === l12.ref, "tcas: the two images differ");
// repacking with the newest code 17054f6
const repack = Object.fromEntries(OLD.map((p) => [p, J(D3, `cmp_ref_vs_${p}_17054f6.json`).files]));
const tcasLeft = repack.tcas.byte_different;
need(JSON.stringify(tcasLeft) === JSON.stringify(["MANIFEST.sha256", "README.md", "subject_meta.json"]), "tcas repack: other files differ");
const tcasMeta = J(D3, "meta_diff_ref_vs_tcas_17054f6.json");
need(tcasMeta.length === 1 && tcasMeta[0].field === "kill_stability", "tcas repack: subject_meta differs in more than kill_stability");

// kill data, re-runs (5 verdicts per cell) and the stable, timeout-free core
const kd = { totinfo: J(D2, "kill_diff_totinfo.json"), replace: J(D2, "kill_diff_replace.json"), schedule: J(D3, "kill_diff_schedule.json"),
  schedule2: J(D3, "kill_diff_schedule2_r100.json"), printtokens: J(D3, "kill_diff_printtokens.json") };
const stab = Object.fromEntries(PROGS.map((p) => [p, OLD.includes(p) ? J(DS, `stability_${p}.json`) : J(D3, `stability_${p}.json`)]));
const core = Object.fromEntries(PROGS.map((p) => [p, (OLD.includes(p) ? J(DS, `mutant_filter_${p}.json`) : J(D3, `mutant_filter_${p}.json`)).rest]));
need(core.tcas.mutants === info.tcas.mutants && core.tcas.identical_to_zenodo === info.tcas.mutants, "tcas: not every mutant identical");
const killSame = (p) => (p === "tcas" ? `${info.tcas.mutants}/${info.tcas.mutants}` : `${kd[p].same_kill_data}/${kd[p].mutants}`);
const unstable = (p) => stab[p].mutants.unstable_cells;
const totUnstable = PROGS.reduce((a, p) => a + unstable(p), 0);
need(PROGS.every((p) => unstable(p) <= unstable("replace")), "the text says replace has the most unstable cells");
const coreTxt = (ps) => ps.map((p) => `${NAME[p]} ${core[p].identical_to_zenodo}/${core[p].mutants}`).join(", ");
const coreFull = PROGS.filter((p) => core[p].identical_to_zenodo === core[p].mutants);
need(coreFull.length === PROGS.length - 1 && !coreFull.includes("printtokens"), "core: the text says only print_tokens differs");
const uf = J(D3, "unflagged_vs_zenodo_printtokens.json");
need(JSON.stringify(uf.mutants_differing_without_any_unstable_cell) === JSON.stringify(core.printtokens.differing), "print_tokens: core mutants that differ");
const coreDiffTxt = core.printtokens.differing.map((k) => `m${k} lệch ${uf.per_mutant[String(k)].differing} ô`).join(", ");
const s2diff = Object.keys(kd.schedule2.differ).map(Number);
need(s2diff.every((k) => stab.schedule2.per_mutant_unstable[String(k)]), "schedule2: a differing mutant without unstable cells");
const skipPT = stab.printtokens.units.skipped_mutants;
const ptDur = J(D3, "kill_durations_printtokens.json");
const hm = (s) => `${Math.floor(s / 3600)} giờ ${Math.round((s % 3600) / 60)} phút`;
const tcOOB = J(D1, "oob_impact.json");
const pkgVersion = SUM.tcas.ref_meta.package_version;
const ksCells = SUM.tcas.ref_meta.kill_stability.cells;
const seedMeta = SUM.tcas.ref_meta.runtime.pair_generation_seed;
const missP = Math.pow(0.9, 5);  // a cell that flips 1 run in 10 still shows one verdict in all 5 runs
const mutMin = Math.min(...PROGS.map((p) => info[p].mutants)), mutMax = Math.max(...PROGS.map((p) => info[p].mutants));

// ------------------------------------------------------------------ data: repo README and protocol
const README = fs.readFileSync(path.join(REPO, "README.md"), "utf8");
const readmeRow = (name) => {
  const l = README.split("\n").find((x) => x.startsWith(`| **${name}** |`));
  need(l, `README: no row for ${name}`);
  const c = l.split("|").map((x) => x.trim());  // | Subject | Tier | Domain | MRs | pairs (valid) | Mutants | Killed | Reached | Audit | Package |
  const num = (s) => Number(s.replace(/,/g, ""));
  return { mrs: num(c[4]), pairs: num(c[5].split(" ")[0]), mutants: num(c[6]), mb: Number((c[10].match(/\(([\d.]+) MB\)/) || [])[1]) };
};
const big = { SQLite: readmeRow("SQLite"), DuckDB: readmeRow("DuckDB"), tcas: readmeRow("tcas") };
need(big.SQLite.pairs === big.DuckDB.pairs && big.SQLite.mrs === big.DuckDB.mrs, "README: SQLite and DuckDB differ in pairs or MRs");
need([big.SQLite.mb, big.DuckDB.mb, big.tcas.mb].every(Number.isFinite), "README: package sizes");
need(big.tcas.pairs === info.tcas.pairs && big.tcas.mutants === info.tcas.mutants, "README: tcas row differs from the package");
const nMetrics = Number((README.match(/\*\*(\d+) registered adequacy criteria\*\*/) || [])[1]);
need(Number.isFinite(nMetrics), "README: number of metrics");
const sizes = fs.readFileSync(path.join(REPO, "docs/PROTOCOL.md"), "utf8").split("\n").find((l) => l.includes("Suite Sizes")).match(/\d+/g);
const sizesTxt = `${sizes.slice(0, -1).join(", ")} hoặc ${sizes[sizes.length - 1]}`;
// Nhóm 2: Huy's re-scoring of the Zenodo packages (branch meta_metric, 27/11)
const { execSync } = require("child_process");
const huyMd = execSync('git -C "C:/IT5440/NewProject/mteval" show origin/meta_metric:experiments/outputs/meta_metric_real_data_zenodo_packaged.md', { encoding: "utf8" });
const huyM = huyMd.match(/\((\d+) subjects, (\d+) suites, (\d+) adequacy metrics\)/);
need(huyM, "meta_metric summary: header changed");
const huy = { subjects: +huyM[1], suites: +huyM[2], metrics: +huyM[3] };

// status cells (same colours as the progress reports)
const FILL = { done: "E2F0D9", part: "FFF2CC", todo: "EDEDED" };
const LABEL = { done: "Xong", part: "Một phần", todo: "Chưa thấy kết quả" };
const st = (k, detail) => ({ text: `${k === "done" ? "☑" : "☐"} **${LABEL[k]}**${detail ? `\n${detail}` : ""}`, fill: FILL[k] });

// ------------------------------------------------------------------ document
const blocks = [
  { t: "h1", text: "Giải thích dự án MTEval: dự án lớn, phần của Nhóm 1, phần của bạn" },
  { t: "p", text: "Viết cho Việt (Nhóm 1, môn IT5440). **Bản cập nhật ngày 01/12/2026** của bản 29/11. Tài liệu đi từ lớn đến nhỏ: **Phần A** giải thích toàn bộ dự án lớn MTEval (kể cả Zenodo là gì), **Phần B** là phần của nhóm nhỏ (Nhóm 1), **Phần C** là phần của bạn. Cuối Phần C có hỏi đáp để ôn họp và thi; phụ lục là bảng thuật ngữ và danh sách file." },
  { t: "p", text: "Mọi con số do script đọc thẳng từ các file kết quả trên nhánh `vietnnq-tcas-repro`. Kết quả chi tiết, từng chỗ lệch và tin nhắn gửi Chi vẫn nằm ở `C:\\IT5440\\NewProject\\Tong_hop_ket_qua_28-11-2026.docx` (gọi tắt là **file tổng hợp**); việc tuần 30/11–06/12 nằm ở **báo cáo tuần** `C:\\IT5440\\NewProject\\Bao_cao_tuan_loi_cai_tay_mutant_01-12-2026.docx`." },
  { t: "note", title: "Những gì đã sửa so với bản 29/11", lines: [
    "**Câu sai về lỗi cài tay** (mục A2): bản 29/11 viết lỗi cài tay “gần với lỗi thật hơn” mutant. Tài liệu gốc nói ngược lại: Andrews và cộng sự (ICSE 2005) thấy mutant giống lỗi thật, còn lỗi cài tay khó phát hiện hơn lỗi thật. Đã sửa, và thêm mục A8 giải thích lỗi cài tay, lỗi thật, mutant.",
    "**RQ1–RQ3** (mục A7): bản 29/11 dùng RQ của dự án cũ mc-validity (hiệu lực, cơ chế, dẫn hướng fuzzing). Slide báo cáo lần 2 của MTEval (`presentations/2nd_report.pdf`) định nghĩa lại: **RQ1 hiệu lực, RQ2 quy mô, RQ3 cơ chế**. Đã thay.",
    "**Cập nhật mới:** báo cáo Q1–Q3 của Nhóm 2 (29/11); repo `main` đổi cấu trúc (thư mục `code/`, `paper/`, `presentations/`, `references/`); lịch họp 03/12; việc tuần này của bạn (mục C1, C7, A8).",
  ] },
  { t: "ok", title: "Đọc nhanh trong 1 phút", lines: [
    "**Dự án lớn:** MTEval xây một bộ dữ liệu và một bộ công cụ để trả lời câu hỏi: thước đo nào cho biết đúng một bộ test kiểm thử biến hình tốt hay kém. Dữ liệu gồm các **gói**, mỗi chương trình một gói, đặt trên **Zenodo** (kho lưu trữ dữ liệu nghiên cứu do CERN vận hành), hiện vẫn là bản nháp.",
    "**Hai nhóm nhỏ:** Nhóm 1 (Chi, chị Trang, Việt) kiểm tra dữ liệu có đúng và tạo lại được không. Nhóm 2 (anh Đức, anh Quang Anh, anh Đức, anh Huy) dùng dữ liệu để chấm các thước đo.",
    `**Phần của bạn (28–29/11):** lấy mã nguồn, tự tạo lại gói của ${PROGS.length} chương trình SIR từ đầu trên máy chủ intekcom, rồi so từng file với gói trên Zenodo. Cặp test, coverage và cặp hợp lệ tạo lại giống từng byte (schedule2 phải sửa một lỗi trong code sinh cặp). Kết quả kill lệch một phần, với nguyên nhân rõ: ô kết quả ngẫu nhiên, timeout phụ thuộc tốc độ máy, print_tokens được chạy bằng code cũ không có trong repo.`,
    `Bỏ các mutant có ô không ổn định hoặc có timeout thì phần còn lại trùng gói Zenodo: ${coreTxt(PROGS)}.`,
    `**Tuần 30/11–06/12:** làm rõ lỗi cài tay (chỉ ${mullExact}/${seededN} bản lỗi cài tay là một mutant Mull), nguồn lỗi thật (SQLite có ${RB.entries} lỗi thật nhưng bộ cặp chỉ phát hiện ${RB.detected.length}), và bias của mutant (mục A8). **Tiếp theo:** họp 21h thứ Năm 03/12, chia việc viết paper.`,
  ] },

  // ================================================================ PART A
  { t: "pagebreak" },
  { t: "h1", text: "Phần A. Dự án lớn: MTEval" },

  { t: "h2", text: "A1. Môn học, nhóm lớn và lịch" },
  { t: "p", text: "Môn IT5440 (Nguyên lý và kỹ thuật phân tích chương trình, HUST) làm theo nhóm, sản phẩm cuối là một tiểu luận. Lịch theo file `C:\\IT5440\\NewProject\\Hướng dẫn.txt`:" },
  { t: "table", head: ["Thời gian", "Việc"], widths: [30, 70], rows: [
    ["Tuần 4–5/11", "Chia nhóm (7 học viên mỗi nhóm), chọn đề tài"],
    ["Tuần 18–19/11", "Báo cáo kết quả lần 1: làm được ít nhất 2 trong 4 nội dung được hướng dẫn"],
    ["Tuần 25–26/11", "Báo cáo kết quả lần 2: ít nhất 3 trong 4 nội dung"],
    ["Trước 12h trưa Chủ nhật 29/11", "Các nhóm gửi báo cáo kết quả để mọi người đọc trước buổi họp"],
    ["21h Chủ nhật 29/11", "Họp checkpoint (đã họp); giao việc tuần 30/11–06/12 (`việc tuần này.txt`): hoàn thiện dataset, có số liệu đánh giá meta-metric sẵn sàng viết paper"],
    ["21h thứ Năm 03/12", "Họp tổng kết kết quả, chia việc viết paper gửi thầy"],
    ["Tháng 12/2026", "Hoàn thành tiểu luận, nộp sản phẩm và bảo vệ"],
  ] },
  { t: "p", text: "**Nhóm lớn:** nhóm KMHMT-05, đề tài KH-01, trưởng nhóm anh Nguyễn Hữu Phương (theo README của repo); 7 thành viên, trong đó bạn là Nguyễn Nho Quốc Việt (20262096M)." },
  { t: "p", text: "**Thi cuối kỳ:** buổi trình bày cuối (final presentation) chiếm 60–70% điểm, cộng bài thi tự luận 30–45 phút (hướng dẫn ghi “không AI, tài liệu”) gồm 3 câu: (1) đạo đức sử dụng AI, chương 16; (2) hiểu tiểu luận của nhóm, với câu hỏi mở rộng từ nội dung tiểu luận; (3) trình bày vai trò của mình trong nhóm. Tài liệu này giúp chuẩn bị câu 2 và câu 3 (mục C8)." },
  { t: "h3", text: "Đề tài đã thay đổi thế nào" },
  { t: "bullets", items: [
    "**Lúc đầu**, nhóm làm đề tài _Metamorphic Coverage_: tái hiện một bài báo (arXiv 2508.16307) đo độ phủ cho kiểm thử biến hình, trên SQLite. Nhật ký giai đoạn này ở `C:\\IT5440\\Project\\HISTORY.md`.",
    "**Sau khi thầy định hướng lại**, cả nhóm lớn 7 người chuyển sang dự án **MTEval** (repo GitHub riêng tư `png261/mteval`) và chia thành hai nhóm nhỏ. Việc của từng nhóm ở mục A6.",
  ] },

  { t: "h2", text: "A2. Kiến thức nền, giải thích từ đầu" },
  { t: "h3", text: "Test và bài toán oracle" },
  { t: "p", text: "Một test gồm **đầu vào** và **kết quả mong đợi**. Chạy chương trình với đầu vào rồi so kết quả thật với kết quả mong đợi: khác nhau là có lỗi. Cách để biết kết quả mong đợi gọi là **oracle**." },
  { t: "p", text: "Với nhiều chương trình, ta **không biết** kết quả đúng: một câu SQL phức tạp chạy trên dữ liệu ngẫu nhiên, một phép tính khoa học, một trình biên dịch. Đó là **bài toán oracle**." },
  { t: "h3", text: "Kiểm thử biến hình (MT) và quan hệ biến hình (MR)" },
  { t: "p", text: "**Kiểm thử biến hình** (metamorphic testing, MT) không cần biết kết quả đúng. Nó chỉ cần biết **hai lần chạy phải liên quan với nhau thế nào**. Quy tắc liên quan đó gọi là **quan hệ biến hình** (metamorphic relation, **MR**)." },
  { t: "info", title: "Ví dụ", lines: [
    "Ta không nhớ sin(1,2) bằng bao nhiêu, nhưng biết chắc sin(x) = sin(π − x).",
    "Chạy chương trình tính sin hai lần: với x = 1,2 (**test nguồn**) và với π − 1,2 (**test theo sau**, follow-up).",
    "Nếu hai kết quả khác nhau thì chắc chắn chương trình có lỗi, dù ta không biết đáp án đúng. Trường hợp đó gọi là **vi phạm MR**.",
  ] },
  { t: "p", text: "Test nguồn cùng test theo sau của nó gọi là một **cặp test** (pair). Mọi dữ liệu của MTEval đều tính theo cặp. Vài MR có trong bộ dữ liệu:" },
  { t: "bullets", items: [
    "tcas: đổi “tầng độ cao” lên hoặc xuống 1 bậc thì lời khuyên tránh va chạm phải giữ nguyên.",
    "tot_info: nhân mọi số trong một bảng với k thì chỉ số `2info` của bảng đó cũng phải nhân k.",
    "replace: viết `a` thành `[a]` trong mẫu tìm kiếm thì kết quả phải y hệt.",
    "SQLite: công cụ SQLancer tách một câu truy vấn thành ba phần theo điều kiện đúng, sai và NULL; gộp ba phần lại phải ra đúng kết quả của câu ban đầu (quan hệ TLP).",
  ] },
  { t: "h3", text: "Thước đo chất lượng bộ test" },
  { t: "p", text: "Một **bộ test** (test suite) là một tập các cặp test. Muốn biết bộ test tốt hay kém mà không cần biết trước lỗi ở đâu, người ta dùng **thước đo độ đầy đủ** (adequacy criterion). Thước đo quen thuộc nhất là **độ phủ** (coverage): bộ test chạy qua bao nhiêu phần trăm số dòng code." },
  { t: "p", text: "Với kiểm thử biến hình, độ phủ thông thường dễ đánh lừa: nếu test nguồn và test theo sau chạy qua **cùng các dòng**, cặp đó gần như không thử thêm được gì, nhưng độ phủ vẫn tính như bình thường. README của MTEval gọi hiện tượng này là _Common Path Blindness_." },
  { t: "p", text: `MTEval gom ${nMetrics} thước đo như vậy (lệnh \`mteval metrics\`). Ví dụ C_diff chỉ đếm những dòng mà **một trong hai** test của cặp chạy qua, tức là phần khác nhau giữa hai lần chạy.` },
  { t: "h3", text: "Mutant: lỗi nhân tạo để chấm bộ test" },
  { t: "p", text: "Muốn biết thước đo có nói đúng không, ta cần biết bộ test **thật sự** bắt được bao nhiêu lỗi. Cách làm phổ biến là kiểm thử đột biến (mutation testing):" },
  { t: "bullets", items: [
    "Tạo nhiều bản sao của chương trình, mỗi bản sửa một chỗ nhỏ, ví dụ đổi `>` thành `>=` hay `+` thành `-`. Mỗi bản như vậy là một **mutant**. MTEval dùng công cụ **Mull** để tạo mutant.",
    "Chạy cặp test trên mutant. Nếu MR bị vi phạm thì cặp đó **giết** (kill) được mutant, tức là phát hiện ra chỗ sửa.",
    "Mutant có thể làm chương trình **sập** (crash) hoặc **chạy mãi không dừng**. Vì vậy mỗi lần chạy có giới hạn thời gian; quá giới hạn thì ghi là **timeout**.",
    "Kết quả của mọi cặp trên mọi mutant ghi thành bảng **ma trận kill**: mỗi hàng là một mutant, mỗi cột là một cặp, mỗi **ô** ghi kết quả: bị giết, sống sót, crash, timeout, hoặc không chạy (khi mutant đã bị dừng sớm).",
    "Ngoài mutant, các chương trình SIR còn có **bản lỗi cài tay** do con người viết sẵn từ năm 1994. MTEval chạy cả các bản này (bước `faults`). Lỗi cài tay **không phải lỗi thật**, và nghiên cứu cho thấy chúng khó phát hiện hơn lỗi thật (mục A8).",
  ] },
  { t: "h3", text: "Chấm chính các thước đo" },
  { t: "p", text: "Thước đo tốt phải cho điểm cao cho bộ test giết được nhiều mutant. MTEval kiểm tra điều đó như sau (theo `docs/PROTOCOL.md` của repo):" },
  { t: "numbered", instance: 1, items: [
    `Bốc ngẫu nhiên nhiều bộ test nhỏ (${sizesTxt} cặp mỗi bộ) từ các cặp của một chương trình.`,
    "Với mỗi bộ: tính điểm của thước đo (chỉ dựa vào coverage, đầu vào, đầu ra) và đếm số mutant bộ đó giết được (dựa vào ma trận kill).",
    "Đo xem điểm và số mutant bị giết có “cùng tăng cùng giảm” không, bằng hệ số tương quan hạng (Spearman, Kendall), rồi gộp kết quả của nhiều chương trình.",
    "Thước đo có tương quan cao trên nhiều chương trình là thước đo đáng tin.",
  ] },
  { t: "p", text: "Vì vậy **ma trận kill và coverage phải đúng**: dữ liệu sai thì mọi kết luận về thước đo đều sai theo. Đây là lý do có Nhóm 1." },

  { t: "h2", text: "A3. MTEval gồm những gì" },
  { t: "p", text: "MTEval là dự án mã nguồn mở gồm bộ công cụ và bộ dữ liệu mẫu (benchmark) để đánh giá các thước đo độ đầy đủ của kiểm thử biến hình. Repo đi kèm bài báo _MTEval: A Multi-Scale Benchmark and Evaluation Framework for Metamorphic Testing Adequacy Criteria_." },
  { t: "table", head: ["Phần", "Làm gì"], widths: [34, 66], rows: [
    ["Bộ công cụ (Python, lệnh `mteval`)", `${nMetrics} thước đo đã đăng ký; các meta-metric (thước đo dùng để chấm thước đo); phần thống kê gộp nhiều chương trình`],
    ["Kiểm tra chất lượng dữ liệu (`mteval dataset audit`)", "Báo **lỗi** (file hỏng, thiếu file, mã băm sai, kill vô lý) và **cảnh báo** (kill do crash, mutant không cặp nào chạy tới, nhiều cặp có coverage hai phía giống nhau). Không phải chấm đỗ hay trượt"],
    ["Bộ dữ liệu (các gói trên Zenodo)", "Mỗi chương trình một gói: cặp test, coverage, ma trận kill, kết quả trên bản lỗi"],
    ["Mã tạo dữ liệu (`factory/release_v1`, nhánh `fix/audit-22-11`)", "Các script đã tạo ra các gói: sinh cặp, chạy, đóng gói. Nhóm 1 dùng phần này để tạo lại dữ liệu"],
  ] },
  { t: "h3", text: "Các chương trình trong bộ dữ liệu" },
  { t: "table", head: ["Loại", "Chương trình", "Cặp test", "Mutant"], widths: [12, 30, 33, 25], rows: [
    ["Lớn", "SQLite, DuckDB (hệ quản trị cơ sở dữ liệu)", `${vi(big.SQLite.pairs)} cặp câu SQL mỗi chương trình, do SQLancer sinh, ${big.SQLite.mrs} MR`, `Lấy mẫu: ${vi(big.SQLite.mutants)} của ${vi(BI.profile.sqlite.population)} (SQLite), ${vi(big.DuckDB.mutants)} của ${vi(BI.profile.duckdb.population)} (DuckDB); nhóm toán tử \`cxx_default\` (18 toán tử)`],
    ["Nhỏ (SIR)", "tcas, tot_info, replace, schedule, schedule2, print_tokens, print_tokens2", "Tạo từ bộ test có sẵn của SIR, 3 MR mỗi chương trình (mục A5)", `Toàn bộ mutant Mull tạo được: từ ${vi(mutMin)} đến ${vi(mutMax)} mỗi chương trình (6 chương trình đã làm); nhóm toán tử \`cxx_all\` (40 toán tử)`],
    ["Vừa (SIR)", "grep (GNU grep 2.4.2)", "Tạo từ các mẫu tìm kiếm của SIR, 6 MR (3 của Xie và cộng sự, 3 của Cao và cộng sự)", "Mutant do Mull tạo, lấy mẫu trên các dòng được chạy tới"],
  ] },
  { t: "p", text: `README của repo (bản v1-preview) mới ghi 5 gói: SQLite, DuckDB, replace, tot_info, tcas. Bản nháp trên Zenodo đã có thêm gói của các chương trình SIR khác. Lưu ý: hai tầng dùng **hai bộ toán tử khác nhau**; và gói SQLite có thêm dữ liệu **${RB.entries} lỗi thật** (\`realbugs.json\`), dù README ghi không có (mục A8).` },
  { t: "h3", text: "Bên trong một gói SIR" },
  { t: "p", text: `Ví dụ gói tcas có ${files.tcas.files.ref} file. Các phần chính:` },
  { t: "table", head: ["File", "Chứa gì"], widths: [34, 66], rows: [
    ["`pairs.json`", "Danh sách cặp test: đầu vào của test nguồn và test theo sau, thuộc MR nào"],
    ["`fu/` (trừ tcas)", "File đầu vào của các test theo sau, với chương trình đọc đầu vào từ file"],
    ["`elements.npz`, `elements_meta.json`", "Coverage: với mỗi cặp, mỗi phía (nguồn, theo sau) chạy qua những dòng, nhánh, hàm nào"],
    ["`clean.json`", "Kết quả trên chương trình gốc: cặp nào thỏa MR (hợp lệ, `pass`), cặp nào không (`fail`)"],
    ["`mutants/m*.json`, `mutants_all.json`", "Mỗi mutant: chỗ sửa (toán tử, dòng) và kết quả trên từng cặp: bị giết, crash, timeout, có được chạy tới không"],
    ["`faults/`", "Kết quả chạy trên các bản lỗi có sẵn của SIR"],
    ["`mr_spec.json`", "Mô tả 3 MR và quy tắc kiểm tra"],
    ["`subject_meta.json`", "Thông tin chương trình và cách chạy: phiên bản gói, seed, giới hạn thời gian, các điểm làm khác quy trình (`deviations`)"],
    ["`expected_metrics.json`", "Giá trị một số thước đo tính sẵn, để người dùng kiểm tra lại"],
    ["`MANIFEST.sha256`", "Mã băm SHA-256 của mọi file, để phát hiện file hỏng hoặc bị sửa"],
  ] },
  { t: "h3", text: "Các bước tạo một gói SIR" },
  { t: "table", head: ["Bước", "Làm gì"], widths: [22, 78], rows: [
    ["1. Tải SIR", "Tải mã nguồn, bộ test và bản lỗi của chương trình từ một bản sao của kho SIR, kiểm tra checksum"],
    ["2. Sinh cặp", "`sir_gen.py` (riêng tcas: `gen_tcas_xie.py`) áp 3 MR lên từng test của SIR để tạo test theo sau"],
    ["3. build, list", "Biên dịch chương trình gốc, bản đo coverage và các mutant (bằng Mull); liệt kê mutant"],
    ["4. cov", "Chạy mọi cặp, ghi coverage"],
    ["5. clean", "Chạy mọi cặp trên chương trình gốc: MR đúng thì cặp hợp lệ"],
    ["6. kill", "Chạy mọi cặp trên từng mutant, ghi bị giết, sống sót, crash, timeout. Đây là bước lâu nhất"],
    ["7. faults", "Chạy mọi cặp trên các bản lỗi của SIR"],
    ["8. Đóng gói, kiểm tra", "Gom thành file `.tar.gz` (`sir_pack.py`, `pack_release.py`, `to_schema_v1.py`), rồi kiểm tra bằng `check_package.py` và `mteval dataset audit`"],
  ] },
  { t: "p", text: "Mọi bước chạy trong **Docker**: một “hộp” đóng gói sẵn hệ điều hành và công cụ (gcc 11.4.0, gcovr 6.0, clang 15.0.7, Mull 0.34.2), nên chạy trên máy nào cũng dùng đúng một bộ công cụ. Image của bản phát hành tên là `dc_sqlite:latest`. Bước kill có hai quy tắc quan trọng cho Phần C:" },
  { t: "bullets", items: [
    "Mỗi phía của cặp có giới hạn thời gian (2 giây với các chương trình chạy bằng `sir_pipeline.py`); quá thì ghi timeout.",
    "Một mutant bị timeout 50 lần thì dừng hẳn (`MAX_TO=50`), các cặp còn lại ghi là không chạy, để mutant chạy mãi không làm treo cả bước kill.",
  ] },

  { t: "h2", text: "A4. Zenodo là gì" },
  { t: "p", text: "**Zenodo** (zenodo.org) là kho lưu trữ mở và miễn phí cho kết quả nghiên cứu của mọi ngành: dữ liệu, phần mềm, bài báo, slide... Zenodo do **CERN** (Tổ chức Nghiên cứu Hạt nhân châu Âu) vận hành, ra đời năm 2013 trong dự án OpenAIRE của Liên minh châu Âu; dữ liệu nằm ở trung tâm dữ liệu của CERN tại Genève. Tên Zenodo lấy từ Zenodotus, người thủ thư đầu tiên của thư viện Alexandria cổ đại." },
  { t: "info", title: "Hình dung đơn giản", lines: [
    "Zenodo giống Google Drive dành cho khoa học, nhưng có ba điểm khác quan trọng:",
    "1. Mỗi bộ dữ liệu được cấp một mã định danh vĩnh viễn (**DOI**) để trích dẫn trong bài báo, giống mã ISBN của một cuốn sách.",
    "2. Sau khi công bố, file **không sửa được nữa**. Muốn thay đổi thì phải tạo phiên bản mới; phiên bản cũ vẫn giữ nguyên và vẫn tải được.",
    "3. Mỗi file có **mã kiểm tra** (checksum MD5), nên người tải về kiểm tra được mình nhận đúng file gốc.",
  ] },
  { t: "h3", text: "Các khái niệm cần biết" },
  { t: "table", head: ["Khái niệm", "Nghĩa"], widths: [24, 76], rows: [
    ["Bản ghi (record)", "Một lần đăng: phần mô tả (tên, tác giả, giấy phép) cùng các file. Mỗi bản ghi chứa được tới 50 GB"],
    ["DOI", "Mã định danh vĩnh viễn, dạng `10.5281/zenodo.<số>`. Mở `https://doi.org/<DOI>` sẽ tới đúng bản ghi, kể cả khi trang web đổi địa chỉ"],
    ["Phiên bản (version)", "Mỗi lần cập nhật file là một phiên bản mới, có DOI riêng; ngoài ra có một DOI chung luôn trỏ tới phiên bản mới nhất"],
    ["Bản nháp (draft)", "Bản ghi chưa công bố: chỉ chủ bản ghi và người được chia sẻ thấy; tải bằng chương trình thì cần **token**. Khi bấm công bố (publish) thì file bị khóa và DOI mới có hiệu lực"],
    ["Token", "Chuỗi bí mật thay cho mật khẩu, cho phép chương trình truy cập tài khoản Zenodo. Ai có token là tải được bản nháp, nên không được ghi vào file hay đưa lên git"],
    ["Checksum (mã băm)", "Mã tính từ nội dung file; chỉ cần sai 1 byte là mã khác hẳn. Zenodo ghi MD5 của từng file; MTEval còn ghi SHA-256 trong `MANIFEST.sha256`"],
  ] },
  { t: "h3", text: "MTEval dùng Zenodo thế nào" },
  { t: "bullets", items: [
    "**GitHub** giữ **mã nguồn**: thay đổi liên tục, có lịch sử commit. **Zenodo** giữ **gói dữ liệu** đã chốt: cố định, có DOI. Bài báo trích dẫn DOI để ai cũng tải đúng bộ dữ liệu đã dùng.",
    `Gói dữ liệu khá lớn: README ghi gói SQLite ${vi(big.SQLite.mb, 1)} MB, gói DuckDB ${vi(big.DuckDB.mb, 1)} MB, gói tcas chỉ ${vi(big.tcas.mb, 1)} MB.`,
    `Bản ghi của MTEval hiện là **bản nháp** số 24424157 (DOI dự kiến \`10.5281/zenodo.24424157\`), chưa công bố; các gói trong đó là phiên bản ${pkgVersion}.`,
    "Vì là bản nháp nên phải dùng token P gửi trong nhóm để tải. Script `download_draft.py` đọc token từ bàn phím (stdin), không lưu ra file, và so checksum MD5 với Zenodo trước khi dùng.",
    "Với Nhóm 1, gói trên Zenodo là **bản mẫu** (bản tham chiếu): tạo lại từ mã nguồn xong thì so với nó.",
    "Trước khi công bố, nhóm còn sửa được gói; sau khi công bố thì chỉ sửa được bằng cách ra phiên bản mới. Vì vậy các lỗi tìm được bây giờ nên sửa trước khi công bố.",
  ] },

  { t: "h2", text: "A5. Các chương trình SIR" },
  { t: "p", text: "Năm 1994, một nhóm nghiên cứu của Siemens chuẩn bị 7 chương trình C nhỏ để nghiên cứu câu hỏi: bộ test có độ phủ cao thì có bắt được nhiều lỗi hơn không. Họ tự tay cài lỗi vào code để tạo nhiều **bản lỗi** (mỗi bản thường một lỗi) và viết cho mỗi chương trình từ hơn 1.000 đến hơn 5.000 test. Bộ này gọi là **bộ Siemens**. Sau đó nó được đưa lên kho **SIR** (Software-artifact Infrastructure Repository) của Đại học Nebraska–Lincoln và được dùng trong rất nhiều bài báo về kiểm thử. Câu hỏi năm 1994 rất gần với câu hỏi của MTEval, chỉ khác là MTEval hỏi cho kiểm thử biến hình." },
  { t: "p", text: "Trong MTEval, mỗi chương trình là một **subject**: chương trình đối tượng, tức là phần mềm bị kiểm thử, cùng vai với SQLite. Chúng không phải bộ test; bộ test có sẵn của SIR đi kèm chương trình, và MTEval tạo cặp test từ bộ đó." },
  { t: "table", head: ["Chương trình", "Làm gì", "Đầu vào → đầu ra"], widths: [16, 34, 50], rows: [
    ["tcas", "Một phần hệ thống tránh va chạm máy bay (TCAS)", "12 con số về máy bay mình và máy bay kia (độ cao, khoảng cách theo chiều đứng...) → 0: không khuyên gì, 1: khuyên bay lên, 2: khuyên bay xuống"],
    ["tot_info", "Tính thống kê trên các bảng số", "File chứa các bảng số → mỗi bảng một chỉ số `2info` và bậc tự do `df`, cuối cùng là tổng"],
    ["replace", "Tìm và thay thế theo mẫu, giống Find & Replace có ký tự đại diện", "Mẫu, chuỗi thay thế, đoạn văn → đoạn văn đã thay"],
    ["schedule", "Lập lịch tiến trình theo mức ưu tiên", "Chuỗi lệnh (tạo tiến trình, nâng ưu tiên, chặn, bỏ chặn, hết lượt chạy...) → thứ tự các tiến trình chạy xong"],
    ["schedule2", "Cùng nhiệm vụ với schedule, nhưng code viết khác", "Như schedule"],
    ["print_tokens", "Tách từ (lexical analyzer)", "Một đoạn văn bản → từng token kèm loại: từ khóa, tên (định danh), số, chuỗi, ký hiệu..."],
  ] },
  { t: "p", text: "Số liệu của 6 gói (đọc từ gói trên Zenodo):" },
  { t: "table", head: ["Chương trình", "Test có sẵn (SIR)", "Bản lỗi (SIR)", "Cặp test MTEval (hợp lệ)", "Mutant"], widths: [20, 20, 16, 26, 18], rows:
    PROGS.map((p) => [NAME[p], vi(info[p].pool), vi(info[p].faults), `${vi(info[p].pairs)} (${vi(info[p].valid)})`, vi(info[p].mutants)]) },
  { t: "p", text: "Số cặp ít hơn 3 lần số test vì không phải test nào cũng áp dụng được mọi MR (ví dụ đầu vào không có chú thích nào để xóa). Ngoài 6 chương trình trên còn print_tokens2 và grep (GNU grep 2.4.2, lớn hơn nhiều và dùng 6 MR), chưa được tạo lại." },
  { t: "h3", text: "3 MR của từng chương trình" },
  { t: "p", text: "Các MR lấy từ bài báo của Xie, Wong, Chen và Xu (“Metamorphic slice”, tạp chí IST, 2013). Trên chương trình gốc, cặp nào vi phạm MR bị đánh dấu không hợp lệ (bước clean)." },
  { t: "table", head: ["Chương trình", "MR1", "MR2", "MR3"], widths: [13, 29, 29, 29], rows: [
    ["tcas", "Thay độ cao hai máy bay bằng hai giá trị sát mức trung bình của chúng (sắp xếp theo lời khuyên) → lời khuyên không đổi", "Đổi hai khoảng cách dự kiến khi bay lên và khi bay xuống theo hướng phù hợp → không đổi", "Đổi tầng độ cao 1 bậc → không đổi"],
    ["tot_info", "Chép cả file thành 2 lần → tổng `2info` và tổng `df` gấp đôi", "Chép thêm các hàng của một bảng → `2info` của bảng gấp đôi, `df` tăng thêm r × (c − 1)", "Nhân mọi số trong một bảng với k → `2info` nhân k, `df` không đổi"],
    ["replace", "Viết lại nhóm ký tự: `[a-f]` → `[abcdef]`, hoặc đảo thứ tự trong `[abc]` → kết quả y hệt", "Bọc ký tự thường: `a` → `[a]` → y hệt", "Ký tự đặc biệt có dấu thoát: `@$` → `[$]` → y hệt"],
    ["schedule", "Lệnh 5 (hết lượt) thay bằng lệnh 3 (chặn) rồi lệnh 4 (bỏ chặn) → kết quả giống", "Tạo tiến trình ở mức ưu tiên i+1 thay bằng tạo ở mức i rồi nâng lên → giống", "Trong một đoạn lệnh, bỏ các lệnh chặn và bỏ chặn rồi thêm lại số lệnh bù → số tiến trình in ra giống"],
    ["schedule2", "Như schedule", "Như schedule", "Như schedule; cả 3 MR chỉ so số tiến trình in ra"],
    ["print_tokens", "Đổi chữ thường thành chữ hoa → số token giữ nguyên, từ khóa thành tên, loại khác không đổi", "Xóa chú thích (từ dấu `;` đến hết dòng) → kết quả y hệt", "Thêm `;` vào đầu khoảng 30% số dòng → kết quả mới nằm trong kết quả cũ"],
  ] },

  { t: "h2", text: "A6. Hai nhóm nhỏ chia việc thế nào" },
  { t: "table", head: ["Nhóm", "Thành viên", "Việc (theo Hướng dẫn.txt)"], widths: [12, 26, 62], rows: [
    ["Nhóm 1", "Chi (trưởng nhóm), chị Trang, Việt (bạn)", "Kiểm chứng bộ dataset có chất lượng: chạy lại đánh giá của các bài báo dùng cùng dataset xem kết quả có giống không; kiểm tra mutant và lỗi thật trên các chương trình; kiểm tra dataset đã đủ thông tin chưa, cần bổ sung gì; đảm bảo ai cũng tạo lại được dataset trên máy mình chỉ với source code"],
    ["Nhóm 2", "anh Đức (trưởng nhóm), anh Quang Anh, anh Đức, anh Huy", "Chạy đánh giá các thước đo trên dataset, trả lời các câu hỏi nghiên cứu RQ1–RQ3 (mục A7); xem lại các meta-metric cần thêm hay bỏ; so sánh các thước đo, tìm khi nào chúng tốt, khi nào kém"],
  ] },
  { t: "p", text: "Hai nhóm nối tiếp nhau: Nhóm 1 bảo đảm dữ liệu đúng, Nhóm 2 dùng dữ liệu đó để chấm thước đo." },
  { t: "code", lines: [
    " Chương trình (vd. tcas)",
    "      │ tạo cặp test theo 3 MR",
    "      ▼",
    " Cặp test ── chạy trên bản gốc ─────────► coverage, cặp hợp lệ ─┐",
    "      │                                                          ├─► gói dữ liệu ─► Nhóm 1 kiểm tra",
    "      └──── chạy trên mutant, bản lỗi ──► ma trận kill ─────────┘         │",
    "                                                                          ▼",
    " Nhóm 2: thước đo chấm điểm các bộ test, so với ma trận kill ◄──── dữ liệu đã kiểm",
  ] },

  { t: "h2", text: "A7. RQ1–RQ3: các câu hỏi nghiên cứu Nhóm 2 trả lời" },
  { t: "p", text: "Slide báo cáo lần 2 của nhóm (`presentations/2nd_report.pdf` trên nhánh `main`, tiêu đề _MTEval: Benchmark đa quy mô và đánh giá thực nghiệm các tiêu chí độ đủ bộ test cho Metamorphic Testing_) đặt ba câu hỏi như sau. Đây là RQ của MTEval cần nhớ khi thi." },
  { t: "table", head: ["RQ", "Câu hỏi", "Kết quả đã trình bày (slide lần 2)"], widths: [16, 34, 50], rows: [
    ["**RQ1 · Hiệu lực**", "Cách đo nào bám khả năng bắt lỗi khi cố định k?", `MC và mc_hit tốt nhất (τ ${vi(S2.mc, 2)} và ${vi(S2.mchit, 2)}; coverage ${vi(S2.cov, 2)} làm mốc). Phải cố định k: không cố định thì τ của coverage là ${vi(S2.kFree, 2)}, cố định thì ${vi(S2.kFixed, 2)}.`],
    ["**RQ2 · Quy mô**", "Kết quả có giữ từ chương trình nhỏ đến DBMS?", "k hầu như không đổi kết quả; kịch bản MR (trong một MR hay trộn nhiều MR) và quy mô chương trình thì có. mc_hit ổn định nhất."],
    ["**RQ3 · Cơ chế**", "Vì sao cách đo thắng hoặc thua?", `MC thắng nhờ code vi sai (mutant ở dòng chỉ một phía chạy dễ bị giết hơn ×${S2.x10}–${S2.x17}), thua ở code chung; coverage bão hòa ở chương trình nhỏ.`],
  ] },
  { t: "p", text: "Báo cáo Q1–Q3 của Nhóm 2 ngày 29/11 (`docs/MTEval_BaoCao_Q1_Q3.docx`, nhánh `meta_metric`) chia việc theo ba câu hỏi thao tác: **Q1** dataset có đủ không, **Q2** metric tốt nhất trong phạm vi mỗi người, **Q3** xếp hạng chung và các cặp metric trùng lặp. Thiết lập chung: bộ test 25 cặp, 100 bộ mỗi chương trình, seed 0, đáp án là **MS_mt** (tỉ lệ mutant bị giết)." },
  { t: "h3", text: "Lịch sử: RQ của dự án trước (mc-validity)" },
  { t: "p", text: "Trước MTEval, nhóm lớn làm _Revisiting Metamorphic Coverage_ (repo `png261/mc-validity`), cũng có RQ1–RQ3 nhưng nghĩa khác: kiểm tra lại bài báo về **Metamorphic Coverage** (MC) của Ba, Jiang và Rigger (ISSTA 2026) trên SQLite, DuckDB, Z3, CVC4 và TVM. Bảng dưới giữ lại để hiểu nguồn gốc; khi thi hãy nói RQ của MTEval ở bảng trên." },
  { t: "info", title: "MC là gì", lines: [
    "**MC** (Metamorphic Coverage) là phần code mà chỉ **một trong hai** đầu vào của cặp chạy qua, gộp trên mọi cặp của bộ test. Bài gốc cho rằng MC bám theo khả năng tìm lỗi tốt hơn coverage thường. Ý tưởng này giống thước đo C_diff của MTEval (mục A2).",
  ] },
  { t: "table", head: ["RQ", "Câu hỏi (nói gọn)", "Câu hỏi con và cách trả lời (đã đăng ký trước khi chạy)"], widths: [14, 36, 50], rows: [
    ["**RQ1 – Hiệu lực**", "Khi cố định số cặp trong bộ test, MC có bám theo khả năng phát hiện lỗi tốt hơn coverage thường không, khi so các bộ cùng một MR và khi so các MR với nhau?",
      "RQ1.1 trong một MR; RQ1.2 giữa các MR; RQ1.3 MC còn nói thêm được gì sau khi đã tính đến coverage; RQ1.4 khái quát (gộp nhiều chương trình, tái hiện số liệu độ nhạy của bài gốc).\nCách trả lời: Δτ = τ(MC) − τ(coverage), với τ là hệ số tương quan hạng Kendall giữa điểm của thước đo và số mutant bị giết. Khoảng tin cậy 95% của Δτ lớn hơn 0: MC tốt hơn; nằm trong [−0,05; 0,05]: tương đương; nhỏ hơn 0: kém hơn; còn lại: chưa kết luận."],
    ["**RQ2 – Cơ chế**", "Lỗi được cặp test phát hiện nằm ở code chỉ một đầu vào chạy qua (đúng như MC giả định) hay ở code cả hai cùng chạy? MC bỏ sót lỗi nào, cái gì làm MC bị thổi phồng?",
      "RQ2.1 giả định của MC có đúng không; RQ2.2 các lỗi nằm ngoài MC (xem từng trường hợp, cả lỗi thật); RQ2.3 cái gì làm MC bị thổi phồng; RQ2.4 dùng kết quả này giải thích RQ1.\nCách trả lời: giả định đúng nếu lỗi ở dòng chỉ một vế chạy dễ bị phát hiện hơn hẳn lỗi ở dòng chung (tỉ số chênh Mantel–Haenszel có khoảng tin cậy trên 1)."],
    ["**RQ3 – Dẫn hướng**", "Fuzzing được dẫn hướng bằng MC có tìm được nhiều bug hơn các cách dẫn hướng khác không, và lợi thế đó do chính MC hay do MC làm fuzzer đổi database thường xuyên hơn?",
      "RQ3.1 MCG so với CCG và QPG; RQ3.2 MCG so với FIX; RQ3.3 số bug khác nhau (lọc trùng theo commit sửa lỗi); RQ3.4 phân tích lại dữ liệu gốc của bài.\nCách làm: 4 nhánh × 2 mục tiêu (SQLite với TLP-WHERE, DuckDB với NoREC) × 10 lần × 24 giờ. MCG dẫn hướng bằng MC; CCG bằng coverage thường; QPG bằng kế hoạch thực thi truy vấn (query plan); FIX đổi database đều đặn với cùng tần suất mà không dùng MC (nhóm đối chứng)."],
  ] },
  { t: "p", text: "Từ mc-validity sang MTEval:" },
  { t: "bullets", items: [
    `**RQ1** giữ nghĩa “hiệu lực” nhưng mở rộng: thay vì chỉ so MC với coverage, so cả ${nMetrics} thước đo đã đăng ký trên nhiều chương trình.`,
    "**RQ2, RQ3** đổi nghĩa: RQ2 của MTEval hỏi về **quy mô** (nhỏ đến lớn); “cơ chế” chuyển thành RQ3; thí nghiệm **dẫn hướng fuzzing** của mc-validity không còn trong MTEval.",
    `Nhánh \`meta_metric\` của anh Huy (27/11) đã chấm lại ${huy.subjects} chương trình từ các gói Zenodo: ${vi(huy.suites)} bộ test, ${huy.metrics} thước đo, và kiểm tra meta-metric nào đẩy được thước đo “rác” C_random xuống cuối bảng xếp hạng.`,
    "Cả ba RQ cần ma trận kill **theo từng cặp** và coverage **theo từng cặp**: đúng hai phần Nhóm 1 đã kiểm chứng. Vì vậy các ô kill không ổn định và cách chọn mutant ảnh hưởng trực tiếp tới kết luận (mục A8).",
    "Trước khi chuyển sang MTEval, bạn ở đội A của mc-validity và làm RQ1 (các file `RQ1_NhomA_*.docx` trong `C:\\IT5440`).",
  ] },

  { t: "h2", text: "A8. Lỗi cài tay, lỗi thật và mutant (việc tuần 30/11–06/12)" },
  { t: "p", text: "Sau buổi họp 29/11, nhóm nhận các góp ý (feedbacks) ghi trong `việc tuần này.txt`; Nhóm 1 phải làm rõ dữ liệu dùng làm đáp án. Hai việc của bạn: lỗi cài tay là gì và có lấy thêm lỗi thật được không; mutant được cài thế nào và có gây bias làm sai bước đánh giá không. Chi tiết và số liệu ở báo cáo tuần." },
  { t: "table", head: ["", "Lỗi thật", "Lỗi cài tay", "Mutant"], widths: [16, 28, 28, 28], rows: [
    ["Là gì", "Lỗi xảy ra thật khi phát triển, có báo cáo và bản sửa", "Lỗi do nhà nghiên cứu cố ý viết vào chương trình (bộ Siemens, 1994)", "Bản sửa nhỏ do công cụ Mull tạo theo toán tử cố định"],
    ["Đặc điểm", "Đúng là cái cần bắt, nhưng hiếm, khó tái lập", "Mỗi bản thường sửa một dòng; chỉ giữ lỗi mà 3–350 test phát hiện; khó phát hiện hơn lỗi thật (Andrews và cộng sự 2005)", "Rất nhiều, tự động; chỉ có những kiểu sửa mà toán tử làm được; nhiều mutant thừa"],
    ["Trong MTEval", `Defect4MR (bộ riêng); gói SQLite có ${RB.entries} lỗi thật nhưng bộ cặp chỉ phát hiện ${RB.detected.length}`, `${seededN} bản ở 6 gói SIR; MR phát hiện ${seededDet}`, "Mọi gói; là đáp án chính (MS_mt)"],
  ] },
  { t: "bullets", items: [
    `Đọc từng bản lỗi cài tay: chỉ **${mullExact}/${seededN}** là đúng một mutant Mull; **${mullNone}/${seededN}** thuộc loại Mull không có (thiếu điều kiện hoặc câu lệnh, đổi && thành ||, đổi biến...).`,
    `Mutant thừa nhiều: ví dụ tot_info có ${BI.profile.totinfo.killed} mutant bị giết nhưng chỉ ${BI.profile.totinfo.minimal_sets} mutant tối thiểu.`,
    "Chấm lại các thước đo với 8 cách chọn đáp án (cùng cách lấy mẫu với Nhóm 2): ở 6 chương trình SIR, cách đếm mutant không đổi kết luận; ở SQLite, lợi thế của MC so với coverage mất khi bỏ kill lẫn crash hoặc chỉ giữ mutant tối thiểu; đáp án lỗi cài tay cho kết luận yếu hơn; kết quả phụ thuộc chương trình nhiều hơn phụ thuộc đáp án.",
  ] },

  // ================================================================ PART B
  { t: "pagebreak" },
  { t: "h1", text: "Phần B. Phần của Nhóm 1" },
  { t: "h2", text: "B1. Mục tiêu" },
  { t: "p", text: "Nhóm 1 trả lời câu hỏi: **bộ dữ liệu của MTEval có đúng và có tạo lại được không?** Nếu dữ liệu sai, thiếu thông tin, hoặc chỉ tạo được trên máy của người làm ra nó, thì kết quả của Nhóm 2 và của bài báo không đáng tin." },
  { t: "h2", text: "B2. Tái lập nghĩa là gì" },
  { t: "p", text: "**Tái lập** (reproduce): người khác, trên máy khác, chỉ dùng mã nguồn và hướng dẫn, tạo lại được đúng dữ liệu. Báo cáo kiểm chứng của Chi kiểm tra ở hai mức A và B. Phần của bạn là mức C, chặt nhất; bạn đã đề xuất Chi thêm mức này vào báo cáo." },
  { t: "table", head: ["Mức", "Làm gì", "Ai làm"], widths: [12, 58, 30], rows: [
    ["A", "Tải gói từ Zenodo, kiểm tra checksum", "Chi (báo cáo kiểm chứng)"],
    ["B", "Dựng lại môi trường, chạy lại một phần (ví dụ coverage) bằng các file có sẵn trong gói, rồi so", "Chi (báo cáo kiểm chứng)"],
    ["C", "Tạo lại **toàn bộ** gói từ mã nguồn theo hướng dẫn, trên máy khác, rồi so từng file", "Việt (Phần C)"],
  ] },
  { t: "p", text: "Khi so hai gói, có ba cách so từ chặt đến lỏng:" },
  { t: "numbered", instance: 2, items: [
    "**Trùng từng byte** (byte-identical): hai file giống nhau tới từng byte, kiểm tra bằng mã băm SHA-256.",
    "**Trùng nội dung kill**: file có thể khác ở thông tin phụ (ví dụ thêm một trường), nhưng kết quả kill của mutant giống.",
    "**Trùng từng ô**: đếm bao nhiêu ô của ma trận kill giống nhau.",
  ] },
  { t: "h2", text: "B3. Ai làm gì" },
  { t: "table", head: ["Thành viên", "Phần việc (theo các file đã có đến 29/11)"], widths: [18, 82], rows: [
    ["Chi (trưởng nhóm)", "Chia việc, chuẩn bị gói chạy SIR cho các thành viên (`goi_chay_sir_2prog_27-11`). Viết **báo cáo kiểm chứng dataset** (`MTEval_kiem_chung_dataset_27-11.pdf`): đặt tiêu chí, kiểm tra mức A và mức B, chạy lại một mẫu 200 ô kill mỗi chương trình (100 ô bị giết, 100 ô không; đạt nếu ít nhất 190/200 ô ra giống). Ngày 28/11 Chi còn chạy lại toàn bộ kill 2 lần trên intekcom (`~/chi_flaky`), chưa có file so sánh"],
    ["Chị Trang", "Ngày 27/11 chạy print_tokens và print_tokens2 trên intekcom bằng gói chạy của Chi. print_tokens chạy xong, và chính lần chạy này là dữ liệu kill của gói print_tokens trên Zenodo; print_tokens2 chưa chạy xong (lỗi ở một cặp). Kết quả ở nhánh `Trang.VTH262095M-sir-printtokens-results`"],
    ["Việt (bạn)", "Mức C cho 6 chương trình SIR: tạo lại từ mã nguồn và so từng file với Zenodo; chạy lại mọi ô kill 5 lần để tách ô ngẫu nhiên; ghi các chỗ hướng dẫn thiếu hoặc sai; góp ý báo cáo của Chi (Phần C). Tuần 30/11–06/12: lỗi cài tay, lỗi thật, cách cài mutant và bias (mục A8)"],
  ] },
  { t: "p", text: "Việc tuần 30/11–06/12 của Nhóm 1 (`việc tuần này.txt`): (1) làm rõ lỗi cài tay, tìm thêm lỗi thật (bạn); (2) làm rõ phiên bản cụ thể của các chương trình và điểm đặc biệt của phiên bản đó; (3) làm rõ cách cài mutant, có bias không (bạn); (4) tìm thêm MR cho các bộ dữ liệu từ các bài báo mới nhất, liệt kê MR cho từng bộ." },
  { t: "h2", text: "B4. Tình trạng 4 việc của Nhóm 1" },
  { t: "p", text: "Bảng dưới chỉ dựa trên các file đã có (báo cáo của Chi, nhánh của chị Trang, kết quả của bạn); phần Chi và chị Trang đang làm mà chưa gửi thì chưa tính." },
  { t: "table", head: ["Việc của Nhóm 1", "Trạng thái", "Đã có gì"], widths: [32, 18, 50], rows: [
    ["Chạy lại đánh giá trên các bài báo dùng cùng dataset", st("todo"), "Chưa thấy trong các file đã có; không thuộc việc riêng của bạn"],
    ["Kiểm tra mutant, lỗi thật trên các chương trình", st("part"), `Báo cáo của Chi (bản lỗi phát hiện được, mutant bị dừng sau 50 timeout); kiểm tra nhanh print_tokens của chị Trang; bạn so từng mutant và từng bản lỗi của 6 chương trình SIR; tuần này bạn phân loại ${seededN} bản lỗi cài tay, đo bias của mutant trên 8 gói, kiểm ${RB.entries} lỗi thật SQLite (mục A8)`],
    ["Kiểm tra thông tin trong dataset đã đủ chưa", st("part"), "Báo cáo của Chi (những điều người dùng cần biết); bạn tìm ra các chỗ thiếu hoặc ghi sai (mục C5)"],
    ["Đảm bảo dataset tái tạo được trên máy bất kỳ chỉ với source code", st("part"), "Mức A, B của Chi; mức C của bạn cho 6 chương trình SIR. Chưa tạo lại từ đầu: print_tokens2, grep"],
  ] },

  // ================================================================ PART C
  { t: "pagebreak" },
  { t: "h1", text: "Phần C. Phần của bạn" },
  { t: "h2", text: "C1. Việc được giao" },
  { t: "p", text: "Theo `Hướng dẫn.txt`: lấy source code nhánh `fix/audit-22-11`, làm theo hướng dẫn để tạo lại dataset từ đầu rồi so với gói mẫu trên Zenodo, làm thử tcas trước; bước nào thiếu, không rõ hay mơ hồ thì hỏi lại Chi. Sau tcas, bạn làm tiếp tot_info, replace, rồi schedule, schedule2, print_tokens." },
  { t: "table", head: ["Việc", "Trạng thái", "Ghi chú"], widths: [36, 18, 46], rows: [
    ["Tạo lại dataset từ đầu, so với gói mẫu (tcas trước)", st("done", `${PROGS.length} chương trình`), "tcas, tot_info, replace, schedule, schedule2, print_tokens. Còn print_tokens2 và grep"],
    ["Bước nào thiếu hoặc mơ hồ thì hỏi lại", st("done"), "Chỗ thiếu hoặc sai ở mục 7, câu hỏi cho Chi ở mục 9, góp ý báo cáo của Chi ở mục 11 của file tổng hợp"],
    ["Tự quyết cách xử lý các ô kill ngẫu nhiên", st("done"), "Chạy lại mọi ô 5 lần, đánh dấu ô không ổn định (mục C5)"],
    ["Tuần 30/11–06/12: làm rõ lỗi cài tay, tìm thêm lỗi thật", st("part", "đã khảo sát"), "Định nghĩa, phân loại từng bản lỗi; nguồn lỗi thật cho từng bộ; tích hợp lỗi thật chờ nhóm chọn phương án (báo cáo tuần, mục 3.4)"],
    ["Tuần 30/11–06/12: làm rõ cách cài mutant, có bias không", st("done"), "Quy trình Mull; đo bias trên 8 gói; chấm lại theo 8 đáp án (báo cáo tuần, mục 4–5)"],
  ] },
  { t: "h2", text: "C2. Máy chạy và cách làm" },
  { t: "bullets", items: [
    "Mọi thí nghiệm chạy trên máy chủ dùng chung **intekcom** (16 luồng, 22 GB RAM, có Docker), thư mục `~/IT5440/mteval_repro`. Máy Windows của bạn chỉ dùng để viết tài liệu.",
    "Dùng đúng image của bản phát hành (`dc_sqlite:latest`). tcas chạy thêm trên một image build độc lập để xem kết quả có phụ thuộc image không.",
    "Không sửa script gốc. Chỗ hướng dẫn thiếu thì bổ sung tối thiểu và ghi lại. Mỗi chương trình chạy trên 1 nhân, như bản phát hành; riêng bước kill của print_tokens được chia cho nhiều nhân (mục C5).",
    "Quy tắc trên máy chung: dùng tối đa 12 trong 16 luồng; không dùng `sudo`, không ghi vào `/tmp`; không đụng container, tmux hay dữ liệu của người khác; mật khẩu và token không ghi ra file hay đưa lên git.",
    "Kết quả lưu trên GitHub, nhánh `vietnnq-tcas-repro`: mỗi lần chạy một thư mục `runs/2026-11-28_<chương trình>` gồm README tiếng Việt, kết quả, script, log và file `SHA256SUMS`.",
  ] },
  { t: "h2", text: "C3. Những gì đã làm, theo thứ tự" },
  { t: "table", head: ["Bước", "Làm gì", "Kết quả chính"], widths: [24, 30, 46], rows: [
    ["1. tcas\n28/11, code `9409244`", "Tạo lại gói trên 2 image Docker khác nhau, so với gói Zenodo",
      `Hai image cho ${frac(l12)} file giống hệt nhau. So với Zenodo: ${frac(files.tcas.files)} file trùng từng byte; ${vi(diffList(files.tcas).length)} file còn lại chỉ khác ở vài trường thông tin mà bản ${pkgVersion} có, còn code lúc đó chưa tạo hoặc hướng dẫn chưa ghi cách tạo; kill của cả ${info.tcas.mutants} mutant trùng`],
    ["2. tot_info, replace\n28/11, code `9409244`", "Cùng cách làm",
      `Cặp test, follow-up, coverage, cặp hợp lệ trùng từng byte. Kill trùng ${killSame("totinfo")} mutant (tot_info) và ${killSame("replace")} mutant (replace); phần lệch do ô ngẫu nhiên và timeout`],
    ["3. Chạy lại kiểm tra độ ổn định\n28/11", "Chạy mọi ô kill thêm 4 lần, mỗi ô có 5 kết quả",
      `Ô không ổn định: ${OLD.map((p) => `${NAME[p]} ${vi(unstable(p))}`).join(", ")}. Phần lõi trùng Zenodo: ${coreTxt(OLD)}`],
    ["4. schedule, schedule2, print_tokens\n28–29/11, code `17054f6`", "Cùng cách làm, rồi chạy lại mỗi ô 5 lần",
      `schedule trùng ${frac(files.schedule.files)} file. schedule2: code repo dùng sai tỉ lệ (${frac(files.schedule2_repo.files)} file trùng), sửa lại thì ${frac(files.schedule2.files)}. print_tokens: dữ liệu đầu vào trùng từng byte, kill trùng ${killSame("printtokens")} mutant. Phần lõi: ${coreTxt(NEW)}`],
    ["5. Đóng gói lại bằng code mới nhất\n28–29/11, code `17054f6`", "Đóng gói lại tcas, tot_info, replace để xem code mới đã tạo được thông tin của bản 1.1.1 chưa",
      `File trùng: tcas ${frac(repack.tcas)}, tot_info ${frac(repack.totinfo)}, replace ${frac(repack.replace)}. Ở tcas, ${tcasLeft.length} file còn khác đều do thiếu mục \`kill_stability\``],
    ["6. Góp ý báo cáo của Chi\n28/11", "Đọc báo cáo kiểm chứng, đối chiếu với kết quả của mình", "Góp ý ở mục 11 của file tổng hợp; đề xuất thêm mức C vào báo cáo"],
    ["7. Viết kết quả\n28–29/11", "README tiếng Việt và SHA256SUMS cho từng thư mục kết quả; push nhánh `vietnnq-tcas-repro`; file tổng hợp", "Commit cuối `fe651ed`, không có dòng Co-Authored-By"],
  ] },
  { t: "h2", text: "C4. Kết quả theo chương trình" },
  { t: "table", head: ["Chương trình", "File trùng từng byte với gói Zenodo", "Mutant có kill trùng", "Ô kill không ổn định", "Phần lõi trùng Zenodo"], widths: [16, 28, 17, 19, 20], rows: [
    [NAME.tcas, frac(repack.tcas), killSame("tcas"), vi(unstable("tcas")), `${core.tcas.identical_to_zenodo}/${core.tcas.mutants}`],
    [NAME.totinfo, frac(repack.totinfo), killSame("totinfo"), vi(unstable("totinfo")), `${core.totinfo.identical_to_zenodo}/${core.totinfo.mutants}`],
    [NAME.replace, frac(repack.replace), killSame("replace"), vi(unstable("replace")), `${core.replace.identical_to_zenodo}/${core.replace.mutants}`],
    [NAME.schedule, frac(files.schedule.files), killSame("schedule"), vi(unstable("schedule")), `${core.schedule.identical_to_zenodo}/${core.schedule.mutants}`],
    [NAME.schedule2, `${frac(files.schedule2.files)} sau khi sửa tỉ lệ\n(code repo: ${frac(files.schedule2_repo.files)})`, killSame("schedule2"), vi(unstable("schedule2")), `${core.schedule2.identical_to_zenodo}/${core.schedule2.mutants}`],
    [NAME.printtokens, frac(files.printtokens.files), killSame("printtokens"), `${vi(unstable("printtokens"))}\n(không chạy lại ${listM(skipPT)})`, `${core.printtokens.identical_to_zenodo}/${core.printtokens.mutants}`],
  ] },
  { t: "bullets", items: [
    `Cột 2: gói tạo lại bằng code mới nhất \`17054f6\`. Với code cũ \`9409244\` số file trùng thấp hơn (tcas ${frac(files.tcas.files)}, tot_info ${frac(files.totinfo.files)}, replace ${frac(files.replace.files)}), chủ yếu vì code cũ chưa tạo các trường thông tin của bản ${pkgVersion}.`,
    "Cột 3: so dữ liệu kill của từng mutant, không tính thông tin phụ.",
    `Cột 4: chạy lại mọi ô thêm 4 lần; print_tokens không chạy lại ${listM(skipPT)} vì mỗi lần mất hàng giờ.`,
    "Cột 5: chỉ xét các mutant không có ô không ổn định và không có timeout (gọi là **phần lõi**).",
  ] },

  { t: "h2", text: "C5. Các phát hiện chính, giải thích dễ hiểu" },
  { t: "h3", text: "Ô kết quả ngẫu nhiên" },
  { t: "p", text: "Cùng một mutant, cùng một cặp, chạy nhiều lần mà kết quả lúc này lúc khác, ví dụ lúc crash lúc không. Nguyên nhân thường là mutant đọc hoặc ghi sai vùng nhớ, nên kết quả phụ thuộc những thứ ngẫu nhiên như vị trí bộ nhớ hay thời điểm chạy. Ở replace có nhiều ô lúc chương trình tự hủy (tín hiệu SIGABRT), lúc chạy bình thường. Ở tot_info, mutant m211 in ra một biến chưa được gán giá trị, nên số in ra đổi sau mỗi lần chạy." },
  { t: "p", text: `Cách xử lý đã chọn: chạy lại mọi ô thêm 4 lần, mỗi ô có 5 kết quả; ô nào ra hơn một loại kết quả thì đánh dấu **không ổn định**. Tổng cộng ${vi(totUnstable)} ô không ổn định ở ${PROGS.length} chương trình, nhiều nhất là replace (${vi(unstable("replace"))} ô).` },
  { t: "p", text: `Sau đó bỏ các mutant có ô không ổn định và các mutant có timeout; phần còn lại là **phần lõi**. Phần lõi trùng gói Zenodo hoàn toàn ở ${coreFull.length} chương trình; print_tokens trùng ${core.printtokens.identical_to_zenodo}/${core.printtokens.mutants} (${coreDiffTxt}, dù cả 5 lần chạy lại đều cho cùng một kết quả: có thể do khác máy hoặc rất hiếm gặp).` },
  { t: "h3", text: "Timeout phụ thuộc tốc độ máy" },
  { t: "p", text: "Với tot_info, mỗi phía của cặp chỉ được chạy 2 giây. Có mutant chạy quá 2 giây trên intekcom nhưng kịp trong 2 giây trên máy đã tạo gói, nên ở đây ra timeout còn trong gói thì không. Mutant bị dừng sau 50 timeout, nên các ô sau đó cũng khác. Ngoài ra gói Zenodo của tot_info không áp dụng quy tắc dừng sau 50 timeout, dù `subject_meta.json` ghi 50." },
  { t: "p", text: "Bài học: kết quả kill phụ thuộc tốc độ máy. Muốn tái lập đúng, gói cần ghi rõ máy đã chạy và quy tắc đã áp dụng." },
  { t: "h3", text: "schedule2: code sinh cặp dùng sai tỉ lệ" },
  { t: "p", text: "Lệnh `4 r` của schedule bỏ chặn tiến trình nằm ở vị trí tỉ lệ r trong hàng đợi bị chặn. Với r = 1,00, cách SIR tính vị trí trỏ ra ngoài hàng đợi nên lệnh không làm gì; vì vậy code sinh cặp dùng 0,999 cho schedule. Nhưng code trong repo dùng 0,999 cho **cả schedule2**, trong khi gói schedule2 trên Zenodo được sinh bằng 1,00 (bản code cũ ngày 24/11 trong gói chạy)." },
  { t: "p", text: `Hậu quả: tạo lại bằng code repo thì ${vi(fuDiff2)} file đầu vào của test theo sau khác, chỉ ${frac(files.schedule2_repo.files)} file trùng. Sửa 2 dòng về 1,00 thì ${frac(files.schedule2.files)} file trùng; chỗ còn lệch là ${listM(s2diff)}, đều có ô không ổn định. Đề xuất: sửa \`sir_gen.py\` để chỉ schedule dùng 0,999.` },
  { t: "h3", text: "print_tokens: gói được chạy bằng code cũ" },
  { t: "p", text: "Một số mutant của print_tokens in ra rất nhiều, gần như không dừng. Code hiện tại ghi đầu ra vào file, giới hạn 16 MB; vượt quá thì chương trình bị dừng và tính là **crash**. Gói trên Zenodo lại được chạy bằng code cũ trong gói chạy mà chị Trang dùng: đọc đầu ra vào bộ nhớ, không giới hạn, nên những mutant đó chạy hết 2 giây và bị tính là **timeout**. Code cũ này không có trong repo, và `subject_meta.json` của gói ghi sai về giới hạn đầu ra." },
  { t: "p", text: `Hậu quả: cặp test, follow-up, coverage, cặp hợp lệ và bản lỗi vẫn trùng từng byte, nhưng kill chỉ trùng ${killSame("printtokens")} mutant. Rõ nhất là m45: với code hiện tại nó lúc crash lúc timeout tùy máy bận hay rảnh, và một mình chạy mất ${hm(ptDur.seconds["45"])} trên một nhân (code cũ: khoảng 3 phút). Để chạy kịp, bước kill của print_tokens được chia cho nhiều nhân, dùng đúng code của pipeline (đã kiểm chứng: chạy lại m0 cho bản ghi trùng từng byte).` },
  { t: "p", text: "Đề xuất: ghi đúng giới hạn đầu ra và ghi vào `deviations` rằng kill chạy bằng code cũ; đưa code cũ vào repo, hoặc phát hành lại print_tokens bằng code hiện tại." },
  { t: "h3", text: "Thiếu code hoặc hướng dẫn" },
  { t: "bullets", items: [
    `**Mục kill_stability:** gói bản ${pkgVersion} có mục này (chạy lại một mẫu ${ksCells} ô để kiểm tra độ ổn định), nhưng script tạo ra nó (\`kill_stability.py\`, \`stab_large.py\`) và dữ liệu \`~/chi/mteval_release/stability_2711\` không có trong repo.`,
    `**Seed của tcas ghi sai:** gói ghi seed sinh cặp là ${seedMeta}, nhưng cặp tcas chỉ trùng khi dùng 20261123, seed mặc định của \`gen_tcas_xie.py\`.`,
    "**Danh sách cxx_default:** khi đóng gói tcas phải truyền thêm danh sách mutant thuộc nhóm toán tử mặc định của Mull; hướng dẫn không ghi bước này.",
    `**tcas có test đọc ngoài mảng:** một số test cho “tầng độ cao” nằm ngoài khoảng 0–3, nên chương trình đọc ngoài mảng và kết quả phụ thuộc trình biên dịch (gcc hay clang). ${vi(tcOOB.oob_pairs)} cặp bị ảnh hưởng; đề xuất đánh dấu chúng không hợp lệ.`,
    "**Hướng dẫn thiếu lệnh:** thiếu lệnh `docker run` đầy đủ cho tcas, cách build chương trình gốc dùng để sinh cặp... Danh sách đầy đủ ở mục 7 của file tổng hợp; đề xuất sửa ở README của từng thư mục kết quả.",
  ] },

  { t: "h2", text: "C6. Kết quả có ý nghĩa gì" },
  { t: "bullets", items: [
    "**Dữ liệu đầu vào đáng tin:** cặp test, coverage, cặp hợp lệ tạo lại được giống từng byte trên một máy khác, với image Docker của bản phát hành. Nhóm 2 có thể yên tâm dùng phần này.",
    "**Ma trận kill dùng được nhưng có phần ngẫu nhiên:** một số ô không ổn định, và timeout phụ thuộc tốc độ máy. Nên phát hành kèm danh sách ô không ổn định; Nhóm 2 nên tính thước đo trên cả gói đầy đủ lẫn phần lõi để xem kết luận có đổi không.",
    "**Vài chỗ cần sửa trước khi công bố:** code sinh cặp của schedule2, metadata và runner của print_tokens, code kill_stability, seed của tcas, các cặp tcas đọc ngoài mảng.",
    "**Hướng dẫn cần bổ sung** để người ngoài tự làm được: lệnh docker đầy đủ, cách build chương trình gốc, danh sách cxx_default...",
  ] },

  { t: "h2", text: "C7. Việc tiếp theo" },
  { t: "numbered", instance: 3, items: [
    "Gửi nhóm tin nhắn ở Phụ lục A của báo cáo tuần, kèm báo cáo, trước buổi họp 21h thứ Năm 03/12.",
    "Ở buổi họp: trình bày ngắn theo khung “Đọc nhanh” của báo cáo tuần; xin nhóm chọn phương án lỗi thật (báo cáo tuần, mục 3.4) và cách báo cáo độ nhạy của đáp án (mục 5.5).",
    "Nếu nhóm đồng ý: tạo lại print_tokens2 và grep. grep có nhiều mutant chạy lâu, nên chia bước kill cho nhiều nhân như đã làm với print_tokens.",
    "Tháng 12: viết phần của mình trong paper và tiểu luận (tái lập dataset SIR, lỗi cài tay và mutant), chuẩn bị trình bày và ôn 3 câu thi (mục C8 và file `Bao_cao_tong_hop_cuoi_ky_IT5440_01-12-2026.docx`).",
  ] },

  { t: "h2", text: "C8. Hỏi đáp để ôn họp và thi" },
  { t: "table", head: ["Câu hỏi", "Trả lời ngắn"], widths: [30, 70], rows: [
    ["MTEval để làm gì?", "Để biết thước đo nào cho biết đúng chất lượng bộ test kiểm thử biến hình, bằng cách so điểm của thước đo với số mutant bộ test giết được."],
    ["Zenodo khác GitHub thế nào?", "GitHub giữ code, thay đổi liên tục. Zenodo giữ bản dữ liệu đã chốt, có DOI, công bố xong thì không sửa được, nên ai tải cũng nhận đúng một bản."],
    ["tcas có phải bộ test không?", "Không. tcas là chương trình bị kiểm thử (subject). Bộ test có sẵn của SIR đi kèm nó, MTEval tạo cặp test từ bộ đó."],
    ["Vì sao phải tái lập?", "Nếu dữ liệu sai hoặc thiếu bước thì mọi kết luận về thước đo đều sai. Tái lập trên máy khác, chỉ từ mã nguồn, là cách kiểm tra cả dữ liệu lẫn hướng dẫn."],
    ["“Trùng từng byte” kiểm tra thế nào?", "So mã băm SHA-256 của từng cặp file; chỉ cần lệch 1 byte là mã khác."],
    ["Vì sao kill không trùng 100%?", "Có ô ngẫu nhiên (mutant đọc hoặc ghi sai vùng nhớ), timeout phụ thuộc tốc độ máy, và print_tokens được chạy bằng code cũ."],
    ["Vì sao chạy lại 5 lần?", `Một lần chạy lại không phân biệt được ô ngẫu nhiên với lệch thật. Với 5 lần, ô đổi kết quả thường xuyên sẽ lộ ra; ô rất hiếm khi đổi vẫn có thể sót: ô đổi 1 lần trong 10 vẫn có ${pct(missP)} khả năng cho cùng kết quả cả 5 lần.`],
    ["RQ1, RQ2, RQ3 là gì?", "Theo slide báo cáo lần 2 của MTEval: RQ1 hiệu lực (cách đo nào bám khả năng bắt lỗi khi cố định k), RQ2 quy mô (kết quả có giữ từ chương trình nhỏ đến DBMS không), RQ3 cơ chế (vì sao cách đo thắng hoặc thua). RQ của dự án cũ mc-validity khác (có RQ về dẫn hướng fuzzing), xem mục A7."],
    ["Lỗi cài tay là gì?", "Lỗi do nhà nghiên cứu cố ý viết vào chương trình (bộ Siemens, 1994), mỗi bản thường sửa một dòng, chỉ giữ lỗi mà 3–350 test phát hiện. Không phải lỗi thật; khó phát hiện hơn lỗi thật (Andrews và cộng sự 2005)."],
    ["Mutant có đại diện cho lỗi cài tay không?", `Chỉ một phần nhỏ: ${mullExact}/${seededN} bản lỗi cài tay đúng là một mutant Mull; phần lớn là kiểu Mull không có (thiếu điều kiện, câu lệnh, đổi && thành ||...).`],
    ["Bias của mutant có làm sai kết luận không?", "Ở 6 chương trình SIR, cách đếm mutant (bỏ mutant thừa, bỏ ô không ổn định, bỏ kill lẫn crash) không đổi kết luận; ở SQLite, lợi thế của MC mất khi bỏ kill lẫn crash hoặc chỉ giữ mutant tối thiểu; đổi sang lỗi cài tay thì kết luận yếu đi; kết quả phụ thuộc chương trình. Nên báo cáo kết luận là “đối với mutant Mull” kèm bảng độ nhạy."],
    ["Vai trò của bạn trong nhóm? (câu 3 của bài thi)", "Gợi ý: em ở Nhóm 1, phụ trách tái lập bộ dữ liệu của các chương trình SIR: tự chạy lại toàn bộ quy trình từ mã nguồn trên máy chủ, so từng file với gói trên Zenodo, tìm nguyên nhân các chỗ lệch (ô ngẫu nhiên, sai tỉ lệ ở schedule2, code cũ ở print_tokens), ghi lại các chỗ hướng dẫn thiếu và đề xuất cách sửa cho nhóm. Tuần cuối em làm rõ lỗi cài tay, nguồn lỗi thật và bias của mutant, và kiểm tra kết luận của Nhóm 2 có đổi khi đổi đáp án không."],
  ] },

  // ================================================================ appendices
  { t: "pagebreak" },
  { t: "h1", text: "Phụ lục" },
  { t: "h2", text: "Phụ lục 1. Bảng thuật ngữ" },
  { t: "table", head: ["Thuật ngữ", "Nghĩa"], widths: [30, 70], rows: [
    ["Kiểm thử biến hình (MT)", "Kiểm thử không cần biết kết quả đúng: chạy hai lần có liên quan và kiểm tra quan hệ giữa hai kết quả"],
    ["Quan hệ biến hình (MR)", "Quy tắc nói hai kết quả phải liên quan thế nào, ví dụ sin(x) = sin(π − x)"],
    ["Test nguồn, test theo sau", "Lần chạy đầu (source) và lần chạy được tạo từ nó theo MR (follow-up)"],
    ["Cặp test (pair)", "Test nguồn cùng test theo sau của nó"],
    ["Cặp hợp lệ", "Cặp thỏa MR trên chương trình gốc (bước clean); cặp vi phạm ngay trên bản gốc bị loại"],
    ["Oracle", "Cách biết kết quả đúng của một test"],
    ["Bộ test (test suite)", "Một tập cặp test; MTEval bốc ngẫu nhiên nhiều bộ để chấm thước đo"],
    ["Độ phủ (coverage)", "Những dòng, nhánh, hàm của code mà test chạy qua"],
    ["Thước đo độ đầy đủ", "Con số cho biết bộ test tốt đến đâu mà không cần biết lỗi ở đâu (adequacy criterion)"],
    ["Meta-metric", "Thước đo dùng để chấm thước đo, ví dụ hệ số tương quan giữa điểm và số mutant bị giết"],
    ["MC (Metamorphic Coverage)", "Phần code chỉ một trong hai đầu vào của cặp chạy qua; đề xuất của Ba, Jiang và Rigger (ISSTA 2026)"],
    ["Kendall τ, Δτ", "Hệ số tương quan hạng (từ −1 đến 1): hai đại lượng có cùng tăng cùng giảm không. Δτ là chênh lệch τ giữa hai thước đo"],
    ["Fuzzing", "Tự động sinh rất nhiều đầu vào để tìm bug; dẫn hướng là dùng một tín hiệu (MC, coverage...) để chọn đầu vào tiếp theo"],
    ["Mutant", "Bản sao chương trình có một chỗ sửa nhỏ, đóng vai lỗi nhân tạo"],
    ["Giết (kill)", "Cặp test phát hiện ra mutant: MR bị vi phạm khi chạy trên mutant"],
    ["Crash, timeout", "Chương trình sập; chương trình chạy quá giới hạn thời gian"],
    ["Ma trận kill, ô", "Bảng mutant × cặp; mỗi ô là kết quả của một cặp trên một mutant"],
    ["Ô không ổn định", "Ô cho kết quả khác nhau giữa các lần chạy lại"],
    ["Phần lõi", "Các mutant không có ô không ổn định và không có timeout"],
    ["Bản lỗi cài tay (seeded fault)", "Bản chương trình do con người cố ý cài lỗi sẵn, có trong SIR; không phải lỗi thật"],
    ["Lỗi thật (real fault)", "Lỗi xảy ra thật khi phát triển phần mềm, có báo cáo lỗi và bản sửa"],
    ["Toán tử đột biến (mutation operator)", "Quy tắc sửa code để tạo mutant, ví dụ đổi `>` thành `>=`; Mull gom chúng thành nhóm `cxx_default` (18 toán tử) và `cxx_all` (40 toán tử)"],
    ["Mutant tương đương", "Mutant cho kết quả giống hệt chương trình gốc với mọi đầu vào, nên không bao giờ bị giết"],
    ["Mutant trùng, mutant bị bao hàm", "Trùng: bị giết bởi đúng cùng các cặp như mutant khác. Bị bao hàm: mọi cặp giết một mutant khác cũng giết nó"],
    ["Tập mutant tối thiểu", "Các mutant không bị mutant nào khác bao hàm (mỗi tập kill một đại diện); MS_mt_min tính trên tập này"],
    ["Đáp án (ground truth)", "Đại lượng coi là “khả năng bắt lỗi thật” để chấm thước đo; MTEval dùng MS_mt (tỉ lệ mutant bị giết)"],
    ["Bias (độ lệch)", "Sai lệch có hệ thống của dữ liệu hay cách đo, làm kết luận nghiêng về một phía"],
    ["Subject", "Chương trình đối tượng, tức phần mềm bị kiểm thử (tcas, SQLite...)"],
    ["SIR, bộ Siemens", "SIR là kho chương trình mẫu cho nghiên cứu kiểm thử; bộ Siemens là 7 chương trình C nhỏ trong đó"],
    ["Mull", "Công cụ tự tạo mutant cho chương trình C/C++"],
    ["SQLancer", "Công cụ tự sinh câu SQL để kiểm thử hệ quản trị cơ sở dữ liệu"],
    ["Docker, image, container", "Docker đóng gói hệ điều hành và công cụ thành một image; mỗi lần chạy image là một container"],
    ["Zenodo", "Kho lưu trữ mở cho dữ liệu nghiên cứu, do CERN vận hành"],
    ["DOI", "Mã định danh vĩnh viễn của một bản ghi, dùng để trích dẫn"],
    ["Bản nháp (draft)", "Bản ghi Zenodo chưa công bố, chỉ người có quyền mới thấy"],
    ["Token", "Chuỗi bí mật thay cho mật khẩu để chương trình truy cập tài khoản"],
    ["Checksum, mã băm (MD5, SHA-256)", "Mã tính từ nội dung file; lệch 1 byte là mã khác hẳn"],
    ["Trùng từng byte", "Hai file giống nhau hoàn toàn; kiểm tra bằng mã băm"],
    ["Tái lập (reproduce)", "Người khác, máy khác, chỉ từ mã nguồn, tạo lại được đúng dữ liệu"],
    ["Pipeline", "Chuỗi bước tự động: sinh cặp, build, cov, clean, kill, faults, đóng gói"],
    ["Runner", "Phần code chạy chương trình và ghi kết quả (đầu ra, crash, timeout)"],
    ["Seed", "Số khởi đầu của bộ sinh số ngẫu nhiên; cùng seed thì ra cùng kết quả"],
    ["stdout", "Đầu ra chuẩn: những gì chương trình in ra"],
    ["Commit, nhánh (branch), push", "Commit là một lần lưu thay đổi vào git; nhánh là một dòng commit riêng; push là đẩy lên GitHub"],
  ] },
  { t: "h2", text: "Phụ lục 2. Các file" },
  { t: "table", head: ["File", "Nội dung"], widths: [48, 52], rows: [
    ["`C:\\IT5440\\NewProject\\Giai_thich_du_an_MTEval_01-12-2026.docx`", "File này (bản cập nhật; bản 29/11 vẫn giữ nguyên)"],
    ["`C:\\IT5440\\NewProject\\Bao_cao_tuan_loi_cai_tay_mutant_01-12-2026.docx`", "Báo cáo tuần 30/11–06/12: lỗi cài tay, lỗi thật, mutant và bias"],
    ["`C:\\IT5440\\NewProject\\Bao_cao_tong_hop_cuoi_ky_IT5440_01-12-2026.docx`", "Tổng hợp cuối kỳ: lịch sử, tiểu luận, vai trò, đạo đức AI, chuẩn bị thi"],
    ["GitHub `png261/mteval`, nhánh `vietnnq-tcas-repro`, thư mục `runs/2026-12-01_seeded_faults_mutant_bias`", "Script, kết quả, log, README tiếng Việt của phân tích tuần này"],
    ["`presentations/2nd_report.pdf` (nhánh `main`)", "Slide báo cáo lần 2 của nhóm: RQ1–RQ3 của MTEval và kết quả"],
    ["`C:\\IT5440\\NewProject\\Tong_hop_ket_qua_28-11-2026.docx`", "File tổng hợp: toàn bộ kết quả, chỗ thiếu, đề xuất, câu hỏi cho Chi, tin nhắn (Phụ lục A, B)"],
    ["`C:\\IT5440\\NewProject\\Hướng dẫn.txt`", "Lịch môn học và việc được giao"],
    ["GitHub `png261/mteval`, nhánh `vietnnq-tcas-repro`, thư mục `runs/2026-11-28_*`", "README tiếng Việt, kết quả, script, log của từng lần chạy"],
    ["intekcom `~/IT5440/mteval_repro`", "Dữ liệu chạy đầy đủ: gói tạo lại, gói Zenodo, log"],
    ["`C:\\IT5440\\NewProject\\MTEval_kiem_chung_dataset_27-11.pdf`", "Báo cáo kiểm chứng của Chi"],
    ["`C:\\IT5440\\Project\\HISTORY.md`", "Nhật ký đề tài cũ (Metamorphic Coverage)"],
    ["`C:\\IT5440\\mc-validity` (repo `png261/mc-validity`)", "Nghiên cứu trước của nhóm lớn: định nghĩa RQ1–RQ3 (`README.md`, `PROTOCOL.md`, `rq1/`, `rq2/`, `rq3/`)"],
    ["`C:\\IT5440\\RQ1_NhomA_*.docx`", "Việc của bạn ở đội A (RQ1) trước khi chuyển sang MTEval"],
    ["`C:\\IT5440\\NewProject\\docs\\build_giai_thich_v2.js`, `data_mteval.js`", "Script tạo file này (đọc số từ các file kết quả)"],
  ] },
];

writeDoc({ title: "Giải thích dự án MTEval – Việt, Nhóm 1", shortTitle: "Giải thích dự án MTEval (01/12/2026)",
           description: "The MTEval project explained: the whole project, the part of Nhóm 1, the part of Việt", blocks, outPath: OUT })
  .then((p) => console.log("written", p));
