from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
CSV_PATH = ROOT / "data" / "uhi_dataset.csv"

rng = np.random.default_rng(42)

# Each city's typical values, taken from the current CSV
old = pd.read_csv(CSV_PATH)
profile = old.groupby("city").mean(numeric_only=True)

dates = pd.date_range("2022-01-01", "2026-12-02", freq="D")
day_of_year = dates.dayofyear.to_numpy()

# Seasonal swing: warmest around day 150 (late May), coolest around day 330
season = 4 * np.sin(2 * np.pi * (day_of_year - 60) / 365)

frames = []
for city, p in profile.iterrows():
    n = len(dates)
    base_gap = p["urban_temp_c"] - p["rural_temp_c"]

    wind = np.clip(rng.normal(p["wind_speed_kmh"], 3, n), 0.5, None)
    green = np.clip(rng.normal(p["green_cover_pct"], 2, n), 5, 60)
    built = np.clip(rng.normal(p["built_up_area_pct"], 4, n), 30, 95)

    # More built-up area = hotter city, more green cover and wind = cooler city
    gap = (
        base_gap
        + 0.04 * (built - p["built_up_area_pct"])
        - 0.05 * (green - p["green_cover_pct"])
        - 0.10 * (wind - p["wind_speed_kmh"])
        + rng.normal(0, 0.4, n)
    )
    gap = np.clip(gap, 0.2, None)

    rural = p["rural_temp_c"] + season + rng.normal(0, 1.2, n)
    urban = rural + gap

    frames.append(pd.DataFrame({
        "city": city,
        "date": dates.strftime("%Y-%m-%d"),
        "urban_temp_c": urban.round(1),
        "rural_temp_c": rural.round(1),
        "wind_speed_kmh": wind.round(1),
        "green_cover_pct": green.round().astype(int),
        "built_up_area_pct": built.round().astype(int),
    }))

new = pd.concat(frames, ignore_index=True)
new.to_csv(CSV_PATH, index=False)

print("Dataset created!")
print("Rows and columns:", new.shape)
print(new.groupby("city")["date"].agg(["min", "max", "count"]))