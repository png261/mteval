# Dataset audit (read-only) vs Team 1 table

Data: `$MTEVAL_DATA_DIR/subjects`

## 1. Side by side

| subject | pairs (T1 / pkg) | valid | mutants T1 | mutants_all | population | killed T1 | killed_any | killed (valid pairs) | killed strict | killed or crashed | meta killed_after | match? |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| sqlite | 6000 / 6000 | 6000 | 19328 | 19328 | 19361 | 960 | 960 | 960 | 732 | 1938 | 960 | ✓ |
| duckdb | 6000 / 6000 | 5990 | 14328 | 14328 | 14363 | 940 | 940 | 940 | 613 | 1740 | 940 | ✓ |
| z3 | 3000 / 3000 | 2138 | 6628 | 6628 | 6628 | 125 | 125 | 125 | 125 | 480 | 125 | ✓ |
| grep | 3000 / 3000 | 3000 | 2986 | 2986 | 2986 | 368 | 368 | 368 | 368 | 607 | 368 | ✓ |
| tcas | 4089 / 4089 | 4082 | 87 | 87 | 87 | 49 | 49 | 49 | 49 | 50 | 49 | ✓ |
| schedule | 6033 / 6033 | 5551 | 83 | 83 | 83 | 49 | 49 | 49 | 49 | 59 | 49 | ✓ |
| schedule2 | 6176 / 6176 | 5936 | 124 | 124 | 124 | 42 | 42 | 42 | 42 | 52 | 42 | ✓ |
| print_tokens | 6673 / 6673 | 6384 | 158 | 158 | 158 | 72 | 72 | 72 | 72 | 76 | 72 | ✓ |
| print_tokens2 | 6651 / 6651 | 6067 | 157 | 157 | 157 | 64 | 64 | 64 | 64 | 76 | 64 | ✓ |
| replace | 3007 / 3007 | 2997 | 303 | 303 | 303 | 121 | 121 | 121 | 121 | 139 | 121 | ✓ |
| totinfo | 1463 / 1463 | 1459 | 221 | 221 | 221 | 89 | 89 | 89 | 89 | 101 | 89 | ✓ |

## 2. Where could Team 1's numbers come from?

## 3. Per-subject details

### sqlite

- manifest: 31349/31349 files OK; extracted size 2631.1 MB (Team 1 .tar.gz 761.3 MB)
- pair status: {'pass': 6000}; pairs per MR: {'norec': 1000, 'where': 1000, 'having': 1000, 'groupby': 1000, 'distinct': 1000, 'aggregate': 1000}
- mutant status: {'ok': 19328}; equivalent 0; reached 6112
- faults: 0 (built —, detected —, detected strictly by a valid pair —); realbugs 84 {'ok': 83, "build_fail:Command '['gcc', '-O0', '-DSQLITE_ENABLE_LOAD_EXTENSION=1', '-DSQLITE_ENABLE_COLUMN_METADATA', '-DSQLITE_ENABLE_FTS3', '-DSQLITE_ENABLE_FTS3_PARENTHESIS', '-DSQLITE_ENABLE_FTS4', '-DSQLITE_ENABLE_FTS5', '-DSQLITE_ENABLE_RTREE', '-DSQLITE_ENABLE_GEOPOLY', '-DSQLITE_ENABLE_STAT4', '-DSQLITE_ENABLE_DBSTAT_VTAB', '-DSQLITE_ENABLE_MATH_FUNCTIONS', '-DSQLITE_ENABLE_JSON1', '-DSQLITE_THREADSAFE=1', '-DSQLITE_DEFAULT_MEMSTATUS=0', '-DSQLITE_MAX_VARIABLE_NUMBER=250000', '-DSQLITE_MAX_LENGTH=2147483647', '-DSQLITE_MAX_COLUMN=32767', '-o', '/home/nguyendinhquy/chi/sqlite_realbugs/cache/db9acef14d492121/sqlite3', 'shell.c', 'sqlite3.c', '-lpthread', '-ldl', '-lm']' returned non-zero exit status 1.": 1}, with detecting pairs 1

### duckdb

- manifest: 26345/26345 files OK; extracted size 1526.2 MB (Team 1 .tar.gz 753.7 MB)
- pair status: {'pass': 5990, 'fail': 10}; pairs per MR: {'norec': 1000, 'where': 1000, 'having': 1000, 'groupby': 1000, 'distinct': 1000, 'aggregate': 1000}
- mutant status: {'ok': 14328}; equivalent 0; reached 4053
- faults: 0 (built —, detected —, detected strictly by a valid pair —)

### z3

- manifest: 12642/12642 files OK; extracted size 901.4 MB (Team 1 .tar.gz 595.5 MB)
- pair status: {'pass': 2138, 'nondet_or_status': 154, 'cov_empty': 2, 'fail': 706}; pairs per MR: {'fusion_sat': 1000, 'fusion_unsat': 1000, 'sae': 1000}
- mutant status: {'ok': 6628}; equivalent 0; reached 1306
- faults: 0 (built —, detected —, detected strictly by a valid pair —)

### grep

- manifest: 3000/3000 files OK; extracted size 37.4 MB (Team 1 .tar.gz 23.0 MB)
- pair status: {'pass': 3000}; pairs per MR: {'xie_mr1': 500, 'xie_mr2': 500, 'xie_mr3': 500, 'cao_mr1': 500, 'cao_mr3': 500, 'cao_mr6': 500}
- mutant status: {'ok': 2986}; equivalent 0; reached 1586
- faults: 1 (built 1, detected 0, detected strictly by a valid pair 0)

### tcas

- manifest: 140/140 files OK; extracted size 12.9 MB (Team 1 .tar.gz 0.8 MB)
- pair status: {'pass': 4082, 'fail': 7}; pairs per MR: {'xie_mr1': 1559, 'xie_mr2': 1474, 'xie_mr3': 1056}
- mutant status: {'ok': 87}; equivalent 0; reached 80
- faults: 41 (built 41, detected 38, detected strictly by a valid pair 38)

### schedule

- manifest: 6137/6137 files OK; extracted size 26.4 MB (Team 1 .tar.gz 4.9 MB)
- pair status: {'pass': 5551, 'fail': 482}; pairs per MR: {'xie_mr1': 2050, 'xie_mr2': 1923, 'xie_mr3': 2060}
- mutant status: {'ok': 83}; equivalent 0; reached 83
- faults: 9 (built 9, detected 5, detected strictly by a valid pair 5)

### schedule2

- manifest: 6322/6322 files OK; extracted size 27.1 MB (Team 1 .tar.gz 5.4 MB)
- pair status: {'pass': 5936, 'fail': 240}; pairs per MR: {'xie_mr1': 2106, 'xie_mr2': 1972, 'xie_mr3': 2098}
- mutant status: {'ok': 124}; equivalent 0; reached 124
- faults: 10 (built 10, detected 5, detected strictly by a valid pair 5)

### print_tokens

- manifest: 6850/6850 files OK; extracted size 26.1 MB (Team 1 .tar.gz 5.2 MB)
- pair status: {'pass': 6384, 'fail': 289}; pairs per MR: {'xie_mr1': 2550, 'xie_mr3': 2911, 'xie_mr2': 1212}
- mutant status: {'ok': 158}; equivalent 0; reached 149
- faults: 7 (built 7, detected 3, detected strictly by a valid pair 3)

### print_tokens2

- manifest: 6830/6830 files OK; extracted size 28.9 MB (Team 1 .tar.gz 6.0 MB)
- pair status: {'pass': 6067, 'fail': 573, 'cov_corrupt': 11}; pairs per MR: {'xie_mr1': 2543, 'xie_mr3': 2903, 'xie_mr2': 1205}
- mutant status: {'ok': 157}; equivalent 0; reached 151
- faults: 10 (built 10, detected 6, detected strictly by a valid pair 6)

### replace

- manifest: 350/350 files OK; extracted size 13.4 MB (Team 1 .tar.gz 3.8 MB)
- pair status: {'pass': 2997, 'fail': 10}; pairs per MR: {'xie_mr1': 1308, 'xie_mr2': 1149, 'xie_mr3': 550}
- mutant status: {'ok': 303}; equivalent 0; reached 292
- faults: 32 (built 32, detected 7, detected strictly by a valid pair 7)

### totinfo

- manifest: 1719/1719 files OK; extracted size 8.7 MB (Team 1 .tar.gz 1.4 MB)
- pair status: {'pass': 1459, 'fail': 4}; pairs per MR: {'xie_mr1': 517, 'xie_mr2': 432, 'xie_mr3': 514}
- mutant status: {'ok': 221}; equivalent 0; reached 212
- faults: 23 (built 23, detected 11, detected strictly by a valid pair 11)
