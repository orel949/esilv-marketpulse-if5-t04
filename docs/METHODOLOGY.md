# Methodology

This page explains every calculation made in `src/analytics/`, with a small example that can be checked by hand. All the prices in the examples are made up.

## 1. Data used

- Closing prices, one per trading day, adjusted for splits and dividends.
- Three series: NVIDIA (`NVDA`), AMD (`AMD`) and the NASDAQ-100 (`NDX`), which is the benchmark.
- Results are in percent (%), except the relative performance (percentage points) and the correlation (no unit).

## 2. Common dates

Functions: `align_series` and `dropped_dates` in `align.py`.

We only keep the dates that exist in the three series (the intersection). If a date is missing for one ticker, it is removed for the others too.

Example: NVDA and NDX have March 2, 3, 4 and 5. AMD has March 2, 3 and 5. We keep March 2, 3 and 5. The dropped dates are NVDA 1, AMD 0, NDX 1.

Why this choice: the three series are compared on exactly the same days, and we never invent a price. The other option was to copy the last known price, but this creates a fake return of 0 %.

If one series is empty, or if there is no common date, the program raises an error.

## 3. Period

Function: `filter_period` in `period.py`.

We keep the last dates of the aligned series:

| Period | Dates kept |
|---|---|
| 1M | 21 |
| 3M | 63 |
| 6M | 126 |
| 1Y | all |

There are about 21 trading days in a month. If the series is shorter than the period, everything is kept.

## 4. Returns

Functions in `returns.py`.

### Return over the period (%)

`(last close / first close - 1) x 100`

Example: 80, 100, 88 gives (88 / 80 - 1) x 100 = **10 %**. The prices in the middle do not change the result.

### Daily returns (%)

`(close of the day / close of the day before - 1) x 100`

Example: 100, 110, 99 gives **+10 %**, then **-10 %**. There is one return less than prices, and each return has the date of the second day.

### Base 100 (index, starts at 100)

`close of the day / first close x 100`

Example: 80, 100, 88 gives **100, 125, 110**. The three curves start at the same point, so they are easy to compare even if the prices are very different.

### Cumulative return (%)

`base 100 - 100`

Example: 80, 100, 88 gives **0 %, +25 %, +10 %**. The last value is the return over the period.

## 5. Relative performance (percentage points)

Function: `relative_performance` in `performance.py`.

`return of the instrument - return of the benchmark`

Example: the instrument makes -2 % and the benchmark -5 %. The result is -2 - (-5) = **+3 points**. The instrument lost money, but it did better than the benchmark.

## 6. Risk

Functions in `risk.py`.

### Annualized volatility (%)

`standard deviation of the daily returns x sqrt(252)`

We use the sample standard deviation (divided by n - 1). At least 3 prices are needed.

Example: the daily returns are +1 % and -1 %. The mean is 0, so the standard deviation is sqrt((1 + 1) / 1) = 1.41 %. The volatility is 1.41 x 15.87 = **22.4 %**.

Why sqrt(252): there are about 252 trading days in a year. If daily returns are independent, the variances add up, so the variance over a year is 252 times the daily one. The standard deviation is multiplied by sqrt(252).

### Maximum drawdown (%)

`lowest value of (close / highest close so far - 1) x 100`

Example: 100, 120, 90, 150. The highest price before the fall is 120, then the price goes down to 90. The result is (90 / 120 - 1) x 100 = **-25 %**. It is always 0 or negative.

### Correlation with the benchmark (from -1 to 1)

Pearson correlation of the daily returns of the instrument and the benchmark, on the same dates.

Example: the returns are 10, 0, -10 for A and 4, 4, -2 for B. The means are 0 and 2, so the gaps to the mean are 10, 0, -10 and 2, 2, -4.

- Sum of the products: 20 + 0 + 40 = 60
- Sums of the squares: 200 and 24
- Correlation: 60 / sqrt(200 x 24) = **0.87**

We use returns and not prices, because two prices that both go up over a year look linked even if their daily moves are not.

## 7. Limitations

- The adjusted prices of the stocks include dividends, but the NASDAQ-100 index (`^NDX`) does not. This gives a very small advantage to a stock that pays dividends.
- No risk-free rate is used, so there is no Sharpe ratio.
- When a date is dropped, the next daily return covers more than one day.
- With a short period (1M), the volatility and the correlation use only 20 returns, so they are less reliable.
- sqrt(252) supposes that daily returns are independent, which is not exactly true in real markets.
- Past results say nothing certain about the future. This project is not investment advice.