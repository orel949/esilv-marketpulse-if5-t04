# Limitations and troubleshooting

## Known limitations

- **Data source:** Yahoo Finance is a free service that can be unavailable, slow or rate limited.
- **Dates:** only the dates common to NVDA, AMD and NDX are compared. The other dates are dropped.
- **Period:** the dashboard covers at most one year of daily prices.
- **Snapshot:** data is loaded when the application starts. Restart it to get newer prices.
- **SAMPLE mode:** the values are fictitious and must not be used to judge performance.
- **Risk:** volatility and drawdown describe the past only. No risk-free rate is used.
- **Scripts:** they need Bash (Git Bash on Windows).

## Troubleshooting

### Yahoo Finance is unavailable
The dashboard falls back to the cache, then to the sample data, and shows the mode. To work offline:

```bash
bash scripts/run.sh sample
```

### Port 8050 is already in use
Stop the other dashboard with `Ctrl+C`. To find the process:

```bash
netstat -ano | grep 8050        # Windows (Git Bash)
lsof -i :8050                   # macOS / Linux
```

### A script does not run on Windows
Run it from Git Bash with `bash scripts/<name>.sh`. If the error mentions `\r`, save the file with **LF** line endings.

### `ModuleNotFoundError`
Activate the virtual environment, or run `bash scripts/setup.sh` again.
