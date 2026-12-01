
from src.memory.database import get_connection


def investigate_alert(
    alert: dict,
    video_id: str,
    window_seconds: float = 2.0
) -> dict:
    """
    Retrieve indexed video evidence around an alert's
    mission-relative timestamp.
    """

    elapsed = alert.get("evidence", {}).get("elapsed_seconds")

    if elapsed is None:
        return {
            "alert_id": alert["alert_id"],
            "status": "NO_TIME_MAPPING",
            "message": (
                "Alert has no mission-relative timestamp. "
                "Video correlation cannot be established."
            ),
            "frames": []
        }

    start = max(0, elapsed - window_seconds)
    end = elapsed + window_seconds

    query = """
        SELECT
            f.frame_id,
            f.video_id,
            f.frame_number,
            f.timestamp,
            f.timestamp_seconds,
            f.image_path,
            d.label,
            d.confidence
        FROM frames f
        LEFT JOIN detections d ON f.frame_id = d.frame_id
        WHERE f.video_id = ?
          AND f.timestamp_seconds BETWEEN ? AND ?
        ORDER BY f.timestamp_seconds ASC
    """

    with get_connection() as connection:
        rows = connection.execute(
            query, (video_id, start, end)
        ).fetchall()

    frames = {}

    for row in rows:
        item = dict(row)
        frame_id = item["frame_id"]

        if frame_id not in frames:
            frames[frame_id] = {
                "frame_id": frame_id,
                "timestamp": item["timestamp"],
                "timestamp_seconds": item["timestamp_seconds"],
                "image_path": item["image_path"],
                "detections": []
            }

        if item["label"]:
            frames[frame_id]["detections"].append({
                "label": item["label"],
                "confidence": item["confidence"]
            })

    evidence_frames = list(frames.values())

    return {
        "alert_id": alert["alert_id"],
        "video_id": video_id,
        "status": (
            "EVIDENCE_FOUND" if evidence_frames
            else "NO_MATCHING_FRAMES"
        ),
        "alert_elapsed_seconds": elapsed,
        "search_window": {
            "start_seconds": start,
            "end_seconds": end
        },
        "frame_count": len(evidence_frames),
        "frames": evidence_frames
    }
