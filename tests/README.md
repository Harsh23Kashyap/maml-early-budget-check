# tests

`test_runners.py` has 10 tests: the arms differ in exactly three flags, the budget overrides reach the test phase, evaluation runs refuse a missing or broken seal and the development seed, development runs refuse evaluation seeds, the analysis never overwrites its output, the paired verdict rules, and the pinned upstream file hashes.

```
environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests
```
