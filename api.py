from __future__ import annotations

from typing import Any

import requests

from config import (
    AIRPORT_LATITUDE,
    AIRPORT_LONGITUDE,
    API_BASE_URL,
    SEARCH_RADIUS_NM,
)
from models import Aircraft
from routes import fetch_flight_route


def _to_float(value: Any) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _to_int(value: Any) -> int | None:
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _distance_nm_to_km(distance_nm: Any) -> float | None:
    value = _to_float(distance_nm)

    if value is None:
        return None

    return value * 1.852


def _build_aircraft(data: dict[str, Any]) -> Aircraft | None:
    latitude = _to_float(data.get("lat"))
    longitude = _to_float(data.get("lon"))
    distance_km = _distance_nm_to_km(data.get("dst"))

    if latitude is None or longitude is None or distance_km is None:
        return None

    altitude_raw = data.get("alt_baro")

    if altitude_raw == "ground":
        altitude_ft = 0
    else:
        altitude_ft = _to_int(altitude_raw)

    flight = str(
        data.get("flight") or "SEM CALLSIGN"
    ).strip().upper()

    route = fetch_flight_route(flight)

    return Aircraft(
        hex_code=str(
            data.get("hex") or ""
        ).strip(),

        flight=flight,

        registration=str(
            data.get("r") or "sem registro"
        ).strip(),

        model=str(
            data.get("t") or "modelo desconhecido"
        ).strip(),

        description=str(
            data.get("desc") or "descrição desconhecida"
        ).strip(),

        latitude=latitude,
        longitude=longitude,

        altitude_ft=altitude_ft,
        speed_knots=_to_float(data.get("gs")),
        heading=_to_float(data.get("track")),
        vertical_rate=_to_int(data.get("baro_rate")),

        distance_km=distance_km,

        origin=route.origin if route else None,
        destination=route.destination if route else None,

        scheduled_departure=(
            route.scheduled_departure if route else None
        ),
        estimated_departure=(
            route.estimated_departure if route else None
        ),
        actual_departure=(
            route.actual_departure if route else None
        ),

        scheduled_arrival=(
            route.scheduled_arrival if route else None
        ),
        estimated_arrival=(
            route.estimated_arrival if route else None
        ),
        actual_arrival=(
            route.actual_arrival if route else None
        ),

        scheduled_departure_ts=(
            route.scheduled_departure_ts if route else None
        ),
        estimated_departure_ts=(
            route.estimated_departure_ts if route else None
        ),
        actual_departure_ts=(
            route.actual_departure_ts if route else None
        ),

        scheduled_arrival_ts=(
            route.scheduled_arrival_ts if route else None
        ),
        estimated_arrival_ts=(
            route.estimated_arrival_ts if route else None
        ),
        actual_arrival_ts=(
            route.actual_arrival_ts if route else None
        ),

        duration_minutes=(
            route.duration_minutes if route else None
        ),
        remaining_minutes=(
            route.remaining_minutes if route else None
        ),
        progress_percent=(
            route.progress_percent if route else None
        ),
        delay_minutes=(
            route.delay_minutes if route else None
        ),

        flight_status=(
            route.status if route else None
        ),
    )


def fetch_aircraft() -> list[Aircraft]:
    url = (
        f"{API_BASE_URL}/"
        f"lat/{AIRPORT_LATITUDE}/"
        f"lon/{AIRPORT_LONGITUDE}/"
        f"dist/{SEARCH_RADIUS_NM}"
    )

    response = requests.get(
        url,
        timeout=15,
    )

    response.raise_for_status()

    payload = response.json()
    raw_aircraft = payload.get("aircraft", [])

    aircraft_list: list[Aircraft] = []

    for item in raw_aircraft:
        aircraft = _build_aircraft(item)

        if aircraft is not None:
            aircraft_list.append(aircraft)

    return aircraft_list