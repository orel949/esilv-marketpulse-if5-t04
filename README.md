# MarketPulse IF5-T04

ESILV final project "Python, Git, Linux". MarketPulse compares NVIDIA (NVDA) and AMD with the NASDAQ-100 (NDX) over one year in a Dash dashboard.

**Question:** did NVIDIA beat the NASDAQ-100 by more than AMD over one year, and with what risk?

## Universe and data

| Ticker | Name | Role |
|---|---|---|
| NVDA | NVIDIA Corp. | Instrument |
| AMD | Advanced Micro Devices | Instrument |
| NDX | NASDAQ-100 | Benchmark |

Daily adjusted prices come from Yahoo Finance, over one year, on the dates common to the three series.

The data mode is always visible:

- `LIVE`: downloaded from Yahoo Finance.
- `CACHE`: last local copy, used when Yahoo Finance is unavailable.
- `SAMPLE`: fictitious offline data, never real market values.

## Installation

Requires Python 3.12 and Git (Git Bash on Windows).

```bash
git clone https://github.com/orel949/esilv-marketpulse-if5-t04.git
cd esilv-marketpulse-if5-t04
bash scripts/setup.sh
```

Activate the virtual environment with the line for your system:

```bash
# Windows (Git Bash)
source .venv/Scripts/activate
```

```bash
# macOS / Linux
source .venv/bin/activate
```

Then start the dashboard and open http://127.0.0.1:8050:

```bash
bash scripts/run.sh sample
```

## Usage

```bash
bash scripts/run.sh sample   # offline sample data
bash scripts/run.sh          # Yahoo Finance, then cache, then sample
```

## Tests

```bash
bash scripts/check.sh
```

It runs ruff (lint and format) and pytest. Tests never call the network.

## Architecture

```text
src/data/        download, sample, quality checks and cache
src/analytics/   alignment, returns, performance and risk
src/app/         snapshot and Dash dashboard
tests/           pytest tests
data/sample/     fictitious prices
scripts/         setup, checks, run and versioning
docs/            project documentation
.github/         CI, release and templates
```

## Dashboard

![MarketPulse dashboard](docs/img/dashboard.png)

## Limitations

- Yahoo Finance can be unavailable or rate limited.
- Only dates common to the three series are compared.
- Scripts need Bash (Git Bash on Windows).

## Documentation

- [Project scope](docs/PROJECT_SCOPE.md)
- [Specification](docs/SPEC.md)
- [Data pipeline](docs/DATA.md)
- [Methodology](docs/METHODOLOGY.md)
- [Reproducibility](docs/REPRODUCIBILITY.md)
- [Limitations and troubleshooting](docs/LIMITATIONS.md)
- [Contributing](docs/CONTRIBUTING.md)
- [Review guide](docs/REVIEW_GUIDE.md)
- [Evidence index](docs/EVIDENCE.md)
