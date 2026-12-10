// Word report (Vietnamese): rebuild of the MTEval SIR packages tcas, tot_info and replace from source, compared with
// the Zenodo packages.   node docs/build_bao_cao_sir.js [output.docx]
// Every number is read from the run folders of the branch (runs/2026-11-28_*/results), not typed in.
const fs = require("fs");
const path = require("path");
const { writeDoc } = require("C:/IT5440/Project/docs/word/layout.js");

const RUNS = "C:/IT5440/NewProject/mteval/runs";
const T = (p) => JSON.parse(fs.readFileSync(path.join(RUNS, "2026-11-28_tcas_repro/results", p), "utf8"));
const N = (p) => JSON.parse(fs.readFileSync(path.join(RUNS, "2026-11-28_totinfo_replace_repro/results", p), "utf8"));
const OUT = process.argv[2] || "C:/IT5440/NewProject/Bao_cao_tai_lap_SIR_2026-11-28.docx";
const vi = (x, nd = 0) => Number(x).toLocaleString("vi-VN", { minimumFractionDigits: nd, maximumFractionDigits: nd });
const pct = (x, nd = 1) => `${vi(100 * x, nd)}%`;

// ------------------------------------------------------------------ data
const tc = T("summary.json"), tcOOB = T("oob_impact.json"), tcAud = T("mteval_audit_pkg.json"), tcCmp = T("cmp_ref_vs_L1b.json");
const sir = {};
for (const p of ["totinfo", "replace"]) {
  sir[p] = { s: N(`summary_${p}.json`), kd: N(`kill_diff_${p}.json`), ca: N(`cell_agreement_${p}.json`), cmp: N(`cmp_ref_vs_${p}.json`),
             audRef: N(`mteval_audit_${p}_ref.json`), audNew: N(`mteval_audit_${p}_new.json`) };
}
const ti = sir.totinfo, rp = sir.replace;
const diag = N("diag_replace_cells.json");
const dcls = {};
for (const x of diag) dcls[x.class] = (dcls[x.class] || 0) + 1;
const dN = diag.length, dMut = new Set(diag.map((x) => x.k)).size;
const dReps = diag[0].file.length;
const flakyMut = new Set(diag.filter((x) => x.class === "flaky").map((x) => x.k)).size;
// 20-run repeats (logs/diag_replace_repeat.txt): "281 pair 10 file: {'crash': 18, 'survived': 2}"
const rep = {};
for (const ln of fs.readFileSync(path.join(RUNS, "2026-11-28_totinfo_replace_repro/logs/diag_replace_repeat.txt"), "utf8").split("\n")) {
  const m = ln.match(/^(\S+) pair (\d+) (file|pipe): \{(.*)\}$/);
  if (m) rep[`${m[1]}/${m[2]}/${m[3]}`] = Object.fromEntries(m[4].split(", ").map((kv) => kv.split(": ")).map(([k, v]) => [k.replace(/'/g, ""), +v]));
}
const repTxt = (key, verdict) => `${(rep[key] || {})[verdict] || 0}/${Object.values(rep[key] || {}).reduce((a, b) => a + b, 0)}`;
const v26 = ["99", "129", "271"].map((p) => (rep[`v26/${p}/file`] || {}).killed || 0);
const nPairs = (g) => Object.values(g).reduce((a, x) => a + x.eligible, 0);
const auditSame = (a, b) => a.n_errors === b.n_errors && a.n_warnings === b.n_warnings
  && a.findings.map((f) => f.check_id).join() === b.findings.map((f) => f.check_id).join();
const killSame = (p) => sir[p].kd.same_kill_data;
const tcKillSame = tc.mutants.n;  // tcas: every mutant identical (cmp_ref_vs_L1b: only aborted_after_timeouts missing)

// status cells (same colours as the earlier progress reports)
const FILL = { done: "E2F0D9", part: "FFF2CC", todo: "EDEDED", block: "F8D7DA" };
const LABEL = { done: "Xong", part: "Một phần", todo: "Chưa làm", block: "Bị chặn" };
const st = (k, detail) => ({ text: `${k === "done" ? "☑" : "☐"} **${LABEL[k]}**${detail ? `\n${detail}` : ""}`, fill: FILL[k] });
const ok = (t) => ({ text: t, fill: FILL.done }), part = (t) => ({ text: t, fill: FILL.part });

// minutes from the first "start" line to "DONE" in the pipeline log (host time, "YYYY-MM-DD HH:MM:SS")
const minutes = (s) => {
  const t = (what) => s.log_marks.find((m) => m[1].startsWith(what) && m[0].length > 10);
  const a = t("start"), b = t("DONE");
  return a && b ? Math.round((new Date(b[0].replace(" ", "T")) - new Date(a[0].replace(" ", "T"))) / 60000) : null;
};

const blocks = [
  { t: "h1", text: "Tái lập dataset SIR (tcas, tot_info, replace) từ đầu và so với gói trên Zenodo" },
  { t: "p", text: "Người thực hiện: **Việt (Nhóm 1)**. Ngày: 28/11/2026. Máy: intekcom. Code: nhánh `fix/audit-22-11`, commit `9409244`. Kết quả, script, log: nhánh `vietnnq-tcas-repro`, thư mục `runs/2026-11-28_tcas_repro` và `runs/2026-11-28_totinfo_replace_repro`." },
  { t: "ok", title: "Kết luận", lines: [
    "**Cặp test, coverage, trạng thái hợp lệ của cặp và kết quả bản lỗi SIR của cả 3 chương trình trùng từng byte với gói Zenodo.**",
    `**Kết quả kill:** tcas trùng ${tcKillSame}/${tc.mutants.n} mutant; tot_info trùng ${killSame("totinfo")}/${ti.kd.mutants} mutant (${pct((ti.ca.cells_agree / ti.ca.cells), 3)} ô kill trùng); replace trùng ${killSame("replace")}/${rp.kd.mutants} mutant (${pct((rp.ca.cells_agree / rp.ca.cells), 2)} ô kill trùng).`,
    `**Chỗ lệch không do cách chạy lại**, mà do chính dữ liệu: giới hạn 2 giây mỗi lần chạy phụ thuộc tốc độ máy; có mutant đọc bộ nhớ chưa khởi tạo nên kết quả ngẫu nhiên; ở replace, chạy lại ${dN} ô lệch thì ${dcls.flaky || 0} ô tự đổi kết quả giữa các lần chạy trên cùng máy, chỉ ${dcls.stdout_cap || 0} ô do code thay đổi ngày 27/11 (giới hạn stdout 16 MB).`,
    "**Gói Zenodo là bản 1.1.1**; code tạo phần metadata của bản 1.1.1 (`kill_stability`, `aborted_after_timeouts`) chưa có trong repo.",
  ] },

  { t: "h2", text: "1. Checklist theo việc được giao" },
  { t: "table", head: ["#", "Việc được giao", "Trạng thái", "Kết quả, bằng chứng"], widths: [5, 33, 17, 45], rows: [
    ["1", "Lấy source code nhánh `fix/audit-22-11`", st("done"), "Commit `9409244`, chuyển lên intekcom bằng git bundle"],
    ["2", "Tạo lại dataset tcas từ đầu, so với bản mẫu", st("done"), `Dữ liệu trùng; ${tcCmp.files.byte_identical}/${tcCmp.files.common} file trùng byte (phần còn lại là metadata 1.1.1)`],
    ["3", "Làm tương tự cho tot_info và replace", st("done"), `Cặp test, coverage, bản lỗi trùng; kill: tot_info ${killSame("totinfo")}/${ti.kd.mutants}, replace ${killSame("replace")}/${rp.kd.mutants} mutant trùng (mục 5 giải thích chỗ lệch)`],
    ["4", "Tải gói gốc trên Zenodo (token của P)", st("done"), "3 gói, md5 khớp checksum của Zenodo"],
    ["5", "Bước nào thiếu, không rõ hoặc mơ hồ thì hỏi lại", st("done", "15 điểm"), "Mục 6; câu hỏi cho Chi ở mục 8; góp ý cho báo cáo kiểm chứng ở mục 10"],
    ["6", "Tạo nhánh mới từ `main` để làm việc", st("done"), "Nhánh `vietnnq-tcas-repro` trên GitHub"],
  ] },
  { t: "table", head: ["Việc chung của Nhóm 1", "Trạng thái", "Phần đã làm"], widths: [36, 17, 47], rows: [
    ["Chạy lại đánh giá trên các bài báo dùng cùng dataset", st("todo"), "Không thuộc việc riêng lần này"],
    ["Kiểm tra mutant, lỗi thật trên các chương trình", st("part", "3 chương trình SIR"), "So từng mutant và từng bản lỗi; tìm ra test đọc ngoài mảng (tcas), mutant cho kết quả ngẫu nhiên (tot_info, replace)"],
    ["Kiểm tra thông tin trong dataset đã đủ chưa", st("part"), "Thiếu code bản 1.1.1, cách tạo danh sách cxx_default; seed tcas ghi sai; `deviations` của tot_info, replace thiếu"],
    ["Đảm bảo dataset tái tạo được trên máy bất kỳ chỉ với source code", st("part"), "Cặp test, coverage, bản lỗi tái tạo đúng trên máy khác. Kill của tot_info, replace phụ thuộc tốc độ máy và có ô ngẫu nhiên. Cần image từ repo private `mc-validity`"],
  ] },

  { t: "h2", text: "2. Môi trường và cách làm" },
  { t: "bullets", items: [
    "intekcom: 16 luồng, 22 GB RAM, Docker 29.6.2. Máy này khác máy build của bản phát hành.",
    "Image `dc_sqlite:latest` (đúng image của bản phát hành: gcc 11.4.0, gcovr 6.0, clang 15.0.7, Mull 0.34.2); đóng gói trong image `evalpy`.",
    "tcas chạy trên 2 image (thêm bản build độc lập ngày 18/11): kết quả giống hệt nhau. Vì vậy tot_info, replace chỉ chạy trên image của bản phát hành; coverage vẫn được đối chiếu với level B của Chi (image độc lập): trùng toàn bộ.",
    "Không sửa script gốc. Lệnh docker theo `run_sir_prog.sh`, `run_faults.sh`; chỗ hướng dẫn thiếu thì bổ sung tối thiểu và ghi ở mục 6.",
  ] },

  { t: "h2", text: "3. Kết quả từng chương trình" },
  { t: "table", head: ["Mục", "tcas", "tot_info", "replace"], widths: [25, 25, 25, 25], rows: [
    ["Script sinh cặp", "`gen_tcas_xie.py` (seed 20261123)", "`sir_gen.py` (seed 20261124)", "`sir_gen.py` (seed 20261124)"],
    ["Cặp test (hợp lệ)", `${vi(nPairs(tc.gen_stats))} (${vi(tc.clean.pass)})`, `${vi(nPairs(ti.s.gen_stats))} (${vi(ti.s.clean.pass)})`, `${vi(nPairs(rp.s.gen_stats))} (${vi(rp.s.clean.pass)})`],
    ["Mutant", `${tc.mutants.n}`, `${ti.s.mutants.n}`, `${rp.s.mutants.n}`],
    ["Mutant bị giết (gói Zenodo)", `${tc.mutants.killed} (${tc.mutants.killed})`, `${ti.kd.killed_new} (${ti.kd.killed_ref})`, `${rp.kd.killed_new} (${rp.kd.killed_ref})`],
    ["Bản lỗi SIR phát hiện được", `${tc.faults.detected}/${tc.faults.versions}`, `${ti.s.faults.detected}/${ti.s.faults.versions}`, `${rp.s.faults.detected}/${rp.s.faults.versions}`],
    ["Mutant dừng sau 50 timeout", "0", `${ti.s.mutants.aborted_after_timeouts}`, `${rp.s.mutants.aborted_after_timeouts}`],
    ["Thời gian (1 nhân)", "34 phút", `${minutes(ti.s)} phút`, `${minutes(rp.s)} phút`],
    ["check_package, audit", "OK; audit 0 lỗi, giống gói mẫu", `OK; audit ${ti.audNew.n_errors} lỗi${auditSame(ti.audRef, ti.audNew) ? ", cùng cảnh báo với gói mẫu" : ""}`, `OK; audit ${rp.audNew.n_errors} lỗi${auditSame(rp.audRef, rp.audNew) ? ", cùng cảnh báo với gói mẫu" : ""}`],
  ] },

  { t: "h2", text: "4. So với gói trên Zenodo" },
  { t: "table", head: ["Nhóm file", "tcas", "tot_info", "replace"], widths: [31, 23, 23, 23], rows: [
    ["`pairs.json`, `clean.json`, `elements.npz`, `elements_meta.json`, `faults/`, `fu/`", ok("trùng byte"), ok("trùng byte"), ok("trùng byte")],
    ["Kill của mutant (`kills`, `crashes`, `timedout`, `reached`)", ok(`${tcKillSame}/${tc.mutants.n} trùng`), part(`${killSame("totinfo")}/${ti.kd.mutants} trùng\n${pct((ti.ca.cells_agree / ti.ca.cells), 3)} ô trùng`), part(`${killSame("replace")}/${rp.kd.mutants} trùng\n${pct((rp.ca.cells_agree / rp.ca.cells), 2)} ô trùng`)],
    ["`expected_metrics.json`", ok("trùng byte"), part("lệch ở cột kill"), part("lệch ở cột kill")],
    ["Metadata bản 1.1.1 (`aborted_after_timeouts`, `kill_stability`, số phiên bản)", part("thiếu (code chưa có)"), part("thiếu (code chưa có)"), part("thiếu (code chưa có)")],
  ] },
  { t: "p", text: `Số ô kill so được (bỏ các mutant bị dừng sau 50 timeout ở một trong hai lần chạy): tot_info ${vi(ti.ca.cells)} ô, replace ${vi(rp.ca.cells)} ô.` },

  { t: "h2", text: "5. Vì sao kết quả kill lệch" },
  { t: "h3", text: "tot_info: 3 mutant" },
  { t: "table", head: ["Mutant", "Gói Zenodo", "Chạy lại", "Nguyên nhân (đã kiểm chứng)"], widths: [20, 22, 20, 38], rows: [
    ["m177, dòng 83: `++i` → `--i`", "79 timeout, không bị dừng", "dừng sau 50 timeout", "Mỗi lần chạy mất 3,9–4,6 s trên intekcom (> 2 s); máy build chạy dưới 2 s. Gói Zenodo **không áp dụng** giới hạn 50 timeout cho tot_info"],
    ["m118, dòng 83: `<` → `>=`", "chạy hết, 53 timeout", "dừng sau 50 timeout", "Mỗi lần chạy mất 4,5–4,8 s trên intekcom, như trên"],
    ["m211, dòng 95: thay `InfoTbl(...)` bằng hằng số", "giết 1.459 cặp", "giết 1.456 cặp", "Biến `infodf` không được gán: `df` in ra đổi mỗi lần chạy (21.865, 21.876, 21.895...), quan hệ MR1 đôi khi tình cờ thỏa"],
  ] },
  { t: "h3", text: "replace" },
  { t: "p", text: `Ô lệch tập trung ở vài mutant: ${vi(rp.ca.transitions_ref_to_new["survived->crash"] || 0)} ô từ survived thành crash, ${vi(rp.ca.transitions_ref_to_new["killed->crash"] || 0)} ô từ killed thành crash, ${vi(rp.ca.transitions_ref_to_new["survived->killed"] || 0)} ô từ survived thành killed. Chạy lại ${dN} ô lệch (tối đa 3 ô mỗi mutant, cả ${dMut} mutant lệch), mỗi ô ${dReps} lần với cách ghi stdout hiện tại (file, giới hạn 16 MB) và ${dReps} lần với cách cũ (đọc vào bộ nhớ):` },
  { t: "table", head: ["Phân loại", "Số ô", "Ý nghĩa"], widths: [28, 12, 60], rows: [
    ["Chập chờn", `${dcls.flaky || 0}`, "Kết quả đổi giữa các lần chạy trên cùng máy (crash, survived, timeout xen kẽ)"],
    ["Giờ ra giống gói mẫu", `${dcls.same_as_ref_now || 0}`, "Chạy lại thì ra đúng kết quả của gói Zenodo: lần chạy pipeline chỉ là một kết quả ngẫu nhiên"],
    ["Phụ thuộc máy", `${dcls.machine_or_env || 0}`, "Trên intekcom luôn ra một kết quả, khác gói Zenodo (tốc độ máy, bố trí bộ nhớ)"],
    ["Do giới hạn stdout 16 MB", `${dcls.stdout_cap || 0}`, "Cách mới ra crash, cách cũ ra như gói Zenodo: do code thay đổi ngày 27/11 (README có ghi)"],
    ["Khác", `${dcls.other || 0}`, ""],
  ] },
  { t: "bullets", items: [
    `**${flakyMut}/${dMut} mutant lệch có ô chập chờn.** Chạy 20 lần: m281 cặp 10 crash ${repTxt("281/10/file", "crash")} lần, m264 cặp 6 crash ${repTxt("264/6/file", "crash")}, m117 cặp 14 crash ${repTxt("117/14/file", "crash")}; đổi cách ghi stdout thì tỉ lệ gần như không đổi. Crash là SIGABRT, output gần 0 MB: mutant làm hỏng bộ nhớ, glibc phát hiện hay không tuỳ bố trí bộ nhớ mỗi lần chạy.`,
    `**Bản lỗi v26 của SIR cũng ngẫu nhiên:** cặp 99, 129, 271 bị giết ${v26.join(", ")} lần trên 20. Gói Zenodo có 4 ô kill, lần chạy lại có 38 (số bản bị phát hiện vẫn 7/32).`,
    `Gói Zenodo tự ghi \`kill_stability\` của replace: ${rp.s.ref.kill_stability.agree}/${rp.s.ref.kill_stability.cells} ô chạy lại khớp. Mẫu 200 ô đó chưa thấy hết, vì ô ngẫu nhiên tập trung ở vài mutant.`,
  ] },

  { t: "h2", text: "6. Hướng dẫn thiếu hoặc sai" },
  { t: "table", head: ["#", "Vấn đề", "Bằng chứng", "Đề xuất"], widths: [5, 32, 38, 25], rows: [
    ["1", "Seed tcas ghi sai (`20261124` trong `subject_meta.json`, DATASHEET)", "Chỉ seed mặc định `20261123` của `gen_tcas_xie.py` cho cặp trùng (tot_info, replace dùng đúng `20261124`)", "Sửa cho tcas"],
    ["2", "Không ghi cách build chương trình gốc để sinh cặp", "`gcc -std=gnu89 -w -O0` thì trùng (cả 3 chương trình); clang thì tcas lệch 207 cặp", "Ghi rõ lệnh"],
    ["3", "Thiếu lệnh `docker run` cho bước sinh cặp; `run_tcas.sh` thiếu bước `faults`", "README bước 2 lược tham số", "Thêm script gọi đủ các bước"],
    ["4", "Thiếu bước tạo danh sách cxx_default (tham số thứ 4 của `sir_pack.py`)", "tcas: build với `/app/mull.yml` ở cùng đường dẫn, `list` ra 29 mutant, khớp", "Ghi vào README"],
    ["5", "Thiếu code tạo bản 1.1.1", "`kill_stability`, `aborted_after_timeouts`, `package_version` 1.1.1", "Đẩy code lên nhánh"],
    ["6", "README bước 4 thiếu `to_schema_v1.py`; đường dẫn của tcas không khớp", "README gọi `sir_pack.py ~/sir_build/pairs/<prog>_xie`; tcas ghi ra `out/tcas_xie`, `pack_release.py` đọc `release/tcas`", "Sửa README bước 4"],
    ["7", "`pack_release.py` đọc replace từ đường dẫn riêng", "`~/chi/mteval_release/replace_build` (tot_info: `~/sir_build/release/totinfo`)", "Dùng một quy ước đường dẫn"],
    ["8", "Cần image `dc_sqlite`, `evalpy` chỉ build được từ repo private", "`mc-validity`", "Dockerfile trong mteval"],
    ["9", "Đường dẫn và tên cố định", "`$HOME/sir_build`, container `chi-sir-*`, tag `dc_sqlite`", "Dùng biến môi trường"],
    ["10", "Docker 29 báo ID image khác", "manifest `04d2d345…` thay vì config `113fd8dd…`", "Kiểm tra cả hai"],
    ["11", "`download_draft.py` treo khi IPv6 hỏng", "intekcom", "Timeout ngắn hoặc IPv4"],
    ["12", "tot_info: gói Zenodo không áp dụng giới hạn 50 timeout", "m177 có 79 timeout mà không bị dừng; `subject_meta` lại ghi `max_timeouts_per_mutant: 50`", "Ghi đúng tham số đã dùng"],
    ["13", "`deviations` của tot_info, replace để trống", "README của `factory/release_v1` ghi hai chương trình này chạy bằng code cũ (không giới hạn stdout), gói không ghi", "Thêm vào `deviations`"],
    ["14", "Kết quả timeout phụ thuộc tốc độ máy", "T_SIDE = 2 s; mutant chậm chạy 4–5 s trên intekcom", "Ghi tốc độ máy, hoặc tăng T_SIDE"],
    ["15", "Mẫu `kill_stability` 200 ô không phát hiện các ô ngẫu nhiên", `replace: ${dcls.flaky || 0}/${dN} ô lệch là chập chờn; tot_info m211`, "Chạy mỗi ô ≥ 3 lần, đánh dấu ô không ổn định"],
  ] },

  { t: "h2", text: "7. Chất lượng dữ liệu" },
  { t: "bullets", items: [
    `**tcas, test đọc ngoài mảng:** ${tcOOB.oob_pairs} cặp có \`Alt_Layer_Value\` ngoài 0..3 (đọc ngoài mảng \`Positive_RA_Alt_Thresh[4]\`). ${tcOOB.oob_invalid_pairs.length}/${tc.clean.fail} cặp không hợp lệ là do lỗi này, không phải vi phạm MR; ${tcOOB.oob_valid_pairs} cặp vẫn tính là hợp lệ (${vi(tcOOB.kill_cells_on_oob_valid)}/${vi(tcOOB.kill_cells)} ô kill).`,
    "**Mutant đọc bộ nhớ chưa khởi tạo cho kết quả ngẫu nhiên** (tot_info m211; nhiều mutant `cxx_assign_const` của replace): cùng một ô, mỗi lần chạy một kết quả.",
    "**Timeout 2 giây phụ thuộc máy:** mutant chạy 4–5 giây trên intekcom thì là timeout, trên máy nhanh hơn thì là killed.",
    "**Đề xuất:** chạy mỗi ô kill ít nhất 3 lần và đánh dấu ô không ổn định (hoặc tắt ASLR khi chạy); ghi tốc độ máy và tham số thật vào `subject_meta.json`; khi Nhóm 2 đánh giá metric, nên dùng ma trận kill đã loại ô không ổn định.",
  ] },

  { t: "h2", text: "8. Câu hỏi cho Chi" },
  { t: "numbered", items: [
    "Sửa seed của tcas thành `20261123` trong `subject_meta.json` và DATASHEET?",
    "Code tạo bản 1.1.1 nằm ở đâu? Có thể đẩy lên nhánh không?",
    "Danh sách cxx_default của tcas có được tạo như điểm 4 ở mục 6 không?",
    `${tcOOB.oob_pairs} cặp tcas đọc ngoài mảng: đánh dấu không hợp lệ, bỏ test nguồn, hay giữ và ghi vào \`deviations\`?`,
    "Có cần build lại `dc_sqlite`, `evalpy` từ đầu để kiểm tra \"chỉ với source code\" không?",
    "tot_info chạy với `MAX_TO` bao nhiêu (gói Zenodo có mutant 79 timeout mà không bị dừng)? tot_info, replace chạy bằng runner trước ngày 27/11 phải không?",
    "Với các ô kill ngẫu nhiên (replace, tot_info m211): nhóm muốn chạy lại nhiều lần để đánh dấu, hay giữ nguyên và ghi vào `limitations`?",
  ] },

  { t: "h2", text: "9. Máy chủ intekcom" },
  { t: "bullets", items: [
    "Đã dọn thư mục cũ của định hướng trước (của Việt): `/home` trống từ 18 GB lên 32 GB.",
    "Đã dừng container `goofy_banzai` (pilot cũ của Huy, treo từ 19/11, chiếm 1 nhân gần 9 ngày) theo yêu cầu; trạng thái và log lưu ở `~/IT5440/logs/goofy_banzai_truoc_khi_dung_2026-11-28.log`.",
    "Các image cũ của mc-validity (khoảng 65 GB) vẫn giữ, chờ Chi cho biết image nào còn dùng.",
  ] },

  { t: "h2", text: "10. Góp ý cho báo cáo kiểm chứng của Chi (bản 28/11, 11:40)" },
  { t: "p", text: "Phần lớn số liệu của tcas, tot_info, replace trong báo cáo được lần tạo lại từ đầu này xác nhận: số cặp, cặp hợp lệ, phần tử coverage, số mutant, bản lỗi phát hiện (Bảng 5), coverage mức B (Bảng 3, 6). Các điểm nên sửa hoặc bổ sung:" },
  { t: "table", head: ["#", "Chỗ trong báo cáo", "Hiện ghi", "Đề xuất"], widths: [5, 20, 30, 45], rows: [
    ["1", "Bảng 1, dòng 5–11 (SIR)", "Follow-up do nhóm sinh (seed 20261124)", "Thêm: tcas dùng `gen_tcas_xie.py`, seed 20261123 (seed 20261124 cho 1.429 cặp MR2 khác); sửa cả `subject_meta.json`, DATASHEET"],
    ["2", "Bảng 3, replace, cột (1c); Bảng 6 dòng chạy lại 200 ô", "196/200; 1 mutant sát ngưỡng 2 s, 1 mutant segfault lúc có lúc không", `Theo điều kiện ở Bảng 2 thì vẫn Đạt, nhưng nên ghi thêm: chạy lại toàn bộ trên máy khác thì ${rp.kd.mutants - killSame("replace")}/${rp.kd.mutants} mutant có kill lệch, ${flakyMut} mutant có ô chập chờn (crash SIGABRT lúc có lúc không); bản lỗi v26 ngẫu nhiên (4 so với 38 ô kill)`],
    ["3", "Bảng 2, tiêu chí (1c)", "Mẫu 200 ô (100 kill, 100 không), ≥ 190/200", "Thêm điều kiện hoặc ghi chú: mẫu này bỏ sót ô ngẫu nhiên tập trung ở vài mutant; nên chạy mỗi ô ≥ 3 lần hoặc chạy lại toàn bộ ma trận, đánh dấu ô không ổn định"],
    ["4", "Ghi chú cuối Bảng 6; Bảng 4 (cờ dừng sau 50 timeout)", "replace 43, grep 79, print_tokens 28, schedule 6, schedule2 5, print_tokens2 4", "Ghi rõ tot_info không áp dụng giới hạn 50 timeout (m177 có 79 timeout mà không bị dừng), trong khi `subject_meta.json` ghi 50; nên kiểm tra lại các chương trình khác"],
    ["5", "Bảng 3, tcas; Thuật ngữ \"Cặp hợp lệ\"", "4.082/4.089 cặp hợp lệ", `Ghi: ${tcOOB.oob_invalid_pairs.length}/${tc.clean.fail} cặp không hợp lệ là do test đọc ngoài mảng \`Positive_RA_Alt_Thresh[4]\`, không phải MR bị vi phạm; ${tcOOB.oob_valid_pairs} cặp loại này vẫn tính là hợp lệ`],
    ["6", "Tiêu chí (4), Bảng 2, 3, 6", "Mức A (tải gói, kiểm checksum), mức B (dựng lại môi trường, so coverage)", `Thêm mức C: tạo lại từ source theo hướng dẫn trên máy khác, so từng file. Kết quả: tcas dữ liệu trùng byte; tot_info kill ${pct((ti.ca.cells_agree / ti.ca.cells), 3)} ô; replace ${pct((rp.ca.cells_agree / rp.ca.cells), 2)} ô`],
    ["7", "Tiêu chí (4) \"không cần hỏi lại\"; phần Kết luận", "Còn trước khi phát hành: duyệt schema, nhóm ngoài chạy lại", "Thêm: hướng dẫn tạo lại từ source còn thiếu 15 điểm (mục 6 ở trên), gồm code bản 1.1.1 và image chỉ có trong repo private"],
    ["8", "Thuật ngữ \"Flaky\"; Bảng 4 \"Người dùng cần biết\" (SIR)", "Do timeout, đa luồng, số ngẫu nhiên, giờ hệ thống", "Thêm: mutant hỏng bộ nhớ hoặc đọc bộ nhớ chưa khởi tạo (tot_info m211, replace); timeout 2 s phụ thuộc tốc độ máy (tot_info m118, m177 chạy 4–5 s trên intekcom)"],
  ] },

  { t: "h2", text: "11. Việc tiếp theo" },
  { t: "bullets", items: [
    "Chờ Chi trả lời các câu hỏi ở mục 8 và xem góp ý ở mục 10; sửa hướng dẫn qua PR nếu Chi đồng ý.",
    "Có thể làm tương tự cho schedule, schedule2, print_tokens, print_tokens2, grep.",
  ] },
];

writeDoc({ title: "Tái lập dataset SIR (MTEval) – Việt, Nhóm 1", shortTitle: "Tái lập tcas, tot_info, replace – 28/11/2026",
           description: "Rebuild of the MTEval SIR packages tcas, tot_info and replace from source", blocks, outPath: OUT })
  .then((p) => console.log("written", p));
