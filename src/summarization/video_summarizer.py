
from collections import Counter

from src.memory.database import get_connection


def get_video_summary(video_id: str) -> dict:
    """
    Build an evidence-based summary from indexed video frames
    and YOLO detections.
    """

    query = """
        SELECT
            f.frame_id,
            f.frame_number,
            f.timestamp,
            f.timestamp_seconds,
            f.image_path,
            d.label,
            d.confidence
        FROM frames f
        LEFT JOIN detections d ON f.frame_id = d.frame_id
        WHERE f.video_id = ?
        ORDER BY f.timestamp_seconds ASC
    """

    with get_connection() as connection:
        rows = connection.execute(query, (video_id,)).fetchall()

    if not rows:
        return {
            "video_id": video_id,
            "status": "NO_DATA",
            "message": "No indexed frames were found for this video.",
            "total_frames": 0,
            "total_detections": 0,
            "object_counts": {},
            "timeline": [],
            "summary": "No video evidence is available."
        }

    frames = {}
    object_counts = Counter()

    for row in rows:
        item = dict(row)
        frame_id = item["frame_id"]

        if frame_id not in frames:
            frames[frame_id] = {
                "frame_id": frame_id,
                "frame_number": item["frame_number"],
                "timestamp": item["timestamp"],
                "timestamp_seconds": item["timestamp_seconds"],
                "image_path": item["image_path"],
                "objects": []
            }

        if item["label"]:
            frames[frame_id]["objects"].append({
                "label": item["label"],
                "confidence": item["confidence"]
            })
            object_counts[item["label"]] += 1

    timeline = list(frames.values())
    total_detections = sum(object_counts.values())

    if object_counts:
        object_description = ", ".join(
            f"{label}: {count}"
            for label, count in object_counts.most_common()
        )
        classes = len(object_counts)
    else:
        object_description = "No objects detected"
        classes = 0

    summary = (
        f"Video analysis indexed {len(timeline)} frames. "
        f"It recorded {total_detections} object detections "
        f"across {classes} object classes. "
        f"Detection counts: {object_description}."
    )

    return {
        "video_id": video_id,
        "status": "SUCCESS",
        "total_frames": len(timeline),
        "total_detections": total_detections,
        "object_classes": classes,
        "object_counts": dict(object_counts),
        "timeline": timeline,
        "summary": summary
    }
