from models import Aircraft


class AircraftTracker:
    def __init__(self, aircraft_list: list[Aircraft]) -> None:
        self.aircraft_list = aircraft_list

    def arrivals(self) -> list[Aircraft]:
        aircraft = [
            item
            for item in self.aircraft_list
            if item.movement_status == "provável chegada"
        ]

        return sorted(
            aircraft,
            key=lambda item: item.distance_km,
        )

    def departures(self) -> list[Aircraft]:
        aircraft = [
            item
            for item in self.aircraft_list
            if item.movement_status == "provável saída"
        ]

        return sorted(
            aircraft,
            key=lambda item: item.distance_km,
        )

    def overflights(self) -> list[Aircraft]:
        aircraft = [
            item
            for item in self.aircraft_list
            if item.movement_status == "sobrevoo"
        ]

        return sorted(
            aircraft,
            key=lambda item: item.distance_km,
        )

    def closest_aircraft(self) -> Aircraft | None:
        if not self.aircraft_list:
            return None

        return min(
            self.aircraft_list,
            key=lambda item: item.distance_km,
        )