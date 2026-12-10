// Shared data of the documents of 01/12/2026 (weekly report, explainer v2, end-of-term summary). Every number is read
// from the run folders of branch vietnnq-tcas-repro or from the repo (origin/main), never typed in; a loader throws
// when a file no longer says what the text uses.
const fs = require("fs");
const os = require("os");
const path = require("path");
const { execSync } = require("child_process");

const REPO = "C:/IT5440/NewProject/mteval";
const RUNS = path.join(REPO, "runs");
const BIAS_DIR = "2026-12-01_seeded_faults_mutant_bias";
const need = (cond, msg) => { if (!cond) throw new Error(msg); };
const J = (...p) => JSON.parse(fs.readFileSync(path.join(RUNS, ...p), "utf8"));
const vi = (x, nd = 0) => Number(x).toLocaleString("vi-VN", { minimumFractionDigits: nd, maximumFractionDigits: nd });
const pct = (x, nd = 0) => `${vi(100 * x, nd)}%`;
const sgn = (x, nd = 2) => `${x >= 0 ? "+" : "−"}${vi(Math.abs(x), nd)}`;
const NAME = { tcas: "tcas", totinfo: "tot_info", replace: "replace", schedule: "schedule", schedule2: "schedule2",
  printtokens: "print_tokens", sqlite: "SQLite", duckdb: "DuckDB" };
const SIR = ["tcas", "totinfo", "replace", "schedule", "schedule2", "printtokens"];
const ALL = [...SIR, "sqlite", "duckdb"];

// ------------------------------------------------------------------ 28-29/11: rebuild of six SIR programs (level C)
function repro() {
  const D1 = "2026-11-28_tcas_repro/results", D2 = "2026-11-28_totinfo_replace_repro/results";
  const D3 = "2026-11-28_schedule_schedule2_printtokens_repro/results", DS = "2026-11-28_kill_stability/results";
  const OLD = ["tcas", "totinfo", "replace"], NEW = ["schedule", "schedule2", "printtokens"];
  const SUM = { tcas: J(D1, "summary.json"), totinfo: J(D2, "summary_totinfo.json"), replace: J(D2, "summary_replace.json"),
    schedule: J(D3, "summary_schedule.json"), schedule2: J(D3, "summary_schedule2_r100.json"), printtokens: J(D3, "summary_printtokens.json") };
  const refMeta = (p) => (p === "tcas" ? SUM.tcas.ref_meta : SUM[p].ref);
  const kd = { totinfo: J(D2, "kill_diff_totinfo.json"), replace: J(D2, "kill_diff_replace.json"), schedule: J(D3, "kill_diff_schedule.json"),
    schedule2: J(D3, "kill_diff_schedule2_r100.json"), printtokens: J(D3, "kill_diff_printtokens.json") };
  const stab = Object.fromEntries(SIR.map((p) => [p, OLD.includes(p) ? J(DS, `stability_${p}.json`) : J(D3, `stability_${p}.json`)]));
  const core = Object.fromEntries(SIR.map((p) => [p, (OLD.includes(p) ? J(DS, `mutant_filter_${p}.json`) : J(D3, `mutant_filter_${p}.json`)).rest]));
  const files = Object.fromEntries([...OLD.map((p) => [p, J(D3, `cmp_ref_vs_${p}_17054f6.json`).files]),
    ["schedule", J(D3, "cmp_ref_vs_schedule.json").files], ["schedule2", J(D3, "cmp_ref_vs_schedule2_r100.json").files],
    ["printtokens", J(D3, "cmp_ref_vs_printtokens.json").files]]);
  const out = {};
  for (const p of SIR) {
    const s = SUM[p], rc = refMeta(p).counts;
    const pairs = Object.values(s.gen_stats).reduce((a, m) => a + m.eligible, 0);
    need(pairs === rc.pairs && s.clean.pass === rc.valid_pairs && s.mutants.n === rc.mutants_population, `${p}: rebuilt counts differ`);
    out[p] = {
      pairs, valid: rc.valid_pairs, mutants: rc.mutants_population, faults: s.faults.versions,
      filesSame: files[p].byte_identical, filesAll: files[p].ref,
      killSame: p === "tcas" ? rc.mutants_population : kd[p].same_kill_data, killAll: p === "tcas" ? rc.mutants_population : kd[p].mutants,
      unstable: stab[p].mutants.unstable_cells, coreSame: core[p].identical_to_zenodo, coreAll: core[p].mutants,
    };
  }
  need(SUM.tcas.ref_meta.counts.mutants_population === out.tcas.coreSame, "tcas: core is not all mutants");
  out._totalUnstable = SIR.reduce((a, p) => a + out[p].unstable, 0);
  out._schedule2RepoFiles = J(D3, "cmp_ref_vs_schedule2.json").files;
  return out;
}

// ------------------------------------------------------------------ 01/12: seeded faults, real faults, mutant bias
function bias() {
  const s = J(BIAS_DIR, "results", "summary.json");
  need(ALL.every((x) => s.profile[x] && s.sensitivity[x]), "summary.json: a subject is missing");
  return s;
}

// ------------------------------------------------------------------ second group report (presentations/2nd_report.pdf)
function slides2() {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "mteval-slides-"));
  const pdf = path.join(tmp, "2nd_report.pdf"), txt = path.join(tmp, "2nd_report.txt");
  fs.writeFileSync(pdf, execSync(`git -C "${REPO}" show origin/main:presentations/2nd_report.pdf`, { maxBuffer: 1 << 26 }));
  execSync(`pdftotext -enc UTF-8 -layout "${pdf}" "${txt}"`);
  const t = fs.readFileSync(txt, "utf8");
  fs.rmSync(tmp, { recursive: true, force: true });
  const num = (re, what) => { const m = t.match(re); need(m, `2nd report: ${what} not found`); return m.slice(1).map((x) => Number(x.replace(",", "."))); };
  need(/RQ1 · Hiệu lực/.test(t) && /RQ2 · Quy mô/.test(t) && /RQ3 · Cơ chế/.test(t), "2nd report: RQ titles changed");
  need(/Cách đo nào bám khả/.test(t) && /Có giữ từ chương trình nhỏ đến DBMS\?/.test(t) && /Vì sao cách đo thắng hoặc thua\?/.test(t), "2nd report: RQ questions changed");
  const [kFree, kFixed] = num(/coverage (\d+,\d+) → (\d+,\d+)/, "coverage with and without fixed k");
  const [mc] = num(/^MC\s+(\d+,\d+)\s+MTcov/m, "MC tau");
  const [mchit] = num(/^mc_hit\s+(\d+,\d+)\s*$/m, "mc_hit tau");  // slide 12: the line with one number only
  const [cov] = num(/Coverage\s+(\d+,\d+)\s*$/m, "coverage tau");
  need(/Hạn chế: 5 subject \(2 DBMS\) · đáp án là mutant/.test(t), "2nd report: limitation 'đáp án là mutant' not found");
  need(/k hầu như không đổi kết quả; kịch bản và quy mô thì có/.test(t), "2nd report: RQ2 sentence changed");
  need(/MC thắng nhờ code vi sai, thua ở code chung/.test(t), "2nd report: RQ3 title changed");
  const [x10, x17] = num(/×(\d+)–(\d+)/, "kill ratio differential vs common lines");
  return { kFree, kFixed, mc, mchit, cov, x10, x17 };
}

// packages whose conclusion "MC_line beats C_stmt" (95 % CI of delta-tau) is different under ground truth g than under
// G1 (MS_mt): [{ s, from, to }], e.g. SQLite holds -> unclear
function claimChanges(B, design, g, claim = "mc_line_beats_stmt") {
  return ALL.flatMap((s) => {
    const d = B.sensitivity[s].designs[design].gt, a = d.G1_MS_mt.claims[claim], x = d[g];
    return x && x.defined && x.claims[claim] !== a ? [{ s, from: a, to: x.claims[claim] }] : [];
  });
}
const CLAIM_VI = { holds: "giữ", fails: "ngược", unclear: "chưa rõ" };
const changeTxt = (ch) => ch.map((c) => `${NAME[c.s]} (${CLAIM_VI[c.from]} → ${CLAIM_VI[c.to]})`).join(", ");

module.exports = { REPO, RUNS, BIAS_DIR, need, J, vi, pct, sgn, NAME, SIR, ALL, repro, bias, slides2, claimChanges, changeTxt };
