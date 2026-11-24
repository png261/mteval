#!/usr/bin/env python3
"""
MTEVAL FACTORY: Automated Multi-DBMS Metamorphic Test Harvester & Suite Generator
Supports live generation, execution, and verification of metamorphic SQL test suites for:
  - PostgreSQL (port 5433)
  - MySQL / MariaDB (port 3307)
  - ClickHouse (port 8124)

Generates standardized NoREC, TLP (WHERE, HAVING), and DISTINCT MR pairs.
Saves standalone, portable SQL files in inputs/{pid}_a.sql and {pid}_b.sql.
"""

import os
import sys
import time
import json
import random
import argparse
from pathlib import Path
from typing import Dict, Any, List, Tuple

def get_connection(dbms: str, max_retries: int = 15, delay: float = 2.0):
    for attempt in range(1, max_retries + 1):
        try:
            if dbms == "postgres":
                import psycopg2
                conn = psycopg2.connect(
                    host="127.0.0.1",
                    port=5433,
                    user="mteval",
                    password="mteval_password_123",
                    dbname="mteval_test",
                    connect_timeout=5
                )
                conn.autocommit = True
                return conn
            elif dbms == "mysql":
                import pymysql
                return pymysql.connect(
                    host="127.0.0.1",
                    port=3307,
                    user="mteval",
                    password="mteval_password_123",
                    db="mteval_test",
                    connect_timeout=5
                )
            elif dbms == "clickhouse":
                import clickhouse_connect
                return clickhouse_connect.get_client(
                    host="127.0.0.1",
                    port=8124,
                    username="mteval",
                    password="mteval_password_123",
                    database="mteval_test"
                )
        except Exception as e:
            if attempt == max_retries:
                raise RuntimeError(f"Failed to connect to {dbms} after {max_retries} attempts: {e}")
            print(f"[*] Waiting for {dbms} to accept connections (attempt {attempt}/{max_retries})...")
            time.sleep(delay)

def execute_query(conn, dbms: str, sql: str) -> Any:
    if dbms in ("postgres", "mysql"):
        with conn.cursor() as cur:
            cur.execute(sql)
            if cur.description:
                return cur.fetchall()
            conn.commit()
            return None
    elif dbms == "clickhouse":
        res = conn.query(sql)
        return res.result_rows

def setup_dbms_tables(conn, dbms: str, n_rows: int = 200):
    print(f"[*] Setting up benchmark relations on {dbms} ({n_rows} rows)...")
    if dbms == "postgres":
        execute_query(conn, dbms, "DROP TABLE IF EXISTS t0, t1 CASCADE;")
        execute_query(conn, dbms, """
            CREATE TABLE t0 (
                c0 SERIAL PRIMARY KEY,
                c1 INT,
                c2 VARCHAR(50),
                c3 DOUBLE PRECISION,
                c4 BOOLEAN
            );
        """)
        execute_query(conn, dbms, """
            CREATE TABLE t1 (
                c0 INT,
                c1 VARCHAR(50),
                c2 INT
            );
        """)
    elif dbms == "mysql":
        execute_query(conn, dbms, "DROP TABLE IF EXISTS t0, t1;")
        execute_query(conn, dbms, """
            CREATE TABLE t0 (
                c0 INT AUTO_INCREMENT PRIMARY KEY,
                c1 INT,
                c2 VARCHAR(50),
                c3 DOUBLE,
                c4 BOOLEAN
            );
        """)
        execute_query(conn, dbms, """
            CREATE TABLE t1 (
                c0 INT,
                c1 VARCHAR(50),
                c2 INT
            );
        """)
    elif dbms == "clickhouse":
        execute_query(conn, dbms, "DROP TABLE IF EXISTS t0;")
        execute_query(conn, dbms, """
            CREATE TABLE t0 (
                c0 UInt32,
                c1 Nullable(Int32),
                c2 Nullable(String),
                c3 Nullable(Float64),
                c4 Nullable(UInt8)
            ) ENGINE = MergeTree() ORDER BY c0;
        """)

    # Populate randomized test records
    random.seed(42)
    sample_strings = ["apple", "banana", "cherry", "date", "", "NULL", "123", "test'quote", "x"]
    for i in range(1, n_rows + 1):
        c1 = random.choice([i, -i, 0, None, 100, 999])
        c2 = random.choice(sample_strings)
        c3 = random.choice([float(i), -float(i), 0.0, 3.14159, None])
        c4 = random.choice([True, False, None])

        if dbms == "postgres":
            val_c1 = "NULL" if c1 is None else str(c1)
            val_c2 = "NULL" if c2 == "NULL" else f"'{c2.replace('\'', '\'\'')}'"
            val_c3 = "NULL" if c3 is None else str(c3)
            val_c4 = "NULL" if c4 is None else ("TRUE" if c4 else "FALSE")
            execute_query(conn, dbms, f"INSERT INTO t0 (c1, c2, c3, c4) VALUES ({val_c1}, {val_c2}, {val_c3}, {val_c4});")
        elif dbms == "mysql":
            val_c1 = "NULL" if c1 is None else str(c1)
            val_c2 = "NULL" if c2 == "NULL" else f"'{c2.replace('\'', '\'\'')}'"
            val_c3 = "NULL" if c3 is None else str(c3)
            val_c4 = "NULL" if c4 is None else ("1" if c4 else "0")
            execute_query(conn, dbms, f"INSERT INTO t0 (c1, c2, c3, c4) VALUES ({val_c1}, {val_c2}, {val_c3}, {val_c4});")
        elif dbms == "clickhouse":
            val_c1 = "NULL" if c1 is None else str(c1)
            val_c2 = "NULL" if c2 == "NULL" else f"'{c2.replace('\'', '\'\'')}'"
            val_c3 = "NULL" if c3 is None else str(c3)
            val_c4 = "NULL" if c4 is None else ("1" if c4 else "0")
            execute_query(conn, dbms, f"INSERT INTO t0 VALUES ({i}, {val_c1}, {val_c2}, {val_c3}, {val_c4});")
    print(f"[✓] {dbms} tables populated successfully.")

def generate_metamorphic_pairs(conn, dbms: str, n_pairs: int, out_inputs_dir: Path) -> List[Dict[str, Any]]:
    print(f"[*] Generating and validating {n_pairs} metamorphic SQL pairs on live {dbms}...")
    out_inputs_dir.mkdir(parents=True, exist_ok=True)
    pairs_meta = []

    predicates = [
        "c1 > 10",
        "c1 <= 50",
        "c1 IS NOT NULL",
        "c1 IS NULL",
        "(c1 % 2 = 0)",
        "c3 > 0.0",
        "c2 LIKE '%a%'",
        "c2 = ''",
        "(c1 > 5 AND c3 < 100.0)",
        "(c1 IS NULL OR c3 IS NOT NULL)",
        "(c1 BETWEEN -10 AND 100)"
    ]

    mr_types = ["norec", "tlp_where", "tlp_having", "distinct"]
    valid_count = 0
    attempt = 0

    while valid_count < n_pairs and attempt < n_pairs * 5:
        attempt += 1
        mr = random.choice(mr_types)
        pred = random.choice(predicates)

        if mr == "norec":
            if dbms == "clickhouse":
                qa = f"SELECT count() FROM t0 WHERE {pred};"
                qb = f"SELECT coalesce(sum(if({pred}, 1, 0)), 0) FROM t0;"
            else:
                qa = f"SELECT COUNT(*) FROM t0 WHERE {pred};"
                qb = f"SELECT COALESCE(SUM(CASE WHEN {pred} THEN 1 ELSE 0 END), 0) FROM t0;"
        elif mr == "tlp_where":
            if dbms == "clickhouse":
                qa = f"SELECT count() FROM t0;"
                qb = f"SELECT count() FROM t0 WHERE {pred} UNION ALL SELECT count() FROM t0 WHERE not({pred}) UNION ALL SELECT count() FROM t0 WHERE isNull({pred});"
            else:
                qa = f"SELECT COUNT(*) FROM t0;"
                qb = f"SELECT COUNT(*) FROM t0 WHERE ({pred}) IS TRUE UNION ALL SELECT COUNT(*) FROM t0 WHERE ({pred}) IS FALSE UNION ALL SELECT COUNT(*) FROM t0 WHERE ({pred}) IS NULL;"
        elif mr == "tlp_having":
            if dbms == "clickhouse":
                qa = f"SELECT count() FROM (SELECT c1, c2, c3 FROM t0 GROUP BY c1, c2, c3 HAVING {pred});"
                qb = f"SELECT count() FROM (SELECT c1, c2, c3 FROM (SELECT c1, c2, c3 FROM t0 GROUP BY c1, c2, c3) sub WHERE {pred});"
            else:
                qa = f"SELECT COUNT(*) FROM (SELECT c1, c2, c3 FROM t0 GROUP BY c1, c2, c3 HAVING {pred}) sub;"
                qb = f"SELECT COUNT(*) FROM (SELECT c1, c2, c3 FROM (SELECT c1, c2, c3 FROM t0 GROUP BY c1, c2, c3) sub0 WHERE {pred}) sub1;"
        elif mr == "distinct":
            if dbms == "clickhouse":
                qa = f"SELECT uniqExact(c0) FROM t0;"
                qb = f"SELECT count() FROM t0;"
            else:
                qa = f"SELECT COUNT(DISTINCT c0) FROM t0;"
                qb = f"SELECT COUNT(*) FROM t0;"

        # Execute and verify oracle
        try:
            t0 = time.time()
            res_a = execute_query(conn, dbms, qa)
            res_b = execute_query(conn, dbms, qb)
            exec_time_ms = (time.time() - t0) * 1000.0

            # Compute sum if union
            val_a = res_a[0][0] if res_a else 0
            if mr == "tlp_where":
                val_b = sum(r[0] for r in res_b) if res_b else 0
            else:
                val_b = res_b[0][0] if res_b else 0

            # Check equivalence
            if int(val_a) != int(val_b):
                print(f"[!] POTENTIAL ANOMALY ON {dbms} (MR: {mr}): QA={val_a}, QB={val_b}")
                continue

            # Save standalone files
            pid = f"{valid_count:05d}"
            fa = out_inputs_dir / f"{pid}_a.sql"
            fb = out_inputs_dir / f"{pid}_b.sql"
            fa.write_text(f"-- MTEval {dbms.upper()} Pair {pid} (QA - {mr})\n{qa}\n")
            fb.write_text(f"-- MTEval {dbms.upper()} Pair {pid} (QB - {mr})\n{qb}\n")

            pairs_meta.append({
                "pair_id": pid,
                "mr": mr,
                "predicate": pred,
                "query_a": qa,
                "query_b": qb,
                "expected_count": int(val_a),
                "exec_time_ms": round(exec_time_ms, 2)
            })
            valid_count += 1
            if valid_count % 100 == 0 or valid_count == n_pairs:
                print(f"    [{valid_count}/{n_pairs}] Verified {mr} pairs on {dbms}...")
        except Exception as e:
            if dbms == "postgres":
                try:
                    conn.rollback()
                except Exception:
                    pass
            continue

    print(f"[✓] Successfully generated and verified {len(pairs_meta)} metamorphic pairs on {dbms}.")
    return pairs_meta

def main():
    parser = argparse.ArgumentParser(description="Multi-DBMS Metamorphic Test Harvester")
    parser.add_argument("--dbms", choices=["postgres", "mysql", "clickhouse"], required=True)
    parser.add_argument("--pairs", type=int, default=1000, help="Number of pairs to generate")
    parser.add_argument("--out", type=Path, required=True, help="Subject output directory")
    args = parser.parse_args()

    conn = get_connection(args.dbms)
    setup_dbms_tables(conn, args.dbms)
    pairs = generate_metamorphic_pairs(conn, args.dbms, args.pairs, args.out / "inputs")
    with open(args.out / "pairs.json", "w", encoding="utf-8") as f:
        json.dump(pairs, f, indent=2)

if __name__ == "__main__":
    main()
