# Spécifications détaillées (à donner à Claude)

Cette partie est la référence commune. Chaque membre la colle dans sa conversation avec Claude (ou la met dans le dépôt sous `docs/SPEC.md`). Les noms de fichiers, de fonctions, de clés et d'identifiants ci-dessous sont **figés** : on ne les change que par une PR relue par toute l'équipe.

## Contrat commun

**Types partagés** (à écrire en tête de chaque module si utile) :

```python
Row = dict            # ligne canonique
Series = dict[str, list[Row]]   # {"NVDA": [...], "AMD": [...], "NDX": [...]}
Point = dict          # {"date": "2026-03-02", "value": 104.2}
```

**Ligne canonique** (`Row`) : exactement ces 7 clés.

| Clé | Type | Règle |
|---|---|---|
| `date` | `str` | format `YYYY-MM-DD` |
| `ticker` | `str` | `NVDA`, `AMD` ou `NDX` (jamais `^NDX`) |
| `open`, `high`, `low`, `close` | `float` | prix ajustés, strictement positifs |
| `volume` | `int` | 0 autorisé pour l'indice |

**Règles valables pour tout le monde**

- Chaque liste de lignes est **triée par date croissante**.
- Une liste vide ou trop courte pour un calcul lève `ValueError` avec un message clair.
- Les pourcentages sont exprimés **en %** (6.48 veut dire +6,48 %), arrondis seulement à l'affichage.
- Aucun appel réseau dans les tests : on utilise les fixtures de `tests/conftest.py` ou `monkeypatch`.
- Chaque fonction publique a des type hints et une docstring d'une ou deux lignes.
- Code conforme à `ruff check` et `ruff format` (line-length 100).
- On ne modifie que **son** dossier et **ses** tests. Besoin d'un changement ailleurs : commentaire sur une Issue ou une PR.

**Flux complet**

```
data.source.get_prices(source)            -> (Series, mode, warnings)
analytics.align.align_series(series)      -> Series alignée
analytics.period.filter_period(...)       -> Series sur 1M / 3M / 6M / 1Y
analytics.returns / performance / risk    -> chiffres
app.snapshot.build_snapshot(source)       -> dict snapshot (tout est précalculé)
app.dashboard.create_app(snapshot)        -> application Dash (aucun calcul)
```

## A · Données : `src/data/`

| Fichier | Contenu exact |
|---|---|
| `symbols.py` | `INSTRUMENTS = ("NVDA", "AMD")`, `BENCHMARK = "NDX"`, `TICKERS = ("NVDA", "AMD", "NDX")`, `NAMES = {"NVDA": "NVIDIA Corp.", "AMD": "Advanced Micro Devices", "NDX": "NASDAQ-100"}`, `YAHOO_SYMBOLS = {"NVDA": "NVDA", "AMD": "AMD", "NDX": "^NDX"}` |
| `errors.py` | `class DataUnavailableError(Exception)` |
| `yahoo.py` | `normalize_history(history: pd.DataFrame, ticker: str) -> list[Row]` ; `fetch_yahoo_prices(ticker: str, period: str = "1y", interval: str = "1d") -> list[Row]` ; `fetch_universe(period: str = "1y") -> Series` |
| `sample.py` | `SAMPLE_PATH` (chemin absolu vers `data/sample/prices_sample.csv`) ; `load_sample_prices(path: Path = SAMPLE_PATH) -> Series` |
| `quality.py` | `validate_rows(rows: list[Row]) -> list[str]` ; `validate_series(series: Series) -> list[str]` |
| `cache.py` | `CACHE_DIR = Path("data/raw")` ; `save_cache(series: Series, directory: Path = CACHE_DIR) -> Path` ; `load_cache(directory: Path = CACHE_DIR) -> Series | None` |
| `source.py` | `get_prices(source: str = "yahoo") -> tuple[Series, str, list[str]]` |

**Comportements attendus**

- `normalize_history` : lit les colonnes Yahoo `Open`, `High`, `Low`, `Close`, `Volume` ; date via `timestamp.strftime("%Y-%m-%d")` ; `ticker` = ticker interne ; tri par date.
- `fetch_yahoo_prices` : `yf.Ticker(YAHOO_SYMBOLS[ticker]).history(period=..., interval=..., auto_adjust=True)` ; DataFrame vide → `DataUnavailableError(f"No Yahoo Finance data for {ticker}")` ; ticker inconnu → `ValueError`.
- `fetch_universe` : appelle `fetch_yahoo_prices` pour les 3 tickers ; si au moins un échoue → `DataUnavailableError` qui nomme les tickers en échec.
- `load_sample_prices` : `csv.DictReader`, conversion `float` / `int`, regroupement par ticker, tri par date. Le fichier contient des **valeurs fictives** (étiquetées SAMPLE).
- `validate_rows` : un message par problème : clé manquante, prix ≤ 0, `high < low`, date mal formée, date en double, ticker inconnu. Liste vide si tout va bien. `validate_series` ajoute « série vide » pour un ticker absent ou vide.
- `save_cache` écrit un CSV par ticker (`data/raw/NVDA.csv`…) ; `load_cache` renvoie `None` si un fichier manque. `data/raw/` est dans `.gitignore`.
- `get_prices` :
  - `source="sample"` → `(load_sample_prices(), "SAMPLE", [])` ;
  - `source="yahoo"` → essaie `fetch_universe()` puis `save_cache()` → mode `"LIVE"` ; en cas d'échec essaie `load_cache()` → mode `"CACHE"` + avertissement ; sinon `load_sample_prices()` → mode `"SAMPLE"` + avertissement « Yahoo Finance indisponible : données d'exemple affichées » ;
  - toute autre valeur → `ValueError`.

**Tests à écrire** (`tests/test_data_*.py`)

- `test_universe_has_two_instruments_and_no_aapl`
- `test_normalize_history_builds_canonical_rows` (DataFrame construit à la main, vérifier les 7 clés et les types)
- `test_normalize_history_keeps_internal_ticker` (`NDX`, pas `^NDX`)
- `test_fetch_yahoo_prices_raises_on_empty` (`monkeypatch` de `yf.Ticker`)
- `test_fetch_universe_names_failed_tickers`
- `test_load_sample_prices_types_and_order`
- `test_validate_rows_detects_each_problem` (un cas par problème, avec `pytest.mark.parametrize`)
- `test_cache_round_trip` (avec `tmp_path`)
- `test_get_prices_falls_back_to_sample` (`monkeypatch` qui fait échouer Yahoo et le cache)

## B · Analytics : `src/analytics/`

| Fichier | Fonctions exactes |
|---|---|
| `align.py` | `align_series(series: Series) -> Series` ; `dropped_dates(series: Series, aligned: Series) -> dict[str, int]` |
| `returns.py` | `period_return(rows: list[Row]) -> float` ; `daily_returns(rows: list[Row]) -> list[Point]` ; `base_100(rows: list[Row]) -> list[Point]` ; `cumulative_returns(rows: list[Row]) -> list[Point]` |
| `performance.py` | `relative_performance(instrument_return: float, benchmark_return: float) -> float` |
| `period.py` | `PERIODS = {"1M": 21, "3M": 63, "6M": 126, "1Y": None}` ; `filter_period(aligned: Series, period: str) -> Series` |
| `risk.py` | `annualized_volatility(rows: list[Row]) -> float` ; `max_drawdown(rows: list[Row]) -> float` ; `correlation(rows_a: list[Row], rows_b: list[Row]) -> float` |

**Formules et règles**

- `align_series` : intersection des dates des 3 séries, triée ; chaque série ne garde que ces dates. Une série vide → `ValueError`. Aucune date commune → `ValueError`.
- `dropped_dates` : pour chaque ticker, `len(series[t]) - len(aligned[t])`.
- `period_return` = `(dernier close / premier close - 1) * 100`. Moins de 2 lignes → `ValueError`.
- `daily_returns` : `(close_j / close_{j-1} - 1) * 100`, une valeur par date à partir de la deuxième (21 prix → 20 rendements).
- `base_100` : `close_j / premier close * 100` ; la première valeur vaut exactement 100.
- `cumulative_returns` : `base_100 - 100` à chaque date (en %).
- `relative_performance` = `instrument_return - benchmark_return` (en points de pourcentage).
- `filter_period` : garde les N **dernières** dates communes (21, 63, 126 séances) ; `"1Y"` garde tout ; période inconnue → `ValueError`. Les séries filtrées restent alignées.
- `annualized_volatility` = écart-type (échantillon, `statistics.stdev`) des rendements journaliers × √252, en %.
- `max_drawdown` = plus forte baisse depuis un plus haut, en % (valeur ≤ 0). Ex. 100, 120, 90, 150 → -25,0.
- `correlation` : corrélation de Pearson des rendements journaliers (`statistics.correlation`), entre -1 et 1.
- Pas de `pandas` obligatoire ici : la bibliothèque standard suffit et rend les tests plus simples.

**Tests à écrire** (`tests/test_analytics_*.py`)

- `test_align_keeps_common_dates_sorted` (fixture : AMD sans le 2026-03-04 → 3 dates communes)
- `test_align_raises_on_empty_series`, `test_align_raises_without_common_dates`
- `test_dropped_dates_counts_per_ticker`
- `test_period_return_known_value` (80 → 100 → 88 donne `pytest.approx(10.0)`)
- `test_period_return_requires_two_points`
- `test_daily_returns_length_and_values`
- `test_base_100_starts_at_100` et `test_base_100_last_matches_return`
- `test_cumulative_returns_equals_base_100_minus_100`
- `test_relative_performance_in_points` (-2 et -5 → +3)
- `test_filter_period_keeps_last_dates` et `test_filter_period_rejects_unknown`
- `test_volatility_of_constant_prices_is_zero` ;
- `test_max_drawdown_known_value`, `test_correlation_of_identical_series_is_one`

**Fixtures** (`tests/conftest.py`, Issue B1) : `three_series` (NVDA 4 dates, AMD 3 dates sans le 2026-03-04, NDX 4 dates), `empty_series`, `one_point_series`, `no_common_dates`, `known_closes` (closes 100, 120, 90, 150).

## C · Dashboard : `src/app/`

| Fichier | Contenu exact |
|---|---|
| `snapshot.py` | `build_snapshot_from_series(series: Series, mode: str, source_label: str, warnings: list[str]) -> dict` ; `build_snapshot(source: str = "yahoo") -> dict` |
| `components.py` | `IDS` (dictionnaire des identifiants) ; `header(snapshot) -> html.Div` ; `kpi_cards(view, names) -> html.Div` ; `base100_figure(view, metric) -> go.Figure` ; `relative_figure(view) -> go.Figure` ; `warnings_banner(snapshot) -> html.Div` |
| `callbacks.py` | `update_view(snapshot: dict, period: str, metric: str) -> tuple` (fonction pure) ; `register_callbacks(app, snapshot) -> None` |
| `dashboard.py` | `create_app(snapshot: dict) -> dash.Dash` ; `main() -> None` (lit `MARKETPULSE_SOURCE`, port 8050, `debug=False`) ; `if __name__ == "__main__": main()` |

**Schéma du snapshot** (produit par C1, lu par tout le dashboard)

```python
{
  "source": "Yahoo Finance",          # ou "Sample data"
  "mode": "LIVE",                     # "LIVE", "CACHE" ou "SAMPLE"
  "interval": "1d",
  "instruments": ["NVDA", "AMD"],
  "benchmark": "NDX",
  "names": {"NVDA": "NVIDIA Corp.", "AMD": "Advanced Micro Devices", "NDX": "NASDAQ-100"},
  "dropped_dates": {"NVDA": 0, "AMD": 1, "NDX": 0},
  "warnings": ["..."],
  "views": {
    "1M": {...}, "3M": {...}, "6M": {...},
    "1Y": {
      "start": "2025-12-18", "end": "2026-12-17", "common_dates": 251,
      "base_100":   {"NVDA": [Point, ...], "AMD": [...], "NDX": [...]},
      "cumulative": {"NVDA": [Point, ...], "AMD": [...], "NDX": [...]},
      "returns":    {"NVDA": 31.2, "AMD": 8.4, "NDX": 14.9},
      "relative":   {"NVDA": 16.3, "AMD": -6.5},
      "risk": {"NVDA": {"volatility": 48.1, "max_drawdown": -27.3}, ...},   # B10, facultatif
      "correlation": {"NVDA": 0.71, "AMD": 0.64}                            # B11, facultatif
    }
  }
}
```

**Identifiants Dash** (`IDS`) : `"header"`, `"warnings"`, `"period-selector"`, `"metric-selector"`, `"kpi-row"`, `"main-chart"`, `"relative-chart"`.

**Comportements attendus**

- `build_snapshot_from_series` : aligne (`align_series`), compte les dates écartées, puis pour chaque période de `PERIODS` filtre et calcule tout ; ajoute un avertissement si plus de 5 dates sont écartées pour un ticker. Elle ne fait **aucun** appel réseau : elle se teste avec la fixture `three_series`.
- `build_snapshot` : `get_prices(source)` puis `build_snapshot_from_series(...)`. Libellé : `"Yahoo Finance"` pour LIVE et CACHE, `"Sample data"` pour SAMPLE.
- Le dashboard ne fait **aucun calcul** : `update_view` choisit `snapshot["views"][period]` et construit figures et cartes.
- Sélecteur de période : `dcc.RadioItems` avec `1M`, `3M`, `6M`, `1Y` (défaut `1Y`). Sélecteur de métrique : `base_100` ou `cumulative` (défaut `base_100`). Les deux sont des `Input` du callback.
- Cartes KPI : rendement de chaque ticker au format `+12.34 %`, écarts au format `+4.33 pts` ; vert si positif, rouge si négatif.
- Graphique principal : 3 courbes (une couleur fixe par ticker), titre, axe Y titré (« Base 100 » ou « Rendement cumulé (%) »), légende.
- Bandeau : si `mode != "LIVE"` → « Données d'exemple (SAMPLE) » ou « Données en cache » ; chaque avertissement affiché ; si une vue a moins de 2 dates → message au lieu du graphique.
- En-tête : `MarketPulse · NVDA & AMD vs NASDAQ-100`, source, mode, période affichée (`start` → `end`), fréquence, nombre de dates communes.

**Tests à écrire** (`tests/test_app_*.py`)

- `test_snapshot_has_all_views_and_keys` (avec `three_series`)
- `test_snapshot_base_100_starts_at_100`
- `test_snapshot_warns_when_many_dates_dropped`
- `test_update_view_returns_figure_with_three_traces`
- `test_update_view_switches_metric`
- `test_layout_contains_all_ids` (parcourir `app.layout` et retrouver chaque valeur de `IDS`)
- `test_banner_shows_sample_mode`

## D · Intégration : dépôt, CI, scripts, docs

| Fichier | Contenu exact |
|---|---|
| `requirements.txt` | `yfinance`, `pandas`, `dash`, `plotly` (dépendances directes uniquement) |
| `requirements-dev.txt` | `pytest`, `ruff` |
| `pyproject.toml` | `[tool.pytest.ini_options] pythonpath = ["src"]`, `testpaths = ["tests"]` ; `[tool.ruff] line-length = 100`, `target-version = "py312"` ; `[tool.ruff.lint] select = ["E", "F", "I", "B", "UP"]` |
| `src/*/__init__.py` | un fichier vide (ou une docstring) dans `data`, `analytics`, `app` |
| `docs/SPEC.md` | ce document (spécification + feuille de route), copié tel quel |
| `.github/workflows/ci.yml` | `on: push (branches-ignore: [main])`, `pull_request`, `workflow_call` ; job `lint` (checkout, setup-python 3.12, `pip install ruff`, `ruff check .`, `ruff format --check .`) ; job `test` avec `needs: lint` (`pip install -r requirements.txt -r requirements-dev.txt`, `pytest -q`) |
| `.github/workflows/release.yml` | `on: push: branches: [main]` ; `permissions: contents: write` ; `concurrency: release` ; job `ci` : `uses: ./.github/workflows/ci.yml` ; job `version` (`needs: ci`, checkout avec `fetch-depth: 0`, lance `scripts/next_version.sh`, sortie `next`) ; job `tag` (`if: needs.version.outputs.next != ''`, `git tag -a` puis `git push origin <tag>`) |
| `scripts/next_version.sh` | `last_tag` (`git describe --tags --abbrev=0 --match 'v*'` sinon `v0.0.0`), `bump_type` qui lit **tous** les sujets de commit depuis ce tag (`git log <tag>..HEAD --format=%s`) et garde le plus fort (`feat!` ou `BREAKING CHANGE` → major, `feat` → minor, `fix` → patch, sinon none), `next_version`, écriture de `next=` dans `$GITHUB_OUTPUT`, garde `BASH_SOURCE` |
| `scripts/setup.sh` | crée `.venv`, installe les deux fichiers requirements |
| `scripts/check.sh` | `ruff check .`, `ruff format --check .`, `python -m pytest -q` |
| `scripts/run.sh` | `MARKETPULSE_SOURCE=${1:-yahoo}`, `PYTHONPATH=src`, `python -m app.dashboard` |
| `scripts/repro_check.sh` | clone dans `/tmp/marketpulse-repro`, venv neuf, installation, `pytest -q`, import de l'application en mode sample |
| `.github/ISSUE_TEMPLATE/feature.md` | le **modèle d'Issue du prof** (`collaboration/templates/ISSUE_FEATURE.md` du Starter) : besoin / user story, périmètre, responsabilités (Developer = Assignee, Reviewer prévu), critères d'acceptation, validation envisagée, « Prêt pour la branche ? ». Seule adaptation : la commande de validation devient `bash scripts/check.sh` et `bash scripts/run.sh sample` |
| `.github/pull_request_template.md` | le **modèle de PR du prof** (`templates/PULL_REQUEST.md`) : Issue liée (`Closes #n`), Developer et Reviewer demandé, ce que change la PR, validation effectuée, pour le reviewer, avant merge. Même adaptation de la commande |
| `docs/REVIEW_GUIDE.md` | le **guide de review du prof** (`templates/REVIEW_GUIDE.md`), avec deux exemples de revue écrits sur notre projet |
| `docs/CONTRIBUTING.md` | workflow Issue → rôles → branche → PR → review → merge → synchronisation, conventions de nommage, tableau des rôles, merge par **merge commit** (garde les commits de chacun visibles dans `main`) |
| `README.md` | objectif, univers, source, installation (5 commandes), lancement, tests, architecture, limites, liens vers `docs/` |
| `docs/REPRODUCIBILITY.md` | procédure de clone propre et résultat obtenu |
| `docs/LIMITATIONS.md` | limites connues et dépannage |

Tous les scripts commencent par `#!/usr/bin/env bash`, `set -euo pipefail` et `cd "$(dirname "$0")/.."`, et sont exécutables (`chmod +x`, ou `git update-index --chmod=+x` depuis Windows).

**Vérifications de D avant chaque merge de D** : la CI tourne sur la PR. Pour montrer que le lint bloque bien, faire l'essai **en local seulement** (ajouter un import inutile, lancer `ruff check .`, constater l'erreur F401, annuler) et coller la sortie dans la PR. On ne pousse jamais un commit volontairement cassé : le prof interdit les commits inutiles.

## Prompts de départ (à coller dans Claude)

**Méthode de l'équipe : Claude dans le navigateur + VS Code.** Chaque membre crée un **Projet** sur claude.ai (« MarketPulse »), colle `INSTRUCTIONS_CLAUDE.md` dans ses instructions et ajoute `SPEC.md` à ses fichiers. Sans Projet, coller ces deux textes au début de chaque conversation. Ensuite, **une conversation par Issue**, avec ce message :

```
Je suis le membre [B · Analytics]. Issue en cours : [B4].
[coller le texte de l'Issue]

Fichiers existants concernés (contenu actuel de main) :
--- src/analytics/returns.py ---
[coller le contenu, ou « n'existe pas encore »]
--- tests/conftest.py ---
[coller le contenu]

Donne-moi le contenu complet de chaque fichier à créer ou modifier, avec les tests,
puis les vérifications à faire et l'explication de chaque fonction.
```

Les paragraphes ci-dessous (texte commun et paragraphe du bloc) restent utiles pour démarrer la première conversation de chaque bloc.

**Commun à tous (début du prompt)**

```
Je travaille sur MarketPulse IF5-T04 (projet ESILV) : une application Python qui compare
NVIDIA (NVDA) et AMD au NASDAQ-100 (NDX) sur 1 an, avec un dashboard Dash.
Voici la spécification commune (contrat, fichiers, signatures) : [coller la section
« Contrat commun » et la section de mon bloc].
Règles : ne modifie que les fichiers de mon bloc ; respecte exactement les noms et
signatures ; écris aussi les tests pytest (sans réseau) ; code compatible ruff
(line-length 100) ; type hints et docstrings courtes. Explique-moi ensuite chaque
fonction en deux phrases pour que je puisse la défendre à l'oral.
Je fais moi-même les commits, les push et la PR : ne me propose pas de commandes git.
```

**A · Données** : « Mon bloc est `src/data/`. Je commence par l'Issue A2 (`symbols.py`), puis A3 (`normalize_history`). Pour `fetch_yahoo_prices`, utilise `auto_adjust=True` et teste avec `monkeypatch`, jamais avec le réseau. »

**B · Analytics** : « Mon bloc est `src/analytics/` et `tests/conftest.py`. Je commence par l'Issue B1 (fixtures), puis B2 (`align_series`). Utilise la bibliothèque standard (`statistics`), pas pandas. Chaque fonction a un test sur une valeur calculée à la main. »

**C · Dashboard** : « Mon bloc est `src/app/`. Je commence par l'Issue C1 (`build_snapshot_from_series`, testée avec la fixture `three_series`), puis C2 (`create_app`). Le dashboard ne calcule rien : il lit `snapshot["views"][period]`. Respecte exactement le schéma du snapshot et les identifiants `IDS`. »

**D · Intégration** : « Mon bloc est la racine du dépôt (`requirements*.txt`, `pyproject.toml`, `.github/`, `scripts/`, `docs/`, `README.md`). Je commence par l'Issue D1 (structure), puis D2 et D3 (CI). La CI ne doit jamais appeler Yahoo Finance. »

# Feuille de route Issue par Issue

Chaque membre suit **sa** liste dans l'ordre. Pour chaque Issue : **Faire** (ce que Claude doit coder ou écrire), **Fichiers** (les seuls qu'on touche), **Tests** (à écrire dans la même PR) et **Fini quand** (ce que le reviewer vérifie avant d'approuver). Une Issue = une branche = une PR. Qui ouvre l'Issue, qui la code et qui la relit est donné par le tableau des rôles. Les signatures exactes sont dans la section « Spécifications détaillées ».

## Membre A · Données

**A1 · Périmètre du projet** (M0, relu par toute l'équipe)

- Faire : compléter `docs/PROJECT_SCOPE.md` avec l'équipe et les rôles, la question financière (« NVDA a-t-elle plus battu le NASDAQ-100 qu'AMD sur un an, et avec quel risque ? »), l'univers, la période (1 an, journalier), le prix ajusté, les KPI, le croquis du dashboard et les risques.
- Fichiers : `docs/PROJECT_SCOPE.md`.
- Fini quand : 4 approbations, le prof a validé et la date de validation est notée dans le fichier. **Aucun code avant ce merge.**

**A2 · Univers** (M1)

- Faire : écrire les constantes `INSTRUMENTS`, `BENCHMARK`, `TICKERS`, `NAMES`, `YAHOO_SYMBOLS` et la classe `DataUnavailableError`.
- Fichiers : `src/data/symbols.py`, `src/data/errors.py`, `tests/test_data_symbols.py`.
- Tests : `test_universe_has_two_instruments_and_no_aapl`, `test_every_ticker_has_a_name_and_a_yahoo_symbol`, `test_ndx_maps_to_caret_symbol`.
- Fini quand : `^NDX` n'apparaît que dans `YAHOO_SYMBOLS`.

**A3 · Normaliser l'historique Yahoo** (M1)

- Faire : `normalize_history(history, ticker)`, qui transforme un DataFrame Yahoo (index de dates, colonnes `Open`, `High`, `Low`, `Close`, `Volume`) en liste de lignes canoniques triées.
- Fichiers : `src/data/yahoo.py`, `tests/test_data_yahoo.py`.
- Tests : DataFrame de 3 lignes construit à la main, puis vérification des 7 clés, des types (`str`, `float`, `int`), de l'ordre et du ticker interne (`NDX`).
- Fini quand : aucun import de `yfinance` n'est nécessaire pour faire tourner le test.

**A4 · Télécharger un ticker** (M1)

- Faire : `fetch_yahoo_prices(ticker, period="1y", interval="1d")` avec `auto_adjust=True`, qui appelle `normalize_history`. DataFrame vide → `DataUnavailableError` ; ticker hors univers → `ValueError`.
- Fichiers : `src/data/yahoo.py`, `tests/test_data_yahoo.py`.
- Tests : `monkeypatch` de `yf.Ticker` par une fausse classe qui renvoie un DataFrame (cas normal) ou un DataFrame vide (erreur) ; ticker inconnu.
- Fini quand : la CI passe sans réseau et un essai manuel en local renvoie environ 250 lignes pour NVDA (le résultat est collé dans la PR).

**A5 · Télécharger tout l'univers** (M1)

- Faire : `fetch_universe(period="1y")`, qui renvoie `{"NVDA": [...], "AMD": [...], "NDX": [...]}`. Si un ticker échoue, on essaie quand même les autres, puis on lève `DataUnavailableError("Failed tickers: AMD")`.
- Tests : `test_fetch_universe_returns_three_tickers`, `test_fetch_universe_names_failed_tickers` (avec `monkeypatch` de `fetch_yahoo_prices`).

**A6 · Jeu de données d'exemple** (M1)

- Faire : `SAMPLE_PATH` et `load_sample_prices(path)` (lecture avec `csv.DictReader`, conversion des types, regroupement par ticker, tri). Vérifier que `data/sample/prices_sample.csv` a 20 dates, avec AMD sans une date et NDX à volume 0, et que `data/sample/README.md` dit que les valeurs sont fictives.
- Fichiers : `src/data/sample.py`, `data/sample/*`, `tests/test_data_sample.py`.
- Tests : 3 tickers, types corrects, dates croissantes, AMD a une ligne de moins.

**A7 · Qualité des données** (M2)

- Faire : `validate_rows(rows)` et `validate_series(series)`, qui renvoient une liste de messages en français (liste vide = OK).
- Fichiers : `src/data/quality.py`, `tests/test_data_quality.py`.
- Tests : `pytest.mark.parametrize` avec un cas par problème (clé manquante, prix négatif, `high < low`, date `2026/03/02`, date en double, ticker `AAPL`), plus un cas où tout est valide.

**A8 · Cache local** (M2)

- Faire : `save_cache(series, directory)` (un CSV par ticker) et `load_cache(directory)` (`None` si un fichier manque). `data/raw/` est déjà ignoré par Git (D1) : vérifier avec `git status` qu'aucun CSV de cache n'apparaît.
- Fichiers : `src/data/cache.py`, `tests/test_data_cache.py`.
- Tests : aller-retour identique avec `tmp_path`, puis `None` si le dossier est vide.

**A9 · Choix de la source avec repli** (M2)

- Faire : `get_prices(source)`, qui suit l'ordre Yahoo → cache → sample et renvoie `(series, mode, warnings)`.
- Fichiers : `src/data/source.py`, `tests/test_data_source.py`.
- Tests : quatre cas avec `monkeypatch` (Yahoo OK → `LIVE` ; Yahoo KO et cache OK → `CACHE` + 1 avertissement ; tout KO → `SAMPLE` + 1 avertissement ; `source="sample"` → `SAMPLE` sans avertissement), plus `ValueError` pour une source inconnue.
- Fini quand : C peut appeler `get_prices("sample")` sans aucun réseau.

**A10 · Documentation des données** (M3)

- Faire : écrire `docs/DATA.md` : source, symboles, prix ajusté (le split 10:1 de NVIDIA en 2024), format de la ligne canonique, modes LIVE/CACHE/SAMPLE, règles de qualité, limites de Yahoo.

**A11 · Release finale** (M4, avec D, relu par toute l'équipe)

- Faire : vérifier que `main` est vert et que les quatre dossiers `evidence/<pseudo>/` sont mergés, écrire `docs/EVIDENCE.md` (index : un lien par membre vers son dossier, plus les liens vers le Project, les Releases et l'onglet Actions), puis créer avec D la Release GitHub `v1.0.0` sur le tag produit par le workflow.

**A12 · Preuves individuelles de A** (M4) : voir « Preuves individuelles » ; dossier `evidence/<pseudo-de-A>/`.

## Membre B · Analytics

**B1 · Fixtures partagées** (M1, première PR de B)

- Faire : compléter `tests/conftest.py` avec les fixtures `three_series`, `empty_series`, `one_point_series`, `no_common_dates` et `known_closes` (closes 100, 120, 90, 150), écrites en lignes canoniques.
- Tests : `test_fixtures_are_canonical` (chaque ligne a les 7 clés).
- Fini quand : A, C et D savent que ces fixtures existent (lien envoyé dans le groupe).

**B2 · Alignement** (M1) : `align_series(series)` dans `src/analytics/align.py`. Tests : `three_series` donne 3 dates communes triées ; `empty_series` et `no_common_dates` lèvent `ValueError` ; la série d'entrée n'est pas modifiée.

**B3 · Dates écartées** (M1) : `dropped_dates(series, aligned)`. Test : `{"NVDA": 1, "AMD": 0, "NDX": 1}` sur `three_series`.

**B4 · Rendement sur la période** (M2) : `period_return(rows)` dans `src/analytics/returns.py`. Tests : 80 → 100 → 88 donne `approx(10.0)` ; une seule ligne → `ValueError`.

**B5 · Rendements journaliers** (M2) : `daily_returns(rows)`. Tests : 100 → 110 → 99 donne `[10.0, -10.0]`, avec la date du jour d'arrivée ; la longueur vaut `n - 1`.

**B6 · Base 100** (M2) : `base_100(rows)`. Tests : la première valeur vaut 100 et la dernière vaut `100 + period_return`.

**B7 · Rendement cumulé** (M2) : `cumulative_returns(rows)`. Test : `cumulative_returns == base_100 - 100` à chaque date.

**B8 · Performance relative** (M2) : `relative_performance(instr, bench)` dans `src/analytics/performance.py`. Tests : (-2, -5) donne +3 et (10, 15) donne -5.

**B9 · Filtre de période** (M2) : `PERIODS` et `filter_period(aligned, period)` dans `src/analytics/period.py`. Tests : sur 30 dates générées, `"1M"` garde les 21 dernières et `"1Y"` garde tout ; `"2Y"` lève `ValueError` ; les trois séries filtrées ont les mêmes dates.

**B10 · Volatilité et drawdown** (M3) : `annualized_volatility` et `max_drawdown` dans `src/analytics/risk.py`. Tests : prix constants → volatilité 0 ; `known_closes` → drawdown -25,0 ; moins de 3 prix → `ValueError` pour la volatilité.

**B11 · Corrélation** (M3) : `correlation(rows_a, rows_b)`. Tests : une série avec elle-même donne 1,0 ; avec son opposé en rendements donne environ -1 ; des longueurs différentes lèvent `ValueError`.

**B12 · Méthodologie** (M3) : écrire `docs/METHODOLOGY.md` avec chaque formule (en texte), un exemple chiffré à la main par indicateur, le choix de l'intersection des dates, le facteur √252 et les limites (pas de dividendes hors prix ajusté, pas de taux sans risque).

**B13 · Preuves individuelles de B** (M4) : dossier `evidence/<pseudo-de-B>/`.

## Membre C · Dashboard

**C1 · Contrat du snapshot** (M1)

- Faire : figer le schéma du snapshot. Écrire un **faux snapshot** à la main (`tests/fake_snapshot.py`) qui respecte exactement le schéma de la spécification, et une première version de `build_snapshot_from_series` qui renvoie ce schéma avec les champs d'en-tête réels (source, mode, tickers, noms) et des vues construites simplement. Les vraies fonctions de B seront branchées par l'Issue **C12**, une fois B2 à B9 mergées.
- Fichiers : `src/app/snapshot.py`, `tests/test_app_snapshot.py`, `tests/fake_snapshot.py`.
- Tests : toutes les clés sont présentes, les 4 vues existent, `base_100` commence à 100.

**C2 · Squelette Dash** (M2) : `create_app(snapshot)` et `main()` dans `src/app/dashboard.py`, avec un layout vide qui contient déjà tous les `IDS` (définis dans `src/app/components.py`). Test : `test_layout_contains_all_ids`. Fini quand `bash scripts/run.sh sample` ouvre la page sur le port 8050 (capture d'écran dans la PR).

**C3 · En-tête** (M2) : `header(snapshot)`, qui affiche le titre, la source, le mode, la période, la fréquence et le nombre de dates communes. Test : le texte du mode est présent dans le composant.

**C4 · Cartes KPI** (M2) : `kpi_cards(view, names)` : 3 cartes de rendement et 2 cartes d'écart (`+4.33 pts`), en vert ou en rouge. Test : 5 cartes ; signe et format corrects.

**C5 · Graphique base 100** (M2) : `base100_figure(view, metric)`, avec 3 courbes, des couleurs fixes, un titre et des axes titrés. Test : 3 traces, noms `NVDA`, `AMD`, `NDX`.

**C6 · Sélecteur de période** (M3) : `dcc.RadioItems` avec `1M`, `3M`, `6M`, `1Y`, plus `update_view` et `register_callbacks` dans `src/app/callbacks.py`. Test : `update_view(snap, "1M", "base_100")` renvoie une figure dont les dates sont celles de la vue 1M.

**C7 · Sélecteur de métrique** (M3) : choix entre `base_100` et `cumulative`, ajouté comme deuxième `Input` du callback. Test : le titre de l'axe Y change selon la métrique.

**C8 · Avertissements** (M3) : `warnings_banner(snapshot)` : bandeau orange si le mode n'est pas `LIVE`, une ligne par avertissement, et un message au lieu du graphique si la vue a moins de 2 dates. Test : `test_banner_shows_sample_mode`.

**C9 · Graphique relatif** (M3) : `relative_figure(view)` : barres de l'écart NVDA et AMD contre le NDX, en points. Test : 2 barres avec les bonnes valeurs.

**C10 · Lisibilité** (M4) : mise en page (grille, marges, police, tailles) et légende claire. Captures avant/après dans la PR.

**C11 · Tests du dashboard** (M4) : compléter `tests/test_app_*.py` pour couvrir chaque fonction de `components.py` et `callbacks.py`.

**C12 · Brancher les vrais calculs** (M3, dépend de B2 à B9) : `build_snapshot_from_series` appelle `align_series`, `dropped_dates`, `filter_period`, `period_return`, `base_100`, `cumulative_returns`, `relative_performance` (et `risk` / `correlation` si B10 et B11 sont mergées). Tests : sur `three_series`, les rendements du snapshot sont égaux à ceux calculés directement avec les fonctions de B ; `bash scripts/run.sh sample` affiche les vraies valeurs (capture dans la PR).

**C13 · Preuves individuelles de C** (M4) : dossier `evidence/<pseudo-de-C>/`.

## Membre D · Intégration

**D1 · Structure du projet** (M1, première PR de code de l'équipe) : dossiers `src/data`, `src/analytics`, `src/app` avec `__init__.py`, `tests/`, `data/sample/`, `docs/` ; fichiers `requirements.txt`, `requirements-dev.txt`, `pyproject.toml`, `.gitignore` complété (ajouter `data/raw/`) et `docs/SPEC.md` (fourni, copié tel quel). Test : `tests/test_smoke.py` importe les trois paquets. Fini quand `pytest -q` passe sur un clone propre.

**D2 · Job lint** (M1) : `.github/workflows/ci.yml` avec le job `lint` (`ruff check .` et `ruff format --check .`). Preuve dans la PR : la sortie d'un essai **local** où un import inutile fait échouer `ruff check .` (F401), annulé ensuite. Ne pas pousser de commit volontairement cassé.

**D3 · Job test** (M1) : ajouter le job `test` (`needs: lint`, installation des dépendances, `pytest -q`). Fini quand l'onglet Actions montre `lint` puis `test` en vert sur la PR.

**D4 · Scripts** (M1) : `scripts/setup.sh`, `check.sh` et `run.sh`, exécutables et commençant par `set -euo pipefail`. Fini quand `bash scripts/check.sh` passe en local (sortie collée dans la PR).

**D5 · Modèles du prof** (M1) : reprendre les trois modèles du prof (`ISSUE_FEATURE.md`, `PULL_REQUEST.md`, `REVIEW_GUIDE.md` du dossier `collaboration/templates/` du Starter) dans `.github/ISSUE_TEMPLATE/feature.md`, `.github/pull_request_template.md` et `docs/REVIEW_GUIDE.md`, en remplaçant seulement `python src/main.py` par `bash scripts/check.sh` et `bash scripts/run.sh sample`. Fini quand l'Issue suivante de l'équipe est créée avec le modèle et que la PR suivante s'ouvre pré-remplie.

**D6 · Guide de contribution** (M1) : `docs/CONTRIBUTING.md` avec le workflow, le nommage des branches et des commits, la rotation des reviews, la règle « jamais de push sur main » et la manière de résoudre un conflit.

**D7 · README** (M3) : objectif, univers, installation en 5 commandes, lancement (`sample` et `yahoo`), tests, architecture (arbre des dossiers), capture du dashboard, limites et liens vers `docs/`.

**D8 · Workflow de release** (M3) : `scripts/next_version.sh` et `.github/workflows/release.yml`. `next_version.sh` lit tous les sujets de commit depuis le dernier tag (avec les merge commits, les commits de chacun restent dans l'historique de `main`). Test local : `bash scripts/next_version.sh` affiche la prochaine version. Fini quand le merge suivant contenant un `feat:` crée un tag `v0.x.0`.

**D9 · Reproductibilité** (M4) : `scripts/repro_check.sh` et `docs/REPRODUCIBILITY.md`, avec la sortie réelle d'un clone propre (date, version de Python, résultat de pytest).

**D10 · Limites et dépannage** (M4) : `docs/LIMITATIONS.md` : Yahoo indisponible ou limité, dates différentes entre marchés, mode SAMPLE, port 8050 déjà pris, scripts non exécutables sous Windows.

**D11 · Réglages du dépôt** (M0 pour les réglages, PR en M4) : le **propriétaire** du dépôt fait les réglages Settings (seul à y avoir accès) et D les vérifie. Protection de `main` (PR obligatoire, 1 approbation, checks `lint` et `test` requis dès que D3 est mergée, pas de push direct), merge par **merge commit** uniquement, suppression automatique des branches mergées, labels, jalons, tableau Project. La PR de D11 documente ces réglages dans `docs/CONTRIBUTING.md` (avec captures) et vérifie qu'aucun fichier inutile n'est suivi.

**D12 · Preuves individuelles de D** (M4) : dossier `evidence/<pseudo-de-D>/`.

## Preuves individuelles (A12, B13, C13, D12)

Chaque membre ouvre **sa propre** PR de preuves en fin de projet, sur le modèle des checkpoints du prof (`docs/04_CHECKPOINTS_AND_EVIDENCE.md` du Starter). Ce sont des preuves personnelles : on ne copie jamais la capture d'un autre.

```
evidence/<pseudo-github>/
├── README.md
├── 01_final_market_data.png    # get_prices en mode LIVE (ou le mode réellement utilisé, affiché tel quel)
├── 02_dash_dashboard.png       # le dashboard : instrument, benchmark, période, fréquence, rendements, écart, base 100
├── 03_final_pull_request.png   # SA meilleure PR : branche → PR → review → merge
└── 04_reproducible_run.png     # clone propre : git clone, pip install -r, pytest, lancement
```

Modèle de `README.md` (les noms de fichiers listés doivent être exactement ceux du dossier) :

```markdown
# Projet final MarketPulse IF5-T04

## Étudiant
- Nom : ...
- GitHub : @...
- Bloc : A · Données

## Contribution
- Issues codées : #.., #.., ...
- Pull Requests : #.., #.., ...
- PR relues (reviews) : #.., #.., ...
- Issues ouvertes pour l'équipe : #.., ...
- Commits principaux : abc1234, def5678

## Travail réalisé
Deux ou trois phrases sur ce que fait mon code et où il se place dans le projet.

## Principale difficulté
Une difficulté réelle et comment je l'ai résolue.

## Preuves
- 01_final_market_data.png
- 02_dash_dashboard.png
- 03_final_pull_request.png
- 04_reproducible_run.png
```

Avant de committer une capture : vérifier qu'elle ne montre ni mot de passe, ni jeton GitHub, ni e-mail ou identifiant scolaire.
