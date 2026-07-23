from __future__ import annotations

import os
import time
from dataclasses import dataclass

import requests
from dotenv import load_dotenv


load_dotenv()

AIRLABS_API_KEY = os.getenv("AIRLABS_API_KEY")
AIRLABS_URL = "https://airlabs.co/api/v9/airports"
NOMINATIM_URL = "https://nominatim.openstreetmap.org/reverse"

CACHE_DURATION_SECONDS = 24 * 60 * 60


@dataclass
class Airport:
    code: str
    city: str
    country: str


@dataclass
class CachedAirport:
    airport: Airport | None
    created_at: float


_airport_cache: dict[str, CachedAirport] = {}


def fetch_city_country(lat: float, lng: float) -> tuple[str, str]:
    response = requests.get(
        NOMINATIM_URL,
        params={
            "lat": lat,
            "lon": lng,
            "format": "jsonv2",
            "zoom": 10,
            "addressdetails": 1,
            "accept-language": "pt-BR",
        },
        headers={
            "User-Agent": "flightradar-monitor/1.0"
        },
        timeout=15,
    )

    response.raise_for_status()

    payload = response.json()
    address = payload.get("address", {})

    city = (
        address.get("city")
        or address.get("town")
        or address.get("municipality")
        or address.get("village")
        or address.get("county")
        or "Cidade desconhecida"
    )

    country = (
        address.get("country")
        or address.get("country_code", "").upper()
        or "País desconhecido"
    )

    return city, country


def fetch_airport(code: str | None) -> Airport | None:
    if not code:
        return None

    if not AIRLABS_API_KEY:
        raise RuntimeError(
            "AIRLABS_API_KEY não encontrada no arquivo .env"
        )

    code = code.strip().upper()

    cached = _airport_cache.get(code)

    if cached:
        cache_age = time.time() - cached.created_at

        if cache_age < CACHE_DURATION_SECONDS:
            return cached.airport

        del _airport_cache[code]

    response = requests.get(
        AIRLABS_URL,
        params={
            "iata_code": code,
            "api_key": AIRLABS_API_KEY,
        },
        timeout=15,
    )

    response.raise_for_status()

    payload = response.json()
    airports = payload.get("response", [])

    if not airports:
        _airport_cache[code] = CachedAirport(
            airport=None,
            created_at=time.time(),
        )
        return None

    data = airports[0]

    lat = data.get("lat")
    lng = data.get("lng")

    city = "Cidade desconhecida"
    country = data.get("country_code") or "País desconhecido"

    if lat is not None and lng is not None:
        try:
            city, country = fetch_city_country(
                float(lat),
                float(lng),
            )
        except (requests.RequestException, ValueError, TypeError):
            pass

    airport = Airport(
        code=code,
        city=city,
        country=country,
    )

    _airport_cache[code] = CachedAirport(
        airport=airport,
        created_at=time.time(),
    )

    return airport