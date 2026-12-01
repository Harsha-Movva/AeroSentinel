
from src.alerts.rule_engine import evaluate_telemetry


def make_record(
    index,
    timestamp,
    zone="Driveway",
    speed=5.0,
    battery=90.0
):
    return {
        "telemetry_id": f"TEST_{index:04d}",
        "timestamp": timestamp,
        "latitude": 17.7825,
        "longitude": 83.3765,
        "altitude_m": 15.0,
        "speed_mps": speed,
        "battery_percent": battery,
        "zone": zone
    }


def test_restricted_zone_entry():
    records = [
        make_record(1, "2026-12-01T10:00:00"),
        make_record(
            2, "2026-12-01T10:00:10",
            zone="Restricted Backyard"
        )
    ]

    alerts = evaluate_telemetry(records)

    assert any(
        a["alert_type"] == "RESTRICTED_ZONE_ENTRY"
        for a in alerts
    )


def test_low_battery():
    records = [
        make_record(
            1, "2026-12-01T10:00:00", battery=15
        )
    ]

    alerts = evaluate_telemetry(records)

    assert any(
        a["alert_type"] == "LOW_BATTERY"
        for a in alerts
    )


def test_excessive_speed():
    records = [
        make_record(
            1, "2026-12-01T10:00:00", speed=12
        )
    ]

    alerts = evaluate_telemetry(records)

    assert any(
        a["alert_type"] == "EXCESSIVE_SPEED"
        for a in alerts
    )


def test_loitering():
    records = [
        make_record(
            1, "2026-12-01T10:00:00", speed=0.5
        ),
        make_record(
            2, "2026-12-01T10:00:20", speed=0.4
        ),
        make_record(
            3, "2026-12-01T10:00:40", speed=0.3
        )
    ]

    alerts = evaluate_telemetry(records)

    assert any(
        a["alert_type"] == "LOITERING"
        for a in alerts
    )
