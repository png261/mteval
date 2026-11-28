"""Where each implemented method comes from: one `Source` per paper or per kind of use.

Metrics and meta-metrics import what they need from here (``source=BA_MC``), so a citation is
written once and the registry reference (docs/REGISTRY.md) stays consistent.  ``verified`` records
what the implementation was actually compared against; ``note`` records what could NOT be checked.

Last audited: 2026-11-25 (see the repo-root CHANGELOG.md).
"""

from mteval.provenance import Source

# ------------------------------------------------------------------ Ba, Jiang & Rigger
_BA = "Ba, Jiang & Rigger, Metamorphic Coverage, ISSTA 2026 (PACMSE 3), arXiv:2508.16307"
_BA_CODE = "https://github.com/nus-test/metamorphic_coverage"

BA_MC_LINE = Source(_BA, "faithful", "Sec. 4: MC(t) = Cov(t_a) xor Cov(t_b), MC(T) = union", "original-code", _BA_CODE,
                    "checked against diff_cov() in the artifact; the paper gives no denominator, the artifact divides by "
                    "gcovr's totals for src/, so the telemetry must list count-0 elements too")
BA_MC_BRANCH = Source(_BA, "faithful", "Sec. 4 / Q5: MC over branch outcomes", "original-code", _BA_CODE,
                      "gcovr branch keys (blockno, branchno) not checked against the gcovr JSON schema")
BA_MC_FUNC = Source(_BA, "faithful", "Sec. 4 / Q5: MC over functions", "original-code", _BA_CODE)
BA_C_DIFF = Source(_BA, "faithful", "Sec. 4: same quantity as MC_line", "original-code", _BA_CODE,
                   "duplicates MC_line; reads the 'lines' (or legacy 'elements') telemetry")
BA_HIT_DIFF = Source(_BA, "adapted", "artifact option metric_method=1 (hit-count difference)", "original-code", _BA_CODE,
                     "the option lives in the artifact, not in the paper text; nothing is weighted: an element counts when "
                     "its hit counts differ between the arms")
BA_CV = Source(_BA, "adapted", "Q2, Table 5: CV = sigma/mu (sample std, ddof=1)", "original-code", _BA_CODE,
               "reproduces Table 5 (SQLite 0.016203) from the artifact's spreadsheet; the paper takes the CV across testing "
               "methods within one program, here it is taken across the suites' metric scores")

# ------------------------------------------------------------------ Fu et al.
_FU = "Fu, Sun, Zhang & Liu, Test Adequacy for Metamorphic Testing: Criteria, Measurement, and Implication, arXiv:2412.20692"
FU_AKMR = Source(_FU, "faithful", "Defs. 1, 3-5, Eq. 3-5", "paper", "",
                 "no original code found; the paper evaluates statement/branch coverage and black-box criteria, "
                 "'func' is our extra base criterion")
FU_CKMR = Source(_FU, "adapted", "Def. 4", "paper", "",
                 "project extension: fraction of requirements with K_r = 1 (the paper's all-or-nothing criterion holds iff this is 1.0)")

# ------------------------------------------------------------------ Cao et al.
_CAO = ("Cao, Zhou & Chen, On the Correlation between the Effectiveness of Metamorphic Relations and "
        "Dissimilarities of Test Case Executions, QSIC 2013, doi:10.1109/QSIC.2013.43")
_CAO_NOTE = ("paper not accessible and no original code found: formula shape follows secondary descriptions "
             "(S/B = statement/branch, C/F = coverage/frequency, M/H = Manhattan/Hamming); aggregation over the suite's MGs is the mean")
CAO_BCMD = Source(_CAO, "faithful", "Coverage Manhattan distance on branches", "none", "",
                  _CAO_NOTE + "; the BCMD definition is quoted in Ba et al. (arXiv:2508.16307, Related Work) and matches")
CAO = Source(_CAO, "faithful", "Coverage / frequency distances", "none", "", _CAO_NOTE)

# ------------------------------------------------------------------ mutation / fault detection
_LIU = "Liu, Kuo, Towey & Chen, How Effectively Does Metamorphic Testing Alleviate the Oracle Problem?, IEEE TSE 40(1), 2014"
LIU_MS = Source(_LIU, "adapted", "mutation-based fault detection with the MR as oracle", "none", "",
                "mutation score where a pair kills a mutant by violating its MR; paper text not re-read")
LIU_MS_CRASH = Source(_LIU, "adapted", "crashes also reveal faults", "none", "",
                      "MS_mt where crashes/timeouts count as kills (Mull reports them that way); paper text not re-read")
LIU_MR_FDR = Source(_LIU, "adapted", "per-MR fault detection", "none", "",
                    "mean over the suite's MRs of the fraction of valid mutants killed by that MR's pairs; not Liu et al.'s exact computation")
AMMANN_MIN = Source("Ammann, Delamaro & Offutt, Establishing Theoretical Minimal Sets of Mutants, ICST 2014", "adapted",
                    "minimal (dynamic-subsumption) mutant set", "none", "",
                    "score over the minimal set (also motivated by Papadakis et al., ISSTA 2016); how Subject derives minimal_mask "
                    "from the kill matrix is not checked against Ammann et al.")
XIE_MUT = Source("Xie, Li, Chen, Zhang, Wang & Kudjo, MUT Model: a metric for characterizing metamorphic relations diversity, "
                 "Software Quality Journal 32, 2024, doi:10.1007/s11219-024-09689-x", "adapted", "MR diversity", "none",
                 "https://github.com/VinylLee/MUTModel",
                 "UNVERIFIED: the paper is paywalled and the artifact does not ship its analysis module, so the diversity "
                 "formula (Jaccard distance between the killed-mutant sets of two MRs, averaged) is our reading of the paper")

# ------------------------------------------------------------------ input-diversity / MR-coverage criteria
_FELDT = ("Feldt, Poulding, Clark & Yoo, Test Set Diameter: Quantifying the Diversity of Sets of Test Cases, "
          "ICST 2016, doi:10.1109/ICST.2016.33, arXiv:1506.03482")
FELDT_TSDM = Source(_FELDT, "adapted", "Sec. II, Eq. 4-5: NCD for multisets (greedy O(n^2) approximation, Cohen & Vitanyi)",
                    "original-code", "https://github.com/robertfeldt/InfoTheory.jl/blob/54510323/src/ncd.jl",
                    "line-for-line port of ncdl() with LibzCompressor (zlib level 9, no header subtraction, strings joined "
                    "without separator); adapted only in what one element is: one MT pair = source input + follow-up input "
                    "concatenated (the paper evaluates single-input tests). Suites with fewer than 2 pairs score 0 "
                    "(NCD of a singleton is 0 in the paper; the Julia code returns its -10 sentinel)")
_GIRAMATA = ("Giramata, Srinivasan, Gudivada & Kanewala, Efficient Fairness Testing in Large Language Models: Prioritizing "
             "Metamorphic Relations for Bias Detection, AITest 2025, doi:10.1109/AITest66680.2025.00031, arXiv:2505.07870")
GIRAMATA_CS = Source(_GIRAMATA, "adapted", "Sec. IV-B, cosine similarity (CS) component: D = 1 - cos(TF-IDF(src), TF-IDF(fu))",
                     "paper", "",
                     "no original code; only the model-free CS component of the paper's six-part FDS score (the NER, "
                     "embedding, sentiment and tone parts need LLM-oriented models and do not apply to program inputs). "
                     "TF-IDF follows sklearn's TfidfVectorizer defaults, fitted on the two documents of each pair (the paper "
                     "does not name the corpus). Suite score = mean over its pairs, as in the paper's sum_i D_i / n")
GIRAMATA_LD = Source(_GIRAMATA, "adapted", "Sec. IV-B, lexical diversity (LD) component, step 3: |unique words| / |total words|",
                     "paper", "",
                     "no original code; the paper's step 3 (unique/total) and step 4 (1 - unique/total) contradict each other, "
                     "we use step 3, which grows with diversity; words = sklearn's default token pattern, lower-cased")
_LIU24 = "Liu, Li, Tao & Zheng, Test Adequacy Criteria for Metamorphic Testing, QRS-C 2024, doi:10.1109/QRS-C63300.2024.00072"
LIU24_MTCOV = Source(_LIU24, "adapted", "MTcoverage (definition not seen)", "none", "",
                     "UNVERIFIED and PROVISIONAL: the paper is paywalled and no code was found; only the abstract was read. "
                     "Implemented as described in this project's slides: geometric mean over the pool's MRs of each MR's "
                     "statement coverage (union of source and follow-up lines of that MR's pairs in the suite). An MR with no "
                     "pair in the suite has coverage 0, so the score is 0. Replace once the paper's definition is checked")

CHEKAM17 = Source("Chekam, Papadakis, Le Traon & Harman, An Empirical Study on Mutation, Statement and Branch Coverage Fault "
                  "Revelation that Avoids the Unreliable Clean Program Assumption, ICSE 2017, doi:10.1109/ICSE.2017.61",
                  "adapted", "fault revelation probability of suites at high adequacy", "none", "",
                  "the paper compares P(fault revealed) of suites at a high adequacy level with random suites, per fault; here: "
                  "P(revealed | suite in the metric's top q) - P(revealed | any suite), averaged over faults; paper text not re-read")
CHEN20_STRAT = Source("Chen, Gopinath, Tadakamalla, Ernst, Holmes, Fraser, Ammann & Just, Revisiting the Relationship between "
                      "Fault Detection, Test Adequacy Criteria, and Test Set Size, ASE 2020, doi:10.1145/3324884.3416667",
                      "adapted", "compare criteria at equal adequacy rather than equal size", "none", "",
                      "abstract-level reading only; implemented as Kendall tau inside quantile strata of a control variable "
                      "(e.g. baseline coverage), weighted by stratum size")
HUI15_LEV = Source(_GIRAMATA, "adapted", "Sec. V baseline: normalised Levenshtein distance between source and follow-up input",
                   "paper", "", "input distance between source and follow-up is also the 'input distance' factor of Hui et al., "
                   "COMPSAC 2015 (doi:10.1109/COMPSAC.2015.179); uses rapidfuzz Levenshtein.normalized_distance; suite = mean over pairs")

# ------------------------------------------------------------------ textbook / standard
ZHU97 = Source("Zhu, Hall & May, Software Unit Test Coverage and Adequacy, ACM Computing Surveys 29(4), 1997", "standard",
               "structural coverage criteria", "none", "", "textbook definition over the telemetry's elements")

# ------------------------------------------------------------------ meta-metrics
KENDALL = Source("Kendall, The treatment of ties in ranking problems, Biometrika 33, 1945 (tau-b)", "standard", "", "library",
                 "https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.kendalltau.html", "scipy.stats.kendalltau")
SPEARMAN = Source("Spearman, The proof and measurement of association between two things, Am. J. Psychol. 15, 1904", "standard",
                  "", "library", "", "scipy.stats.spearmanr")
PEARSON = Source("Pearson, Notes on regression and inheritance in the case of two parents, Proc. R. Soc. Lond. 58, 1895", "standard",
                 "", "library", "", "scipy.stats.pearsonr")
SZEKELY = Source("Szekely, Rizzo & Bakirov, Measuring and testing dependence by correlation of distances, Ann. Statist. 35(6), 2007",
                 "standard", "distance correlation R(X,Y)", "library", "https://github.com/vnmabus/dcor",
                 "equals dcor.distance_correlation to 5e-15; this is the biased V-statistic (positive even for independent data at small n)")
COVER_THOMAS = Source("Cover & Thomas, Elements of Information Theory, 2nd ed., Wiley, 2006", "standard", "mutual information",
                      "none", "", "10-bin histogram estimate, biased upward for small n")
JUST14_PB = Source("Just, Jalali, Inozemtseva, Ernst, Holmes & Fraser, Are Mutants a Valid Substitute for Real Faults in Software "
                   "Testing?, FSE 2014", "adapted", "Sec. 3.3: point-biserial correlation", "paper", "",
                   "no original code found; the paper labels each (suite, fault) pair, here the label is 'aggregate fault score > 0'")
WENDT72 = Source("Wendt, Dealing with a common problem in social science: a simplified rank-biserial coefficient of correlation "
                 "based on the U statistic, Eur. J. Soc. Psychol. 2(4), 1972", "standard", "r = 2*AUC - 1", "paper", "",
                 "equals Wendt's formula and Cliff's delta on brute-force pairs")
VARGHA_DELANEY = Source("Vargha & Delaney, A critique and improvement of the CL common language effect size statistics, "
                        "J. Educ. Behav. Stat. 25(2), 2000", "adapted", "A12", "paper", "",
                        "A12 is the published statistic; splitting suites at the median score is this project's choice "
                        "(Just et al. 2014 compare passing vs failing suites instead)")
HANLEY_MCNEIL = Source("Hanley & McNeil, The meaning and use of the area under a receiver operating characteristic (ROC) curve, "
                       "Radiology 143(1), 1982", "adapted", "AUC = Mann-Whitney U / (n1*n2)", "library", "",
                       "equals sklearn roc_auc_score; the positive class 'fault score above the median' is this project's choice")
SOMERS = Source("Somers, A new asymmetric measure of association for ordinal variables, Am. Sociol. Rev. 27(6), 1962", "adapted",
                "Somers' D", "library", "", "(1 + D(faults | scores)) / 2 so that 0.5 = uninformative; matches scipy.stats.somersd")
KENDALL_PARTIAL = Source("Kendall, Partial rank correlation, Biometrika 32, 1942", "faithful",
                         "tau_xy.z = (tau_xy - tau_xz tau_yz) / sqrt((1 - tau_xz^2)(1 - tau_yz^2))", "paper", "",
                         "with ties the tau-b values are plugged in (as R's ppcor does), which differs slightly from tau-a")
PINGOUIN = Source("Vallat, Pingouin: statistics in Python, JOSS 3(31), 2018", "standard",
                  "Spearman partial correlation = Pearson partial correlation of the ranks", "library",
                  "https://github.com/raphaelvallat/pingouin", "equals pingouin.partial_corr(method='spearman') to 1e-16")
IH14 = Source("Inozemtseva & Holmes, Coverage Is Not Strongly Correlated with Test Suite Effectiveness, ICSE 2014", "adapted",
              "Sec. 3.4 / 4: Kendall tau for suites of a fixed size", "paper", "",
              "no original code found (supplementary page gone); per-size tau is as published, the size-weighted average is "
              "this project's one-number summary and opposite-sign groups can cancel")
CHEN20_R2 = Source("Chen, Gopinath, Tadakamalla, Ernst, Holmes, Fraser, Ammann & Just, Revisiting the Relationship between "
                   "Fault Detection, Test Adequacy Criteria, and Test Set Size, ASE 2020", "adapted",
                   "Sec. 5.1: additional predictive power beyond size", "paper", "",
                   "no original code found; regression on ranks (project's choice, robust to ties and non-linearity)")
MCFADDEN = Source("McFadden, Conditional logit analysis of qualitative choice behavior, in Zarembka (ed.), Frontiers in "
                  "Econometrics, 1974", "adapted", "McFadden pseudo-R2", "library", "",
                  "reports the gain (LL_full - LL_size-only) / -LL_null; equals statsmodels Logit values exactly")
