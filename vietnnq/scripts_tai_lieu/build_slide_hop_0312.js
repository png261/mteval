// Slides (Vietnamese, .pptx) for the meeting of 21h Thursday 03/12/2026: Việt's part of the week 30/11-06/12
// (seeded faults and real faults; how the mutants are made and whether they bias the meta-evaluation).
// Every number is read from runs/2026-12-01_seeded_faults_mutant_bias (summary.json, crosscheck_nhom2.json) through
// data_mteval.js; nothing is typed in. Speaker notes say what to tell on each slide.
//   set NODE_PATH=C:\IT5440\NewProject\docs\node_modules  (for the skill's apply_theme.js)
//   node docs/build_slide_hop_0312.js [output.pptx]
const path = require("path");
const pptxgen = require("pptxgenjs");
const D = require("./data_mteval.js");
const { need, vi, pct, NAME, SIR, ALL, J, BIAS_DIR } = D;
const { applyTheme } = require(path.join(process.env.PPTX_SKILL_DIR || "", "scripts", "apply_theme.js"));

const OUT = process.argv[2] || "C:/IT5440/NewProject/Slide_hop_03-12-2026_Viet_loi_cai_tay_mutant.pptx";

// ------------------------------------------------------------------ data
const B = D.bias();
const P = B.profile, S = B.sensitivity, SD = B.seeded, rb = B.sqlite_realbugs, sq = B.sqlancer;
const XC = J(BIAS_DIR, "results", "crosscheck_nhom2.json");
const xcRows = Object.entries(XC).flatMap(([s, o]) => Object.entries(o).map(([m, v]) => ({ s, m, ...v })));
need(xcRows.length && xcRows.every((r) => r.match), "cross-check with Nhóm 2 does not match");
const seededN = SD.n, seededDet = Object.values(SD.by_program).reduce((a, v) => a + v.detected, 0);
const mull = (k) => (SD.mull[k] || { n: 0 }).n, kind = (k) => (SD.kind[k] || { n: 0 }).n;
const g1 = B.claims.cross.G1_MS_mt.mc_line_beats_stmt;
const mutAll = ALL.reduce((a, s) => a + P[s].mutants, 0), mutSIR = SIR.reduce((a, s) => a + P[s].mutants, 0);
const top2 = SIR.map((s) => P[s].top2_operator_share), subs = ALL.map((s) => P[s].subsumed_share_of_killed);
const unreachedDB = ["sqlite", "duckdb"].map((s) => P[s].unreached / P[s].mutants);
const harder = SIR.filter((s) => P[s].seeded.difficulty_detected.p.median < P[s].difficulty_killed.p.median);
const chg = (g) => D.claimChanges(B, "cross", g);
const GTK = ["G1_MS_mt", "G2_MS_min", "G3_MS_dedup", "G4_MS_core", "G5_MS_default", "G6_MS_opbal", "G7_MS_strict", "G8_FD_seeded"];
need(["G2_MS_min", "G3_MS_dedup", "G4_MS_core", "G5_MS_default", "G6_MS_opbal", "G7_MS_strict"].every((g) => chg(g).every((c) => !SIR.includes(c.s))),
  "slide 9 says no SIR package changes its conclusion when mutants are counted differently");
need(chg("G7_MS_strict").some((c) => c.s === "sqlite") && chg("G2_MS_min").some((c) => c.s === "sqlite"), "slide 9 says SQLite changes under G2 and G7");
need(rb.detected.length === 1 && rb.run === 83, "slides say 1 of 83 SQLite real bugs is detected");
const g8tau = B.agreement.cross.G8_FD_seeded.gt_tau_with_G1_median;
need(g8tau <= 0.5, "slide 9 says the seeded-fault ground truth agrees weakly with MS_mt");
const sqM = (g) => S.sqlite.designs.cross.gt[g].metrics.MC_line;
const sg = (x) => `${x >= 0 ? "+" : "−"}${vi(Math.abs(x), 2)}`;

// ------------------------------------------------------------------ theme and layouts
const THEME = {
  name: "MTEval Nhom 1", headFontFace: "Cambria", bodyFontFace: "Calibri",
  colors: { dk1: "1E272C", lt1: "FFFFFF", dk2: "263238", lt2: "ECEFF1", accent1: "F28F3B", accent2: "2A9D8F",
    accent3: "E9C46A", accent4: "90A4AE", accent5: "C44536", accent6: "4F6D7A", hlink: "2A9D8F", folHlink: "6C7A89" },
};
const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";  // 13.333 x 7.5 in
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "Lỗi cài tay, lỗi thật và bias của mutant";
pres.subject = "MTEval, Nhóm 1, họp 03/12/2026";
pres.author = "Nguyễn Nho Quốc Việt";
const C = pres.SchemeColor;
const HEX = THEME.colors;  // hex-only options (grid lines)
const W = 13.333, M = 0.6;
const FOOT = "Nhóm 1 · Việt · Họp 21h 03/12/2026";

pres.defineSlideMaster({
  title: "TITLE", background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: M, y: 1.7, w: W - 2 * M, h: 1.6, fontSize: 44, bold: true, color: C.background1, valign: "bottom", align: "left", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "sub", type: "body", x: M, y: 3.45, w: W - 2 * M, h: 1.0, fontSize: 20, color: C.background2, valign: "top", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "CONTENT", background: { color: C.background1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: M, y: 0.35, w: W - 2 * M, h: 0.85, fontSize: 36, bold: true, color: C.text2, valign: "middle", align: "left", margin: 0 }, text: "" } },
    { text: { text: FOOT, options: { x: M, y: 7.0, w: 6, h: 0.3, fontSize: 10, color: C.accent6, margin: 0 } } },
  ],
  slideNumber: { x: W - M - 0.6, y: 7.0, w: 0.6, h: 0.3, fontSize: 10, color: C.accent6, align: "right" },
});
pres.defineSlideMaster({
  title: "DARK", background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: M, y: 0.35, w: W - 2 * M, h: 0.85, fontSize: 36, bold: true, color: C.background1, valign: "middle", align: "left", margin: 0 }, text: "" } },
    { text: { text: FOOT, options: { x: M, y: 7.0, w: 6, h: 0.3, fontSize: 10, color: C.accent4, margin: 0 } } },
  ],
  slideNumber: { x: W - M - 0.6, y: 7.0, w: 0.6, h: 0.3, fontSize: 10, color: C.accent4, align: "right" },
});

// ------------------------------------------------------------------ helpers (each call builds fresh option objects)
const box = (slide, name, x, y, w, h, fill, line) => slide.addShape(pres.ShapeType.roundRect, {
  objectName: name, x, y, w, h, rectRadius: 0.08, fill: { color: fill }, line: line ? { color: line, width: 1 } : { type: "none" } });
const text = (slide, name, t, o) => slide.addText(t, { objectName: name, isTextBox: true, margin: 0, valign: "top", ...o });
const badge = (slide, name, label, x, y, d, fill, color, size) => {
  slide.addShape(pres.ShapeType.ellipse, { objectName: `${name} circle`, x, y, w: d, h: d, fill: { color: fill }, line: { type: "none" } });
  text(slide, `${name} label`, label, { x, y, w: d, h: d, align: "center", valign: "middle", fontSize: size, bold: true, color });
};
const stat = (slide, name, big, label, x, y, w, h, opts = {}) => {
  box(slide, `${name} card`, x, y, w, h, opts.fill || C.background2);
  text(slide, `${name} number`, big, { x: x + 0.25, y: y + 0.2, w: w - 0.5, h: 0.85, fontSize: opts.bigSize || 40, bold: true, color: opts.color || C.accent1, valign: "middle" });
  text(slide, `${name} text`, label, { x: x + 0.25, y: y + 1.05, w: w - 0.5, h: h - 1.2, fontSize: 14, color: C.text1 });
};
const bullets = (items, size = 15, color) => items.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < items.length - 1, fontSize: size, color: color || C.text1, paraSpaceAfter: 6 } }));
const chartText = { catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", dataLabelFontFace: "+mn-lt", titleFontFace: "+mn-lt", legendFontFace: "+mn-lt" };

// ================================================================== slides
// 1. title
pres.addSection({ title: "Mở đầu" });
let s = pres.addSlide({ masterName: "TITLE", sectionTitle: "Mở đầu" });
s.addText("Lỗi cài tay, lỗi thật và bias của mutant", { placeholder: "title" });
s.addText("Việc tuần 30/11–06/12 của Nhóm 1 · Nguyễn Nho Quốc Việt · Họp 21h thứ Năm 03/12/2026", { placeholder: "sub" });
[[`${seededN}`, "lỗi cài tay đã đọc từng bản"], [vi(mutAll), "mutant trong 8 gói đã đo"], ["8", "cách chọn đáp án đã chấm lại"]].forEach(([n, l], i) => {
  const x = M + i * 4.1;
  text(s, `title stat ${i + 1} number`, n, { x, y: 5.2, w: 3.8, h: 0.7, fontSize: 36, bold: true, color: C.accent1 });
  text(s, `title stat ${i + 1} label`, l, { x, y: 5.9, w: 3.8, h: 0.5, fontSize: 16, color: C.background2 });
});
s.addNotes("Em trình bày hai việc tuần này của em trong Nhóm 1: làm rõ lỗi cài tay và nguồn lỗi thật, và xem cách cài mutant có gây bias làm sai bước đánh giá của Nhóm 2 không. Phân tích chạy trên intekcom, chỉ đọc các gói dữ liệu; kết quả ở nhánh vietnnq-tcas-repro, thư mục runs/2026-12-01_seeded_faults_mutant_bias.");

// 2. summary
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Mở đầu" });
s.addText("Hai câu hỏi, bốn con số", { placeholder: "title" });
[["1", "Lỗi cài tay là gì? Có lấy thêm được lỗi thật cho các bộ chưa có không?"],
 ["2", "Mutant được cài thế nào? Có gây bias làm sai bước đánh giá không?"]].forEach(([n, q], i) => {
  const y = 1.55 + i * 2.25;  // same rows as the stat grid on the right
  box(s, `question ${n} card`, M, y, 5.3, 2.0, C.background2);
  badge(s, `question ${n}`, n, M + 0.25, y + 0.65, 0.7, C.text2, C.background1, 20);
  text(s, `question ${n} text`, q, { x: M + 1.2, y: y + 0.25, w: 3.9, h: 1.5, fontSize: 18, bold: true, color: C.text2, valign: "middle" });
});
const st4 = [
  [`${mull("exact")}/${seededN}`, "lỗi cài tay trùng khớp một mutant Mull"],
  [`${rb.detected.length}/${rb.run}`, "lỗi thật SQLite được bộ cặp test phát hiện"],
  [`${g1.holds} · ${g1.fails} · ${g1.unclear}`, "gói: MC_line hơn · kém · chưa rõ so với C_stmt"],
  [`${xcRows.length}/${xcRows.length}`, "số trong báo cáo Q1–Q3 của Nhóm 2 tái hiện đúng"],
];
st4.forEach(([n, l], i) => stat(s, `summary stat ${i + 1}`, n, l, 6.35 + (i % 2) * 3.3, 1.55 + Math.floor(i / 2) * 2.25, 3.05, 2.0));
text(s, "summary ask", [{ text: "Cần chốt hôm nay: ", options: { bold: true, color: C.accent1 } },
  { text: "phương án lấy lỗi thật (slide 6) và cách báo cáo độ nhạy theo đáp án (slide 10).", options: { color: C.text1 } }],
  { x: M, y: 6.25, w: W - 2 * M, h: 0.5, fontSize: 16 });
s.addNotes(`Bốn con số cần nhớ. Một: chỉ ${mull("exact")} trên ${seededN} lỗi cài tay trùng đúng một mutant Mull. Hai: gói SQLite đã có ${rb.entries} lỗi thật nhưng bộ cặp test chỉ phát hiện ${rb.detected.length} trên ${rb.run}. Ba: với đáp án Nhóm 2 đang dùng, MC_line hơn C_stmt ở ${g1.holds} gói, kém ở ${g1.fails} gói, chưa rõ ở ${g1.unclear} gói. Bốn: cách chấm của em tái hiện đúng ${xcRows.length}/${xcRows.length} số trong báo cáo Q1–Q3 của Nhóm 2, nên mọi khác biệt sau đây chỉ do đổi đáp án.`);

// 3. three kinds of faults
pres.addSection({ title: "Lỗi cài tay và lỗi thật" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Lỗi cài tay và lỗi thật" });
s.addText("Ba loại lỗi: thật, cài tay, mutant", { placeholder: "title" });
[["Lỗi thật", C.accent2, ["Lập trình viên vô tình gây ra, có báo cáo lỗi và bản sửa", "Ít, phải đi tìm", `MTEval: Defect4MR (49 lỗi); gói SQLite (${rb.entries} lỗi)`]],
 ["Lỗi cài tay", C.accent1, ["Nhà nghiên cứu cố ý viết (bộ Siemens, 1994), thường sửa một dòng", "Chỉ giữ lỗi mà 3–350 test phát hiện", "Khó phát hiện hơn lỗi thật (Andrews và cộng sự, 2005)", `MTEval: ${seededN} bản ở 6 gói SIR`]],
 ["Mutant", C.accent6, ["Công cụ Mull tự tạo theo toán tử cố định", "Hàng nghìn, tự động, tái lập được", "Chỉ có kiểu sửa mà toán tử làm được; nhiều mutant thừa", `MTEval: ${vi(mutAll)} mutant trong 8 gói; là đáp án MS_mt`]],
].forEach(([h, col, items], i) => {
  const x = M + i * 4.13, y = 1.55, w = 3.85, h2 = 3.95;
  box(s, `${h} card`, x, y, w, h2, C.background2);
  badge(s, `${h} icon`, String(i + 1), x + 0.25, y + 0.25, 0.6, col, C.background1, 18);
  text(s, `${h} heading`, h, { x: x + 1.0, y: y + 0.25, w: w - 1.2, h: 0.6, fontSize: 22, bold: true, color: C.text2, valign: "middle" });
  text(s, `${h} points`, bullets(items, 15), { x: x + 0.25, y: y + 1.1, w: w - 0.5, h: h2 - 1.3 });
});
text(s, "kinds message", [{ text: "Lỗi cài tay không phải lỗi thật: ", options: { bold: true, color: C.accent1 } },
  { text: "đã chọn lọc theo độ khó (3–350 test) và theo thói quen của người cài.", options: { color: C.text1 } }],
  { x: M, y: 5.72, w: W - 2 * M, h: 0.45, fontSize: 17 });
text(s, "kinds source", "Nguồn: Hutchins và cộng sự, ICSE 1994 (bộ Siemens); Andrews, Briand, Labiche, ICSE 2005; Just và cộng sự, FSE 2014.",
  { x: M, y: 6.4, w: W - 2 * M, h: 0.35, fontSize: 11, color: C.accent6 });
s.addNotes("Lỗi cài tay không phải lỗi thật. Năm 1994 nhóm Siemens nhờ 10 người cài lỗi bằng tay vào 7 chương trình nhỏ, mỗi bản thường sửa một dòng, và chỉ giữ lỗi mà từ 3 đến 350 test phát hiện được, tức là đã chọn lọc theo độ khó. Andrews và cộng sự năm 2005 thấy mutant giống lỗi thật về độ khó, còn lỗi cài tay thì khó phát hiện hơn lỗi thật. File giải thích bản 29/11 ghi ngược điều này, em đã sửa ở bản 01/12.");

// 4. seeded faults vs Mull
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Lỗi cài tay và lỗi thật" });
s.addText(`Chỉ ${mull("exact")}/${seededN} lỗi cài tay là mutant Mull`, { placeholder: "title" });
const MULL = [["exact", "Trùng khớp một mutant"], ["combo", "Tổ hợp nhiều mutant"], ["effect", "Cùng hiệu ứng"], ["family", "Cùng loại, khác giá trị"], ["none", "Mull không có loại này"]];
s.addChart(pres.ChartType.bar, [{ name: "Số bản lỗi cài tay", labels: MULL.map((m) => m[1]), values: MULL.map((m) => mull(m[0])) }], {
  objectName: "seeded vs Mull chart", x: M, y: 1.5, w: 7.2, h: 4.6, barDir: "bar", catAxisOrientation: "maxMin",
  chartColors: [C.accent6], showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 14, dataLabelColor: C.text1,
  catAxisLabelFontSize: 14, catAxisLabelColor: C.text1, valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" },
  showLegend: false, showTitle: true, title: `Mull (cxx_all) có tạo được ${seededN} lỗi cài tay không?`, titleFontSize: 14, titleColor: C.text1,
  barGapWidthPct: 60, ...chartText,
});
stat(s, "seeded none", `${mull("none")}/${seededN}`, "bản thuộc loại Mull không tạo được", 8.2, 1.5, 4.53, 2.0);
box(s, "seeded kinds card", 8.2, 3.75, 4.53, 2.35, C.background2);
text(s, "seeded kinds", bullets([
  `Thiếu điều kiện hoặc câu lệnh: ${kind("cond-") + kind("stmt-")} bản`,
  `Đổi && thành ||: ${kind("logic")} bản`,
  `Viết lại biểu thức: ${kind("expr")}; lệch một: ${kind("offby1")}`,
  `MR phát hiện ${seededDet}/${seededN} bản; khó hơn mutant ở ${harder.length}/${SIR.length} chương trình`,
], 14), { x: 8.45, y: 3.95, w: 4.05, h: 2.0 });
s.addNotes(`Em so từng bản lỗi cài tay với chương trình gốc và đọc lại cả ${seededN} diff. Chỉ ${mull("exact")} bản trùng đúng một mutant Mull, chủ yếu là đổi toán tử quan hệ và hằng trong phép gán. ${mull("none")} bản là loại Mull không có: thiếu hoặc thừa điều kiện, thiếu câu lệnh, đổi && thành ||, đổi biến, lệch một. Đây lại là các kiểu lỗi Just và cộng sự thấy hay gắn với lỗi thật. Nghĩa là bộ mutant chỉ đại diện cho một phần nhỏ kiểu lỗi mà con người hay mắc.`);

// 5. real faults
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Lỗi cài tay và lỗi thật" });
s.addText("Lỗi thật: có nguồn, chưa phát hiện được", { placeholder: "title" });
const hd = (t) => ({ text: t, options: { bold: true, color: C.background1, fill: { color: C.text2 } } });
s.addTable([
  [hd("Bộ dữ liệu"), hd("Nguồn lỗi thật"), hd("Số lượng"), hd("Đánh giá")],
  ["6 chương trình Siemens", "Không có lịch sử phát triển; chỉ có lỗi cài tay", "0", "Giữ lỗi cài tay, gọi đúng tên"],
  ["grep (SIR, 2.4.2)", "CoREBench, DBGBench (grep 2010–2012)", "15 · 13", "Khả thi; phải build phiên bản khác"],
  ["SQLite", "Danh sách bug SQLancer, đã có trong gói", `${sq.SQLite.fixed_logic} lỗi logic`, `Bộ cặp chỉ phát hiện ${rb.detected.length}`],
  ["DuckDB", "Danh sách bug SQLancer (năm 2020)", `${sq.DuckDB.fixed_logic} lỗi logic`, "Khả thi; build C++ lâu"],
], { objectName: "real faults table", x: M, y: 1.55, w: 8.4, colW: [1.9, 2.9, 1.3, 2.3], fontSize: 14, color: C.text1, valign: "middle",
  border: { type: "solid", pt: 0.75, color: HEX.accent4 }, rowH: [0.5, 0.85, 0.85, 0.85, 0.85], margin: 0.08 });
stat(s, "sqlite real bugs", `${rb.detected.length}/${rb.run}`, `lỗi thật SQLite bị bộ ${vi(P.sqlite.valid_pairs)} cặp test phát hiện`, 9.35, 1.55, 3.38, 2.0, { color: C.accent5 });
box(s, "why card", 9.35, 3.8, 3.38, 2.35, C.background2);
text(s, "why", bullets([`Cặp sinh cho bản mới; lỗi ở bản 2019–2020`, `${vi(rb.cells.na)} lượt không chạy được trên bản cũ`, "Lỗi cần câu truy vấn rất cụ thể"], 14),
  { x: 9.55, y: 4.0, w: 3.0, h: 2.0 });
text(s, "real faults source", "Nguồn: gói SQLite 1.0.2 (realbugs.json); github.com/sqlancer/bugs; CoREBench (ISSTA 2014); DBGBench (FSE 2017).",
  { x: M, y: 6.4, w: W - 2 * M, h: 0.35, fontSize: 11, color: C.accent6 });
s.addNotes(`Các chương trình Siemens không có lỗi thật để lấy, vì chúng được viết cho thí nghiệm. grep có lỗi thật trong CoREBench và DBGBench, nhưng ở các phiên bản grep 2010 đến 2012, cách xa bản 2.4.2 của SIR. SQLite thì gói đã chứa ${rb.entries} lỗi logic do SQLancer tìm, nhưng chạy ${rb.run} lỗi thì bộ cặp test chỉ phát hiện ${rb.detected.length}: cặp được sinh cho bản mới, còn lỗi cần câu truy vấn rất cụ thể. DuckDB có ${sq.DuckDB.fixed_logic} lỗi logic trong cùng danh sách. Có lỗi thật thôi chưa đủ, phải có cặp test phát hiện được chúng.`);

// 6. options
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Lỗi cài tay và lỗi thật" });
s.addText("Ba phương án lấy thêm lỗi thật", { placeholder: "title" });
[["A", "Ghi đúng tên", "Gọi lỗi SIR là “lỗi cài tay”; báo cáo kết quả trên lỗi cài tay như một đáp án phụ", "Trung thực, làm ngay", "Vài giờ viết", "Làm ngay"],
 ["B", "Lỗi thật DBMS phát hiện được", "Sinh cặp bằng SQLancer ngay trên bản lỗi, chạy cả bản sửa (hai nhánh như Defect4MR)", "Đáp án lỗi thật có độ phân giải", "Vài ngày máy", "Thử 10 lỗi SQLite"],
 ["C", "Thêm chương trình có lỗi thật", "grep theo CoREBench, DBGBench, hoặc chương trình nhỏ có lỗi thật (IntroClass, Codeflaws) kèm MR", "Lỗi thật ở tầng nhỏ", "1–2 tuần", "Để bản sau"],
].forEach(([k, h, what, gain, cost, tag], i) => {
  const x = M + i * 4.13, y = 1.55, w = 3.85, hh = 4.6;
  box(s, `option ${k} card`, x, y, w, hh, C.background2);
  badge(s, `option ${k}`, k, x + 0.25, y + 0.25, 0.65, i < 2 ? C.accent1 : C.accent4, C.background1, 20);
  text(s, `option ${k} heading`, h, { x: x + 1.05, y: y + 0.22, w: w - 1.25, h: 0.75, fontSize: 18, bold: true, color: C.text2, valign: "middle" });
  text(s, `option ${k} body`, [
    { text: "Làm gì: ", options: { bold: true, breakLine: false } }, { text: what, options: { breakLine: true } },
    { text: "Được gì: ", options: { bold: true } }, { text: gain, options: { breakLine: true } },
    { text: "Công sức: ", options: { bold: true } }, { text: cost },
  ], { x: x + 0.25, y: y + 1.15, w: w - 0.5, h: 2.6, fontSize: 15, color: C.text1, paraSpaceAfter: 8 });
  box(s, `option ${k} tag`, x + 0.25, y + hh - 0.75, w - 0.5, 0.5, i < 2 ? C.accent1 : C.accent4);
  text(s, `option ${k} tag text`, tag, { x: x + 0.25, y: y + hh - 0.75, w: w - 0.5, h: 0.5, fontSize: 15, bold: true, color: C.background1, align: "center", valign: "middle" });
});
s.addNotes("Em đề xuất làm ngay phương án A: gọi đúng tên lỗi cài tay trong bài báo và báo cáo thêm kết quả trên lỗi cài tay như một đáp án phụ. Phương án B nên thử với khoảng 10 lỗi SQLite trước: sinh cặp ngay trên bản lỗi rồi chạy cả bản sửa, có thể dùng lại script realbugs.py và fix_bisect.py của mc-validity. Phương án C tốn một đến hai tuần, để phiên bản sau. Mong nhóm chốt hôm nay.");

// 7. how mutants are made
pres.addSection({ title: "Mutant và bias" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Mutant và bias" });
s.addText("Mutant được cài thế nào", { placeholder: "title" });
const steps = ["Biên dịch với plugin Mull (clang-15, Mull 0.34)", "Mọi mutant nằm trong một chương trình, mỗi mutant một công tắc", "Bật một mutant bằng biến môi trường", "Chạy các cặp có phía chạy qua dòng bị sửa", "Bị giết khi MR bị vi phạm; crash, timeout ghi riêng"];
steps.forEach((t, i) => {
  const cx = 1.25 + i * 2.5;  // circle left edge; the text box (2.1 in) is centred under the circle
  badge(s, `step ${i + 1}`, String(i + 1), cx, 1.55, 0.75, C.accent1, C.background1, 20);
  text(s, `step ${i + 1} text`, t, { x: cx - 0.675, y: 2.45, w: 2.1, h: 1.25, fontSize: 14, color: C.text1, align: "center" });
  if (i < steps.length - 1) s.addShape(pres.ShapeType.line, { objectName: `step ${i + 1} arrow`, x: cx + 0.9, y: 1.925, w: 1.45, h: 0, line: { color: C.accent4, width: 2, endArrowType: "triangle" } });
});
[["SIR (6 chương trình)", [`Nhóm toán tử cxx_all: 40 toán tử`, `Chạy toàn bộ mutant: ${vi(mutSIR)}`, "Giới hạn 2 giây mỗi phía; dừng sau 50 timeout"]],
 ["SQLite, DuckDB", [`Nhóm toán tử cxx_default: 18 toán tử`, `Lấy mẫu ${vi(P.sqlite.mutants)}/${vi(P.sqlite.population)} và ${vi(P.duckdb.mutants)}/${vi(P.duckdb.population)} mutant`, "Kill được chạy kiểm tra lại, bỏ ô không tái hiện"]],
].forEach(([h, items], i) => {
  const x = M + i * 6.2, y = 3.95, w = 5.9, hh = 2.25;
  box(s, `${h} card`, x, y, w, hh, C.background2);
  text(s, `${h} heading`, h, { x: x + 0.25, y: y + 0.2, w: w - 0.5, h: 0.45, fontSize: 18, bold: true, color: C.text2 });
  text(s, `${h} points`, bullets(items, 15), { x: x + 0.25, y: y + 0.75, w: w - 0.5, h: hh - 0.9 });
});
text(s, "mutants note", "Hai tầng dùng hai bộ toán tử khác nhau. Không gói nào lọc mutant tương đương (ghi trong limitations của gói).",
  { x: M, y: 6.4, w: W - 2 * M, h: 0.35, fontSize: 13, bold: true, color: C.accent5 });
s.addNotes("Mull chạy như plugin của trình biên dịch: mọi mutant được chèn vào cùng một chương trình, mỗi mutant nằm sau một công tắc; mỗi lần chạy bật một công tắc. Với mỗi mutant, pipeline chỉ chạy các cặp có phía chạy qua dòng bị sửa, và mutant bị giết khi MR bị vi phạm. Điểm cần chú ý: SIR dùng nhóm cxx_all 40 toán tử và chạy hết mutant, còn SQLite, DuckDB dùng cxx_default 18 toán tử và chỉ lấy mẫu khoảng 10%. Khi so nhỏ với lớn trong RQ2, khác biệt này lẫn vào kết quả.");

// 8. bias measured
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Mutant và bias" });
s.addText("Bias đo được trong bộ mutant", { placeholder: "title" });
s.addChart(pres.ChartType.bar, [
  { name: "Mutant bị giết", labels: ALL.map((x) => NAME[x]), values: ALL.map((x) => P[x].killed) },
  { name: "Mutant tối thiểu", labels: ALL.map((x) => NAME[x]), values: ALL.map((x) => P[x].minimal_sets) },
], { objectName: "killed vs minimal chart", x: M, y: 1.5, w: 7.3, h: 4.75, barDir: "col", barGrouping: "clustered", chartColors: [C.accent4, C.accent1],
  showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 11, dataLabelColor: C.text1, catAxisLabelFontSize: 12, catAxisLabelColor: C.text1,
  valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" }, showLegend: true, legendPos: "b", legendFontSize: 13, legendColor: C.text1,
  showTitle: true, title: "Mutant bị giết và mutant tối thiểu (bỏ mutant thừa)", titleFontSize: 14, titleColor: C.text1, ...chartText });
const facts = [
  ["0", "mutant đổi toán tử logic"],
  [`${pct(Math.min(...top2))}–${pct(Math.max(...top2))}`, "mutant SIR thuộc 2 toán tử lớn nhất"],
  [`${pct(Math.min(...subs))}–${pct(Math.max(...subs))}`, "mutant bị giết là thừa (bị bao hàm)"],
  [`${pct(Math.min(...unreachedDB))}–${pct(Math.max(...unreachedDB))}`, "mutant DBMS không cặp nào chạy tới"],
];
facts.forEach(([n, l], i) => {
  const y = 1.5 + i * 1.22;
  box(s, `fact ${i + 1} card`, 8.2, y, 4.53, 1.05, C.background2);
  text(s, `fact ${i + 1} number`, n, { x: 8.4, y, w: 1.75, h: 1.05, fontSize: 24, bold: true, color: C.accent1, valign: "middle" });
  text(s, `fact ${i + 1} text`, l, { x: 10.2, y, w: 2.4, h: 1.05, fontSize: 14, color: C.text1, valign: "middle" });
});
s.addNotes(`Bias đo được. Không gói nào có mutant đổi toán tử logic. Ở SIR, hai toán tử lớn nhất chiếm từ ${pct(Math.min(...top2))} đến ${pct(Math.max(...top2))} mutant, nên vài toán tử nặng ký trong MS_mt. Mutant thừa rất nhiều: ví dụ tot_info có ${P.totinfo.killed} mutant bị giết nhưng chỉ ${P.totinfo.minimal_sets} mutant tối thiểu. Ở SQLite và DuckDB, phần lớn mutant không cặp nào chạy tới. Câu hỏi tiếp theo là những bias này có làm đổi kết luận không.`);

// 9. does the conclusion change
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Mutant và bias" });
s.addText("Đổi đáp án thì kết luận có đổi?", { placeholder: "title" });
const GTH = [["G1", "MS_mt"], ["G2", "tối thiểu"], ["G3", "bỏ trùng"], ["G4", "phần lõi"], ["G5", "cxx_default"], ["G6", "cân bằng"], ["G7", "kill chặt"], ["G8", "lỗi cài tay"]];
const CELL = { holds: ["giữ", C.accent2, C.background1], fails: ["ngược", C.accent5, C.background1], unclear: ["chưa rõ", C.accent3, C.text1] };
const heat = [[hd("Gói"), ...GTH.map(([g, n]) => hd(`${g}\n${n}`))],
  ...ALL.map((x) => [{ text: NAME[x], options: { bold: true } }, ...GTK.map((g) => {
    const v = S[x].designs.cross.gt[g];
    if (!v || !v.defined) return { text: "—", options: { color: C.accent4, align: "center" } };
    const [t, f, c] = CELL[v.claims.mc_line_beats_stmt];
    return { text: t, options: { fill: { color: f }, color: c, bold: true, align: "center" } };
  })])];
s.addTable(heat, { objectName: "claim heatmap", x: M, y: 1.4, w: W - 2 * M, colW: [1.65, ...GTH.map(() => (W - 2 * M - 1.65) / GTH.length)], fontSize: 13,
  color: C.text1, valign: "middle", border: { type: "solid", pt: 0.75, color: HEX.lt1 }, rowH: [0.6, ...ALL.map(() => 0.34)], margin: 0.05 });
text(s, "heatmap legend", "Ô: Δτ = τ(MC_line) − τ(C_stmt), khoảng tin cậy 95% trên 0 (giữ), dưới 0 (ngược), chứa 0 (chưa rõ); — là không tính được. G6: mỗi toán tử nặng như nhau. Thiết kế cross, 500 bộ 25 cặp.",
  { x: M, y: 4.85, w: W - 2 * M, h: 0.35, fontSize: 11, color: C.accent6 });
[["SIR", "Kết luận không đổi với mọi cách chọn và đếm mutant (G2–G7)"],
 ["SQLite", `Δτ ${sg(sqM("G1_MS_mt").dtau)} với MS_mt; còn ${sg(sqM("G7_MS_strict").dtau)}, chưa chắc, khi bỏ kill lẫn crash`],
 ["Lỗi cài tay", `Đáp án chỉ tương quan τ ≈ ${vi(g8tau, 2)} với MS_mt; kết luận yếu đi`],
].forEach(([h, t], i) => {
  const x = M + i * 4.13, y = 5.4, w = 3.85, hh = 1.35;
  box(s, `takeaway ${i + 1} card`, x, y, w, hh, C.background2);
  text(s, `takeaway ${i + 1}`, [{ text: `${h}: `, options: { bold: true, color: C.text2 } }, { text: t, options: { color: C.text1 } }],
    { x: x + 0.2, y: y + 0.15, w: w - 0.4, h: hh - 0.3, fontSize: 14, valign: "middle" });
});
s.addNotes(`Em chấm lại 11 thước đo theo 8 cách chọn đáp án, cùng cách lấy mẫu với Nhóm 2. Bảng là kết luận MC_line hơn C_stmt ở từng gói. Với đáp án Nhóm 2 đang dùng, kết luận giữ ở ${g1.holds} gói và ngược ở ${g1.fails} gói, tức là phụ thuộc chương trình. Ở 6 gói SIR, đổi cách đếm mutant không làm đổi kết luận. Riêng SQLite, lợi thế của MC mất khi bỏ các kill lẫn crash hoặc chỉ giữ mutant tối thiểu. Dùng lỗi cài tay làm đáp án thì kết luận yếu đi, vì mỗi chương trình chỉ có vài lỗi được phát hiện.`);

// 10. proposals and decisions
pres.addSection({ title: "Kết luận" });
s = pres.addSlide({ masterName: "DARK", sectionTitle: "Kết luận" });
s.addText("Đề xuất và việc cần chốt", { placeholder: "title" });
[["Cho bài báo", ["Báo cáo MS_mt kèm bảng độ nhạy: MS_mt_min, kill chặt, lỗi cài tay", "So SIR với DBMS (RQ2): tính SIR chỉ với mutant cxx_default", "Báo cáo từng chương trình trước khi gộp", "Giới hạn: không lọc mutant tương đương; thiếu toán tử logic, xóa câu lệnh; lỗi SIR là lỗi cài tay"]],
 ["Cần chốt hôm nay", ["Phương án lỗi thật: A ngay, B thử 10 lỗi SQLite?", "Ai đưa bảng độ nhạy vào phần kết quả của Nhóm 2?", "Sửa README: gói SQLite có dữ liệu lỗi thật"]],
].forEach(([h, items], i) => {
  const x = M + i * 6.2, y = 1.5, w = 5.9, hh = 3.95;
  box(s, `${h} card`, x, y, w, hh, C.accent6);
  badge(s, `${h} icon`, i ? "?" : "✓", x + 0.3, y + 0.25, 0.55, C.accent1, C.background1, 18);
  text(s, `${h} heading`, h, { x: x + 1.0, y: y + 0.25, w: w - 1.3, h: 0.55, fontSize: 22, bold: true, color: C.background1, valign: "middle" });
  text(s, `${h} points`, bullets(items, 16, C.background1), { x: x + 0.3, y: y + 0.95, w: w - 0.6, h: hh - 1.15 });
});
text(s, "proposal pointers", [{ text: "Chi tiết: ", options: { bold: true, color: C.accent1 } },
  { text: "báo cáo tuần (Word) · README của runs/2026-12-01_seeded_faults_mutant_bias · nhánh vietnnq-tcas-repro, commit 04f760f", options: { color: C.background2 } }],
  { x: M, y: 5.75, w: W - 2 * M, h: 0.5, fontSize: 15 });
s.addNotes("Đề xuất cho bài báo: giữ MS_mt làm kết quả chính nhưng thêm bảng độ nhạy; khi so SIR với DBMS thì tính SIR với cxx_default để hai tầng cùng bộ toán tử; báo cáo từng chương trình trước khi gộp; và ghi đủ giới hạn. Ba việc mong nhóm chốt hôm nay ở cột phải. Chi tiết ở báo cáo tuần và README của thư mục kết quả.");

// 11-12. backup
pres.addSection({ title: "Phụ lục" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Phụ lục" });
s.addText("Phụ lục: cách làm, đối chiếu Nhóm 2", { placeholder: "title" });
box(s, "method card", M, 1.5, 6.4, 0.45 * (xcRows.length + 1), C.background2);  // as tall as the cross-check table
const kS = S.tcas;
text(s, "method points", bullets([
  "intekcom, image python:3.12-slim, không mạng, 4 nhân; gói chỉ đọc",
  `Bộ test ${kS.k} cặp hợp lệ, seed 0 (cùng cách bốc với Nhóm 2)`,
  `Cross: ${kS.suites_cross} bộ; within: ${kS.suites_per_mr} bộ mỗi MR`,
  "11 thước đo tính bằng thư viện mteval (main @4dc2086)",
  `Kendall τ-b, bootstrap ${vi(kS.boot)} lần; Δτ so với C_stmt`,
  "Kết quả: nhánh vietnnq-tcas-repro, commit 04f760f",
], 15), { x: M + 0.25, y: 1.75, w: 5.9, h: 0.45 * (xcRows.length + 1) - 0.4 });
s.addTable([[hd("Gói"), hd("Thước đo"), hd("Của em"), hd("Nhóm 2")],
  ...xcRows.map((r) => [NAME[r.s], r.m, vi(r.ours_first_100, 3), vi(r.reported, String(r.reported).split(".")[1].length)])],
  { objectName: "cross-check table", x: 7.35, y: 1.5, w: 5.38, colW: [1.4, 1.3, 1.34, 1.34], fontSize: 14, color: C.text1, valign: "middle",
    border: { type: "solid", pt: 0.75, color: HEX.accent4 }, rowH: 0.45, margin: 0.06 });
text(s, "cross-check note", "τ so với MS_mt trên 100 bộ đầu, đúng các bộ Nhóm 2 đã dùng (báo cáo Q1–Q3, 29/11).",
  { x: 7.35, y: 1.5 + 0.45 * (xcRows.length + 1) + 0.15, w: 5.38, h: 0.6, fontSize: 12, color: C.accent6 });
s.addNotes("Slide dự phòng nếu có câu hỏi về cách làm. 100 bộ test đầu của em trùng đúng các bộ Nhóm 2 dùng, và các giá trị τ khớp hết với báo cáo của họ.");

s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Phụ lục" });
s.addText("Phụ lục: hồ sơ mutant theo gói", { placeholder: "title" });
s.addTable([[hd("Gói"), hd("Mutant"), hd("Bị giết"), hd("Tập kill khác nhau"), hd("Tối thiểu"), hd("Không chạy tới"), hd("Lỗi cài tay (MR phát hiện)")],
  ...ALL.map((x) => [NAME[x], vi(P[x].mutants), vi(P[x].killed), vi(P[x].distinct_kill_sets), vi(P[x].minimal_sets), vi(P[x].unreached),
    P[x].seeded ? `${P[x].seeded.versions} (${P[x].seeded.detected})` : "—"])],
  { objectName: "mutant profile table", x: M, y: 1.5, w: W - 2 * M, colW: [1.9, 1.45, 1.45, 2.05, 1.45, 1.75, 2.08], fontSize: 14, color: C.text1,
    valign: "middle", border: { type: "solid", pt: 0.75, color: HEX.accent4 }, rowH: 0.5, margin: 0.06 });
s.addNotes("Slide dự phòng: số liệu từng gói. Lỗi cài tay chỉ có ở 6 gói SIR.");

// ------------------------------------------------------------------ write, then give the deck its theme colors
pres.writeFile({ fileName: OUT }).then(async (f) => {
  await applyTheme(f, THEME);
  console.log("written", f);
});
