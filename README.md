# Business Research Agent — Quest 3 Evaluation

Extends Quest 2 (guardrails retained) with a 10-question evaluation suite. The Streamlit app still runs with `python -m streamlit run app.py`.

## Run evaluation

1. Install dependencies: `python -m pip install -r requirements.txt`.
2. Install and start Ollama; run `ollama pull llama3.2` once.
3. In this folder run `python evaluate.py`.
4. Open `evaluation_results.csv` and review the agent answers against the expected answers and source pages. Enter `1` for correct and `0` for incorrect in `human_correct_0_or_1`. Leave blank if unreviewed.
5. Use `quest3_evaluation_tracker.xlsx` as the presentation template, transferring your real results from the CSV. Do not treat sample expected answers as automatically verified ground truth: validate the facts and source freshness.

## Metrics

- **Accuracy**: number of human-graded correct answers divided by the number of graded answers. Report coverage as graded/10. Do not report accuracy before review.
- **Time**: measured wall-clock seconds per task, including webpage retrieval and local model generation.
- **Cost**: direct API charges (USD) for configured public web requests and local Ollama, currently $0.00; excludes hardware, electricity, bandwidth, and other indirect costs.
- **Keyword coverage**: diagnostic signal, not a correctness metric.
- **Failures**: errors are recorded with elapsed time, not silently counted as successful answers.

## Guardrails

`evaluate.py` invokes the same `RunGuard` from Quest 2, with a 10-step cap, approved tool list, and $0.50 direct API cost cap. It performs no publishing. Human approval is still required for simulated publication in the Streamlit app.

## Notes

Some sites block automated requests or redirect; these are recorded as errors. Do not fabricate scores or replace errors with invented responses. The expected answers are initial evaluation references and should be checked against current authoritative sources.


## Quest 3 reliability update
`evaluate.py` now follows up to six HTTPS redirects while validating each redirect destination against the existing public-URL guardrail. Unsupported content, blocked websites, and other retrieval failures remain recorded as errors rather than being scored as correct. Keyword coverage uses `2 of 2` instead of `2/2` to avoid Excel auto-formatting it as a date.

Run `python evaluate.py` again. The output CSV is overwritten; save a copy of any previously reviewed results first. Re-run results depend on the sites and local Ollama and are not guaranteed to all succeed.
