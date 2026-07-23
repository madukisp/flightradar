from __future__ import annotations

from datetime import datetime

from airports import fetch_airport
from models import Aircraft


def _format_number(
    value: float | int | None,
    decimal_places: int = 1,
) -> str:
    if value is None:
        return "desconhecida"

    return f"{value:.{decimal_places}f}"


def _format_altitude(altitude_ft: int | None) -> str:
    if altitude_ft is None:
        return "desconhecida"

    if altitude_ft <= 0:
        return "no solo"

    return f"{altitude_ft:,.0f} ft".replace(",", ".")


def _format_heading(heading: float | None) -> str:
    if heading is None:
        return "desconhecida"

    return f"{heading:.1f}°"


def _format_airport(code: str | None) -> str:
    if not code:
        return "Desconhecido (--)"

    airport = fetch_airport(code)

    if airport is None:
        return f"Desconhecido ({code})"

    return (
        f"{airport.city}, "
        f"{airport.country} "
        f"({airport.code})"
    )


def _format_datetime(value: str | None) -> str:
    if not value:
        return "desconhecido"

    try:
        parsed = datetime.strptime(
            value,
            "%Y-%m-%d %H:%M",
        )

        return parsed.strftime("%d/%m às %H:%M")

    except ValueError:
        return value


def _format_duration(minutes: int | None) -> str:
    if minutes is None:
        return "desconhecida"

    if minutes < 0:
        minutes = 0

    hours, remaining_minutes = divmod(minutes, 60)

    if hours == 0:
        return f"{remaining_minutes} min"

    if remaining_minutes == 0:
        return f"{hours}h"

    return f"{hours}h{remaining_minutes:02d}"


def _format_delay(minutes: int | None) -> str:
    if minutes is None:
        return "desconhecido"

    if minutes <= 0:
        return "sem atraso"

    return f"{minutes} min"


def format_aircraft(aircraft: Aircraft) -> str:
    lines = [
        f"{aircraft.flight} — {aircraft.movement_status}",
        f"  Aeronave:         {aircraft.description}",
        f"  Modelo:           {aircraft.model}",
        f"  Registro:         {aircraft.registration}",
        f"  Origem:           {_format_airport(aircraft.origin)}",
        f"  Destino:          {_format_airport(aircraft.destination)}",
    ]

    has_flight_times = any(
        value is not None
        for value in (
            aircraft.scheduled_departure,
            aircraft.estimated_departure,
            aircraft.actual_departure,
            aircraft.scheduled_arrival,
            aircraft.estimated_arrival,
            aircraft.actual_arrival,
            aircraft.duration_minutes,
            aircraft.remaining_minutes,
            aircraft.progress_percent,
            aircraft.delay_minutes,
        )
    )

    if has_flight_times:
        lines.append("")

        if aircraft.scheduled_departure:
            lines.append(
                "  Saída programada: "
                f"{_format_datetime(aircraft.scheduled_departure)}"
            )

        if aircraft.actual_departure:
            lines.append(
                "  Saída real:       "
                f"{_format_datetime(aircraft.actual_departure)}"
            )
        elif aircraft.estimated_departure:
            lines.append(
                "  Saída estimada:   "
                f"{_format_datetime(aircraft.estimated_departure)}"
            )

        if aircraft.scheduled_arrival:
            lines.append(
                "  Chegada program.: "
                f"{_format_datetime(aircraft.scheduled_arrival)}"
            )

        if aircraft.actual_arrival:
            lines.append(
                "  Chegada real:     "
                f"{_format_datetime(aircraft.actual_arrival)}"
            )
        elif aircraft.estimated_arrival:
            lines.append(
                "  Chegada estimada: "
                f"{_format_datetime(aircraft.estimated_arrival)}"
            )

        if aircraft.duration_minutes is not None:
            lines.append(
                "  Duração prevista: "
                f"{_format_duration(aircraft.duration_minutes)}"
            )

        if aircraft.elapsed_minutes is not None:
            lines.append(
                "  Tempo decorrido:  "
                f"{_format_duration(aircraft.elapsed_minutes)}"
            )

        if aircraft.normalized_remaining_minutes is not None:
            lines.append(
                "  Tempo restante:   "
                f"{_format_duration(aircraft.normalized_remaining_minutes)}"
            )

        if aircraft.normalized_progress_percent is not None:
            lines.append(
                "  Progresso:        "
                f"{aircraft.normalized_progress_percent}%"
            )

        if aircraft.delay_minutes is not None:
            lines.append(
                "  Atraso:           "
                f"{_format_delay(aircraft.delay_minutes)}"
            )

        if aircraft.flight_status:
            lines.append(
                "  Status da API:    "
                f"{aircraft.flight_status}"
            )

    lines.extend(
        [
            "",
            f"  Distância:        {aircraft.distance_km:.2f} km",
            f"  Altitude:         {_format_altitude(aircraft.altitude_ft)}",
            (
                "  Velocidade:       "
                f"{_format_number(aircraft.speed_knots)} kt"
            ),
            f"  Direção:          {_format_heading(aircraft.heading)}",
            f"  Vertical:         {aircraft.vertical_status}",
        ]
    )

    return "\n".join(lines)