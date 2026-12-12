"""Copy the figures saved in notebooks/timeseries.ipynb to latex/figures/timeseries/ (report and slides).

Each figure is found by its title in the cell source, so the notebook must be run first.
Run from CO5177:  python scripts/export_figures_timeseries.py
"""
import base64
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = ROOT / "notebooks" / "timeseries.ipynb"
OUT = ROOT / "latex" / "figures" / "timeseries"

# title in the notebook -> file name
FIGURES = {
    "Share of hours observed per month": "ts_coverage_heatmap.png",
    "Train, validation and test periods": "ts_split.png",
    "Distribution of traffic volume, by time of day": "ts_target_hist.png",
    "Traffic by hour of day": "ts_target_by_hour.png",
    "Traffic now vs traffic before": "ts_lag_scatter.png",
    "Weather inputs on the training period": "ts_weather_inputs.png",
    "Change in daily traffic on holidays": "ts_holiday_each.png",
    "Forecast vs actual, last three days": "ts_forecast_test.png",
    "Feature importance by group": "ts_importance.png",
}

cells = json.loads(NOTEBOOK.read_text(encoding="utf-8"))["cells"]
OUT.mkdir(parents=True, exist_ok=True)
for title, name in FIGURES.items():
    cell = next(c for c in cells if c["cell_type"] == "code" and title in "".join(c["source"]))
    png = next(o["data"]["image/png"] for o in cell["outputs"] if "image/png" in o.get("data", {}))
    (OUT / name).write_bytes(base64.b64decode(png))
    print("saved", name)
