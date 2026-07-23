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

    @property
    def vertical_status(self) -> str:
        if self.vertical_rate is None:
            return "desconhecido"

        if self.vertical_rate > 300:
            return "subindo"

        if self.vertical_rate < -300:
            return "descendo"

        return "nivelado"

    @property
    def movement_status(self) -> str:
        if self.vertical_status == "subindo" and self.altitude_ft is not None:
            if self.altitude_ft < 10000:
                return "provável saída"

        if self.vertical_status == "descendo" and self.altitude_ft is not None:
            if self.altitude_ft < 10000:
                return "provável chegada"

        return "sobrevoo"