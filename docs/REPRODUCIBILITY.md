# Reproducibility

## Procedure

```bash
bash scripts/repro_check.sh
```

The script:

1. Clones the `main` branch of the repository into `/tmp/marketpulse-repro`.
2. Creates a new virtual environment.
3. Installs `requirements.txt` and `requirements-dev.txt`.
4. Runs `pytest -q`.
5. Builds the Dash application in `SAMPLE` mode, without any network call to Yahoo Finance.

Cloning and installing the dependencies require an internet connection.

## Result

```text
Date: 2026-12-30
Commit: 34a2264
Python 3.14.10
................................................................................................. [ 98%]
.                                                                                                 [100%]
98 passed in 10.18s
App built in SAMPLE mode
```
