# validate

- `validate_eval.py` recomputes, from the raw run outputs of the 10 evaluation runs, each test accuracy and its correct count out of 2,400 predictions, the std identity, the train and task seeds, the arm flags, the config hashes against the receipts, the primary endpoint with its 95% t interval and verdict, and the inner-rate mechanism check. It then compares them with `results/eval/analysis.json` and plants 6 corruptions that must each be rejected. Output: `results/eval-validation.json`. It imports no producer module.
- `compare_rerun.py` compares the clean rerun in `results/rerun/` with the evaluation runs under the 1.0 point tolerance in PROTOCOL.md. Output: `results/rerun.json`.

Run from the package folder:

```
environment/.venv/bin/python -B validate/validate_eval.py
environment/.venv/bin/python -B validate/compare_rerun.py
```
