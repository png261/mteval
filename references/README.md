# Reference

PDFs of the papers the team collected, read and used for the study. Titles and topics below were checked against the first page of each PDF.

| Paper (file) | Title | Relevance to MTEval |
|:---|:---|:---|
| [Chen, Cheung, Yiu 1998](06_Chen_Cheung_Yiu_1998.pdf) | *Metamorphic Testing: A New Approach for Generating Next Test Cases* (HKUST tech report) | Original definition of metamorphic testing and metamorphic relations. |
| [Fu et al. 2024](13_Fu_kMR_arXiv2024.pdf) | *Test Adequacy for Metamorphic Testing: Criteria, Measurement, and Implication* (arXiv) | Adequacy criteria for MT (incl. k-MR coverage); closest prior work. |
| [Ba, Jiang, Rigger 2026](03_Ba_Jiang_Rigger_MetamorphicCoverage_ISSTA2026.pdf) | *Metamorphic Coverage* (ISSTA 2026) | Shows code coverage under-measures validated code in MT; motivates the C_diff / common-path-blindness idea. |
| [Rigger, Su 2020 (NoREC)](22_Rigger_Su_NoREC_FSE2020.pdf) | *Detecting Optimization Bugs in Database Engines via Non-Optimizing Reference Engine Construction* (FSE 2020) | MR-style DBMS testing approach used for the SQLite / DuckDB subjects. |
| [Rigger, Su 2020 (TLP)](23_Rigger_Su_TLP_OOPSLA2020.pdf) | *Finding Bugs in Database Systems via Query Partitioning* (OOPSLA 2020) | Query-partitioning oracles (incl. TLP) for DBMS logic bugs; source of the SQLancer MRs. |
| [Inozemtseva, Holmes 2014](16_Inozemtseva_Holmes_ICSE2014.pdf) | *Coverage Is Not Strongly Correlated with Test Suite Effectiveness* (ICSE 2014) | Motivates meta-evaluating coverage criteria against fault detection. |
| [Chekam et al. 2017](05_Chekam_ICSE2017.pdf) | *An Empirical Study on Mutation, Statement and Branch Coverage Fault Revelation that Avoids the Unreliable Clean Program Assumption* (ICSE 2017) | Compares mutation, statement and branch coverage as fault-revelation predictors. |
| [Just et al. 2014](18_Just_mutants_real_faults_FSE2014.pdf) | *Are Mutants a Valid Substitute for Real Faults in Software Testing?* (FSE 2014) | Justifies mutants as ground truth and the need for real-defect data (Defect4MR). |
| [Jia, Harman 2011](17_Jia_Harman_TSE2011.pdf) | *An Analysis and Survey of the Development of Mutation Testing* (TSE) | Background survey on mutation testing. |
| [Denisov, Pankevich 2018](09_Denisov_Mull_ICSTW2018.pdf) | *Mull It Over: Mutation Testing Based on LLVM* (ICSTW 2018) | Mull, the tool used to generate mutants for the C/C++ subjects. |
| [Feldt et al. 2016](12_Feldt_TestSetDiameter_ICST2016.pdf) | *Test Set Diameter: Quantifying the Diversity of Sets of Test Cases* (ICST 2016) | Basis of the diversity metrics (D_exec, D_dist). |
| [Arcuri, Briand 2014](02_Arcuri_Briand_STVR2014.pdf) | *A Hitchhiker's Guide to Statistical Tests for Assessing Randomized Algorithms in Software Engineering* (STVR 2014) | Statistical-testing guidance for the inference / significance analysis. |

## Conventions

- Store one PDF per paper as `NN_FirstAuthor[_SecondAuthor]_ShortTitle_VenueYear.pdf`.
- Add a row to the table above when adding a paper; the table is ordered by topic, not by file number.
