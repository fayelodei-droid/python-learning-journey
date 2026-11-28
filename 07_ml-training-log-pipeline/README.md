# ML Training Log Processing Pipeline

Python Core — Lesson 9: Regular Expressions

An educational Data Science / ML Engineering project that converts inconsistent training logs into structured metrics and a data quality report.

## Workflow

Raw logs → normalization → regex parsing and validation → valid/rejected records → JSON report.

- Normalize capitalization, whitespace and separators.
- Extract epoch, loss and accuracy using named regex groups.
- Validate positive epochs, non-negative loss and accuracy in [0, 1].
- Preserve rejected records with original indices and error details.
- Calculate quality rates, error frequencies, mean metrics, best recorded epoch and relative loss reduction.

## Run

Python 3.10+; no third-party dependencies. From this project directory:

```bash
python3 pipeline.py
python3 -m unittest -v
```

Input: `data/raw_logs.json`. Output: `reports/training_report.json`.

## Sample results

| Metric | Value |
|---|---:|
| Total logs | 10 |
| Valid / rejected | 5 / 5 |
| Validation rate | 50% |
| Mean loss | 0.391 |
| Mean accuracy | 0.84 |
| Best recorded accuracy | 0.97 |
| Best epoch | 5 |
| Loss reduction | 88.82% |

The sample data is synthetic. Training metrics do not establish generalization performance.

## Limitations and next steps

The parser expects a specific field order and decimal notation; scientific notation and integer-valued metric strings are not supported. Duplicate epochs are not resolved. Extremely large numeric strings may exceed float range; the parser does not explicitly check finiteness of loss. Accuracy ties select the first matching record. The report uses the smallest and largest recorded epoch numbers, not necessarily the actual start and end of training. Future improvements include configurable formats, finite-value checks, experiment IDs, richer file input, and visualization.

## Learning and authorship

The four core functions were developed by the learner through guided exercises and iterative feedback. AI assistance was used for code review, hints, packaging, file I/O, documentation and automated tests. This is a learning project, not a production monitoring tool.
