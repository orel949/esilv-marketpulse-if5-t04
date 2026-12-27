"""Tests for the offline sample dataset."""

from data.sample import SAMPLE_PATH, load_sample_prices


def test_sample_file_exists():
    assert SAMPLE_PATH.exists()


def test_load_sample_prices_has_three_tickers():
    series = load_sample_prices()

    assert set(series) == {"NVDA", "AMD", "NDX"}


def test_load_sample_prices_types_and_order():
    series = load_sample_prices()

    for rows in series.values():
        dates = [row["date"] for row in rows]
        assert dates == sorted(dates)
        for row in rows:
            assert isinstance(row["date"], str)
            assert isinstance(row["close"], float)
            assert isinstance(row["volume"], int)


def test_sample_has_one_missing_amd_date_and_zero_index_volume():
    series = load_sample_prices()

    assert len(series["NVDA"]) == 20
    assert len(series["NDX"]) == 20
    assert len(series["AMD"]) == 19
    assert all(row["volume"] == 0 for row in series["NDX"])


def test_load_sample_prices_reads_a_custom_file(tmp_path):
    path = tmp_path / "prices.csv"
    path.write_text(
        "date,ticker,open,high,low,close,volume\n"
        "2026-03-03,NVDA,2,3,1,2,10\n"
        "2026-03-02,NVDA,1,2,0.5,1,10\n",
        encoding="utf-8",
    )

    series = load_sample_prices(path)

    assert [row["date"] for row in series["NVDA"]] == ["2026-03-02", "2026-03-03"]
