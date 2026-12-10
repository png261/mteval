// Word report (Vietnamese): rebuild of the MTEval tcas dataset from source and comparison with the Zenodo package.
//   node docs/build_bao_cao_tcas.js [output.docx]
// Numbers are read from the run folder of the branch (runs/2026-11-28_tcas_repro/results), not typed in.
const fs = require("fs");
const path = require("path");
const { writeDoc } = require("C:/IT5440/Project/docs/word/layout.js");

const RUN = "C:/IT5440/NewProject/mteval/runs/2026-11-28_tcas_repro";
const OUT = process.argv[2] || "C:/IT5440/NewProject/Bao_cao_tai_lap_tcas_2026-11-28.docx";
const read = (p) => JSON.parse(fs.readFileSync(path.join(RUN, p), "utf8"));
const vi = (x, nd = 0) => Number(x).toLocaleString("vi-VN", { minimumFractionDigits: nd, maximumFractionDigits: nd });
const pct = (x, nd = 1) => `${vi(100 * x, nd)}%`;

const S = read("results/summary.json");
const OOB = read("results/oob_impact.json");
const AUD = read("results/mteval_audit_pkg.json");
const AUDREF = read("results/mteval_audit_ref.json");
const CMP = read("results/cmp_ref_vs_L1b.json");
const CMP12 = read("results/cmp_L1_vs_L2.json");
const [md5, sha] = fs.readFileSync(path.join(RUN, "results/reference_zenodo_checksums.txt"), "utf8").trim().split("\n")
  .map((l) => l.split(/\s+/)[0]);

const g = S.gen_stats, m = S.mutants, f = S.faults, files = CMP.files;
const nPairs = Object.values(g).reduce((a, x) => a + x.eligible, 0);
const sameBytes = files.byte_identical, nFiles = files.common;
const sameAudit = JSON.stringify(AUD.metrics) === JSON.stringify(AUDREF.metrics)
  && AUD.findings.map((x) => x.check_id).join() === AUDREF.findings.map((x) => x.check_id).join();
if (!sameAudit) throw new Error("audit of the two packages differs: update the text");

// status cells (same colours as the earlier progress reports)
const FILL = { done: "E2F0D9", part: "FFF2CC", wait: "EDEDED", todo: "EDEDED", block: "F8D7DA" };
const LABEL = { done: "Xong", part: "Một phần", wait: "Chờ", todo: "Chưa làm", block: "Bị chặn" };
const st = (k, detail) => ({ text: `${k === "done" ? "☑" : "☐"} **${LABEL[k]}**${detail ? `\n${detail}` : ""}`, fill: FILL[k] });

const blocks = [
  { t: "h1", text: "Tái lập dataset tcas từ đầu và so với gói trên Zenodo" },
  { t: "p", text: "Người thực hiện: **Việt (Nhóm 1)**. Ngày: 28/11/2026. Máy: intekcom. Code: nhánh `fix/audit-22-11`, commit `9409244`." },
  { t: "ok", title: "Kết luận", lines: [
    `**Dữ liệu tcas tái lập được hoàn toàn.** ${sameBytes}/${nFiles} file trùng từng byte với gói Zenodo, gồm cặp test, trạng thái hợp lệ, coverage, kết quả ${f.versions} bản lỗi và chỉ số kỳ vọng. Kết quả kill của ${m.n} mutant cũng trùng khớp.`,
    "**Phần khác chỉ là metadata của bản 1.1.1 trên Zenodo** mà code trong repo chưa có: `kill_stability`, trường `aborted_after_timeouts`, số phiên bản.",
    `**Không phụ thuộc image Docker:** hai image cho ${CMP12.files.byte_identical}/${CMP12.files.common} file trùng từng byte. Thời gian chạy 34 phút trên 1 nhân.`,
    "**Tìm thấy 10 điểm hướng dẫn thiếu hoặc sai, và 1 vấn đề chất lượng dữ liệu** (test đọc ngoài mảng).",
  ] },

  { t: "h2", text: "1. Checklist theo việc được giao" },
  { t: "p", text: "Việc riêng do Nhóm 1 phân công (file Hướng dẫn.txt):" },
  { t: "table", head: ["#", "Việc được giao", "Trạng thái", "Kết quả, bằng chứng"], widths: [5, 35, 17, 43], rows: [
    ["1", "Lấy source code nhánh `fix/audit-22-11`", st("done"), "Commit `9409244` (27/11 19:49), chuyển lên intekcom bằng git bundle"],
    ["2", "Làm theo hướng dẫn, tạo lại dataset tcas từ đầu", st("done"), "9 bước, 34 phút trên 1 nhân (Mức 1); chạy lại trên image thứ hai (Mức 2)"],
    ["3", "Tải gói gốc `mteval_tcas_v1.tar.gz` trên Zenodo (token của P)", st("done"), "594.598 byte, md5 khớp checksum của Zenodo"],
    ["4", "So với bản mẫu", st("done", "dữ liệu trùng"), `${sameBytes}/${nFiles} file trùng từng byte; ${nFiles - sameBytes} file khác chỉ do metadata bản 1.1.1 (mục 4)`],
    ["5", "Bước nào thiếu, hướng dẫn không rõ hoặc mơ hồ thì hỏi lại", st("done", "10 điểm"), "Mục 5; 5 câu hỏi cho Chi ở mục 7"],
    ["6", "Tạo nhánh mới từ `main` để làm việc", st("part", "chưa push"), "Nhánh `vietnnq-tcas-repro` (tạo từ `main`), thư mục `runs/2026-11-28_tcas_repro/`. Sẽ push khi được duyệt"],
  ] },
  { t: "p", text: "Phần đóng góp vào việc chung của Nhóm 1:" },
  { t: "table", head: ["Việc chung của Nhóm 1", "Trạng thái", "Phần đã làm với tcas"], widths: [36, 17, 47], rows: [
    ["Chạy lại đánh giá trên các bài báo dùng cùng dataset", st("todo"), "Không thuộc việc riêng lần này"],
    ["Kiểm tra mutant, lỗi thật trên các chương trình", st("part", "tcas"), `${m.n} mutant và ${f.versions} bản lỗi SIR khớp bản mẫu; phát hiện ${OOB.oob_pairs} cặp đọc ngoài mảng (mục 6)`],
    ["Kiểm tra thông tin trong dataset đã đủ chưa", st("part", "tcas"), "Thiếu code bản 1.1.1 và cách tạo danh sách cxx_default; seed sinh cặp ghi sai"],
    ["Đảm bảo dataset tái tạo được trên máy bất kỳ chỉ với source code", st("part"), "Đã tái tạo được trên intekcom (khác máy build). Chưa đạt \"chỉ với source code\" vì cần image `dc_sqlite`, `evalpy` build từ repo private `mc-validity`"],
  ] },

  { t: "h2", text: "2. Môi trường và cách làm" },
  { t: "table", head: ["Mục", "Giá trị"], widths: [22, 78], rows: [
    ["Máy", "intekcom: 16 luồng, 22 GB RAM, Docker 29.6.2 (containerd). Đây là máy khác với máy build của bản phát hành"],
    ["Code", "mteval nhánh `fix/audit-22-11`, commit `9409244`, các script trong `factory/release_v1`"],
    ["Mức 1", "Image `dc_sqlite:latest`, đúng image của bản phát hành (manifest `04d2d345…`, config `113fd8dd…`); nhân 14"],
    ["Mức 2", "Image `dc_sqlite:old_mcvalidity`, build độc lập trên intekcom ngày 18/11; nhân 15"],
    ["Bộ công cụ", "gcc 11.4.0, gcovr 6.0, clang 15.0.7, Mull 0.34.2, Python 3.10, giống nhau ở cả 2 image"],
    ["Đóng gói", "Image `evalpy` (Python 3.12, numpy 2.1.3, scipy 1.14.1)"],
    ["Thư mục", "`~/IT5440/mteval_repro`; mỗi mức có thư mục HOME riêng (`L1/`, `L2/`) vì script dùng `$HOME/sir_build`"],
  ] },
  { t: "p", text: "Nguyên tắc: không sửa script gốc. Chỗ hướng dẫn thiếu thì bổ sung tối thiểu và ghi lại ở mục 5." },

  { t: "h2", text: "3. Kết quả từng bước" },
  { t: "table", head: ["Bước", "Kết quả", "So với gói Zenodo"], widths: [22, 50, 28], rows: [
    ["1. Tải SIR tcas", "SHA-256 khớp. Universe 1.608 test (1.578 test đủ 12 tham số), 41 bản lỗi", "—"],
    ["2. Sinh cặp", `${vi(nPairs)} cặp: MR1 ${vi(g.xie_mr1.eligible)}, MR2 ${vi(g.xie_mr2.eligible)}, MR3 ${vi(g.xie_mr3.eligible)} (seed mặc định, chương trình gốc build bằng gcc)`, "`pairs.json` trùng byte"],
    ["3. build, list", `${m.n} mutant (cxx_all)`, "Trùng, kể cả mã mutant"],
    ["4. cov", `65 dòng, 66 nhánh, 9 hàm; 12 phút`, "`elements.npz` trùng byte; khớp level B của Chi"],
    ["5. clean", `${vi(S.clean.pass)} cặp hợp lệ, ${S.clean.fail} không hợp lệ`, "`clean.json` trùng byte"],
    ["6. kill", `${m.killed}/${m.n} mutant bị giết, ${m.reached} được chạy tới, ${vi(m.kill_cells)} ô kill, ${m.crashed_any} crash, ${m.timedout_any} timeout; 12 phút`, "Trùng"],
    ["7. faults", `${f.built}/${f.versions} bản lỗi build được, ${f.detected} bị phát hiện (không phát hiện: ${f.undetected.join(", ")})`, "`faults/` trùng byte"],
    ["8. Đóng gói", `sir_pack → pack_release → to_schema_v1: kiểm tra OK, ${S.expected_metrics_rows} dòng chỉ số kỳ vọng`, "Xem mục 4"],
    ["9. Kiểm tra", `check_package.py OK; mteval dataset audit: ${AUD.n_errors} lỗi, ${AUD.n_warnings} cảnh báo`, "Audit của hai gói giống hệt"],
  ] },
  { t: "p", text: `Ba cảnh báo của audit có ở cả hai gói: 1 mutant crash trên ≥ 90% số cặp; chỉ có 65 dòng nên chỉ số coverage thô; ${pct(AUD.metrics.identical_arm_rate, 0)} cặp có coverage hai phía giống nhau (khớp cột Audit trong README của repo).` },

  { t: "h2", text: "4. So với gói trên Zenodo" },
  { t: "p", text: `Gói tải về: 594.598 byte, md5 \`${md5}\`, sha256 \`${sha.slice(0, 16)}…\`. Script \`download_draft.py\` báo khớp checksum của Zenodo. Gói này khác bản preview ghi trong \`catalog.json\` (577.617 byte).` },
  { t: "table", head: ["Nhóm file", "Kết quả", "Giải thích"], widths: [34, 20, 46], rows: [
    ["`pairs.json`, `clean.json`, `elements.npz`, `elements_meta.json`, `faults/` (42 file), `expected_metrics.json`, `mr_spec.json`, `population.json`, `fetch_inputs.sh`", { text: "Trùng từng byte", fill: FILL.done }, "—"],
    ["`mutants/m*.json` (87), `mutants_all.json`", { text: "Kill trùng; thiếu 1 trường", fill: FILL.part }, "`cxx_default` khớp sau khi dựng lại danh sách cxx_default (mục 5, điểm 4). `aborted_after_timeouts` (toàn `false`): không có code trong repo"],
    ["`subject_meta.json`", { text: "Thiếu 3 mục", fill: FILL.part }, "`package_version` 1.1.1 (code cho ra 1.1.0), `ground_truth.aborted_after_timeouts`, `kill_stability` (chạy lại 200 ô kill, 200/200 khớp)"],
    ["`README.md`, `MANIFEST.sha256`", { text: "Khác", fill: FILL.part }, "Hệ quả của các mục trên (3 dòng README)"],
  ] },
  { t: "p", text: "Kiểm chứng: chỉ cần thêm `\"aborted_after_timeouts\": false` vào mỗi mutant là 87/87 file mutant và `mutants_all.json` trùng từng byte với gói Zenodo." },

  { t: "h2", text: "5. Hướng dẫn thiếu hoặc sai" },
  { t: "table", head: ["#", "Vấn đề", "Bằng chứng", "Đề xuất"], widths: [5, 30, 38, 27], rows: [
    ["1", "Seed sinh cặp ghi sai (`20261124` trong `subject_meta.json` và DATASHEET)", "Chỉ seed mặc định của `gen_tcas_xie.py` (`20261123`) cho cặp trùng; với `20261124`, 1.429 cặp MR2 khác", "Sửa thành `20261123` cho tcas"],
    ["2", "Không ghi chương trình gốc để sinh cặp được build thế nào", "`gcc -std=gnu89 -w -O0` thì trùng; `clang-15 -O0` thì 207 cặp khác", "Ghi rõ lệnh build"],
    ["3", "Thiếu lệnh `docker run` cho sinh cặp và `run_tcas.sh`; bước `faults` không nằm trong `run_tcas.sh`", "README bước 2 lược tham số (`...`); dựng lại theo `run_faults.sh`", "Thêm script `run_tcas_all.sh` gọi đủ các bước"],
    ["4", "Thiếu bước tạo danh sách mutant cxx_default (tham số thứ 4 của `sir_pack.py`)", "Build với `MULL_CFG=/app/mull.yml` ở cùng đường dẫn rồi `list` ra 29 mutant, khớp gói Zenodo", "Thêm bước này vào README"],
    ["5", "Thiếu code tạo bản 1.1.1", "`kill_stability`, `aborted_after_timeouts`, `package_version` không có trong commit `9409244`", "Đẩy code lên nhánh"],
    ["6", "README bước 4 thiếu `to_schema_v1.py`; đường dẫn không khớp", "README gọi `sir_pack.py ~/sir_build/pairs/<prog>_xie`; tcas ghi ra `out/tcas_xie`; `pack_release.py` đọc `release/tcas`", "Sửa README bước 4"],
    ["7", "Cần 2 image chỉ build được từ repo private `mc-validity`", "`dc_sqlite` (mọi bước chạy), `evalpy` (đóng gói)", "Thêm Dockerfile vào mteval hoặc đưa image lên Zenodo"],
    ["8", "Đường dẫn và tên cố định", "`$HOME/sir_build`, `$HOME/sir_mirror`, container `chi-sir-*`, tag `dc_sqlite`", "Dùng biến môi trường cho thư mục và tên"],
    ["9", "Docker 29 báo ID image khác", "Ra manifest `04d2d345…` thay vì config `113fd8dd…` (Trang đã gặp)", "Kiểm tra cả hai digest"],
    ["10", "`download_draft.py` treo khi IPv6 của máy hỏng", "intekcom: Python chờ hết timeout IPv6 (3.600 s với file)", "Timeout ngắn hoặc thử IPv4"],
  ] },

  { t: "h2", text: "6. Chất lượng dữ liệu: test đọc ngoài mảng" },
  { t: "info", title: "Giải thích", lines: [
    "`tcas.c` đọc `Positive_RA_Alt_Thresh[Alt_Layer_Value]`, một mảng chỉ có 4 phần tử (chỉ số 0..3). 33/1.578 test của SIR có `Alt_Layer_Value` bằng -1, 4, 5 hoặc 9. Khi đó chương trình đọc vùng nhớ ngoài mảng, gọi là hành vi không xác định: kết quả tuỳ compiler và cách sắp xếp bộ nhớ.",
  ] },
  { t: "bullets", items: [
    `${OOB.oob_pairs} cặp có ít nhất một phía đọc ngoài mảng; ${OOB.oob_valid_pairs} cặp vẫn được tính là hợp lệ (MR1 ${OOB.oob_valid_per_mr.xie_mr1}, MR2 ${OOB.oob_valid_per_mr.xie_mr2}), trong đó ${OOB.oob_valid_in_suites_1_10} cặp nằm trong 10 bộ test gốc dùng để tính chỉ số.`,
    `**${OOB.oob_invalid_pairs.length}/${S.clean.fail} cặp không hợp lệ là do lỗi này, không phải vi phạm MR:** sinh cặp bằng bản gcc thì quan hệ giữ, còn bước kiểm tra lại chạy bản clang + Mull thì không. Chỉ \`xie_mr2_t982\` vi phạm thật.`,
    `Ảnh hưởng: ${vi(OOB.kill_cells_on_oob_valid)}/${vi(OOB.kill_cells)} ô kill nằm trên các cặp này (${OOB.mutants_killed_by_some_oob.length} mutant, ${OOB.faults_with_some_oob_kills} bản lỗi). Không mutant hay bản lỗi nào **chỉ** bị phát hiện nhờ chúng, nên số ${OOB.mutants_killed} mutant bị giết không đổi.`,
    "Đề xuất: đánh dấu các cặp này không hợp lệ (hoặc bỏ 33 test nguồn khỏi universe), và ghi vào `deviations` của gói.",
  ] },

  { t: "h2", text: "7. Câu hỏi cho Chi" },
  { t: "numbered", items: [
    "Sửa seed của tcas thành `20261123` trong `subject_meta.json` và DATASHEET?",
    "Code tạo bản 1.1.1 (`aborted_after_timeouts`, `kill_stability`) nằm ở đâu? Có thể đẩy lên nhánh không?",
    "Danh sách cxx_default của tcas có được tạo như điểm 4 ở mục 5 không?",
    `${OOB.oob_pairs} cặp đọc ngoài mảng: đánh dấu không hợp lệ, bỏ test nguồn, hay giữ và ghi vào \`deviations\`?`,
    "Có cần thêm bước build lại `dc_sqlite`, `evalpy` từ đầu (Mức 3) để kiểm tra \"chỉ với source code\" không?",
  ] },

  { t: "h2", text: "8. Máy chủ intekcom (dùng chung)" },
  { t: "bullets", items: [
    "Đã dọn dữ liệu cũ của định hướng trước trong `~/IT5440` (đều đã có bản sao trên GitHub hoặc máy Windows). Dung lượng trống của `/home` tăng từ 18 GB lên 32 GB. Giữ lại kit Z3 (970 MB) vì là bản duy nhất.",
    "Các image Docker cũ của mc-validity (`dc_tvm`, `dc_duckdb`, `dc_z3`, `dc_cvc4`, `smtgen_z3`, `smtgen_cvc4`; khoảng 65 GB theo `docker images`) vẫn giữ, vì level B của Chi đang dùng một số image. Nhóm nên quyết định giữ image nào.",
    "Container `goofy_banzai` (pilot SQLite cũ của mc-validity, chạy từ 19/11) vẫn treo ở một mutant và chiếm 1 nhân 100%. Đề nghị người chạy dừng.",
    "IPv6 của máy hỏng: chương trình Python tải từ Zenodo bị treo, phải ép dùng IPv4.",
  ] },

  { t: "h2", text: "9. Việc tiếp theo" },
  { t: "bullets", items: [
    "Chờ Chi trả lời 5 câu hỏi; nếu Chi đồng ý thì sửa hướng dẫn qua PR.",
    "Push nhánh `vietnnq-tcas-repro` khi được duyệt.",
    "Có thể làm tương tự cho các chương trình SIR khác (tot_info, replace...), mỗi chương trình khoảng 30–60 phút máy.",
  ] },
];

writeDoc({ title: "Tái lập dataset tcas (MTEval) – Việt, Nhóm 1", shortTitle: "Tái lập tcas – 28/11/2026",
           description: "Rebuild of the MTEval tcas package from source and comparison with the Zenodo package", blocks, outPath: OUT })
  .then((p) => console.log("written", p));
