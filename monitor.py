import time

from api import fetch_aircraft
from config import (
    AIRPORT_IATA,
    AIRPORT_NAME,
    UPDATE_INTERVAL_SECONDS,
)
from tracker import AircraftTracker
from utils import format_aircraft


def print_section(title: str) -> None:
    print("\n" + "=" * 70)
    print(title)
    print("=" * 70)


def show_aircraft(title: str, aircraft_list) -> None:
    print_section(f"{title} ({len(aircraft_list)})")

    if not aircraft_list:
        print("Nenhuma aeronave.")
        return

    for aircraft in aircraft_list:
        print(format_aircraft(aircraft))
        print("-" * 70)


def main() -> None:
    print(f"\nMonitorando {AIRPORT_NAME} ({AIRPORT_IATA})")
    print("Pressione Ctrl+C para encerrar.\n")

    while True:
        try:
            aircraft = fetch_aircraft()

            tracker = AircraftTracker(aircraft)

            print("\033c", end="")

            print(f"Monitorando {AIRPORT_NAME} ({AIRPORT_IATA})")
            print(f"Aeronaves captadas: {len(aircraft)}")

            closest = tracker.closest_aircraft()

            if closest:
                print_section("Aeronave mais próxima")
                print(format_aircraft(closest))

            show_aircraft("Chegadas", tracker.arrivals())
            show_aircraft("Saídas", tracker.departures())
            show_aircraft("Sobrevoos", tracker.overflights())

        except Exception as e:
            print(f"\nErro: {e}")

        time.sleep(UPDATE_INTERVAL_SECONDS)


if __name__ == "__main__":
    main()