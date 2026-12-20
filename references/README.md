# Reference

PDFs of the papers the team collected, read and used for the study. Titles and topics below were checked against the first page of each PDF.

| Paper (file) | Title | Relevance to MTEval |
|:---|:---|:---|
| [Chen, Cheung, Yiu 1998](Chen_Cheung_Yiu_1998.pdf) | *Metamorphic Testing: A New Approach for Generating Next Test Cases* (HKUST tech report) | Original definition of metamorphic testing and metamorphic relations. |
| [Fu et al. 2024](Fu_kMR_arXiv2024.pdf) | *Test Adequacy for Metamorphic Testing: Criteria, Measurement, and Implication* (arXiv) | Adequacy criteria for MT (incl. k-MR coverage); closest prior work. |
| [Ba, Jiang, Rigger 2026](Ba_Jiang_Rigger_MetamorphicCoverage_ISSTA2026.pdf) | *Metamorphic Coverage* (ISSTA 2026) | Shows code coverage under-measures validated code in MT; motivates the C_diff / common-path-blindness idea. |
| [Rigger, Su 2020 (NoREC)](Rigger_Su_NoREC_FSE2020.pdf) | *Detecting Optimization Bugs in Database Engines via Non-Optimizing Reference Engine Construction* (FSE 2020) | MR-style DBMS testing approach used for the SQLite / DuckDB subjects. |
| [Rigger, Su 2020 (TLP)](Rigger_Su_TLP_OOPSLA2020.pdf) | *Finding Bugs in Database Systems via Query Partitioning* (OOPSLA 2020) | Query-partitioning oracles (incl. TLP) for DBMS logic bugs; source of the SQLancer MRs. |
| [Inozemtseva, Holmes 2014](Inozemtseva_Holmes_ICSE2014.pdf) | *Coverage Is Not Strongly Correlated with Test Suite Effectiveness* (ICSE 2014) | Motivates meta-evaluating coverage criteria against fault detection. |
| [Chekam et al. 2017](Chekam_ICSE2017.pdf) | *An Empirical Study on Mutation, Statement and Branch Coverage Fault Revelation that Avoids the Unreliable Clean Program Assumption* (ICSE 2017) | Compares mutation, statement and branch coverage as fault-revelation predictors. |
| [Just et al. 2014](Just_mutants_real_faults_FSE2014.pdf) | *Are Mutants a Valid Substitute for Real Faults in Software Testing?* (FSE 2014) | Justifies mutants as ground truth and the need for real-defect data (Defect4MR). |
| [Jia, Harman 2011](Jia_Harman_TSE2011.pdf) | *An Analysis and Survey of the Development of Mutation Testing* (TSE) | Background survey on mutation testing. |
| [Denisov, Pankevich 2018](Denisov_Mull_ICSTW2018.pdf) | *Mull It Over: Mutation Testing Based on LLVM* (ICSTW 2018) | Mull, the tool used to generate mutants for the C/C++ subjects. |
| [Feldt et al. 2016](Feldt_TestSetDiameter_ICST2016.pdf) | *Test Set Diameter: Quantifying the Diversity of Sets of Test Cases* (ICST 2016) | Basis of the diversity metrics (D_exec, D_dist). |
| [Arcuri, Briand 2014](Arcuri_Briand_STVR2014.pdf) | *A Hitchhiker's Guide to Statistical Tests for Assessing Randomized Algorithms in Software Engineering* (STVR 2014) | Statistical-testing guidance for the inference / significance analysis. |

## Literature search (2026-12-20)

Run to check the claim that no prior work compares several MT criteria on the same per-pair data with suite size controlled (paper, Section II, Related Work). It does not cover IEEE Xplore, ACM DL or Google Scholar directly.

| Source | Query | Records |
|:---|:---|:---|
| OpenAlex | title contains `metamorphic` and one of: adequacy, coverage, diversity, prioritization / prioritizing / prioritisation, effectiveness, "mutation analysis", "fault detection", "relation selection" | 86 |
| arXiv | title contains `metamorphic` and one of: testing, relation(s), coverage, test; abstract contains one of: adequacy, "mutation score", prioritization, "coverage criteria", "fault detection" | 20 |

95 distinct records remain after removing duplicate titles. A record is relevant if it compares at least two adequacy criteria for MT against fault detection or mutation score on the same test pairs. Screening used the title and, for the closest records, the abstract when OpenAlex has one; the decision for each record is in [literature_search_2026-12-20.csv](literature_search_2026-12-20.csv). No record meets the condition, apart from the MTEval dataset itself.

## Conventions

- Store one PDF per paper as `FirstAuthor[_SecondAuthor]_ShortTitle_VenueYear.pdf` (no numeric prefix).
- Add a row to the table above when adding a paper; the table is ordered by topic.
