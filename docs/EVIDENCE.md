# Evidence index

This page tells the reader where to find the evidence of the MarketPulse IF5-T04 final project: the work of each member, the collaboration on GitHub and the final version.

## 1. Team and evidence folders

| Block | Member | Main work | Evidence |
|---|---|---|---|
| A · Data | @orel949 | Yahoo Finance download, cache, sample dataset, quality checks | [evidence/orel949](../evidence/orel949/README.md) |
| B · Analytics | @clemencemorin | alignment, returns, performance and risk | [evidence/clemencemorin](../evidence/clemencemorin/README.md) |
| C · Dashboard | @Anais2801 | snapshot and Dash dashboard | [evidence/Anais2801](../evidence/Anais2801/README.md) |
| D · Integration | @tom-dehecohen | CI, release workflow, scripts, repository settings | [evidence/tom-dehecohen](../evidence/tom-dehecohen/README.md) |

Each folder has a `README.md` (contributions, reviews, work done, main difficulty) and the same four screenshots:

| File | What it shows |
|---|---|
| `01_final_market_data.png` | market data downloaded from Yahoo Finance (LIVE mode) |
| `02_dash_dashboard.png` | the Dash dashboard running |
| `03_final_pull_request.png` | a pull request of the member, with its review |
| `04_reproducible_run.png` | `bash scripts/repro_check.sh` on a fresh clone |

## 2. Collaboration on GitHub

| What | Link |
|---|---|
| Project board | [Projects](https://github.com/orel949/esilv-marketpulse-if5-t04/projects) |
| Issues | [Issues](https://github.com/orel949/esilv-marketpulse-if5-t04/issues?q=is%3Aissue) |
| Pull requests | [Pull requests](https://github.com/orel949/esilv-marketpulse-if5-t04/pulls?q=is%3Apr) |
| CI and release runs | [Actions](https://github.com/orel949/esilv-marketpulse-if5-t04/actions) |
| Versions | [Releases](https://github.com/orel949/esilv-marketpulse-if5-t04/releases) and [tags](https://github.com/orel949/esilv-marketpulse-if5-t04/tags) |

## 3. How the work was done

- **One Issue, one branch, one pull request.** One member opens the Issue, a second one codes it, a third one reviews it (rotation in [CONTRIBUTING.md](CONTRIBUTING.md)).
- **Protected `main`:** a pull request with one approval is required, stale approvals are dismissed, the `lint` and `test` checks must pass, and nobody can bypass these rules. Pull requests are merged with a merge commit.
- **No direct commit on `main`:** apart from the initial commit, every commit of `main` is the merge of a reviewed pull request.
- **No network in tests:** the CI uses the sample dataset and mocked downloads; it never calls Yahoo Finance.
- **Versions:** the release workflow creates a SemVer tag after each merged `feat:` or `fix:` change. `v1.0.0` is the final version.

## 4. Final checks

| Check | How to verify |
|---|---|
| `main` is green | latest run of the CI on `main` in [Actions](https://github.com/orel949/esilv-marketpulse-if5-t04/actions) |
| four evidence folders merged | section 1 of this page |
| fresh clone works | `bash scripts/repro_check.sh` (install, tests, app built in SAMPLE mode) |
| final version | Release `v1.0.0` in [Releases](https://github.com/orel949/esilv-marketpulse-if5-t04/releases) |
| no secret in the repository | no token, password or school identifier; commits use GitHub noreply e-mails |
| sample data never shown as real | the dashboard always shows the data mode (LIVE, CACHE or SAMPLE) |

## 5. Reproduce the final version

```bash
git clone https://github.com/orel949/esilv-marketpulse-if5-t04.git
cd esilv-marketpulse-if5-t04
git switch --detach v1.0.0
bash scripts/repro_check.sh
```
