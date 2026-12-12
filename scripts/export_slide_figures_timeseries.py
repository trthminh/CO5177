"""Re-draw the notebook figures in slide format: larger text, shape that fits next to the bullets.

Runs a copy of notebooks/timeseries.ipynb with a bigger font and figure size (the notebook itself is not changed),
then saves each figure to latex/figures/timeseries/slides/. Takes about 6 minutes (the notebook runs in full).
Run from CO5177:  python scripts/export_slide_figures_timeseries.py
"""
import base64
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = ROOT / "notebooks" / "timeseries.ipynb"
OUT = ROOT / "latex" / "figures" / "timeseries" / "slides"

# slide format: 15 pt text; figure sizes chosen so the text stays about 15 pt on the slide
STYLE = ('plt.rcParams.update({"figure.figsize": (8, 5), "font.size": 15, "xtick.labelsize": 13, '
         '"ytick.labelsize": 13, "figure.constrained_layout.use": True})')
SIZES = {
    "figsize=(15, 4.5)": "figsize=(11, 4.3)",     # lag scatter: full slide width
    "figsize=(11, 5)": "figsize=(8, 5)",          # holidays, feature importance
}

# title in the notebook -> file name
FIGURES = {
    "Share of hours observed per month": "ts_coverage_heatmap.png",
    "Train, validation and test periods": "ts_split.png",
    "Distribution of traffic volume, by time of day": "ts_target_hist.png",
    "Traffic by hour of day": "ts_target_by_hour.png",
    "Traffic now vs traffic before": "ts_lag_scatter.png",
    "Change in daily traffic on holidays": "ts_holiday_each.png",
    "Forecast vs actual, last three days": "ts_forecast_test.png",
    "Feature importance by group": "ts_importance.png",
}

nb = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
for cell in nb["cells"]:
    if cell["cell_type"] != "code":
        continue
    src = "".join(cell["source"])
    src = src.replace('plt.rcParams["figure.figsize"] = (11, 4)', STYLE)
    for old, new in SIZES.items():
        src = src.replace(old, new)
    cell["source"] = src

with tempfile.TemporaryDirectory() as tmp:
    copy = Path(tmp) / "timeseries_slides.ipynb"
    copy.write_text(json.dumps(nb, ensure_ascii=False), encoding="utf-8")
    subprocess.run([sys.executable, "-m", "nbconvert", "--to", "notebook", "--execute", "--inplace",
                    "--ExecutePreprocessor.timeout=-1", str(copy)], check=True, cwd=NOTEBOOK.parent)
    cells = json.loads(copy.read_text(encoding="utf-8"))["cells"]

OUT.mkdir(parents=True, exist_ok=True)
for title, name in FIGURES.items():
    cell = next(c for c in cells if c["cell_type"] == "code" and title in "".join(c["source"]))
    png = next(o["data"]["image/png"] for o in cell["outputs"] if "image/png" in o.get("data", {}))
    (OUT / name).write_bytes(base64.b64decode(png))
    print("saved", name)
