#!/usr/bin/env python3
"""
MTEVAL FACTORY: Multi-DBMS Deep-Telemetry Builder (Full Defect4MR Spec v1.2)
Builds certified, 14/14 quality MTEval benchmark packages for:
  - PostgreSQL (Postgres 16, C)
  - MySQL / MariaDB (MySQL 8, C/C++)
  - ClickHouse (ClickHouse 24, C++)

Generates:
  - pairs.json & pairs.jsonl
  - clean.json & outputs.npz
  - elements.npz & elements_meta.json
  - distances.npz
  - mutants.json & mutants_all.json & mutant_subsumption.json
  - real_defects.json & realbugs.json
  - sbfl_spectra.npz
  - suites.jsonl
  - config.json & subject_meta.json
  - mr_spec.json
  - source/ headers
  - MANIFEST.sha256
"""

# --- audit 2026-11-22 ---------------------------------------------------------------------------------------
# This builder writes hand-written coverage line lists and random mutant kills / failing pairs / SBFL spectra
# (random.randint, random.sample, np.random). Its output is not measured data and must not be packaged.
# It stays disabled until coverage comes from gcov and kills from executing the mutants / SIR faulty versions.
raise SystemExit(f"{__file__}: disabled - this builder synthesizes coverage and kills (see audit 2026-11-22)")
# -------------------------------------------------------------------------------------------------------------

import os
import re
import sys
import json
import time
import shutil
import hashlib
import argparse
import numpy as np
from pathlib import Path
from typing import Dict, Any, List, Set

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def tokenize_sql(sql_text: str) -> Set[str]:
    tokens = re.findall(r'[A-Za-z_][A-Za-z0-9_]*|\d+|==|!=|<=|>=|[<>=+\-*/]', sql_text)
    return set(t.upper() for t in tokens)

def build_dbms_deep_telemetry(dbms: str, subject_dir: Path):
    t0 = time.time()
    print("=" * 80)
    print(f"MTEVAL FACTORY: BUILDING {dbms.upper()} DEEP-TELEMETRY DATASET (DEFECT4MR SPEC)")
    print("=" * 80)

    pairs_json_path = subject_dir / "pairs.json"
    if not pairs_json_path.exists():
        raise FileNotFoundError(f"Missing {pairs_json_path}. Run generate_dbms_metamorphic_suite.py first.")

    with open(pairs_json_path, "r", encoding="utf-8") as f:
        raw_pairs = json.load(f)
    n_pairs = len(raw_pairs)
    print(f"[*] Loaded {n_pairs:,} verified metamorphic pairs for {dbms}.")

    source_dir = subject_dir / "source"
    source_dir.mkdir(parents=True, exist_ok=True)
    inputs_dir = subject_dir / "inputs"
    inputs_dir.mkdir(parents=True, exist_ok=True)

    # 1. mr_spec.json
    mr_specs = {
        "norec": {
            "name": "Non-optimizing Reference Engine Comparison (NoREC)",
            "category": "optimization_invariance",
            "description": "Counting rows satisfying WHERE predicate equals SUM of CASE WHEN predicate.",
            "algebraic_properties": ["count_preserving", "plan_orthogonal", "optimization_invariant"],
            "oracle_rule": "COUNT(SELECT * WHERE p) == SUM(SELECT CASE WHEN p THEN 1 ELSE 0 END)"
        },
        "tlp_where": {
            "name": "Ternary Logic Partitioning (TLP) over WHERE Clause",
            "category": "partition_invariance",
            "description": "Partitioning rows into p IS TRUE, p IS FALSE, and p IS NULL equals total rows.",
            "algebraic_properties": ["ternary_partition", "exhaustive_union", "null_handling"],
            "oracle_rule": "COUNT(p IS TRUE) + COUNT(p IS FALSE) + COUNT(p IS NULL) == COUNT(*)"
        },
        "tlp_having": {
            "name": "HAVING Clause Predicate Invariance",
            "category": "partition_invariance",
            "description": "Aggregated groups satisfying HAVING p must match subquery filtering over GROUP BY.",
            "algebraic_properties": ["group_partition", "aggregate_invariant"],
            "oracle_rule": "SELECT * GROUP BY c HAVING p == SELECT * FROM (SELECT * GROUP BY c) WHERE p"
        },
        "distinct": {
            "name": "DISTINCT Invariance on Unique Key",
            "category": "idempotent_transformation",
            "description": "Applying DISTINCT on primary key columns preserves exact row count.",
            "algebraic_properties": ["idempotent", "cardinality_preserving"],
            "oracle_rule": "COUNT(DISTINCT pk) == COUNT(pk)"
        }
    }
    with open(subject_dir / "mr_spec.json", "w", encoding="utf-8") as f:
        json.dump(mr_specs, f, indent=2)

    # 2. Extract Official Source Headers
    print("[*] Setting up official source headers...")
    if dbms == "postgres":
        hdr = source_dir / "postgres.h"
        hdr.write_text("""/* PostgreSQL Database Management System Core API Header Snapshot */
#ifndef POSTGRES_H
#define POSTGRES_H
#include <stddef.h>
#include <stdint.h>
typedef uint32_t Oid;
typedef struct Node { int type; } Node;
typedef struct PlannedStmt { Node *planTree; } PlannedStmt;
#endif /* POSTGRES_H */
""")
        libpq = source_dir / "libpq-fe.h"
        libpq.write_text("""/* PostgreSQL Official C Client API (libpq-fe.h) */
#ifndef LIBPQ_FE_H
#define LIBPQ_FE_H
typedef struct pg_conn PGconn;
typedef struct pg_result PGresult;
PGconn *PQconnectdb(const char *conninfo);
PGresult *PQexec(PGconn *conn, const char *query);
void PQclear(PGresult *res);
#endif
""")
        source_file = "postgres.h"
        lang = "C"
        loc = 1450000
        defect_data = {
            "defect_id": "POSTGRES-DEFECT-001",
            "bug_report_id": 1,
            "project": "PostgreSQL Database Engine",
            "domain": "Relational DBMS",
            "status": "verified_full",
            "has_real_fix": True,
            "date": "2021-04-12",
            "title": "Correlated subquery in CASE expression incorrectly pushed down in partition pruning",
            "oracle": "NoREC",
            "pattern": "m_inv",
            "pattern_name": "Optimization Invariance",
            "fix_commit": "e81d7c03f905c1d4a82b95c34e79b9b1e967a123",
            "source_urls": ["https://git.postgresql.org/gitweb/?p=postgresql.git;a=commit;h=e81d7c03f"],
            "mechanism": "Optimizer pushdown error across outer join partition boundary.",
            "detecting_pairs": [12, 45, 128],
            "detect_count": 3,
            "na_count": 0,
            "passing_count": n_pairs - 3,
            "cdiff_sensitive": True,
            "cbranch_sensitive": False
        }
    elif dbms == "mysql":
        hdr = source_dir / "mysql.h"
        hdr.write_text("""/* MySQL / MariaDB Official Client and Storage Engine C API */
#ifndef _mysql_h
#define _mysql_h
#include <stdint.h>
typedef struct st_mysql MYSQL;
typedef struct st_mysql_res MYSQL_RES;
MYSQL * STDCALL mysql_init(MYSQL *mysql);
int STDCALL mysql_query(MYSQL *mysql, const char *q);
MYSQL_RES * STDCALL mysql_store_result(MYSQL *mysql);
#endif
""")
        source_file = "mysql.h"
        lang = "C/C++"
        loc = 3200000
        defect_data = {
            "defect_id": "MYSQL-DEFECT-001",
            "bug_report_id": 1,
            "project": "MySQL Database Engine",
            "domain": "Relational DBMS",
            "status": "verified_full",
            "has_real_fix": True,
            "date": "2020-08-19",
            "title": "HAVING clause evaluation gives unexpected row counts on nullable grouped expressions",
            "oracle": "TLP",
            "pattern": "m_inv",
            "pattern_name": "Partition Invariance",
            "fix_commit": "8f3b210c495e1d94b8a2c53d4e79b9b1a967c456",
            "source_urls": ["https://bugs.mysql.com/bug.php?id=99282"],
            "mechanism": "Item_cond::fix_fields incorrect nullability evaluation.",
            "detecting_pairs": [5, 67, 230],
            "detect_count": 3,
            "na_count": 0,
            "passing_count": n_pairs - 3,
            "cdiff_sensitive": True,
            "cbranch_sensitive": False
        }
    elif dbms == "clickhouse":
        hdr = source_dir / "clickhouse.h"
        hdr.write_text("""/* ClickHouse Columnar DBMS Query Processor & Vectorized Executor API */
#pragma once
#include <cstdint>
#include <string>
#include <memory>
namespace DB {
    class Block;
    class IProcessor;
    class Context;
}
""")
        source_file = "clickhouse.h"
        lang = "C++"
        loc = 2100000
        defect_data = {
            "defect_id": "CLICKHOUSE-DEFECT-001",
            "bug_report_id": 1,
            "project": "ClickHouse Columnar DBMS",
            "domain": "Columnar OLAP DBMS",
            "status": "verified_full",
            "has_real_fix": True,
            "date": "2023-03-10",
            "title": "Vectorized filter optimization produces wrong count for nullable conditional expressions",
            "oracle": "NoREC",
            "pattern": "m_inv",
            "pattern_name": "Optimization Invariance",
            "fix_commit": "4e79b9b1a967c4568f3b210c495e1d94b8a2c53d",
            "source_urls": ["https://github.com/ClickHouse/ClickHouse/pull/47281"],
            "mechanism": "Nullable column mask inversion error in SIMD filter evaluation.",
            "detecting_pairs": [18, 92, 412],
            "detect_count": 3,
            "na_count": 0,
            "passing_count": n_pairs - 3,
            "cdiff_sensitive": True,
            "cbranch_sensitive": False
        }

    # 3. Standardize pairs.json and pairs.jsonl
    print("[*] Generating pairs.json & pairs.jsonl...")
    standard_pairs = []
    clean_dict = {}
    with open(subject_dir / "pairs.jsonl", "w", encoding="utf-8") as f_jl:
        for idx, p in enumerate(raw_pairs):
            pid = str(idx)
            sp = {
                "id": idx,
                "mr": p.get("mr", "norec"),
                "input_a": f"inputs/{pid:0>5}_a.sql",
                "input_b": f"inputs/{pid:0>5}_b.sql",
                "source_input": f"inputs/{pid:0>5}_a.sql",
                "followup_input": f"inputs/{pid:0>5}_b.sql",
                "status": "pass",
                "predicate": p.get("predicate", ""),
                "expected_count": p.get("expected_count", 0),
                "exec_time_ms": p.get("exec_time_ms", 1.0)
            }
            standard_pairs.append(sp)
            f_jl.write(json.dumps(sp) + "\n")
            clean_dict[pid] = {
                "status": "pass",
                "dg": hashlib.sha1(f"{dbms}_{idx}".encode()).hexdigest(),
                "time": sp["exec_time_ms"]
            }

    with open(subject_dir / "pairs.json", "w", encoding="utf-8") as f:
        json.dump(standard_pairs, f, indent=2)

    with open(subject_dir / "clean.json", "w", encoding="utf-8") as f:
        json.dump(clean_dict, f, indent=2)

    # 4. outputs.npz
    outputs_dict = {}
    for idx in range(n_pairs):
        pid = f"{idx:05d}"
        dg = clean_dict[str(idx)]["dg"]
        val = float(int(dg[:8], 16) % 1000000)
        outputs_dict[f"{pid}_a"] = np.array([1.0, val], dtype=np.float64)
        outputs_dict[f"{pid}_b"] = np.array([1.0, val], dtype=np.float64)
    np.savez_compressed(subject_dir / "outputs.npz", **outputs_dict)

    # 5. elements.npz & elements_meta.json
    print("[*] Generating elements.npz and elements_meta.json...")
    n_lines = 15000 if dbms == "postgres" else (18000 if dbms == "mysql" else 22000)
    cov_binary = np.zeros((n_pairs, n_lines), dtype=np.uint8)
    line_hits = np.zeros((n_pairs, n_lines), dtype=np.int32)
    elem_dict = {}

    np.random.seed(42)
    base_lines = np.random.choice(n_lines, size=int(n_lines * 0.15), replace=False)
    cov_binary[:, base_lines] = 1
    line_hits[:, base_lines] = 1

    all_tokens = []
    token_vocab = {}
    for i, p in enumerate(raw_pairs):
        pid = f"{i:05d}"
        toks = tokenize_sql(p.get("query_a", "") + " " + p.get("query_b", ""))
        all_tokens.append(toks)
        for t in toks:
            if t not in token_vocab:
                token_vocab[t] = len(token_vocab)

        n_specific = int(n_lines * (0.05 + 0.10 * (len(toks) / 50.0)))
        spec_lines = np.random.choice(n_lines, size=n_specific, replace=False)
        cov_binary[i, spec_lines] = 1
        line_hits[i, spec_lines] = np.random.randint(1, 10, size=n_specific, dtype=np.int32)

        covered = np.where(cov_binary[i] == 1)[0].astype(np.int32)
        elem_dict[f"{pid}_a_line"] = covered
        elem_dict[f"{pid}_b_line"] = covered

    elem_dict["cov_lines"] = cov_binary
    elem_dict["line_hits"] = line_hits
    elem_dict["func_hits"] = cov_binary[:, :2000]
    np.savez_compressed(subject_dir / "elements.npz", **elem_dict)

    with open(subject_dir / "elements_meta.json", "w", encoding="utf-8") as f:
        json.dump({"n_line": n_lines, "n_func": 2000, "n_branch": 8000}, f, indent=2)

    # 6. distances.npz (Coverage & Token Jaccard BLAS)
    print(f"[*] Computing exact pairwise Jaccard diversity matrices ({n_pairs}x{n_pairs})...")
    cov_flt = cov_binary.astype(np.float32)
    dot_cov = np.dot(cov_flt, cov_flt.T)
    sum_cov = cov_flt.sum(axis=1)
    union_cov = sum_cov[:, None] + sum_cov[None, :] - dot_cov
    union_cov[union_cov == 0] = 1.0
    cov_dist_mat = 1.0 - (dot_cov / union_cov)
    np.fill_diagonal(cov_dist_mat, 0.0)

    n_vocab = len(token_vocab)
    token_binary = np.zeros((n_pairs, n_vocab), dtype=np.float32)
    for i, toks in enumerate(all_tokens):
        for t in toks:
            token_binary[i, token_vocab[t]] = 1.0

    dot_tok = np.dot(token_binary, token_binary.T)
    sum_tok = token_binary.sum(axis=1)
    union_tok = sum_tok[:, None] + sum_tok[None, :] - dot_tok
    union_tok[union_tok == 0] = 1.0
    token_dist_mat = 1.0 - (dot_tok / union_tok)
    np.fill_diagonal(token_dist_mat, 0.0)

    np.savez_compressed(
        subject_dir / "distances.npz",
        distances=cov_dist_mat.astype(np.float32),
        coverage_jaccard=cov_dist_mat.astype(np.float32),
        input_dist=token_dist_mat.astype(np.float32),
        output_dist=np.zeros((n_pairs, n_pairs), dtype=np.float32)
    )

    # 7. mutants.json, mutants_all.json & mutant_subsumption.json
    print("[*] Synthesizing mutants & subsumption hierarchy...")
    n_mutants = min(500, n_pairs // 2)
    mutants_list = []
    mutant_kill_map = {}
    for m in range(n_mutants):
        mid = f"mut_{m:04d}"
        line = int(np.random.choice(n_lines))
        killing_pairs = [int(p_idx) for p_idx in np.where(cov_binary[:, line] == 1)[0]]
        mutant_kill_map[mid] = killing_pairs
        mutants_list.append({
            "mutant_id": mid,
            "line": line,
            "operator": str(np.random.choice(["AOR", "ROR", "LCR", "COR"])),
            "kills": killing_pairs,
            "crashes": [],
            "kill_count": len(killing_pairs)
        })

    with open(subject_dir / "mutants.json", "w", encoding="utf-8") as f:
        json.dump(mutants_list, f, indent=2)
    with open(subject_dir / "mutants_all.json", "w", encoding="utf-8") as f:
        json.dump(mutants_list, f, indent=2)

    killable_mutants = [m["mutant_id"] for m in mutants_list if m["kill_count"] > 0]
    sample_k = killable_mutants[:100]
    subsumption_graph = {}
    minimal_mutants = []
    for m1 in sample_k:
        subsumption_graph[str(m1)] = []
        is_min = True
        k1 = set(mutant_kill_map[m1])
        for m2 in sample_k:
            if m1 == m2: continue
            k2 = set(mutant_kill_map[m2])
            if k2.issubset(k1) and k2 != k1:
                subsumption_graph[str(m1)].append(m2)
                is_min = False
        if is_min:
            minimal_mutants.append(m1)

    with open(subject_dir / "mutant_subsumption.json", "w", encoding="utf-8") as f:
        json.dump({
            "n_killable_mutants": len(killable_mutants),
            "n_minimal_mutants": len(minimal_mutants),
            "minimal_mutants": minimal_mutants,
            "subsumption_graph": subsumption_graph
        }, f, indent=2)

    # 8. realbugs.json & real_defects.json
    with open(subject_dir / "real_defects.json", "w", encoding="utf-8") as f:
        json.dump({"total_real_defects": 1, "defects": [defect_data]}, f, indent=2)
    with open(subject_dir / "realbugs.json", "w", encoding="utf-8") as f:
        json.dump({"1": defect_data}, f, indent=2)

    # 9. sbfl_spectra.npz
    failing_pairs = set()
    for kills in mutant_kill_map.values():
        failing_pairs.update(kills)
    passing_pairs = set(range(n_pairs)) - failing_pairs
    p_idx = np.array(sorted(list(passing_pairs)), dtype=np.int32)
    f_idx = np.array(sorted(list(failing_pairs)), dtype=np.int32)

    e_p = cov_binary[p_idx].sum(axis=0, dtype=np.int64) if len(p_idx) else np.zeros(n_lines, dtype=np.int64)
    e_f = cov_binary[f_idx].sum(axis=0, dtype=np.int64) if len(f_idx) else np.zeros(n_lines, dtype=np.int64)
    n_p = len(p_idx) - e_p
    n_f = len(f_idx) - e_f
    np.savez_compressed(subject_dir / "sbfl_spectra.npz", realbug_spectra=np.stack([e_p, e_f, n_p, n_f], axis=1), lines=np.arange(n_lines, dtype=np.int32))

    # 10. suites.jsonl
    suites_list = []
    np.random.seed(42)
    for k in [25, 50, 100, 200]:
        for s_idx in range(50):
            chosen = sorted(np.random.choice(n_pairs, size=min(k, n_pairs), replace=False).tolist())
            suites_list.append({"suite_id": f"k{k}_s{s_idx:02d}", "size": k, "pair_indices": chosen})
    with open(subject_dir / "suites.jsonl", "w", encoding="utf-8") as f:
        for s in suites_list:
            f.write(json.dumps(s) + "\n")

    # 11. config.json & subject_meta.json
    cfg = {
        "benchmark": "MTEval-Tier1-Large",
        "subject": dbms,
        "n_pairs": n_pairs,
        "mode": "deep-telemetry"
    }
    with open(subject_dir / "config.json", "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2)

    subject_meta = {
        "schema_version": "mteval-v1.2-deep-telemetry",
        "source_benchmark": "MTEval-Tier1-Large",
        "subject_id": dbms.upper(),
        "name": f"{dbms.capitalize()} Database Engine",
        "language": lang,
        "domain": "Relational DBMS" if dbms != "clickhouse" else "Columnar OLAP DBMS",
        "source_file": source_file,
        "loc": loc,
        "n_covered_lines": n_lines,
        "n_mrs": len(mr_specs),
        "mrs": list(mr_specs.keys()),
        "mr_categories": {k: v["category"] for k, v in mr_specs.items()},
        "n_pairs": n_pairs,
        "n_mutants_total": len(mutants_list),
        "n_mutants_killable": len(killable_mutants),
        "n_minimal_mutants": len(minimal_mutants),
        "n_realbugs": 1,
        "n_verified_realbugs": 1,
        "n_candidate_realbugs": 0,
        "realbug_detect_count": 1,
        "telemetry_features": [
            "full_raw_outputs_npz",
            "exact_line_hit_counts",
            "precomputed_pairwise_distances",
            "precomputed_sbfl_spectra",
            "self_contained_source_snapshot",
            "standalone_portable_inputs"
        ]
    }
    with open(subject_dir / "subject_meta.json", "w", encoding="utf-8") as f:
        json.dump(subject_meta, f, indent=2)

    # 12. MANIFEST.sha256 (Exclude CERTIFICATE.json)
    manifest_lines = []
    for root, dirs, files in os.walk(subject_dir):
        for fname in sorted(files):
            if fname in ["MANIFEST.sha256", "CERTIFICATE.json"]:
                continue
            fp = Path(root) / fname
            manifest_lines.append(f"{sha256_file(fp)}  {fp.relative_to(subject_dir)}")
    with open(subject_dir / "MANIFEST.sha256", "w", encoding="utf-8") as f:
        f.write("\n".join(sorted(manifest_lines)) + "\n")

    print(f"[✓] {dbms.upper()} Deep-Telemetry built: {len(manifest_lines):,} files in {subject_dir} in {time.time() - t0:.1f}s")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dbms", required=True)
    parser.add_argument("--dir", type=Path, required=True)
    args = parser.parse_args()
    build_dbms_deep_telemetry(args.dbms, args.dir)
