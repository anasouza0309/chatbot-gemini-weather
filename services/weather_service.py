import requests


GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"


WEATHER_CODES = {
    0: "Clear sky",
    1: "Mostly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    56: "Light freezing drizzle",
    57: "Dense freezing drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    66: "Light freezing rain",
    67: "Heavy freezing rain",
    71: "Slight snow fall",
    73: "Moderate snow fall",
    75: "Heavy snow fall",
    77: "Snow grains",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    85: "Slight snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail",
}


def get_cardinal_direction(degrees):
    if degrees is None:
        return None

    directions = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
    index = round(degrees / 45) % 8
    return directions[index]


def get_weather(city: str) -> str:
    """Get detailed current weather for a city using the Open-Meteo API."""
    city = city.strip() if city else ""
    if not city:
        return "Enter a city name to check the weather."

    try:
        geo_response = requests.get(
            GEOCODING_URL,
            params={"name": city, "count": 1, "language": "en"},
            timeout=5,
        )
        geo_response.raise_for_status()
        geo_data = geo_response.json()

        results = geo_data.get("results")
        if not results:
            return f"Could not find a city named '{city}'."

        location = results[0]
        latitude = location.get("latitude")
        longitude = location.get("longitude")
        if latitude is None or longitude is None:
            return f"Could not get the coordinates for '{city}'."

        location_name = location.get("name", city)
        state = location.get("admin1")
        display_name = f"{location_name}, {state}" if state else location_name

        weather_response = requests.get(
            WEATHER_URL,
            params={
                "latitude": latitude,
                "longitude": longitude,
                "current": ",".join(
                    [
                        "temperature_2m",
                        "relative_humidity_2m",
                        "apparent_temperature",
                        "is_day",
                        "precipitation",
                        "rain",
                        "weather_code",
                        "cloud_cover",
                        "wind_speed_10m",
                        "wind_direction_10m",
                        "wind_gusts_10m",
                    ]
                ),
                "temperature_unit": "celsius",
                "wind_speed_unit": "kmh",
                "precipitation_unit": "mm",
            },
            timeout=5,
        )
        weather_response.raise_for_status()
        weather_data = weather_response.json()

        current = weather_data.get("current")
        if not current:
            return f"Could not get the current weather for '{display_name}'."

        temperature = current.get("temperature_2m")
        wind_speed = current.get("wind_speed_10m")
        if temperature is None or wind_speed is None:
            return f"The weather data for '{display_name}' is incomplete."

        apparent_temperature = current.get("apparent_temperature")
        humidity = current.get("relative_humidity_2m")
        precipitation = current.get("precipitation")
        rain = current.get("rain")
        cloud_cover = current.get("cloud_cover")
        wind_direction = get_cardinal_direction(current.get("wind_direction_10m"))
        wind_gusts = current.get("wind_gusts_10m")
        weather_code = current.get("weather_code")
        condition = WEATHER_CODES.get(weather_code, "Unknown conditions")

        details = [
            f"Current conditions in {display_name}: {condition}.",
            f"Temperature: {temperature}°C",
        ]

        if apparent_temperature is not None:
            details.append(f"feels like {apparent_temperature}°C")
        if humidity is not None:
            details.append(f"humidity {humidity}%")
        if cloud_cover is not None:
            details.append(f"cloud cover {cloud_cover}%")

        details.append(f"wind {wind_speed} km/h")
        if wind_direction:
            details.append(f"from {wind_direction}")
        if wind_gusts is not None:
            details.append(f"gusts up to {wind_gusts} km/h")

        if rain is not None:
            details.append(f"rain {rain} mm")
        if precipitation is not None:
            details.append(f"total precipitation {precipitation} mm")

        return ". ".join(details) + "."
    except requests.RequestException as exc:
        return f"Error while contacting the weather service: {exc}"
    except (TypeError, ValueError) as exc:
        return f"Error while processing weather data: {exc}"
