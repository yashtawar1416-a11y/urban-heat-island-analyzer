import numpy as np
import pandas as pd

# Fixed seed: the "random" numbers are the same every time we run the script
np.random.seed(42)

# Rough facts about each city (made-up but realistic values)
cities = {
    "Mumbai":    {"base_temp": 29, "built_up": 72, "green": 18, "pop": 21000},
    "Delhi":     {"base_temp": 28, "built_up": 68, "green": 20, "pop": 11000},
    "Chennai":   {"base_temp": 30, "built_up": 70, "green": 15, "pop": 26000},
    "Kolkata":   {"base_temp": 28, "built_up": 74, "green": 14, "pop": 24000},
    "Bengaluru": {"base_temp": 25, "built_up": 55, "green": 30, "pop": 4300},
    "Pune":      {"base_temp": 26, "built_up": 50, "green": 25, "pop": 6000},
    "Mysuru":    {"base_temp": 25, "built_up": 38, "green": 40, "pop": 3000},
}

# How each season changes temperature, humidity and wind
season_info = {
    "Winter":       {"temp_offset": -4, "humidity": 50, "wind": 8},
    "Summer":       {"temp_offset": 6,  "humidity": 40, "wind": 11},
    "Monsoon":      {"temp_offset": 1,  "humidity": 85, "wind": 14},
    "Post-Monsoon": {"temp_offset": 2,  "humidity": 62, "wind": 7},
}


def get_season(month):
    """Turn a month number (1-12) into a season name."""
    if month in (12, 1, 2):
        return "Winter"
    if month in (3, 4, 5):
        return "Summer"
    if month in (6, 7, 8, 9):
        return "Monsoon"
    return "Post-Monsoon"


# One reading per day for the whole of 2024
dates = pd.date_range("2024-01-01", "2024-12-31", freq="D")

rows = []
for city, info in cities.items():
    for date in dates:
        season = get_season(date.month)
        s = season_info[season]

        # City features, with a little daily variation
        built_up = np.clip(np.random.normal(info["built_up"], 3), 5, 95)
        green = np.clip(np.random.normal(info["green"], 2), 2, 60)
        pop = info["pop"] * np.random.uniform(0.95, 1.05)

        # Weather
        humidity = np.clip(np.random.normal(s["humidity"], 6), 20, 100)
        wind = np.clip(np.random.normal(s["wind"], 3), 1, 30)

        # Rural temperature, then the extra heat the city adds on top
        rural = info["base_temp"] + s["temp_offset"] + np.random.normal(0, 1.5)
        extra_heat = (
            0.05 * built_up
            - 0.04 * green
            + 0.00004 * pop
            - 0.08 * wind
            + 1.5
            + np.random.normal(0, 0.4)
        )
        extra_heat = max(extra_heat, 0)  # the city is never cooler here
        urban = rural + extra_heat

        rows.append({
            "city": city,
            "date": date.strftime("%Y-%m-%d"),
            "urban_temp_c": round(urban, 1),
            "rural_temp_c": round(rural, 1),
            "humidity_pct": round(humidity),
            "wind_speed_kmh": round(wind, 1),
            "green_cover_pct": round(green),
            "built_up_area_pct": round(built_up),
            "population_density": round(pop),
            "season": season,
        })

df = pd.DataFrame(rows)

# Keep only the 7 columns we want in the final file
df = df[["city", "date", "urban_temp_c", "rural_temp_c",
         "wind_speed_kmh", "green_cover_pct", "built_up_area_pct"]]

df.to_csv("data/uhi_dataset.csv", index=False)

print("Dataset created!")
print("Rows and columns:", df.shape)
print(df.head())