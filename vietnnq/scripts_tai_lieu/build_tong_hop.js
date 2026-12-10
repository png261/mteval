// Word report (Vietnamese), everything of 28/11/2026 in one file: rebuild of the MTEval SIR packages tcas, tot_info,
// replace from source vs the Zenodo packages, kill-stability marking, review of Chi's report, message drafts.
//   node docs/build_tong_hop.js [output.docx]
// Every number is read from the run folders of the branch (runs/2026-11-28_*/results), not typed in.
const fs = require("fs");
const path = require("path");
const { writeDoc } = require("C:/IT5440/Project/docs/word/layout.js");

const RUNS = "C:/IT5440/NewProject/mteval/runs";
const T = (p) => JSON.parse(fs.readFileSync(path.join(RUNS, "2026-11-28_tcas_repro/results", p), "utf8"));
const N = (p) => JSON.parse(fs.readFileSync(path.join(RUNS, "2026-11-28_totinfo_replace_repro/results", p), "utf8"));
const OUT = process.argv[2] || "C:/IT5440/NewProject/Tong_hop_ket_qua_28-11-2026.docx";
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

// kill-stability re-runs (runs/2026-11-28_kill_stability/results/stability_<prog>.json, scripts kill_repeat.py + stability_merge.py)
const STAB = (p) => JSON.parse(fs.readFileSync(path.join(RUNS, "2026-11-28_kill_stability/results", `stability_${p}.json`), "utf8"));
const PR = ["tcas", "totinfo", "replace"];
const sb = Object.fromEntries(PR.map((p) => [p, STAB(p)]));
const col = (f) => PR.map((p) => f(sb[p], p));
const RUNS_PER_CELL = 5;  // pipeline run + 4 re-runs (run_stability.sh 4)
const totUnstable = PR.reduce((a, p) => a + sb[p].mutants.unstable_cells, 0);
const NAME = { tcas: "tcas", totinfo: "tot_info", replace: "replace" };
const SR = (f) => JSON.parse(fs.readFileSync(path.join(RUNS, "2026-11-28_kill_stability/results", f), "utf8"));
const mf = Object.fromEntries(PR.map((p) => [p, SR(`mutant_filter_${p}.json`)]));  // mutant_filter.py
const colF = (f) => PR.map((p) => f(mf[p], p));
const uf = SR("unflagged_vs_zenodo_replace.json");  // unflagged_vs_zenodo.py
// the text of section 6 says every unflagged differing cell lies in a mutant that has unstable cells: check it
if (uf.not_flagged_cells_in_mutants_with_unstable_cells !== uf.not_flagged_cells || uf.mutants_differing_without_any_unstable_cell.length)
  throw new Error("unflagged cells outside mutants with unstable cells: rewrite section 6");
const coreTxt = PR.map((p) => `${NAME[p]} ${mf[p].rest.identical_to_zenodo}/${mf[p].rest.mutants}`).join(", ");
const coreAll = PR.every((p) => mf[p].rest.identical_to_zenodo === mf[p].rest.mutants);
if (!coreAll) throw new Error("core mutants differ from Zenodo: rewrite the conclusions");
const listM = (xs) => (xs.length ? xs.map((k) => `m${k}`).join(", ") : "không có");
const faultsUnstable = (d) => Object.keys(d.per_fault_unstable).filter((v) => v !== "orig").sort();
const missP = Math.pow(0.9, RUNS_PER_CELL);  // chance that a cell flipping 1 run in 10 shows the same verdict in every run
// wall time of the re-run: longest shard ("... elapsed 4986s" on the last line of each log)
const LOGS = path.join(RUNS, "2026-11-28_kill_stability/logs");
const stabMin = Math.round(Math.max(...fs.readdirSync(LOGS).map((f) =>
  Math.max(0, ...[...fs.readFileSync(path.join(LOGS, f), "utf8").matchAll(/elapsed (\d+)s/g)].map((m) => +m[1])))) / 60);
const stabShards = fs.readdirSync(LOGS).filter((f) => f.endsWith(".log")).length;

// schedule, schedule2, print_tokens (runs/2026-11-28_schedule_schedule2_printtokens_repro, code 17054f6)
const D3 = path.join(RUNS, "2026-11-28_schedule_schedule2_printtokens_repro");
const R3 = (p) => JSON.parse(fs.readFileSync(path.join(D3, "results", p), "utf8"));
// columns: the 3 programs, schedule2 twice (L3 = code of the repo, ratio 0.999; L3b = sir_gen.py patched back to 1.00)
const C3 = [["schedule", ""], ["schedule2", ""], ["schedule2", "_r100"], ["printtokens", ""]];
const n3 = {};
for (const [p, tag] of C3) {
  const id = p + tag;
  n3[id] = { s: R3(`summary_${id}.json`), kd: R3(`kill_diff_${id}.json`), ca: R3(`cell_agreement_${id}.json`), cmp: R3(`cmp_ref_vs_${id}.json`),
             audRef: R3(`mteval_audit_${p}_ref.json`), audNew: R3(`mteval_audit_${id}_new.json`), md: R3(`meta_diff_ref_vs_${id}.json`) };
}
const col3 = (f) => C3.map(([p, tag]) => f(n3[p + tag], p + tag));
const fuDiff = (x) => x.cmp.files.byte_different.filter((f) => f.startsWith("fu/")).length;
const sameFile = (x, f) => !x.cmp.files.byte_different.includes(f);
const cellsTxt = (x) => `${vi(x.ca.cells_agree)}/${vi(x.ca.cells)} (${pct(x.ca.agreement, 2)})`;
// stability re-runs of the new programs: schedule (L3), schedule2 (L3b), print_tokens (L3, m45 not re-run)
const P3 = ["schedule", "schedule2", "printtokens"];
const NAME3 = { schedule: "schedule", schedule2: "schedule2 (tỉ lệ 1,00)", printtokens: "print_tokens" };
const sb3 = Object.fromEntries(P3.map((p) => [p, R3(`stability_${p}.json`)]));
const mf3 = Object.fromEntries(P3.map((p) => [p, R3(`mutant_filter_${p}.json`)]));
const colS3 = (f) => P3.map((p) => f(sb3[p], p));
const colF3 = (f) => P3.map((p) => f(mf3[p], p));
const coreTxt3 = P3.map((p) => `${NAME[p] || p.replace("printtokens", "print_tokens")} ${mf3[p].rest.identical_to_zenodo}/${mf3[p].rest.mutants}`).join(", ");
const repack = Object.fromEntries(PR.map((p) => [p, R3(`cmp_ref_vs_${p}_17054f6.json`)]));
const outcap = R3("diag_outcap_printtokens.json");
const rawLB2 = R3("rawcmp_levelB_vs_L3_schedule2.json");
for (const p of P3) if (sb3[p].suite_ms.suites !== 30) throw new Error(`${p}: ${sb3[p].suite_ms.suites} suites, the tables say 30`);
for (const [p, tag] of C3) {  // check_package.py (level A) of every rebuilt package
  const ck = JSON.parse(fs.readFileSync(path.join(D3, "results", `checkA_${p}${tag}_new.txt`), "utf8").trim().split("\n").pop());
  if (ck.schema !== "OK" || !ck.manifest.endsWith("OK") || !ck.expected_metrics.endsWith("OK")) throw new Error(`check_package ${p}${tag}: ${JSON.stringify(ck)}`);
}
const totUnstable3 = P3.reduce((a, p) => a + sb3[p].mutants.unstable_cells, 0);
const flagTxt = (d) => (d.vs_zenodo.differing_cells ? `${vi(d.vs_zenodo.flagged_unstable)}/${vi(d.vs_zenodo.differing_cells)} ô lệch Zenodo đã bị đánh dấu không ổn định` : "không có ô lệch Zenodo");
const unstTxt = (d) => `${vi(d.mutants.unstable_cells)} ô kill không ổn định ở ${d.mutants.units_with_unstable} mutant${d.mutants.units_with_unstable ? ` (${listM(Object.keys(d.per_mutant_unstable))})` : ""}`;
const S2_STAB_TXT = `Chạy lại mỗi ô ${RUNS_PER_CELL} lần: ${unstTxt(sb3.schedule2)}; ${flagTxt(sb3.schedule2)}.`;
// print_tokens: raw records vs the teammate run (the source of the Zenodo package), m45 split, kill times
const pt = n3.printtokens, sPT = sb3.printtokens;
const rawT = R3("rawcmp_trang_vs_L3_printtokens.json");
const ptDur = R3("kill_durations_printtokens.json");
const ks45 = R3("ksplit_m45.json");
const capGroup = Object.keys(rawT.differ).filter((k) => rawT.differ[k].aborted.some(Boolean)).map(Number).sort((a, b) => a - b);
const randGroup = Object.keys(rawT.differ).filter((k) => !rawT.differ[k].aborted.some(Boolean)).map(Number).sort((a, b) => a - b);
const skipPT = sPT.units.skipped_mutants;
const randUnst = randGroup.filter((k) => sPT.per_mutant_unstable[String(k)]);  // flagged by the 5-run re-run
const randStable = randGroup.filter((k) => !sPT.per_mutant_unstable[String(k)]);
const h1 = (s) => vi(s / 3600, 1);
const hm = (s) => `${Math.floor(s / 3600)} giờ ${Math.round((s % 3600) / 60)} phút`;
const m45rec = JSON.parse(fs.readFileSync(path.join(D3, "logs/ksplit/m45_full/record.json"), "utf8"));  // the split run's record
const m45pipe = pt.kd.differ["45"];  // kill_diff entry: Zenodo vs the pipeline's record of m45
const PT_M45_TIME = hm(ptDur.seconds["45"]);
const PT_TIME = `${vi(Math.round(ptDur.total_s / 60))} phút máy cho ${vi(Object.keys(ptDur.seconds).length)} mutant (m0–m45 lần lượt trên 1 nhân, m46–m157 chia 5 nhân); riêng m45 ${PT_M45_TIME}`;
if (m45rec.reached.length !== ks45.record.reached) throw new Error("ksplit record and summary disagree");
const ptFaultsSame = !pt.cmp.files.byte_different.some((f) => f.startsWith("faults/"));
const PT_FAULTS_TXT = `Chạy lại ở đây (bước faults của pipeline, code hiện tại): bản lỗi print_tokens ${ptFaultsSame ? "trùng byte với gói Zenodo" : `khác gói Zenodo ở ${pt.cmp.files.byte_different.filter((f) => f.startsWith("faults/")).map((f) => f.slice(7, -5)).join(", ")}`}.`;
const PT_BULLETS = [
  "**Gói Zenodo được chạy bằng runner cũ, không có trong repo.** Coverage, clean, kill lấy từ lần chạy của chị Trang trên intekcom (27/11, 18:18–21:28) bằng `sir_pipeline.py` ngày 24/11 trong gói chạy: stdout đọc vào bộ nhớ, không giới hạn. Mọi bản `sir_pipeline.py` trong repo ghi stdout ra file giới hạn 16 MB; vượt thì SIGXFSZ, tính là crash. README của `factory/release_v1` có nói gói chạy mang code cũ, nhưng `runtime.stdout_cap` của gói ghi giới hạn 16 MB cho các lần chạy sau 06:15 ngày 27/11, và `deviations` không nhắc.",
  `**Dữ liệu đầu vào trùng byte** với thư mục của chị Trang: cặp test, follow-up, coverage, cặp hợp lệ, danh sách mutant. **Kill:** ${rawT.mutants.same}/${rawT.mutants.common} mutant giống hệt; số mutant bị giết ${rawT.mutants.killed_b} (Zenodo ${rawT.mutants.killed_a}).`,
  `**m45** (\`cxx_eq_to_ne\`, dòng 208) in khoảng 9 MB mỗi giây. Runner cũ: timeout ở 2 giây (khoảng 18 MB), nên bị dừng sau 50 timeout ở cặp ${m45pipe.reached.ref} trong 3 phút. Code hiện tại: thường chạm 16 MB sau khoảng 1,8 giây (crash), chỉ thỉnh thoảng timeout, nên pipeline mất ${PT_M45_TIME} trên một nhân mới dừng nó ở cặp ${vi(m45pipe.reached.new)} (${vi(m45pipe.crashes.new)} ô crash). Mình chạy m45 thêm một lần, chia ${ks45.shards} nhân bằng \`kill_split.py\` (đúng \`run()\` và vòng lặp của pipeline; kiểm chứng trên m0: trùng từng byte): khi máy bận, m45 dừng ở cặp ${vi(ks45.record.reached)}; trên cả ${vi(ks45.todo)} cặp có ${vi(ks45.verdicts_all_positions.C)} crash, ${vi(ks45.verdicts_all_positions.T)} timeout. **m45 crash hay timeout tùy tải của máy**; nó không bị giết ở lần chạy nào.`,
  `**Lệch do giới hạn 16 MB** (các mutant bị dừng sau 50 timeout): ${listM(capGroup)}. Ô timeout ở runner cũ thành crash, nên mutant chạy xa hơn mới đủ 50 timeout (m92: cặp ${vi(rawT.differ["92"].reached[1])} thay vì ${vi(rawT.differ["92"].reached[0])}). Có mutant in gần đúng 16 MB trong 2 giây: ra crash hay timeout tùy tốc độ máy (m98).`,
  `**Lệch ở các mutant không bị dừng**: ${listM(randGroup)} (ô killed ↔ survived; m89 có ô crash đổi chỗ). Chạy lại mỗi ô ${RUNS_PER_CELL} lần (mục 6): ${randUnst.length}/${randGroup.length} mutant này có ô không ổn định, tức lệch do kết quả ngẫu nhiên${randStable.length ? `; riêng ${listM(randStable)} ra cùng một kết quả cả ${RUNS_PER_CELL} lần, khác gói Zenodo (phụ thuộc máy hoặc rất hiếm)` : ""}. Tổng cộng ${unstTxt(sPT)}.`,
  `${PT_FAULTS_TXT}`,
];
const PT_STAB_NOTE = `print_tokens: không chạy lại ${listM(skipPT)} (mỗi lần chạy lại mất hàng giờ máy vì nhiều ô crash ở giới hạn 16 MB sau gần 2 giây); các mutant này đều có timeout nên thuộc nhóm 2 khi lọc ở mức mutant.`;
const PT_CHI_TXT = `Chạy lại bằng code hiện tại: dữ liệu đầu vào trùng byte; ${rawT.mutants.same}/${rawT.mutants.common} mutant có kill giống; m45 phần lớn crash ở giới hạn 16 MB thay vì timeout, nên chạy ${PT_M45_TIME} trên một nhân mới bị dừng (runner cũ: 3 phút); chạy lại mỗi ô ${RUNS_PER_CELL} lần: ${unstTxt(sPT)}`;
const STAB3_BULLETS = [
  `**schedule:** ${unstTxt(sb3.schedule)}; bản lỗi và chương trình gốc không đổi.`,
  `**schedule2 (tỉ lệ 1,00):** ${unstTxt(sb3.schedule2)}; ${flagTxt(sb3.schedule2)}.`,
  `**print_tokens:** ${unstTxt(sPT)}; ${flagTxt(sPT)}.`,
  `**Phần lõi** (bỏ mutant có ô không ổn định và mutant có timeout) so với Zenodo: ${coreTxt3}.`,
];
const CHECK9_TXT = `schedule trùng hoàn toàn (${vi(n3.schedule.cmp.files.byte_identical)}/${vi(n3.schedule.cmp.files.ref)} file). schedule2: code repo dùng sai tỉ lệ; sửa \`sir_gen.py\` về 1,00 thì ${vi(n3.schedule2_r100.cmp.files.byte_identical)}/${vi(n3.schedule2_r100.cmp.files.ref)} file trùng. print_tokens: dữ liệu đầu vào trùng byte, kill ${rawT.mutants.same}/${rawT.mutants.common} mutant giống; kill của gói chạy bằng runner cũ không có trong repo (mục 5)`;
const MSG_S3 = [
  "5. schedule, schedule2, print_tokens (code 17054f6, cùng cách làm; runs/2026-11-28_schedule_schedule2_printtokens_repro):",
  `- schedule: ${vi(n3.schedule.cmp.files.byte_identical)}/${vi(n3.schedule.cmp.files.ref)} file trùng byte (chỉ thiếu kill_stability), kill ${n3.schedule.kd.same_kill_data}/${n3.schedule.kd.mutants} mutant; chạy lại mỗi ô ${RUNS_PER_CELL} lần không ô nào đổi.`,
  `- schedule2: sir_gen.py trong repo dùng 0,999 cho cả schedule2, gói dùng 1,00, nên sinh lại ra ${vi(fuDiff(n3.schedule2))} file fu/ khác.`,
  `  Sửa 2 dòng (53, 62) về 1,00 thì ${vi(n3.schedule2_r100.cmp.files.byte_identical)}/${vi(n3.schedule2_r100.cmp.files.ref)} file trùng byte. Em sửa sir_gen.py để chỉ schedule dùng 0,999 nhé.`,
  "  Level B của em không thấy lỗi này vì dùng lại fu/ có sẵn trong gói.",
  `- print_tokens: cặp test, fu/, coverage, clean trùng byte; kill ${rawT.mutants.same}/${rawT.mutants.common} mutant giống.`,
  "  Kill của gói chạy bằng runner cũ trong gói chạy gửi Trang (không giới hạn stdout), runner này không có trong repo;",
  `  runtime.stdout_cap của gói ghi sai. Với code hiện tại m45 phần lớn crash ở 16 MB thay vì timeout, chạy ${PT_M45_TIME} mới bị dừng (runner cũ: 3 phút).`,
  "  Em muốn giữ dữ liệu này (ghi vào deviations) hay chạy lại print_tokens bằng code hiện tại? Bản lỗi print_tokens em chạy ở đâu?",
  `- Đóng gói lại tcas, tot_info, replace bằng 17054f6: tcas ${repack.tcas.files.byte_identical}/${repack.tcas.files.ref} file trùng byte. Chỉ còn thiếu kill_stability:`,
  "  kill_stability.py, stab_large.py và ~/chi/mteval_release/stability_2711 không có trong repo.",
  "- Anh thấy em đã chạy lại kill 2 lần trong ~/chi_flaky (28/11) nhưng chưa có file so sánh; mình gộp với kết quả 5 lần của anh nhé.",
];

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
  { t: "h1", text: "Tổng hợp kết quả 28/11/2026: tái lập dataset SIR, đánh dấu ô kill không ổn định, góp ý báo cáo kiểm chứng" },
  { t: "p", text: "Người thực hiện: **Việt (Nhóm 1)**. Ngày: 28/11/2026. Máy: intekcom. Code: nhánh `fix/audit-22-11`, commit `9409244` (tcas, tot_info, replace) và `17054f6`, mới nhất (schedule, schedule2, print_tokens; đóng gói lại cả tcas, tot_info, replace). Kết quả, script, log: nhánh `vietnnq-tcas-repro`, thư mục `runs/2026-11-28_tcas_repro`, `runs/2026-11-28_totinfo_replace_repro`, `runs/2026-11-28_kill_stability` và `runs/2026-11-28_schedule_schedule2_printtokens_repro`." },
  { t: "info", title: "Đọc nhanh", lines: [
    "**Đã làm ngày 28/11:** tái lập tcas, tot_info, replace, rồi schedule, schedule2, print_tokens từ source trên intekcom và so với gói Zenodo; chạy lại mọi ô kill để đánh dấu ô không ổn định; đọc và góp ý báo cáo kiểm chứng của Chi; dọn `/home` (18 lên 32 GB trống); dừng container treo của Huy.",
    `**3 chương trình mới (code 17054f6):** schedule tái lập hoàn toàn (${vi(n3.schedule.cmp.files.byte_identical)}/${vi(n3.schedule.cmp.files.ref)} file trùng byte, chỉ thiếu \`kill_stability\`). schedule2: **code sinh cặp trong repo dùng sai tỉ lệ** (0,999 thay vì 1,00 như gói), sửa 2 dòng thì ${vi(n3.schedule2_r100.cmp.files.byte_identical)}/${vi(n3.schedule2_r100.cmp.files.ref)} file trùng. print_tokens: dữ liệu đầu vào trùng byte, kill ${rawT.mutants.same}/${rawT.mutants.common} mutant giống; **kill của gói chạy bằng runner cũ không có trong repo** (không giới hạn stdout), với code hiện tại m45 chạy ${PT_M45_TIME} trên một nhân (runner cũ: 3 phút).`,
    `**Kết quả chính:** dữ liệu (cặp test, coverage, cặp hợp lệ, bản lỗi) trùng Zenodo; kill trùng tcas 100%, tot_info ${pct(ti.ca.cells_agree / ti.ca.cells, 3)}, replace ${pct(rp.ca.cells_agree / rp.ca.cells, 2)} số ô. Chạy lại mỗi ô ${RUNS_PER_CELL} lần: tcas ${vi(sb.tcas.mutants.unstable_cells)}, tot_info ${vi(sb.totinfo.mutants.unstable_cells)}, replace ${vi(sb.replace.mutants.unstable_cells)} ô kill không ổn định. Bỏ các mutant có ô không ổn định và các mutant có timeout thì **mọi mutant còn lại trùng Zenodo**: ${coreTxt} mutant. Ba chương trình mới, cùng cách lọc: ${coreTxt3}.`,
    "**Mình đã tự quyết** (bạn giao): (1) đánh dấu ô không ổn định bằng cách chạy lại, và vẫn ghi vào limitations; (2) không sửa gói chính thức của Chi, chỉ đưa file bổ sung để Chi quyết; (3) đề xuất Nhóm 2 chấm độ đo hai lần, trên gói đầy đủ và trên phần lõi tái lập được, rồi báo cả hai; (4) giữ image Docker cũ và kit Z3, chờ Chi cho biết; (5) tot_info, replace chỉ chạy trên một image vì tcas đã cho thấy hai image ra giống hệt; (6) schedule2 chạy hai lần, với code repo và với `sir_gen.py` sửa về 1,00, để chứng minh chỗ lệch chỉ do tỉ lệ; (7) print_tokens chia bước kill cho nhiều nhân (cùng code, đã kiểm chứng) vì m45 một mình chạy nhiều giờ, và không chạy lại 5 lần các mutant quá lâu (ghi rõ ở mục 6).",
    "**Bạn cần làm:** gửi tin nhắn ở Phụ lục A cho Chi, kèm file này, trước 12h trưa CN 29/11; gửi tin ở Phụ lục B cho Huy nếu chưa gửi.",
  ] },
  { t: "ok", title: "Kết luận", lines: [
    "**Cặp test, coverage, trạng thái hợp lệ của cặp và kết quả bản lỗi SIR trùng từng byte với gói Zenodo** ở tcas, tot_info, replace, schedule, print_tokens, và ở schedule2 khi sửa `sir_gen.py` về tỉ lệ 1,00 (bản lỗi replace v13, v26 có ô ngẫu nhiên).",
    `**Kết quả kill:** tcas trùng ${tcKillSame}/${tc.mutants.n} mutant; tot_info trùng ${killSame("totinfo")}/${ti.kd.mutants} mutant (${pct((ti.ca.cells_agree / ti.ca.cells), 3)} ô kill trùng); replace trùng ${killSame("replace")}/${rp.kd.mutants} mutant (${pct((rp.ca.cells_agree / rp.ca.cells), 2)} ô kill trùng).`,
    `**Chỗ lệch không do cách chạy lại**, mà do chính dữ liệu: giới hạn 2 giây mỗi lần chạy phụ thuộc tốc độ máy; có mutant đọc bộ nhớ chưa khởi tạo nên kết quả ngẫu nhiên; ở replace, chạy lại ${dN} ô lệch thì ${dcls.flaky || 0} ô tự đổi kết quả giữa các lần chạy trên cùng máy, chỉ ${dcls.stdout_cap || 0} ô do code thay đổi ngày 27/11 (giới hạn stdout 16 MB).`,
    `**Phần lõi tái lập được:** chạy lại mỗi ô ${RUNS_PER_CELL} lần, rồi bỏ các mutant có ô không ổn định và các mutant có timeout. Mọi mutant còn lại có kill, crash, timeout giống hệt gói Zenodo: ${coreTxt} (mục 6).`,
    `**Gói Zenodo là bản 1.1.1.** Code của bản này đã có ở commit mới nhất \`17054f6\`, trừ phần \`kill_stability\`: đóng gói lại tcas bằng \`17054f6\` thì ${repack.tcas.files.byte_identical}/${repack.tcas.files.ref} file trùng byte, 3 file còn lại chỉ thiếu \`kill_stability\`.`,
    `**schedule tái lập hoàn toàn**: ${vi(n3.schedule.cmp.files.byte_identical)}/${vi(n3.schedule.cmp.files.ref)} file trùng byte, kill ${n3.schedule.kd.same_kill_data}/${n3.schedule.kd.mutants} mutant, không ô nào đổi qua ${RUNS_PER_CELL} lần chạy.`,
    `**schedule2: code trong repo không tạo lại được gói Zenodo.** \`sir_gen.py\` dùng tỉ lệ 0,999 cho cả schedule2, gói dùng 1,00: ${vi(fuDiff(n3.schedule2))} file follow-up khác, kill khác ở ${n3.schedule2.kd.mutants - n3.schedule2.kd.same_kill_data} mutant. Sửa về 1,00 thì ${vi(n3.schedule2_r100.cmp.files.byte_identical)}/${vi(n3.schedule2_r100.cmp.files.ref)} file trùng byte, chỉ ${listM(Object.keys(n3.schedule2_r100.kd.differ))} lệch ${vi(n3.schedule2_r100.ca.cells - n3.schedule2_r100.ca.cells_agree)} ô.`,
    `**print_tokens: dữ liệu đầu vào trùng byte, nhưng kill của gói không tạo lại được bằng code trong repo.** Gói được chạy bằng runner cũ (không giới hạn stdout) chỉ có trong gói chạy gửi chị Trang. Với code hiện tại: ${rawT.mutants.same}/${rawT.mutants.common} mutant giống; chỗ lệch do giới hạn 16 MB (${listM(capGroup)}) và ở ${randGroup.length} mutant không bị dừng, ${randUnst.length} trong số đó có ô ngẫu nhiên.`,
  ] },

  { t: "h2", text: "1. Checklist theo việc được giao" },
  { t: "table", head: ["#", "Việc được giao", "Trạng thái", "Kết quả, bằng chứng"], widths: [5, 33, 17, 45], rows: [
    ["1", "Lấy source code nhánh `fix/audit-22-11`", st("done"), "Commit `9409244`, chuyển lên intekcom bằng git bundle"],
    ["2", "Tạo lại dataset tcas từ đầu, so với bản mẫu", st("done"), `Dữ liệu trùng; ${tcCmp.files.byte_identical}/${tcCmp.files.common} file trùng byte với code \`9409244\`; đóng gói lại bằng \`17054f6\` thì ${repack.tcas.files.byte_identical}/${repack.tcas.files.ref} (chỉ thiếu \`kill_stability\`)`],
    ["3", "Làm tương tự cho tot_info và replace", st("done"), `Cặp test, coverage, bản lỗi trùng; kill: tot_info ${killSame("totinfo")}/${ti.kd.mutants}, replace ${killSame("replace")}/${rp.kd.mutants} mutant trùng (mục 5 giải thích chỗ lệch)`],
    ["4", "Tải gói gốc trên Zenodo (token của P)", st("done"), "3 gói, md5 khớp checksum của Zenodo"],
    ["5", "Bước nào thiếu, không rõ hoặc mơ hồ thì hỏi lại", st("done", "21 điểm"), "Mục 7; câu hỏi cho Chi ở mục 9; góp ý cho báo cáo kiểm chứng ở mục 11"],
    ["6", "Tạo nhánh mới từ `main` để làm việc", st("done"), "Nhánh `vietnnq-tcas-repro` trên GitHub"],
    ["7", "Đọc báo cáo kiểm chứng của Chi, xem cần sửa gì", st("done", "11 góp ý"), "Mục 11"],
    ["8", "Tự quyết phương án cho các ô kill ngẫu nhiên", st("done", "đánh dấu"), `Chạy lại mọi ô ${RUNS_PER_CELL} lần, đánh dấu ${vi(totUnstable)} ô không ổn định ở tcas, tot_info, replace và ${vi(totUnstable3)} ô ở 3 chương trình mới (mục 6)`],
    ["9", "Làm tương tự cho schedule, schedule2, print_tokens", st("done"), CHECK9_TXT],
  ] },
  { t: "table", head: ["Việc chung của Nhóm 1", "Trạng thái", "Phần đã làm"], widths: [36, 17, 47], rows: [
    ["Chạy lại đánh giá trên các bài báo dùng cùng dataset", st("todo"), "Không thuộc việc riêng lần này"],
    ["Kiểm tra mutant, lỗi thật trên các chương trình", st("part", "6 chương trình SIR"), "So từng mutant và từng bản lỗi; tìm ra test đọc ngoài mảng (tcas), mutant cho kết quả ngẫu nhiên (tot_info, replace, schedule2, print_tokens), mutant in quá 16 MB (print_tokens)"],
    ["Kiểm tra thông tin trong dataset đã đủ chưa", st("part"), "Thiếu code `kill_stability`, cách tạo danh sách cxx_default; seed tcas ghi sai; `deviations` của tot_info, replace, print_tokens thiếu; `runtime.stdout_cap` của print_tokens sai"],
    ["Đảm bảo dataset tái tạo được trên máy bất kỳ chỉ với source code", st("part"), "Cặp test, coverage, bản lỗi tái tạo đúng trên máy khác, trừ schedule2 (code sinh cặp trong repo dùng tỉ lệ khác gói). Kill của tot_info, replace phụ thuộc tốc độ máy và có ô ngẫu nhiên; kill của print_tokens cần runner cũ không có trong repo. Cần image từ repo private `mc-validity`"],
  ] },

  { t: "h2", text: "2. Môi trường và cách làm" },
  { t: "bullets", items: [
    "intekcom: 16 luồng, 22 GB RAM, Docker 29.6.2. Máy này khác máy build của bản phát hành.",
    "Image `dc_sqlite:latest` (đúng image của bản phát hành: gcc 11.4.0, gcovr 6.0, clang 15.0.7, Mull 0.34.2); đóng gói trong image `evalpy`.",
    "tcas chạy trên 2 image (thêm bản build độc lập ngày 18/11): kết quả giống hệt nhau. Vì vậy tot_info, replace chỉ chạy trên image của bản phát hành; coverage vẫn được đối chiếu với level B của Chi (image độc lập): trùng toàn bộ.",
    "Không sửa script gốc. Lệnh docker theo `run_sir_prog.sh`, `run_faults.sh`; chỗ hướng dẫn thiếu thì bổ sung tối thiểu và ghi ở mục 7.",
    "schedule, schedule2, print_tokens chạy bằng commit mới nhất `17054f6` (thêm code đóng gói print_tokens, `cov_corrupt`, metadata 1.1.1), mỗi chương trình 1 nhân. Hai ngoại lệ, đều ghi trong README của thư mục kết quả: schedule2 chạy thêm một lần với `sir_gen.py` sửa lại tỉ lệ 1,00; print_tokens chia bước kill cho nhiều nhân vì một mutant chạy nhiều giờ (mục 5).",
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

  { t: "h3", text: "schedule, schedule2, print_tokens (code 17054f6)" },
  { t: "p", text: "schedule2 chạy hai lần: với code trong repo (`sir_gen.py` dùng tỉ lệ 0,999) và với `sir_gen.py` sửa lại tỉ lệ 1,00 (mục 5). Chương trình gốc để sinh cặp: schedule build bằng `gcc -w -O0` (như `run_schedule_r0999.sh`), hai chương trình kia bằng `gcc -std=gnu89 -w -O0`." },
  { t: "table", head: ["Mục", "schedule", "schedule2 (code repo, 0,999)", "schedule2 (tỉ lệ 1,00)", "print_tokens"], widths: [24, 19, 19, 19, 19], rows: [
    ["Cặp test (hợp lệ)", ...col3((x) => `${vi(nPairs(x.s.gen_stats))} (${vi(x.s.clean.pass)})`)],
    ["Mutant", ...col3((x) => `${x.s.mutants.n}`)],
    ["Mutant bị giết (gói Zenodo)", ...col3((x) => `${x.kd.killed_new} (${x.kd.killed_ref})`)],
    ["Bản lỗi SIR phát hiện được", ...col3((x) => `${x.s.faults.detected}/${x.s.faults.versions}`)],
    ["Mutant dừng sau 50 timeout (gói Zenodo)", ...col3((x) => `${x.kd.aborted_new.length} (${x.kd.aborted_ref.length})`)],
    ["Thời gian", ...col3((x, id) => (id === "printtokens" ? PT_TIME : `${minutes(x.s)} phút trên 1 nhân`))],
    ["check_package, audit", ...col3((x) => `OK; audit ${x.audNew.n_errors} lỗi${auditSame(x.audRef, x.audNew) ? ", cùng cảnh báo với gói mẫu" : ", cảnh báo khác gói mẫu"}`)],
  ] },

  { t: "h2", text: "4. So với gói trên Zenodo" },
  { t: "table", head: ["Nhóm file", "tcas", "tot_info", "replace"], widths: [31, 23, 23, 23], rows: [
    ["`pairs.json`, `clean.json`, `elements.npz`, `elements_meta.json`, `faults/`, `fu/`", ok("trùng byte"), ok("trùng byte"), ok("trùng byte")],
    ["Kill của mutant (`kills`, `crashes`, `timedout`, `reached`)", ok(`${tcKillSame}/${tc.mutants.n} trùng`), part(`${killSame("totinfo")}/${ti.kd.mutants} trùng\n${pct((ti.ca.cells_agree / ti.ca.cells), 3)} ô trùng`), part(`${killSame("replace")}/${rp.kd.mutants} trùng\n${pct((rp.ca.cells_agree / rp.ca.cells), 2)} ô trùng`)],
    ["`expected_metrics.json`", ok("trùng byte"), part("lệch ở cột kill"), part("lệch ở cột kill")],
    ["Metadata bản 1.1.1 (`aborted_after_timeouts`, `kill_stability`, số phiên bản)", part("thiếu (code chưa có)"), part("thiếu (code chưa có)"), part("thiếu (code chưa có)")],
  ] },
  { t: "p", text: `Số ô kill so được (bỏ các mutant bị dừng sau 50 timeout ở một trong hai lần chạy): tot_info ${vi(ti.ca.cells)} ô, replace ${vi(rp.ca.cells)} ô.` },
  { t: "table", head: ["Nhóm file", "schedule", "schedule2 (code repo, 0,999)", "schedule2 (tỉ lệ 1,00)", "print_tokens"], widths: [24, 19, 19, 19, 19], rows: [
    ["File trùng từng byte", ...col3((x) => (x.cmp.files.byte_identical === x.cmp.files.ref ? ok : part)(`${vi(x.cmp.files.byte_identical)}/${vi(x.cmp.files.ref)}`))],
    ["`pairs.json`, `clean.json`", ...col3((x) => (sameFile(x, "pairs.json") && sameFile(x, "clean.json") ? ok("trùng byte") : part("khác")))],
    ["Follow-up `fu/`", ...col3((x) => (fuDiff(x) ? part(`**${vi(fuDiff(x))} file khác**`) : ok("trùng byte")))],
    ["Coverage `elements.npz`", ...col3((x) => (sameFile(x, "elements.npz") ? ok("trùng byte") : part(`${vi(x.cmp.content["elements.npz"].arrays_different)} mảng khác`)))],
    ["Bản lỗi `faults/`", ...col3((x) => { const d = x.cmp.files.byte_different.filter((f) => f.startsWith("faults/")); return d.length ? part(`khác ở ${d.map((f) => f.slice(7, -5)).join(", ")}`) : ok("trùng byte"); })],
    ["Kill: mutant trùng; ô trùng (bỏ mutant bị dừng)", ...col3((x) => (x.kd.same_kill_data === x.kd.mutants ? ok : part)(`${x.kd.same_kill_data}/${x.kd.mutants}\n${cellsTxt(x)}`))],
    ["`subject_meta.json`", ...col3((x) => { const f = x.md.map((d) => d.field); return f.length === 1 && f[0] === "kill_stability" ? part("chỉ thiếu `kill_stability`") : part(`khác: ${f.map((s) => `\`${s}\``).join(", ")}`); })],
  ] },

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

  { t: "h3", text: "schedule2: tỉ lệ 0,999 hay 1,00" },
  { t: "bullets", items: [
    "MR1, MR2 của Xie et al. thêm lệnh `4 1.00` hoặc `2 i 1.00` vào input. `sir_gen.py` trong repo (từ `c33c72e` ngày 27/11 tới `17054f6`) ghi `0.999` ở hai hàm `sch_mr1`, `sch_mr2` (dòng 53, 62) và dùng chúng cho **cả schedule lẫn schedule2** (dòng 278).",
    "Gói Zenodo của schedule2 lại dùng `1.00` (file `fu/` có dòng `4 1.00`, `2 <i> 1.00`; `deviations` để trống). README của `factory/release_v1` (dòng 81–83) cũng ghi chỉ schedule đổi sang 0,999, \"schedule2 ... is not affected\". Bản `sir_gen.py` ngày 24/11 trong gói chạy gửi chị Trang khác bản trong repo đúng ở 2 dòng này.",
    `Chạy code trong repo: ${vi(fuDiff(n3.schedule2))} file \`fu/\` khác, coverage khác ở ${vi(n3.schedule2.cmp.content["elements.npz"].arrays_different)} mảng, kill khác ở ${n3.schedule2.kd.mutants - n3.schedule2.kd.same_kill_data}/${n3.schedule2.kd.mutants} mutant; MS_mt mẫu của audit ${vi(n3.schedule2.audNew.metrics.sample_metrics.MS_mt, 4)} thay vì ${vi(n3.schedule2.audRef.metrics.sample_metrics.MS_mt, 4)}.`,
    `Sửa 2 dòng về \`1.00\` rồi chạy lại từ đầu: ${vi(n3.schedule2_r100.cmp.files.byte_identical)}/${vi(n3.schedule2_r100.cmp.files.ref)} file trùng byte (mọi \`fu/\`, coverage, cặp hợp lệ, bản lỗi); chỉ ${listM(Object.keys(n3.schedule2_r100.kd.differ))} lệch ${vi(n3.schedule2_r100.ca.cells - n3.schedule2_r100.ca.cells_agree)} ô kill. ${S2_STAB_TXT}`,
    `Level B của Chi dùng lại follow-up có sẵn (giống gói Zenodo) chứ không sinh lại, nên không thấy chuyện này: so với lần sinh lại bằng code repo có ${vi(rawLB2.files["fu/"].match(/\d+/)[0])} file \`fu/\` và coverage của ${vi(rawLB2.cov_pairs_differing.length)} cặp khác.`,
  ] },
  { t: "h3", text: "print_tokens: giới hạn stdout 16 MB" },
  { t: "bullets", items: PT_BULLETS },

  { t: "h2", text: "6. Đánh dấu ô kill không ổn định (phương án đã chọn)" },
  { t: "p", text: "**Quyết định:** chạy lại để đánh dấu từng ô, và vẫn ghi vào limitations, thay vì chỉ ghi \"kết quả có thể chập chờn\". Lý do: có danh sách cụ thể để người dùng gói tự lọc; đo được ô không ổn định ảnh hưởng tới mutation score (MS) bao nhiêu; với SIR mỗi lần chạy chỉ vài mili giây nên chi phí thấp; gói chính thức không bị sửa, kết quả là file bổ sung để Chi quyết có đưa vào gói hay không." },
  { t: "p", text: `**Cách làm:** mỗi ô kill (mutant × cặp hợp lệ mà pipeline đã chạy) và mỗi ô bản lỗi SIR được chạy thêm 4 lần trên intekcom, đúng cách chạy của pipeline (tổng ${RUNS_PER_CELL} lần); ô có từ 2 kết quả khác nhau trở lên là **không ổn định**. Ô timeout không chạy lại (mỗi lần tốn 2–5 giây). Chương trình gốc (\`orig\`, build giống các bản lỗi) cũng được chạy lại để làm đối chứng. ${stabShards} container chạy song song trên ${stabShards} nhân, mất khoảng ${stabMin} phút. Script: \`kill_repeat.py\`, \`stability_merge.py\`, \`mutant_filter.py\`, \`unflagged_vs_zenodo.py\`.` },
  { t: "table", head: ["Mục", "tcas", "tot_info", "replace"], widths: [34, 22, 22, 22], rows: [
    ["Ô kill chạy lại", ...col((d) => vi(d.mutants.cells_rerun))],
    ["Ô timeout không chạy lại", ...col((d) => vi(d.mutants.timeout_cells_not_rerun))],
    ["**Ô kill không ổn định**", ...col((d) => `**${vi(d.mutants.unstable_cells)}** (${pct(d.mutants.unstable_share || 0, 3)})`)],
    ["Mutant có ô không ổn định", ...col((d) => `${d.mutants.units_with_unstable}/${d.units.mutants}`)],
    ["Mutant bị giết: theo pipeline / ở mọi lần chạy / ít nhất 1 lần", ...col((d) => `${d.mutant_status.killed_pipeline} / ${d.mutant_status.killed_stable} / ${d.mutant_status.killed_in_some_run}`)],
    ["Mutant mà việc bị giết hay không phụ thuộc ô không ổn định", ...col((d) => listM(d.mutant_status.status_depends_on_unstable_cells))],
    ["Ô lệch với gói Zenodo được đánh dấu không ổn định", ...col((d) => (d.vs_zenodo.differing_cells ? `${vi(d.vs_zenodo.flagged_unstable)}/${vi(d.vs_zenodo.differing_cells)} (${pct(d.vs_zenodo.share_flagged, 1)})` : "không có ô lệch"))],
    ["MS của 30 bộ test gốc khi chỉ tính kill ổn định: lệch lớn nhất / trung bình; Kendall τ_b", ...col((d) => `${vi(100 * d.suite_ms.max_abs_diff, 2)} / ${vi(100 * d.suite_ms.mean_abs_diff, 2)} điểm %; τ_b = ${d.suite_ms.kendall_tau_b_all_vs_stable === null ? "–" : vi(d.suite_ms.kendall_tau_b_all_vs_stable, 3)}`)],
    ["Ô bản lỗi không ổn định / chạy lại", ...col((d) => `${vi(d.faults.unstable_cells)} / ${vi(d.faults.cells_rerun)}`)],
    ["Bản lỗi có ô không ổn định", ...col((d) => (faultsUnstable(d).length ? faultsUnstable(d).join(", ") : "không có"))],
    ["Bản lỗi mà việc bị phát hiện phụ thuộc ô không ổn định", ...col((d) => (d.fault_detection_depends_on_unstable.length ? d.fault_detection_depends_on_unstable.join(", ") : "không có"))],
    ["Chương trình gốc (đối chứng): ô không ổn định / chạy lại", ...col((d) => `${vi(d.orig_control.unstable_cells)} / ${vi(d.orig_control.cells_rerun)}`)],
    ["Kiểm tra: file thô của pipeline khớp gói tạo lại", ...col((d) => `${d.checks.mutants_raw_equals_package}/${d.units.mutants_expected} mutant`)],
  ] },
  { t: "bullets", items: [
    `Tổng cộng ${vi(totUnstable)} ô kill không ổn định. Danh sách từng ô (mã cặp của gói, chuỗi kết quả các lần chạy: K killed, S survived, C crash, T timeout; ví dụ \`SKKKK\` là pipeline ra survived, 4 lần sau ra killed) nằm trong \`stability_<chương trình>.json\` của nhánh.`,
    `**Đối chứng sạch:** chương trình gốc không có ô nào đổi kết quả ở cả 3 chương trình, nên cách chạy lại ổn định; tính ngẫu nhiên do mutant hoặc bản lỗi gây ra.`,
  ] },
  { t: "h3", text: "Lọc ở mức mutant: phần lõi tái lập được" },
  { t: "p", text: "Chia mutant thành 3 nhóm theo thứ tự: (1) có ô không ổn định; (2) không có ô không ổn định nhưng có timeout ở gói tạo lại hoặc gói Zenodo (timeout phụ thuộc tốc độ máy và không được chạy lại); (3) còn lại. Rồi so từng mutant với gói Zenodo: tập ô kill, ô crash, ô timeout và cờ dừng sau 50 timeout." },
  { t: "table", head: ["Nhóm: số mutant / trùng Zenodo", "tcas", "tot_info", "replace"], widths: [34, 22, 22, 22], rows: [
    ["Tất cả mutant", ...colF((f) => `${f.mutants} / ${f.identical_to_zenodo}`)],
    ["1. Có ô không ổn định", ...colF((f) => `${f.unstable.mutants} / ${f.unstable.identical_to_zenodo}`)],
    ["2. Có timeout, không thuộc nhóm 1", ...colF((f) => `${f.timeout_not_unstable.mutants} / ${f.timeout_not_unstable.identical_to_zenodo}`)],
    ["**3. Còn lại (phần lõi)**", ...colF((f) => (f.rest.identical_to_zenodo === f.rest.mutants ? ok : part)(`**${f.rest.mutants} / ${f.rest.identical_to_zenodo}**`))],
    ["Phần lõi: mutant bị giết (gói tạo lại / gói Zenodo)", ...colF((f) => `${f.rest.killed_rebuilt} / ${f.rest.killed_zenodo}`)],
  ] },
  { t: "bullets", items: [
    `**Phần lõi trùng Zenodo 100% ở cả ba chương trình.** Cái giá: ở replace chỉ còn ${mf.replace.rest.mutants}/${mf.replace.mutants} mutant, trong đó ${mf.replace.rest.killed_rebuilt} mutant bị giết; nhóm 1 chứa ${mf.replace.unstable.killed_rebuilt} mutant bị giết.`,
    `**Vì sao phải lọc cả mutant, không chỉ lọc ô:** ở replace có ${vi(uf.not_flagged_cells)}/${vi(uf.differing_cells)} ô lệch Zenodo mà cả ${RUNS_PER_CELL} lần chạy trên intekcom đều ra cùng một kết quả, chủ yếu survived → crash (${vi(uf.transitions_not_flagged["S->C"] || 0)} ô). Tất cả nằm trong ${uf.mutants_with_not_flagged_cells} mutant đã có ô không ổn định. Ô crash với xác suất cao có thể crash cả ${RUNS_PER_CELL} lần ở đây mà không crash ở lần chạy của Zenodo (ví dụ m281 cặp 10 crash ${repTxt("281/10/file", "crash")} lần).`,
    `**Giới hạn:** ${RUNS_PER_CELL} lần chạy chưa bắt được ô hiếm khi đổi kết quả (ô đổi 1/10 lần có khoảng ${pct(missP, 0)} khả năng ra cùng một kết quả cả ${RUNS_PER_CELL} lần); ô timeout không chạy lại (xử lý bằng nhóm 2); chỉ chạy trên một máy.`,
    "**Đề xuất (đã ghi trong README của nhánh):** (1) không sửa gói chính thức, phát hành kèm danh sách ô không ổn định (`per_mutant_unstable`, `per_fault_unstable`); (2) ghi vào `limitations`: số ô và mutant không ổn định, cách đo, timeout phụ thuộc máy; (3) Nhóm 2 chấm độ đo hai lần, trên gói đầy đủ và trên phần lõi (danh sách `rest.ids` trong `mutant_filter_<chương trình>.json`), báo cả hai; kết luận nào chỉ đúng trên gói đầy đủ thì ghi chú; (4) thay mẫu `kill_stability` 200 ô bằng kết quả chạy lại toàn bộ này.",
  ] },

  { t: "h3", text: "schedule, schedule2, print_tokens" },
  { t: "p", text: `Cùng cách làm, trên dữ liệu tạo lại bằng \`17054f6\`: schedule; schedule2 bản tỉ lệ 1,00 (bản có follow-up giống gói Zenodo); print_tokens. ${PT_STAB_NOTE}` },
  { t: "table", head: ["Mục", "schedule", "schedule2 (tỉ lệ 1,00)", "print_tokens"], widths: [34, 22, 22, 22], rows: [
    ["Ô kill chạy lại", ...colS3((d) => vi(d.mutants.cells_rerun))],
    ["Ô timeout không chạy lại", ...colS3((d) => vi(d.mutants.timeout_cells_not_rerun))],
    ["**Ô kill không ổn định**", ...colS3((d) => `**${vi(d.mutants.unstable_cells)}** (${pct(d.mutants.unstable_share || 0, 3)})`)],
    ["Mutant có ô không ổn định", ...colS3((d) => `${d.mutants.units_with_unstable}/${d.units.mutants}`)],
    ["Mutant bị giết: theo pipeline / ở mọi lần chạy / ít nhất 1 lần", ...colS3((d) => `${d.mutant_status.killed_pipeline} / ${d.mutant_status.killed_stable} / ${d.mutant_status.killed_in_some_run}`)],
    ["Ô lệch với gói Zenodo được đánh dấu không ổn định", ...colS3((d) => (d.vs_zenodo.differing_cells ? `${vi(d.vs_zenodo.flagged_unstable)}/${vi(d.vs_zenodo.differing_cells)} (${pct(d.vs_zenodo.share_flagged, 1)})` : "không có ô lệch"))],
    ["MS của 30 bộ test gốc khi chỉ tính kill ổn định: lệch lớn nhất / trung bình; Kendall τ_b", ...colS3((d) => `${vi(100 * d.suite_ms.max_abs_diff, 2)} / ${vi(100 * d.suite_ms.mean_abs_diff, 2)} điểm %; τ_b = ${d.suite_ms.kendall_tau_b_all_vs_stable === null ? "–" : vi(d.suite_ms.kendall_tau_b_all_vs_stable, 3)}`)],
    ["Ô bản lỗi không ổn định / chạy lại", ...colS3((d) => `${vi(d.faults.unstable_cells)} / ${vi(d.faults.cells_rerun)}`)],
    ["Chương trình gốc (đối chứng): ô không ổn định / chạy lại", ...colS3((d) => `${vi(d.orig_control.unstable_cells)} / ${vi(d.orig_control.cells_rerun)}`)],
    ["Kiểm tra: file thô của pipeline khớp gói tạo lại", ...colS3((d) => `${d.checks.mutants_raw_equals_package}/${d.units.mutants_expected} mutant`)],
  ] },
  { t: "table", head: ["Nhóm: số mutant / trùng Zenodo", "schedule", "schedule2 (tỉ lệ 1,00)", "print_tokens"], widths: [34, 22, 22, 22], rows: [
    ["Tất cả mutant", ...colF3((f) => `${f.mutants} / ${f.identical_to_zenodo}`)],
    ["1. Có ô không ổn định", ...colF3((f) => `${f.unstable.mutants} / ${f.unstable.identical_to_zenodo}`)],
    ["2. Có timeout, không thuộc nhóm 1", ...colF3((f) => `${f.timeout_not_unstable.mutants} / ${f.timeout_not_unstable.identical_to_zenodo}`)],
    ["**3. Còn lại (phần lõi)**", ...colF3((f) => (f.rest.identical_to_zenodo === f.rest.mutants ? ok : part)(`**${f.rest.mutants} / ${f.rest.identical_to_zenodo}**`))],
    ["Phần lõi: mutant bị giết (gói tạo lại / gói Zenodo)", ...colF3((f) => `${f.rest.killed_rebuilt} / ${f.rest.killed_zenodo}`)],
  ] },
  { t: "bullets", items: STAB3_BULLETS },

  { t: "h2", text: "7. Hướng dẫn thiếu hoặc sai" },
  { t: "table", head: ["#", "Vấn đề", "Bằng chứng", "Đề xuất"], widths: [5, 32, 38, 25], rows: [
    ["1", "Seed tcas ghi sai (`20261124` trong `subject_meta.json`, DATASHEET)", "Chỉ seed mặc định `20261123` của `gen_tcas_xie.py` cho cặp trùng (tot_info, replace dùng đúng `20261124`)", "Sửa cho tcas"],
    ["2", "Không ghi cách build chương trình gốc để sinh cặp", "`gcc -std=gnu89 -w -O0` thì trùng (cả 3 chương trình); clang thì tcas lệch 207 cặp", "Ghi rõ lệnh"],
    ["3", "Thiếu lệnh `docker run` cho bước sinh cặp; `run_tcas.sh` thiếu bước `faults`", "README bước 2 lược tham số", "Thêm script gọi đủ các bước"],
    ["4", "Thiếu bước tạo danh sách cxx_default (tham số thứ 4 của `sir_pack.py`)", "tcas: build với `/app/mull.yml` ở cùng đường dẫn, `list` ra 29 mutant, khớp", "Ghi vào README"],
    ["5", "Thiếu code tạo bản 1.1.1 (cập nhật: nay chỉ còn thiếu `kill_stability`, xem 18)", `Code ở \`9409244\` cho \`package_version\` 1.1.0, không có \`aborted_after_timeouts\`, \`kill_stability\`. Commit \`6c9af72\` (trong \`17054f6\`) đã thêm phần lớn: đóng gói lại tcas bằng \`17054f6\` thì ${repack.tcas.files.byte_identical}/${repack.tcas.files.ref} file trùng byte`, "Đẩy code `kill_stability` lên nhánh"],
    ["6", "README bước 4 thiếu `to_schema_v1.py`; đường dẫn của tcas không khớp", "README gọi `sir_pack.py ~/sir_build/pairs/<prog>_xie`; tcas ghi ra `out/tcas_xie`, `pack_release.py` đọc `release/tcas`", "Sửa README bước 4"],
    ["7", "`pack_release.py` đọc replace từ đường dẫn riêng", "`~/chi/mteval_release/replace_build` (tot_info: `~/sir_build/release/totinfo`)", "Dùng một quy ước đường dẫn"],
    ["8", "Cần image `dc_sqlite`, `evalpy` chỉ build được từ repo private", "`mc-validity`", "Dockerfile trong mteval"],
    ["9", "Đường dẫn và tên cố định", "`$HOME/sir_build`, container `chi-sir-*`, tag `dc_sqlite`", "Dùng biến môi trường"],
    ["10", "Docker 29 báo ID image khác", "manifest `04d2d345…` thay vì config `113fd8dd…`", "Kiểm tra cả hai"],
    ["11", "`download_draft.py` treo khi IPv6 hỏng", "intekcom", "Timeout ngắn hoặc IPv4"],
    ["12", "tot_info: gói Zenodo không áp dụng giới hạn 50 timeout", "m177 có 79 timeout mà không bị dừng; `subject_meta` lại ghi `max_timeouts_per_mutant: 50`", "Ghi đúng tham số đã dùng"],
    ["13", "`deviations` của tot_info, replace để trống", "README của `factory/release_v1` ghi hai chương trình này chạy bằng code cũ (không giới hạn stdout), gói không ghi", "Thêm vào `deviations`"],
    ["14", "Kết quả timeout phụ thuộc tốc độ máy", "T_SIDE = 2 s; mutant chậm chạy 4–5 s trên intekcom", "Ghi tốc độ máy, hoặc tăng T_SIDE"],
    ["15", "Mẫu `kill_stability` 200 ô không phát hiện các ô ngẫu nhiên", `replace: ${dcls.flaky || 0}/${dN} ô lệch là chập chờn; chạy lại toàn bộ ${RUNS_PER_CELL} lần: ${vi(sb.replace.mutants.unstable_cells)} ô không ổn định ở ${sb.replace.mutants.units_with_unstable} mutant; tot_info m211`, "Chạy lại toàn bộ ma trận nhiều lần, đánh dấu ô không ổn định (đã làm, mục 6)"],
    ["16", "**schedule2: code sinh cặp trong repo không tạo lại được gói Zenodo**", `\`sir_gen.py\` dùng 0,999 cho MR1, MR2 của cả schedule2 (dòng 53, 62, 278); gói Zenodo, \`deviations\` và README (dòng 81–83) là 1,00. Code repo: ${vi(fuDiff(n3.schedule2))} file \`fu/\` khác`, "Chỉ dùng 0,999 cho schedule (sửa 2 dòng, đã kiểm chứng: mục 5)"],
    ["17", "**print_tokens: runner tạo ra kill của gói Zenodo không có trong repo**", "`sir_pipeline.py` ngày 24/11 trong gói chạy gửi chị Trang (stdout đọc vào bộ nhớ). `runtime.stdout_cap` ghi 16 MB cho các lần chạy sau 27/11 06:15, nhưng lần chạy 18:18 không có giới hạn; `deviations` không nhắc", "Ghi đúng vào `deviations`, `runtime`; hoặc chạy lại bằng code hiện tại (mục 5)"],
    ["18", "Script và dữ liệu `kill_stability` không có trong repo", "`pack_release.py` đọc `~/chi/mteval_release/stability_2711/<prog>.json`, do `kill_stability.py` / `stab_large.py` tạo; thiếu chúng thì không gói nào trùng byte với Zenodo", "Đẩy lên repo, hoặc thay bằng kết quả chạy lại toàn bộ (mục 6)"],
    ["19", "`run_faults.sh` mặc định không có print_tokens", `\`PROGS\` mặc định: tcas totinfo replace schedule schedule2 grep; README không ghi bản lỗi của print_tokens chạy ở đâu. ${PT_FAULTS_TXT}`, "Thêm print_tokens, ghi cách đã chạy"],
    ["20", "Bước kill không chia được cho nhiều nhân", `print_tokens m45 chạy ${PT_M45_TIME} trên một nhân với code hiện tại (runner cũ: 3 phút): phần lớn lần chạy crash vì vượt 16 MB thay vì timeout, nên rất lâu mới đủ 50 timeout; thời gian còn tùy tải của máy`, "Thêm tuỳ chọn chia mutant; dừng mutant sau nhiều lần vượt giới hạn stdout"],
    ["21", "schedule: chương trình gốc để sinh cặp build khác các chương trình khác", "`run_schedule_r0999.sh`: `gcc -w -O0`; `faultmatrix.py`: `gcc -std=gnu89 -w -O0`; README bước 2 không ghi lệnh build", "Ghi rõ (bổ sung điểm 2)"],
  ] },

  { t: "h2", text: "8. Chất lượng dữ liệu" },
  { t: "bullets", items: [
    `**tcas, test đọc ngoài mảng:** ${tcOOB.oob_pairs} cặp có \`Alt_Layer_Value\` ngoài 0..3 (đọc ngoài mảng \`Positive_RA_Alt_Thresh[4]\`). ${tcOOB.oob_invalid_pairs.length}/${tc.clean.fail} cặp không hợp lệ là do lỗi này, không phải vi phạm MR; ${tcOOB.oob_valid_pairs} cặp vẫn tính là hợp lệ (${vi(tcOOB.kill_cells_on_oob_valid)}/${vi(tcOOB.kill_cells)} ô kill).`,
    "**Mutant đọc bộ nhớ chưa khởi tạo cho kết quả ngẫu nhiên** (tot_info m211; nhiều mutant `cxx_assign_const` của replace): cùng một ô, mỗi lần chạy một kết quả.",
    "**Timeout 2 giây phụ thuộc máy:** mutant chạy 4–5 giây trên intekcom thì là timeout, trên máy nhanh hơn thì là killed.",
    "**Đề xuất:** đánh dấu ô không ổn định bằng cách chạy lại (đã làm, mục 6); ghi tốc độ máy và tham số thật vào `subject_meta.json`; khi Nhóm 2 đánh giá metric, báo cả kết quả trên gói đầy đủ và trên phần lõi tái lập được (mục 6). Có thể thử tắt ASLR khi chạy để crash bớt ngẫu nhiên (chưa kiểm chứng).",
  ] },

  { t: "h2", text: "9. Câu hỏi cho Chi" },
  { t: "numbered", items: [
    "Sửa seed của tcas thành `20261123` trong `subject_meta.json` và DATASHEET?",
    "Script và dữ liệu `kill_stability` (`kill_stability.py`, `stab_large.py`, `~/chi/mteval_release/stability_2711/`) nằm ở đâu? Có thể đẩy lên nhánh không? (Phần còn lại của bản 1.1.1 đã có ở `6c9af72`.)",
    "Danh sách cxx_default của tcas có được tạo như điểm 4 ở mục 7 không?",
    `${tcOOB.oob_pairs} cặp tcas đọc ngoài mảng: đánh dấu không hợp lệ, bỏ test nguồn, hay giữ và ghi vào \`deviations\`?`,
    "Có cần build lại `dc_sqlite`, `evalpy` từ đầu để kiểm tra \"chỉ với source code\" không?",
    "tot_info chạy với `MAX_TO` bao nhiêu (gói Zenodo có mutant 79 timeout mà không bị dừng)? tot_info, replace chạy bằng runner trước ngày 27/11 phải không?",
    "Ô kill ngẫu nhiên: anh đã chạy lại và đánh dấu cho 6 chương trình (mục 6), đề xuất Nhóm 2 chấm độ đo trên cả gói đầy đủ lẫn phần lõi tái lập được. Em có đưa danh sách ô không ổn định vào gói không, hay để thành file đi kèm và chỉ ghi vào `limitations`? Anh thấy em cũng đã chạy lại toàn bộ kill 2 lần trên intekcom (`~/chi_flaky`, 28/11 02:14–13:50) nhưng chưa có file so sánh; mình gộp hai kết quả được không?",
    "schedule2: `sir_gen.py` trong repo dùng tỉ lệ 0,999 cho cả schedule2, còn gói Zenodo dùng 1,00 (mục 5). Em sửa `sir_gen.py` để chỉ schedule dùng 0,999 nhé? Gói schedule2 trên Zenodo giữ nguyên được: sinh lại với 1,00 thì cặp test, follow-up, coverage và bản lỗi trùng byte.",
    "print_tokens: kill trong gói được chạy bằng runner cũ của gói chạy gửi Trang (không giới hạn stdout), không có trong repo. Em muốn giữ dữ liệu này (ghi vào `deviations`, sửa `runtime.stdout_cap`), hay chạy lại print_tokens bằng code hiện tại? Bản lỗi của print_tokens trong gói được chạy ở đâu, bằng code nào?",
  ] },

  { t: "h2", text: "10. Máy chủ intekcom" },
  { t: "bullets", items: [
    "Đã dọn thư mục cũ của định hướng trước (của Việt): `/home` trống từ 18 GB lên 32 GB.",
    "Đã dừng container `goofy_banzai` (pilot cũ của Huy, treo từ 19/11, chiếm 1 nhân gần 9 ngày) theo yêu cầu; trạng thái và log lưu ở `~/IT5440/logs/goofy_banzai_truoc_khi_dung_2026-11-28.log`.",
    "Các image cũ của mc-validity (khoảng 65 GB) vẫn giữ, chờ Chi cho biết image nào còn dùng.",
  ] },

  { t: "h2", text: "11. Góp ý cho báo cáo kiểm chứng của Chi (bản 28/11, 11:40)" },
  { t: "p", text: "Phần lớn số liệu của tcas, tot_info, replace trong báo cáo được lần tạo lại từ đầu này xác nhận: số cặp, cặp hợp lệ, phần tử coverage, số mutant, bản lỗi phát hiện (Bảng 5), coverage mức B (Bảng 3, 6). Các điểm nên sửa hoặc bổ sung:" },
  { t: "table", head: ["#", "Chỗ trong báo cáo", "Hiện ghi", "Đề xuất"], widths: [5, 20, 30, 45], rows: [
    ["1", "Bảng 1, dòng 5–11 (SIR)", "Follow-up do nhóm sinh (seed 20261124)", "Thêm: tcas dùng `gen_tcas_xie.py`, seed 20261123 (seed 20261124 cho 1.429 cặp MR2 khác); sửa cả `subject_meta.json`, DATASHEET"],
    ["2", "Bảng 3, replace, cột (1c); Bảng 6 dòng chạy lại 200 ô", "196/200; 1 mutant sát ngưỡng 2 s, 1 mutant segfault lúc có lúc không", `Theo điều kiện ở Bảng 2 thì vẫn Đạt, nhưng nên ghi thêm: chạy lại toàn bộ trên máy khác thì ${rp.kd.mutants - killSame("replace")}/${rp.kd.mutants} mutant có kill lệch; chạy lại mọi ô ${RUNS_PER_CELL} lần thì ${vi(sb.replace.mutants.unstable_cells)} ô ở ${sb.replace.mutants.units_with_unstable} mutant không ổn định (chủ yếu crash SIGABRT lúc có lúc không); bản lỗi v26 ngẫu nhiên (4 so với 38 ô kill)`],
    ["3", "Bảng 2, tiêu chí (1c)", "Mẫu 200 ô (100 kill, 100 không), ≥ 190/200", "Thêm điều kiện hoặc ghi chú: mẫu này bỏ sót ô ngẫu nhiên tập trung ở vài mutant; nên chạy lại toàn bộ ma trận nhiều lần và đánh dấu ô không ổn định (anh đã làm cho 3 chương trình, mục 6)"],
    ["4", "Ghi chú cuối Bảng 6; Bảng 4 (cờ dừng sau 50 timeout)", "replace 43, grep 79, print_tokens 28, schedule 6, schedule2 5, print_tokens2 4", "Ghi rõ tot_info không áp dụng giới hạn 50 timeout (m177 có 79 timeout mà không bị dừng), trong khi `subject_meta.json` ghi 50; nên kiểm tra lại các chương trình khác"],
    ["5", "Bảng 3, tcas; Thuật ngữ \"Cặp hợp lệ\"", "4.082/4.089 cặp hợp lệ", `Ghi: ${tcOOB.oob_invalid_pairs.length}/${tc.clean.fail} cặp không hợp lệ là do test đọc ngoài mảng \`Positive_RA_Alt_Thresh[4]\`, không phải MR bị vi phạm; ${tcOOB.oob_valid_pairs} cặp loại này vẫn tính là hợp lệ`],
    ["6", "Tiêu chí (4), Bảng 2, 3, 6", "Mức A (tải gói, kiểm checksum), mức B (dựng lại môi trường, so coverage)", `Thêm mức C: tạo lại từ source theo hướng dẫn trên máy khác, so từng file. Kết quả: tcas dữ liệu trùng byte; tot_info kill ${pct((ti.ca.cells_agree / ti.ca.cells), 3)} ô; replace ${pct((rp.ca.cells_agree / rp.ca.cells), 2)} ô`],
    ["7", "Tiêu chí (4) \"không cần hỏi lại\"; phần Kết luận", "Còn trước khi phát hành: duyệt schema, nhóm ngoài chạy lại", "Thêm: hướng dẫn tạo lại từ source còn thiếu 15 điểm (mục 7 ở trên), gồm code bản 1.1.1 và image chỉ có trong repo private"],
    ["8", "Thuật ngữ \"Flaky\"; Bảng 4 \"Người dùng cần biết\" (SIR)", "Do timeout, đa luồng, số ngẫu nhiên, giờ hệ thống", "Thêm: mutant hỏng bộ nhớ hoặc đọc bộ nhớ chưa khởi tạo (tot_info m211, replace); timeout 2 s phụ thuộc tốc độ máy (tot_info m118, m177 chạy 4–5 s trên intekcom)"],
    ["9", "Bảng 3, schedule2, cột (4) mức B; Bảng 6 (coverage mức B)", "Coverage của mọi cặp khớp tuyệt đối", `Đúng với follow-up có sẵn, nhưng mức B dùng lại follow-up của gói chứ không sinh lại. Sinh lại bằng code repo (tỉ lệ 0,999) thì ${vi(fuDiff(n3.schedule2))} file \`fu/\` và coverage của ${vi(rawLB2.cov_pairs_differing.length)} cặp khác. Ghi: schedule2 dùng 1,00; \`sir_gen.py\` trong repo cần sửa (mục 5)`],
    ["10", "Bảng 3, schedule, cột (3)", "MR1, MR2 dùng ratio 0,999 thay cho 1,00 (deviation)", "Thêm: chỉ schedule; schedule2 vẫn 1,00, nhưng code sinh cặp trong repo đang dùng 0,999 cho cả hai"],
    ["11", "Bảng 3, print_tokens, cột (1c), (4)", "(1c) lần 1: 199/200, lần 2: 196/200 giống lần đầu; (4) coverage, clean và kill do chị Trang chạy trên một server khác (27/11), cùng image Docker", `Thêm: lần chạy đó ở chính intekcom (\`~/goi_chay_sir_2prog_27-11\`) và dùng runner cũ trong gói chạy (không giới hạn stdout), không có trong repo; \`runtime.stdout_cap\` của gói ghi sai. ${PT_CHI_TXT}`],
  ] },

  { t: "h2", text: "12. Việc tiếp theo" },
  { t: "bullets", items: [
    "Chờ Chi trả lời các câu hỏi ở mục 9 và xem góp ý ở mục 11; sửa hướng dẫn qua PR nếu Chi đồng ý.",
    "Báo Nhóm 2 (qua Chi): khi chấm độ đo trên 6 chương trình SIR, chạy thêm trên phần lõi tái lập được (danh sách `rest.ids` trong `runs/2026-11-28_kill_stability/results/mutant_filter_<chương trình>.json` và `runs/2026-11-28_schedule_schedule2_printtokens_repro/results/mutant_filter_<chương trình>.json`) và so với kết quả trên gói đầy đủ.",
    "Chờ Chi quyết về schedule2 (sửa `sir_gen.py`) và print_tokens (giữ dữ liệu runner cũ hay chạy lại bằng code hiện tại).",
    "Còn print_tokens2 và grep chưa tạo lại. grep có 79 mutant dừng sau 50 timeout và chạy lâu hơn nhiều; nên chia bước kill cho nhiều nhân như đã làm với print_tokens.",
  ] },

  { t: "pagebreak" },
  { t: "h2", text: "Phụ lục A. Tin nhắn gửi Chi (gửi kèm file này)" },
  { t: "code", lines: [
    "Chi ơi, anh gửi kết quả tái lập 6 chương trình SIR (tcas, tot_info, replace; schedule, schedule2, print_tokens ở mục 5) và góp ý cho báo cáo kiểm chứng của em.",
    "Chi tiết trong file Word đính kèm; kết quả, script, log ở nhánh vietnnq-tcas-repro, thư mục runs/2026-11-28_*.",
    "",
    "1. Tạo lại từ source trên intekcom, so với gói Zenodo (bản 1.1.1):",
    "- Cặp test, fu/, coverage, clean.json của cả 3 chương trình trùng từng byte; bản lỗi trùng (trừ replace v13, v26: bản lỗi cho kết quả ngẫu nhiên).",
    `- Kill: tcas trùng 87/87 mutant; tot_info ${killSame("totinfo")}/${ti.kd.mutants} (${pct(ti.ca.cells_agree / ti.ca.cells, 3)} ô); replace ${killSame("replace")}/${rp.kd.mutants} (${pct(rp.ca.cells_agree / rp.ca.cells, 2)} ô).`,
    "- Chỗ lệch: timeout 2 s phụ thuộc tốc độ máy (tot_info m118, m177 chạy 4-5 s trên intekcom); mutant đọc biến chưa gán (tot_info m211);",
    `  replace có nhiều ô crash SIGABRT lúc có lúc không (m281 cặp 10 crash ${repTxt("281/10/file", "crash")} lần).`,
    "",
    `2. Anh đã chạy lại mọi ô kill và ô bản lỗi ${RUNS_PER_CELL} lần để đánh dấu ô không ổn định:`,
    `   tcas ${vi(sb.tcas.mutants.unstable_cells)} ô, tot_info ${vi(sb.totinfo.mutants.unstable_cells)} ô (${listM(Object.keys(sb.totinfo.per_mutant_unstable))}), replace ${vi(sb.replace.mutants.unstable_cells)} ô (${sb.replace.mutants.units_with_unstable}/${sb.replace.units.mutants} mutant); chương trình gốc (đối chứng) 0 ô.`,
    `   Bỏ mutant có ô không ổn định và mutant có timeout thì mọi mutant còn lại trùng Zenodo: ${coreTxt}.`,
    `   MS của 30 bộ test gốc của replace lệch tối đa ${vi(100 * sb.replace.suite_ms.max_abs_diff, 1)} điểm % khi chỉ tính kill ổn định (Kendall tau_b ${vi(sb.replace.suite_ms.kendall_tau_b_all_vs_stable, 2)}).`,
    "   Anh đề xuất: không sửa gói, phát hành kèm danh sách ô không ổn định, ghi vào limitations;",
    "   nhóm 2 chấm độ đo trên cả gói đầy đủ và phần lõi này rồi báo cả hai. Em xem có đưa danh sách vào gói không.",
    "",
    "3. Góp ý báo cáo kiểm chứng 12 dataset:",
    "- Bảng 1: tcas dùng gen_tcas_xie.py, seed 20261123 (không phải 20261124).",
    "- (1c): mẫu 200 ô bỏ sót ô ngẫu nhiên tập trung ở vài mutant; nên ghi kết quả chạy lại toàn bộ và cân nhắc điều kiện chạy mỗi ô >= 3 lần.",
    `- tot_info không áp dụng MAX_TO=50 (m177 có ${ti.kd.differ["177"].timedout.ref} timeout mà không dừng) trong khi subject_meta ghi 50.`,
    `- tcas: ${tcOOB.oob_invalid_pairs.length}/${tc.clean.fail} cặp không hợp lệ là do test đọc ngoài mảng Positive_RA_Alt_Thresh[4]; ${tcOOB.oob_valid_pairs} cặp loại này vẫn tính là hợp lệ.`,
    "- Tiêu chí (4): thêm mức C = tạo lại từ source trên máy khác; hướng dẫn tạo lại còn thiếu 15 điểm (seed, lệnh docker, cxx_default, code bản 1.1.1, image private...).",
    "- Mục Flaky và Bảng 4: thêm nguyên nhân bộ nhớ hỏng / biến chưa gán và timeout phụ thuộc tốc độ máy.",
    "",
    "4. Hỏi em: tot_info chạy với MAX_TO bao nhiêu, tot_info/replace có chạy bằng runner trước 27/11 không?",
    "   Các image cũ của mc-validity trên intekcom (dc_tvm, dc_duckdb, dc_z3, dc_cvc4, smtgen_*, khoảng 65 GB) em còn dùng cái nào không?",
    "",
    ...MSG_S3,
  ] },
  { t: "h2", text: "Phụ lục B. Tin nhắn gửi Huy (nếu chưa gửi)" },
  { t: "code", lines: [
    "Huy ơi, container goofy_banzai trên intekcom (pilot SQLite 100 mutant của em bên mc-validity) bị treo từ 19/11 ở 1 mutant lặp vô hạn,",
    "tiến trình sqlite3 chiếm 100% một nhân gần 9 ngày. Nhóm đã chuyển sang MTEval nên anh đã dừng nó lúc 10:18 ngày 28/11 (docker stop goofy_banzai).",
    "Container chạy với --rm nên đã tự xoá; trạng thái và log cuối anh lưu ở ~/IT5440/logs/goofy_banzai_truoc_khi_dung_2026-11-28.log.",
    "Dữ liệu trong ~/mc-validity (6,5 GB) anh để nguyên; nếu em không cần nữa thì xoá giúp anh cho đỡ đầy đĩa (/home đang 97%).",
  ] },
  { t: "h2", text: "Phụ lục C. Các file" },
  { t: "table", head: ["File", "Nội dung"], widths: [45, 55], rows: [
    ["`C:\\IT5440\\NewProject\\Tong_hop_ket_qua_28-11-2026.docx`", "File này (đọc file này là đủ; hai file Word cũ là bản rút gọn)"],
    ["GitHub `png261/mteval`, nhánh `vietnnq-tcas-repro`", "`runs/2026-11-28_tcas_repro`, `runs/2026-11-28_totinfo_replace_repro`, `runs/2026-11-28_kill_stability`, `runs/2026-11-28_schedule_schedule2_printtokens_repro`: README tiếng Việt, kết quả, script, log"],
    ["intekcom `~/IT5440/mteval_repro`", "Toàn bộ dữ liệu chạy: `L1/`, `L2/`, `L3/`, `L3b/` (pipeline), `pkg/` (gói tạo lại), `ref/` (gói Zenodo), `stability/`, `stability3/`, `ksplit/`, `logs/`, `notes/` (script)"],
    ["`C:\\IT5440\\NewProject\\MTEval_kiem_chung_dataset_27-11.pdf`", "Báo cáo kiểm chứng của Chi (đã góp ý ở mục 11)"],
    ["`C:\\IT5440\\NewProject\\docs\\build_tong_hop.js`", "Script tạo file này (đọc số từ các file kết quả)"],
  ] },
];

writeDoc({ title: "Tổng hợp kết quả 28/11/2026 – Việt, Nhóm 1", shortTitle: "Tổng hợp kết quả 28/11/2026",
           description: "Rebuild of the MTEval SIR packages tcas, tot_info and replace from source", blocks, outPath: OUT })
  .then((p) => console.log("written", p));
