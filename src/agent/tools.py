
import json
from pathlib import Path

from langchain_core.tools import tool

from src.memory.search import (
    search_frames,
    get_object_summary,
    get_tracking_summary
)
from src.memory.database import get_database_stats
from src.summarization.video_summarizer import get_video_summary
from src.intelligence.investigation import investigate_alert


PROJECT_ROOT = Path(__file__).resolve().parents[2]
TELEMETRY_FILE = PROJECT_ROOT / "data" / "telemetry" / "telemetry.json"
ALERTS_FILE = PROJECT_ROOT / "data" / "telemetry" / "alerts.json"


def read_json_file(path: Path):
    if not path.exists():
        return None

    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


@tool
def search_video_frames(
    label: str = "",
    start_seconds: float = 0,
    end_seconds: float = 999999,
    limit: int = 20
) -> str:
    """Search indexed video frames by detected object label and video timestamp."""

    results = search_frames(
        label=label or None,
        start_seconds=start_seconds,
        end_seconds=end_seconds,
        limit=limit
    )

    return json.dumps(results, indent=2)


@tool
def retrieve_video_summary(video_id: str) -> str:
    """Retrieve the indexed object counts and frame timeline for a video."""

    result = get_video_summary(video_id)
    return json.dumps(result, indent=2)


@tool
def retrieve_database_statistics() -> str:
    """Retrieve the number of indexed videos, frames, detections, and object counts."""

    return json.dumps(get_database_stats(), indent=2)


@tool
def retrieve_object_statistics() -> str:
    """Retrieve detection totals and average confidence for each object class."""

    return json.dumps(get_object_summary(), indent=2)


@tool
def retrieve_tracking_summary() -> str:
    """Retrieve unique tracked objects, their tracking IDs, frame appearances, and average confidence."""

    return json.dumps(get_tracking_summary(), indent=2)


@tool
def retrieve_recent_telemetry(limit: int = 20) -> str:
    """Retrieve the most recent simulated drone telemetry records."""

    records = read_json_file(TELEMETRY_FILE)

    if not records:
        return json.dumps({
            "status": "NO_DATA",
            "records": []
        })

    if isinstance(records, dict):
        records = records.get("records", [])

    selected = records[-max(1, min(limit, 100)):]

    return json.dumps({
        "status": "SUCCESS",
        "total_records": len(records),
        "returned_records": len(selected),
        "records": selected
    }, indent=2)


@tool
def retrieve_security_alerts(severity: str = "") -> str:
    """Retrieve generated security alerts, optionally filtered by severity."""

    alerts = read_json_file(ALERTS_FILE)

    if not alerts:
        return json.dumps({
            "status": "NO_DATA",
            "alerts": []
        })

    if isinstance(alerts, dict):
        alerts = alerts.get("alerts", [])

    if severity:
        alerts = [
            alert for alert in alerts
            if alert.get("severity", "").lower() == severity.lower()
        ]

    return json.dumps({
        "status": "SUCCESS",
        "total_alerts": len(alerts),
        "alerts": alerts
    }, indent=2)


@tool
def investigate_security_alert(
    alert_id: str,
    video_id: str,
    window_seconds: float = 2
) -> str:
    """Find indexed video frames around a security alert's mission-relative time."""

    alerts = read_json_file(ALERTS_FILE)

    if not alerts:
        return json.dumps({
            "status": "NO_ALERT_DATA",
            "message": "No saved security alerts were found."
        })

    if isinstance(alerts, dict):
        alerts = alerts.get("alerts", [])

    alert = next(
        (item for item in alerts if item.get("alert_id") == alert_id),
        None
    )

    if alert is None:
        return json.dumps({
            "status": "ALERT_NOT_FOUND",
            "alert_id": alert_id
        })

    result = investigate_alert(
        alert=alert,
        video_id=video_id,
        window_seconds=window_seconds
    )

    return json.dumps(result, indent=2)


ANALYST_TOOLS = [
    search_video_frames,
    retrieve_video_summary,
    retrieve_database_statistics,
    retrieve_object_statistics,
    retrieve_tracking_summary,
    retrieve_recent_telemetry,
    retrieve_security_alerts,
    investigate_security_alert
]
