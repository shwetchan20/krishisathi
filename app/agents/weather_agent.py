import requests

from app.utils.logger import log


class WeatherAgent:

    BASE_URL = "https://api.open-meteo.com/v1/forecast"

    CITY_COORDINATES = {
        "Delhi": (28.6139, 77.2090),
        "Mumbai": (19.0760, 72.8777),
        "Pune": (18.5204, 73.8567),
        "Nagpur": (21.1458, 79.0882),
        "Hyderabad": (17.3850, 78.4867),
        "Bengaluru": (12.9716, 77.5946),
        "Chennai": (13.0827, 80.2707),
        "Kolkata": (22.5726, 88.3639),
    }

    def get_weather(
        self,
        latitude=None,
        longitude=None,
        city=None
    ):
        """
        Priority:
        1. GPS coordinates
        2. City
        3. Delhi (default)
        """

        # -----------------------------
        # Choose Coordinates
        # -----------------------------

        if latitude is not None and longitude is not None:

            source = "GPS"

        else:

            if city and city in self.CITY_COORDINATES:

                latitude, longitude = self.CITY_COORDINATES[city]
                source = city

            else:

                latitude, longitude = self.CITY_COORDINATES["Delhi"]
                source = "Delhi"

        params = {
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m"
        }

        try:

            response = requests.get(
                self.BASE_URL,
                params=params,
                timeout=10
            )

            response.raise_for_status()

            current = response.json()["current"]

            weather = {

                "source": source,

                "latitude": latitude,

                "longitude": longitude,

                "temperature": current.get("temperature_2m"),

                "humidity": current.get("relative_humidity_2m"),

                "rainfall": current.get("precipitation"),

                "wind_speed": current.get("wind_speed_10m")

            }

            weather["disease_risk"] = self._calculate_risk(weather)

            log(
                "WEATHER",
                f"Weather fetched successfully: {weather}"
            )

            return weather

        except Exception as e:

            log(
                "WEATHER",
                f"Error: {e}"
            )

            return {

                "source": source,

                "latitude": latitude,

                "longitude": longitude,

                "temperature": None,

                "humidity": None,

                "rainfall": None,

                "wind_speed": None,

                "disease_risk": "Unknown"

            }

    def _calculate_risk(self, weather):

        humidity = weather["humidity"] or 0
        rain = weather["rainfall"] or 0
        temp = weather["temperature"] or 0

        if humidity >= 90 and rain > 5:
            return "Very High"

        elif humidity >= 80:
            return "High"

        elif humidity >= 65:
            return "Medium"

        elif temp >= 40:
            return "Low"

        else:
            return "Low"


weather_agent = WeatherAgent()