"""So hai cot MS trong cac tep diem goc (scores/<chuong trinh>/s*_k*_m*.csv.gz) voi gia tri tinh lai.

  python -I -B compare_goc.py <experiments/full_v1> <thu muc goi du lieu> <thu muc scores>

Chi doc. "99 tep chinh" = tep co m lon nhat; cac tep m nho hon cung duoc so va dem rieng.
"""
import csv
import gzip
import os
import sys
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import recompute_ms as R  # noqa: E402


def read_rows(path):
    with gzip.open(path, "rt") as f:
        return list(csv.DictReader(f))


def main(full_v1, data_root, scores):
    sys.path.insert(0, full_v1)
    import common
    import make_suites

    published = {(r["subject"], r["seed"], r["suite_id"]): r
                 for r in read_rows(os.path.join(full_v1, "results", "scores_main_k100.csv.gz"))}
    total = [0, 0, 0, 0]  # tep chinh, dong tep chinh, tep m khac, dong tep m khac
    errors = []
    for name in common.SUBJECTS:
        pkg = R.find_package(data_root, name)
        common.subject_dir = lambda _n, p=pkg: Path(p)
        kills, _ = R.load_kills(pkg, name)
        killable = [s for s in kills if s]
        minimal = R.minimal_set(kills)
        rows, valid = make_suites.build(name, common.SEEDS, common.KS, common.N_SUITES)
        m_max = len(valid)
        chunks = {}
        for r in rows:
            chunks.setdefault((r["seed"], r["k"], r["m"]), []).append(r)
        worst, found, missing_main = 0.0, 0, 0
        for (seed, k, m), suites in sorted(chunks.items()):
            path = os.path.join(scores, name, f"s{seed}_k{k}_m{m}.csv.gz")
            main_file = m == m_max
            if not os.path.exists(path):
                missing_main += main_file
                continue
            got = {int(r["suite_id"]): r for r in read_rows(path)}
            if sorted(got) != list(range(common.N_SUITES)):
                errors.append(f"{path}: suite_id khong du 0..99")
                continue
            for s in suites:
                r = got[s["suite_id"]]
                idx = set(s["idx"])
                want = (sum(1 for x in killable if x & idx) / len(killable),
                        sum(1 for x in minimal if x & idx) / len(minimal))
                diff = max(abs(float(r[c]) - w) for c, w in zip(R.COLS, want))
                worst = max(worst, diff)
                key = (r["subject"], int(r["seed"]), int(r["k"]), int(r["m"]))
                if not diff < 1e-9 or r["mrs"] != "+".join(s["mrs"]) or key != (name, seed, k, m):
                    errors.append(f"{path} suite {s['suite_id']}: lech {diff:.2e}")
                if main_file and k == 100:
                    p = published[(name, str(seed), str(s["suite_id"]))]
                    if any(not abs(float(r[c]) - float(p[c])) < 1e-9 for c in R.COLS):
                        errors.append(f"{path} suite {s['suite_id']}: khac tep da cong bo")
            found += main_file
            total[0 if main_file else 2] += 1
            total[1 if main_file else 3] += len(suites)
        print(f"{name}: tep chinh {found}/9 (m={m_max}), thieu {missing_main}, lech_max={worst:.2e}", flush=True)
    print(f"TONG: tep chinh {total[0]}/99 ({total[1]} dong); tep m khac {total[2]} ({total[3]} dong); "
          f"loi {len(errors)}")
    for e in errors[:20]:
        print("  " + e)


if __name__ == "__main__":
    main(*sys.argv[1:4])
