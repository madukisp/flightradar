from __future__ import annotations

import os
import time
from dataclasses import dataclass
from typing import Any

import requests
from dotenv import load_dotenv


load_dotenv()

AIRLABS_API_KEY = os.getenv("AIRLABS_API_KEY")
AIRLABS_URL = "https://airlabs.co/api/v9/flight"

# Mantém cada resultado em cache por 6 horas.
CACHE_DURATION_SECONDS = 6 * 60 * 60


def _to_int(value: Any) -> int | None:
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


@dataclass
class FlightRoute:
    origin: str
    destination: str

    scheduled_departure: str | None = None
    estimated_departure: str | None = None
    actual_departure: str | None = None

    scheduled_arrival: str | None = None
    estimated_arrival: str | None = None
    actual_arrival: str | None = None

    scheduled_departure_ts: int | None = None
    estimated_departure_ts: int | None = None
    actual_departure_ts: int | None = None

    scheduled_arrival_ts: int | None = None
    estimated_arrival_ts: int | None = None
    actual_arrival_ts: int | None = None

    duration_minutes: int | None = None
    remaining_minutes: int | None = None
    progress_percent: int | None = None
    delay_minutes: int | None = None

    status: str | None = None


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

    try:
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

    except (requests.RequestException, ValueError):
        return None

    route: FlightRoute | None = None

    if "error" not in payload:
        data = payload.get("response")

        if isinstance(data, dict):
            origin = data.get("dep_iata") or data.get("dep_icao")
            destination = data.get("arr_iata") or data.get("arr_icao")

            if origin or destination:
                route = FlightRoute(
                    origin=str(origin or "desconhecida"),
                    destination=str(destination or "desconhecido"),

                    scheduled_departure=data.get("dep_time"),
                    estimated_departure=data.get("dep_estimated"),
                    actual_departure=data.get("dep_actual"),

                    scheduled_arrival=data.get("arr_time"),
                    estimated_arrival=data.get("arr_estimated"),
                    actual_arrival=data.get("arr_actual"),

                    scheduled_departure_ts=_to_int(
                        data.get("dep_time_ts")
                    ),
                    estimated_departure_ts=_to_int(
                        data.get("dep_estimated_ts")
                    ),
                    actual_departure_ts=_to_int(
                        data.get("dep_actual_ts")
                    ),

                    scheduled_arrival_ts=_to_int(
                        data.get("arr_time_ts")
                    ),
                    estimated_arrival_ts=_to_int(
                        data.get("arr_estimated_ts")
                    ),
                    actual_arrival_ts=_to_int(
                        data.get("arr_actual_ts")
                    ),

                    duration_minutes=_to_int(
                        data.get("duration")
                    ),
                    remaining_minutes=_to_int(
                        data.get("eta")
                    ),
                    progress_percent=_to_int(
                        data.get("percent")
                    ),
                    delay_minutes=_to_int(
                        data.get("delayed")
                    ),

                    status=data.get("status"),
                )

    _route_cache[flight_icao] = CachedRoute(
        route=route,
        created_at=time.time(),
    )

    return route