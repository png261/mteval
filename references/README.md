# Reference

The papers the team collected, read and used for the study. Each row links to the paper by its DOI. The repository does not store the PDFs of other authors' papers, because most of them may not be redistributed (removed on 23/12/2026; the titles below had been checked against the first page of each PDF).

| Paper (DOI) | Title | Relevance to MTEval |
|:---|:---|:---|
| [Chen, Cheung, Yiu 1998](https://doi.org/10.48550/arXiv.2002.12543) | *Metamorphic Testing: A New Approach for Generating Next Test Cases* (HKUST tech report; posted as arXiv:2002.12543) | Original definition of metamorphic testing and metamorphic relations. |
| [Fu et al. 2024](https://doi.org/10.48550/arXiv.2412.20692) | *Test Adequacy for Metamorphic Testing: Criteria, Measurement, and Implication* (arXiv) | Adequacy criteria for MT (incl. k-MR coverage); closest prior work. |
| [Cao et al. 2013](https://doi.org/10.1109/QSIC.2013.43) | *On the Correlation between the Effectiveness of Metamorphic Relations and Dissimilarities of Test Case Executions* (QSIC 2013) | Source of the execution-distance measure BCMD. |
| [Giramata et al. 2025](https://doi.org/10.1109/AITest66680.2025.00031) | *Efficient Fairness Testing in Large Language Models: Prioritizing Metamorphic Relations for Bias Detection* (IEEE AITest 2025) | Source of the text-diversity measure TD. |
| [Ba, Jiang, Rigger 2026](https://doi.org/10.1145/3832104) | *Metamorphic Coverage* (ISSTA 2026) | Shows code coverage under-measures validated code in MT; motivates the differential measures (MC and its variants). |
| [Rigger, Su 2020 (NoREC)](https://doi.org/10.1145/3368089.3409710) | *Detecting Optimization Bugs in Database Engines via Non-Optimizing Reference Engine Construction* (FSE 2020) | MR-style DBMS testing approach used for the SQLite / DuckDB subjects. |
| [Rigger, Su 2020 (TLP)](https://doi.org/10.1145/3428279) | *Finding Bugs in Database Systems via Query Partitioning* (OOPSLA 2020) | Query-partitioning oracles (incl. TLP) for DBMS logic bugs; source of the SQLancer MRs. |
| [Inozemtseva, Holmes 2014](https://doi.org/10.1145/2568225.2568271) | *Coverage Is Not Strongly Correlated with Test Suite Effectiveness* (ICSE 2014) | Motivates meta-evaluating coverage criteria against fault detection. |
| [Chen et al. 2020](https://doi.org/10.1145/3324884.3416667) | *Revisiting the Relationship between Fault Detection, Test Adequacy Criteria, and Test Set Size* (ASE 2020) | Critique of stratifying by suite size; answered in the threats to validity. |
| [Zhang et al. 2019](https://doi.org/10.1109/ICST.2019.00033) | *Do Pseudo Test Suites Lead to Inflated Correlation in Measuring Test Effectiveness?* (ICST 2019) | Sampled (pseudo) test suites can inflate correlations; a limit of our suite sampling. |
| [Chekam et al. 2017](https://doi.org/10.1109/ICSE.2017.61) | *An Empirical Study on Mutation, Statement and Branch Coverage Fault Revelation that Avoids the Unreliable Clean Program Assumption* (ICSE 2017) | Compares mutation, statement and branch coverage as fault-revelation predictors. |
| [Just et al. 2014](https://doi.org/10.1145/2635868.2635929) | *Are Mutants a Valid Substitute for Real Faults in Software Testing?* (FSE 2014) | Justifies mutants as ground truth and the need for real-defect data (Defect4MR). |
| [Jia, Harman 2011](https://doi.org/10.1109/TSE.2010.62) | *An Analysis and Survey of the Development of Mutation Testing* (TSE) | Background survey on mutation testing. |
| [Denisov, Pankevich 2018](https://doi.org/10.1109/ICSTW.2018.00024) | *Mull It Over: Mutation Testing Based on LLVM* (ICSTW 2018) | Mull, the tool used to generate mutants for the C/C++ subjects. |
| [Feldt et al. 2016](https://doi.org/10.1109/ICST.2016.33) | *Test Set Diameter: Quantifying the Diversity of Sets of Test Cases* (ICST 2016) | Basis of the diversity measure TSDm. |
| [Arcuri, Briand 2014](https://doi.org/10.1002/stvr.1486) | *A Hitchhiker's Guide to Statistical Tests for Assessing Randomized Algorithms in Software Engineering* (STVR 2014) | Statistical-testing guidance for the inference / significance analysis. |

## Literature search (2026-12-20)

Run to check the claim that no prior work compares several MT criteria on the same per-pair data with suite size controlled (paper, Section II, Related Work). It was run after the claim had been written, so it checks the claim and was not its original basis. It did not cover IEEE Xplore or the ACM DL directly; these two were searched on 2026-12-24 (next section). Of the 95 records, 45 were excluded on their title alone.

| Source | Query | Records |
|:---|:---|:---|
| OpenAlex | title contains `metamorphic` and one of: adequacy, coverage, diversity, prioritization / prioritizing / prioritisation, effectiveness, "mutation analysis", "fault detection", "relation selection" | 86 |
| arXiv | title contains `metamorphic` and one of: testing, relation(s), coverage, test; abstract contains one of: adequacy, "mutation score", prioritization, "coverage criteria", "fault detection" | 20 |

95 distinct records remain after removing duplicate titles. A record is relevant if it compares at least two adequacy criteria for MT against fault detection or mutation score on the same test pairs. Screening used the title and, for the closest records, the abstract; the seven closest records without an abstract in OpenAlex were read on 2026-12-23 (abstract from the publisher page; for Srinivasan and Kanewala, the full text of the preprint arXiv:2209.00162), and none meets the condition; the decision for each record is in [literature_search_2026-12-20.csv](literature_search_2026-12-20.csv). No record meets the condition, apart from the MTEval dataset itself.

## Supplementary search (2026-12-24)

The OpenAlex query was repeated, on titles, on the two publisher databases, with the access of the university library (IEEE Xplore) and the open ACM Digital Library.

| Source | Query | Records | Already among the 95 | New |
|:---|:---|:---|:---|:---|
| IEEE Xplore | "Document Title" contains `metamorphic` and one of the ten terms of the OpenAlex query | 22 | 22 | 0 |
| ACM Digital Library | `Title:(metamorphic) AND Title:(...)` with the same ten terms; the search also matches word variants such as "effective" and "metamorphosis" | 25 | 18 | 7 |

Of the 7 new records, 3 are not about metamorphic testing. The abstracts of the other 4 were read: a doctoral thesis that compares ways to prioritize metamorphic relations (Srinivasan; its paper version is among the 95) and three papers that propose or present MT techniques. None meets the condition; the decision for each is in [literature_search_2026-12-24.csv](literature_search_2026-12-24.csv). Not searched: Scopus (the team has no access), Web of Science and Google Scholar.

## Conventions

- Do not commit PDFs of other authors' papers; link each paper by its DOI (or arXiv identifier) and keep its entry in [`references.bib`](../paper/content/references.bib).
- Add a row to the table above when adding a paper; the table is ordered by topic.
