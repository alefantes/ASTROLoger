from fastapi import Query, HTTPException
import httpx

from app.plugins.base import BasePlugin


class Plugin(BasePlugin):
    def get_routes(self):
        @self.router.get("/current")
        async def get_current_weather(
            latitude: float = Query(...),
            longitude: float = Query(...),
        ):
            params = {
                "latitude": latitude,
                "longitude": longitude,
                "current": ",".join([
                    "temperature_2m",
                    "relative_humidity_2m",
                    "precipitation",
                    "weather_code",
                    "cloud_cover",
                    "wind_speed_10m",
                    "is_day",
                ]),
                "daily": ",".join([
                    "weather_code",
                    "temperature_2m_max",
                    "temperature_2m_min",
                    "cloud_cover_mean",
                ]),
                "forecast_days": 7,
                "timezone": "auto",
            }

            try:
                async with httpx.AsyncClient(timeout=10.0) as client:
                    response = await client.get(
                        "https://api.open-meteo.com/v1/forecast",
                        params=params,
                    )

                response.raise_for_status()
                data = response.json()

                return {
                    "latitude": data.get("latitude"),
                    "longitude": data.get("longitude"),
                    "timezone": data.get("timezone"),
                    "current": data.get("current"),
                    "current_units": data.get("current_units"),
                    "daily": data.get("daily"),
                    "daily_units": data.get("daily_units"),
                }

            except httpx.HTTPError as exc:
                raise HTTPException(
                    status_code=502,
                    detail=f"Weather provider error: {exc}",
                )

        return self.router