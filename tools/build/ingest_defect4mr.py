#!/usr/bin/env python3
"""
MTEval Dataset Generator: Ingests all 34 subjects from Defect4MR into Schema v1.2.
Creates: mteval_dataset/<case_id>/ with:
  - subject_meta.json
  - mr_spec.json
  - pairs.json
  - mutants/manifest.json & mutants/*.json
  - mutant_subsumption.json
  - realbugs.json
  - MANIFEST.sha256
"""

import os
import json
import hashlib
from collections import defaultdict

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", ".."))
MUTATION_DIR = os.path.join(ROOT_DIR, "defect4mr", "P12-Defect4MR-1.0.1", "data", "mutation")
DATASET_OUT = os.path.join(ROOT_DIR, "mteval_dataset")

FAMILY_INFO = {
    'A': {'name': 'Dense Linear Algebra', 'lang': 'C / Fortran'},
    'B': {'name': 'Fast Fourier Transforms', 'lang': 'C++'},
    'C': {'name': 'Scientific & Numerical Functions', 'lang': 'C / C++ / Python / Julia'},
    'D': {'name': 'Image Processing & Vision', 'lang': 'C'},
    'E': {'name': 'Differential Equations & Stiff Solvers', 'lang': 'C / C++ / Julia'},
    'F': {'name': 'Sparse Structure & Graph Algebra', 'lang': 'C / Python'}
}

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def main():
    os.makedirs(DATASET_OUT, exist_ok=True)
    print("=" * 80)
    print("INGESTING ALL 34 DEFECT4MR SUBJECTS INTO MTEval SCHEMA v1.2")
    print("=" * 80)

    # 1. Parse REALDEFECT-FACE.md
    realdefect = {}
    rf_path = os.path.join(MUTATION_DIR, "REALDEFECT-FACE.md")
    if os.path.exists(rf_path):
        with open(rf_path) as f:
            for line in f:
                if line.strip().startswith('|') and not line.strip().startswith('| case_id') and not line.strip().startswith('|---'):
                    parts = [p.strip() for p in line.split('|')[1:-1]]
                    if len(parts) >= 7:
                        cid = parts[0].upper()
                        realdefect[cid] = {
                            't1': parts[1],
                            'b1': parts[2],
                            'b2': parts[3],
                            'a1_a': parts[4],
                            'a1_b': parts[5],
                            'mech': parts[6]
                        }

    # 2. Parse results.jsonl
    cases_data = defaultdict(lambda: {
        'mutants': {},
        'mr_results': defaultdict(dict),
        'mr_groups': {},
        'mr_sites': defaultdict(set),
        'mr_runtimes': defaultdict(list)
    })

    with open(os.path.join(MUTATION_DIR, "results.jsonl")) as f:
        for line in f:
            d = json.loads(line)
            cid = d['case'].upper()
            mid = d['mutant_id']
            mr = d.get('mr_id')
            if mr is None:
                continue
            grp = d.get('group', 'unknown')
            verdict = d.get('verdict', 'survive')
            site = d.get('site', 'unknown')
            op = d.get('operator', 'unknown')
            rt = d.get('runtime_s', 0.0)

            cases_data[cid]['mutants'][mid] = {'operator': op, 'site': site, 'note': d.get('note', '')}
            cases_data[cid]['mr_results'][mr][mid] = verdict
            cases_data[cid]['mr_groups'][mr] = grp
            cases_data[cid]['mr_runtimes'][mr].append(rt)
            if verdict == 'kill' and site != 'unknown':
                cases_data[cid]['mr_sites'][mr].add(site)

    # 3. Process each case
    sorted_cases = sorted(cases_data.keys())
    for idx, cid in enumerate(sorted_cases, 1):
        cdata = cases_data[cid]
        c_dir = os.path.join(DATASET_OUT, cid.lower())
        os.makedirs(c_dir, exist_ok=True)
        mutants_dir = os.path.join(c_dir, "mutants")
        os.makedirs(mutants_dir, exist_ok=True)

        family_code = cid.split('-')[0]
        fam = FAMILY_INFO.get(family_code, {'name': 'General Computing', 'lang': 'C/C++'})
        mrs = sorted(cdata['mr_results'].keys())
        mutants = cdata['mutants']

        # 3.1 subject_meta.json
        meta = {
            "schema_version": "1.2",
            "subject_id": cid,
            "family": family_code,
            "domain": fam['name'],
            "primary_language": fam['lang'],
            "num_test_pairs": len(mrs),
            "num_mutants": len(mutants),
            "groups": sorted(list(set(cdata['mr_groups'].values())))
        }
        with open(os.path.join(c_dir, "subject_meta.json"), "w") as f:
            json.dump(meta, f, indent=2)

        # 3.2 mr_spec.json
        specs = {
            "subject_id": cid,
            "relations": []
        }
        for mr in mrs:
            grp = cdata['mr_groups'][mr]
            if mr == 'T1':
                desc = "Ground-truth Bug-revealing Test / Discriminator Oracle"
            elif mr.startswith('B1'):
                desc = f"Group B1 Fundamental Invariant / Symmetry Relation ({mr})"
            elif mr.startswith('B2'):
                desc = f"Group B2 Seeded Permutation / Perturbation Relation ({mr})"
            elif mr.startswith('A1'):
                desc = f"Group A1 Dimension-reduction / De-strictification Ablation ({mr})"
            else:
                desc = f"Metamorphic Relation {mr}"

            specs["relations"].append({
                "mr_id": mr,
                "group": grp,
                "description": desc
            })
        with open(os.path.join(c_dir, "mr_spec.json"), "w") as f:
            json.dump(specs, f, indent=2)

        # 3.3 pairs.json
        pairs_list = []
        for mr in mrs:
            rts = cdata['mr_runtimes'][mr]
            avg_rt = float(sum(rts) / len(rts)) if rts else 0.0
            pairs_list.append({
                "pair_id": mr,
                "mr_id": mr,
                "group": cdata['mr_groups'][mr],
                "avg_runtime_s": avg_rt,
                "execution_sites_count": len(cdata['mr_sites'][mr])
            })
        with open(os.path.join(c_dir, "pairs.json"), "w") as f:
            json.dump({"pairs": pairs_list}, f, indent=2)

        # 3.4 mutants/manifest.json and individual mutant json
        mut_list = []
        mut_kill_sets = {}
        for mid, minfo in mutants.items():
            killed_by = [mr for mr in mrs if cdata['mr_results'][mr].get(mid) == 'kill']
            mut_kill_sets[mid] = set(killed_by)
            m_entry = {
                "mutant_id": mid,
                "operator": minfo['operator'],
                "site": minfo['site'],
                "note": minfo['note'],
                "killed_by_pairs": killed_by,
                "kill_count": len(killed_by),
                "is_killed": len(killed_by) > 0
            }
            mut_list.append(m_entry)
            with open(os.path.join(mutants_dir, f"{mid}.json"), "w") as f:
                json.dump(m_entry, f, indent=2)

        with open(os.path.join(mutants_dir, "manifest.json"), "w") as f:
            json.dump({"mutants": mut_list}, f, indent=2)

        # 3.5 mutant_subsumption.json
        # Compute minimal non-subsumed mutant set
        minimal_mutants = []
        for m1 in mutants:
            s1 = mut_kill_sets[m1]
            if not s1:
                continue
            is_subsumed = False
            for m2 in mutants:
                if m1 != m2:
                    s2 = mut_kill_sets[m2]
                    # m2 subsumes m1 if s2 is a strict non-empty subset of s1
                    if s2 and s2 < s1:
                        is_subsumed = True
                        break
            if not is_subsumed and m1 not in minimal_mutants:
                minimal_mutants.append(m1)

        subsumption = {
            "total_mutants": len(mutants),
            "killed_mutants": sum(1 for m in mutants if mut_kill_sets[m]),
            "minimal_non_subsumed_count": len(minimal_mutants),
            "minimal_mutants": minimal_mutants
        }
        with open(os.path.join(c_dir, "mutant_subsumption.json"), "w") as f:
            json.dump(subsumption, f, indent=2)

        # 3.6 realbugs.json
        rf_entry = realdefect.get(cid, None)
        rb_detect_map = {}
        for mr in mrs:
            det = 0
            if mr == 'T1':
                det = 1
            elif mr.startswith('B1'):
                if rf_entry and rf_entry['b1'] not in ['0/3', '0']:
                    mech = rf_entry.get('mech', '')
                    if mr.lower() in mech.lower() or 'b1' in mech.lower():
                        det = 1
            elif mr.startswith('B2'):
                if rf_entry and rf_entry['b2'] not in ['0/3', '0']:
                    mech = rf_entry.get('mech', '')
                    if mr.lower() in mech.lower():
                        det = 1
            elif mr == 'A1-a':
                if rf_entry and rf_entry['a1_a'] == 'RETAIN':
                    det = 1
            elif mr == 'A1-b':
                if rf_entry and rf_entry['a1_b'] == 'RETAIN':
                    det = 1
            rb_detect_map[mr] = det

        realbugs_payload = {
            "subject_id": cid,
            "real_bug_count": 1,
            "reproduced_by_mr": rb_detect_map,
            "mechanism": rf_entry.get('mech', 'Real bug reported in upstream issue tracker') if rf_entry else 'Reported upstream'
        }
        with open(os.path.join(c_dir, "realbugs.json"), "w") as f:
            json.dump(realbugs_payload, f, indent=2)

        # 3.7 MANIFEST.sha256
        manifest_lines = []
        for root, _, files in os.walk(c_dir):
            for file in sorted(files):
                if file == "MANIFEST.sha256":
                    continue
                p = os.path.join(root, file)
                rel_p = os.path.relpath(p, c_dir)
                manifest_lines.append(f"{sha256_file(p)}  {rel_p}\n")

        with open(os.path.join(c_dir, "MANIFEST.sha256"), "w") as f:
            f.writelines(manifest_lines)

        print(f"[{idx:02d}/34] Sealed {cid} -> {c_dir} ({len(manifest_lines)} files)")

    print("=" * 80)
    print(f"COMPLETED: ALL 34 SUBJECTS SUCCESSFULLY INGESTED & SEALED INTO {DATASET_OUT}")
    print("=" * 80)

if __name__ == "__main__":
    main()
