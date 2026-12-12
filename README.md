# CI Test Prioritization

A machine learning study and interactive application for history-based regression test prioritization in continuous integration (CI).

The project investigates whether learned failure-risk rankings provide a meaningful improvement over simple historical rules. It ranks tests before a new cycle starts, rather than removing tests or predicting the underlying software defect.

**25,594 execution records · 22,260 prediction instances · 352 CI cycles · 4 ML models · 28 automated tests**

**Key finding:** Random Forest achieved 84.78% test Macro Recall@20%, versus 78.74% for the strongest historical rule. The difference was statistically inconclusive in the exploratory bootstrap analysis. The application preserves the validation-selected XGBoost model and exposes the two historical rules as alternatives.

## Live demo

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://ci-test-prioritization.streamlit.app)

**[Launch the application](https://ci-test-prioritization.streamlit.app)** — no local installation required.

The demo is hosted on Streamlit Community Cloud. Start with Quick demo and select ABB Paint Control (cycle 282) → Compare All Methods to explore the frozen model and historical baselines. The app may need to wake up after inactivity, and the first model run may take longer than cached runs. Use public or synthetic data only; this public research demo is not intended for confidential CI logs or production workloads.

## Quick start

Python 3.12 is the development environment. Run the following from the repository root (Windows PowerShell):

```powershell
git clone https://github.com/sremresimsek/ml-test-prioritization.git
cd ml-test-prioritization
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open the local URL printed by Streamlit (normally `http://localhost:8501`). On Linux/macOS, use `python3 -m venv .venv` and `.venv/bin/python` instead of the Windows interpreter path.

No API key or GPU is required. Start with **Workbench → Quick demo → Offline synthetic example → Compare Both Baselines** to try the workflow without downloading the ABB dataset. For the industrial example, select ABB Paint Control (cycle 282) and Compare All Methods. The app uses a local ABB CSV if present; otherwise it fetches a fixed upstream revision. The XGBoost model is prepared in memory only when needed, and its validation metrics must match the frozen experiment before inference is allowed. The first run may take longer than subsequent cached runs.

## Application workflows

| Workflow | Input | Output |
|---|---|---|
| Quick demo | Built-in synthetic example or ABB Paint Control | Ranked tests and retrospective evaluation |
| Historical replay | One completed execution CSV and a selected historical cycle | Rankings and observed failure-detection metrics |
| Custom prediction | Completed history CSV and upcoming candidate CSV | Outcome-free rankings for the next cycle |

XGBoost, Historical Failure Rate (HFR), and Last Failure First (LFF) can be compared on the same candidate set. The synthetic offline example supports the two baselines only. Rankings, side-by-side comparisons, and retrospective metrics can be downloaded as CSV. The **Experimental results** and **Methodology** tabs describe the recorded research separately from user-uploaded data.

### CSV input contract

Completed history (comma or semicolon separated in the UI):

```csv
Id,Name,Cycle,Verdict
1,10,280,1
2,20,280,0
3,10,281,1
4,20,281,0
```

Upcoming candidates:

```csv
Name,Cycle
10,282
20,282
```

`Id` is a unique execution identifier, `Name` is a positive integer test identifier, `Cycle` is a positive integer cycle identifier, and `Verdict` is binary (0 = pass, 1 = fail). Repeated executions of the same test in a completed cycle are retained. Candidate rows must be unique and belong to one cycle strictly after the supplied history; they must not contain `Verdict`. The XGBoost candidate additionally requires a cycle number above the frozen training boundary (211). The UI limits each CSV to 20 MiB.

Ready-to-use files: [synthetic replay log](examples/synthetic_history.csv), [completed history](examples/example_history.csv), [upcoming candidates](examples/example_candidates.csv). These are illustrative synthetic data, not evidence of model accuracy.

## Research design

The source dataset is ABB Paint Control from the [ATCS data repository](https://github.com/yourkevin/atcs-data). It contains 89 distinct tests and 352 cycles. The prediction unit is the first execution of each test in a cycle; all executions from completed cycles remain available as history.

| Split | Cycles | Prediction instances | Failure prevalence |
|---|---|---:|---:|
| Train | 1–211 | 12,606 | 13.95% |
| Validation | 212–281 | 4,751 | 26.18% |
| Independent test | 282–352 | 4,903 | 5.43% |

Nine history-derived features were engineered: execution and failure counts, overall failure rate, history availability, last verdict, failure rates over the last 5 and 10 executions, consecutive failure count, and cycles since the last execution. The selected XGBoost model uses eight of these, excluding the last verdict feature. Current and future outcomes are excluded from feature construction. Whole cycles are kept together in chronological splits, and only completed prior cycles update history during evaluation.

Logistic Regression, Random Forest, XGBoost and LightGBM were compared with random prioritization, LFF and HFR. The primary model-selection metric was validation Macro Recall@20%; Average Precision was a secondary metric. The frozen candidate is `XGB-8F-D5-W5` (100 trees, depth 5, learning rate 0.05, minimum child weight 5, seed 42). Its validation AP was 0.648334 and Macro Recall@20% was 0.626905. The independent test period was not used to change the selected configuration.

## Independent test results

The test period contains 4,903 prediction instances, 266 failed first executions, and 71 cycles (54 with failures). Recall@20% measures the fraction of failures detected within the first `ceil(0.2 × cycle size)` tests. Macro recall averages failure-containing cycles equally; micro recall aggregates individual failure records. No-failure cycles are excluded from macro recall, not assigned zero.

| Method | Macro Recall@20% | Micro Recall@20% | Early failures detected | Mean first failure rank |
|---|---:|---:|---:|---:|
| Random Forest | 84.78% | 48.50% | 129 | 2.85 |
| Logistic Regression | 79.73% | 49.62% | 132 | 6.50 |
| Historical Failure Rate | 78.74% | 48.87% | 130 | 4.06 |
| LightGBM | 77.83% | 44.74% | 119 | 7.41 |
| XGBoost (validation-selected) | 76.22% | 45.11% | 120 | 7.26 |
| Last Failure First | 71.90% | 46.99% | 125 | 8.48 |
| Random (five-seed mean) | 22.22% | 21.35% | 56.8 | 25.66 |
| Oracle (theoretical reference) | 96.60% | 66.92% | 178 | 1.00 |

Random Forest achieved the highest observed test macro recall among deployable ranking methods, 6.04 percentage points above HFR. However, its exploratory 95% moving-block bootstrap interval for that difference was −0.33 to +12.11 percentage points (block size 5, 5,000 resamples). It also detected one fewer failure in total than HFR. The validation-selected XGBoost candidate did not outperform HFR on the independent test period.

**Engineering conclusion:** ML clearly improved over random ordering, but the experiments did not establish a reliable advantage over the strongest historical rule. HFR remains a strong low-complexity alternative. The application exposes both learned and rule-based approaches instead of assuming that ML is always preferable.

The Oracle uses observed outcomes and is not a deployable ranking method. Estimated duration-based results are simulations, not measured CI time savings. See [full metrics](results/final_test_metrics.csv), [bootstrap comparisons](results/bootstrap_results.csv), [paired comparisons](results/paired_comparisons.csv), [temporal distribution](results/temporal_distribution.csv), and [experimental analysis](docs/day11_findings.md).

## Architecture

```mermaid
flowchart TD
    H[Completed execution history] --> V[Input validation]
    C[Upcoming candidate tests] --> V
    V --> F[Shared historical feature engineering]
    F --> M[XGBoost or historical rules]
    M --> R[Deterministic ranking]
    R --> U[Streamlit or CLI / CSV output]
    L[Observed outcomes - replay only] --> E[Retrospective evaluation]
    R --> E
```

The training and inference paths share feature definitions. In replay mode, observed outcomes are joined only after ranking. The application does not execute tests; it proposes their order. All candidates remain in the output. Equal scores are resolved by ascending test identifier within each cycle.

```text
app.py                 Streamlit presentation layer
src/
  config.py            Shared paths, features and split boundaries
  data.py              Input validation and CSV loading
  features.py          Shared temporal feature engineering
  model.py             Frozen model and trusted local persistence
  train.py             Training and validation reproduction
  ranking.py           Deterministic ranking
  predict.py           Inference and command-line interface
  demo.py              Cycle 282 CLI replay
  replay.py            Replay, source loading and evaluation
  comparison.py        Same-candidate method comparison
  ui_helpers.py        UI data helpers
notebooks/             EDA, features, baselines, training, final evaluation
tests/                 Automated tests
results/               Recorded experiment tables
docs/                  Data source and development findings
examples/              Synthetic input CSVs
```

## Reproduce the experiment locally

Download the fixed source revision into the expected raw-data location (PowerShell, from the repository root):

```powershell
New-Item -ItemType Directory -Force data/raw | Out-Null
Invoke-WebRequest -Uri "https://raw.githubusercontent.com/yourkevin/atcs-data/958a7b0a5b50f2ded58c97a7ccf705ee25cd8f6a/paintcontrol.csv" -OutFile data/raw/paintcontrol.csv
```

Do not overwrite a local research copy without preserving it first. The raw dataset and generated model artifacts are excluded from Git.

```powershell
.\.venv\Scripts\python.exe -m src.train
.\.venv\Scripts\python.exe -m src.demo
```

The training command fits only cycles 1–211 and checks the frozen validation metrics on cycles 212–281 before saving `models/xgb_model.joblib`. The demo checks inference parity on cycle 282 and exports rankings for all three supported methods to `data/processed/`.

Example CLI prediction (after generating demo files):

```powershell
.\.venv\Scripts\python.exe -m src.predict --history data/processed/demo_history.csv --candidates data/processed/demo_candidates.csv --method "Historical Failure Rate"
```

The CLI expects semicolon-separated history and comma-separated candidates; the UI accepts either separator. Only load Joblib artifacts generated locally by this project. Arbitrary pickle/Joblib files are unsafe to deserialize.

For the full research workflow, install the optional development dependencies:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
```

Run notebooks `01_data_understanding.ipynb` through `05_final_evaluation.ipynb` in numerical order, with the notebook working directory set to `notebooks/`. Notebook 02 creates `data/processed/features.csv`. Then, from the repository root, `.\.venv\Scripts\python.exe -m src.prepare_features` compares modular features against that reference and verifies offline/online feature parity for cycle 282. The recorded experiment used scikit-learn 1.7.0, XGBoost 3.4.1 and LightGBM 4.7.0; remaining environment versions must be verified for exact reproduction.

## Testing

```powershell
.\.venv\Scripts\python.exe -m pip install pytest
.\.venv\Scripts\python.exe -m pytest -q
```

The suite contains 28 automated tests covering input validation, temporal leakage, feature parity, deterministic ranking, training boundaries, model serialization, CSV parsing, replay and method comparison. The full-data notebook/modular parity check was separately performed on 22,260 prediction instances. Automated tests are not a substitute for browser acceptance testing or a real CI deployment.

## Limitations

- Only historical execution information is used; code changes, coverage, dependency graphs and environment changes are unavailable.
- Failure prevalence changes substantially across the chronological splits. Results from one industrial dataset do not establish generalization to other projects.
- An exploratory IOF/ROL replay (cycle 282) verified that the workflow accepts another dataset, not that the model generalizes: XGBoost detected 3 of 15 failures within six tests, versus 6 of 15 for both rules.
- Risk scores are ranking signals, not calibrated failure probabilities. No-failure cycles have undefined recall.
- Candidate membership in retrospective replay is reconstructed from recorded runs. Real CI integration, parallel scheduling and measured cost savings are outside scope.
- The bootstrap analysis is exploratory, with no multiple-comparison correction. The test-best Random Forest was not retroactively selected for deployment.

## Data and reference

- [ATCS data / ABB Paint Control](https://github.com/yourkevin/atcs-data) — dataset source and attribution; [data documentation](docs/data_source.md).
- Spieker et al., *Reinforcement Learning for Automatic Test Case Prioritization and Selection in Continuous Integration*, ISSTA 2017. [Paper](https://arxiv.org/abs/1811.04122).

This project evaluates supervised, history-based ranking and does not implement the paper's reinforcement-learning algorithm. The original dataset is not redistributed in this repository. Source data licensing is separate from any license for this project's code.
