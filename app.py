import os
import sys

import requests

API_URL = "http://api.openweathermap.org/data/2.5/weather"

def get_api_key() -> str:
    key = os.getenv("OPENWEATHER_API_KEY", "").strip()
    if not key:
        key = input("Enter your OpenWeather API key: ").strip()
    if not key:
        print("Error: API key is required. Set OPENWEATHER_API_KEY or enter it when prompted.")
        sys.exit(1)
    return key

def build_query(city: str, country: str = "") -> str:
    city = city.strip()
    country = country.strip().upper()
    if country:
        return f"{city},{country}"
    return city


def fetch_weather(city: str, api_key: str, country: str = "") -> dict:
    query = build_query(city, country)
    response = requests.get(
        API_URL,
        params={"q": query, "appid": api_key, "units": "metric"},
        timeout=10,
    )

    if response.status_code == 404:
        location = f"{city}, {country}" if country else city
        raise ValueError(
            f"Location '{location}' not found. "
            "Enter a city name (e.g. London). Optionally add a 2-letter country code (e.g. GB)."
        )
    if response.status_code == 401:
        raise ValueError("Invalid API key. Check your OpenWeather credentials.")
    if not response.ok:
        raise RuntimeError(f"API request failed (status {response.status_code}).")

    return response.json()

def display_weather(data: dict) -> None:
    city = data["name"]
    country_code = data.get("sys", {}).get("country", "")
    temp = data["main"]["temp"]
    humidity = data["main"]["humidity"]
    description = data["weather"][0]["description"].capitalize()

    print(f"\nCity: {city}")
    if country_code:
        print(f"Country code: {country_code}")
    print(f"Temperature: {temp}°C")
    print(f"Weather: {description}")
    print(f"Humidity: {humidity}%")

def main() -> None:
    city = input("Enter city name: ").strip()
    if not city:
        print("Error: City name cannot be empty.")
        sys.exit(1)

    country = input("Enter country code (optional, e.g. US, GB): ").strip()

    api_key = get_api_key()

    try:
        data = fetch_weather(city, api_key, country)
        display_weather(data)
    except ValueError as exc:
        print(f"Error: {exc}")
        sys.exit(1)
    except requests.Timeout:
        print("Error: Request timed out. Check your internet connection.")
        sys.exit(1)
    except requests.RequestException as exc:
        print(f"Error: Could not reach weather service ({exc}).")
        sys.exit(1)
    except (KeyError, IndexError):
        print("Error: Unexpected response from weather API.")
        sys.exit(1)
    except RuntimeError as exc:
        print(f"Error: {exc}")
        sys.exit(1)

if __name__ == "__main__":
    main()
