from __future__ import annotations

from airports import fetch_airport
from models import Aircraft


def format_airport(code: str | None) -> str:
    if not code:
        return "Desconhecido (--)"

    airport = fetch_airport(code)

    if airport is None:
        return f"Desconhecido ({code})"

    return f"{airport.city}, {airport.country} ({code})"


def format_altitude(altitude_ft: int | None) -> str:
    if altitude_ft is None:
        return "desconhecida"

    if altitude_ft <= 0:
        return "no solo"

    return f"{altitude_ft:,} ft".replace(",", ".")


def format_heading(heading: float | None) -> str:
    if heading is None:
        return "desconhecida"

    return f"{heading:.1f}°"


def format_speed(speed_knots: float | None) -> str:
    if speed_knots is None:
        return "desconhecida"

    return f"{speed_knots:.1f} kt"


def format_registration(registration: str | None) -> str:
    if not registration:
        return "desconhecido"

    return registration


def format_model(model: str | None) -> str:
    if not model:
        return "desconhecido"

    return model


def format_description(description: str | None) -> str:
    if not description:
        return "Aeronave desconhecida"

    return description


def format_aircraft(aircraft: Aircraft) -> str:
    callsign = aircraft.flight.strip() if aircraft.flight else "SEM CALLSIGN"

    return "\n".join(
        [
            f"{callsign} — {aircraft.movement_status}",
            f"  Aeronave:   {format_description(aircraft.description)}",
            f"  Modelo:     {format_model(aircraft.model)}",
            f"  Registro:   {format_registration(aircraft.registration)}",
            f"  Origem:     {format_airport(aircraft.origin)}",
            f"  Destino:    {format_airport(aircraft.destination)}",
            f"  Distância:  {aircraft.distance_km:.2f} km",
            f"  Altitude:   {format_altitude(aircraft.altitude_ft)}",
            f"  Velocidade: {format_speed(aircraft.speed_knots)}",
            f"  Direção:    {format_heading(aircraft.heading)}",
            f"  Vertical:   {aircraft.vertical_status}",
        ]
    )