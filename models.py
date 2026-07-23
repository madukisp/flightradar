from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Aircraft:
    hex_code: str
    flight: str
    registration: str
    model: str
    description: str

    latitude: float
    longitude: float

    altitude_ft: int | None
    speed_knots: float | None
    heading: float | None
    vertical_rate: int | None

    distance_km: float

    origin: str | None = None
    destination: str | None = None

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

    flight_status: str | None = None

    @property
    def vertical_status(self) -> str:
        if self.altitude_ft is not None and self.altitude_ft <= 0:
            return "no solo"

        if self.vertical_rate is None:
            return "desconhecido"

        if self.vertical_rate > 200:
            return "subindo"

        if self.vertical_rate < -200:
            return "descendo"

        return "nivelado"

    @property
    def movement_status(self) -> str:
        if self.altitude_ft is not None and self.altitude_ft <= 0:
            return "no solo"

        if self.speed_knots is not None and self.speed_knots < 40:
            return "no solo"

        if self.origin == "GRU" and self.destination != "GRU":
            return "provável saída"

        if self.destination == "GRU" and self.origin != "GRU":
            return "provável chegada"

        if self.vertical_rate is not None:
            if self.vertical_rate > 200:
                return "provável saída"

            if self.vertical_rate < -200:
                return "provável chegada"

        return "sobrevoo"

    @property
    def normalized_remaining_minutes(self) -> int | None:
        """
        Impede que um ETA negativo retornado pela API apareça
        como tempo restante negativo.
        """
        if self.remaining_minutes is None:
            return None

        return max(0, self.remaining_minutes)

    @property
    def normalized_progress_percent(self) -> int | None:
        """
        Mantém o progresso entre 0% e 100%, mesmo quando a
        AirLabs retorna valores acima de 100 em voos atrasados.
        """
        if self.progress_percent is None:
            return None

        return min(100, max(0, self.progress_percent))

    @property
    def elapsed_minutes(self) -> int | None:
        if self.duration_minutes is None:
            return None

        remaining = self.normalized_remaining_minutes

        if remaining is None:
            return None

        elapsed = self.duration_minutes - remaining

        # O tempo decorrido não pode ser negativo nem superar
        # a duração originalmente prevista.
        return min(
            self.duration_minutes,
            max(0, elapsed),
        )