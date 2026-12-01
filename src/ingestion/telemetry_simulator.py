
import json
import random
from datetime import datetime, timedelta
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
TELEMETRY_DIR = PROJECT_ROOT / "data" / "telemetry"
TELEMETRY_DIR.mkdir(parents=True, exist_ok=True)


ZONES = {
    "Main Gate": (17.7820, 83.3760),
    "Driveway": (17.7825, 83.3765),
    "Garage": (17.7830, 83.3770),
    "Restricted Backyard": (17.7835, 83.3775)
}


def generate_telemetry(
    records: int = 30,
    interval_seconds: int = 10
) -> list[dict]:

    if records < 1:
        raise ValueError("Records must be at least 1.")

    if interval_seconds < 1:
        raise ValueError("Interval must be at least 1 second.")

    telemetry = []
    start_time = datetime.now()

    for index in range(records):
        zone = random.choice(list(ZONES.keys()))
        latitude, longitude = ZONES[zone]

        record = {
            "telemetry_id": f"TEL_{index + 1:04d}",
            "timestamp": (
                start_time + timedelta(
                    seconds=index * interval_seconds
                )
            ).isoformat(timespec="seconds"),
            "latitude": round(
                latitude + random.uniform(-0.0001, 0.0001), 6
            ),
            "elapsed_seconds": index * interval_seconds,
            "longitude": round(
                longitude + random.uniform(-0.0001, 0.0001), 6
            ),
            "altitude_m": round(random.uniform(5, 40), 2),
            "speed_mps": round(random.uniform(0, 8), 2),
            "battery_percent": max(
                0, 100 - index * random.uniform(0.5, 1.5)
            ),
            "zone": zone
        }

        telemetry.append(record)

    output_path = TELEMETRY_DIR / "telemetry.json"

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(telemetry, file, indent=4)

    return telemetry


if __name__ == "__main__":
    data = generate_telemetry()

    print("Telemetry simulation completed.")
    print("Records generated:", len(data))
    print("Sample record:", data[0])
