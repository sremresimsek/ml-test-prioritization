"""CI test prioritization: live ranking, historical replay and fixed experiments."""
import hashlib
import math

import pandas as pd
import streamlit as st

from src.config import TRAIN_END, VALIDATION_END, RAW_PATH, ROOT
from src.predict import METHODS
from src.comparison import (BASELINES, COMPARE_ALL, COMPARE_BASELINES,
                            methods_for, compare_methods)
from src.replay import (SOURCE_PAGE, SOURCE_URL, read_public_abb, build_abb_bundle,
                        parse_history, parse_candidates, split_replay, evaluate_replay,
                        synthetic_history)
from src.ui_helpers import load_experiment_metrics

MODES = ("Quick demo", "Historical replay", "Custom prediction")


@st.cache_data(show_spinner=False, ttl=3600)
def abb_data(local_stamp):
    # Only trusted local/public ABB data is cached; uploads are not cached globally.
    return read_public_abb()


@st.cache_resource(show_spinner=False)
def abb_model(local_stamp):
    return build_abb_bundle(abb_data(local_stamp))


def source_stamp():
    if RAW_PATH.is_file():
        stat = RAW_PATH.stat()
        return (str(RAW_PATH), stat.st_mtime_ns, stat.st_size)
    return (SOURCE_URL,)


def fingerprint(frame):
    return hashlib.sha256(pd.util.hash_pandas_object(frame, index=True).values.tobytes()).hexdigest()


def choose_method(mode, external=False):
    options = [*METHODS, COMPARE_ALL]
    if mode == "Offline example":
        options = [*BASELINES, COMPARE_BASELINES]
    default = options.index("Historical Failure Rate")
    method = st.selectbox("Prioritization method", options, index=default, key="method_" + mode)
    if "XGBoost" in methods_for(method):
        st.caption("Frozen ABB model · 8 historical features · no training on your upload.")
        if external:
            st.warning("The model was developed on ABB Paint Control. Performance on another project is unverified; use this only as an exploratory transfer test.")
    else:
        st.caption("History-based rules · no fitted model needed.")
    if len(methods_for(method)) > 1:
        st.caption("Compare methods using exactly the same history and candidate tests.")
    return method


def render_ranking(ranked, method, labels=None):
    n = len(ranked)
    cycle = int(ranked["Cycle"].iloc[0])
    a,b,c = st.columns(3)
    a.metric("Cycle", str(cycle)); b.metric("Tests ranked", n); c.metric("First 20%", math.ceil(n*.2))
    st.caption("All candidates are retained. Scores determine order; they are not calibrated failure probabilities.")
    st.dataframe(ranked, hide_index=True, use_container_width=True)
    top = ranked.head(15).copy()
    top["Test"] = top.apply(lambda r: f"{int(r['priority_rank']):02d} · {int(r['Name'])}", axis=1)
    st.bar_chart(top.set_index("Test")[["risk_score"]])
    st.download_button("Download ranked CSV", ranked.to_csv(index=False), f"ranked_cycle_{cycle}.csv", "text/csv", key="rank_dl")
    if labels is None:
        st.info("Upcoming outcomes are unknown. Recall cannot be measured yet.")
        return
    st.subheader("Retrospective evaluation")
    metrics, observed = evaluate_replay(ranked, labels)
    a,b,c = st.columns(3)
    a.metric("Observed failures", metrics["failures"])
    b.metric("Detected in first 20%", metrics["detected"])
    c.metric("Recall@20%", f"{metrics['recall']:.1%}" if metrics["recall"] is not None else "N/A")
    st.caption("Observed outcomes were joined only after ranking. " + (f"First failure at rank {metrics['first_failure']}." if metrics['first_failure'] else "No failures occurred; recall is undefined."))
    st.dataframe(observed, hide_index=True, use_container_width=True)
    st.download_button("Download evaluated replay", observed.to_csv(index=False), f"replay_cycle_{cycle}.csv", "text/csv", key="eval_dl")


def get_rankings(history, candidates, selection, labels):
    methods = methods_for(selection)
    cycle = int(candidates["Cycle"].iloc[0])
    if "XGBoost" in methods and cycle <= TRAIN_END:
        raise ValueError("XGBoost replay requires a cycle after training (211). Choose a baseline for earlier cycles.")
    with st.spinner("Preparing features and ranking tests..."):
        bundle = abb_model(source_stamp()) if "XGBoost" in methods else None
        return compare_methods(history, candidates, methods, bundle=bundle, labels=labels)


def render_comparison(rankings, rank_table, summary, evaluated):
    first = next(iter(rankings.values()))
    cycle = int(first["Cycle"].iloc[0])
    cutoff = math.ceil(len(first) * .2)
    st.subheader("Same-cycle method comparison")
    a, b, c = st.columns(3)
    a.metric("Cycle", str(cycle)); b.metric("Tests ranked per method", len(first)); c.metric("First 20%", cutoff)
    if summary is not None:
        display = summary.copy()
        for column in ("Recall@20%", "Oracle Recall@20%"):
            display[column] = display[column].map(lambda x: f"{x:.1%}" if pd.notna(x) else "N/A")
        display["First failure rank"] = display["First failure rank"].map(lambda x: str(int(x)) if pd.notna(x) else "N/A")
        st.dataframe(display, hide_index=True, use_container_width=True)
        if summary["Observed failures"].iloc[0] > 0:
            chart = summary.set_index("Method")[["Recall@20%", "Oracle Recall@20%"]] * 100
            st.bar_chart(chart)
            st.caption("Recall and theoretical upper bound (%) at the same test budget.")
        else:
            st.info("No observed failures in this cycle. Recall and first failure rank are undefined.")
        st.caption("Observed first-execution outcomes are joined only after ranking. Single-cycle results are descriptive, not evidence of general superiority.")
        st.download_button("Download comparison metrics", summary.to_csv(index=False), f"comparison_metrics_cycle_{cycle}.csv", "text/csv", key="compare_metrics_dl")
    else:
        st.info("Upcoming outcomes are unknown. Compare ranks only; Recall and first failure rank cannot be measured yet.")
    st.subheader("Rank comparison by test")
    st.caption("Rank 1 is highest priority. The same test is aligned across columns. Method scores have different meanings and are not compared directly.")
    st.dataframe(rank_table, hide_index=True, use_container_width=True)
    st.download_button("Download side-by-side ranks", rank_table.to_csv(index=False), f"comparison_ranks_cycle_{cycle}.csv", "text/csv", key="compare_ranks_dl")
    combined = pd.concat(rankings.values(), ignore_index=True)
    st.download_button("Download all ranked tests", combined.to_csv(index=False), f"all_rankings_cycle_{cycle}.csv", "text/csv", key="compare_all_dl")
    if evaluated:
        st.download_button("Download evaluated rankings", pd.concat(evaluated.values(), ignore_index=True).to_csv(index=False), f"all_evaluated_cycle_{cycle}.csv", "text/csv", key="compare_eval_dl")
    st.subheader("Individual method rankings")
    for method, tab in zip(rankings, st.tabs(list(rankings))):
        with tab:
            st.dataframe(evaluated.get(method, rankings[method]), hide_index=True, use_container_width=True)
            st.download_button(f"Download {method} ranking", rankings[method].to_csv(index=False), f"{method.lower().replace(' ', '_')}_cycle_{cycle}.csv", "text/csv", key="method_dl_" + method)


def show_workbench():
    st.header("Test prioritization workbench")
    mode = st.radio("Workflow", MODES, horizontal=True)
    labels = None
    try:
        if mode == "Quick demo":
            st.write("Try the recorded ABB cycle 282 without uploading anything. The model is prepared automatically when XGBoost is selected; baselines require no training.")
            st.markdown(f"[Dataset and attribution]({SOURCE_PAGE})")
            example = st.radio("Demo data", ["ABB Paint Control (cycle 282)", "Offline synthetic example"], horizontal=True)
            method = choose_method("Offline example" if example.startswith("Offline") else mode)
            # Network access happens only after explicit click, not during page startup.
            signature = ("day14-final", mode, example, method, source_stamp())
            if st.button("Run demo", type="primary"):
                st.session_state.pop("result", None)
                with st.spinner("Loading demo data..."):
                    raw = synthetic_history() if example.startswith("Offline") else abb_data(source_stamp())
                history, candidates, labels = split_replay(raw, 282)
                comparison = get_rankings(history, candidates, method, labels)
                if not example.startswith("Offline") and len(next(iter(comparison[0].values()))) != 80:
                    raise ValueError("Unexpected ABB cycle 282 candidate count.")
                st.session_state["result"] = (signature, labels, comparison)
            if example.startswith("Offline"):
                st.caption("Synthetic data for workflow testing only; not part of the academic experiments.")
        elif mode == "Historical replay":
            st.write("Upload one completed execution log and choose a recorded cycle. Only earlier outcomes enter inference.")
            st.caption("CSV: Id, Name, Cycle, Verdict. Comma or semicolon; positive integer IDs and binary verdicts.")
            st.download_button("Download practice CSV", synthetic_history().to_csv(index=False), "synthetic_history.csv", "text/csv", key="practice")
            uploaded = st.file_uploader("Completed execution log", type="csv", key="replay")
            if uploaded is None:
                return
            raw = parse_history(uploaded.getvalue())
            method = choose_method(mode, external=True)
            cycles = sorted(raw["Cycle"].unique().tolist())[1:]
            if "XGBoost" in methods_for(method):
                cycles = [c for c in cycles if c > TRAIN_END]
            if not cycles:
                st.warning("No eligible cycle with earlier history. Choose a baseline or upload more history."); return
            default = cycles.index(282) if 282 in cycles else len(cycles)-1
            cycle = st.selectbox("Replay cycle", cycles, index=default)
            if "XGBoost" in methods_for(method) and cycle <= VALIDATION_END:
                st.caption("Cycle is in the numerical validation range of ABB, not its independent test period. Uploaded data is not a new benchmark.")
            history, candidates, labels = split_replay(raw, cycle)
            signature = ("day14-final", mode, method, cycle, fingerprint(raw), source_stamp())
            if st.button("Run replay", type="primary"):
                st.session_state.pop("result", None)
                comparison = get_rankings(history, candidates, method, labels)
                st.session_state["result"] = (signature, labels, comparison)
        else:
            st.write("Rank an unexecuted cycle using completed history and a separate candidate list.")
            demo_history, demo_candidates, _ = split_replay(synthetic_history(), 282)
            a,b = st.columns(2)
            a.download_button("History template", demo_history.to_csv(index=False), "example_history.csv", "text/csv")
            b.download_button("Candidate template", demo_candidates.to_csv(index=False), "example_candidates.csv", "text/csv")
            h = st.file_uploader("Completed history", type="csv", key="custom_h")
            c = st.file_uploader("Upcoming candidates (Name, Cycle; no Verdict)", type="csv", key="custom_c")
            method = choose_method(mode, external=True)
            if h is None or c is None:
                return
            history = parse_history(h.getvalue()); candidates = parse_candidates(c.getvalue(), history)
            signature = ("day14-final", mode, method, fingerprint(history), fingerprint(candidates), source_stamp())
            if st.button("Rank tests", type="primary"):
                st.session_state.pop("result", None)
                comparison = get_rankings(history, candidates, method, None)
                st.session_state["result"] = (signature, None, comparison)
        result = st.session_state.get("result")
        if result is None or len(result) != 3 or result[0] != signature:
            return
        _, labels, (rankings, rank_table, summary, evaluated) = result
        if len(rankings) > 1:
            render_comparison(rankings, rank_table, summary, evaluated)
        else:
            render_ranking(next(iter(rankings.values())), method, labels)
    except Exception as exc:
        st.error(f"Unable to complete this workflow ({type(exc).__name__}): {exc}")
        st.caption("Try a baseline if model reproduction fails. If the public data is unavailable, use the offline synthetic example or a local ABB CSV.")


def show_experiments():
    st.header("Independent experimental results")
    st.caption("Recorded ABB cycles 282–352 · 4,903 first executions · 266 failures · 54 failure-containing cycles. Not metrics for current uploads.")
    try:
        data = load_experiment_metrics()
    except (OSError, ValueError, KeyError) as exc:
        st.warning(f"Recorded results unavailable: {exc}"); return
    selected = data.set_index("Method")
    a,b,c = st.columns(3)
    a.metric("Random Forest · macro R@20", f"{selected.loc['Random Forest','Recall@20%']:.2%}")
    b.metric("Historical Failure Rate", f"{selected.loc['Historical Failure Rate','Recall@20%']:.2%}")
    c.metric("Frozen XGBoost", f"{selected.loc['XGBoost','Recall@20%']:.2%}")
    st.subheader("Early failure detection by test budget")
    st.line_chart(selected[["Recall@10%","Recall@20%","Recall@30%"]].T*100)
    st.dataframe(data.round(4), hide_index=True, use_container_width=True)
    st.info("Random Forest has the best observed test macro Recall@20%, but its difference from Historical Failure Rate was inconclusive (exploratory 95% block-bootstrap interval: −0.33 to +12.11 percentage points). XGBoost remains the validation-selected candidate. Macro recall weights cycles equally; micro recall weights failure records equally.")
    st.caption("Oracle uses known outcomes and is not a deployable method. Random is the average of five seeds. Estimated time fractions are simulations, not measured time savings. Recall columns in the table are fractions (0–1).")
    st.download_button("Download recorded metrics", data.to_csv(index=False), "final_test_metrics.csv", "text/csv")
    with st.expander("Statistical reliability and temporal distribution"):
        try:
            intervals = pd.read_csv(ROOT / "results/bootstrap_results.csv")
            main = intervals.loc[(intervals["Block Size"] == 5) & (intervals["Baseline"] == "Historical Failure Rate")]
            st.write("Exploratory 95% moving block bootstrap, block size 5 (percentage points)")
            st.dataframe(main[["Model", "Mean Difference (pp)", "CI Lower (pp)", "CI Upper (pp)"]].round(4), hide_index=True, use_container_width=True)
            st.download_button("Download all bootstrap comparisons", intervals.to_csv(index=False), "bootstrap_results.csv", "text/csv")
            distribution = pd.read_csv(ROOT / "results/temporal_distribution.csv")
            st.write("Failure prevalence across chronological splits")
            st.dataframe(distribution, hide_index=True, use_container_width=True)
        except (OSError, ValueError, KeyError) as exc:
            st.warning(f"Supplementary experiment results unavailable: {exc}")


def main():
    st.set_page_config(page_title="CI Test Prioritization", page_icon="🧪", layout="wide")
    st.title("CI Test Prioritization")
    st.write("Prioritize regression tests using execution history — evaluate the value of ML against simple rules.")
    work, experiments, about = st.tabs(["Workbench", "Experimental results", "Methodology"])
    with work:
        show_workbench()
    with experiments:
        show_experiments()
    with about:
        st.header("Methodology and limitations")
        st.markdown("""- **Prediction unit:** first execution of each test in a cycle; repeated executions update only subsequent cycles' history.
- **Temporal split (ABB):** train 1–211, validation 212–281, independent test 282–352.
- **Features:** nine historical descriptors; frozen XGBoost uses eight, excluding the last-result flag.
- **Primary metric:** macro Recall@20% with ceiling cutoff and failure-free cycles excluded. Secondary metrics include AP, micro recall and first failure rank.
- **Leakage protection:** current outcomes are excluded from ranking, and replay outcomes are joined afterward.
- **Scope:** ranking, not test selection or execution. This is a research prototype, not a verified production CI integration.
- **External data:** model transfer and economic benefit are unverified. Use non-confidential examples on a public deployment.""")
        st.markdown(f"Source: [ATCS data / ABB Paint Control]({SOURCE_PAGE}) · [fixed CSV revision]({SOURCE_URL}) · [Spieker et al., ISSTA 2017](https://arxiv.org/abs/1811.04122)")


if __name__ == "__main__":
    main()
