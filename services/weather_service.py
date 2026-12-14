import requests


GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"


def get_weather(city: str) -> str:
    """Get the current weather for a city using the Open-Meteo API."""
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
                "current_weather": "true",
            },
            timeout=5,
        )
        weather_response.raise_for_status()
        weather_data = weather_response.json()

        current_weather = weather_data.get("current_weather")
        if not current_weather:
            return f"Could not get the current weather for '{display_name}'."

        temperature = current_weather.get("temperature")
        wind_speed = current_weather.get("windspeed")
        if temperature is None or wind_speed is None:
            return f"The weather data for '{display_name}' is incomplete."

        return (
            f"The current temperature in {display_name} is {temperature}°C, "
            f"with wind speeds of {wind_speed} km/h."
        )
    except requests.RequestException as exc:
        return f"Error while contacting the weather service: {exc}"
    except (TypeError, ValueError) as exc:
        return f"Error while processing weather data: {exc}"
