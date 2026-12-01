
from src.memory.database import get_connection



def search_frames(
    label: str | None = None,
    start_seconds: float | None = None,
    end_seconds: float | None = None,
    limit: int = 50
) -> list[dict]:
    """Search indexed frames by object class, time and tracking ID."""

    query = """
        SELECT
            f.frame_id,
            f.video_id,
            f.frame_number,
            f.timestamp,
            f.timestamp_seconds,
            f.image_path,
            d.label,
            d.confidence,
            d.track_id,
            d.x1,
            d.y1,
            d.x2,
            d.y2
        FROM frames f
        LEFT JOIN detections d ON f.frame_id = d.frame_id
        WHERE 1=1
    """

    params = []

    if label:
        query += " AND LOWER(d.label) = LOWER(?)"
        params.append(label)

    if start_seconds is not None:
        query += " AND f.timestamp_seconds >= ?"
        params.append(start_seconds)

    if end_seconds is not None:
        query += " AND f.timestamp_seconds <= ?"
        params.append(end_seconds)

    query += " ORDER BY f.timestamp_seconds ASC LIMIT ?"
    params.append(max(1, min(limit, 500)))

    with get_connection() as connection:
        rows = connection.execute(query, params).fetchall()

    return [dict(row) for row in rows]


def get_object_summary() -> list[dict]:
    """Return total detections grouped by object class."""

    query = """
        SELECT
            label,
            COUNT(*) AS total_detections,
            ROUND(AVG(confidence), 4) AS average_confidence
        FROM detections
        GROUP BY label
        ORDER BY total_detections DESC
    """

    with get_connection() as connection:
        rows = connection.execute(query).fetchall()

    return [dict(row) for row in rows]


def get_tracking_summary():
    """Retrieve unique tracked objects and their frame appearances."""

    query = """
        SELECT
            label,
            track_id,
            COUNT(DISTINCT frame_id) AS appearances,
            ROUND(AVG(confidence), 4) AS average_confidence
        FROM detections
        WHERE track_id IS NOT NULL
        GROUP BY label, track_id
        ORDER BY track_id
    """

    with get_connection() as connection:
        rows = connection.execute(query).fetchall()

        total_frames = connection.execute(
            "SELECT COUNT(*) FROM frames"
        ).fetchone()[0]

    tracked_objects = [dict(row) for row in rows]

    return {
        "unique_tracked_objects": len(tracked_objects),
        "total_indexed_frames": total_frames,
        "tracked_objects": tracked_objects
    }
