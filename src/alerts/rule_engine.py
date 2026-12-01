
from datetime import datetime


RESTRICTED_ZONES = {"Restricted Backyard"}

LOW_BATTERY_THRESHOLD = 20.0
LOITERING_SPEED_THRESHOLD = 1.0
LOITERING_DURATION_SECONDS = 30
HIGH_SPEED_THRESHOLD = 10.0


def evaluate_telemetry(records: list[dict]) -> list[dict]:
    """
    Evaluate telemetry records and generate explainable
    security alerts based on predefined rules.
    """

    alerts = []
    loitering_records = []
    previous_zone = None

    def add_alert(
        alert_type: str,
        severity: str,
        message: str,
        record: dict,
        recommendation: str
    ):
        alerts.append({
            "alert_id": f"ALT_{len(alerts) + 1:04d}",
            "alert_type": alert_type,
            "severity": severity,
            "timestamp": record["timestamp"],
            "zone": record["zone"],
            "message": message,
            "recommendation": recommendation,
            "evidence": {
                "telemetry_id": record["telemetry_id"],
                "latitude": record["latitude"],
                "elapsed_seconds": record.get("elapsed_seconds"),
                "longitude": record["longitude"],
                "altitude_m": record["altitude_m"],
                "speed_mps": record["speed_mps"],
                "battery_percent": record["battery_percent"]
            }
        })

    for record in records:
        zone = record["zone"]
        speed = float(record["speed_mps"])
        battery = float(record["battery_percent"])

        # Rule 1: Restricted zone entry
        if zone in RESTRICTED_ZONES and previous_zone != zone:
            add_alert(
                "RESTRICTED_ZONE_ENTRY",
                "HIGH",
                f"Drone entered restricted zone: {zone}.",
                record,
                "Verify the drone's mission authorization and "
                "inspect the recorded location."
            )

        # Rule 2: Low battery
        if battery <= LOW_BATTERY_THRESHOLD:
            add_alert(
                "LOW_BATTERY",
                "HIGH",
                f"Drone battery is critically low: {battery:.1f}%.",
                record,
                "Initiate a safe return-to-home or landing procedure."
            )

        # Rule 3: Excessive speed
        if speed > HIGH_SPEED_THRESHOLD:
            add_alert(
                "EXCESSIVE_SPEED",
                "MEDIUM",
                f"Drone speed exceeded the threshold: {speed:.2f} m/s.",
                record,
                "Check flight conditions and verify the drone's "
                "movement against mission limits."
            )

        # Rule 4: Sustained low-speed presence in one zone
        if speed <= LOITERING_SPEED_THRESHOLD:
            if (
                not loitering_records
                or loitering_records[-1]["zone"] == zone
            ):
                loitering_records.append(record)
            else:
                loitering_records = [record]
        else:
            loitering_records = []

        if len(loitering_records) >= 2:
            start = datetime.fromisoformat(
                loitering_records[0]["timestamp"]
            )
            current = datetime.fromisoformat(record["timestamp"])
            duration = (current - start).total_seconds()

            if duration >= LOITERING_DURATION_SECONDS:
                if not any(
                    alert["alert_type"] == "LOITERING"
                    and alert["evidence"]["telemetry_id"]
                    == loitering_records[0]["telemetry_id"]
                    for alert in alerts
                ):
                    add_alert(
                        "LOITERING",
                        "MEDIUM",
                        f"Drone remained at low speed in {zone} "
                        f"for {duration:.0f} seconds.",
                        record,
                        "Review the associated video frames and "
                        "verify whether the drone is conducting "
                        "an authorized inspection."
                    )

        previous_zone = zone

    return alerts


if __name__ == "__main__":
    import json
    from pathlib import Path

    project_root = Path(__file__).resolve().parents[2]
    telemetry_path = (
        project_root / "data" / "telemetry" / "telemetry.json"
    )

    with telemetry_path.open("r", encoding="utf-8") as file:
        telemetry = json.load(file)

    generated_alerts = evaluate_telemetry(telemetry)

    output_path = (
        project_root / "data" / "telemetry" / "alerts.json"
    )

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(generated_alerts, file, indent=4)

    print("Security rule evaluation completed.")
    print("Telemetry records:", len(telemetry))
    print("Alerts generated:", len(generated_alerts))

    for alert in generated_alerts:
        print(
            f"[{alert['severity']}] "
            f"{alert['alert_type']}: {alert['message']}"
        )

    print("Alert report saved to:", output_path)
