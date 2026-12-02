def calculate_uhi_intensity(urban_temp, rural_temp):
    """UHI Intensity = urban temperature minus rural temperature (in °C)."""
    return round(urban_temp - rural_temp, 2)


def classify_heat(uhi_intensity):
    """Turn a UHI Intensity number into Low, Moderate or High."""
    if uhi_intensity < 2:
        return "Low"
    elif uhi_intensity <= 4:
        return "Moderate"
    else:
        return "High"


def get_contributing_factors(built_up_pct, green_cover_pct, wind_speed_kmh):
    """Explain what is making a city hotter or cooler. Returns a list of 3 dictionaries."""
    factors = []

    # 1. Built-up area (buildings, roads, concrete)
    if built_up_pct >= 65:
        effect = "Increases heat"
        reason = "Lots of concrete and asphalt absorb and store heat."
    elif built_up_pct < 45:
        effect = "Reduces heat"
        reason = "Fewer buildings and roads means less stored heat."
    else:
        effect = "Neutral"
        reason = "A moderate amount of buildings and roads."
    factors.append({"factor": "Built-up area", "value": f"{built_up_pct}%",
                    "effect": effect, "reason": reason})

    # 2. Green cover (trees, parks, plants)
    if green_cover_pct < 20:
        effect = "Increases heat"
        reason = "Too few trees and plants to give shade and cool the air."
    elif green_cover_pct >= 30:
        effect = "Reduces heat"
        reason = "Trees and plants give shade and cool the air."
    else:
        effect = "Neutral"
        reason = "A moderate amount of greenery."
    factors.append({"factor": "Green cover", "value": f"{green_cover_pct}%",
                    "effect": effect, "reason": reason})

    # 3. Wind speed
    if wind_speed_kmh < 6:
        effect = "Increases heat"
        reason = "Weak wind lets hot air stay trapped over the city."
    elif wind_speed_kmh >= 12:
        effect = "Reduces heat"
        reason = "Strong wind carries heat away."
    else:
        effect = "Neutral"
        reason = "A moderate breeze."
    factors.append({"factor": "Wind speed", "value": f"{wind_speed_kmh} km/h",
                    "effect": effect, "reason": reason})

    return factors