// Feedback (Vietnamese) on Section III "Bộ dữ liệu MTEval" of the group's paper (main.pdf of 06/12/2026, written by
// Nhóm 1), with the revision in Muc_III_sua_LaTeX_06-12-2026/ and MTEval_main_sua_Muc_III_06-12-2026.pdf.
//   node docs/build_gop_y_muc3.js [output.docx]
// Every number is read from a result file or from the repo (git show), never typed in. Every quote of the current text
// is checked against main.pdf and every quote of the revision against the revised PDF (pdftotext, spaces ignored).
const fs = require("fs");
const path = require("path");
const { execSync, execFileSync } = require("child_process");
const { writeDoc } = require("C:/IT5440/Project/docs/word/layout.js");
const D = require("./data_mteval.js");
const { need, vi, pct, NAME, SIR, REPO } = D;

const ROOT = "C:/IT5440/NewProject";
const OUT = process.argv[2] || path.join(ROOT, "Gop_y_Muc_III_MTEval_06-12-2026.docx");
const PDF = path.join(ROOT, "main.pdf");
const REVPDF = path.join(ROOT, "MTEval_main_sua_Muc_III_06-12-2026.pdf");
const REVDIR = path.join(ROOT, "Muc_III_sua_LaTeX_06-12-2026");
const REL = "origin/fix/audit-22-11", RELD = "code/factory/release_v1";

// ------------------------------------------------------------------ helpers
const sh = (cmd) => execSync(cmd, { encoding: "utf8", maxBuffer: 1 << 27 });
const git = (ref, p) => sh(`git -C "${REPO}" show ${ref}:${p}`);
const sq = (s) => s.replace(/[\s\u00ad]+/g, "").replace(/[“”]/g, '"');
const grab = (text, re, what) => { const m = text.match(re); need(m, `not found: ${what}`); return m; };
const num = (s) => Number(String(s).replace(/[.,]/g, ""));
const c = (s) => "`" + s + "`";                       // inline code in the layout markup
const q = (s) => `“${s.replace(/"([^"]*)"/g, "‘$1’")}”`;   // a quote inside a quote gets single quotes
const FILL = { red: "FDE2E1", orange: "FFF4E5", green: "E8F5E9", blue: "EAF1F8" };
const st = (text, color) => ({ text, fill: FILL[color] });

// ------------------------------------------------------------------ the text under review and the revision
const ORIGS = sq(sh(`pdftotext -enc UTF-8 "${PDF}" -`));
const REVS = sq(sh(`pdftotext -enc UTF-8 "${REVPDF}" -`));
// pdftotext ends every page with a form feed: per-page text, page counts, and the page a quote is on
const pagesOf = (pdf) => { const p = sh(`pdftotext -enc UTF-8 "${pdf}" -`).split("\f").map(sq); need(p.pop() === "", "form feed after the last page"); return p; };
const ORIGP = pagesOf(PDF), REVP = pagesOf(REVPDF);
const pageOf = (s) => { const i = ORIGP.findIndex((t) => t.includes(sq(s))); need(i >= 0, `no page in main.pdf for: ${s}`); return i + 1; };
// quotes are collected and checked all at once before writing; parts of one quote that the PDF text breaks apart (a
// float or the other column in between) are checked one by one and joined with "…"
const BAD = [];
const cur = (...parts) => { parts.forEach((s) => { if (!ORIGS.includes(sq(s))) BAD.push(`not in main.pdf: ${s}`); }); return q(parts.join(" … ")); };
const now = (...parts) => { parts.forEach((s) => { if (!REVS.includes(sq(s))) BAD.push(`not in the revised PDF: ${s}`); }); return q(parts.join(" … ")); };
// one sentence that the PDF text breaks apart (column or page break, nothing left out): check the parts, join with a space
const curJ = (...parts) => cur(...parts).replace(/ … /g, " ");
const nowJ = (...parts) => now(...parts).replace(/ … /g, " ");
const REVFILES = ["sections/03-benchmark.tex", "sections/03-benchmark/0-overview.tex", "sections/03-benchmark/1-subjects.tex",
  "sections/03-benchmark/3-mrs-and-pairs.tex", "sections/03-benchmark/5-mutants-and-kills.tex",
  "sections/03-benchmark/6-quality-and-format.tex", "tables/table2-subjects.tex", "figures/fig1-overview.tex",
  "figures/fig1-overview.pdf", "figures/fig1-overview-src.tex", "references_them.bib", "README.txt"];
REVFILES.forEach((f) => need(fs.existsSync(path.join(REVDIR, f)), `revision file missing: ${f}`));

// Table III of the group's PDF (page 4, layout mode)
const T3 = {};
const lay = sh(`pdftotext -enc UTF-8 -layout -f 4 -l 4 "${PDF}" -`);
const GENRE = "(?:DBMS|SMT solver|Xử lý văn bản|Lập lịch|Tính toán số|Logic điều khiển)";
for (const nm of ["SQLite", "DuckDB", "Z3", "CVC4", "grep", "replace", "print_tokens", "print_tokens2", "schedule", "schedule2", "tot_info", "tcas"]) {
  const m = grab(lay, new RegExp(`(?:^|\\s)${nm}\\s+${GENRE}\\s+([\\d.]+)\\s+(\\d)\\s+([\\d.]+)\\s+([\\d.]+)\\s+([\\d.]+)`, "m"), `Table III row ${nm}`);
  const [loc, mr, pairs, mut, killed] = m.slice(1).map(num);
  T3[nm] = { loc, mr, pairs, mut, killed };
}
const t3tot = grab(lay, /Tổng \(12 hệ thống\)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)/, "Table III total").slice(1).map(num);
const T3N = Object.keys(T3);
const colSum = (k) => T3N.reduce((a, s) => a + T3[s][k], 0);
need(colSum("pairs") === t3tot[0] && colSum("mut") === t3tot[1] && colSum("killed") === t3tot[2], "Table III: the totals are the column sums");

// ------------------------------------------------------------------ data: packages, release documents, code
const B = D.bias();                                   // runs/2026-12-01_seeded_faults_mutant_bias/results/summary.json
const P = B.profile, SEN = B.sensitivity, SD = B.seeded, RB = B.sqlite_meta.real_bugs;
const strict = (s) => SEN[s].info.strict_killed_by_pool;
const relReadme = git(REL, `${RELD}/README.md`);
const pack = git(REL, `${RELD}/release/pack_release.py`);
const toSchema = git(REL, `${RELD}/release/to_schema_v1.py`);
const cvc4 = JSON.parse(git(REL, `${RELD}/large/cvc4_lib/summary.json`));
const codeReadme = git("origin/main", "code/README.md");
const census = git("origin/main", "code/experiments/outputs/table1_benchmark_census.md");
const qgate = git("origin/main", "code/docs/QUALITY_GATE.md");
const subjectPy = git("origin/main", "code/mteval/core/subject.py");
const LEN = JSON.parse(fs.readFileSync(path.join(__dirname, "do_dai_muc_III_06-12-2026.json"), "utf8"));

const block = (name, next) => pack.slice(pack.indexOf(`"${name}": dict(`), pack.indexOf(`"${next}": dict(`));
const z3m = grab(block("z3", "cvc4"), /sample of ([\d,]+) of ([\d,]+) mutants \(seed (\d+)\); ([\d,]+) on covered lines/, "z3 sample").slice(1).map(num);
const cvm = grab(block("cvc4", "tvm"), /sample of ([\d,]+) of ([\d,]+) mutants \(seed (\d+)\); ([\d,]+) on covered lines/, "cvc4 sample").slice(1).map(num);
const grepm = grab(pack, /the ([\d,]+) of ([\d,]+) mutants that lie on lines the pairs cover/, "grep mutants").slice(1).map(num);
need(pack.includes("has only the 125 mutants of"), "pack_release: the CVC4 artifact has 125 mutants");
need(pack.includes("SAE kills are false alarms by design (Ba et al. report its mutation score as N/A)"), "pack_release: SAE");
need(pack.includes("use SAE pairs for coverage and MC only"), "pack_release: SAE pairs for coverage and MC only");
const VER = {
  sqlite: grab(pack, /SQLite, commit (\w+)/, "SQLite version")[1], duckdb: grab(pack, /DuckDB v([\d.]+)/, "DuckDB version")[1],
  z3: grab(pack, /Z3 commit (\w+)/, "Z3 version")[1], cvc4: grab(pack, /CVC4 commit (\w+)/, "CVC4 version")[1],
};
const [sirV, replV] = grab(relReadme, /SIR Siemens programs \(v([\d.]+), replace v([\d.]+)\)/, "SIR version").slice(1);
const [grepV, gnuV] = grab(relReadme, /SIR grep \(v(\d+), GNU grep ([\d.]+)\)/, "grep version").slice(1);
const [gccV, gcovrV, clangV, mullV] = grab(relReadme, /\(gcc ([\d.]+), gcovr ([\d.]+), clang-(\d+), Mull ([\d.]+)\)/, "tool versions").slice(1);
need(relReadme.includes("Since 29/11/2026") && /21,181 mutants; sample of 2,000/.test(relReadme), "release README: CVC4 since 29/11");
need(relReadme.includes("The packages do not contain program outputs per side"), "release README: no program outputs");
need(/schedule:\*\* MR1 and MR2 use ratio 0\.999 where Xie et al\. give 1\.00/.test(relReadme), "release README: schedule 0.999");
need(cvc4.population === cvm[1] && cvc4.sample === cvm[0] && cvc4.covered === cvm[3], "cvc4 summary agrees with pack_release");
need(toSchema.includes("half killed and half survived"), "to_schema_v1.py: the rerun sample is half killed, half survived");
need(/\("timeouts", crash\)/.test(subjectPy) && subjectPy.includes('telemetry["kill_matrix_strict"] = kill & ~crash'), "subject.py: strict drops crash and timeout cells");
need(/DuckDB\*\*.*35% of killed mutants depend on crash cells/.test(codeReadme), "code README: DuckDB 35%");
need(/tcas\*\*.*91% of pairs have identical arm coverage/.test(codeReadme), "code README: tcas 91%");
["| I1 |", "| G8 |", "| G10 |", "| G5 |", "| C5 |"].forEach((k) => need(qgate.includes(k), `QUALITY_GATE.md: ${k}`));
const cen = grab(census, /\*\*TOTAL\*\*.*?\*\*([\d,]+)\*\*\s*\|\s*\*\*([\d,]+)\*\*\s*\|\s*\*\*([\d,]+) \(\d+\)\*\*/, "census total").slice(1).map(num);
const cenLoc = (re, what) => num(grab(census, re, what)[1]);
const CEN = { sqlite: cenLoc(/SQLite Database Engine\*\* \| \w+ \| \w+ \| ([\d,]+)/, "census SQLite"),
  duckdb: cenLoc(/DuckDB Columnar DBMS\*\* \| \w+ \| [\w+]+ \| ([\d,]+)/, "census DuckDB"),
  tcas: cenLoc(/TCAS \(Siemens[^|]*\| \w+ \| \w+ \| ([\d,]+)/, "census tcas"),
  replace: cenLoc(/Replace \(Siemens[^|]*\| \w+ \| \w+ \| ([\d,]+)/, "census replace"),
  totinfo: cenLoc(/Totinfo \(Siemens[^|]*\| \w+ \| \w+ \| ([\d,]+)/, "census totinfo") };

// release rerun of 200 cells per package (stability_2711), the 12 packages of the paper (TVM left out)
const STAB = `${RELD}/release/stability_2711`;
const stabList = sh(`git -C "${REPO}" ls-tree --name-only ${REL} ${STAB}/`).trim().split("\n").filter((f) => f.endsWith(".json"));
const PKG = ["sqlite", "duckdb", "z3", "cvc4", "grep", "replace", "printtokens", "printtokens2", "schedule", "schedule2", "totinfo", "tcas"];
const PKGN = { sqlite: "SQLite", duckdb: "DuckDB", z3: "Z3", cvc4: "CVC4", grep: "grep", printtokens2: "print_tokens2", ...NAME };
const stab = {};
for (const p of PKG) {
  let files = stabList.filter((f) => new RegExp(`/${p}_large_\\d+\\.json$`).test(f));
  if (!files.length) files = stabList.filter((f) => f.endsWith(`/${p}.json`));
  need(files.length, `stability_2711: no file for ${p}`);
  stab[p] = { cells: 0, agree: 0 };
  for (const f of files) {
    for (const [k, v] of Object.entries(JSON.parse(git(REL, f)).rerun)) {
      const [a, b] = k.split("->"); stab[p].cells += v; if (a === b) stab[p].agree += v;
    }
  }
  need(stab[p].cells === 200, `stability_2711: ${p} has 200 cells`);
}
const stabCells = PKG.reduce((a, p) => a + stab[p].cells, 0), stabAgree = PKG.reduce((a, p) => a + stab[p].agree, 0);
const stabMiss = PKG.filter((p) => stab[p].agree < stab[p].cells);
need(cur("2.185/2.200") && stabCells - stabAgree === 2200 - 2185, "the 2.185/2.200 of the PDF has the same number of mismatches");

// full reruns of the six Siemens programs (Việt, 28/11): each cell 4 more times
const KSD = { tcas: "2026-11-28_kill_stability", totinfo: "2026-11-28_kill_stability", replace: "2026-11-28_kill_stability",
  schedule: "2026-11-28_schedule_schedule2_printtokens_repro", schedule2: "2026-11-28_schedule_schedule2_printtokens_repro",
  printtokens: "2026-11-28_schedule_schedule2_printtokens_repro" };
const KS = Object.fromEntries(SIR.map((s) => [s, D.J(KSD[s], "results", `stability_${s}.json`)]));
const ksR = KS.replace;
const dep = (v) => (Array.isArray(v) ? v.length : v);    // mutants whose killed status depends on unstable cells
const share = (x) => (x === 0 ? "0%" : x < 0.0001 ? "< 0,01%" : pct(x, 2));
const csShare = ksR.mutants.letters_in_unstable_cells.CS / ksR.mutants.unstable_cells;
need(SIR.every((s) => KS[s].orig_control.unstable_cells === 0), "the original programs are stable over 5 runs");
const maxShare = Math.max(...SIR.map((s) => KS[s].mutants.unstable_share));
need(maxShare === ksR.mutants.unstable_share, "replace has the largest share of unstable cells");

// numbers of Table III against the packages
const reached = (s) => P[s].mutants - P[s].unreached;
const reachSIR = SIR.map((s) => reached(s) / P[s].mutants);
const reachLarge = { sqlite: reached("sqlite") / P.sqlite.mutants, duckdb: reached("duckdb") / P.duckdb.mutants, z3: z3m[3] / z3m[0], cvc4: cvm[3] / cvm[0] };
const rlo = Math.min(...Object.values(reachLarge)), rhi = Math.max(...Object.values(reachLarge));
const slo = Math.min(...reachSIR), shi = Math.max(...reachSIR);
need(Math.round(100 * rlo) === 19 && Math.round(100 * rhi) === 34 && Math.round(100 * slo) === 92 && Math.round(100 * shi) === 100, "reach ranges 19–34% and 92–100%");
SIR.forEach((s) => need(T3[NAME[s]].pairs === P[s].valid_pairs && T3[NAME[s]].mut === P[s].mutants && T3[NAME[s]].killed === strict(s), `Table III row ${s} matches the package`));
need(T3.SQLite.pairs === P.sqlite.valid_pairs && T3.SQLite.mut === P.sqlite.mutants && T3.SQLite.killed === strict("sqlite"), "SQLite row");
need(T3.DuckDB.pairs === P.duckdb.valid_pairs && T3.DuckDB.mut === P.duckdb.mutants, "DuckDB row");
const dk = P.duckdb.killed, dkStrict = strict("duckdb"), dkOnly = P.duckdb.killed_only_through_crash_cells;
const sk = P.sqlite.killed, skStrict = strict("sqlite"), skOnly = P.sqlite.killed_only_through_crash_cells;
need(dk - dkOnly === dkStrict && sk - skOnly === skStrict, "strict = killed - killed only through crash/timeout cells");
need(T3.DuckDB.killed === dkStrict + 1, "the PDF's DuckDB count drops crash cells only");
need(T3.CVC4.pairs === cvc4.valid_pairs && T3.CVC4.mut === 125 && T3.CVC4.killed === 0, "CVC4 row of the PDF");
need(T3.grep.mut === grepm[0] && T3.Z3.mut === z3m[1], "grep and Z3 mutants of the PDF");
const newMut = t3tot[1] - T3.Z3.mut - T3.CVC4.mut + z3m[0] + cvm[0];
const newKilled = t3tot[2] - T3.CVC4.killed + cvc4.killed_valid - (T3.DuckDB.killed - dkStrict);
const seededDet = Object.values(SD.by_program).reduce((a, v) => a + v.detected, 0);
const cxxd = (s) => P[s].cxx_default;
const verOf = (list) => { const v = [...new Set(list.map((s) => P[s].package_version))]; need(v.every(Boolean), "package versions"); return v.join(", "); };

// Trang's III-E on its own branch (written for the 5 v1 packages): numbers read from the file, not typed in
const TRB = "origin/nhom1/5-mutants-and-kills", TRF = "paper/draft/arxiv-short/sections/03-benchmark/5-mutants-and-kills.tex";
const [trCommit, trDay] = execFileSync("git", ["-C", REPO, "log", "-1", "--format=%h %as", TRB, "--", TRF], { encoding: "utf8" }).trim().split(" ");
const trTex = git(TRB, TRF);
const TR = {
  commit: trCommit, date: trDay.split("-").reverse().join("/"),
  norepro: grab(trTex, /và ([\d.]+\/[\d.]+) ô không tái hiện được bị loại/, "Trang: SQLite kill cells not reproduced")[1],
  minimal: grab(trTex, /Chỉ (\d+)--(\d+)\\% mutant bị kill \(strict\) là mutant tối thiểu/, "Trang: minimal mutants").slice(1).join("–") + "%",
  dk: grab(trTex, /từ 125 xuống (\d+) \(DuckDB\)/, "Trang: DuckDB strict count")[1],
  dkPct: grab(trTex, /và (\d+)\\% của DuckDB chỉ bị kill/, "Trang: DuckDB crash share")[1] + "%",
};
need(TR.dk === String(T3.DuckDB.killed), "the DuckDB count on Trang's branch is the one in the PDF");

// ------------------------------------------------------------------ text pieces used more than once
const LENO = LEN.group_pdf_06_12, LENR = LEN.revised_printed;
const pg = (x) => vi(x, 2);
const SUM_PATH = c("runs/2026-12-01_seeded_faults_mutant_bias/results/summary.json");
const relPath = (p) => c(`${REL}: ${RELD}/${p}`);

// ------------------------------------------------------------------ the document
const blocks = [];
const add = (...b) => blocks.push(...b);
const item = (id, title, rows) => {
  add({ t: "h3", text: `${id} · ${title}` });
  add({ t: "table", head: ["", "Nội dung"], widths: [17, 83], rows });
};

add({ t: "h1", text: "Góp ý Mục III: Bộ dữ liệu MTEval" });
add({ t: "p", text: `Bản được góp ý: Mục III (Nhóm 1) trong ${c("main.pdf")} ngày 06/12/2026. Mục khác chỉ được nêu khi có câu phải sửa cho khớp với Mục III. Ngày góp ý: 06/12/2026.` });
add({ t: "p", text: `Kèm theo: bản PDF cả bài đã thay Mục III (${c("MTEval_main_sua_Muc_III_06-12-2026.pdf")}) và thư mục LaTeX để chép vào repo (${c("Muc_III_sua_LaTeX_06-12-2026")}). Mọi số trong tài liệu này đọc từ dữ liệu hoặc repo; nguồn ghi ở từng mục.` });

// 1. summary
add({ t: "h2", text: "1. Tóm tắt" });
add({ t: "ok", title: "Điểm tốt", lines: [
  "Cấu trúc rõ: mở đầu, phân loại (A), MR và cặp test (B), độ phủ và kill (C), kiểm định và định dạng (D), có Bảng III và Hình 1 như các bài benchmark (RCAEval).",
  "Nhấn đúng điểm mạnh của bộ dữ liệu: độ phủ lưu cho từng bên của từng cặp, nên mọi cách đo tính được mà không phải chạy lại.",
  "Nêu thẳng các giới hạn: kill nhờ crash, phần lớn mutant ở hệ thống lớn không được chạy tới, chưa lọc mutant tương đương, audit chỉ kiểm tính nhất quán.",
  `Số của SQLite và sáu chương trình Siemens khớp dữ liệu gói; DuckDB khớp trừ cột #Bị kill (G8); các ô tổng của Bảng III cộng đúng (${vi(t3tot[0])} cặp, ${vi(t3tot[1])} mutant, ${vi(t3tot[2])} bị kill).`,
] });
add({ t: "note", title: "Vấn đề chính", lines: [
  `**G1.** Mục III viết 12 hệ thống, trong khi Tóm tắt, Giới thiệu, Bảng I và Mục IV đến VII vẫn viết 5 hệ thống (${vi(cen[1])} cặp, ${vi(cen[2])} mutant). Ghi chú ở Tóm tắt còn dặn không nhắc Z3, CVC4, grep. Trưởng nhóm cần chốt phạm vi trước khi nộp.`,
  `**Số sai hoặc đã cũ:** số ô chạy lại khớp ${vi(2185)}/${vi(2200)} phải là ${vi(stabAgree)}/${vi(stabCells)} (G2). CVC4 từ 29/11 có ${vi(cvm[0])} mutant với ${vi(cvc4.killed_valid)} bị kill, không còn là 125 và 0 (G3). Z3 là mẫu ${vi(z3m[0])} trong ${vi(z3m[1])} mutant, không phải toàn bộ (G4). DuckDB có ${vi(dkStrict)} mutant bị kill theo ${c("kill_matrix_strict")}, tức ${pct(dkOnly / dk)} chỉ bị kill nhờ ô crash hoặc timeout; bản PDF ghi 82 và 34% (G8).`,
  "**Còn thiếu:** kill trên cặp SAE là báo động giả (G7); hai tầng dùng hai tập toán tử khác nhau (G6); phiên bản hệ thống (G9); chạy lại toàn bộ cho thấy có ô không ổn định (G10).",
  `**Độ dài:** Mục III dài khoảng ${pg(LENO.pages)} trang, vượt giới hạn 1 trang (G17).`,
] });
add({ t: "info", title: "Đã làm trong bản sửa", lines: [
  "Sửa mọi số sai và thêm các ý còn thiếu ở trên. Câu chữ ở chỗ khác được rút gọn nên khi in (không còn TODO), Mục III dài đúng bằng bản 06/12.",
  "Số chưa kiểm chứng được tô đỏ trong Bảng III (khi bật \\shownotestrue) và có TODO để Chi xác nhận theo gói trên Zenodo.",
  "Không sửa mục của nhóm khác. Các câu cần sửa ở các mục đó được liệt kê ở mục 5.",
] });

// 2. checklist
add({ t: "h2", text: "2. Bảng kiểm tra theo từng phần" });
add({ t: "table", head: ["Phần", "Nhận xét", "Mục", "Bản sửa"], widths: [14, 50, 12, 24], rows: [
  ["Đoạn mở đầu", "Số khớp với Bảng III; nhưng tổng 13.467 mutant cộng các gói lấy mẫu khác nhau, “chạy tất định” rộng quá, Mull ghi thiếu phiên bản.", "G14, G15, G16", st("Đã sửa", "green")],
  ["III-A", "Hai trục rõ ràng; nhưng gộp “DBMS và SMT solver” làm một nhóm (Bảng III tách hai), chưa nói hai trục chưa độc lập.", "G6, G16", st("Đã sửa", "green")],
  ["Bảng III", "SIR, SQLite khớp; DuckDB lệch 1 ở #Bị kill; Z3, CVC4 sai hoặc đã cũ; cách chọn mutant của grep chưa ghi; LOC chưa rõ công cụ đo.", "G3, G4, G5, G8, G13, G14", st("Đã sửa; số chưa kiểm chứng tô đỏ", "orange")],
  ["Hình 1", "Đúng quy trình; tên file chưa đủ (pairs, clean, mutants_all), Mull 0.34.", "G16", st("Đã sửa", "green")],
  ["III-B", "Mô tả MR tốt; thiếu cảnh báo SAE; “phần lớn là cặp SAE” không kiểm được; thiếu phiên bản.", "G7, G9, G15", st("Đã sửa", "green")],
  ["III-C", "Trung thực về crash và mutant không được chạy tới; nhưng sai số ô chạy lại, Z3, CVC4, grep, tỉ lệ DuckDB; thiếu tập toán tử và kết quả chạy lại toàn bộ.", "G2–G8, G10, G11", st("Đã sửa", "green")],
  ["III-D", "Mô tả audit chưa khớp các kiểm tra thật; thiếu giới hạn “gói không có đầu ra chương trình”; chưa ghi giấy phép dữ liệu.", "G12, G16", st("Đã sửa; giấy phép còn TODO", "orange")],
  ["Độ dài", `Khoảng ${pg(LENO.pages)} trang, giới hạn 1 trang kể cả bảng và hình.`, "G17", st("Dài bằng bản cũ; vẫn vượt", "orange")],
  ["Khớp với mục khác", "Tóm tắt, Giới thiệu, Bảng I, Mục IV đến VII vẫn viết 5 hệ thống.", "G1", st("Chờ trưởng nhóm chốt", "red")],
] });

// 3. details
add({ t: "h2", text: "3. Góp ý chi tiết" });
add({ t: "p", text: "Mỗi mục gồm: mức độ, vị trí, câu trong bản 06/12, vấn đề, bằng chứng, câu trong bản sửa và việc còn lại. Câu trích được kiểm lại với PDF bằng máy, nên chép đúng từng chữ." });

item("G1", "Phạm vi: Mục III viết 12 hệ thống, phần còn lại viết 5", [
  ["Mức độ", st("Nghiêm trọng: phải chốt trước khi nộp", "red")],
  ["Vị trí", "Mục III so với Tóm tắt, Mục I (đóng góp 1), Bảng I, Mục IV, V, VI-B, VII"],
  ["Bản 06/12", `${cur("MTEVAL gồm 12 hệ thống C/C++ thuộc sáu thể loại và ba tầng quy mô")}\nGhi chú ở Tóm tắt: ${curJ('Không viết "3 tầng quy mô" hay nhắc TVM/Z3/CVC4/grep: bản v1-preview chỉ có', 'SQLite, DuckDB, tcas, tot_info, replace.')}`],
  ["Vấn đề", `Hai bộ số trong cùng một bài: Mục III nói 12 hệ thống, ba tầng, ${vi(t3tot[0])} cặp hợp lệ; Giới thiệu và Mục VI-B nói 5 hệ thống, hai tầng, ${vi(cen[1])} cặp, ${vi(cen[2])} mutant. Nếu thực nghiệm (Mục V) chỉ chạy trên 5 gói thì Bảng III phải cho biết gói nào có trong thực nghiệm.`],
  ["Bằng chứng", `Các câu ở mục 5 (cột “Mục” ghi số trang trong ${c("main.pdf")}); ${c("origin/main: code/experiments/outputs/table1_benchmark_census.md")} (5 gói, ${vi(cen[1])} cặp, ${vi(cen[2])} mutant).`],
  ["Bản sửa", "Giữ 12 hệ thống (theo lựa chọn khi góp ý). Mục 5 liệt kê các câu ở mục khác phải sửa theo."],
  ["Còn lại", "Phương chốt phạm vi. Nếu chốt 5 gói v1-preview thì Mục III phải viết lại: bỏ Z3, CVC4, grep, print_tokens, print_tokens2, schedule, schedule2; còn hai tầng và bốn thể loại."],
]);

item("G2", `Số ô chạy lại khớp: 2.185/2.200 thành ${vi(stabAgree)}/${vi(stabCells)}`, [
  ["Mức độ", st("Sai số liệu", "red")],
  ["Vị trí", "III-C, đoạn cuối"],
  ["Bản 06/12", cur("Chạy lại 200 ô ngẫu nhiên mỗi gói cho cùng kết quả ở 2.185/2.200 ô.")],
  ["Vấn đề", `12 gói × 200 ô = ${vi(stabCells)} ô, không phải 2.200. Tính lại từ các file chạy lại của bản phát hành: ${vi(stabAgree)}/${vi(stabCells)} ô cho cùng kết quả. Số ô lệch (${stabCells - stabAgree}) đúng bằng số lệch trong bản 06/12, nên nhiều khả năng chỉ là gõ nhầm. Ô lệch nằm ở: ${stabMiss.map((p) => `${PKGN[p]} ${stab[p].cells - stab[p].agree}`).join(", ")}. Mẫu không hoàn toàn ngẫu nhiên: mỗi gói lấy một nửa ô kill, một nửa ô không kill (seed 2026).`],
  ["Bằng chứng", `${relPath("release/stability_2711/*.json")} (khóa ${c("rerun")}; không tính TVM); ${relPath("release/to_schema_v1.py")}, hàm ${c("kill_stability()")}: “half killed and half survived”.`],
  ["Bản sửa", nowJ("Chạy lại 200 ô mỗi gói (một nửa là ô kill) cho cùng", `kết quả ở ${vi(stabAgree)}/${vi(stabCells)} ô`)],
  ["Còn lại", "Không."],
]);

item("G3", "CVC4: số mutant và số bị kill đã cũ", [
  ["Mức độ", st("Số liệu đã cũ", "red")],
  ["Vị trí", "III-C; Bảng III, dòng CVC4"],
  ["Bản 06/12", `${cur("CVC4 chỉ có 125 mutant trong trình điều khiển dòng lệnh, không mutant nào bị kill, nên chỉ dùng cho các phân tích về độ phủ.")}\nBảng III: CVC4 ${vi(T3.CVC4.mut)} mutant, ${T3.CVC4.killed} bị kill.`],
  ["Vấn đề", `125 mutant là số trong artifact của Ba và cộng sự, vốn chỉ đột biến chương trình dòng lệnh. Từ 29/11/2026, gói CVC4 dùng tập mutant có cả ${c("libcvc4.so")}: ${vi(cvc4.population)} mutant, lấy mẫu ${vi(cvc4.sample)} (seed 2026), ${vi(cvc4.covered)} nằm trên dòng được phủ. Trên ${vi(cvc4.valid_pairs)} cặp hợp lệ có ${cvc4.killed_valid} mutant bị kill. Như vậy CVC4 dùng được cho cả mutation score, không chỉ độ phủ. Riêng số ${cvc4.killed_valid} cần kiểm lại theo ${c("kill_matrix_strict")}, vì có ${cvc4.mutants_kill_and_crash_same_pair} mutant vừa kill vừa crash trên cùng một cặp.`],
  ["Bằng chứng", `${relPath("README.md")}, mục Deviations, “CVC4”; ${relPath("large/cvc4_lib/summary.json")}.`],
  ["Bản sửa", `Bảng III: CVC4 ${vi(cvm[0])}ᵃ mutant, ${cvc4.killed_valid} bị kill (tô đỏ), chú thích ᵃ ghi tập gốc ${vi(cvm[1])} mutant. Bỏ câu về CVC4 ở III-C.`],
  ["Còn lại", `Chi xác nhận ${vi(cvm[0])} và ${cvc4.killed_valid} trên gói Zenodo; cho biết ${cvc4.killed_valid} có tính cặp SAE không (G7).`],
]);

item("G4", "Z3: không phải toàn bộ mutant; tỉ lệ được chạy tới", [
  ["Mức độ", st("Sai số liệu", "red")],
  ["Vị trí", "III-C; Bảng III, dòng Z3"],
  ["Bản 06/12", `${cur("Mutant được sinh bằng Mull [36]: toàn bộ cho SIR, grep và Z3")}\n${curJ("trên hệ thống lớn chỉ", "20–34% mutant được cặp nào đó chạy tới")}`],
  ["Vấn đề", `Gói Z3 lấy mẫu ${vi(z3m[0])} trong ${vi(z3m[1])} mutant (seed ${z3m[2]}), ${z3m[3]} nằm trên dòng được phủ. ${vi(z3m[1])} là cả tập, không phải số mutant trong gói. Z3 có tỉ lệ chạy tới ${z3m[3]}/${vi(z3m[0])} = ${pct(reachLarge.z3)}, nên khoảng của tầng Lớn là ${pct(rlo)}–${pct(rhi)} (SQLite ${reached("sqlite")}/${vi(P.sqlite.mutants)} = ${pct(reachLarge.sqlite)}, DuckDB ${reached("duckdb")}/${vi(P.duckdb.mutants)} = ${pct(reachLarge.duckdb)}, CVC4 ${cvm[3]}/${vi(cvm[0])} = ${pct(reachLarge.cvc4)}). Số bị kill ${T3.Z3.killed} chưa kiểm được; số này trùng với số mutant cũ của CVC4 (125), nên cần xem lại.`],
  ["Bằng chứng", `${relPath("release/pack_release.py")}, mục ${c("z3")} và ${c("cvc4")}; ${SUM_PATH} (khóa ${c("unreached")} của SQLite, DuckDB).`],
  ["Bản sửa", `Bảng III: Z3 ${vi(z3m[0])}ᵃ mutant (tô đỏ), ${T3.Z3.killed} bị kill (tô đỏ).\n${now(`Trên hệ thống lớn chỉ ${Math.round(100 * rlo)}–${pct(rhi)} mutant nằm trên dòng được ít nhất một cặp chạy qua`)}`],
  ["Còn lại", `Chi xác nhận số mutant và số bị kill của Z3 (theo ${c("kill_matrix_strict")}, có tính cặp SAE không).`],
]);

item("G5", "grep: 1.586 là mutant trên dòng được phủ", [
  ["Mức độ", st("Mâu thuẫn", "red")],
  ["Vị trí", "III-C; Bảng III, dòng grep"],
  ["Bản 06/12", `${cur("(với grep và Z3, mutant trên dòng không cặp nào chạy qua được ghi là không bị kill)")}\n${cur("(SIR và grep: 92–100%)")}`],
  ["Vấn đề", `Gói grep chỉ giữ ${vi(grepm[0])} trong ${vi(grepm[1])} mutant ${c("cxx_all")}, là các mutant nằm trên dòng mà cặp chạy qua. Như vậy trong gói không có mutant “trên dòng không cặp nào chạy qua”, và tỉ lệ chạy tới 100% của grep là do cách chọn chứ không phải kết quả đo. Cách chọn này khác SIR (giữ toàn bộ), nên phải ghi rõ.`],
  ["Bằng chứng", `${relPath("release/pack_release.py")}: “the 1,586 of 2,986 mutants that lie on lines the pairs cover”.`],
  ["Bản sửa", `Bảng III: grep ${vi(grepm[0])}ᵇ, chú thích ᵇ: mutant ${c("cxx_all")} trên dòng được phủ (trong ${vi(grepm[1])}). Bỏ câu trong ngoặc; khoảng 92–100% chỉ nói về các chương trình Siemens:\n${now(`(Siemens: ${Math.round(100 * slo)}–${pct(shi)}`)}`],
  ["Còn lại", "Không."],
]);

item("G6", "Thiếu: hai tập toán tử, hai trục chưa độc lập", [
  ["Mức độ", st("Thiếu, ảnh hưởng cách đọc kết quả", "orange")],
  ["Vị trí", "III-A, III-C"],
  ["Bản 06/12", `Không có câu nào nói về tập toán tử. ${cur("Trục thể loại gồm DBMS và SMT solver (input có cấu trúc: câu lệnh SQL, công thức logic)")}`],
  ["Vấn đề", `Tầng Lớn dùng tập toán tử mặc định ${c("cxx_default")} (rồi lấy mẫu ${vi(z3m[0])}), SIR và grep dùng tập đầy đủ ${c("cxx_all")}. Trên tcas, tập mặc định chỉ có ${cxxd("tcas").n} trong ${P.tcas.mutants} mutant (${cxxd("tcas").killed} bị kill); ở năm chương trình Siemens còn lại là ${SIR.filter((s) => s !== "tcas").map((s) => `${NAME[s]} ${cxxd(s).n}/${P[s].mutants}`).join(", ")}. Vì vậy chênh lệch mutation score giữa các tầng có thể do tập toán tử chứ không chỉ do quy mô. Tương tự, chỉ thể loại xử lý văn bản có ở hai tầng (grep; replace, print_tokens, print_tokens2), nên so sánh theo tầng bị lẫn với thể loại.`],
  ["Bằng chứng", `${relPath("release/pack_release.py")} (“Mull 0.34 (cxx_default), seeded sample …” cho tầng Lớn); ${SUM_PATH} (khóa ${c("profile.*.cxx_default")}, ${c("mutants_meta")}: “Mull 0.34 (cxx_all), full population”).`],
  ["Bản sửa", `${now(`SIR và grep dùng tập đầy đủ cxx_all (trên tcas, tập mặc định chỉ có ${cxxd("tcas").n} mutant), nên so sánh giữa các tầng cần tính đến khác biệt này.`)}\n${nowJ("Hai trục chưa độc lập:", "chỉ xử lý văn bản có ở hai tầng, nên khác biệt giữa các tầng có thể do thể loại.")}`],
  ["Còn lại", "Nhóm 2 nên nêu điều này khi bàn kết quả theo quy mô (RQ2)."],
]);

item("G7", "SAE: kill là báo động giả theo thiết kế", [
  ["Mức độ", st("Thiếu, ảnh hưởng kết quả", "red")],
  ["Vị trí", "III-B"],
  ["Bản 06/12", cur("và SAE thêm ngẫu nhiên giả thiết vào lệnh kiểm tra.")],
  ["Vấn đề", `Follow-up của SAE thêm các giả thiết ngẫu nhiên vào ${c("check-sat-assuming")}, nên kết quả có thể đổi dù solver không có lỗi. Vì vậy kill trên cặp SAE là báo động giả, và Ba và cộng sự ghi mutation score của SAE là N/A. Bài phải nói cặp SAE chỉ dùng cho cách đo dựa trên độ phủ. Nhóm 2 cũng phải bỏ cặp SAE khi tính mutation score của Z3 và CVC4.`],
  ["Bằng chứng", `${relPath("release/pack_release.py")}, biến ${c("SMT_MRS")}: “SAE kills are false alarms by design (Ba et al. report its mutation score as N/A): use SAE pairs for coverage and MC only”.`],
  ["Bản sửa", now("MR thứ ba (SAE) thêm giả thiết ngẫu nhiên vào check-sat-assuming nên có thể đổi kết quả dù không có lỗi; như [4], cặp SAE chỉ dùng cho các cách đo dựa trên độ phủ.")],
  ["Còn lại", `Chi cho biết #Bị kill của Z3 (${T3.Z3.killed}) và CVC4 (${cvc4.killed_valid}) có tính kill trên cặp SAE không; nếu có thì phải tính lại.`],
]);

item("G8", "DuckDB: kill_matrix_strict bỏ cả ô timeout", [
  ["Mức độ", st("Sai số liệu, không khớp giữa các mục", "red")],
  ["Vị trí", "III-C; Bảng III, dòng DuckDB; Mục VI-B"],
  ["Bản 06/12", `${cur("vì 25% (SQLite) và 34% (DuckDB) số mutant bị kill chỉ nhờ các ô này")}\nBảng III: DuckDB ${T3.DuckDB.killed} bị kill. Mục VI-B: ${cur("(25% trên SQLite và 35% trên DuckDB)")}`],
  ["Vấn đề", `Trong framework, ${c("kill_matrix_strict")} = kill và không crash, trong đó ma trận crash gồm cả ô timeout. Với DuckDB, ${dk} mutant bị kill, ${dkOnly} chỉ bị kill nhờ ô crash hoặc timeout (${pct(dkOnly / dk)}), còn ${dkStrict}. Số 82 và 34% (${dk - T3.DuckDB.killed}/${dk}) chỉ bỏ ô crash, như script ${c("run_mutant_kill_stats.py")} của Trang, nên không khớp với đáp án mà Mục IV, V dùng. SQLite đúng theo cả hai cách: ${skOnly}/${sk} = ${pct(skOnly / sk)}, còn ${skStrict}. Mục VI-B và README của code ghi 35% là đúng.`],
  ["Bằng chứng", `${c("origin/main: code/mteval/core/subject.py")} (ô ${c("timeouts")} ghi vào ma trận crash; ${c("kill_matrix_strict = kill & ~crash")}); ${c("code/mteval/dataset/quality.py")}; ${SUM_PATH} (${c("killed")}, ${c("killed_only_through_crash_cells")}, ${c("sensitivity.*.info.strict_killed_by_pool")}); ${c("origin/main: code/README.md")} (“35% of killed mutants depend on crash cells”).`],
  ["Bản sửa", `Bảng III: DuckDB ${dkStrict}; chú thích “không tính ô có crash hoặc timeout”.\n${now(`Đáp án mặc định bỏ các ô kill có crash hoặc timeout (kill_matrix_strict), vì ${pct(skOnly / sk)} (SQLite) và ${pct(dkOnly / dk)} (DuckDB)`)}`],
  ["Còn lại", "Mục VI-B giữ 35%. Nếu nhóm muốn định nghĩa chỉ bỏ ô crash thì phải sửa code, Mục IV và VI-B, không chỉ Mục III."],
]);

item("G9", "Thiếu phiên bản của các hệ thống", [
  ["Mức độ", st("Thiếu", "orange")],
  ["Vị trí", "III-B; chú thích Bảng III"],
  ["Bản 06/12", cur("Bốn hệ thống lớn dùng cặp test và harness từ artifact của Ba và cộng sự [26].")],
  ["Vấn đề", "Kết quả mutant phụ thuộc phiên bản mã nguồn; người dùng benchmark cần phiên bản để dựng lại. Tài liệu phát hành đã có đủ phiên bản."],
  ["Bằng chứng", `${relPath("release/pack_release.py")} (mục ${c("system")} của từng gói); ${relPath("README.md")} (nguồn SIR, grep).`],
  ["Bản sửa", `${now("Bốn hệ thống lớn dùng đúng phiên bản, cặp test và harness trong artifact của Ba và cộng sự")}\nChú thích Bảng III: SQLite ${VER.sqlite}, DuckDB ${VER.duckdb}, Z3 ${VER.z3}, CVC4 ${VER.cvc4}, SIR ${sirV} (replace ${replV}), grep SIR v${grepV} (GNU grep ${gnuV}).`],
  ["Còn lại", "Không."],
]);

const ksRows = SIR.map((s) => {
  const k = KS[s];
  return [NAME[s], vi(k.mutants.cells_rerun), vi(k.mutants.unstable_cells), share(k.mutants.unstable_share), `${k.mutants.units_with_unstable}/${k.units.mutants}`,
    String(dep(k.mutant_status.status_depends_on_unstable_cells)), vi(k.suite_ms.kendall_tau_b_all_vs_stable, 2)];
});
item("G10", "Độ ổn định: mẫu 200 ô chưa cho thấy ô không ổn định", [
  ["Mức độ", st("Thiếu", "orange")],
  ["Vị trí", "III-C, đoạn cuối"],
  ["Bản 06/12", cur("Chạy lại 200 ô ngẫu nhiên mỗi gói cho cùng kết quả ở 2.185/2.200 ô.")],
  ["Vấn đề", `Mẫu 200 ô mỗi gói không đủ để thấy ô không ổn định. Khi chạy lại mọi ô của sáu chương trình Siemens thêm 4 lần (mỗi ô có 5 kết quả), replace có ${vi(ksR.mutants.unstable_cells)}/${vi(ksR.mutants.cells_rerun)} ô đổi kết quả (${pct(ksR.mutants.unstable_share, 1)}) ở ${ksR.mutants.units_with_unstable} mutant; ${pct(csShare)} số ô này chỉ đổi giữa crash và không kill. Trạng thái bị kill của ${dep(ksR.mutant_status.status_depends_on_unstable_cells)} mutant phụ thuộc vào các ô đó. Xếp hạng 30 bộ test theo mutation score khi dùng mọi ô so với khi chỉ dùng ô ổn định có τb = ${vi(ksR.suite_ms.kendall_tau_b_all_vs_stable, 2)}. Chương trình gốc thì ổn định: không ô nào đổi kết quả trên cặp hợp lệ.`],
  ["Bằng chứng", `Nhánh ${c("vietnnq-tcas-repro")}, file ${c("stability_<chương trình>.json")} trong ${c("runs/2026-11-28_kill_stability/results/")} (tcas, tot_info, replace) và ${c("runs/2026-11-28_schedule_schedule2_printtokens_repro/results/")} (schedule, schedule2, print_tokens). Bảng dưới.`],
  ["Bản sửa", now(`chạy lại toàn bộ sáu chương trình Siemens thì nhiều nhất ${pct(maxShare, 1)} số ô đổi kết quả (replace, phần lớn giữa crash và không kill)`)],
  ["Còn lại", "Đưa số mutant đổi trạng thái và τb vào Mục VI-B (tính hợp lệ nội tại)."],
]);
add({ t: "table", head: ["Chương trình", "Ô chạy lại", "Ô đổi kết quả", "Tỉ lệ", "Mutant có ô đổi", "Mutant đổi trạng thái kill", "τb (30 bộ test)"], widths: [16, 13, 13, 12, 15, 17, 14], rows: ksRows });

item("G11", "Lỗi cài sẵn và lỗi thật: gói có dữ liệu, bài chưa dùng", [
  ["Mức độ", st("Thiếu", "orange")],
  ["Vị trí", "III-C, đoạn cuối"],
  ["Bản 06/12", cur("Các gói SIR và grep còn kèm kết quả của các phiên bản lỗi cài sẵn của SIR")],
  ["Vấn đề", `Gói đã có số: ở sáu chương trình Siemens, cặp hợp lệ phát hiện ${seededDet}/${SD.n} lỗi cài sẵn, và chỉ ${SD.mull.exact.n}/${SD.n} lỗi trùng đúng một mutant Mull (${SD.mull.none.n} lỗi thuộc loại Mull không có toán tử). Gói SQLite kèm ${RB.bugs} lỗi logic thật do SQLancer tìm ra; ${RB.run} lỗi chạy được, cặp chỉ phát hiện ${RB.detected}. Đây là bằng chứng cho việc chọn mutant làm đáp án, nên đặt ở Mục VI-B (tính hợp lệ cấu trúc).`],
  ["Bằng chứng", `${SUM_PATH} (khóa ${c("seeded")}, ${c("sqlite_meta.real_bugs")}).`],
  ["Bản sửa", `Mục III nêu dữ liệu có trong gói: ${now(`gói SQLite kèm ${RB.bugs} lỗi logic thật do SQLancer tìm ra`)}. Số phát hiện không đưa vào Mục III vì giới hạn độ dài (G17).`],
  ["Còn lại", `Người viết Mục VI-B thêm ${seededDet}/${SD.n} và ${RB.detected}/${RB.run}.`],
]);

item("G12", "Mô tả audit chưa khớp các kiểm tra thật", [
  ["Mức độ", st("Chưa chính xác", "orange")],
  ["Vị trí", "III-D"],
  ["Bản 06/12", `${cur("mọi ô kill nằm trên cặp hợp lệ, và ở các gói SIR, chương trình gốc không bị kill; cả 12 gói đều đạt.")}`],
  ["Vấn đề", `Audit kiểm với mọi gói chứ không riêng SIR: file khớp ${c("MANIFEST.sha256")} (I1), không có ô kill trên mutant không được chạy tới (G8) hay trên cặp đã sai ở bản gốc (G10). Ngoài lỗi còn có cảnh báo, ví dụ C5: 91% cặp của tcas có độ phủ hai bên giống hệt nhau, nên các cách đo vi sai có rất ít thông tin trên tcas. Vì có cảnh báo nên nói “không có lỗi” chính xác hơn “đều đạt”. Bài cũng thiếu một giới hạn: gói không chứa đầu ra của chương trình, nên muốn kiểm tra lại một ô kill phải chạy lại. Repo chưa có báo cáo audit của 12 gói.`],
  ["Bằng chứng", `${c("origin/main: code/docs/QUALITY_GATE.md")} (bảng mã lỗi, cảnh báo); ${c("origin/main: code/README.md")} (tcas: “91% of pairs have identical arm coverage”); ${relPath("README.md")}: “The packages do not contain program outputs per side”.`],
  ["Bản sửa", `${now("mọi file khớp MANIFEST.sha256, cấu trúc đúng đặc tả, mọi ô kill nằm trên cặp hợp lệ và trên mutant được chạy tới; cả 12 gói đều không có lỗi.")}\n${now("gói không chứa đầu ra chương trình, nên muốn kiểm tra lại một ô kill phải chạy lại.")}`],
  ["Còn lại", "Chi gửi báo cáo audit (JSON) của 12 gói để kiểm câu “không có lỗi”."],
]);

item("G13", "LOC: chưa rõ công cụ đo; DuckDB gần trùng SQLite", [
  ["Mức độ", st("Chưa kiểm chứng", "orange")],
  ["Vị trí", "Bảng III, cột LOC và chú thích"],
  ["Bản 06/12", `Bảng III: SQLite ${vi(T3.SQLite.loc)}, DuckDB ${vi(T3.DuckDB.loc)}. ${cur("LOC: số dòng mã, không tính dòng trống và chú thích.")}`],
  ["Vấn đề", `LOC của DuckDB chỉ hơn SQLite ${T3.DuckDB.loc - T3.SQLite.loc} dòng, trong khi hai hệ thống khác hẳn nhau (SQLite viết bằng C, DuckDB ${VER.duckdb} viết bằng C++). Bài không ghi công cụ đo (cloc, sloccount, …) và phạm vi đếm (thư mục nào, có tính thư viện bên thứ ba không). File census trên main ghi khác: SQLite ${vi(CEN.sqlite)}, DuckDB ${vi(CEN.duckdb)}, tcas ${CEN.tcas}, replace ${CEN.replace}, tot_info ${CEN.totinfo} (Bảng III: ${T3.tcas.loc}, ${T3.replace.loc}, ${T3.tot_info.loc}). Bảng I ghi “173 – [TODO: ∼250k]”.`],
  ["Bằng chứng", `${c("origin/main: code/experiments/outputs/table1_benchmark_census.md")}.`],
  ["Bản sửa", "LOC của DuckDB tô đỏ; chú thích có TODO “công cụ đo LOC; đo lại DuckDB”."],
  ["Còn lại", "Chi đo lại LOC bằng một công cụ cho cả 12 hệ thống và ghi tên công cụ."],
]);

item("G14", "Tổng 13.467 mutant cộng các cách lấy mẫu khác nhau", [
  ["Mức độ", st("Dễ hiểu sai", "orange")],
  ["Vị trí", "Đoạn mở đầu; dòng tổng của Bảng III"],
  ["Bản 06/12", cur("với 55.092 cặp test (51.633 cặp hợp lệ) và 13.467 mutant")],
  ["Vấn đề", `${vi(t3tot[1])} cộng mẫu ${vi(z3m[0])} của SQLite, DuckDB, tập mutant trên dòng được phủ của grep, toàn bộ tập của SIR, cả tập ${vi(z3m[1])} của Z3 và 125 mutant cũ của CVC4. Tổng này không ứng với khái niệm nào. Sau khi sửa Z3 và CVC4, cột #Mutant cộng lại là ${vi(newMut)} và cột #Bị kill là ${vi(newKilled)}.`],
  ["Bằng chứng", "Cộng cột của Bảng III (đã kiểm: các ô tổng của bản 06/12 cộng đúng)."],
  ["Bản sửa", `${now("kill matrix của 83 đến 2.000 mutant mỗi gói")}\nDòng tổng của Bảng III: ${vi(t3tot[0])}, ${vi(newMut)}, ${vi(newKilled)} (tô đỏ vì phụ thuộc các số chưa kiểm chứng).`],
  ["Còn lại", "Có thể bỏ hẳn tổng của hai cột mutant nếu nhóm thấy không cần."],
]);

item("G15", "“Phần lớn là cặp SAE” và “chạy tất định”", [
  ["Mức độ", st("Chưa kiểm chứng", "orange")],
  ["Vị trí", "Đoạn mở đầu; III-B"],
  ["Bản 06/12", `${cur("3.459 cặp vi phạm MR ngay trên chương trình gốc, không tất định hoặc thiếu độ phủ bị loại, phần lớn là cặp SAE.")}\n${cur("build được bằng gcc/clang và chạy tất định.")}`],
  ["Vấn đề", "Repo không có số cặp bị loại theo từng MR, nên không kiểm được “phần lớn là cặp SAE”; muốn giữ thì phải ghi số. “Chạy tất định” chỉ đúng với chương trình gốc: trên cặp hợp lệ, bản gốc cho cùng kết quả qua 5 lần chạy, còn mutant thì không (G10)."],
  ["Bằng chứng", `${c("stability_*.json")} (G10), khóa ${c("orig_control")}: 0 ô đổi kết quả ở cả sáu chương trình.`],
  ["Bản sửa", `${now("build được bằng gcc/clang và bản gốc chạy tất định.")}\n${now("3.459 cặp vi phạm MR ngay trên bản gốc, cho kết quả không ổn định hoặc thiếu độ phủ ở một bên bị đánh dấu không hợp lệ")}`],
  ["Còn lại", "Chi cho số cặp bị loại theo từng MR nếu nhóm muốn giữ ý về SAE."],
]);

item("G16", "Trình bày", [
  ["Mức độ", st("Trình bày", "blue")],
  ["Vị trí", "Toàn Mục III, Hình 1, tài liệu tham khảo"],
  ["Bản 06/12", cur("Trục thể loại gồm DBMS và SMT solver")],
  ["Vấn đề", `(a) Mục III in chữ xanh, các mục khác chữ đen; nếu xanh là dấu “chưa duyệt” thì phải bỏ trước khi nộp. (b) III-A gộp “DBMS và SMT solver” thành một nhóm, trong khi Bảng III và câu mở đầu nói sáu thể loại. (c) Mull ghi 0.34; ảnh Docker cố định dùng ${mullV}. (d) Hình 1 ghi tắt tên file (pairs, clean, mutants_all). (e) ${c("references.bib")} trên main chưa có [33] (SIR), [34] (YinYang), [35] (Xie và cộng sự 2013). (f) Mới ghi giấy phép mã nguồn, chưa ghi giấy phép dữ liệu.`],
  ["Bằng chứng", `${relPath("README.md")}: “gcc ${gccV}, gcovr ${gcovrV}, clang-${clangV}, Mull ${mullV}”.`],
  ["Bản sửa", `(a) chữ đen; (b) tách thành hai nhóm; (c) ${now(`Mull ${mullV}`)}; (d) Hình 1 ghi đủ tên file; (e) kèm ${c("references_them.bib")}; (f) TODO “ghi giấy phép của dữ liệu”.`],
  ["Còn lại", "Nhóm chọn giấy phép cho dữ liệu (ví dụ CC BY 4.0), ghi vào bài và trên trang Zenodo."],
]);

item("G17", "Độ dài", [
  ["Mức độ", st("Vượt giới hạn", "orange")],
  ["Vị trí", "Toàn Mục III"],
  ["Bản 06/12", `Mục III (từ tiêu đề III đến tiêu đề IV, kể cả Bảng III và Hình 1, không tính Bảng II) dài khoảng ${pg(LENO.pages)} trang.`],
  ["Vấn đề", `${c("\\phutrach")} trên main ghi “Giới hạn: ≤ 1 trang kể cả bảng và hình”, còn ghi chú đầu file ${c("03-benchmark.tex")} lại ghi “~1,2 trang”. Bản 06/12 vượt mức 1 trang khoảng ${pg(LENO.pages - 1)} trang.`],
  ["Bằng chứng", `Đo trên PDF: diện tích từ tiêu đề III đến tiêu đề IV, một trang = hai cột (${c("docs/do_dai_muc_III_06-12-2026.json")}).`],
  ["Bản sửa", `Thêm G6, G7, G9 đến G12 nhưng rút gọn chỗ khác (Phụ lục C), nên khi in (không TODO) bản sửa dài ${vi(LENR.section_pt)} điểm so với ${vi(LENO.section_pt)} điểm của bản 06/12 (cùng cách đo), tức bằng nhau.`],
  ["Còn lại", "Nếu phải về đúng 1 trang (bớt khoảng 9 dòng): bỏ giải thích NoREC, TLP và YinYang (khoảng 3 dòng); chuyển câu chạy lại toàn bộ và câu lỗi thật sang Mục VI (khoảng 4 dòng); bỏ ví dụ [0-9] (khoảng 1 dòng); bỏ dòng phiên bản ở chú thích Bảng III, chỉ ghi “phiên bản trong subject_meta.json” (khoảng 1 dòng)."],
]);

// 4. numbers
add({ t: "h2", text: "4. Đối chiếu số liệu" });
add({ t: "p", text: `Khớp: đúng với dữ liệu gói hoặc tài liệu phát hành. Sai hoặc cũ: có số đúng thay thế. Chưa kiểm chứng: repo không có dữ liệu để kiểm; trong bản sửa các số này tô đỏ. Dữ liệu của SQLite, DuckDB (gói bản ${verOf(["sqlite", "duckdb"])}) và sáu chương trình Siemens (gói bản ${verOf(SIR)}) lấy từ ${SUM_PATH}.` });
const sirList = SIR.map((s) => `${NAME[s]} ${vi(P[s].valid_pairs)} · ${P[s].mutants} · ${strict(s)}`).join("; ");
add({ t: "table", head: ["Chỗ trong bản 06/12", "Số", "Kết quả", "Số đúng và nguồn"], widths: [20, 18, 15, 47], rows: [
  ["Bảng III, SQLite", `${vi(T3.SQLite.pairs)} · ${vi(T3.SQLite.mut)} · ${T3.SQLite.killed}`, st("Khớp", "green"), `${vi(P.sqlite.valid_pairs)} cặp hợp lệ, ${vi(P.sqlite.mutants)} mutant, ${skStrict} bị kill theo ${c("kill_matrix_strict")}.`],
  ["Bảng III, DuckDB", `${vi(T3.DuckDB.pairs)} · ${vi(T3.DuckDB.mut)} · ${T3.DuckDB.killed}`, st("Sai ở #Bị kill", "red"), `${dkStrict} bị kill theo ${c("kill_matrix_strict")} (bỏ ô crash và timeout); 82 là khi chỉ bỏ ô crash (G8).`],
  ["Bảng III, Z3", `${vi(T3.Z3.pairs)} · ${vi(T3.Z3.mut)} · ${T3.Z3.killed}`, st("Sai ở #Mutant", "red"), `Gói có mẫu ${vi(z3m[0])} trong ${vi(z3m[1])} mutant (G4). ${vi(T3.Z3.pairs)} cặp và ${T3.Z3.killed} bị kill: chưa kiểm chứng.`],
  ["Bảng III, CVC4", `${vi(T3.CVC4.pairs)} · ${T3.CVC4.mut} · ${T3.CVC4.killed}`, st("Đã cũ", "red"), `${vi(cvc4.valid_pairs)} cặp hợp lệ khớp; từ 29/11: ${vi(cvm[0])} mutant (mẫu từ ${vi(cvm[1])}), ${cvc4.killed_valid} bị kill (G3).`],
  ["Bảng III, grep", `${vi(T3.grep.pairs)} · ${vi(T3.grep.mut)} · ${T3.grep.killed}`, st("Một phần", "orange"), `${vi(grepm[0])} mutant khớp (trên dòng được phủ, trong ${vi(grepm[1])}). ${vi(T3.grep.pairs)} cặp và ${T3.grep.killed} bị kill: chưa kiểm chứng.`],
  ["Bảng III, sáu chương trình Siemens", "cặp · mutant · bị kill", st("Khớp", "green"), sirList + "."],
  ["Bảng III, print_tokens2", `${vi(T3.print_tokens2.pairs)} · ${T3.print_tokens2.mut} · ${T3.print_tokens2.killed}`, st("Chưa kiểm chứng", "orange"), "Không có dữ liệu trong repo."],
  ["Bảng III, dòng tổng", `${vi(t3tot[0])} · ${vi(t3tot[1])} · ${vi(t3tot[2])}`, st("Cộng đúng", "green"), `Sau khi sửa Z3, CVC4, DuckDB: ${vi(t3tot[0])} · ${vi(newMut)} · ${vi(newKilled)} (G14).`],
  ["Bảng III, cột LOC", `SQLite ${vi(T3.SQLite.loc)}, DuckDB ${vi(T3.DuckDB.loc)}, …`, st("Chưa kiểm chứng", "orange"), "Không rõ công cụ đo; DuckDB đáng ngờ; khác file census (G13)."],
  ["Mở đầu; III-B", "55.092 cặp (51.633 hợp lệ); 3.459 cặp bị loại", st("Nhất quán", "green"), "55.092 − 51.633 = 3.459. Số theo từng gói chỉ kiểm được cho các gói có trong dữ liệu (cột #Cặp ở trên)."],
  ["III-C, chạy lại", "2.185/2.200 ô", st("Sai", "red"), `${vi(stabAgree)}/${vi(stabCells)} (G2).`],
  ["III-C, kill nhờ crash", "25% (SQLite), 34% (DuckDB)", st("Sai ở DuckDB", "red"), `SQLite ${skOnly}/${sk} = ${pct(skOnly / sk)}; DuckDB ${dkOnly}/${dk} = ${pct(dkOnly / dk)} (G8).`],
  ["III-C, mutant được chạy tới", "20–34%", st("Sai", "red"), `${pct(rlo)}–${pct(rhi)}: Z3 ${pct(reachLarge.z3)}, CVC4 ${pct(reachLarge.cvc4)}, DuckDB ${pct(reachLarge.duckdb)}, SQLite ${pct(reachLarge.sqlite)} (G4).`],
  ["III-C, SIR và grep", "92–100%", st("Một phần", "orange"), `Sáu chương trình Siemens: ${SIR.map((s) => `${NAME[s]} ${reached(s)}/${P[s].mutants}`).join(", ")}. grep 100% do cách chọn (G5). print_tokens2 chưa kiểm.`],
  ["Mở đầu, công cụ", "gcc 11.4, gcovr 6.0, clang 15, Mull 0.34", st("Khớp, thiếu một số", "green"), `gcc ${gccV}, gcovr ${gcovrV}, clang ${clangV}, Mull ${mullV} (G16).`],
  ["III-B, SQLancer", "6 MR, 1.000 cặp mỗi MR", st("Khớp", "green"), `SQLite ${vi(P.sqlite.valid_pairs)} cặp hợp lệ, DuckDB ${vi(P.duckdb.valid_pairs)} (6 × 1.000 cặp được sinh).`],
  ["III-D, audit", "cả 12 gói đều đạt", st("Chưa kiểm chứng", "orange"), "Repo chưa có báo cáo audit của 12 gói (G12)."],
  ["III-B, SAE", "phần lớn là cặp SAE", st("Chưa kiểm chứng", "orange"), "Không có số cặp bị loại theo MR (G15)."],
] });

// 5. other sections
add({ t: "h2", text: "5. Câu ở mục khác phải sửa cho khớp" });
add({ t: "p", text: "Các câu dưới đây không thuộc Mục III nên bản sửa không đổi. Cột “Sửa thành” giả định nhóm giữ 12 hệ thống (G1)." });
add({ t: "table", head: ["Mục", "Câu hiện tại", "Sửa thành", "Ai sửa"], widths: [13, 37, 36, 14], rows: [
  // [section, the sentence (parts that the PDF text breaks apart), what to write instead, who]; the page is looked up
  ...[
    ["Tóm tắt (dàn ý)", ["MTEVAL gồm [TODO:", "5] hệ thống C/C++ thuộc [TODO: 4] thể loại", "và 2 tầng quy mô, [TODO: 20.559] cặp test gắn nhãn MR"], `“MTEval gồm 12 hệ thống C/C++ thuộc 6 thể loại và 3 tầng quy mô, ${vi(t3tot[0])} cặp test hợp lệ gắn nhãn MR”`, "Người viết Tóm tắt"],
    ["Tóm tắt (lưu ý)", ['Không viết "3 tầng quy mô" hay nhắc TVM/Z3/CVC4/grep: bản v1-preview chỉ có', "SQLite, DuckDB, tcas, tot_info, replace."], "Bỏ ghi chú này khi đã chốt 12 hệ thống.", "Phương"],
    ["I (đóng góp 1)", ["cho năm hệ thống C/C++ thuộc bốn thể loại và hai tầng quy mô, gồm 20.559 cặp test và 4.606 mutant."], `“cho 12 hệ thống C/C++ thuộc sáu thể loại và ba tầng quy mô, gồm ${vi(t3tot[0])} cặp test hợp lệ và kill matrix của 83 đến 2.000 mutant mỗi gói.”`, "Người viết Mục I"],
    ["I (TODO)", ['nếu thêm hệ thống thì cập nhật "năm hệ thống, bốn thể loại"'], "Xóa TODO sau khi sửa câu trên.", "Người viết Mục I"],
    ["Bảng I (dòng MTEval)", ["5 hệ thống, 173 – [TODO: ∼250k] LOC"], `“12 hệ thống, ${T3.tcas.loc} – ${vi(T3.Z3.loc)} LOC” (theo Bảng III; LOC còn chờ G13).`, "Người viết Mục I"],
    ["V (dàn ý)", ["7 cách đo + 3 baseline (Random, cov_line, cov_branch) trên cả 5 gói."], "Ghi rõ các gói dùng trong thực nghiệm; với Z3 và CVC4, bỏ cặp SAE khi tính mutation score (G7).", "Nhóm 2"],
    ["V (Bảng IV)", ["cột = 5 gói + gộp"], "Số cột theo số gói được chọn.", "Nhóm 2"],
    ["IV (lưu ý)", ["Nhiều phép so sánh (5 gói × tối đa 6 mức m × 10 cách đo)"], "Cập nhật số gói; SMT có 3 MR, grep 6 MR.", "Nhóm 2"],
    ["VI-B (ngoại tại)", ["năm hệ thống thuộc bốn thể loại và hai tầng quy mô; tầng trung bình, SMT solver và trình biên dịch chưa có dữ liệu (Bảng III)."], "“12 hệ thống thuộc sáu thể loại và ba tầng quy mô; trình biên dịch chưa có (gói TVM có trong bản phát hành nhưng chưa đưa vào bài: nêu lý do).” Thêm ý “không tập hệ thống nào đại diện cho mọi phần mềm” (chuyển từ III-A).", "Người viết Mục VI"],
    ["VI-B (cấu trúc)", ["(25% trên SQLite và 35% trên DuckDB)"], `Giữ 35% (G8). Thêm: lỗi cài sẵn ${seededDet}/${SD.n}, chỉ ${SD.mull.exact.n} lỗi trùng mutant Mull; lỗi thật SQLite ${RB.detected}/${RB.run} (G11).`, "Người viết Mục VI"],
  ].map(([sec, parts, fix, who]) => [`${sec}\ntr. ${pageOf(parts[0])}`, curJ(...parts), fix, who]),
  ["VI-B (nội tại)", "Chưa có câu về độ ổn định của kill.", `Thêm: replace ${pct(ksR.mutants.unstable_share, 1)} ô đổi kết quả, ${dep(ksR.mutant_status.status_depends_on_unstable_cells)} mutant đổi trạng thái, τb = ${vi(ksR.suite_ms.kendall_tau_b_all_vs_stable, 2)} (G10).`, "Người viết Mục VI"],
  [`VII (hướng phát triển)\ntr. ${pageOf("thêm SMT solver, trình biên dịch, tầng trung bình (grep)")}`, cur("thêm SMT solver, trình biên dịch, tầng trung bình (grep), lỗi thật kèm độ phủ"), `SMT solver và grep đã có; SQLite đã có ${RB.bugs} lỗi thật. Còn lại: trình biên dịch (TVM), lỗi thật cho các hệ thống khác.`, "Người viết Mục VII"],
  ["Nhánh nhom1/5-mutants-and-kills", `Bản III-E của Trang (commit ${TR.commit}, ${TR.date}) viết cho 5 gói.`, `Hai ý bản 06/12 chưa có, nên giữ ở III-C hoặc Mục VI-B (tùy độ dài, G17): chạy lại mọi ô kill của SQLite không dùng fork-server (${TR.norepro} ô không tái hiện được bị loại) và tỉ lệ mutant tối thiểu (${TR.minimal}). Số của DuckDB trên nhánh (${TR.dk}, ${TR.dkPct}) chỉ bỏ ô crash: đổi theo G8, kể cả số mutant tối thiểu của DuckDB.`, "Trang"],
] });

// 6. questions
add({ t: "h2", text: "6. Câu hỏi cần trả lời" });
add({ t: "table", head: ["Hỏi ai", "Câu hỏi", "Mục"], widths: [14, 72, 14], rows: [
  ["Phương", "Bài viết cho 12 hệ thống hay chỉ 5 gói v1-preview?", "G1"],
  ["Phương", "Giới hạn của Mục III là 1 trang (\\phutrach) hay khoảng 1,2 trang (ghi chú đầu file)?", "G17"],
  ["Phương", "Có đưa TVM vào bài không? Nếu không, ghi lý do ở đâu?", "G1"],
  ["Chi", `Z3: số cặp hợp lệ, số mutant trong gói (${vi(z3m[0])}?), số bị kill theo ${c("kill_matrix_strict")}; có tính cặp SAE không?`, "G4, G7"],
  ["Chi", `CVC4: ${cvc4.killed_valid} mutant bị kill đã là số theo ${c("kill_matrix_strict")} chưa (có ${cvc4.mutants_kill_and_crash_same_pair} mutant vừa kill vừa crash trên cùng cặp)?`, "G3"],
  ["Chi", `grep (${vi(T3.grep.pairs)} cặp, ${T3.grep.killed} bị kill) và print_tokens2 (${vi(T3.print_tokens2.pairs)} · ${T3.print_tokens2.mut} · ${T3.print_tokens2.killed}, tỉ lệ mutant chạy tới) lấy từ đâu?`, "G5"],
  ["Chi", "LOC đo bằng công cụ gì, đếm thư mục nào? Đo lại DuckDB.", "G13"],
  ["Chi", "Gửi báo cáo audit của 12 gói; số cặp bị loại theo từng MR; giấy phép của dữ liệu trên Zenodo.", "G12, G15, G16"],
  ["Nhóm 2", "Thực nghiệm dùng những gói nào? Có bỏ cặp SAE khi tính mutation score không? Đáp án là kill_matrix_strict (bỏ ô crash và timeout) và mutation score tính trên mutant được chạy tới phải không?", "G1, G7, G8"],
  ["Trang", `Bản III-E trên nhánh nhom1/5-mutants-and-kills: có đồng ý giữ hai ý (chạy lại ô kill của SQLite không dùng fork-server; mutant tối thiểu) ở III-C hoặc Mục VI-B, và đổi số DuckDB từ ${TR.dk} và ${TR.dkPct} sang ${dkStrict} và ${pct(dkOnly / dk)} theo ${c("kill_matrix_strict")} không?`, "G1, G8"],
] });

// appendices
add({ t: "h2", text: "Phụ lục A. Tin nhắn gửi nhóm (chép được ngay)" });
add({ t: "info", title: "Tin nhắn", lines: [
  "Chào cả nhóm, mình đã soát Mục III (Bộ dữ liệu MTEval) trong bản PDF 06/12 và sửa theo dữ liệu trong repo. Gửi kèm: file góp ý, PDF cả bài có Mục III mới, và thư mục LaTeX để thay vào repo.",
  `Chỗ sửa chính: số ô chạy lại khớp là ${vi(stabAgree)}/${vi(stabCells)} (không phải 2.185/2.200). CVC4 từ 29/11 có ${vi(cvm[0])} mutant, ${cvc4.killed_valid} bị kill (không còn 125 và 0). Z3 là mẫu ${vi(z3m[0])} trong ${vi(z3m[1])} mutant. grep giữ ${vi(grepm[0])} mutant trên dòng được phủ (trong ${vi(grepm[1])}). DuckDB theo kill_matrix_strict còn ${dkStrict} mutant bị kill, tỉ lệ kill nhờ crash/timeout là ${pct(dkOnly / dk)} (Mục VI-B ghi đúng). Kill trên cặp SAE là báo động giả, nên cặp SAE chỉ dùng cho cách đo dựa trên độ phủ.`,
  "Cần mọi người trả lời:",
  "Phương: bài viết 12 hệ thống hay 5 gói v1-preview? Tóm tắt, Giới thiệu, Bảng I và Mục IV đến VII đang viết 5.",
  "Chi: xác nhận các số tô đỏ ở Bảng III (Z3, CVC4, grep, print_tokens2, LOC DuckDB), công cụ đo LOC, báo cáo audit 12 gói, giấy phép dữ liệu.",
  "Nhóm 2: thực nghiệm dùng gói nào; có bỏ cặp SAE khi tính mutation score không.",
  `Trang: bản III-E trên nhánh nhom1/5-mutants-and-kills có hai ý bản 06/12 chưa có (chạy lại ô kill của SQLite không dùng fork-server; mutant tối thiểu), mình đề xuất giữ ở III-C hoặc Mục VI-B. Số DuckDB trên nhánh (${TR.dk}, ${TR.dkPct}) chỉ bỏ ô crash; theo kill_matrix_strict là ${dkStrict} và ${pct(dkOnly / dk)}. Trang thấy được không?`,
] });

add({ t: "h2", text: "Phụ lục B. Cách dùng các file đã sửa" });
add({ t: "bullets", items: [
  `${c("MTEval_main_sua_Muc_III_06-12-2026.pdf")}: cả bài, Mục III mới, bật ghi chú như bản 06/12 (số chưa kiểm chứng màu đỏ, TODO hiện ra). Các mục khác giữ nguyên chữ của nhánh main; bài dài ${REVP.length} trang thay vì ${ORIGP.length} vì bản này dựng bằng XeTeX nên bảng và hình xếp chỗ khác.`,
  `${c("Muc_III_sua_LaTeX_06-12-2026")}: các file thay vào ${c("paper/draft/arxiv-short")}; đọc ${c("README.txt")} trong thư mục. Xóa ${c("2-construction.tex")}, ${c("4-trace-collection.tex")}, ${c("7-extensibility-license.tex")} (nội dung đã gộp).`,
  `Hình 1 là PDF vector, nên ${c("main.tex")} không cần gói tikz; nguồn TikZ là ${c("figures/fig1-overview-src.tex")} (biên dịch bằng xelatex vì dùng fontspec).`,
  `Nối ${c("references_them.bib")} vào ${c("references.bib")}, trừ khi bản LaTeX của nhóm đã có [33] đến [35] dưới khóa khác.`,
  "Đầu mỗi file .tex có ghi chú: chỗ đã sửa, mục góp ý tương ứng, nguồn số liệu.",
] });

add({ t: "h2", text: "Phụ lục C. Nội dung đã bỏ hoặc chuyển khỏi Mục III" });
add({ t: "p", text: "Để thêm các ý ở G6, G7, G9 đến G12 mà không dài hơn bản 06/12, bản sửa bỏ hoặc đổi các chỗ sau. Các số của bản 06/12 đều được giữ hoặc sửa, không số nào bị bỏ mà không thay." });
add({ t: "table", head: ["Bản 06/12", "Bản sửa", "Lý do"], widths: [42, 30, 28], rows: [
  [curJ("Không tập hệ thống", "nào đại diện được cho mọi phần mềm, nhưng 12 hệ thống ở đây trải từ 135 đến khoảng 508 nghìn dòng mã") + " …", "Bỏ.", "Bảng III đã có LOC; ý “không đại diện” nên ở Mục VI-B."],
  [cur("xử lý văn bản (mẫu tìm kiếm và văn bản), lập lịch (chuỗi lệnh trên hàng đợi tiến trình), tính toán số (bảng số)"), "Bỏ phần trong ngoặc của ba thể loại này.", "Độ dài; tên thể loại đã rõ."],
  [cur("rồi so hợp các kết quả với kết quả gốc"), "Bỏ.", "Độ dài; [3] đã mô tả TLP."],
  [cur("phần lớn là cặp SAE"), "Bỏ.", "Không kiểm chứng được (G15)."],
  [cur("CVC4 chỉ có 125 mutant trong trình điều khiển dòng lệnh"), "Bỏ; số mới ở Bảng III.", "Đã cũ (G3)."],
  [cur("(với grep và Z3, mutant trên dòng không cặp nào chạy qua được ghi là không bị kill)"), "Bỏ; cách chọn ghi ở chú thích Bảng III.", "Sai với grep và Z3 (G4, G5)."],
  [cur("13.467 mutant"), now("kill matrix của 83 đến 2.000 mutant mỗi gói"), "G14."],
  [cur("Mỗi gói gồm các cặp kèm nhãn MR (pairs.json, mr_spec.json)"), now("Ngoài các file ở Hình 1"), "Hình 1 đã ghi tên file của từng bước."],
  [cur("hai trường deviations và limitations"), now("giới hạn đã biết và chỗ lệch so với bài gốc"), "Độ dài; bỏ tên trường."],
  [cur("Thêm hệ thống là đóng gói theo định dạng này"), now("Hệ thống mới dùng cùng định dạng"), "Cùng ý, ngắn hơn."],
  ["Hình 1, bước 1: “MR đã công bố”", "“mr_spec.json”", "Mọi bước ghi tên file đầu ra."],
] });

need(BAD.length === 0, ["quotes that do not match:", ...BAD].join(String.fromCharCode(10)));
writeDoc({ title: "Góp ý Mục III: Bộ dữ liệu MTEval", shortTitle: "Góp ý Mục III MTEval · 06/12/2026",
  description: "Góp ý và bản sửa Mục III (Nhóm 1) của bài MTEval, bản PDF 06/12/2026", blocks, outPath: OUT })
  .then((p) => console.log("written", p))
  .catch((e) => { console.error(e); process.exit(1); });
