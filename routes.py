from __future__ import annotations

import os
import time
from dataclasses import dataclass

import requests
from dotenv import load_dotenv


load_dotenv()

AIRLABS_API_KEY = os.getenv("AIRLABS_API_KEY")
AIRLABS_URL = "https://airlabs.co/api/v9/flight"

# Mantém cada rota em cache por 6 horas.
CACHE_DURATION_SECONDS = 6 * 60 * 60


@dataclass
class FlightRoute:
    origin: str
    destination: str


@dataclass
class CachedRoute:
    route: FlightRoute | None
    created_at: float


_route_cache: dict[str, CachedRoute] = {}


def _get_cached_route(flight_icao: str) -> FlightRoute | None:
    cached = _route_cache.get(flight_icao)

    if cached is None:
        return None

    cache_age = time.time() - cached.created_at

    if cache_age > CACHE_DURATION_SECONDS:
        del _route_cache[flight_icao]
        return None

    return cached.route


def _is_route_cached(flight_icao: str) -> bool:
    cached = _route_cache.get(flight_icao)

    if cached is None:
        return False

    cache_age = time.time() - cached.created_at

    if cache_age > CACHE_DURATION_SECONDS:
        del _route_cache[flight_icao]
        return False

    return True


def fetch_flight_route(flight_icao: str) -> FlightRoute | None:
    if not AIRLABS_API_KEY:
        raise RuntimeError(
            "AIRLABS_API_KEY não encontrada no arquivo .env"
        )

    flight_icao = flight_icao.strip().upper()

    if not flight_icao or flight_icao == "SEM CALLSIGN":
        return None

    if _is_route_cached(flight_icao):
        return _get_cached_route(flight_icao)

    response = requests.get(
        AIRLABS_URL,
        params={
            "flight_icao": flight_icao,
            "api_key": AIRLABS_API_KEY,
        },
        timeout=15,
    )

    response.raise_for_status()

    payload = response.json()
    route: FlightRoute | None = None

    if "error" not in payload:
        data = payload.get("response")

        if isinstance(data, dict):
            origin = data.get("dep_iata") or data.get("dep_icao")
            destination = data.get("arr_iata") or data.get("arr_icao")

            if origin or destination:
                route = FlightRoute(
                    origin=origin or "desconhecida",
                    destination=destination or "desconhecido",
                )

    _route_cache[flight_icao] = CachedRoute(
        route=route,
        created_at=time.time(),
    )

    return route